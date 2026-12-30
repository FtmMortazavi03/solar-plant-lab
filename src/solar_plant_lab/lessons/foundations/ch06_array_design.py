"""
File: ch06_array_design.py
Creator: Fatemehsadat Mortazavi
Purpose: Modules, strings and array electrical design. Reconstructed.

Educational implementation; see docs/ for assumptions and provenance.
"""

import numpy as np
import pandas as pd


def study():
    """Run this deterministic educational study.

    Returns
    -------
    tuple
        Result dataframe with units in column labels, x column, y column.
        Synthetic inputs or illustrative assumptions; no operational certification.
    """
    # Series voltages add; parallel currents add, for identical unshaded modules.
    ns = np.arange(10, 31)
    np_ = 24
    return (
        pd.DataFrame(
            dict(
                modules_series=ns,
                strings_parallel=np_,
                Vmp_V=ns * 40.74,
                Voc_STC_V=ns * 49.08,
                Imp_A=np_ * 15.22,
                nameplate_kWp=ns * np_ * 0.620,
            )
        ),
        "modules_series",
        "nameplate_kWp",
    )
