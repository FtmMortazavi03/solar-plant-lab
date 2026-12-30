"""
File: ch02_solar_radiation.py
Creator: Fatemehsadat Mortazavi
Purpose: Solar radiation components and irradiation. Reconstructed.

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
    # Direct horizontal component is DNI times positive solar elevation sine.
    w["beam_horizontal"] = w.dni * np.maximum(w.u, 0)
    assert np.allclose(w.ghi, w.dhi + w.beam_horizontal)
    daily = w.groupby("day")[["ghi", "dhi", "beam_horizontal"]].sum() / 1000
    return (
        daily.reset_index().rename(
            columns={"ghi": "GHI_kWh_m2", "dhi": "DHI_kWh_m2", "beam_horizontal": "BHI_kWh_m2"}
        ),
        "day",
        "GHI_kWh_m2",
    )
