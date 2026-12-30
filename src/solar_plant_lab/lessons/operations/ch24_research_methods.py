"""
File: ch24_research_methods.py
Creator: Fatemehsadat Mortazavi
Purpose: Research validation, sensitivity and optimization. Adapted from available chapter.

Educational implementation; see docs/ for assumptions and provenance.
"""

import numpy as np
import pandas as pd
from solar_plant_lab.research import thermal_calibration


def study():
    """Run this deterministic educational study.

    Returns
    -------
    tuple
        Result dataframe with units in column labels, x column, y column.
        Synthetic inputs or illustrative assumptions; no operational certification.
    """
    # Chapter 24 demonstration: fit synthetic temperature and screen DC/AC.
    p, arrays, metrics = thermal_calibration()
    t = arrays["calibrated"]
    unit = np.maximum(0, arrays["g"] / 1000 * (1 - 0.003 * (t - 25))) * 0.98
    rows = []
    for ratio in np.round(np.arange(1, 1.81, 0.1), 2):
        raw = 1000 * ratio * unit
        ac = np.minimum(raw, 1000)
        rows.append(
            dict(
                DC_AC=ratio,
                energy_MWh=ac.sum() / 1000,
                clipping_percent=100 * (raw - ac).sum() / raw.sum(),
            )
        )
    return pd.DataFrame(rows), "DC_AC", "energy_MWh"
