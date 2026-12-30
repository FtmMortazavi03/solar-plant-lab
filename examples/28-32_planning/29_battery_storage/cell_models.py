"""
File: cell_models.py
Creator: Fatemehsadat Mortazavi
Purpose: Illustrate equivalent-circuit, thermal and uncalibrated capacity fade.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from solar_plant_lab.storage import ecm_step, thermal_step, illustrative_soh
from solar_plant_lab.runner import export_result

if __name__ == "__main__":
    folder = Path("outputs/ch29_battery_storage")
    soc, polarization, temp = .75, 0.0, 25.0
    rows = []
    for second in range(10, 601, 10):
        current = 50 if second <= 300 else 0
        # Constant OCV is used only to isolate the transient RC response.
        soc, polarization, voltage = ecm_step(soc, polarization, current,
            100, 3.3, .002, .003, 5000, 10)
        # Example cell heat: series resistance plus RC branch dissipation,
        # approximated using the newly evaluated polarization voltage.
        heat = current**2*.002+polarization**2/.003
        temp = thermal_step(temp, 25, heat, 1.5, 800, 10)
        rows.append(dict(time_s=second, current_A=current, soc=soc,
                         voltage_V=voltage, cell_temperature_C=temp))
    export_result(pd.DataFrame(rows), "time_s", "voltage_V", folder,
                  "cell_ecm", "Illustrative current-pulse equivalent circuit")
    years = np.arange(16)
    export_result(pd.DataFrame(dict(year=years, EFC=292*years,
        SOH=illustrative_soh(years, 292*years))), "year", "SOH", folder,
        "capacity_fade", "Uncalibrated capacity-fade illustration")
