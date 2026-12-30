"""
File: capstone.py
Creator: Fatemehsadat Mortazavi
Purpose: Integrated concept-level 10 MWac PV design, energy, finance and risk.

All equipment ratings, weather, loss coefficients, prices and distributions are
hypothetical. This module is NOT an executable construction design or a
validated PVsyst model. MW, MWh, USD, hectares, degrees Celsius are explicit.
"""

from dataclasses import dataclass, asdict
from itertools import product

import numpy as np
import pandas as pd

from solar_plant_lab.finance import irr, npv, payback
from solar_plant_lab.optimization import SCENARIOS, pareto_mask, row_shade_fraction, weather


@dataclass(frozen=True)
class Module:
    """Illustrative module ratings, not a vendor datasheet."""

    p_w: float = 550.
    voc_v: float = 49.8
    vmp_v: float = 41.5
    isc_a: float = 14.
    alpha_isc: float = .0005
    beta_voc: float = -.0028
    beta_vmp: float = -.003
    gamma_p: float = -.0035
    efficiency: float = .22
    max_system_v: float = 1500.


@dataclass(frozen=True)
class Inverter:
    """Illustrative inverter ratings; real manufacturer limits may differ."""

    ac_kw: float = 250.
    dc_nominal_max_kw: float = 400.
    max_v: float = 1500.
    mppt_min_v: float = 875.
    mppt_max_v: float = 1300.
    n_mppt: int = 12
    max_mppt_a: float = 45.
    max_mppt_isc_a: float = 60.
    max_strings_mppt: int = 3
    efficiency: float = .98


@dataclass(frozen=True)
class Design:
    """Equal strings, uniformly configured 40-inverter fixed-tilt field."""

    modules_series: int
    strings_inverter: int
    tilt_deg: float
    gcr: float
    n_inverters: int = 40

    def __post_init__(self):
        for n in (self.modules_series, self.strings_inverter, self.n_inverters):
            if not isinstance(n, (int, np.integer)) or n < 1:
                raise ValueError("positive integer equipment counts required")
        if not 0 <= self.tilt_deg < 90 or not 0 < self.gcr <= 1:
            raise ValueError("invalid tilt or GCR")


def electrical(design, module=Module(), inverter=Inverter(), cold=-10., hot=75.):
    """Return aggregate capacities, balanced MPPT loading and screening margins.

    Temperature endpoints are cell design assumptions, NOT measured air extrema.
    Example voltage tolerance = +2%; operating current multiplier = 1.10;
    short-circuit design factor = 1.25 at hot cell temperature. These are
    project assumptions, not universal regulatory sizing factors.
    """
    ns, nsp, ni = design.modules_series, design.strings_inverter, design.n_inverters
    q, r = divmod(nsp, inverter.n_mppt)
    allocation = (q+1,)*r + (q,)*(inverter.n_mppt-r)
    nmax = max(allocation)
    voc_cold = ns*module.voc_v*(1+module.beta_voc*(cold-25))*1.02
    vmp_hot = ns*module.vmp_v*(1+module.beta_vmp*(hot-25))
    vmp_cold = ns*module.vmp_v*(1+module.beta_vmp*(cold-25))
    imp = nmax*(module.p_w/module.vmp_v)*1.10
    isc = nmax*module.isc_a*(1+module.alpha_isc*(hot-25))*1.25
    dc_per_inv = ns*nsp*module.p_w/1000
    ac = ni*inverter.ac_kw/1000
    dc = ni*dc_per_inv/1000
    land = 1.15*dc*1000/module.efficiency/design.gcr/10000
    margins = {
        "voc_margin_V": min(module.max_system_v, inverter.max_v)-voc_cold,
        "mppt_lower_margin_V": vmp_hot-inverter.mppt_min_v,
        "mppt_upper_margin_V": inverter.mppt_max_v-vmp_cold,
        "mppt_current_margin_A": inverter.max_mppt_a-imp,
        "mppt_isc_margin_A": inverter.max_mppt_isc_a-isc,
        "dc_power_margin_kW": inverter.dc_nominal_max_kw-dc_per_inv,
        "strings_port_margin": inverter.max_strings_mppt-nmax,
    }
    return dict(total_modules=ns*nsp*ni, total_strings=nsp*ni, dc_MWp=dc,
                ac_MW=ac, ratio=dc/ac, land_ha=land,
                max_strings_mppt=nmax, active_mppt=sum(x>0 for x in allocation),
                mppt_allocation=allocation, voc_cold_V=voc_cold,
                vmp_hot_V=vmp_hot, vmp_cold_V=vmp_cold,
                operating_current_A=imp, short_circuit_current_A=isc,
                dc_per_inverter_kWp=dc_per_inv, **margins,
                electrical_pass=all(v>=0 for v in margins.values()))


def synthetic_weather():
    """8760 solar-clock hourly midpoints; no measured site or timezone.

    Reuses Chapter 31 latitude/solar geometry and synthetic irradiance.
    Wind is a deterministic additional scenario, not an observation.
    """
    z, south, dni, dhi, ambient = weather()
    h = np.arange(8760)
    wind = 2.0 + .7*np.sin(2*np.pi*h/(24*9)) + .3*np.cos(2*np.pi*h/24)
    days = np.array([31,28,31,30,31,30,31,31,30,31,30,31])
    month = np.repeat(np.arange(1,13), days*24)
    return pd.DataFrame(dict(hour=h, month=month, sun_up_z=z, sun_south=south,
                             dni_Wm2=dni, dhi_Wm2=dhi, ambient_C=ambient, wind_ms=wind))


def validate_weather(frame):
    """Validate normalized non-leap solar-clock one-hour data contract.

    Geographic and timezone conversion must happen upstream. This is not a
    direct NASA POWER or PVsyst file parser. Extra columns are ignored.
    """
    keys = ["hour","month","sun_up_z","sun_south","dni_Wm2","dhi_Wm2","ambient_C","wind_ms"]
    if missing := set(keys)-set(frame.columns):
        raise ValueError(f"missing weather columns: {sorted(missing)}")
    f = frame[keys].apply(pd.to_numeric, errors="raise")
    if len(f)!=8760 or not np.isfinite(f.to_numpy()).all():
        raise ValueError("expected 8760 finite hourly rows")
    if not np.array_equal(f.hour, np.arange(8760)):
        raise ValueError("hour index must be ordered, contiguous and unique")
    expected_month = np.repeat(np.arange(1,13), np.array([31,28,31,30,31,30,31,31,30,31,30,31])*24)
    if not np.array_equal(f.month, expected_month):
        raise ValueError("month must follow a non-leap calendar")
    if (f.sun_up_z**2+f.sun_south**2>1+1e-8).any() or (f[["dni_Wm2","dhi_Wm2","wind_ms"]]<0).any().any():
        raise ValueError("invalid solar components, radiation or wind")
    if ((f.sun_up_z<=0)&((f.dni_Wm2>0)|(f.dhi_Wm2>0))).any():
        raise ValueError("synthetic-style solar midpoint contract expects zero irradiance at night")
    return f


STAGES = ("ideal_dc","after_shading","after_iam","after_soiling","after_temperature",
          "after_quality","after_mismatch","after_dc_wiring","ac_unclipped",
          "ac_clipped","after_ac_wiring","after_availability","grid")


def hourly_energy(design, met, resource=1., availability=.99, grid_limit=10.,
                  module=Module(), inverter=Inverter()):
    """Calculate one-hour energy chain at a uniform aggregate plant.

    Input is a validated normalized weather DataFrame. Stages in MW represent
    hourly mean power; adjacent differences in MWh are signed, so cold-cell
    gains remain negative losses. No electrical shade mismatch, secondary
    DC voltage behavior, inverter efficiency curve, auxiliary loads or
    calibrated thermal parameters. Availability is a uniform energy factor.
    """
    if not np.isfinite([resource,availability,grid_limit]).all() or resource<=0 or not 0<=availability<=1 or grid_limit<=0:
        raise ValueError("invalid scenario")
    el = electrical(design,module,inverter)
    z, south, dni, dhi, ambient, wind = (met[k].to_numpy(float) for k in
        ("sun_up_z","sun_south","dni_Wm2","dhi_Wm2","ambient_C","wind_ms"))
    b = np.deg2rad(design.tilt_deg)
    cosi = np.clip(z*np.cos(b)+south*np.sin(b),0,1)
    beam = np.where(z>0,resource*dni*cosi,0)
    ghi = np.where(z>0,resource*(dni*np.maximum(z,0)+dhi),0)
    diffuse = np.where(z>0,resource*dhi*(1+np.cos(b))/2+.2*ghi*(1-np.cos(b))/2,0)
    poa = beam+diffuse
    shade = row_shade_fraction(z,south,design.tilt_deg,design.gcr)
    beam_shaded = beam*(1-shade)
    iam = np.zeros_like(cosi)
    day = cosi>0
    iam[day] = np.clip(1-.05*(1/cosi[day]-1),0,1)
    after_shading = beam_shaded+diffuse
    after_iam = beam_shaded*iam+.98*diffuse
    effective = after_iam*.98  # soiling derate
    cell = ambient+after_shading/(25+6.84*wind)
    dc = el["dc_MWp"]
    stages = {}
    stages["ideal_dc"] = dc*poa/1000
    stages["after_shading"] = dc*after_shading/1000
    stages["after_iam"] = dc*after_iam/1000
    stages["after_soiling"] = dc*effective/1000
    stages["after_temperature"] = stages["after_soiling"]*np.maximum(1+module.gamma_p*(cell-25),0)
    stages["after_quality"] = stages["after_temperature"]*.99
    stages["after_mismatch"] = stages["after_quality"]*.99
    stages["after_dc_wiring"] = stages["after_mismatch"]*.985
    stages["ac_unclipped"] = stages["after_dc_wiring"]*inverter.efficiency
    stages["ac_clipped"] = np.minimum(stages["ac_unclipped"],el["ac_MW"])
    stages["after_ac_wiring"] = stages["ac_clipped"]*.99
    stages["after_availability"] = stages["after_ac_wiring"]*availability
    stages["grid"] = np.minimum(stages["after_availability"],grid_limit)
    return pd.DataFrame(dict(hour=met.hour.to_numpy(),month=met.month.to_numpy(),
        ghi_Wm2=ghi,poa_unshaded_Wm2=poa,poa_shaded_Wm2=after_shading,
        poa_effective_Wm2=effective,cell_C=cell,
        **{name+"_MW":value for name,value in stages.items()}))


def losses(hourly):
    """Stage-by-stage signed loss table, telescoping from ideal DC to grid."""
    values = np.array([hourly[s+"_MW"].sum() for s in STAGES])
    return pd.DataFrame(dict(stage=STAGES[1:],input_MWh=values[:-1],
        output_MWh=values[1:],loss_MWh=values[:-1]-values[1:],
        loss_pct_previous=100*np.divide(values[:-1]-values[1:],values[:-1],
             out=np.zeros(len(values)-1),where=values[:-1]!=0)))


def energy_metrics(hourly, design):
    """Year-one yield, PR, capacity factor and clipping using explicit boundaries."""
    el = electrical(design)
    e = hourly.grid_MW.sum()
    ghi = hourly.ghi_Wm2.sum()/1000
    poa = hourly.poa_unshaded_Wm2.sum()/1000
    pre = hourly.ac_unclipped_MW.sum()
    clip = 1-hourly.ac_clipped_MW.sum()/pre if pre>0 else 0.
    return dict(energy_MWh=e,ghi_kWh_m2=ghi,poa_kWh_m2=poa,
        specific_yield_kWh_kWp=e/el["dc_MWp"],pr=e/(el["dc_MWp"]*poa),
        capacity_factor_ac=e/(el["ac_MW"]*len(hourly)),clip_fraction=clip,
        max_cell_C=hourly.cell_C.max())


def costs(design):
    """Hypothetical real capital and operating cost; no market quotation."""
    el = electrical(design)
    capex = 2e6+.55e6*el["dc_MWp"]+30000*el["land_ha"]
    opex = 90000+6500*el["dc_MWp"]+1000*el["land_ha"]
    return capex,opex


def accounts(energy,capex,opex,tariff=65.,rate=.08,years=25,degradation=.005,
             replacement=400000.,closure=150000.):
    """Pre-tax, unlevered real cash flow and discounted cost metrics.

    Energy is net year-one export: no second availability factor. Constant
    real tariff/OPEX; one replacement in year 13 (if within study horizon)
    and net terminal closure cost. No tax, debt, or salvage separately.
    """
    if (not np.isfinite([energy,capex,opex,tariff,rate,degradation,replacement,closure]).all()
        or energy<=0 or min(capex,opex,tariff,replacement,closure)<0 or rate<=-1
        or not isinstance(years,int) or years<1 or not 0<=degradation<1):
        raise ValueError("invalid planning assumptions")
    y=np.arange(1,years+1)
    e=energy*(1-degradation)**(y-1)
    operating_cost=np.full(years,opex,dtype=float)
    operating_cost[y==13]+=replacement
    operating_cost[-1]+=closure
    revenue=tariff*e
    flow=np.r_[-capex,revenue-operating_cost]
    pv_energy=np.sum(e/(1+rate)**y)
    pv_cost=capex+np.sum(operating_cost/(1+rate)**y)
    frame=pd.DataFrame(dict(year=np.r_[0,y],energy_MWh=np.r_[0,e],
        revenue_USD=np.r_[0,revenue],cost_USD=np.r_[capex,operating_cost],
        net_cash_USD=flow,discounted_cash_USD=flow/(1+rate)**np.arange(years+1)))
    return frame,dict(npv_USD=npv(rate,flow),lcoe_USD_MWh=pv_cost/pv_energy,
        irr=irr(flow),discounted_payback_y=payback(flow,rate),simple_payback_y=payback(flow))


def screen_designs(met):
    """Enumerate 540 discrete designs; evaluate only electrically valid cases.

    Fixed 40 units; 24--27 series, 20--28 strings per inverter,
    tilt 20--40 by 5 degrees, GCR .45/.55/.65. All physical estimates are
    model-conditional. Budget cap applies to adverse CAPEX, not nominal.
    """
    met=validate_weather(met)
    rows=[]
    for ns,nsp,b,g in product(range(24,28),range(20,29),range(20,41,5),(.45,.55,.65)):
        des=Design(ns,nsp,b,g)
        el=electrical(des)
        capex,opex=costs(des)
        row={**asdict(des),**el,"capex_USD":capex,"opex_USD":opex}
        row["land_pass"]=el["land_ha"]<=20
        row["budget_pass"]=capex*1.12<=12e6
        if el["electrical_pass"]:
            for scenario in SCENARIOS:
                h=hourly_energy(des,met,resource=scenario.resource)
                em=energy_metrics(h,des)
                _,fm=accounts(em["energy_MWh"],capex*scenario.capex,opex,65*scenario.tariff)
                row.update({f"{k}_{scenario.name}":v for k,v in {**em,**fm}.items()})
            row["worst_npv_USD"]=min(row[f"npv_USD_{s.name}"] for s in SCENARIOS)
            row["weighted_npv_USD"]=sum(s.weight*row[f"npv_USD_{s.name}"] for s in SCENARIOS)
            row["clipping_pass"]=row["clip_fraction_nominal"]<=.05
        else:
            row["clipping_pass"]=False
        row["feasible"]=all(row[k] for k in ("electrical_pass","land_pass","budget_pass","clipping_pass"))
        rows.append(row)
    frame=pd.DataFrame(rows)
    frame["pareto"]=False
    ok=frame.feasible
    if not ok.any():
        raise ValueError("no feasible candidates")
    f=np.column_stack([-frame.loc[ok,"worst_npv_USD"],frame.loc[ok,"land_ha"]])
    frame.loc[ok,"pareto"]=pareto_mask(f)
    return frame


def selected_design(grid):
    """Maximize worst NPV among feasible candidates; deterministic tie order."""
    best=grid.loc[grid.loc[grid.feasible,"worst_npv_USD"].idxmax()]
    des=Design(int(best.modules_series),int(best.strings_inverter),float(best.tilt_deg),float(best.gcr),int(best.n_inverters))
    return des,best


def risk(design,met,n=2000,seed=3201):
    """Illustrative independent scenario draws, NOT calibrated P90 predictions.

    Lognormal unit-mean resource, model-energy multiplier, CAPEX and tariff
    with log-standard deviations .045, .025, .08 and .07; truncated availability
    N(.99,.003). Recompute clipping/temperature for each resource draw.
    The model-energy factor represents annual model error, not an hourly
    physical loss. For NPV sensitivity each sampled year-one yield is repeated
    with degradation over 25 years: this is not a multi-year weather process.
    """
    if not isinstance(n,int) or n<2:
        raise ValueError("n >= 2 required")
    rng=np.random.default_rng(seed)
    def multiplier(sigma):
        return rng.lognormal(-sigma**2/2,sigma,n)
    res=multiplier(.045)
    bias=multiplier(.025)
    av=np.clip(rng.normal(.99,.003,n),0,1)
    capm=multiplier(.08)
    tm=multiplier(.07)
    capex,opex=costs(design)
    rows=[]
    # Use precomputed discount terms; same accounts() cash flow model.
    y=np.arange(1,26)
    energy_factor=np.sum(.995**(y-1)/1.08**y)
    cost_pv=opex*np.sum(1.08**(-y.astype(float)))+400000/1.08**13+150000/1.08**25
    for i in range(n):
        h=hourly_energy(design,met,res[i],av[i])
        energy=h.grid_MW.sum()*bias[i]
        pv_energy=energy*energy_factor
        c=capex*capm[i]+cost_pv
        rows.append((res[i],bias[i],av[i],capm[i],tm[i],energy,65*tm[i]*pv_energy-c,c/pv_energy))
    return pd.DataFrame(rows,columns=["resource_factor","annual_model_factor","availability",
        "capex_factor","tariff_factor","energy_MWh","npv_USD","lcoe_USD_MWh"])


def risk_summary(draws):
    """Empirical exceedance quantiles of energy, and scenario NPV downside."""
    return dict(n=len(draws),p50_MWh=draws.energy_MWh.quantile(.5),
        p90_MWh=draws.energy_MWh.quantile(.1),p95_MWh=draws.energy_MWh.quantile(.05),
        mean_energy_MWh=draws.energy_MWh.mean(),
        npv_p10_USD=draws.npv_USD.quantile(.1),npv_median_USD=draws.npv_USD.quantile(.5),
        fraction_negative_npv=(draws.npv_USD<0).mean())
