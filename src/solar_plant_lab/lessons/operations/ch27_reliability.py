"""
File: ch27_reliability.py
Creator: Fatemehsadat Mortazavi
Purpose: Reproduce the chapter 27 event-driven PV reliability experiment.
"""

import numpy as np
import pandas as pd

from solar_plant_lab.reliability import cumulative_energy, down_intervals, merge_intervals, steady_availability

HOURS_YEAR = 8760
N_INVERTERS = 10


def reference_profile():
    """Seeded synthetic hourly kW profile per 1 MW AC inverter (not site weather)."""
    rng = np.random.default_rng(27)
    time = np.arange(HOURS_YEAR) + 0.5
    day = (time//24).astype(int)
    hour = time % 24
    g = 1000*np.maximum(0, np.sin(np.pi*(hour-6)/12))
    g *= (0.83+0.16*np.sin(2*np.pi*(day-80)/365))*rng.uniform(0.6, 1.05, 365)[day]
    tc = 24+7*np.sin(2*np.pi*(day-80)/365)+0.028*g
    return np.minimum(1000, 1250*g/1000*(1-0.0035*(tc-25))*0.96)


def simulate_scenario(n_trials, inverter_repair_hours, seed):
    """Annual loss (kWh) and generation-path unavailability fractions.

    Independent stationary inverter/transformer exponential processes; a single
    transformer shared by all blocks creates correlated output loss. The
    single hourly weather profile is held fixed across trials.
    """
    if not isinstance(n_trials, (int, np.integer)) or n_trials < 2:
        raise ValueError("At least two trials required.")
    if not np.isfinite(inverter_repair_hours) or inverter_repair_hours <= 0:
        raise ValueError("Positive inverter repair duration required.")
    p = reference_profile()
    prefix = np.r_[0, np.cumsum(p)]
    rng = np.random.default_rng(seed)
    losses = np.zeros(n_trials)
    unavailable = np.zeros(n_trials)

    for trial in range(n_trials):
        common = down_intervals(rng, HOURS_YEAR, 5*HOURS_YEAR, 72)
        for _ in range(N_INVERTERS):
            local = down_intervals(rng, HOURS_YEAR, 2*HOURS_YEAR, inverter_repair_hours)
            # Union prevents overlapping local and common losses being counted twice.
            intervals = merge_intervals(common+local)
            losses[trial] += sum(cumulative_energy(p, prefix, b)-cumulative_energy(p, prefix, a)
                                 for a, b in intervals)
            unavailable[trial] += sum(b-a for a, b in intervals)
    return losses, unavailable/(N_INVERTERS*HOURS_YEAR)


def scenario_summary(losses, unavailable, repair_time):
    """Compare simulated loss with independent stationary analytical expectation."""
    baseline = N_INVERTERS*reference_profile().sum()
    # Independent inverter and shared-transformer uptime probabilities.
    analytical_a = steady_availability(2*HOURS_YEAR, repair_time)*steady_availability(5*HOURS_YEAR, 72)
    return dict(repair_hours=repair_time, baseline_MWh=baseline/1000,
                analytical_availability=analytical_a, simulated_availability=1-unavailable.mean(),
                analytical_mean_loss_MWh=baseline*(1-analytical_a)/1000,
                simulated_mean_loss_MWh=losses.mean()/1000,
                MC_standard_error_MWh=losses.std(ddof=1)/np.sqrt(len(losses))/1000,
                median_loss_MWh=np.quantile(losses, 0.5)/1000,
                loss_q90_MWh=np.quantile(losses, 0.9)/1000,
                conditional_energy_P90_MWh=np.quantile(baseline-losses, 0.1)/1000)


def study():
    """Run both 2,000-trial course scenarios with original RNG seeds."""
    rows = []
    for repair, seed in [(72, 271), (12, 272)]:
        losses, unavailable = simulate_scenario(2000, repair, seed)
        rows.append(scenario_summary(losses, unavailable, repair))
    return pd.DataFrame(rows), "repair_hours", "simulated_mean_loss_MWh"
