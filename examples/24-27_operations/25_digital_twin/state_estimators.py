"""
File: state_estimators.py
Creator: Fatemehsadat Mortazavi
Purpose: Compare EWMA, CUSUM and scalar Kalman monitoring on a synthetic step.

Educational implementation; tuning values are illustrative, not contractual limits.
"""

import numpy as np
import pandas as pd
from solar_plant_lab.monitoring import cusum, ewma, scalar_kalman
from solar_plant_lab.runner import export_result


def main():
    """Simulate a known 8% persistent residual plus noise and a missing sample."""
    rng = np.random.default_rng(42)
    time = np.arange(120)
    true = np.where(time >= 60, 0.08, 0.0)
    observed = true + rng.normal(0, 0.01, len(time))
    observed[80] = np.nan
    estimate, covariance = scalar_kalman(observed, q=1e-5, r=1e-4)
    table = pd.DataFrame(dict(sample=time, true_deficit=true, measured_deficit=observed,
                              EWMA=ewma(observed), CUSUM=cusum(observed),
                              kalman=estimate, kalman_variance=covariance))
    export_result(table, "sample", "kalman", "outputs/ch25_digital_twin",
                  "state_estimators", "Synthetic scalar state estimate")


if __name__ == "__main__":
    main()
