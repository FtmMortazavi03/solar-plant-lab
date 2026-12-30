"""
File: ch13_weather_data.py
Creator: Fatemehsadat Mortazavi
Purpose: Meteorological data and quality checks. Reconstructed.

Educational implementation; see docs/ for assumptions and provenance.
"""

import numpy as np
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
    # Check irradiance closure against known solar geometry; synthetic demonstration only.
    w["closure_W_m2"] = w.ghi - w.dhi - w.dni * np.maximum(w.u, 0)
    out = w.groupby("day").agg(
        GHI_kWh_m2=("ghi", lambda x: x.sum() / 1000),
        max_abs_closure_W_m2=("closure_W_m2", lambda x: np.abs(x).max()),
    )
    return out.reset_index(), "day", "GHI_kWh_m2"
