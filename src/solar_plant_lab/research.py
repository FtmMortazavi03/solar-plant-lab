"""
File: research.py
Creator: Fatemehsadat Mortazavi
Purpose: Validation, numerical calibration, uncertainty and paired comparisons.

Educational implementation; see docs/ for assumptions and provenance.
"""

import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from .physics import faiman


def validation_metrics(y_true, y_pred):
    """Calculate pointwise validation statistics.

    Parameters
    ----------
    y_true, y_pred : array_like
        Finite arrays of the same shape, in consistent units.

    Returns
    -------
    dict
        MBE (prediction minus reference), MAE, RMSE, nRMSE by mean,
        R2; undefined metrics are NaN.
    """
    y, p = np.asarray(y_true, float), np.asarray(y_pred, float)
    if y.shape != p.shape or not y.size or not np.isfinite(y).all() or not np.isfinite(p).all():
        raise ValueError("Finite nonempty arrays of equal shape required.")
    e = p - y
    mse = np.mean(e**2)
    sst = np.sum((y - y.mean()) ** 2)
    r = np.sqrt(mse)
    return dict(
        MBE=e.mean(),
        MAE=np.abs(e).mean(),
        RMSE=r,
        nRMSE_percent=100 * r / y.mean() if y.mean() > 0 else np.nan,
        R2=1 - np.sum(e**2) / sst if sst > 0 else np.nan,
    )


def thermal_calibration(seed=42):
    """Repeat chapter 24 synthetic Faiman parameter recovery.

    Parameters
    ----------
    seed : int
        Random generator seed.

    Returns
    -------
    tuple
        Parameter fit, hourly arrays, held-out metrics dataframe.
        Generated observations are not measurements.
    """
    rng = np.random.default_rng(seed)
    day = np.repeat(np.arange(365), 24)
    hour = np.tile(np.arange(24) + 0.5, 365)
    shape = np.maximum(0, np.sin(np.pi * (hour - 6) / 12))
    g = (
        950
        * shape
        * (0.82 + 0.18 * np.sin(2 * np.pi * (day - 80) / 365))
        * rng.uniform(0.65, 1, len(day))
    )
    ta = 24 + 10 * np.sin(2 * np.pi * (day - 105) / 365) + 5 * np.sin(2 * np.pi * (hour - 9) / 24)
    v = rng.uniform(0.3, 5, len(day))
    obs = faiman(g, ta, v, 23, 8) + rng.normal(0, 1.2, len(day))
    train = (day < 240) & (g >= 200)
    test = (day >= 240) & (g >= 200)
    fit = least_squares(
        lambda p: faiman(g[train], ta[train], v[train], *p) - obs[train],
        [25, 6.84],
        bounds=([5, 0], [80, 30]),
    )
    base = faiman(g, ta, v, 25, 6.84)
    calibrated = faiman(g, ta, v, *fit.x)
    metrics = pd.DataFrame(
        [
            validation_metrics(obs[test], base[test]),
            validation_metrics(obs[test], calibrated[test]),
        ],
        index=["baseline", "calibrated"],
    )
    return (
        fit.x,
        dict(g=g, ta=ta, v=v, obs=obs, test=test, train=train, calibrated=calibrated),
        metrics,
    )


def monte_carlo_energy(n=100000, seed=123, correlation=-0.3):
    """Draw correlated annual irradiation and PR; reproduce chapter 24.

    Parameters
    ----------
    n : int
        Monte Carlo sample count.
    seed : int
        Random seed.
    correlation : float
        Assumed H/PR Pearson correlation; not estimated from observations.

    Returns
    -------
    ndarray
        Example annual energies [MWh] for a 10 MWp system.
    """
    if not -1 <= correlation <= 1 or n <= 0:
        raise ValueError("Invalid Monte Carlo settings.")
    cov = [[90**2, correlation * 90 * 0.02], [correlation * 90 * 0.02, 0.02**2]]
    h, pr = np.random.default_rng(seed).multivariate_normal([1800, 0.83], cov, n).T
    if np.any((h <= 0) | (pr <= 0) | (pr > 1)):
        raise ValueError("Sample outside the assumed physical domain.")
    return 10 * h * pr


def sobol_exact():
    """Return analytic variance-based indices for the chapter 24 polynomial.

    Returns
    -------
    pandas.DataFrame
        First and total indices for independent uniform [-1,1] inputs.
    """
    return pd.DataFrame(dict(parameter=["X1", "X2"], S1=[12 / 55, 27 / 55], ST=[28 / 55, 43 / 55]))


def sobol_numerical():
    """Estimate the same polynomial's indices with optional SALib.

    Returns
    -------
    pandas.DataFrame
        First and total indices, including confidence half-widths.
    """
    from SALib.sample import sobol as sampler
    from SALib.analyze import sobol as analyzer

    problem = dict(num_vars=2, names=["X1", "X2"], bounds=[[-1, 1], [-1, 1]])
    x = sampler.sample(problem, 4096, calc_second_order=True, seed=42)
    y = 10 + 2 * x[:, 0] + 3 * x[:, 1] + 4 * x[:, 0] * x[:, 1]
    s = analyzer.analyze(problem, y, calc_second_order=True, seed=42)
    return pd.DataFrame(
        dict(
            parameter=problem["names"],
            S1=s["S1"],
            ST=s["ST"],
            S1_conf=s["S1_conf"],
            ST_conf=s["ST_conf"],
        )
    )


def block_bootstrap(daily_differences, n_boot=10000, seed=42):
    """Bootstrap daily blocks, not individual hours.

    Parameters
    ----------
    daily_differences : array_like
        Matrix (day, 24) of paired hourly differences.
    n_boot : int
        Number of draws.
    seed : int
        Random seed.

    Returns
    -------
    ndarray
        Percentile interval for mean difference; days assumed independent.
    """
    d = np.asarray(daily_differences, float)
    if d.ndim != 2 or d.shape[1] != 24 or not len(d) or not np.isfinite(d).all():
        raise ValueError("Expected complete finite 24-hour blocks.")
    rng = np.random.default_rng(seed)
    # Equal-sized blocks permit resampling the block means.
    means = d.mean(axis=1)
    draws = np.array([means[rng.integers(0, len(d), len(d))].mean() for _ in range(n_boot)])
    return np.quantile(draws, [0.025, 0.975])


def compare_exports(path_a, path_b):
    """Compare standardized hourly energy CSVs at the same measurement boundary.

    Parameters
    ----------
    path_a, path_b : path-like
        Files with timestamp (ISO 8601 explicit UTC offset), energy_kwh.

    Returns
    -------
    tuple
        Aligned hourly dataframe and metrics; no implicit missing data fill.
    """

    def load(path):
        df = pd.read_csv(path)
        # Disallow naive times: UTC conversion must not silently assume timezone.
        if not df["timestamp"].astype(str).str.contains(r"(?:Z|[+-]\d\d:\d\d)$", regex=True).all():
            raise ValueError("Explicit UTC offsets required.")
        df.index = pd.to_datetime(df.timestamp, utc=True)
        if not df.index.is_unique:
            raise ValueError("Duplicate timestamps.")
        return df.energy_kwh.sort_index()

    a, b = load(path_a), load(path_b)
    if not a.index.equals(b.index):
        raise ValueError("Time indexes must match exactly.")
    return pd.DataFrame(dict(reference_kwh=a, model_kwh=b, error_kwh=b - a)), validation_metrics(
        a, b
    )
