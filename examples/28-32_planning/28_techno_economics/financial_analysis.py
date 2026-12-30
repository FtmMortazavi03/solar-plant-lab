"""
File: financial_analysis.py
Creator: Fatemehsadat Mortazavi
Purpose: Export deterministic project metrics, sensitivity and sizing cases.
"""

from pathlib import Path

from solar_plant_lab.lessons.planning.ch28_techno_economics import base_summary, sensitivity, sizing_sweep
from solar_plant_lab.runner import export_result

if __name__ == "__main__":
    folder = Path("outputs/ch28_techno_economics")
    folder.mkdir(parents=True, exist_ok=True)
    base_summary().to_csv(folder/"base_summary.csv", index=False)
    sensitivity().to_csv(folder/"sensitivity.csv", index=False)
    export_result(sizing_sweep(), "dc_ac_ratio", "project_NPV_USD", folder,
                  "sizing_sweep", "Synthetic DC/AC sizing and project NPV")
    print(base_summary().to_string(index=False))
