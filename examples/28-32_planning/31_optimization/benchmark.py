"""
File: benchmark.py
Creator: Fatemehsadat Mortazavi
Purpose: Write the exact finite-grid benchmark, choices and Pareto plot.
"""

import argparse
from pathlib import Path
import matplotlib.pyplot as plt
from solar_plant_lab.lessons.planning.ch31_optimization import experiment


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("outputs/ch31_optimization"))
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    grid, front, choices, comparison = experiment()
    for name, table in (("optimization_grid", grid), ("optimization_pareto", front),
                        ("optimization_choices", choices), ("optimization_search", comparison)):
        table.to_csv(output / (name+".csv"), index=False)
    feasible = grid[grid.feasible]
    bad = grid[~grid.feasible]
    fig, ax = plt.subplots(figsize=(8.0, 5.1), layout="constrained")
    ax.scatter(bad.land_ha, bad.worst_npv_MUSD, s=14, color="#b0b0b0", alpha=.55,
               label="Infeasible designs")
    ax.scatter(feasible.land_ha, feasible.worst_npv_MUSD, s=23, color="#247ba0",
               alpha=.6, label="Feasible designs")
    ax.plot(front.land_ha, front.worst_npv_MUSD, "o-", color="#d97706",
            label="Exact Pareto set (discrete)")
    ax.axvline(20, color="#666666", linestyle="--", linewidth=1, label="Land limit")
    ax.set(xlabel="Gross land area (ha)", ylabel="Worst-scenario NPV (million USD)",
           title="Synthetic 10 MWac design screening")
    ax.grid(alpha=.2)
    ax.legend()
    fig.savefig(output/"optimization_pareto.png", dpi=180)
    plt.close(fig)
    print(f"Candidates: {len(grid)} | Feasible: {len(feasible)} | Pareto: {len(front)}")
    print(choices[["choice", "ratio", "tilt_deg", "gcr", "land_ha", "energy_nominal_MWh",
                   "npv_nominal_MUSD", "worst_npv_MUSD", "expected_npv_MUSD",
                   "lcoe_nominal_USD_MWh", "clip_nominal_pct", "capex_MUSD"]].round(4).to_string(index=False))
    print(comparison.groupby("method")[["objective_calls", "gap_MUSD", "exact_hit",
        "true_front_recall", "true_front_precision"]].mean().to_string())


if __name__ == "__main__":
    main()
