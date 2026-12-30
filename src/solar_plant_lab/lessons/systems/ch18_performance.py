"""
File: ch18_performance.py
Creator: Fatemehsadat Mortazavi
Purpose: Energy yield and performance indicators. Reconstructed.

Educational implementation; see docs/ for assumptions and provenance.
"""

import numpy as np
import pandas as pd
from solar_plant_lab.physics import poa_isotropic, faiman, dc_power, inverter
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
    g = poa_isotropic(w.dni, w.dhi, w.ghi, (w.e, w.n, w.u), 30, 180)
    temp = faiman(g, w.ambient_c, w.wind_ms)
    dc = dc_power(1000, g, temp)
    ac, clip, _ = inverter(dc, 800)
    daily = pd.DataFrame(dict(day=w.day, poa=g / 1000, ac=ac, clip=clip)).groupby("day").sum()
    daily["yield_kWh_kWp"] = daily.ac / 1000
    daily["PR"] = np.divide(
        daily.ac, 1000 * daily.poa, out=np.full(len(daily), np.nan), where=daily.poa > 0
    )
    return daily.reset_index(), "day", "yield_kWh_kWp"
