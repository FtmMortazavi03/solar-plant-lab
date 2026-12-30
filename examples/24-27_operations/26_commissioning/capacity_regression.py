"""
File: capacity_regression.py
Creator: Fatemehsadat Mortazavi
Purpose: Demonstrate illustrative capacity regression on seeded synthetic data.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from solar_plant_lab.acceptance import fit_capacity_model, predict_capacity


def main():
    """Fit a known synthetic relationship and predict at reporting conditions."""
    rng = np.random.default_rng(26)
    g = rng.uniform(300, 1000, 500)
    ta = rng.uniform(15, 35, 500)
    w = rng.uniform(0.5, 6, 500)
    true = np.array([9.5, -0.0012, -0.028, 0.075])
    x = np.column_stack([np.ones(len(g)), g, ta, w])
    p = g*(x @ true)+rng.normal(0, 15, len(g))
    coef, condition = fit_capacity_model(g, ta, w, p)
    prediction = predict_capacity(coef, 800, 25, 3)
    print(coef, condition, prediction)
    folder = Path("outputs/ch26_commissioning")
    folder.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([dict(a=coef[0], b=coef[1], c=coef[2], d=coef[3],
                       condition_number=condition, reporting_power_kW=prediction)]).to_csv(
        folder/"capacity_regression.csv", index=False)


if __name__ == "__main__":
    main()
