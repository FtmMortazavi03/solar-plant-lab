"""
File: compare_telemetry.py
Creator: Fatemehsadat Mortazavi
Purpose: Compare user-standardized measured and simulated AC power CSV files.

The files must represent the same averaging intervals and physical boundary.
"""

import argparse
from pathlib import Path

import numpy as np
from solar_plant_lab.telemetry import align_exact, read_telemetry


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("measured")
    parser.add_argument("modeled")
    parser.add_argument("--min-reference-kw", type=float, required=True)
    args = parser.parse_args()
    if not np.isfinite(args.min_reference_kw) or args.min_reference_kw <= 0:
        parser.error("Minimum reference power must be positive and finite.")
    joined = align_exact(read_telemetry(args.measured, ("power_kw",)),
                         read_telemetry(args.modeled, ("power_kw",)))
    measured = joined["power_kw_measured"]
    expected = joined["power_kw_modeled"]
    valid = measured.notna() & expected.notna() & (expected >= args.min_reference_kw)
    joined["eligible"] = valid
    joined["relative_deficit"] = np.nan
    joined.loc[valid, "relative_deficit"] = (expected[valid] - measured[valid]) / expected[valid]
    folder = Path("outputs/ch25_digital_twin")
    folder.mkdir(parents=True, exist_ok=True)
    joined.to_csv(folder / "telemetry_comparison.csv")
    print(f"Eligible intervals: {valid.sum()}/{len(valid)}; apply independent status masks before analysis.")


if __name__ == "__main__":
    main()
