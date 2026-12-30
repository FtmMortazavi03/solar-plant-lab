"""
File: pvlib_crosscheck.py
Creator: Fatemehsadat Mortazavi
Purpose: Independently compare isotropic POA and PVWatts DC implementations.

Optional pvlib example; identical synthetic physics inputs do not constitute
empirical validation. Install the pvlib extra before using this script.
"""

import numpy as np
import pandas as pd
import pvlib

from solar_plant_lab.physics import dc_power, poa_isotropic
from solar_plant_lab.runner import export_result
from solar_plant_lab.weather import synthetic_year


def study():
    """Compare two implementations on daytime synthetic inputs.

    Returns
    -------
    pandas.DataFrame
        Hourly POA [W/m²] and DC power [kW], with implementation differences.
    """
    w = synthetic_year()
    w = w.loc[w.u > 0].copy()
    zenith = np.rad2deg(np.arccos(np.clip(w.u, -1, 1)))
    azimuth = np.rad2deg(np.arctan2(w.e, w.n)) % 360
    local = poa_isotropic(w.dni, w.dhi, w.ghi, (w.e, w.n, w.u), 30, 180)
    reference = pvlib.irradiance.get_total_irradiance(
        surface_tilt=30,
        surface_azimuth=180,
        solar_zenith=zenith,
        solar_azimuth=azimuth,
        dni=w.dni,
        ghi=w.ghi,
        dhi=w.dhi,
        albedo=0.2,
        model="isotropic",
    )["poa_global"]
    local_dc = dc_power(1000, local, 40, -0.003)
    ref_dc = pvlib.pvsystem.pvwatts_dc(reference, 40, 1000, -0.003)
    np.testing.assert_allclose(local, reference, atol=1e-8)
    np.testing.assert_allclose(local_dc, ref_dc, atol=1e-8)
    return pd.DataFrame(
        dict(
            day=w.day,
            solar_hour=w.solar_hour,
            local_POA_W_m2=local,
            pvlib_POA_W_m2=reference,
            local_DC_kW=local_dc,
            pvlib_DC_kW=ref_dc,
        )
    )


if __name__ == "__main__":
    export_result(
        study(),
        "local_POA_W_m2",
        "pvlib_POA_W_m2",
        "outputs/ch14_transposition",
        "pvlib_crosscheck",
    )
