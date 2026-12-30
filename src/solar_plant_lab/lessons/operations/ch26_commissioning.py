"""
File: ch26_commissioning.py
Creator: Fatemehsadat Mortazavi
Purpose: Reproduce the chapter 26 synthetic acceptance experiment.
"""

import numpy as np
import pandas as pd

from solar_plant_lab.acceptance import (
    acceptance_decision, combined_standard_uncertainty, energy_availability, integrated_ratio,
    power_reference,
)


def simulate():
    """Generate a deterministic 14-day, five-minute PV plant teaching dataset.

    Capacities: 10 MWp DC / 8 MW AC, with synthetic weather, performance deficit,
    curtailment, outage, measurement noise and missing data.
    """
    rng = np.random.default_rng(26)
    days = 14
    dt_h = 5 / 60
    day = np.repeat(np.arange(days), 288)
    hour = (np.tile(np.arange(288), days) + 0.5) / 12
    g = (1040 * np.maximum(0, np.sin(np.pi * (hour - 6) / 12))
         * rng.uniform(0.65, 1.05, days)[day])
    g *= np.clip(1 + 0.025 * rng.normal(size=len(g)), 0.85, 1.15)
    ta = 27 + 4*np.sin(2*np.pi*(hour-9)/24) + rng.normal(0, 0.8, len(g))
    tc = ta + 0.028*g
    p0_kw, ac_max_kw, gamma = 10_000, 8_000, -0.0035
    p_uncapped = power_reference(p0_kw, g, tc, gamma) * 0.96
    p_ref = np.minimum(p_uncapped, ac_max_kw)
    curt = (day == 5) & (hour >= 10) & (hour < 14)
    outage = (day == 9) & (hour >= 9) & (hour < 12)
    p_obs = np.minimum(0.974*p_uncapped, np.where(curt, 4500, ac_max_kw))
    p_obs = np.maximum(0, p_obs*(1 + 0.004*rng.normal(size=len(g))))
    p_obs[outage] = 0
    p_obs[rng.random(len(g)) < 0.005] = np.nan

    # Different questions use different, predefined eligibility masks.
    valid = np.isfinite(p_obs)
    daylight = g >= 200
    capacity = valid & daylight & ~curt & ~outage & (p_uncapped < 0.95*ac_max_kw)
    energy = valid & daylight & ~curt & ~outage
    all_valid = valid & daylight
    ideal = p0_kw*g/1000
    corrected = power_reference(p0_kw, g, tc, gamma, 45.0)
    ratio = lambda n, d, m: integrated_ratio(n, d, m, dt_h)
    ppi = ratio(p_obs, p_ref, capacity)
    epi = ratio(p_obs, p_ref, energy)
    pr = ratio(p_obs, ideal, energy)
    pr_temp = ratio(p_obs, corrected, energy)

    # Illustrative independent relative standard uncertainties. A real budget
    # requires calibration, covariance and physical model sensitivities.
    inputs = np.array([0.005, 0.015, abs(gamma)*1.5, 0.01])
    relative_u = combined_standard_uncertainty(np.ones(4), np.diag(inputs**2))
    expanded_u = 2*ppi*relative_u
    verdict, lower, upper = acceptance_decision(ppi, expanded_u, 0.97)
    avail = energy_availability(p_ref, ~outage, valid & daylight & ~curt, dt_h)
    metrics = dict(PPI=ppi, EPI_available=epi,
                   EPI_all_valid_daylight=ratio(p_obs, p_ref, all_valid),
                   PR=pr, PR_temperature_corrected=pr_temp, energy_availability=avail,
                   PPI_lower=lower, PPI_upper=upper, expanded_uncertainty=expanded_u)
    data = pd.DataFrame(dict(day=day, hour=hour, irradiance_W_m2=g,
                             ambient_temperature_C=ta, cell_temperature_C=tc,
                             reference_power_kW=p_ref, uncapped_power_kW=p_uncapped,
                             observed_power_kW=p_obs, ideal_power_kW=ideal,
                             corrected_reference_kW=corrected, curtailment=curt, outage=outage,
                             valid=valid, daylight=daylight, capacity_mask=capacity,
                             energy_mask=energy, all_valid_daylight=all_valid))
    return data, metrics, verdict


def study():
    """Return canonical chapter output for the shared CLI."""
    _, metrics, _ = simulate()
    return pd.DataFrame({"indicator": list(metrics),
                         "percent": 100*np.array(list(metrics.values()))}), "indicator", "percent"
