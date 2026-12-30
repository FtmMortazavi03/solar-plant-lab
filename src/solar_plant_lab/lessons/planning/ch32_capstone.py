"""
File: ch32_capstone.py
Creator: Fatemehsadat Mortazavi
Purpose: End-to-end concept screening and monthly energy study.
"""

from solar_plant_lab.capstone import synthetic_weather, screen_designs, selected_design, hourly_energy


def study():
    """Return twelve monthly grid energy totals for the selected design."""
    weather=synthetic_weather()
    grid=screen_designs(weather)
    des,_=selected_design(grid)
    hourly=hourly_energy(des,weather)
    monthly=hourly.groupby("month",as_index=False).agg(energy_MWh=("grid_MW","sum"),
        poa_kWh_m2=("poa_unshaded_Wm2",lambda x:x.sum()/1000))
    return monthly,"month","energy_MWh"
