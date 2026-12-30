"""
File: ch05_diode_models.py
Creator: Fatemehsadat Mortazavi
Purpose: Single- and two-diode I–V and P–V curves. Reconstructed.

Educational implementation; see docs/ for assumptions and provenance.
"""

import numpy as np
import pandas as pd
from solar_plant_lab.physics import single_diode, two_diode


def study():
    """Run this deterministic educational study.

    Returns
    -------
    tuple
        Result dataframe with units in column labels, x column, y column.
        Synthetic inputs or illustrative assumptions; no operational certification.
    """
    v = np.linspace(0, 48, 250)
    i1 = single_diode(v)
    i2 = two_diode(v)
    # Restrict power plots to the generation quadrant; negative current above Voc is retained in CSV.
    return (
        pd.DataFrame(
            dict(
                voltage_V=v,
                current_single_A=i1,
                current_double_A=i2,
                power_single_W=v * np.maximum(i1, 0),
                power_double_W=v * np.maximum(i2, 0),
            )
        ),
        "voltage_V",
        "power_single_W",
    )
