"""
File: pvsyst_screen.py
Creator: Fatemehsadat Mortazavi
Purpose: Screen normalized PVsyst variant results and independent cost data.

Input is a user-normalized CSV, NOT a native PVsyst export format. No PVsyst
installation or automatic modification is required.
"""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from solar_plant_lab.optimization import financial, pareto_mask


REQUIRED = ("variant", "annual_grid_MWh", "capex_USD", "opex_USD", "land_ha")


def screen(frame, land_limit=20., capex_limit=12e6, tariff=65.):
    """Filter candidates and find nominal NPV/land Pareto points.

    User must pre-screen electrical and civil feasibility. Assumptions match
    the chapter's simplified 25-year unlevered financial model.
    """
    if missing := set(REQUIRED)-set(frame.columns):
        raise ValueError(f"Missing normalized columns: {sorted(missing)}")
    out = frame.copy()
    if out.empty or out.variant.isna().any() or out.variant.duplicated().any():
        raise ValueError("nonempty unique variant identifiers required")
    numeric = list(REQUIRED[1:])
    out[numeric] = out[numeric].apply(pd.to_numeric, errors="raise")
    if (not np.isfinite(out[numeric].to_numpy()).all() or
            (out[numeric]<0).any().any() or (out.annual_grid_MWh<=0).any() or
            (out.land_ha<=0).any()):
        raise ValueError("physical nonnegative finite inputs required")
    metrics = [financial(e,c,o,tariff) for e,c,o in
               out[["annual_grid_MWh","capex_USD","opex_USD"]].itertuples(index=False, name=None)]
    out[["npv_USD","lcoe_USD_MWh"]] = np.asarray(metrics)
    out["feasible"] = (out.land_ha<=land_limit)&(out.capex_USD<=capex_limit)
    out["pareto"] = False
    mask = out.feasible
    if mask.any():
        f = np.column_stack([-out.loc[mask,"npv_USD"], out.loc[mask,"land_ha"]])
        out.loc[mask,"pareto"] = pareto_mask(f)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path, default=Path("outputs/ch31_optimization/pvsyst_screen.csv"))
    parser.add_argument("--tariff", type=float, default=65.)
    args = parser.parse_args()
    result = screen(pd.read_csv(args.input), tariff=args.tariff)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False)
    print(result.to_string(index=False))


if __name__ == "__main__":
    main()
