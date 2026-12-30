"""
File: weibull_censored_fit.py
Creator: Fatemehsadat Mortazavi
Purpose: Fit lifetime models with right-censored synthetic observations.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from solar_plant_lab.reliability import exponential_mle, fit_weibull, weibull_mean


def main():
    times = np.array([1.2, 2.1, 2.8, 3.2, 3.9, 4.7, 5.0, 5.0, 5.0, 5.0])
    events = np.array([1, 1, 1, 1, 1, 1, 0, 0, 0, 0], dtype=bool)
    shape, scale = fit_weibull(times, events)
    rate = exponential_mle(times, events)
    result = pd.DataFrame([dict(shape=shape, scale_years=scale,
                                weibull_mean_years=weibull_mean(shape, scale),
                                exponential_rate_per_year=rate, exponential_mean_years=1/rate)])
    folder = Path("outputs/ch27_reliability")
    folder.mkdir(parents=True, exist_ok=True)
    result.to_csv(folder/"weibull_fit.csv", index=False)
    print(result.to_string(index=False))


if __name__ == "__main__":
    main()
