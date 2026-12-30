"""
File: ch17_loss_chain.py
Creator: Fatemehsadat Mortazavi
Purpose: PV system loss chain. Reconstructed.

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
    labels = [
        "reference",
        "soiling",
        "IAM",
        "temperature",
        "mismatch",
        "DC wiring",
        "inverter",
        "AC network",
    ]
    fraction = [0, 0.03, 0.02, 0.08, 0.01, 0.01, 0.015, 0.01]
    remaining = 1000 * np.cumprod(1 - np.array(fraction))
    loss = np.r_[0, remaining[:-1] - remaining[1:]]
    assert np.isclose(remaining[-1] + loss.sum(), 1000)
    return (
        pd.DataFrame(
            dict(stage=labels, assumed_fraction=fraction, loss_MWh=loss, remaining_MWh=remaining)
        ),
        "stage",
        "remaining_MWh",
    )
