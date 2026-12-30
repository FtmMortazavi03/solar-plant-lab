"""
File: physics.py
Creator: Fatemehsadat Mortazavi
Purpose: Reusable physical models with explicit units and sign conventions.

Educational implementation; see docs/ for assumptions and provenance.
"""

from __future__ import annotations

import numpy as np
from scipy.optimize import brentq

Q = 1.602176634e-19  # Elementary charge [C]
K = 1.380649e-23  # Boltzmann constant [J/K]
H = 6.62607015e-34  # Planck constant [J s]
C = 299792458.0  # Vacuum speed of light [m/s]


def energy_kwh(power_kw, interval_h):
    """Integrate interval-mean power [kW] into energy [kWh].

    Parameters
    ----------
    power_kw : array_like
        Interval-average power. Positive denotes export.
    interval_h : float or array_like
        Positive interval durations in hours.

    Returns
    -------
    float
        Sum of interval energies; NaNs are rejected.
    """
    p = np.asarray(power_kw, dtype=float)
    dt = np.asarray(interval_h, dtype=float)
    if not np.all(np.isfinite(p)) or not np.all(np.isfinite(dt)) or np.any(dt <= 0):
        raise ValueError("Finite power and positive durations required.")
    return float(np.sum(p * dt))


def sun_vector(latitude_deg, day, solar_hour):
    """Calculate approximate ENU solar unit vector.

    Parameters
    ----------
    latitude_deg : float
        Latitude, north positive [degrees].
    day : array_like
        Day of non-leap year, 1..365.
    solar_hour : array_like
        Local apparent solar time, NOT civil clock time [hours].

    Returns
    -------
    tuple of ndarray
        East, north, up components. Approximate declination model.
    """
    phi = np.deg2rad(latitude_deg)
    delta = np.deg2rad(23.45 * np.sin(2 * np.pi * (np.asarray(day) + 284) / 365))
    omega = np.deg2rad(15 * (np.asarray(solar_hour) - 12))
    east = -np.cos(delta) * np.sin(omega)
    north = np.cos(phi) * np.sin(delta) - np.sin(phi) * np.cos(delta) * np.cos(omega)
    up = np.sin(phi) * np.sin(delta) + np.cos(phi) * np.cos(delta) * np.cos(omega)
    return east, north, up


def poa_isotropic(dni, dhi, ghi, enu, tilt_deg, azimuth_deg, albedo=0.2):
    """Transpose irradiance with the isotropic sky assumption.

    Parameters
    ----------
    dni, dhi, ghi : array_like
        Direct normal, diffuse horizontal, global horizontal [W/m²].
    enu : tuple
        Solar east, north and up unit-vector components.
    tilt_deg : float or array_like
        Tilt from horizontal [degrees].
    azimuth_deg : float
        Array azimuth clockwise from true north [degrees]; south=180.
    albedo : float
        Ground reflectivity, between zero and one.

    Returns
    -------
    ndarray
        Plane-of-array irradiance [W/m²], without shading or IAM.
    """
    if not 0 <= albedo <= 1:
        raise ValueError("Albedo must be in [0, 1].")
    beta, az = np.deg2rad(tilt_deg), np.deg2rad(azimuth_deg)
    e, n, u = enu
    dot = e * np.sin(beta) * np.sin(az) + n * np.sin(beta) * np.cos(az) + u * np.cos(beta)
    return (
        np.asarray(dni) * np.maximum(0, dot) * (u > 0)
        + np.asarray(dhi) * (1 + np.cos(beta)) / 2
        + albedo * np.asarray(ghi) * (1 - np.cos(beta)) / 2
    )


def faiman(irradiance, ambient_c, wind_ms, u0=25.0, u1=6.84):
    """Estimate steady module temperature.

    Parameters
    ----------
    irradiance : array_like
        POA irradiance [W/m²].
    ambient_c, wind_ms : array_like
        Ambient temperature [°C], wind speed [m/s] at model reference height.
    u0, u1 : float
        Heat transfer coefficients [W/m²/K], [W/m²/K/(m/s)].

    Returns
    -------
    ndarray
        Module temperature [°C]; not necessarily junction temperature.
    """
    if u0 <= 0 or u1 < 0 or np.any(np.asarray(wind_ms) < 0):
        raise ValueError("Nonphysical thermal coefficient or wind.")
    return np.asarray(ambient_c) + np.asarray(irradiance) / (u0 + u1 * np.asarray(wind_ms))


def dc_power(p_stc_kw, irradiance, cell_c, gamma=-0.003):
    """Compute first-order temperature-corrected MPP power.

    Parameters
    ----------
    p_stc_kw : float
        DC nameplate [kWp].
    irradiance, cell_c : array_like
        Effective irradiance [W/m²], cell temperature [°C].
    gamma : float
        Relative power coefficient [1/K], typically negative.

    Returns
    -------
    ndarray
        Nonnegative DC power [kW]; no detailed I–V or low-light model.
    """
    return (
        p_stc_kw
        * np.maximum(0, np.asarray(irradiance))
        / 1000
        * np.maximum(0, 1 + gamma * (np.asarray(cell_c) - 25))
    )


def inverter(dc_kw, ac_rating_kw, efficiency=0.98):
    """Apply constant conversion efficiency and hard AC power limit.

    Parameters
    ----------
    dc_kw : array_like
        DC MPP input [kW].
    ac_rating_kw : float
        AC active-power ceiling [kW].
    efficiency : float
        Constant fractional conversion efficiency.

    Returns
    -------
    tuple of ndarray
        AC output, clipping loss, conversion loss [kW].
    """
    if ac_rating_kw <= 0 or not 0 < efficiency <= 1 or np.any(np.asarray(dc_kw) < 0):
        raise ValueError("Invalid inverter input.")
    raw = np.asarray(dc_kw) * efficiency
    ac = np.minimum(raw, ac_rating_kw)
    return ac, raw - ac, np.asarray(dc_kw) - raw


def single_diode(voltage_v, iph_a=9.0, i0_a=1e-10, rs_ohm=0.35, rsh_ohm=500.0, a_v=1.8):
    """Solve implicit single-diode equation at specified terminal voltages.

    Parameters
    ----------
    voltage_v : array_like
        Nonnegative terminal voltage [V].
    iph_a, i0_a : float
        Photocurrent and saturation current [A].
    rs_ohm, rsh_ohm : float
        Series and shunt resistances [ohm].
    a_v : float
        Modified diode voltage n*N_s*k*T/q [V].

    Returns
    -------
    ndarray
        Terminal current [A]; negative values beyond Voc are allowed.
    """
    if min(iph_a, i0_a, rsh_ohm, a_v) <= 0 or rs_ohm < 0:
        raise ValueError("Invalid diode parameters.")

    def solve(v):
        # The residual increases monotonically with terminal current.
        def residual(i):
            x = (v + i * rs_ohm) / a_v
            return i - iph_a + i0_a * np.expm1(np.clip(x, -700, 700)) + (v + i * rs_ohm) / rsh_ohm

        lower = -max(iph_a, 1.0)
        while residual(lower) > 0:
            lower *= 2
        return brentq(residual, lower, iph_a)

    v = np.asarray(voltage_v, dtype=float)
    return np.array([solve(x) for x in v.ravel()]).reshape(v.shape)


def two_diode(voltage_v, iph=9.0, i01=1e-10, i02=1e-6, rs=0.35, rsh=500.0, a1=1.8, a2=3.6):
    """Solve two-diode current with two exponential recombination terms.

    Parameters
    ----------
    voltage_v : array_like
        Terminal voltage [V].
    iph, i01, i02 : float
        Photocurrent, saturation currents [A].
    rs, rsh : float
        Series and shunt resistance [ohm].
    a1, a2 : float
        Modified diode voltages [V].

    Returns
    -------
    ndarray
        Terminal current [A].
    """
    if min(iph, i01, i02, rsh, a1, a2) <= 0 or rs < 0:
        raise ValueError("Invalid diode parameters.")

    def solve(v):
        def residual(i):
            z = v + i * rs
            return (
                i
                - iph
                + i01 * np.expm1(np.clip(z / a1, -700, 700))
                + i02 * np.expm1(np.clip(z / a2, -700, 700))
                + z / rsh
            )

        lower = -max(iph, 1.0)
        while residual(lower) > 0:
            lower *= 2
        return brentq(residual, lower, iph)

    v = np.asarray(voltage_v, dtype=float)
    return np.array([solve(x) for x in v.ravel()]).reshape(v.shape)


def voltage_temperature(v_ref, beta_rel, temperature_c):
    """Correct a reference voltage for temperature.

    Parameters
    ----------
    v_ref, beta_rel : float
        STC voltage [V] and relative temperature coefficient [1/K].
    temperature_c : array_like
        Cell temperature [°C].

    Returns
    -------
    ndarray
        Corrected voltage [V].
    """
    return v_ref * (1 + beta_rel * (np.asarray(temperature_c) - 25))
