"""
File: ch23_utility_scale.py
Creator: Fatemehsadat Mortazavi
Purpose: Utility-scale 20 MWp bifacial tracker case. Adapted from available chapter.

Educational implementation; see docs/ for assumptions and provenance.
"""

import numpy as np
import pandas as pd
from solar_plant_lab.plant import utility_case


def study():
    """Run this deterministic educational study.

    Returns
    -------
    tuple
        Result dataframe with units in column labels, x column, y column.
        Synthetic inputs or illustrative assumptions; no operational certification.
    """
    scenarios = {
        "base": {},
        "front_only": {"phi": 0},
        "fixed": {"mode": "fixed"},
        "fixed_front_only": {"mode": "fixed", "phi": 0},
        "no_backtrack": {"backtrack": False},
        "albedo_015": {"albedo": 0.15},
        "albedo_040": {"albedo": 0.4},
        "pitch_5": {"pitch": 5},
        "pitch_7": {"pitch": 7},
        "cap_14": {"cap_kw": 14000},
        "cap_1664": {"cap_kw": 16640},
    }
    rows = []
    for name, kwargs in scenarios.items():
        r = utility_case(**kwargs)
        rows.append(dict(scenario=name, **{k: v for k, v in r.items() if np.isscalar(v)}))
    return pd.DataFrame(rows), "scenario", "export_MWh"
