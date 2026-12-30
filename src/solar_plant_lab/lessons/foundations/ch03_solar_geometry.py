"""
File: ch03_solar_geometry.py
Creator: Fatemehsadat Mortazavi
Purpose: Solar geometry and sun position. Reconstructed.

Educational implementation; see docs/ for assumptions and provenance.
"""

import numpy as np
import pandas as pd
from solar_plant_lab.physics import sun_vector


def study():
    """Run this deterministic educational study.

    Returns
    -------
    tuple
        Result dataframe with units in column labels, x column, y column.
        Synthetic inputs or illustrative assumptions; no operational certification.
    """
    h = np.arange(6, 18.1, 0.25)
    rows = []
    for d in [80, 172, 355]:
        e, n, u = sun_vector(35, d, h)
        for t, x, y, z in zip(h, e, n, u):
            rows.append(
                (d, t, np.rad2deg(np.arcsin(np.clip(z, -1, 1))), np.rad2deg(np.arctan2(x, y)) % 360)
            )
    return (
        pd.DataFrame(rows, columns=["day", "solar_hour", "elevation_deg", "azimuth_deg"]),
        "solar_hour",
        "elevation_deg",
    )
