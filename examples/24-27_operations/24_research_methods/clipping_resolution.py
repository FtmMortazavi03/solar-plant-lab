"""
File: clipping_resolution.py
Creator: Fatemehsadat Mortazavi
Purpose: Verify chapter 24 temporal aggregation counterexample and Jensen bound.

Educational implementation; see docs/ for assumptions and provenance.
"""

import numpy as np
import pandas as pd
from solar_plant_lab.runner import export_result


if __name__ == "__main__":
    cap = 1000.0
    rng = np.random.default_rng(42)
    pairs = rng.uniform(0, 2000, (1000, 2))
    pairs[0] = [600, 1400]
    fine = np.minimum(pairs, cap).mean(axis=1)
    coarse = np.minimum(pairs.mean(axis=1), cap)
    assert np.all(fine <= coarse + 1e-10)
    export_result(
        pd.DataFrame(
            dict(
                first_kW=pairs[:, 0],
                second_kW=pairs[:, 1],
                fine_kWh=fine,
                coarse_kWh=coarse,
                bias_kWh=coarse - fine,
            )
        ),
        "first_kW",
        "bias_kWh",
        "outputs/ch24_research_methods",
        "clipping_resolution",
    )
