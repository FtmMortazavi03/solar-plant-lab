"""
File: sizing_economics.py
Creator: Fatemehsadat Mortazavi
Purpose: Export discrete battery power/energy sizing and illustrative economics.
"""

from pathlib import Path

from solar_plant_lab.lessons.planning.ch29_battery_storage import sizing_sweep
from solar_plant_lab.runner import export_result

if __name__ == "__main__":
    folder = Path("outputs/ch29_battery_storage")
    data = sizing_sweep()
    # Row labels display both dimensions (capacity alone is not a unique design).
    data["design"] = data.power_MW.astype(str)+" MW / "+data.capacity_MWh.astype(str)+" MWh"
    export_result(data, "design", "incremental_NPV_USD", folder,
                  "sizing_economics", "Hypothetical incremental battery economics")
    print(data.to_string(index=False))
