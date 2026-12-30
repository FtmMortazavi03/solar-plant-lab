"""
File: ch14_transposition.py
Creator: Fatemehsadat Mortazavi
Purpose: Horizontal-to-plane irradiance transposition. Reconstructed.

Educational implementation; see docs/ for assumptions and provenance.
"""

import pandas as pd
from solar_plant_lab.physics import poa_isotropic
from solar_plant_lab.weather import synthetic_year


def study():
    """Run this deterministic educational study.

    Returns
    -------
    tuple
        Result dataframe with units in column labels, x column, y column.
        Synthetic inputs or illustrative assumptions; no operational certification.
    """
    w = synthetic_year()
    idx = w.day == 172
    a = w.loc[idx]
    out = pd.DataFrame(dict(solar_hour=a.solar_hour, GHI_W_m2=a.ghi))
    for b in (0, 15, 30, 45, 60):
        out[f"POA_{b}_W_m2"] = poa_isotropic(a.dni, a.dhi, a.ghi, (a.e, a.n, a.u), b, 180)
    return out, "solar_hour", "POA_30_W_m2"
