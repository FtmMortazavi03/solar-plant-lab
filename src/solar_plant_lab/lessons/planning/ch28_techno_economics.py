"""
File: ch28_techno_economics.py
Creator: Fatemehsadat Mortazavi
Purpose: Reproduce synthetic cash-flow, risk and DC/AC sizing experiments.
"""

from dataclasses import replace

import numpy as np
import pandas as pd

from solar_plant_lab.finance import Project, breakeven_ppa, cash_flows, crf, metrics


def study():
    """Default chapter study: annual nominal project and equity cash flows."""
    return cash_flows(Project()), "year", "project_CF_USD"


def energy_profile(ratio):
    """Chapter 27 synthetic weather, reused for 10 MW AC with variable DC rating."""
    if not np.isfinite(ratio) or ratio <= 0:
        raise ValueError("Positive DC/AC ratio required.")
    rng = np.random.default_rng(27)
    time = np.arange(8760)+0.5
    day = (time//24).astype(int)
    hour = time % 24
    g = 1000*np.maximum(0, np.sin(np.pi*(hour-6)/12))
    g *= (0.83+0.16*np.sin(2*np.pi*(day-80)/365))*rng.uniform(0.6, 1.05, 365)[day]
    tc = 24+7*np.sin(2*np.pi*(day-80)/365)+0.028*g
    raw = 10000*ratio*g/1000*(1-0.0035*(tc-25))*0.96
    clipped = np.minimum(10000, raw)
    return clipped.sum()/1000, 1-clipped.sum()/raw.sum()


def sizing_sweep():
    """Evaluate integer-grid DC/AC scenarios, not a continuous global optimum."""
    rows = []
    for ratio in [1.0, 1.1, 1.2, 1.25, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8]:
        energy, clipping = energy_profile(ratio)
        dc_mw = 10*ratio
        p = replace(Project(), energy_mwh=energy, capex=2_625_000+550_000*dc_mw,
                    opex=80_000+8_000*dc_mw)
        rows.append(dict(dc_ac_ratio=ratio, dc_MWp=dc_mw, clipping_fraction=clipping,
                         energy_MWh=energy*p.availability, capex_USD=p.capex, **metrics(p)))
    return pd.DataFrame(rows)


def sensitivity():
    """One-at-a-time ±10% relative changes, holding all other inputs fixed."""
    p = Project()
    base = metrics(p)["project_NPV_USD"]
    rows = []
    for name in ("energy_mwh", "capex", "opex", "ppa", "project_rate", "degradation"):
        for multiplier in (0.9, 1.1):
            new = replace(p, **{name: getattr(p, name)*multiplier})
            value = metrics(new)["project_NPV_USD"]
            rows.append(dict(parameter=name, multiplier=multiplier,
                             project_NPV_USD=value, change_USD=value-base))
    return pd.DataFrame(rows)


def monte_carlo(n=5000, seed=28):
    """Independent illustrative uncertainties, not fitted probability distributions.

    Common energy error persists across years; annual weather shocks fluctuate
    independently. Lognormal multipliers have unit mean and specified CV.
    Debt amounts follow capex, with term/rate fixed. Availability is deterministic.
    """
    if not isinstance(n, (int, np.integer)) or n < 2:
        raise ValueError("At least two trials required.")
    p = Project()
    rng = np.random.default_rng(seed)

    def multiplier(cv, shape):
        sigma = np.sqrt(np.log1p(cv**2))
        return rng.lognormal(-sigma**2/2, sigma, size=shape)

    t = np.arange(1, p.years+1)[None, :]
    energy_factor = multiplier(0.05, (n, 1))
    weather = multiplier(0.04, (n, p.years))
    capex = p.capex*multiplier(0.10, (n, 1))
    opex = p.opex*multiplier(0.10, (n, 1))*(1+p.inflation)**(t-1)
    tariff = p.ppa*multiplier(0.08, (n, 1))*(1+p.tariff_growth)**(t-1)
    degradation = rng.triangular(0.003, 0.005, 0.008, (n, 1))
    energy = p.energy_mwh*p.availability*energy_factor*weather*(1-degradation)**(t-1)
    ebitda = energy*tariff-opex
    dep = (capex/p.depreciation_years)*(t <= p.depreciation_years)
    repl = (t == p.replacement_year)*p.replacement_cost*(1+p.inflation)**(t-1)
    closure = (t == p.years)*(p.decommissioning_cost-p.salvage_value)*(1+p.inflation)**(t-1)
    debt = capex[:, 0]*p.debt_fraction
    payment = debt*crf(p.debt_rate, p.debt_term)
    remaining = debt.copy()
    dscr = np.full((n, p.debt_term), np.nan)
    eq_cf = ebitda.copy()
    for i in range(p.years):
        interest = remaining*p.debt_rate
        service = payment if i < p.debt_term else np.zeros(n)
        if i == p.debt_term-1:
            service = remaining+interest
        remaining = np.maximum(remaining-(service-interest), 0)
        tax = np.maximum(ebitda[:, i]-dep[:, i]-interest, 0)*p.tax_rate
        cfads = ebitda[:, i]-tax-repl[0, i]-closure[0, i]
        eq_cf[:, i] = cfads-service
        if i < p.debt_term:
            dscr[:, i] = cfads/service
    cf = ebitda-np.maximum(ebitda-dep, 0)*p.tax_rate-repl-closure
    return pd.DataFrame(dict(year1_energy_MWh=energy[:, 0],
        project_NPV_USD=-capex[:, 0]+np.sum(cf/(1+p.project_rate)**t, axis=1),
        equity_NPV_USD=-capex[:, 0]*(1-p.debt_fraction)+np.sum(eq_cf/(1+p.equity_rate)**t, axis=1),
        min_DSCR=np.min(dscr, axis=1)))


def risk_summary(frame):
    """Quantiles use lower-tail q10 for P90 exceedance energy."""
    return pd.DataFrame({"metric": ["year1_energy_P50_MWh", "year1_energy_P90_MWh",
        "project_NPV_q10_USD", "project_NPV_q50_USD", "project_NPV_q90_USD",
        "prob_project_NPV_negative", "min_DSCR_q10", "min_DSCR_q50", "prob_min_DSCR_below_1"],
        "value": [frame.year1_energy_MWh.quantile(.5), frame.year1_energy_MWh.quantile(.1),
        *frame.project_NPV_USD.quantile([.1, .5, .9]), (frame.project_NPV_USD<0).mean(),
        *frame.min_DSCR.quantile([.1, .5]), (frame.min_DSCR<1).mean()]})


def base_summary():
    """One-row deterministic metric table, with a year-one break-even tariff."""
    p = Project()
    return pd.DataFrame([dict(**metrics(p), breakeven_PPA_USD_per_MWh=breakeven_ppa(p))])
