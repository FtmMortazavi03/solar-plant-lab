"""
File: performance_acceptance.py
Creator: Fatemehsadat Mortazavi
Purpose: Export synthetic performance acceptance metrics, masks and diagnostic plots.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from solar_plant_lab.acceptance import integrated_ratio
from solar_plant_lab.lessons.operations.ch26_commissioning import simulate


def main():
    """Run the original course case and preserve the full eligible/excluded dataset."""
    folder = Path("outputs/ch26_commissioning")
    folder.mkdir(parents=True, exist_ok=True)
    data, metrics, verdict = simulate()
    data.to_csv(folder/"synthetic_telemetry.csv", index=False)
    summary = pd.DataFrame({"indicator": list(metrics),
                            "percent": 100*np.array(list(metrics.values()))})
    summary.to_csv(folder/"acceptance_summary.csv", index=False)
    pd.DataFrame([{"decision": verdict, "acceptance_limit": 0.97,
                   "eligible_capacity_samples": int(data.capacity_mask.sum()),
                   "eligible_energy_samples": int(data.energy_mask.sum()),
                   "daylight_samples": int(data.daylight.sum()),
                   "total_samples": len(data)}]).to_csv(folder/"decision.csv", index=False)
    print(summary.to_string(index=False), "\nDecision:", verdict)

    daily = []
    for day, group in data.groupby("day"):
        mask = group.energy_mask.to_numpy()
        if mask.any():
            observed = group.observed_power_kW.to_numpy()
            pr = integrated_ratio(observed, group.ideal_power_kW.to_numpy(), mask, 5/60)
            corrected = integrated_ratio(observed, group.corrected_reference_kW.to_numpy(), mask, 5/60)
            daily.append(dict(day=day, PR=pr, corrected_PR=corrected))
    daily = pd.DataFrame(daily)
    daily.to_csv(folder/"daily_pr.csv", index=False)

    fig, axes = plt.subplots(3, 1, figsize=(11, 10), layout="constrained")
    time = data.day + data.hour/24
    axes[0].plot(time, data.reference_power_kW/1000, label="Expected", color="#64748b")
    axes[0].plot(time, data.observed_power_kW/1000, label="Observed", color="#087e8b")
    axes[0].set(xlabel="Day (zero-based)", ylabel="Power (MW)")
    axes[0].legend()
    valid = data.capacity_mask
    axes[1].scatter(data.loc[valid, "reference_power_kW"]/1000,
                    data.loc[valid, "observed_power_kW"]/1000, s=6, alpha=0.4, color="#087e8b")
    axes[1].plot([0, 8], [0, 8], "--", color="#64748b")
    axes[1].set(xlabel="Expected power (MW)", ylabel="Observed power (MW)")
    axes[2].plot(daily.day, 100*daily.PR, marker="o", label="PR", color="#64748b")
    axes[2].plot(daily.day, 100*daily.corrected_PR, marker="o", label="Temperature-corrected PR",
                 color="#087e8b")
    axes[2].set(xlabel="Day (zero-based)", ylabel="PR (%)")
    axes[2].legend()
    for ax in axes:
        ax.grid(alpha=0.2)
    fig.savefig(folder/"acceptance_analysis.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    main()
