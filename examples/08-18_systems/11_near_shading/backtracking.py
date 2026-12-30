"""
File: backtracking.py
Creator: Fatemehsadat Mortazavi
Purpose: Level-ground horizontal single-axis tracking and idealized backtracking geometry.

Educational implementation; see docs/ for assumptions and provenance.
"""

import numpy as np
import pandas as pd
from solar_plant_lab.physics import sun_vector
from solar_plant_lab.runner import export_result


def study(gcr=0.397):
    """Compute tracker rotation with analytical backtracking.

    Parameters
    ----------
    gcr : float
        Collector width / row pitch, horizontal terrain.

    Returns
    -------
    pandas.DataFrame
        Solar hour and true/backtracked rotation [degrees], east positive.
    """
    hour = np.arange(5, 19, 0.1)
    e, n, u = sun_vector(31.9, 172, hour)
    true = np.where(u > 0, np.arctan2(e, u), 0)
    x = np.abs(np.cos(true)) / gcr
    correction = -np.sign(true) * np.arccos(np.clip(x, 0, 1))
    bt = np.clip(true + np.where(x < 1, correction, 0), -np.pi / 3, np.pi / 3)
    return pd.DataFrame(
        dict(solar_hour=hour, true_deg=np.rad2deg(true), backtrack_deg=np.rad2deg(bt))
    )


if __name__ == "__main__":
    export_result(
        study(), "solar_hour", "backtrack_deg", "outputs/ch11_near_shading", "backtracking"
    )
