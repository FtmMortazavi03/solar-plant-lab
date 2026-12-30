"""
File: reliability.py
Creator: Fatemehsadat Mortazavi
Purpose: Reliability, repairable-system models and maintenance optimization.

Parameters describe assumed stochastic models, not published failure rates for
any actual PV equipment. Time units must be consistent.
"""

from __future__ import annotations

from math import comb

import numpy as np
from scipy.integrate import quad
from scipy.linalg import expm
from scipy.optimize import minimize, minimize_scalar
from scipy.special import gamma


def weibull_survival(t, shape, scale):
    """Return Weibull survival probability for nonnegative ages."""
    t = np.asarray(t, dtype=float)
    if not np.isfinite([shape, scale]).all() or shape <= 0 or scale <= 0:
        raise ValueError("Weibull shape and scale must be finite and positive.")
    if not np.isfinite(t).all() or np.any(t < 0):
        raise ValueError("Ages must be finite and nonnegative.")
    return np.exp(-(t/scale)**shape)


def weibull_hazard(t, shape, scale):
    """Weibull instantaneous hazard (inverse time); evaluate at strictly positive ages."""
    t = np.asarray(t, dtype=float)
    weibull_survival(t, shape, scale)  # shared validation
    if np.any(t <= 0):
        raise ValueError("Use positive ages; the hazard may be singular at zero.")
    return shape/scale * (t/scale)**(shape-1)


def weibull_mean(shape, scale):
    """Mean time to first failure in the chosen time unit."""
    weibull_survival(0, shape, scale)
    return float(scale*gamma(1 + 1/shape))


def _life_data(times, events):
    times, events = np.asarray(times, float), np.asarray(events)
    if times.ndim != 1 or times.shape != events.shape or not len(times):
        raise ValueError("Nonempty aligned life data required.")
    if not np.isfinite(times).all() or np.any(times <= 0) or not np.isin(events, [0, 1]).all():
        raise ValueError("Positive times and binary failure indicators required.")
    return times, events.astype(bool)


def exponential_mle(times, events):
    """Exponential failure-rate MLE accounting for right-censored exposures."""
    t, e = _life_data(times, events)
    return float(e.sum()/t.sum())


def fit_weibull(times, events):
    """Fit shape and scale by MLE under independent right-censoring assumptions."""
    t, e = _life_data(times, events)
    if e.sum() < 2 or np.unique(t[e]).size < 2:
        raise ValueError("At least two distinct observed failure times required.")

    def negative_log_likelihood(log_parameters):
        shape, scale = np.exp(log_parameters)
        ratio = t/scale
        return -np.sum(e*(np.log(shape)-np.log(scale)+(shape-1)*np.log(ratio))
                       - ratio**shape)

    result = minimize(negative_log_likelihood, np.log([2.0, np.median(t)]), method="BFGS")
    if not result.success or not np.isfinite(result.fun):
        raise RuntimeError(f"Weibull fit failed: {result.message}")
    return tuple(np.exp(result.x))


def steady_availability(mean_uptime, mean_downtime):
    """Long-run uptime fraction for alternating regenerative cycles."""
    if not np.isfinite([mean_uptime, mean_downtime]).all() or mean_uptime <= 0 or mean_downtime < 0:
        raise ValueError("Positive mean uptime and nonnegative downtime required.")
    return mean_uptime/(mean_uptime+mean_downtime)


def two_state_probability(failure_rate, repair_rate, time, initial_operational=1.0):
    """Continuous-time Markov state probabilities [up, down]."""
    vals = [failure_rate, repair_rate, time, initial_operational]
    if not np.isfinite(vals).all() or min(vals[:3]) < 0 or not 0 <= initial_operational <= 1:
        raise ValueError("Invalid transition rates, time or initial state.")
    q = np.array([[-failure_rate, failure_rate], [repair_rate, -repair_rate]])
    return np.array([initial_operational, 1-initial_operational]) @ expm(q*time)


def k_out_of_n_reliability(n, k, probability):
    """Probability at least k of n independent identical components survive."""
    if not isinstance(n, (int, np.integer)) or not isinstance(k, (int, np.integer)) or not 1 <= k <= n:
        raise ValueError("Require integer 1 <= k <= n.")
    if not np.isfinite(probability) or not 0 <= probability <= 1:
        raise ValueError("Invalid component probability.")
    return sum(comb(n, j)*probability**j*(1-probability)**(n-j) for j in range(k, n+1))


def count_state_generator(n, failure_rate, repair_rate, repair_crews=None):
    """Markov generator indexed by number of working identical components.

    With finite repair crews, up to that many failed components can each be
    restored at repair_rate. Exponential independent service times assumed.
    """
    if not isinstance(n, (int, np.integer)) or n < 1:
        raise ValueError("Positive integer component count required.")
    if not np.isfinite([failure_rate, repair_rate]).all() or min(failure_rate, repair_rate) < 0:
        raise ValueError("Nonnegative finite transition rates required.")
    if repair_crews is not None and (not isinstance(repair_crews, int) or repair_crews < 1):
        raise ValueError("Repair crews must be a positive integer or None.")
    q = np.zeros((n+1, n+1))
    for j in range(n+1):
        if j:
            q[j, j-1] = j*failure_rate
        if j < n:
            q[j, j+1] = (n-j if repair_crews is None else min(n-j, repair_crews))*repair_rate
        q[j, j] = -q[j].sum()
    return q


def replacement_cost_rate(age, shape, scale, preventive_cost, failure_cost):
    """Renewal-reward cost/time for instantaneous as-good-as-new replacement."""
    if not np.isfinite([age, preventive_cost, failure_cost]).all() or age <= 0 or min(preventive_cost, failure_cost) <= 0:
        raise ValueError("Positive age and costs required.")
    r = float(weibull_survival(age, shape, scale))
    duration, _ = quad(lambda x: float(weibull_survival(x, shape, scale)), 0, age)
    return (preventive_cost*r+failure_cost*(1-r))/duration


def optimize_replacement(shape, scale, preventive_cost, failure_cost, bounds=(0.1, 40.0)):
    """Screen a finite age range and compare with run-to-failure.

    Assumes the simple instantaneous renewal model. Does not claim a global
    optimum outside the supplied range and the run-to-failure alternative.
    """
    if len(bounds) != 2 or not np.isfinite(bounds).all() or not 0 < bounds[0] < bounds[1]:
        raise ValueError("Positive increasing finite bounds required.")
    objective = lambda age: replacement_cost_rate(age, shape, scale, preventive_cost, failure_cost)
    optimum = minimize_scalar(objective, bounds=bounds, method="bounded")
    if not optimum.success:
        raise RuntimeError(optimum.message)
    run_to_failure = failure_cost/weibull_mean(shape, scale)
    candidates = [(float(optimum.x), float(optimum.fun)), (bounds[0], objective(bounds[0])),
                  (bounds[1], objective(bounds[1])), (np.inf, run_to_failure)]
    age, cost = min(candidates, key=lambda x: x[1])
    return age, cost, run_to_failure


def merge_intervals(intervals):
    """Union half-open continuous-time outage intervals, preventing double-counting."""
    merged = []
    for start, end in sorted(intervals):
        if not np.isfinite([start, end]).all() or start < 0 or end < start:
            raise ValueError("Invalid interval.")
        if end == start:
            continue
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
        else:
            merged.append((start, end))
    return merged


def down_intervals(rng, horizon_h, mean_uptime_h, mean_downtime_h):
    """Sample exact outage intervals for a stationary alternating exponential process."""
    if not np.isfinite([horizon_h, mean_uptime_h, mean_downtime_h]).all() or min(
        horizon_h, mean_uptime_h, mean_downtime_h
    ) <= 0:
        raise ValueError("Positive finite durations required.")
    # Stationary state initialization plus exponential residual lifetimes.
    down = rng.random() < mean_downtime_h/(mean_uptime_h+mean_downtime_h)
    start, intervals = 0.0, []
    while start < horizon_h:
        end = min(horizon_h, start+rng.exponential(mean_downtime_h if down else mean_uptime_h))
        if down:
            intervals.append((start, end))
        start, down = end, not down
    return intervals


def cumulative_energy(power_kw, prefix_kwh, time_h):
    """Energy up to a continuous time for piecewise-constant hourly mean power."""
    t = float(np.clip(time_h, 0, len(power_kw)))
    i = min(int(t), len(power_kw)-1)
    return prefix_kwh[i] + (t-i)*power_kw[i]
