"""
File: catalog.py
Creator: Fatemehsadat Mortazavi
Purpose: Map each delivered chapter to its executable study and provenance.
"""

CHAPTERS = {
    1: ("energy_power", "Energy and electrical power", "Reconstructed"),
    2: ("solar_radiation", "Solar radiation components and irradiation", "Reconstructed"),
    3: ("solar_geometry", "Solar geometry and sun position", "Reconstructed"),
    4: ("semiconductor", "Semiconductor and photovoltaic cell physics", "Reconstructed"),
    5: ("diode_models", "Single- and two-diode I–V and P–V curves", "Reconstructed"),
    6: ("array_design", "Modules, strings and array electrical design", "Reconstructed"),
    7: ("thermal_models", "NOCT, Faiman, PVsyst and transient cooling", "Reconstructed"),
    8: ("inverter_mppt", "Inverters, MPPT and DC/AC ratio", "Reconstructed"),
    9: ("string_matching", "String voltage/current and inverter matching", "Reconstructed"),
    10: ("cables_protection", "Cable losses and protection screening", "Reconstructed"),
    11: ("near_shading", "3D solar geometry and near shading", "Reconstructed"),
    12: ("grid_quality", "Grid connection and power factor", "Reconstructed"),
    13: ("weather_data", "Meteorological data and quality checks", "Reconstructed"),
    14: ("transposition", "Horizontal-to-plane irradiance transposition", "Reconstructed"),
    15: ("thermal_loss", "Temperature and thermal energy losses", "Reconstructed"),
    16: ("bypass_mismatch", "Bypass diodes and electrical mismatch", "Reconstructed"),
    17: ("loss_chain", "PV system loss chain", "Reconstructed"),
    18: ("performance", "Energy yield and performance indicators", "Reconstructed"),
    19: ("project_structure", "PVsyst project configuration and reproducibility", "Supplementary"),
    20: ("site_import", "Site and weather import preparation", "Reconstructed"),
    21: ("orientation", "Orientation and tilt optimization", "Reconstructed"),
    22: ("system_design", "Equipment selection and integer configuration", "Reconstructed"),
    23: (
        "utility_scale",
        "Utility-scale 20 MWp bifacial tracker case",
        "Adapted from available chapter",
    ),
    24: (
        "research_methods",
        "Research validation, sensitivity and optimization",
        "Adapted from available chapter",
    ),
    25: (
        "digital_twin",
        "Digital twin, intelligent monitoring and fault diagnosis",
        "Adapted from executed chapter",
    ),
    26: (
        "commissioning",
        "Commissioning, capacity and energy performance acceptance",
        "Adapted from available chapter",
    ),
    27: (
        "reliability",
        "Reliability engineering and maintenance optimization",
        "Adapted from available chapter",
    ),
    28: (
        "techno_economics",
        "Techno-economic analysis, financial risk and bankability",
        "Adapted from available chapter",
    ),
    29: (
        "battery_storage",
        "Battery energy storage, hybrid PV-BESS and energy management",
        "Adapted from available chapter",
    ),
    30: (
        "solar_forecasting",
        "Solar forecasting, machine learning and probabilistic prediction",
        "Adapted from available chapter",
    ),
    31: (
        "optimization",
        "Advanced optimization and multi-objective PV design",
        "Adapted from executed chapter",
    ),
    32: (
        "capstone",
        "Utility-scale solar plant capstone",
        "Adapted from executed chapter",
    ),
}


SECTIONS = {'foundations': (1, 7), 'systems': (8, 18), 'design': (19, 23), 'operations': (24, 27), 'planning': (28, 32)}


def lesson_path(number):
    """Resolve the import path for a chapter in its subject package."""
    slug = CHAPTERS[number][0]
    section = next(key for key, (lo, hi) in SECTIONS.items() if lo <= number <= hi)
    return f"solar_plant_lab.lessons.{section}.ch{number:02d}_{slug}"
