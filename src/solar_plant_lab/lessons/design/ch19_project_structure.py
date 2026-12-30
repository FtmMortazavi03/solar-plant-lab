"""
File: ch19_project_structure.py
Creator: Fatemehsadat Mortazavi
Purpose: PVsyst project configuration and reproducibility. Supplementary.

Educational implementation; see docs/ for assumptions and provenance.
"""

import pandas as pd


def study():
    """Run this deterministic educational study.

    Returns
    -------
    tuple
        Result dataframe with units in column labels, x column, y column.
        Synthetic inputs or illustrative assumptions; no operational certification.
    """
    # This software-navigation chapter is supplemented with a configuration inventory.
    fields = [
        "latitude_deg",
        "longitude_deg",
        "tilt_deg",
        "azimuth_north_clockwise_deg",
        "dc_rating_kWp",
        "ac_rating_kW",
        "albedo",
    ]
    return (
        pd.DataFrame(
            dict(
                field=fields,
                value=[31.9, 54.4, 30, 180, 1000, 800, 0.2],
                purpose=[
                    "site",
                    "site",
                    "orientation",
                    "orientation",
                    "system",
                    "system",
                    "loss model",
                ],
            )
        ),
        "field",
        "value",
    )
