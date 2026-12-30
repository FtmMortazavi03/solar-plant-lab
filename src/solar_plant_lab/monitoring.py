"""
File: monitoring.py
Creator: Fatemehsadat Mortazavi
Purpose: Physics-based residuals and sequential monitoring for PV digital twins.

Educational implementation; synthetic validation only, not a safety alarm system.
"""

from __future__ import annotations

import numpy as np


def robust_threshold(values, floor=0.035, multiplier=5.0):
    """Return median and a robust upper alarm offset along the sample axis.

    Parameters
    ----------
    values : array-like
        Finite healthy baseline residuals (dimensionless), axis 0 is time.
    floor : float
        Minimum absolute threshold, as fraction of reference power.
    multiplier : float
        Multiplier for the Gaussian-consistent median absolute deviation.

    Returns
    -------
    tuple
        Median and nonnegative alarm offset, one per channel.
    """
    v = np.asarray(values, dtype=float)
    if v.ndim == 0 or not v.size or not np.isfinite(v).all():
        raise ValueError("A nonempty finite calibration sample is required.")
    if not np.isfinite(floor) or not np.isfinite(multiplier) or floor < 0 or multiplier < 0:
        raise ValueError("Threshold settings must be finite and nonnegative.")
    median = np.median(v, axis=0)
    mad = np.median(np.abs(v - median), axis=0)
    return median, np.maximum(floor, multiplier * 1.4826 * mad)


def residuals(observed, expected, eligible):
    """Compute relative deficit (expected - observed)/expected.

    Powers use the same units; observed has shape (time, channels), expected
    shape (time,). Ineligible or nonfinite rows are returned as NaN.
    """
    obs = np.asarray(observed, dtype=float)
    ref = np.asarray(expected, dtype=float)
    mask = np.asarray(eligible, dtype=bool)
    if obs.ndim != 2 or ref.shape != (len(obs),) or mask.shape != ref.shape:
        raise ValueError("Incompatible power or eligibility shapes.")
    valid = mask & np.isfinite(ref) & (ref > 0) & np.isfinite(obs).all(axis=1)
    result = np.full(obs.shape, np.nan)
    result[valid] = (ref[valid, None] - obs[valid]) / ref[valid, None]
    return result


def peer_residuals(centered):
    """Split calibrated residuals into leave-one-out peer and common components.

    Assumes comparable channels and a healthy majority. A common-mode signal
    is not proof of soiling: irradiance bias and model errors can imitate it.
    """
    r = np.asarray(centered, dtype=float)
    if r.ndim != 2 or r.shape[1] < 3:
        raise ValueError("At least three comparable channels are required.")
    valid = np.isfinite(r).all(axis=1)
    local = np.full(r.shape, np.nan)
    for j in range(r.shape[1]):
        local[valid, j] = r[valid, j] - np.median(np.delete(r[valid], j, axis=1), axis=1)
    common = np.full(len(r), np.nan)
    common[valid] = np.median(r[valid], axis=1)
    return local, common


def persist(flags, k=3):
    """Alarm after k consecutive True samples; False resets the run.

    Input is a Boolean array indexed by regular time steps (first axis).
    Convert invalid data to False explicitly; do not compress the time axis.
    """
    flags = np.asarray(flags)
    if flags.ndim == 0 or flags.dtype != bool or not isinstance(k, (int, np.integer)) or k < 1:
        raise ValueError("Boolean time series and positive integer k required.")
    run = np.zeros(flags.shape[1:], dtype=int)
    out = np.zeros_like(flags)
    for i, flag in enumerate(flags):
        run = np.where(flag, run + 1, 0)
        out[i] = run >= k
    return out


def ewma(values, alpha=0.2):
    """Exponentially weighted moving average; gaps reset the scalar state."""
    v = np.asarray(values, dtype=float)
    if v.ndim != 1 or not 0 < alpha <= 1:
        raise ValueError("One-dimensional residual and 0 < alpha <= 1 required.")
    out = np.full(v.shape, np.nan)
    state = np.nan
    for i, x in enumerate(v):
        if not np.isfinite(x):
            state = np.nan
        else:
            state = x if not np.isfinite(state) else alpha * x + (1 - alpha) * state
            out[i] = state
    return out


def cusum(values, allowance=0.005):
    """One-sided cumulative deficit; gaps reset the accumulator.

    Residuals and allowance are dimensionless fractions. Calibrate alarm
    thresholds on independent healthy data; correlated samples affect false alarms.
    """
    v = np.asarray(values, dtype=float)
    if v.ndim != 1 or not np.isfinite(allowance) or allowance < 0:
        raise ValueError("One-dimensional residual and nonnegative allowance required.")
    out = np.full(v.shape, np.nan)
    state = 0.0
    for i, x in enumerate(v):
        if not np.isfinite(x):
            state = 0.0
        else:
            state = max(0.0, state + x - allowance)
            out[i] = state
    return out


def scalar_kalman(observations, q, r, initial=0.0, variance=1.0):
    """Estimate a random-walk state from noisy scalar observations.

    q and r are process and measurement variances in squared state units.
    Missing observations perform prediction only. The state is not constrained;
    this is a teaching filter, not an identifiable multi-fault estimator.
    """
    z = np.asarray(observations, dtype=float)
    if z.ndim != 1 or not np.isfinite([q, r, initial, variance]).all() or q < 0 or r <= 0 or variance < 0:
        raise ValueError("Invalid Kalman input or covariance.")
    estimate = np.empty(z.shape)
    covariance = np.empty(z.shape)
    x, p = float(initial), float(variance)
    for i, measurement in enumerate(z):
        # Random-walk prediction: x remains constant, uncertainty grows.
        p += q
        if np.isfinite(measurement):
            gain = p / (p + r)
            x += gain * (measurement - x)
            # Scalar Joseph covariance update avoids subtractive cancellation.
            p = (1 - gain) ** 2 * p + gain ** 2 * r
        estimate[i], covariance[i] = x, p
    return estimate, covariance


def metrics(truth, alarm, valid):
    """Return sample-wise binary metrics on a predefined eligibility mask.

    Undefined ratios are NaN rather than silently reported as zero.
    """
    y, p, mask = (np.asarray(a, dtype=bool) for a in (truth, alarm, valid))
    if y.shape != p.shape or y.shape != mask.shape:
        raise ValueError("Truth, alarm and validity must have equal shapes.")
    y, p = y[mask], p[mask]
    tp, fp, fn, tn = map(int, (np.sum(y & p), np.sum(~y & p), np.sum(y & ~p), np.sum(~y & ~p)))

    def ratio(a, b):
        return a / b if b else np.nan

    return dict(TP=tp, FP=fp, FN=fn, TN=tn, precision=ratio(tp, tp + fp),
                recall=ratio(tp, tp + fn), F1=ratio(2 * tp, 2 * tp + fp + fn),
                FPR=ratio(fp, fp + tn))
