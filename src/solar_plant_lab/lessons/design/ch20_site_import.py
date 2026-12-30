"""
File: ch20_site_import.py
Creator: Fatemehsadat Mortazavi
Purpose: Site and weather import preparation. Reconstructed.

Educational implementation; see docs/ for assumptions and provenance.
"""

from solar_plant_lab.weather import synthetic_year


def study():
    """Run this deterministic educational study.

    Returns
    -------
    tuple
        Result dataframe with units in column labels, x column, y column.
        Synthetic inputs or illustrative assumptions; no operational certification.
    """
    # Export portable weather columns for review. Solar time is NOT a civil UTC timestamp.
    w = synthetic_year()
    return (
        w[["day", "solar_hour", "ghi", "dhi", "dni", "ambient_c", "wind_ms"]],
        "solar_hour",
        "ghi",
    )
