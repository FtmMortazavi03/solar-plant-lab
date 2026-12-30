"""
File: finance.py
Creator: Fatemehsadat Mortazavi
Purpose: Transparent annual PV project finance and discounted cash-flow tools.

Educational model; monetary quantities use a consistent nominal currency.
All cash flows occur at year end except the initial investment at year zero.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.optimize import brentq


def npv(rate, cash_flows):
    """Discount a one-dimensional sequence beginning at period zero."""
    flows = np.asarray(cash_flows, dtype=float)
    if rate <= -1 or not np.isfinite(rate) or flows.ndim != 1 or not np.all(np.isfinite(flows)):
        raise ValueError("Invalid discount rate or cash flows.")
    return float(np.sum(flows / (1 + rate) ** np.arange(flows.size)))


def crf(rate, years):
    """Capital recovery factor for a level end-of-year annuity."""
    if not isinstance(years, (int, np.integer)) or years < 1 or rate <= -1 or not np.isfinite(rate):
        raise ValueError("Invalid annuity term or rate.")
    return 1 / years if rate == 0 else rate / (-np.expm1(-years * np.log1p(rate)))


def irr(cash_flows):
    """Unique conventional IRR; NaN for nonconventional or unbracketed flows."""
    flows = np.asarray(cash_flows, dtype=float)
    if flows.ndim != 1 or not np.all(np.isfinite(flows)):
        raise ValueError("Invalid cash flows.")
    signs = np.sign(flows[flows != 0])
    if len(signs) < 2 or signs[0] != -1 or np.count_nonzero(np.diff(signs)) != 1:
        return np.nan
    # Finite search interval; negative rates must be above -100%.
    low, high = -0.95, 10.0
    if npv(low, flows) * npv(high, flows) > 0:
        return np.nan
    return brentq(lambda r: npv(r, flows), low, high)


def mirr(cash_flows, finance_rate, reinvestment_rate):
    """Modified IRR using explicit financing and reinvestment rates."""
    flows = np.asarray(cash_flows, dtype=float)
    if flows.ndim != 1 or len(flows) < 2 or not np.all(np.isfinite(flows)):
        raise ValueError("At least two finite cash flows required.")
    pv_cost = -npv(finance_rate, np.minimum(flows, 0))
    fv_gain = npv(reinvestment_rate, np.maximum(flows, 0)) * (1 + reinvestment_rate) ** (len(flows)-1)
    return (fv_gain / pv_cost) ** (1 / (len(flows)-1)) - 1 if pv_cost > 0 and fv_gain > 0 else np.nan


def payback(cash_flows, discount_rate=0):
    """First cumulative recovery; fractional years assume uniform within-year flow."""
    flows = np.asarray(cash_flows, dtype=float)
    npv(discount_rate, flows)  # Validate the inputs.
    cumulative = np.cumsum(flows / (1 + discount_rate) ** np.arange(len(flows)))
    crossing = np.flatnonzero(cumulative >= 0)
    if not len(crossing):
        return np.nan
    i = crossing[0]
    return 0.0 if i == 0 else i - 1 - cumulative[i-1] / (cumulative[i]-cumulative[i-1])


def debt_schedule(principal, rate, term, years):
    """Level payment schedule; rows correspond to operating years 1...years."""
    if principal < 0 or rate < 0 or term > years or not np.isfinite(principal):
        raise ValueError("Invalid loan inputs.")
    payment = principal * crf(rate, term)
    records = []
    remaining = principal
    for year in range(1, years+1):
        interest = remaining * rate
        # The final-period correction removes floating point residuals.
        repayment = min(remaining, payment-interest) if year <= term else 0.0
        if year == term:
            repayment = remaining
        remaining -= repayment
        records.append((interest, repayment, interest+repayment, remaining))
    return np.asarray(records)


@dataclass(frozen=True)
class Project:
    """Hypothetical PV plant assumptions, with year-one nominal amounts in USD."""

    years: int = 30
    energy_mwh: float = 22059.282714812583
    availability: float = 0.9942728095026285
    capex: float = 9_500_000
    opex: float = 180_000
    ppa: float = 65
    degradation: float = 0.005
    tariff_growth: float = 0.015
    inflation: float = 0.025
    project_rate: float = 0.08
    equity_rate: float = 0.12
    debt_fraction: float = 0.60
    debt_rate: float = 0.06
    debt_term: int = 12
    tax_rate: float = 0.25
    depreciation_years: int = 20
    replacement_year: int = 13
    replacement_cost: float = 600_000
    decommissioning_cost: float = 250_000
    salvage_value: float = 100_000

    def __post_init__(self):
        # Validate physical fractions, costs, and supported time horizons.
        if not all(np.isfinite(v) for v in vars(self).values()):
            raise ValueError("Project parameters must be finite.")
        if self.capex <= 0 or self.energy_mwh <= 0 or min(self.opex, self.ppa, self.replacement_cost,
                self.decommissioning_cost, self.salvage_value, self.debt_rate) < 0:
            raise ValueError("Invalid cost, price, or annual energy.")
        if not (0 < self.availability <= 1 and 0 <= self.degradation < 1 and
                0 <= self.debt_fraction <= 1 and 0 <= self.tax_rate <= 1):
            raise ValueError("Invalid fraction.")
        if min(self.inflation, self.tariff_growth, self.project_rate, self.equity_rate) <= -1:
            raise ValueError("Rates must be greater than -100%.")
        for value in (self.years, self.debt_term, self.depreciation_years, self.replacement_year):
            if not isinstance(value, (int, np.integer)) or value < 1:
                raise ValueError("Time parameters must be positive integers.")
        if self.debt_term > self.years or self.replacement_year > self.years:
            raise ValueError("Loan and replacement must fit the project life.")


def cash_flows(p):
    """Return full annual project/equity accounts and debt-service coverage.

    Taxes are simplified: no credits, loss carryforwards, working capital,
    reserves, replacement depreciation, or tax effects of terminal values.
    CFADS uses levered cash taxes; DSCR is undefined outside debt periods.
    """
    t = np.arange(1, p.years+1)
    energy = p.energy_mwh * p.availability * (1-p.degradation)**(t-1)
    tariff = p.ppa * (1+p.tariff_growth)**(t-1)
    revenue = energy * tariff
    opex = p.opex * (1+p.inflation)**(t-1)
    depreciation = np.where(t <= p.depreciation_years, p.capex/p.depreciation_years, 0)
    replacement = np.where(t == p.replacement_year, p.replacement_cost*(1+p.inflation)**(t-1), 0)
    closure = np.where(t == p.years, (p.decommissioning_cost-p.salvage_value)*(1+p.inflation)**(t-1), 0)
    interest, principal, service, balance = debt_schedule(p.capex*p.debt_fraction,
        p.debt_rate, p.debt_term, p.years).T
    ebitda = revenue - opex
    project_tax = np.maximum(ebitda-depreciation, 0)*p.tax_rate
    equity_tax = np.maximum(ebitda-depreciation-interest, 0)*p.tax_rate
    project_cf = ebitda-project_tax-replacement-closure
    cfads = ebitda-equity_tax-replacement-closure
    dscr = np.divide(cfads, service, out=np.full_like(cfads, np.nan), where=service>0)
    annual = pd.DataFrame(dict(year=t, energy_MWh=energy, tariff_USD_per_MWh=tariff,
        revenue_USD=revenue, opex_USD=opex, EBITDA_USD=ebitda, depreciation_USD=depreciation,
        project_tax_USD=project_tax, equity_tax_USD=equity_tax, replacement_USD=replacement,
        net_closure_USD=closure, interest_USD=interest, principal_USD=principal,
        debt_service_USD=service, debt_balance_USD=balance, CFADS_USD=cfads,
        DSCR=dscr, project_CF_USD=project_cf, equity_CF_USD=cfads-service))
    initial = {col: 0.0 for col in annual.columns}
    initial.update(year=0, DSCR=np.nan, debt_balance_USD=p.capex*p.debt_fraction,
                   project_CF_USD=-p.capex, equity_CF_USD=-p.capex*(1-p.debt_fraction))
    return pd.concat([pd.DataFrame([initial]), annual], ignore_index=True)


def metrics(p, frame=None):
    """Calculate separate unlevered project and levered equity metrics."""
    f = cash_flows(p) if frame is None else frame
    e = npv(p.project_rate, f.energy_MWh)
    lcoe = (p.capex+npv(p.project_rate, f.opex_USD+f.replacement_USD+f.net_closure_USD))/e
    return dict(project_NPV_USD=npv(p.project_rate, f.project_CF_USD),
        equity_NPV_USD=npv(p.equity_rate, f.equity_CF_USD),
        project_IRR=irr(f.project_CF_USD), equity_IRR=irr(f.equity_CF_USD),
        project_MIRR=mirr(f.project_CF_USD, p.project_rate, p.project_rate),
        simple_payback_years=payback(f.project_CF_USD),
        discounted_payback_years=payback(f.project_CF_USD, p.project_rate),
        LCOE_USD_per_MWh=lcoe, levelized_PPA_USD_per_MWh=npv(p.project_rate, f.revenue_USD)/e,
        min_DSCR=float(f.DSCR.min()), mean_DSCR=float(f.DSCR.mean()))


def breakeven_ppa(p):
    """Find year-one tariff that zeros the after-tax unlevered project NPV."""
    from dataclasses import replace
    objective = lambda tariff: npv(p.project_rate, cash_flows(replace(p, ppa=tariff)).project_CF_USD)
    if objective(0) >= 0:
        return 0.0
    high = max(1.0, p.ppa)
    while objective(high) < 0:
        high *= 2
        if high > 1e9:
            raise ValueError("Could not bracket break-even tariff.")
    return brentq(objective, 0, high)
