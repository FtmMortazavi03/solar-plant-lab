"""
File: ch31_optimization.py
Creator: Fatemehsadat Mortazavi
Purpose: Exact finite-grid PV design reference and stochastic-search benchmark.
"""

import numpy as np
import pandas as pd
from solar_plant_lab.optimization import (design_grid, genetic_search, nsga2_search,
                                       objective_tables, pareto_mask, particle_search)


def experiment():
    """Return designs, exact Pareto set, choices and seeded algorithm comparisons."""
    grid = design_grid()
    feasible = grid[grid.feasible].copy()
    f = np.column_stack([-feasible.worst_npv_MUSD, feasible.land_ha])
    front = feasible[pareto_mask(f)].sort_values("land_ha")
    selection = []
    for label, metric, maximize in (
        ("maximum_energy", "energy_nominal_MWh", True),
        ("maximum_nominal_npv", "npv_nominal_MUSD", True),
        ("minimum_nominal_lcoe", "lcoe_nominal_USD_MWh", False),
        ("maximum_expected_npv", "expected_npv_MUSD", True),
        ("maximum_worst_npv", "worst_npv_MUSD", True),
        ("minimum_land", "land_ha", False),
    ):
        idx = feasible[metric].idxmax() if maximize else feasible[metric].idxmin()
        selection.append(dict(choice=label, **feasible.loc[idx].to_dict()))
    choices = pd.DataFrame(selection)
    cost, vector = objective_tables(grid)
    optimum = np.min(cost)
    exact = set(map(tuple, front[["i", "j", "k"]].to_numpy(int)))
    comparison = []
    for seed in range(31, 41):
        for name, method in (("GA", genetic_search), ("PSO", particle_search)):
            gene, value, calls = method(cost, seed=seed)
            comparison.append(dict(method=name, seed=seed, objective_calls=calls,
                                   feasible=np.isfinite(value), gap_MUSD=value-optimum,
                                   exact_hit=bool(np.isclose(value, optimum, rtol=0, atol=1e-10))))
        genes, _, calls = nsga2_search(vector, seed=seed)
        approximate = set(map(tuple, genes))
        overlap = len(exact & approximate)
        comparison.append(dict(method="NSGA-II", seed=seed, objective_calls=calls,
                               feasible=True, front_size=len(approximate),
                               true_front_recall=overlap/len(exact),
                               true_front_precision=overlap/len(approximate)))
    return grid, front, choices, pd.DataFrame(comparison)


def study():
    """Standard CLI study: robust NPV for the different selected designs."""
    _, _, choices, _ = experiment()
    return choices, "choice", "worst_npv_MUSD"
