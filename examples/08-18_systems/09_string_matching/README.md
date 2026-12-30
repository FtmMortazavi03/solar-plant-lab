# 09 · String voltage/current and inverter matching

[Section](../README.md) · [All chapters](../../README.md) · [Source](../../../src/solar_plant_lab/lessons/systems/ch09_string_matching.py)

## Run

After [setup](../../../README.md#quick-start), run from the repository root.

```bash
python -m solar_plant_lab --chapter 9
```

The default study writes `results.csv` and `results.png` to `outputs/ch09_string_matching/`.

## Model and assumptions

V(T)=Vref[1+β(T−25)] and cold Voc/hot Vmp constraints.

## Exercise

Change minimum and maximum cell temperatures. Check cold Voc, hot MPPT window, current and manufacturer limits separately.

---

[Model limits](../../../docs/model_limits.md) · [Provenance](../../../docs/course_map.md)
