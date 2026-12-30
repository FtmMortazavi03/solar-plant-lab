"""
File: download_nasa.py
Creator: Fatemehsadat Mortazavi
Purpose: Explicit opt-in live NASA POWER downloader; optional network example.

Educational implementation; see docs/ for assumptions and provenance.
"""

import argparse
import json
from pathlib import Path
from solar_plant_lab.weather import nasa_power


def main():
    """Request weather data and retain unmodified provider metadata."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--latitude", type=float, default=31.9)
    parser.add_argument("--longitude", type=float, default=54.4)
    parser.add_argument("--start", default="20250101")
    parser.add_argument("--end", default="20251231")
    parser.add_argument("--output", default="data/raw/nasa_power")
    args = parser.parse_args()
    df, payload = nasa_power(args.latitude, args.longitude, args.start, args.end)
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    df.to_csv(out / "hourly.csv")
    (out / "response.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(df.isna().sum())


if __name__ == "__main__":
    main()
