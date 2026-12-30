"""
File: compare_energy.py
Creator: Fatemehsadat Mortazavi
Purpose: Audit aligned measured and modeled interval export-energy CSV files.
"""

import argparse
from pathlib import Path

import pandas as pd

from solar_plant_lab.acceptance import compare_energy
from solar_plant_lab.telemetry import align_exact, read_telemetry


def main():
    """Require explicit UTC offsets and exact interval-label alignment."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("measured")
    parser.add_argument("modeled")
    parser.add_argument("--output", default="outputs/ch26_commissioning/energy_comparison.csv")
    args = parser.parse_args()
    measured = read_telemetry(args.measured, ("energy_kwh",))
    modeled = read_telemetry(args.modeled, ("energy_kwh",))
    joined = align_exact(measured, modeled)
    metrics = compare_energy(joined.energy_kwh_measured, joined.energy_kwh_modeled)
    result = pd.DataFrame([metrics])
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(path, index=False)
    print(result.to_string(index=False))
    print("Apply independently defined status masks and confirm the same energy boundary.")


if __name__ == "__main__":
    main()
