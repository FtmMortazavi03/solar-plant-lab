"""
File: compare_pvsyst.py
Creator: Fatemehsadat Mortazavi
Purpose: Compare monthly model energy with user-normalized PVsyst results.

No native PVsyst format is assumed. Matching weather, equipment, timestamps,
meter boundary and losses must be established independently.
"""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd


def compare(model, reference):
    """Return monthly differences and annual signed bias against a reference.

    Both tables contain exactly months 1..12 and energy_MWh. Reference must
    be a comparable model or observation; agreement is not field validation.
    """
    frames=[]
    for frame in (model,reference):
        f=frame[["month","energy_MWh"]].apply(pd.to_numeric,errors="raise").sort_values("month")
        if (not np.array_equal(f.month,np.arange(1,13)) or
            not np.isfinite(f.energy_MWh).all() or (f.energy_MWh<0).any()):
            raise ValueError("expected twelve nonnegative monthly totals")
        frames.append(f.reset_index(drop=True))
    out=pd.DataFrame(dict(month=frames[0].month,model_MWh=frames[0].energy_MWh,
                          reference_MWh=frames[1].energy_MWh))
    out["signed_error_MWh"]=out.model_MWh-out.reference_MWh
    out["relative_error_pct"]=100*out.signed_error_MWh/out.reference_MWh.replace(0,np.nan)
    if out.reference_MWh.sum()<=0:
        raise ValueError("positive reference annual energy required")
    summary=dict(annual_bias_pct=100*out.signed_error_MWh.sum()/out.reference_MWh.sum(),
        monthly_MAE_MWh=out.signed_error_MWh.abs().mean(),
        monthly_RMSE_MWh=np.sqrt(np.mean(out.signed_error_MWh**2)))
    return out,summary


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model",type=Path)
    parser.add_argument("reference",type=Path)
    parser.add_argument("--output",type=Path,default=Path("outputs/ch32_capstone/monthly_comparison.csv"))
    args=parser.parse_args()
    out,summary=compare(pd.read_csv(args.model),pd.read_csv(args.reference))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    out.to_csv(args.output,index=False)
    print(summary)


if __name__=="__main__":
    main()
