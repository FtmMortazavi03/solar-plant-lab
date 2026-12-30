"""
File: calibration.py
Creator: Fatemehsadat Mortazavi
Purpose: Chapter 24 chronological synthetic thermal-model validation.

Educational implementation; see docs/ for assumptions and provenance.
"""

import pandas as pd
from solar_plant_lab.research import thermal_calibration
from solar_plant_lab.runner import export_result


if __name__ == "__main__":
    p, signals, metrics = thermal_calibration()
    print("Fitted U0/U1:", p)
    frame = metrics.reset_index(names="model")
    export_result(frame, "model", "RMSE", "outputs/ch24_research_methods", "calibration_metrics")
    test = signals["test"]
    obs = pd.DataFrame(
        dict(synthetic_observed_C=signals["obs"][test], calibrated_C=signals["calibrated"][test])
    )
    export_result(
        obs,
        "synthetic_observed_C",
        "calibrated_C",
        "outputs/ch24_research_methods",
        "thermal_validation",
    )
