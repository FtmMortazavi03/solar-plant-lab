"""
File: compare_pvsyst.py
Creator: Fatemehsadat Mortazavi
Purpose: Compare actual standardized PVsyst and independent model files supplied by the user.

Educational implementation; see docs/ for assumptions and provenance.
"""

import argparse
from pathlib import Path
import pandas as pd
from solar_plant_lab.research import compare_exports


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("reference")
    parser.add_argument("model")
    args = parser.parse_args()
    data, metrics = compare_exports(args.reference, args.model)
    out = Path("outputs/ch24_research_methods")
    out.mkdir(parents=True, exist_ok=True)
    data.to_csv(out / "comparison_hourly.csv")
    pd.DataFrame([metrics]).to_csv(out / "comparison_metrics.csv", index=False)
    print(metrics)
