"""
File: ch25_digital_twin.py
Creator: Fatemehsadat Mortazavi
Purpose: Reproduce the chapter 25 six-inverter synthetic fault-detection case.

The random sequence, masks and fault intervals match the executed course experiment.
This is not field validation or a certified diagnostic system.
"""

import numpy as np
import pandas as pd
from solar_plant_lab.monitoring import metrics, peer_residuals, persist, residuals, robust_threshold


def simulate():
    """Generate 60 days of 5-minute synthetic telemetry and detector outputs.

    Power is in kW, irradiance in W/m², and temperatures in °C.
    All arrays span the full time grid; NaN means unavailable, not zero.
    """
    rng = np.random.default_rng(42)
    days = 60
    n = days * 288  # 288 five-minute intervals per day
    channels = 6
    day = np.arange(n) // 288
    hour = (np.arange(n) % 288 + 0.5) / 12
    # Midpoint solar profile and random day-to-day weather modulation.
    g = 1000 * np.maximum(0, np.sin(np.pi * (hour - 6) / 12)) * rng.uniform(0.72, 1, days)[day]
    g *= np.clip(0.95 + 0.05 * np.sin(0.07 * np.arange(n)) + 0.03 * rng.normal(size=n),
                 0.72, 1.05)
    ta = 25 + 7 * np.sin(2 * np.pi * (day - 10) / 60) + 5 * np.sin(2 * np.pi * (hour - 9) / 24)
    tc = ta + 0.027 * g
    pdc = 120 * g / 1000 * np.maximum(0, 1 - 0.003 * (tc - 25))
    # True healthy channel differences (calibrated from normal history).
    a = np.array([0.994, 1.006, 1.0, 0.992, 1.004, 1.002])
    gain = np.ones((n, channels))
    local_true = np.zeros((n, channels), bool)
    # Loss of one of twelve nominal strings on channel 2, then an outage on channel 4.
    local_true[(day >= 24) & (day < 30), 1] = True
    gain[local_true] = 11 / 12
    local_true[(day >= 49) & (day < 51), 3] = True
    gain[(day >= 49) & (day < 51), 3] = 0
    # A gradual common loss and a separate irradiance sensor bias.
    soil = (day >= 32) & (day < 40)
    severity = np.where(soil, 0.04 + 0.08 * (day - 32) / 7, 0)
    gain *= 1 - severity[:, None]
    bias = (day >= 43) & (day < 46)
    common_true = soil | bias
    curtail = ((day == 27) | (day == 36)) & (hour >= 10) & (hour < 14)
    cap = np.where(curtail, 55, 100)
    obs = np.minimum(pdc[:, None] * 0.98 * a * gain, cap[:, None])
    obs = np.maximum(0, obs * (1 + 0.012 * rng.normal(size=(n, channels)))
                     + rng.normal(0, 0.15, (n, channels)))
    g_meas = g * (1 + 0.008 * rng.normal(size=n) + 0.10 * bias)
    missing = rng.random((n, channels)) < 0.003
    obs[missing] = np.nan
    ref = np.minimum(120 * g_meas / 1000 * np.maximum(0, 1 - 0.003 * (tc - 25)) * 0.98, 100)
    # Avoid low-light instability, near-clipping, active curtailment and incomplete peer groups.
    eligible = (g_meas >= 300) & (ref < 95) & (~curtail) & np.isfinite(obs).all(axis=1)
    # Train on the first 20 days only; the remainder is held out.
    res = residuals(obs, ref, eligible)
    train = eligible & (day < 20)
    test = eligible & (day >= 20)
    base = np.median(res[train], axis=0)
    r = res - base
    local, common = peer_residuals(r)
    lc, lt = robust_threshold(local[train])
    cc, ct = robust_threshold(common[train])
    local_alarm = persist((local - lc) > lt)
    common_alarm = persist((common - cc) > ct)

    # Counterfactual loss uses the simulator's hidden truth, not alarm residuals.
    loss_kw = np.minimum(pdc[:, None] * .98 * a, cap[:, None]) - np.minimum(
        pdc[:, None] * .98 * a * gain, cap[:, None])
    return dict(day=day, hour=hour, irradiance=g_meas, cell_temperature=tc,
                observed=obs, expected=ref, eligible=eligible, train=train, test=test,
                local=local, common=common, local_alarm=local_alarm,
                common_alarm=common_alarm, local_true=local_true, common_true=common_true,
                local_threshold=lt, common_threshold=ct, curtailment=curtail,
                counterfactual_loss_kw=loss_kw)


def evaluate(data):
    """Return held-out local and common-mode sample metrics."""
    return pd.DataFrame([
        dict(detector="local", **metrics(data["local_true"], data["local_alarm"],
              np.broadcast_to(data["test"][:, None], data["local_true"].shape))),
        dict(detector="common", **metrics(data["common_true"], data["common_alarm"], data["test"])),
    ])


def study():
    """Return daily median residuals for valid observations and a plot specification."""
    data = simulate()
    rows = []
    for day in np.unique(data["day"]):
        sel = (data["day"] == day) & data["eligible"]
        local = data["local"][sel]
        common = data["common"][sel]
        rows.append(dict(day=int(day), valid_samples=int(sel.sum()),
                         common_residual_percent=100 * np.median(common) if len(common) else np.nan,
                         inverter_2_residual_percent=100 * np.median(local[:, 1]) if len(local) else np.nan,
                         inverter_4_residual_percent=100 * np.median(local[:, 3]) if len(local) else np.nan))
    return pd.DataFrame(rows), "day", "common_residual_percent"
