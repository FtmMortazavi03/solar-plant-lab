# 31 · Advanced optimization and multi-objective PV design

[Section](../README.md) · [All chapters](../../README.md) · [Source](../../../src/solar_plant_lab/lessons/planning/ch31_optimization.py) · [Results](../../../docs/gallery/31_optimization/README.md)

## Run

After [setup](../../../README.md#quick-start), run from the repository root.

```bash
python -m solar_plant_lab --chapter 31
```

The default study writes `results.csv` and `results.png` to `outputs/ch31_optimization/`.

## Additional scripts

**[benchmark.py](benchmark.py)** — Write the exact finite-grid benchmark, choices and Pareto plot.

```bash
python examples/28-32_planning/31_optimization/benchmark.py
```

**[linear_example.py](linear_example.py)** — Solve a small LP and integer equipment procurement illustration.

```bash
python examples/28-32_planning/31_optimization/linear_example.py
```

**[pvsyst_screen.py](pvsyst_screen.py)** — Screen normalized PVsyst variant results and independent cost data.

```bash
python examples/28-32_planning/31_optimization/pvsyst_screen.py examples/28-32_planning/31_optimization/normalized_variant_example.csv
```

## Model and assumptions

The study compares all 216 hypothetical combinations of DC/AC ratio, tilt and
collector-width/pitch GCR for a 10 MWac fixed south-facing system. Hourly weather
at latitude 35°N is constructed, not measured. Cost and scenario weights are assumed.

- Nine DC/AC ratios (1.0–1.8), six tilts (15–40°), four GCRs (0.35–0.65).
- 22% module efficiency, 15% gross-area allowance, one-hour synthetic meteorology,
  isotropic diffuse POA plus simplified direct beam row shade, fixed thermal
  coefficient, DC losses and inverter clipping.
- Three deterministic scenario sets: nominal (1,1,1,0.6), adverse
  (0.90,1.12,0.90,0.25), favorable (1.08,0.95,1.05,0.15); tuples give
  irradiance multiplier, CAPEX multiplier, tariff multiplier and illustrative weight.
- Constraints: land <= 20 ha, adverse CAPEX <= USD 12M, nominal clipping <= 5%.
- Nominal CAPEX = USD 2M + USD 0.55M per MWdc + USD 30k per gross hectare.
  Annual OPEX = USD 90k + USD 6.5k per MWdc + USD 1k per hectare.
- Year-one tariff 65 USD/MWh, 25 years, constant real OPEX/tariff, discount 8%,
  annual energy degradation 0.5%, no tax, finance, replacement or salvage.
- Objective: minimize negative worst-case NPV and land. Exact Pareto membership
  is established by enumeration and independently checked by pairwise comparisons.
- GA, rounded-index PSO and simplified NSGA-II use precomputed objective tables:
  the benchmark is a search demonstration, NOT an end-to-end efficiency claim.
  NSGA-II initialization and repair also use the precomputed feasibility mask.
  Ten seeds (31–40), 24 individuals and 20 offspring generations; 504 objective
  lookups each. Full evaluation of the small grid is more appropriate here.
- `pvsyst_screen.py` accepts a manually normalized table of variants after
  electrical/civil screening. The example CSV is synthetic, not PVsyst results.
  Map E_Grid to annual MWh (check original units), merge independent cost/land
  estimates and unique variant labels. This adapter performs nominal NPV/land
  screening only; the full synthetic robust benchmark has different constraints.

No field validation, actual PVsyst run, electrical string design, grid approval,
bid-level cost data, 3D shading, diffuse shading, mismatch, or bankable uncertainty
analysis is claimed. Exact optimality is only among the specified model/grid/scenarios.

---

[Model limits](../../../docs/model_limits.md) · [Provenance](../../../docs/course_map.md)
