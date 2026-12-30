"""
File: ch10_cables_protection.py
Creator: Fatemehsadat Mortazavi
Purpose: Cable losses and protection screening. Reconstructed.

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
    area = np.array([4, 6, 10, 16, 25, 35, 50])
    # Copper at 20°C, DC two-wire loop, 50 m one-way. Not ampacity sizing.
    rho = 1.724e-8
    resistance = rho * 100 / (area * 1e-6)
    i = 16
    return (
        pd.DataFrame(
            dict(
                section_mm2=area,
                loop_ohm=resistance,
                drop_V=i * resistance,
                loss_W=i * i * resistance,
            )
        ),
        "section_mm2",
        "loss_W",
    )
