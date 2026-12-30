"""
File: transient_pcm.py
Creator: Fatemehsadat Mortazavi
Purpose: Lumped transient module/PCM enthalpy illustration; reconstructed.

Educational implementation; see docs/ for assumptions and provenance.
"""

from pathlib import Path
import numpy as np
import pandas as pd
from solar_plant_lab.runner import export_result


def simulate(with_pcm):
    """Integrate a lumped sensible/latent heat balance using explicit Euler.

    Parameters
    ----------
    with_pcm : bool
        Include illustrative perfectly coupled PCM heat capacity.

    Returns
    -------
    pandas.DataFrame
        Time, irradiance, temperature and energy-balance residual.
    """
    dt = 10.0  # s; sufficiently small for this simplified capacity/conductance
    t = np.arange(0, 12 * 3600 + dt, dt)
    g = 900 * np.sin(np.pi * t / t[-1])
    ta = 30.0
    u = 25.0  # W/m²/K
    c_module = 12000.0  # J/m²/K
    c_pcm = 6000.0 if with_pcm else 0.0
    latent = 300000.0 if with_pcm else 0.0  # J/m²
    melt_low, melt_high = 39.0, 43.0
    T = np.empty(len(t))
    T[0] = ta
    balance = np.zeros(len(t))
    for k in range(len(t) - 1):
        heat = 0.9 * (1 - 0.22) * g[k] - u * (T[k] - ta)

        # Piecewise-linear enthalpy inversion handles crossing the melt interval.
        def enthalpy(temp):
            return (c_module + c_pcm) * (temp - ta) + latent * np.clip(
                (temp - melt_low) / (melt_high - melt_low), 0, 1
            )

        target = enthalpy(T[k]) + heat * dt
        h_low = (c_module + c_pcm) * (melt_low - ta)
        h_high = (c_module + c_pcm) * (melt_high - ta) + latent
        if target < h_low:
            T[k + 1] = ta + target / (c_module + c_pcm)
        elif target <= h_high:
            T[k + 1] = melt_low + (target - h_low) / (
                c_module + c_pcm + latent / (melt_high - melt_low)
            )
        else:
            T[k + 1] = ta + (target - latent) / (c_module + c_pcm)
        balance[k + 1] = enthalpy(T[k + 1]) - enthalpy(T[k]) - heat * dt
    return pd.DataFrame(
        dict(hour=t / 3600, irradiance_W_m2=g, temperature_C=T, residual_J_m2=balance)
    )


if __name__ == "__main__":
    plain = simulate(False)
    pcm = simulate(True)
    plain["PCM_C"] = pcm.temperature_C
    plain["PCM_balance_J_m2"] = pcm.residual_J_m2
    export_result(
        plain,
        "hour",
        "PCM_C",
        Path("outputs/ch07_thermal_models"),
        "transient_pcm",
        "Illustrative lumped PCM temperature",
    )
