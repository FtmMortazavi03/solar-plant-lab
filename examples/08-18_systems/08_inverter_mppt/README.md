# 08 · Inverters, MPPT and DC/AC ratio

[Section](../README.md) · [All chapters](../../README.md) · [Source](../../../src/solar_plant_lab/lessons/systems/ch08_inverter_mppt.py)

## Run

After [setup](../../../README.md#quick-start), run from the repository root.

```bash
python -m solar_plant_lab --chapter 8
```

The default study writes `results.csv` and `results.png` to `outputs/ch08_inverter_mppt/`.

## Model and assumptions

AC = min(η Pdc, rating); Pdc = AC + conversion + clipping.

## Exercise

Locate onset of clipping and distinguish it from curtailment; use chapter 5 curves for global MPP analysis.

---

[Model limits](../../../docs/model_limits.md) · [Provenance](../../../docs/course_map.md)
