"""
File: pv_reliability_monte_carlo.py
Creator: Fatemehsadat Mortazavi
Purpose: Export both simulated outage distributions and analytical verification.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from solar_plant_lab.lessons.operations.ch27_reliability import scenario_summary, simulate_scenario


def main():
    folder = Path("outputs/ch27_reliability")
    folder.mkdir(parents=True, exist_ok=True)
    rows, draws = [], []
    for repair, seed in [(72, 271), (12, 272)]:
        losses, unavailable = simulate_scenario(2000, repair, seed)
        rows.append(scenario_summary(losses, unavailable, repair))
        draws.append(pd.DataFrame(dict(repair_hours=repair, trial=np.arange(len(losses)),
                                       loss_MWh=losses/1000, unavailability=unavailable)))
    summary, samples = pd.DataFrame(rows), pd.concat(draws, ignore_index=True)
    summary.to_csv(folder/"reliability_summary.csv", index=False)
    samples.to_csv(folder/"reliability_samples.csv", index=False)
    print(summary.to_string(index=False))
    fig, ax = plt.subplots(figsize=(9, 5), layout="constrained")
    bins = np.linspace(0, samples.loss_MWh.max(), 45)
    for repair, color in [(72, "#d97706"), (12, "#087e8b")]:
        ax.hist(samples.loc[samples.repair_hours==repair, "loss_MWh"], bins=bins,
                density=True, alpha=0.55, color=color, label=f"Restoration {repair} h")
    ax.set(xlabel="Annual energy loss (MWh)", ylabel="Probability density")
    ax.legend()
    ax.grid(alpha=0.2)
    fig.savefig(folder/"pv_reliability_monte_carlo.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    main()
