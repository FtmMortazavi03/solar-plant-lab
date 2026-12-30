"""
File: ch15_thermal_loss.py
Creator: Fatemehsadat Mortazavi
Purpose: Temperature and thermal energy losses. Reconstructed.

Educational implementation; see docs/ for assumptions and provenance.
"""

import numpy as np
import pandas as pd
from solar_plant_lab.physics import dc_power


def study():
    """Run this deterministic educational study.

    Returns
    -------
    tuple
        Result dataframe with units in column labels, x column, y column.
        Synthetic inputs or illustrative assumptions; no operational certification.
    """
    g = np.full(71, 850.0)
    t = np.arange(0, 71)
    p = dc_power(1000, g, t)
    ref = dc_power(1000, g, 25)
    return pd.DataFrame(dict(cell_C=t, dc_kW=p, relative_to_25C=p / ref)), "cell_C", "dc_kW"
