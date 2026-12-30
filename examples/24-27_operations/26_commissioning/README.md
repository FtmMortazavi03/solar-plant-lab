# 26 · Commissioning, capacity and energy performance acceptance

[Section](../README.md) · [All chapters](../../README.md) · [Source](../../../src/solar_plant_lab/lessons/operations/ch26_commissioning.py) · [Results](../../../docs/gallery/26_commissioning/README.md)

## Run

After [setup](../../../README.md#quick-start), run from the repository root.

```bash
python -m solar_plant_lab --chapter 26
```

The default study writes `results.csv` and `results.png` to `outputs/ch26_commissioning/`.

## Additional scripts

**[capacity_regression.py](capacity_regression.py)** — Demonstrate illustrative capacity regression on seeded synthetic data.

```bash
python examples/24-27_operations/26_commissioning/capacity_regression.py
```

**[compare_energy.py](compare_energy.py)** — Audit aligned measured and modeled interval export-energy CSV files. Supply your own normalized CSV files.

```bash
python examples/24-27_operations/26_commissioning/compare_energy.py measured.csv modeled.csv
```

**[iv_correction.py](iv_correction.py)** — Evaluate the illustrative chapter 26 STC power correction.

```bash
python examples/24-27_operations/26_commissioning/iv_correction.py
```

**[performance_acceptance.py](performance_acceptance.py)** — Export synthetic performance acceptance metrics, masks and diagnostic plots.

```bash
python examples/24-27_operations/26_commissioning/performance_acceptance.py
```

## Model and assumptions

This chapter preserves the numerical case from the course, reorganized into
reusable functions and small launchers. All data are synthetic.

The seeded 14-day, five-minute dataset has an assumed 10 MWp DC / 8 MW AC plant,
a 2.6% pre-clipping deficit, curtailment, outages, noise and missing data.
Separate capacity, available-operation, and all-valid-daylight masks are
preserved in the output CSV. The capacity test uses an illustrative 95% of AC
limit exclusion; the PR is masked and the 45°C reference is hypothetical.
The acceptance rule and uncertainty budget are examples, not contractual
or normative criteria. The regression and scalar STC power correction are
teaching approximations, not full ASTM E2848 or IEC 60891 implementations.

For external comparisons, supply explicitly time-zoned, interval-aligned
`timestamp,energy_kwh` CSVs at the same physical measurement boundary.
The external script rejects mismatched indexes. Explicitly establish
interval durations, label conventions, eligibility/status and measurement
boundary before using its results; it does not read arbitrary PVsyst exports.

Generated CSVs and PNGs are located under `outputs/ch26_commissioning/`.
No live PVsyst run, electrical installation approval or real field test is claimed.

---

[Model limits](../../../docs/model_limits.md) · [Provenance](../../../docs/course_map.md)
