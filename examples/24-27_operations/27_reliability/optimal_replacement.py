"""
File: optimal_replacement.py
Creator: Fatemehsadat Mortazavi
Purpose: Illustrative Weibull age-replacement optimization, excluding policy mandates.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from solar_plant_lab.reliability import optimize_replacement, replacement_cost_rate


def main():
    shape, scale, cp, cf = 2.5, 6.0, 4500.0, 20000.0
    age, cost, rtf = optimize_replacement(shape, scale, cp, cf)
    result = pd.DataFrame([dict(age_years=age, annual_cost=cost, run_to_failure_cost=rtf)])
    folder = Path("outputs/ch27_reliability")
    folder.mkdir(parents=True, exist_ok=True)
    result.to_csv(folder/"replacement_optimum.csv", index=False)
    print(result.to_string(index=False))

    ages = np.linspace(0.5, 15, 180)
    rates = [replacement_cost_rate(t, shape, scale, cp, cf) for t in ages]
    fig, ax = plt.subplots(figsize=(8, 5), layout="constrained")
    ax.plot(ages, rates, color="#087e8b", label="Age replacement")
    ax.axhline(rtf, color="#64748b", linestyle="--", label="Run-to-failure")
    if np.isfinite(age):
        ax.scatter(age, cost, color="#d97706", label="Screened optimum")
    ax.set(xlabel="Replacement age (years)", ylabel="Cost rate (assumed units/year)")
    ax.legend()
    ax.grid(alpha=0.2)
    fig.savefig(folder/"replacement_cost.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    main()
