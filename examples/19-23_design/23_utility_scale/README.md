# 23 · Utility-scale 20 MWp bifacial tracker case

[Section](../README.md) · [All chapters](../../README.md) · [Source](../../../src/solar_plant_lab/lessons/design/ch23_utility_scale.py) · [Results](../../../docs/gallery/23_utility_scale/README.md)

## Run

After [setup](../../../README.md#quick-start), run from the repository root.

```bash
python -m solar_plant_lab --chapter 23
```

The default study writes `results.csv` and `results.png` to `outputs/ch23_utility_scale/`.

## Additional scripts

**[monthly_energy.py](monthly_energy.py)** — Reproduce chapter 23 monthly output from the baseline synthetic plant.

```bash
python examples/19-23_design/23_utility_scale/monthly_energy.py
```

## Model and assumptions

20.11776 MWp synthetic bifacial utility-scale tracker year.

## Exercise

Reproduce baseline, change albedo/pitch/cap, and explain why pitch 7 m is not feasible for the original land. Run monthly_energy.py.

---

[Model limits](../../../docs/model_limits.md) · [Provenance](../../../docs/course_map.md)
