"""
File: ch21_orientation.py
Creator: Fatemehsadat Mortazavi
Purpose: Orientation and tilt optimization. Reconstructed.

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
    rows = []
    for tilt in range(0, 61, 5):
        for az in (90, 135, 180, 225, 270):
            poa = poa_isotropic(w.dni, w.dhi, w.ghi, (w.e, w.n, w.u), tilt, az)
            rows.append((tilt, az, poa.sum() / 1000))
    return (
        pd.DataFrame(rows, columns=["tilt_deg", "azimuth_deg", "annual_POA_kWh_m2"]),
        "tilt_deg",
        "annual_POA_kWh_m2",
    )
