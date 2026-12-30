"""
File: financial_risk.py
Creator: Fatemehsadat Mortazavi
Purpose: Export seeded financial Monte Carlo samples and distribution.
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from solar_plant_lab.lessons.planning.ch28_techno_economics import monte_carlo, risk_summary

if __name__ == "__main__":
    folder = Path("outputs/ch28_techno_economics")
    folder.mkdir(parents=True, exist_ok=True)
    samples = monte_carlo()
    samples.to_csv(folder/"risk_trials.csv", index=False)
    summary = risk_summary(samples)
    summary.to_csv(folder/"risk_summary.csv", index=False)
    fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
    ax.hist(samples.project_NPV_USD/1e6, bins=40, color="#087e8b", edgecolor="white")
    ax.axvline(0, color="#a73b35", linestyle="--", label="Break-even")
    ax.set(xlabel="Project NPV (million USD)", ylabel="Trials", title="Illustrative project NPV risk")
    ax.legend()
    fig.savefig(folder/"risk_distribution.png", dpi=180)
    plt.close(fig)
    print(summary.to_string(index=False))
