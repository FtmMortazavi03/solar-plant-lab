"""
File: storage.py
Creator: Fatemehsadat Mortazavi
Purpose: Transparent energy-conserving AC-coupled PV-battery dispatch.

Units: MW at the AC bus, MWh of stored energy, hours, USD/MWh.
No grid charging, auxiliary consumption, self-discharge, or degradation in
dispatch. The battery initial/terminal energy is enforced per operating day.
Educational model, not an electrical design or protection specification.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import coo_matrix


@dataclass(frozen=True)
class Battery:
    """Nominal stored-energy capacity and AC-side charge/discharge limits."""

    energy_MWh: float = 12.0
    power_MW: float = 4.0
    eta_charge: float = 0.95
    eta_discharge: float = 0.95
    soc_min: float = 0.10
    soc_max: float = 0.90

    def __post_init__(self):
        if not all(np.isfinite(v) for v in vars(self).values()):
            raise ValueError("Battery parameters must be finite.")
        if self.energy_MWh < 0 or self.power_MW < 0:
            raise ValueError("Capacity and power cannot be negative.")
        if (self.energy_MWh == 0) != (self.power_MW == 0):
            raise ValueError("Zero-capacity case must also have zero power.")
        if not (0 < self.eta_charge <= 1 and 0 < self.eta_discharge <= 1):
            raise ValueError("Efficiencies must be within (0, 1].")
        if not 0 <= self.soc_min < self.soc_max <= 1:
            raise ValueError("Invalid SOC window.")

    @property
    def usable_MWh(self):
        """Energy inside the allowed SOC interval, before discharge losses."""
        return self.energy_MWh * (self.soc_max - self.soc_min)

    @property
    def round_trip_efficiency(self):
        """AC-to-AC energy efficiency for an equal initial/final SOC."""
        return self.eta_charge * self.eta_discharge


def _inputs(pv, price, limit, dt):
    """Validate profiles and expand a scalar export limit to a vector."""
    pv, price = np.asarray(pv, dtype=float), np.asarray(price, dtype=float)
    if pv.ndim != 1 or len(pv) == 0 or price.shape != pv.shape:
        raise ValueError("PV and price must be equal, nonempty vectors.")
    limit = np.broadcast_to(np.asarray(limit, dtype=float), pv.shape)
    if not all(np.all(np.isfinite(x)) for x in (pv, price, limit, dt)):
        raise ValueError("Inputs must be finite.")
    if (pv < 0).any() or (price < 0).any() or (limit < 0).any() or dt <= 0:
        raise ValueError("Nonnegative PV, prices, limits and positive timestep required.")
    return pv, price, limit


def _frame(pv, price, charge, discharge, export, curtailed, energy, b, dt, wear):
    """Record both bus and battery-side energy balances; end-of-step SOC."""
    energy_start = energy[:-1]
    energy_end = energy[1:]
    loss = ((1-b.eta_charge)*charge+(1/b.eta_discharge-1)*discharge)*dt
    return pd.DataFrame(dict(
        step=np.arange(len(pv)), pv_MW=pv, price_USD_per_MWh=price,
        charge_MW=charge, discharge_MW=discharge, export_MW=export,
        curtailment_MW=curtailed, stored_start_MWh=energy_start,
        stored_end_MWh=energy_end,
        soc_end=np.divide(energy_end, b.energy_MWh,
                          out=np.zeros_like(energy_end), where=b.energy_MWh>0),
        loss_MWh=loss, revenue_USD=export*price*dt,
        variable_wear_USD=discharge*wear*dt,
    ))


def no_storage(pv, price, limit, dt=1.0):
    """Baseline PV export with an explicit grid-point export cap."""
    pv, price, limit = _inputs(pv, price, limit, dt)
    export = np.minimum(pv, limit)
    zero = np.zeros_like(pv)
    return _frame(pv, price, zero, zero, export, pv-export,
                  np.zeros(len(pv)+1), Battery(0, 0), dt, 0)


def rule_dispatch(pv, price, limit, b, discharge_allowed, dt=1.0, wear=2.0):
    """Charge only otherwise-curtailed AC PV; discharge in permitted periods.

    Starts at minimum SOC. This causal rule does not impose terminal SOC; the
    caller must check end energy or assign an explicit terminal value before
    comparing economic results with cyclic optimization.
    """
    pv, price, limit = _inputs(pv, price, limit, dt)
    allowed = np.asarray(discharge_allowed, dtype=bool)
    if allowed.shape != pv.shape or not np.isfinite(wear) or wear < 0:
        raise ValueError("Invalid discharge schedule or throughput charge.")
    c, d, x, u = (np.zeros(len(pv)) for _ in range(4))
    e = np.empty(len(pv)+1)
    lo, hi = b.energy_MWh*b.soc_min, b.energy_MWh*b.soc_max
    e[0] = lo
    for t, available in enumerate(pv):
        excess = max(available-limit[t], 0)
        # Charge only AC-bus surplus; respect remaining battery energy space.
        c[t] = min(excess, b.power_MW, max(0, hi-e[t])/(b.eta_charge*dt))
        if allowed[t] and excess == 0:
            d[t] = min(b.power_MW, max(0, limit[t]-available),
                       max(0, e[t]-lo)*b.eta_discharge/dt)
        e[t+1] = e[t]+dt*(b.eta_charge*c[t]-d[t]/b.eta_discharge)
        x[t] = min(limit[t], available-c[t]+d[t])
        u[t] = max(0, available-c[t]+d[t]-x[t])
    return _frame(pv, price, c, d, x, u, e, b, dt, wear)


def optimal_dispatch(pv, price, limit, b, dt=1.0, wear=2.0, cycle_steps=24):
    """Optimize chronological revenue minus variable discharge cost via LP.

    Variables per step: charge, discharge, export, curtailed power and stored
    energy. Initial and terminal SOC are minimum; optional equal boundary
    energy every cycle_steps samples (daily when dt=1h and cycle_steps=24).
    Prices are nonnegative, curtailment is allowed, and strictly positive
    discharge cost rules out simultaneous charge/discharge in an optimum:
    reducing both while preserving stored energy can only increase available
    export or curtailment and strictly lowers discharge cost.
    """
    pv, price, limit = _inputs(pv, price, limit, dt)
    if not np.isfinite(wear) or wear <= 0:
        raise ValueError("Positive discharge cost required for this LP formulation.")
    if cycle_steps is not None and (not isinstance(cycle_steps, int) or cycle_steps < 1):
        raise ValueError("cycle_steps must be a positive integer or None.")
    n = len(pv)
    # x = [charge(n), discharge(n), export(n), curtailment(n), E(n+1)].
    # AC-bus balance: c - d + export + curtailment = PV.
    # Stored energy: E[t+1] - E[t] - eta_c*c*dt + d*dt/eta_d = 0.
    k = np.arange(n)
    rows = np.concatenate([k, k, k, k, n+k, n+k, n+k, n+k])
    cols = np.concatenate([k, n+k, 2*n+k, 3*n+k, k, n+k, 4*n+k, 4*n+k+1])
    vals = np.concatenate([np.ones(n), -np.ones(n), np.ones(n), np.ones(n),
        np.full(n, -b.eta_charge*dt), np.full(n, dt/b.eta_discharge),
        -np.ones(n), np.ones(n)])
    Aeq = coo_matrix((vals, (rows, cols)), shape=(2*n, 5*n+1)).tocsr()
    rhs = np.r_[pv, np.zeros(n)]
    lo, hi = b.energy_MWh*b.soc_min, b.energy_MWh*b.soc_max
    bounds = [(0, min(b.power_MW, p)) for p in pv]
    bounds += [(0, b.power_MW)]*n + [(0, lim) for lim in limit]
    bounds += [(0, p+b.power_MW) for p in pv]
    bounds += [(lo, hi)]*(n+1)
    boundaries = {0, n}
    if cycle_steps is not None:
        boundaries.update(range(cycle_steps, n, cycle_steps))
    for j in boundaries:
        bounds[4*n+j] = (lo, lo)
    objective = np.r_[np.zeros(n), np.full(n, wear*dt), -price*dt, np.zeros(2*n+1)]
    result = linprog(objective, A_eq=Aeq, b_eq=rhs, bounds=bounds, method="highs")
    if not result.success:
        raise RuntimeError(f"Dispatch optimization failed: {result.message}")
    c, d, x, u = np.split(result.x[:4*n], 4)
    if np.max(np.minimum(c, d)) > 1e-7:
        raise RuntimeError("Unexpected simultaneous charge/discharge.")
    return _frame(pv, price, c, d, x, u, result.x[4*n:], b, dt, wear)


def summarize(frame, b, dt=1.0):
    """Energy totals and throughput-based cycling (not a life forecast)."""
    incoming = frame.charge_MW.sum()*dt
    outgoing = frame.discharge_MW.sum()*dt
    stored_delta = frame.stored_end_MWh.iloc[-1]-frame.stored_start_MWh.iloc[0]
    return dict(pv_MWh=frame.pv_MW.sum()*dt, charge_MWh=incoming,
        discharge_MWh=outgoing, export_MWh=frame.export_MW.sum()*dt,
        curtailment_MWh=frame.curtailment_MW.sum()*dt, loss_MWh=frame.loss_MWh.sum(),
        end_minus_start_MWh=stored_delta, revenue_USD=frame.revenue_USD.sum(),
        variable_wear_USD=frame.variable_wear_USD.sum(),
        equivalent_full_cycles=(outgoing/b.eta_discharge/b.energy_MWh
                                if b.energy_MWh else 0.0))


def ecm_step(soc, polarization_V, current_A, capacity_Ah, ocv_V, r0_ohm,
             r1_ohm, c1_F, dt_s):
    """One exact RC polarization update for constant current (positive discharge).

    SOC is coulomb-counted with unit coulombic efficiency. OCV is an externally
    supplied value evaluated at the end SOC; no empirical OCV curve is implied.
    The returned voltage is at end of step, not the step mean.
    """
    values = (soc, polarization_V, current_A, capacity_Ah, ocv_V, r0_ohm,
              r1_ohm, c1_F, dt_s)
    if not all(np.isfinite(v) for v in values):
        raise ValueError("Inputs must be finite.")
    if not 0 <= soc <= 1 or min(capacity_Ah, r1_ohm, c1_F, dt_s) <= 0 or r0_ohm < 0:
        raise ValueError("Invalid equivalent-circuit parameter.")
    next_soc = soc-current_A*dt_s/(3600*capacity_Ah)
    if not 0 <= next_soc <= 1:
        raise ValueError("SOC would leave physical bounds; do not silently clip.")
    decay = np.exp(-dt_s/(r1_ohm*c1_F))
    next_v = polarization_V*decay+r1_ohm*current_A*(1-decay)
    return next_soc, next_v, ocv_V-r0_ohm*current_A-next_v


def thermal_step(temp_C, ambient_C, heat_W, conductance_W_K, heat_capacity_J_K, dt_s):
    """Exact lumped thermal update for constant ambient and heat inputs."""
    if not all(np.isfinite(v) for v in (temp_C, ambient_C, heat_W, conductance_W_K,
                                       heat_capacity_J_K, dt_s)):
        raise ValueError("Inputs must be finite.")
    if conductance_W_K < 0 or heat_capacity_J_K <= 0 or dt_s <= 0:
        raise ValueError("Invalid thermal parameters.")
    if conductance_W_K == 0:
        return temp_C + heat_W*dt_s/heat_capacity_J_K
    steady = ambient_C + heat_W/conductance_W_K
    return steady+(temp_C-steady)*np.exp(-conductance_W_K*dt_s/heat_capacity_J_K)


def illustrative_soh(years, efc, calendar_coefficient=.02, cycle_coefficient=.000025):
    """Uncalibrated capacity-fade illustration: 1 - a sqrt(year) - b EFC.

    Coefficients and time units are scenario assumptions, not a chemistry model,
    warranty prediction or validated relationship. Returned values are bounded.
    """
    years, efc = np.asarray(years, dtype=float), np.asarray(efc, dtype=float)
    if (not all(np.all(np.isfinite(v)) for v in (years, efc, calendar_coefficient,
                                                cycle_coefficient)) or
            min(calendar_coefficient, cycle_coefficient) < 0 or
            (years < 0).any() or (efc < 0).any()):
        raise ValueError("Invalid aging parameters.")
    return np.clip(1-calendar_coefficient*np.sqrt(years)-cycle_coefficient*efc, 0, 1)
