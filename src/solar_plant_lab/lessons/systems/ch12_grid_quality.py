"""
File: ch12_grid_quality.py
Creator: Fatemehsadat Mortazavi
Purpose: Grid connection and power factor. Reconstructed.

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
    pf = np.linspace(0.8, 1, 11)
    p_kw = 1280
    # Balanced 3-phase connection; voltage is line-to-line.
    apparent = p_kw / pf
    q = p_kw * np.tan(np.arccos(pf))
    current = apparent * 1000 / (np.sqrt(3) * 20000)
    return (
        pd.DataFrame(dict(power_factor=pf, P_kW=p_kw, Q_kvar=q, S_kVA=apparent, current_A=current)),
        "power_factor",
        "current_A",
    )
