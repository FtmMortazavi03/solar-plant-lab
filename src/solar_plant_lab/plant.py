"""
File: plant.py
Creator: Fatemehsadat Mortazavi
Purpose: Chapter 23 simplified 20.11776 MWp utility-scale case.

Educational implementation; see docs/ for assumptions and provenance.
"""

import numpy as np
from .weather import synthetic_year


def utility_case(mode="track", backtrack=True, pitch=6.0, albedo=0.25, phi=0.8, cap_kw=15000.0):
    """Simulate a synthetic year for the course's utility-scale case.

    Parameters
    ----------
    mode : str
        "track" (horizontal north-south tracker) or "fixed" (south, 30 deg).
    backtrack : bool
        Idealized level-ground geometric backtracking.
    pitch : float
        Inter-row spacing [m]; geometry feasibility is separate.
    albedo, phi : float
        Ground reflectivity and rear electrical bifaciality [fraction].
    cap_kw : float
        Net point-of-connection export ceiling [kW].

    Returns
    -------
    dict
        Annual energy, losses, irradiation, maximum temperature/current,
        monthly exports and hourly export. Input data and optical multipliers
        are synthetic; no full I-V mismatch, wind stow or network load flow.
    """
    if (
        mode not in ("track", "fixed")
        or pitch <= 2.382
        or not 0 <= albedo <= 1
        or not 0 <= phi <= 1
        or cap_kw <= 0
    ):
        raise ValueError("Invalid plant parameters.")
    w = synthetic_year()
    e, n, u = (w[c].to_numpy() for c in ("e", "n", "u"))
    dni, dhi, ghi, ta = (w[c].to_numpy() for c in ("dni", "dhi", "ghi", "ambient_c"))
    sun = u > 0
    size = len(w)
    p0 = 52 * 24 * 26 * 0.620  # kWp installed DC
    gcr = 2.382 / pitch
    if mode == "track":
        true = np.where(sun, np.arctan2(e, u), 0)
        x = np.abs(np.cos(true)) / gcr
        corr = -np.sign(true) * np.arccos(np.clip(x, 0, 1))
        theta = np.clip(
            true + (np.where(x < 1, corr, 0) if backtrack else 0), -np.pi / 3, np.pi / 3
        )
        dot = e * np.sin(theta) + u * np.cos(theta)
        f = np.maximum(0, dot)
        shadow = np.where(
            sun,
            np.clip(
                1 - np.abs(np.cos(true)) / (gcr * np.maximum(np.cos(theta - true), 1e-8)), 0, 1
            ),
            0,
        )
        ct = np.cos(theta)
    else:
        theta = np.full(size, np.pi / 6)
        ct = np.cos(theta)
        dot = u * ct - n * np.sin(theta)
        f = np.maximum(0, dot)
        q = np.divide(np.maximum(u, 0), -n, out=np.zeros(size), where=n < 0)
        shadow = np.where(
            sun & (n < 0) & (dot > 0),
            np.clip((2.382 * 0.5 - (pitch - 2.382 * ct) * q) / (2.382 * (0.5 + q * ct)), 0, 1),
            0,
        )
    # Inter-row mean ground exposure and assumed rear optical coefficients.
    intercepted = np.clip(np.divide(gcr * np.abs(dot), u, out=np.zeros(size), where=sun), 0, 1)
    ground = dni * np.maximum(u, 0) * (1 - intercepted) + dhi * (1 - 0.15 * gcr)
    front0 = dni * f + dhi * (1 + ct) / 2 + albedo * ghi * (1 - ct) / 2
    front = (
        dni * f * (1 - shadow) + 0.95 * dhi * (1 + ct) / 2 + 0.85 * albedo * ground * (1 - ct) / 2
    )
    rear = (
        dni * np.maximum(-dot, 0) * (1 - shadow)
        + 0.85 * dhi * (1 - ct) / 2
        + 0.65 * albedo * ground * (1 + ct) / 2
    )
    gf = 0.97 * front
    gr = 0.95 * 0.97 * rear
    ge = gf + phi * gr
    tc = ta + 0.9 * (1 - 0.2295) * (gf + gr) / 29
    dc0 = p0 * ge / 1000 * np.maximum(0, 1 - 0.0029 * (tc - 25))
    dc = 0.99 * 0.99 * dc0
    voltage = 26 * 40.74 * np.maximum(0.5, 1 - 0.00335 * (tc - 25))
    istr = dc * 1000 / (52 * 24 * voltage)
    dc_lim = dc * np.minimum(1, 20 / np.maximum(istr, 1e-9))
    acpot = 0.985 * dc_lim
    derate = np.minimum(320, np.interp(ta, [30, 40, 50, 60], [352, 320, 295, 250]))
    ac = np.minimum(acpot, 52 * derate)

    def downstream(p):
        # Equivalent collection model at unity PF; no detailed load flow.
        lv = p - 0.006 * (p / 16640) * p
        tr = 13 * (1.6 + 12 * (lv / (13 * 1600)) ** 2)
        mv = lv - tr
        return mv - 0.003 * np.maximum(mv, 0) ** 2 / 16640

    net0 = downstream(ac)
    lo, hi = np.zeros(size), np.ones(size)
    for _ in range(32):
        m = (lo + hi) / 2
        ok = downstream(ac * m) <= cap_kw
        lo = np.where(ok, m, lo)
        hi = np.where(ok, hi, m)
    delivered = ac * np.where(net0 <= cap_kw, 1, lo)
    net = downstream(delivered)
    exp = np.maximum(net, 0)
    imp = np.maximum(-net, 0)
    daily = exp.reshape(365, 24).sum(axis=1)
    starts = np.r_[0, np.cumsum([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30])]
    monthly = np.add.reduceat(daily, starts) / 1000
    assert np.max(net) <= cap_kw + 1e-5
    assert np.allclose(net, exp - imp)
    return dict(
        export_MWh=exp.sum() / 1000,
        net_MWh=net.sum() / 1000,
        import_MWh=imp.sum() / 1000,
        GHI_kWh_m2=ghi.sum() / 1000,
        front_kWh_m2=front.sum() / 1000,
        rear_kWh_m2=rear.sum() / 1000,
        unshaded_front_kWh_m2=front0.sum() / 1000,
        effective_kWh_m2=ge.sum() / 1000,
        clipping_MWh=(acpot - ac).sum() / 1000,
        curtailment_MWh=(ac - delivered).sum() / 1000,
        current_limit_MWh=(dc - dc_lim).sum() / 1000,
        max_cell_temp_C=tc.max(),
        max_string_current_A=istr.max(),
        max_export_kW=exp.max(),
        monthly_MWh=monthly,
        hourly_export_kW=exp,
    )
