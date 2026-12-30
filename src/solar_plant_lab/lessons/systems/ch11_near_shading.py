"""
File: ch11_near_shading.py
Creator: Fatemehsadat Mortazavi
Purpose: 3D solar geometry and near shading. Reconstructed.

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
    elevation = np.linspace(5, 85, 81)
    height = 2.0
    # Vertical obstacle on horizontal ground: projected shadow length in sun azimuth direction.
    length = height / np.tan(np.deg2rad(elevation))
    return (
        pd.DataFrame(
            dict(elevation_deg=elevation, shadow_length_m=length, obstacle_height_m=height)
        ),
        "elevation_deg",
        "shadow_length_m",
    )
