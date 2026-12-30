"""
File: ch07_thermal_models.py
Creator: Fatemehsadat Mortazavi
Purpose: NOCT, Faiman, PVsyst and transient cooling. Reconstructed.

Educational implementation; see docs/ for assumptions and provenance.
"""

import numpy as np
import pandas as pd
from solar_plant_lab.physics import faiman


def study():
    """Run this deterministic educational study.

    Returns
    -------
    tuple
        Result dataframe with units in column labels, x column, y column.
        Synthetic inputs or illustrative assumptions; no operational certification.
    """
    g = np.arange(0, 1201, 50)
    ta = 30
    # NOCT approximation assumes nominal ambient 20°C and irradiance 800 W/m².
    noct = ta + (45 - 20) * g / 800
    fai = faiman(g, ta, 2)
    # PVsyst-style steady balance with absorption, efficiency and heat-loss denominator.
    pvs = ta + 0.9 * (1 - 0.22) * g / (29 + 0 * 2)
    # Sandia open-rack illustrative coefficients; junction correction separately approximated.
    sandia = ta + g * np.exp(-3.56 - 0.075 * 2) + g / 1000 * 3
    return (
        pd.DataFrame(
            dict(
                irradiance_W_m2=g,
                NOCT_C=noct,
                Faiman_C=fai,
                PVsyst_style_C=pvs,
                Sandia_cell_C=sandia,
            )
        ),
        "irradiance_W_m2",
        "PVsyst_style_C",
    )
