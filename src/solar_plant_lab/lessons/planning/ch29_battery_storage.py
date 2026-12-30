"""
File: ch29_battery_storage.py
Creator: Fatemehsadat Mortazavi
Purpose: Compare AC-coupled PV-BESS dispatch, sizing and economics.

Inputs are synthetic and not measured site conditions or commercial tariffs.
The technical simulation repeats for the simplified economic horizon.
"""

import numpy as np
import pandas as pd

from solar_plant_lab.finance import npv
from solar_plant_lab.lessons.operations.ch27_reliability import reference_profile
from solar_plant_lab.storage import Battery, no_storage, optimal_dispatch, rule_dispatch, summarize

EXPORT_MW = 6.0
WEAR_USD_MWH = 2.0
YEARS = 15
RATE = 0.08


def profiles():
    """Reuse the chapter 27 AC power profile and define illustrative TOU prices."""
    pv = reference_profile()*10/1000  # 10 identical inverter blocks, kW -> MW.
    h = np.arange(len(pv)) % 24
    price = np.where((h >= 17) & (h < 23), 130.0, np.where((h >= 8) & (h < 17), 40.0, 60.0))
    return pv, price, h


def scenarios():
    """Return no-storage, causal surplus-only rule, and optimal dispatch."""
    pv, price, h = profiles()
    b = Battery()
    baseline = no_storage(pv, price, EXPORT_MW)
    rule = rule_dispatch(pv, price, EXPORT_MW, b, (h>=17)&(h<23), wear=WEAR_USD_MWH)
    opt = optimal_dispatch(pv, price, EXPORT_MW, b, wear=WEAR_USD_MWH)
    # Equal terminal energy is required to compare annual exports/revenue fairly.
    assert abs(rule.stored_end_MWh.iloc[-1]-rule.stored_start_MWh.iloc[0]) < 1e-7
    return {"no_storage": baseline, "surplus_rule": rule, "optimal": opt}


def financial_summary(frame, baseline, b):
    """Incremental pre-tax NPV and simple LCOS, including charging opportunity cost.

    CAPEX is assumed to be 180 USD/kWh + 120 USD/kW; fixed O&M is 1.5% of
    CAPEX annually. The annual profiles repeat, with no fade or replacement.
    Charging opportunity cost per hour is the displaced direct PV export,
    after first assigning available PV to charging. This is equivalent to
    allocating all non-curtailed charging against baseline direct sales.
    """
    capex = b.energy_MWh*180_000+b.power_MW*120_000
    opex = .015*capex
    delta = frame.revenue_USD.sum()-baseline.revenue_USD.sum()
    wear = frame.variable_wear_USD.sum()
    annual_increment = delta-wear-opex
    # In this no-grid-charge model, surplus over the export cap is free at
    # the margin; remaining PV charging forgoes baseline direct sales.
    surplus = np.maximum(0, frame.pv_MW-baseline.export_MW)
    foregone = np.maximum(0, frame.charge_MW-surplus)
    opportunity = float((foregone*frame.price_USD_per_MWh).sum())
    discharge = frame.discharge_MW.sum()
    pv_cost = capex+npv(RATE, [0]+[opex+wear+opportunity]*YEARS)
    pv_discharge = npv(RATE, [0]+[discharge]*YEARS)
    return dict(capex_USD=capex, fixed_opex_USD_per_year=opex,
        incremental_revenue_USD_per_year=delta, charge_opportunity_USD_per_year=opportunity,
        net_increment_USD_per_year=annual_increment,
        incremental_NPV_USD=npv(RATE, [-capex]+[annual_increment]*YEARS),
        LCOS_USD_per_MWh=pv_cost/pv_discharge if pv_discharge > 0 else np.nan)


def study():
    """Default chapter: compare representative operating strategies."""
    results = scenarios()
    base = results["no_storage"]
    rows = []
    for name, f in results.items():
        b = Battery(0, 0) if name == "no_storage" else Battery()
        rows.append(dict(strategy=name, **summarize(f, b), **financial_summary(f, base, b)))
    return pd.DataFrame(rows), "strategy", "revenue_USD"


def sizing_sweep():
    """Discrete joint power/energy sizing with the same daily-cyclic LP."""
    pv, price, _ = profiles()
    base = no_storage(pv, price, EXPORT_MW)
    rows = []
    for power, energy in [(0,0), (1,2), (2,4), (2,8), (3,6), (3,12),
                          (4,8), (4,12), (4,16), (6,24)]:
        b = Battery(energy, power)
        f = base if power == 0 else optimal_dispatch(pv, price, EXPORT_MW, b, wear=WEAR_USD_MWH)
        rows.append(dict(power_MW=power, capacity_MWh=energy,
                         **summarize(f, b), **financial_summary(f, base, b)))
    return pd.DataFrame(rows)
