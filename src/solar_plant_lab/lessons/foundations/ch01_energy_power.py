"""
File: ch01_energy_power.py
Creator: Fatemehsadat Mortazavi
Purpose: Energy and electrical power. Reconstructed.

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
    p = np.array([400, 600, 800, 700, 500])
    # Each power value represents a complete one-hour interval.
    return (
        pd.DataFrame(
            dict(
                hour=np.arange(5),
                power_kW=p,
                interval_energy_kWh=p * 1.0,
                cumulative_kWh=np.cumsum(p),
            )
        ),
        "hour",
        "cumulative_kWh",
    )
