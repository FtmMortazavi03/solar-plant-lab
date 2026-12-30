"""
File: ch08_inverter_mppt.py
Creator: Fatemehsadat Mortazavi
Purpose: Inverters, MPPT and DC/AC ratio. Reconstructed.

Educational implementation; see docs/ for assumptions and provenance.
"""

import numpy as np
import pandas as pd
from solar_plant_lab.physics import inverter


def study():
    """Run this deterministic educational study.

    Returns
    -------
    tuple
        Result dataframe with units in column labels, x column, y column.
        Synthetic inputs or illustrative assumptions; no operational certification.
    """
    p = np.arange(0, 1601, 20)
    ac, clip, conversion = inverter(p, 1000, 0.98)
    assert np.allclose(p, ac + clip + conversion)
    return (
        pd.DataFrame(dict(dc_kW=p, ac_kW=ac, clipping_kW=clip, conversion_kW=conversion)),
        "dc_kW",
        "ac_kW",
    )
