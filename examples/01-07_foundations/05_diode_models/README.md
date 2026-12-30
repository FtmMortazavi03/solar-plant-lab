# 05 · Single- and two-diode I–V and P–V curves

[Section](../README.md) · [All chapters](../../README.md) · [Source](../../../src/solar_plant_lab/lessons/foundations/ch05_diode_models.py) · [Results](../../../docs/gallery/05_diode_models/README.md)

## Run

After [setup](../../../README.md#quick-start), run from the repository root.

```bash
python -m solar_plant_lab --chapter 5
```

The default study writes `results.csv` and `results.png` to `outputs/ch05_diode_models/`.

## Additional scripts

**[fit_parameters.py](fit_parameters.py)** — Fit diode parameters to synthetic I-V observations (not a datasheet identification guarantee).

```bash
python examples/01-07_foundations/05_diode_models/fit_parameters.py
```

## Model and assumptions

Implicit diode equations solved by bracketed root finding; explicit generation quadrant.

## Exercise

Compare the MPP from both curves; vary Rs and Rsh separately. The extra fit uses synthetic I–V and fixed Rsh/ideality.

---

[Model limits](../../../docs/model_limits.md) · [Provenance](../../../docs/course_map.md)
