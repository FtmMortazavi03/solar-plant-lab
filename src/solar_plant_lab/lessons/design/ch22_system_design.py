"""
File: ch22_system_design.py
Creator: Fatemehsadat Mortazavi
Purpose: Equipment selection and integer configuration. Reconstructed.

Educational implementation; see docs/ for assumptions and provenance.
"""

import pandas as pd
from solar_plant_lab.physics import voltage_temperature


def study():
    """Run this deterministic educational study.

    Returns
    -------
    tuple
        Result dataframe with units in column labels, x column, y column.
        Synthetic inputs or illustrative assumptions; no operational certification.
    """
    rows = []
    for ns in range(18, 30):
        for parallel in range(8, 25):
            voc = ns * voltage_temperature(49.08, -0.0025, -15)
            vmp = ns * voltage_temperature(40.74, -0.00335, 70)
            p = ns * parallel * 0.620
            # Educational screening for one 320 kW inverter, not final MPPT allocation.
            rows.append(
                (
                    ns,
                    parallel,
                    p,
                    p / 320,
                    voc,
                    vmp,
                    bool(voc <= 1500 and vmp >= 500 and parallel <= 24),
                )
            )
    return (
        pd.DataFrame(
            rows,
            columns=[
                "series",
                "parallel",
                "DC_kWp",
                "DC_AC",
                "cold_Voc_V",
                "hot_Vmp_V",
                "voltage_input_count_screen",
            ],
        ),
        "DC_AC",
        "DC_kWp",
    )
