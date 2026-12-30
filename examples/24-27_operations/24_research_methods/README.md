# 24 · Research validation, sensitivity and optimization

[Section](../README.md) · [All chapters](../../README.md) · [Source](../../../src/solar_plant_lab/lessons/operations/ch24_research_methods.py) · [Results](../../../docs/gallery/24_research_methods/README.md)

## Run

After [setup](../../../README.md#quick-start), run from the repository root.

```bash
python -m solar_plant_lab --chapter 24
```

The default study writes `results.csv` and `results.png` to `outputs/ch24_research_methods/`.

## Additional scripts

**[bootstrap.py](bootstrap.py)** — Demonstrate paired day-block bootstrap with synthetic differences.

```bash
python examples/24-27_operations/24_research_methods/bootstrap.py
```

**[calibration.py](calibration.py)** — Chapter 24 chronological synthetic thermal-model validation.

```bash
python examples/24-27_operations/24_research_methods/calibration.py
```

**[clipping_resolution.py](clipping_resolution.py)** — Verify chapter 24 temporal aggregation counterexample and Jensen bound.

```bash
python examples/24-27_operations/24_research_methods/clipping_resolution.py
```

**[compare_pvsyst.py](compare_pvsyst.py)** — Compare actual standardized PVsyst and independent model files supplied by the user. Both input files require `timestamp` with an explicit UTC offset and `energy_kwh` for each hourly interval.

```bash
python examples/24-27_operations/24_research_methods/compare_pvsyst.py reference.csv model.csv
```

**[monte_carlo.py](monte_carlo.py)** — Chapter 24 annual-energy probability-of-exceedance example.

```bash
python examples/24-27_operations/24_research_methods/monte_carlo.py
```

**[sobol_indices.py](sobol_indices.py)** — Analytical Sobol indices and optional SALib numerical verification. For `--numerical`, install `python -m pip install -e ".[sensitivity]"`.

```bash
python examples/24-27_operations/24_research_methods/sobol_indices.py
```

## Model and assumptions

Synthetic thermal recovery, correlated MC, analytical Sobol and clipping-constrained DC/AC.

## Exercise

Run all supplements and compare output to reference values. Distinguish consistency checks from measured-data validation.

---

[Model limits](../../../docs/model_limits.md) · [Provenance](../../../docs/course_map.md)
