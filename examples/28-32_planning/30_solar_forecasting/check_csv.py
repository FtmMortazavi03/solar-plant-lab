"""
File: check_csv.py
Creator: Fatemehsadat Mortazavi
Purpose: Validate normalized UTC observations and genuinely as-issued forecasts.
"""

import argparse
from pathlib import Path

from solar_plant_lab.forecasting import read_hourly_csv

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("observations")
    parser.add_argument("forecasts")
    parser.add_argument("--horizon",type=int,required=True)
    parser.add_argument("--output",default="outputs/ch30_solar_forecasting/causal_features.csv")
    args=parser.parse_args()
    frame=read_hourly_csv(args.observations,args.forecasts,args.horizon)
    path=Path(args.output)
    path.parent.mkdir(parents=True,exist_ok=True)
    frame.to_csv(path,index=False)
    print(f"Validated {len(frame)} rows: {path}")
