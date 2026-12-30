"""
File: sobol_indices.py
Creator: Fatemehsadat Mortazavi
Purpose: Analytical Sobol indices and optional SALib numerical verification.

Educational implementation; see docs/ for assumptions and provenance.
"""

import argparse
from solar_plant_lab.research import sobol_exact, sobol_numerical
from solar_plant_lab.runner import export_result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--numerical", action="store_true", help="Requires optional SALib extra")
    args = parser.parse_args()
    result = sobol_numerical() if args.numerical else sobol_exact()
    export_result(
        result,
        "parameter",
        "ST",
        "outputs/ch24_research_methods",
        "sobol_numerical" if args.numerical else "sobol_exact",
    )
