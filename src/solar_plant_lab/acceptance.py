"""
File: acceptance.py
Creator: Fatemehsadat Mortazavi
Purpose: Educational PV capacity/energy acceptance and uncertainty analysis.

These numerical methods do not implement every IEC or ASTM test requirement.
Use pre-agreed masks, measurement boundaries and uncertainty budgets.
"""

from __future__ import annotations

import numpy as np


def stc_power_estimate(power_w, irradiance_w_m2, cell_temperature_c, gamma_per_c):
    """Approximate power at STC from measured MPP power using a linear thermal model."""
    p, g, t, gamma = np.broadcast_arrays(power_w, irradiance_w_m2,
                                          cell_temperature_c, gamma_per_c)
    factor = g / 1000 * (1 + gamma * (t - 25))
    if not np.all(np.isfinite([p, g, t, gamma])) or np.any(p < 0) or np.any(factor <= 0):
        raise ValueError("Nonnegative power and finite, positive correction factor required.")
    if np.any(g <= 0):
        raise ValueError("Irradiance must be positive.")
    return p / factor


def integrated_ratio(numerator, denominator, mask, interval_h=1.0):
    """Ratio of time-integrated quantities on one explicit mask.

    Parameters
    ----------
    numerator, denominator : array-like
        One-dimensional average powers, in the same units.
    mask : array-like of bool
        Eligible aligned intervals. Missing or excluded intervals remain excluded.
    interval_h : float or array-like
        Positive interval duration in hours, scalar or one value per sample.

    Returns
    -------
    float
        Dimensionless ratio. Nonfinite or negative eligible values raise errors.
    """
    num = np.asarray(numerator, dtype=float)
    den = np.asarray(denominator, dtype=float)
    valid = np.asarray(mask)
    if num.ndim != 1 or den.shape != num.shape or valid.shape != num.shape or valid.dtype != bool:
        raise ValueError("Use aligned one-dimensional arrays and a Boolean mask.")
    dt = np.broadcast_to(np.asarray(interval_h, dtype=float), num.shape)
    if not np.isfinite(dt).all() or np.any(dt <= 0) or not valid.any():
        raise ValueError("Positive durations and at least one eligible sample required.")
    if not np.isfinite(num[valid]).all() or not np.isfinite(den[valid]).all():
        raise ValueError("Missing or nonfinite eligible data.")
    if np.any(num[valid] < 0) or np.any(den[valid] < 0):
        raise ValueError("This export-only example requires nonnegative eligible powers.")
    total = np.dot(den[valid], dt[valid])
    if total <= 0:
        raise ValueError("Integrated reference must be positive.")
    return float(np.dot(num[valid], dt[valid]) / total)


def power_reference(p0_kw, irradiance_w_m2, cell_temp_c, gamma_per_c=0.0, reference_c=25.0):
    """Reference power in kW, with optional linear temperature normalization."""
    if not np.isfinite(p0_kw) or p0_kw <= 0:
        raise ValueError("Positive nominal DC capacity required.")
    g = np.asarray(irradiance_w_m2, dtype=float)
    t = np.asarray(cell_temp_c, dtype=float)
    correction = 1 + gamma_per_c * (t - reference_c)
    if np.any(g[np.isfinite(g)] < 0) or np.any(correction[np.isfinite(correction)] <= 0):
        raise ValueError("Negative irradiance or nonpositive correction factor.")
    return p0_kw * g / 1000 * correction


def energy_availability(reference_power, available, mask, interval_h=1.0):
    """Reference-energy-weighted availability; no imputation of missing intervals."""
    power = np.asarray(reference_power, dtype=float)
    status = np.asarray(available)
    if status.shape != power.shape or status.dtype != bool:
        raise ValueError("Availability must be a Boolean array aligned with reference.")
    return integrated_ratio(np.where(status, power, 0), power, mask, interval_h)


def combined_standard_uncertainty(sensitivities, covariance):
    """First-order uncertainty propagation, sqrt(J @ covariance @ J.T)."""
    jac = np.asarray(sensitivities, dtype=float)
    cov = np.asarray(covariance, dtype=float)
    if jac.ndim != 1 or cov.shape != (len(jac), len(jac)):
        raise ValueError("Invalid sensitivity or covariance dimensions.")
    if not np.isfinite(jac).all() or not np.isfinite(cov).all() or not np.allclose(cov, cov.T):
        raise ValueError("Covariance must be finite and symmetric.")
    if np.linalg.eigvalsh(cov).min() < -1e-12:
        raise ValueError("Covariance must be positive semidefinite.")
    return float(np.sqrt(max(0.0, jac @ cov @ jac)))


def acceptance_decision(value, expanded_uncertainty, limit):
    """Illustrative three-way guard-band rule, not a normative acceptance procedure."""
    if not np.isfinite([value, expanded_uncertainty, limit]).all() or expanded_uncertainty < 0:
        raise ValueError("Finite values and nonnegative uncertainty required.")
    lower, upper = value - expanded_uncertainty, value + expanded_uncertainty
    verdict = "PASS" if lower >= limit else "FAIL" if upper < limit else "INCONCLUSIVE"
    return verdict, lower, upper


def fit_capacity_model(irradiance, ambient_temperature, wind_speed, power, min_g=200.0):
    """Fit P/G = a + bG + cT_air + dW by SVD least squares.

    Apply independently defined clipping and curtailment filters before calling.
    Returns coefficients and unscaled design-matrix condition number.
    Not a full implementation of ASTM E2848.
    """
    arrays = [np.asarray(x, dtype=float) for x in
              (irradiance, ambient_temperature, wind_speed, power)]
    if arrays[0].ndim != 1 or any(x.shape != arrays[0].shape for x in arrays):
        raise ValueError("Aligned one-dimensional input arrays required.")
    if not np.isfinite(min_g) or min_g <= 0:
        raise ValueError("Positive irradiance threshold required.")
    g, ta, w, p = arrays
    valid = np.isfinite(arrays).all(axis=0) & (g >= min_g) & (w >= 0) & (p >= 0)
    if valid.sum() < 4:
        raise ValueError("At least four valid observations required.")
    g, ta, w, p = (x[valid] for x in arrays)
    # SVD avoids explicit inversion of the normal-equation matrix.
    x = np.column_stack([np.ones(len(g)), g, ta, w])
    coef, _, rank, singular = np.linalg.lstsq(x, p / g, rcond=None)
    if rank != x.shape[1]:
        raise ValueError("Rank-deficient regression.")
    return coef, float(singular[0] / singular[-1])


def predict_capacity(coefficients, g, ta, wind):
    """Predict kW at selected reporting conditions (avoid extrapolation)."""
    a, b, c, d = coefficients
    g, ta, wind = np.broadcast_arrays(g, ta, wind)
    return g * (a + b*g + c*ta + d*wind)


def compare_energy(measured, expected):
    """Aligned interval export-energy comparison in kWh; report coverage explicitly."""
    measured, expected = np.asarray(measured, float), np.asarray(expected, float)
    if measured.ndim != 1 or measured.shape != expected.shape:
        raise ValueError("Aligned interval-energy arrays required.")
    valid = np.isfinite(measured) & np.isfinite(expected) & (expected > 0) & (measured >= 0)
    if not valid.any():
        raise ValueError("No eligible intervals.")
    obs, ref = measured[valid], expected[valid]
    error = obs - ref
    return dict(eligible_samples=int(valid.sum()), excluded_samples=int((~valid).sum()),
                EPI=float(obs.sum()/ref.sum()), RMSE_kWh=float(np.sqrt(np.mean(error**2))),
                MAE_kWh=float(np.mean(np.abs(error))), NMBE=float(error.sum()/ref.sum()))
