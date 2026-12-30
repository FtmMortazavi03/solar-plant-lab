"""
File: optimization.py
Creator: Fatemehsadat Mortazavi
Purpose: Transparent constrained, multi-objective and robust PV design screening.

Synthetic hourly weather and assumed costs; no calibrated or bankable plant model.
All optimization objectives are minimized internally. Currency is USD.
"""

from dataclasses import dataclass
from itertools import product
import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Scenario:
    """Relative weather, CAPEX and tariff multipliers and illustrative weight."""

    name: str
    resource: float
    capex: float
    tariff: float
    weight: float


SCENARIOS = (
    Scenario("nominal", 1.0, 1.0, 1.0, 0.6),
    Scenario("adverse", 0.90, 1.12, 0.90, 0.25),
    Scenario("favorable", 1.08, 0.95, 1.05, 0.15),
)
RATIOS = np.round(np.arange(1., 1.81, .1), 2)
TILTS = np.arange(15., 41., 5.)
GCRS = np.array([.35, .45, .55, .65])
SHAPE = (len(RATIOS), len(TILTS), len(GCRS))


def weather():
    """Return hourly synthetic sun components, DNI, DHI and air temperature.

    Local solar clock, 365 days, latitude 35 degrees north. No real site,
    time zone, measured clouds, horizon or calibrated weather.
    """
    t = np.arange(8760) + .5
    d = np.floor(t / 24) + 1
    hour = (t % 24 - 12) * np.pi / 12
    lat = np.deg2rad(35.)
    dec = np.deg2rad(23.45 * np.sin(2*np.pi*(284+d)/365))
    z = np.sin(lat)*np.sin(dec) + np.cos(lat)*np.cos(dec)*np.cos(hour)
    south = np.sin(lat)*np.cos(dec)*np.cos(hour) - np.cos(lat)*np.sin(dec)
    sun = np.maximum(z, 0.)
    # A deterministic seasonal/daily irradiance factor, not a weather forecast.
    clear = .83 + .12*np.cos(2*np.pi*(d-200)/365) + .05*np.sin(2*np.pi*d/11)
    dni = 900 * sun**.2 * np.clip(clear, .5, 1.)
    dhi = .18 * dni * sun
    temp = 18 + 12*np.cos(2*np.pi*(d-200)/365) + 7*sun
    return z, south, dni, dhi, temp


def row_shade_fraction(z, south, tilt_deg, gcr):
    """Beam shade fraction in a simplified 2-D cross section of long rows.

    GCR = sloped collector width / pitch. For south-side sunlight only,
    the elevation in the cross-section is represented by z/south. Diffuse
    shading, edge effects, electrical mismatch and terrain are omitted.
    """
    if not 0 < gcr <= 1 or not 0 <= tilt_deg < 90:
        raise ValueError("Expected 0 < GCR <= 1 and 0 <= tilt < 90 degrees")
    z, south = np.broadcast_arrays(np.asarray(z, float), np.asarray(south, float))
    beta = np.deg2rad(tilt_deg)
    den = np.sin(beta)*south + np.cos(beta)*z
    active = (z > 0) & (south > 0) & (den > 0)
    fraction = np.zeros(z.shape)
    fraction[active] = np.clip(1-z[active]/(gcr*den[active]), 0., 1.)
    return fraction


def annual_energy(ratio, tilt_deg, gcr, resource=1., met=None):
    """Annual AC energy (MWh) and clipping fraction of pre-clipping AC energy.

    A 10 MWac plant; south-facing fixed rows, isotropic POA, Faiman-like
    fixed wind thermal coefficient 30 W/m2/K, linear temperature coefficient
    -0.004/K, DC loss 4%, inverter efficiency 98%, availability 99%.
    Hourly samples are treated as averages over one hour.
    """
    if ratio <= 0 or resource <= 0:
        raise ValueError("ratio and resource must be positive")
    z, south, dni, dhi, temp = weather() if met is None else met
    b = np.deg2rad(tilt_deg)
    incidence = np.maximum(z*np.cos(b)+south*np.sin(b), 0.)
    beam = dni*incidence*(1-row_shade_fraction(z, south, tilt_deg, gcr))
    ghi = dni*np.maximum(z, 0.)+dhi
    poa = resource*(beam+dhi*(1+np.cos(b))/2+.2*ghi*(1-np.cos(b))/2)
    poa = np.where(z > 0, poa, 0.)
    cell = temp + poa/30.
    dc = 10*ratio*poa/1000*np.maximum(1-.004*(cell-25), 0.)*.96
    ac_unlimited = dc*.98
    ac = np.minimum(ac_unlimited, 10.)
    total = ac_unlimited.sum()
    clip = (total-ac.sum())/total if total > 0 else 0.
    return float(.99*ac.sum()), float(clip)


def land_area(ratio, gcr):
    """Illustrative gross area in hectares: 22% module efficiency, 15% allowance."""
    if ratio <= 0 or not 0 < gcr <= 1:
        raise ValueError("invalid ratio or GCR")
    return 1.15*(10*ratio*1000/.22)/gcr/10000


def financial(energy_mwh, capex_usd, opex_usd, tariff=65., years=25,
              rate=.08, degradation=.005):
    """Unlevered, pre-tax NPV (USD) and discounted LCOE (USD/MWh).

    OPEX and tariff are constant in real terms. Uniform yearly energy
    degradation, end-year cash flows, no debt, taxes or replacements.
    """
    if (energy_mwh <= 0 or capex_usd < 0 or opex_usd < 0 or
            tariff < 0 or years < 1 or rate <= -1 or not 0 <= degradation < 1):
        raise ValueError("invalid cash-flow inputs")
    t = np.arange(1, years+1)
    discount = (1+rate)**(-t.astype(float))
    pv_energy = energy_mwh*np.sum((1-degradation)**(t-1)*discount)
    pv_cost = capex_usd+opex_usd*discount.sum()
    return float(tariff*pv_energy-pv_cost), float(pv_cost/pv_energy)


def design_grid():
    """Evaluate every candidate and all scenarios; mark hard feasibility.

    Constraints apply to gross area <= 20 ha, adverse CAPEX <= USD 12M,
    and nominal clipping <= 5%. No electrical string or civil certification.
    """
    met = weather()
    rows = []
    for i, j, k in product(*(range(n) for n in SHAPE)):
        r, b, g = RATIOS[i], TILTS[j], GCRS[k]
        area = land_area(r, g)
        capex = 2e6 + .55e6*10*r + 30000*area
        opex = 90000 + 6500*10*r + 1000*area
        row = dict(i=i, j=j, k=k, ratio=r, tilt_deg=b, gcr=g, land_ha=area,
                   capex_MUSD=capex/1e6, opex_USD=opex)
        for s in SCENARIOS:
            energy, clip = annual_energy(r, b, g, s.resource, met)
            npv, lcoe = financial(energy, capex*s.capex, opex, 65*s.tariff)
            row.update({f"energy_{s.name}_MWh": energy, f"clip_{s.name}_pct": 100*clip,
                        f"npv_{s.name}_MUSD": npv/1e6, f"lcoe_{s.name}_USD_MWh": lcoe})
        values = np.array([row[f"npv_{s.name}_MUSD"] for s in SCENARIOS])
        row.update(worst_npv_MUSD=values.min(),
                   expected_npv_MUSD=values@np.array([s.weight for s in SCENARIOS]),
                   feasible=bool(area <= 20 and capex*1.12 <= 12e6
                                 and row["clip_nominal_pct"] <= 5.))
        rows.append(row)
    return pd.DataFrame(rows)


def pareto_mask(objectives):
    """True for non-dominated rows of a finite matrix of minimized objectives.

    Equality alone does not dominate; duplicated objective vectors are retained.
    """
    f = np.asarray(objectives, float)
    if f.ndim != 2 or not f.size or not np.isfinite(f).all():
        raise ValueError("finite nonempty two-dimensional objective matrix required")
    # entry (i,j) means i dominates j.
    dominates = np.all(f[:, None, :] <= f[None, :, :], axis=2)
    dominates &= np.any(f[:, None, :] < f[None, :, :], axis=2)
    return ~dominates.any(axis=0)


def rank_and_crowding(f):
    """Non-dominated ranks and normalized NSGA-II crowding distances.

    Boundary points on nonconstant objectives have infinite distance.
    Ties use deterministic stable sorting; zero-span objectives add nothing.
    """
    f = np.asarray(f, float)
    remaining = np.arange(len(f))
    rank = np.empty(len(f), int)
    crowd = np.zeros(len(f))
    level = 0
    while remaining.size:
        front = remaining[pareto_mask(f[remaining])]
        rank[front] = level
        if len(front) <= 2:
            crowd[front] = np.inf
        else:
            for axis in range(f.shape[1]):
                order = front[np.argsort(f[front, axis], kind="stable")]
                span = f[order[-1], axis]-f[order[0], axis]
                if span > 0:
                    crowd[order[[0, -1]]] = np.inf
                    crowd[order[1:-1]] += (f[order[2:], axis]-f[order[:-2], axis])/span
        remaining = remaining[~np.isin(remaining, front)]
        level += 1
    return rank, crowd


def objective_tables(frame):
    """Dense discrete scalar cost and vector objective tables.

    Infeasible scalar points cost +infinity. Multi-objective table minimizes
    negative worst-scenario NPV and gross land area.
    """
    genes = frame[["i", "j", "k"]].to_numpy(int)
    scalar = np.full(SHAPE, np.inf)
    vector = np.full((*SHAPE, 2), np.inf)
    feasible = frame.feasible.to_numpy(bool)
    idx = tuple(genes[feasible].T)
    scalar[idx] = -frame.loc[feasible, "worst_npv_MUSD"]
    vector[idx] = np.column_stack([-frame.loc[feasible, "worst_npv_MUSD"],
                                    frame.loc[feasible, "land_ha"]])
    return scalar, vector


def _lookup(table, genes):
    """Vectorized lookup of discrete integer decision genes."""
    return table[tuple(np.asarray(genes, int).T)]


def _initial(rng, shape, population):
    return rng.integers(0, np.asarray(shape), size=(population, len(shape)))


def _children(rng, parents, shape, mutation=.2):
    """Uniform crossover and independent per-gene random-reset mutation."""
    a, b = parents[::2], parents[1::2]
    mask = rng.random(a.shape) < .5
    child = np.empty_like(parents)
    child[::2], child[1::2] = np.where(mask, a, b), np.where(mask, b, a)
    random = _initial(rng, shape, len(child))
    return np.where(rng.random(child.shape)<mutation, random, child)


def genetic_search(cost, seed=31, population=24, generations=20):
    """Educational elitist GA; return best discrete gene, score and evaluations.

    Two-way tournament selection, uniform crossover, random-reset mutation,
    plus best-parent survival. Count all objective lookups, not unique points.
    """
    if population < 2 or population % 2 or generations < 0:
        raise ValueError("even population >=2 and nonnegative generations required")
    rng = np.random.default_rng(seed)
    genes = _initial(rng, cost.shape, population)
    value = _lookup(cost, genes)
    count = population
    for _ in range(generations):
        a, b = rng.integers(population, size=(2, population))
        selected = np.where(value[a] <= value[b], a, b)
        child = _children(rng, genes[selected], cost.shape)
        cv = _lookup(cost, child)
        count += population
        genes, value = np.vstack([genes, child]), np.r_[value, cv]
        keep = np.argsort(value, kind="stable")[:population]
        genes, value = genes[keep], value[keep]
    k = np.argmin(value)
    return genes[k], float(value[k]), count


def particle_search(cost, seed=31, population=24, generations=20):
    """PSO in continuous index space, rounded to discrete design at evaluation.

    Box clipping and a feasible best are required; infeasible samples score
    infinity. Continuous PSO is not guaranteed to find the discrete optimum.
    """
    if population < 2 or generations < 0:
        raise ValueError("population >=2 and nonnegative generations required")
    rng = np.random.default_rng(seed)
    upper = np.asarray(cost.shape)-1
    x = rng.random((population, cost.ndim))*upper
    v = np.zeros_like(x)
    pbest = x.copy()
    scores = _lookup(cost, np.rint(x).astype(int))
    count = population
    for _ in range(generations):
        g = pbest[np.argmin(scores)]
        v = .65*v + 1.4*rng.random(x.shape)*(pbest-x) + 1.4*rng.random(x.shape)*(g-x)
        x = np.clip(x+v, 0, upper)
        cur = _lookup(cost, np.rint(x).astype(int))
        count += population
        improve = cur < scores
        pbest[improve], scores[improve] = x[improve], cur[improve]
    k = np.argmin(scores)
    return np.rint(pbest[k]).astype(int), float(scores[k]), count


def nsga2_search(vector, seed=31, population=24, generations=20):
    """Discrete educational NSGA-II variant with random feasible repair.

    Initialization/repair sample the specified feasibility mask. Tournament,
    crossover, mutation, parent+child non-dominated sorting and crowding
    implement the key NSGA-II ideas. Return final non-dominated unique genes,
    objective values and objective-lookup count. No convergence guarantee.
    """
    if population < 2 or population % 2 or generations < 0:
        raise ValueError("even population >=2 and nonnegative generations required")
    rng = np.random.default_rng(seed)
    shape = vector.shape[:-1]
    allowed = np.isfinite(vector).all(axis=-1)
    feasible = np.argwhere(allowed)
    if not len(feasible):
        raise ValueError("no feasible designs")
    genes = feasible[rng.integers(len(feasible), size=population)]
    f = _lookup(vector, genes)
    count = population
    for _ in range(generations):
        rank, crowd = rank_and_crowding(f)
        a, b = rng.integers(population, size=(2, population))
        better = (rank[a]<rank[b]) | ((rank[a]==rank[b]) & (crowd[a]>=crowd[b]))
        child = _children(rng, genes[np.where(better, a, b)], shape)
        bad = ~_lookup(allowed, child)
        child[bad] = feasible[rng.integers(len(feasible), size=bad.sum())]
        cf = _lookup(vector, child)
        count += population
        genes, f = np.vstack([genes, child]), np.vstack([f, cf])
        rank, crowd = rank_and_crowding(f)
        keep = np.lexsort((-crowd, rank))[:population]
        genes, f = genes[keep], f[keep]
    genes = np.unique(genes[pareto_mask(f)], axis=0)
    return genes, _lookup(vector, genes), count
