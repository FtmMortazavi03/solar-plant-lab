"""
File: monte_carlo.py
Creator: Fatemehsadat Mortazavi
Purpose: Chapter 24 annual-energy probability-of-exceedance example.

Educational implementation; see docs/ for assumptions and provenance.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from solar_plant_lab.research import monte_carlo_energy


if __name__ == "__main__":
    energy = monte_carlo_energy()
    folder = Path("outputs/ch24_research_methods")
    folder.mkdir(parents=True, exist_ok=True)
    stats = pd.DataFrame(
        [
            dict(
                mean_MWh=energy.mean(),
                std_MWh=energy.std(ddof=1),
                P50_MWh=np.quantile(energy, 0.5),
                P90_MWh=np.quantile(energy, 0.1),
            )
        ]
    )
    stats.to_csv(folder / "monte_carlo_summary.csv", index=False)
    fig, ax = plt.subplots(figsize=(9, 5), layout="constrained")
    ax.hist(energy, bins=70, color="#087e8b", alpha=0.8)
    for q, label, color in [(0.5, "P50", "#2563eb"), (0.1, "P90", "#d97706")]:
        ax.axvline(np.quantile(energy, q), color=color, label=label)
    ax.set(
        xlabel="Annual energy [MWh]", ylabel="Sample count", title="Synthetic energy uncertainty"
    )
    ax.legend()
    fig.savefig(folder / "monte_carlo.png", dpi=180)
    plt.close(fig)
