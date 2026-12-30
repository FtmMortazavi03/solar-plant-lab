"""
File: bootstrap.py
Creator: Fatemehsadat Mortazavi
Purpose: Demonstrate paired day-block bootstrap with synthetic differences.

Educational implementation; see docs/ for assumptions and provenance.
"""

import numpy as np
import pandas as pd
from solar_plant_lab.research import block_bootstrap
from solar_plant_lab.runner import export_result


if __name__ == "__main__":
    rng = np.random.default_rng(42)
    d = rng.normal(0.2, 0.3, (90, 1)) + rng.normal(0, 0.5, (90, 24))
    lo, hi = block_bootstrap(d)
    export_result(
        pd.DataFrame(
            dict(statistic=["mean", "CI lower", "CI upper"], difference_kW=[d.mean(), lo, hi])
        ),
        "statistic",
        "difference_kW",
        "outputs/ch24_research_methods",
        "bootstrap",
    )
