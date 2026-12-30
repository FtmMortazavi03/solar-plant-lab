"""
File: ch16_bypass_mismatch.py
Creator: Fatemehsadat Mortazavi
Purpose: Bypass diodes and electrical mismatch. Reconstructed.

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
    # Simplified substring voltage at imposed current. Bypass clamps reverse voltage;
    # NOT a detailed cell-level reverse-bias/hotspot model.
    i = np.linspace(0, 9, 301)

    def v_sub(isc):
        return np.maximum(-0.5, 20 * (1 - i / isc))

    v_un = v_sub(9) * 3
    v_sh = v_sub(9) * 2 + v_sub(3)
    return (
        pd.DataFrame(
            dict(
                current_A=i,
                uniform_V=v_un,
                shaded_V=v_sh,
                uniform_W=i * np.maximum(0, v_un),
                shaded_W=i * np.maximum(0, v_sh),
            )
        ),
        "current_A",
        "shaded_W",
    )
