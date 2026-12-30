"""
File: monthly_energy.py
Creator: Fatemehsadat Mortazavi
Purpose: Reproduce chapter 23 monthly output from the baseline synthetic plant.

Educational implementation; see docs/ for assumptions and provenance.
"""

import pandas as pd
from solar_plant_lab.plant import utility_case
from solar_plant_lab.runner import export_result


if __name__ == "__main__":
    result = utility_case()
    monthly = pd.DataFrame(dict(month=range(1, 13), export_MWh=result["monthly_MWh"]))
    export_result(monthly, "month", "export_MWh", "outputs/ch23_utility_scale", "monthly_energy")
