"""
File: ch09_string_matching.py
Creator: Fatemehsadat Mortazavi
Purpose: String voltage/current and inverter matching. Reconstructed.

Educational implementation; see docs/ for assumptions and provenance.
"""

import numpy as np
import pandas as pd
from solar_plant_lab.physics import voltage_temperature


def study():
    """Run this deterministic educational study.

    Returns
    -------
    tuple
        Result dataframe with units in column labels, x column, y column.
        Synthetic inputs or illustrative assumptions; no operational certification.
    """
    ns = np.arange(15, 35)
    cold = ns * voltage_temperature(49.08, -0.0025, -15)
    hot = ns * voltage_temperature(40.74, -0.00335, 70)
    # Screening only: check voltage limits, then verify all current limits and actual datasheets.
    return (
        pd.DataFrame(
            dict(
                series_modules=ns,
                Voc_cold_V=cold,
                Vmp_hot_V=hot,
                voltage_screen=(cold <= 1500) & (hot >= 500),
            )
        ),
        "series_modules",
        "Voc_cold_V",
    )
