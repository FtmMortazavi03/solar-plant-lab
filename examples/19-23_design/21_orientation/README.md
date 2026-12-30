# 21 · Orientation and tilt optimization

[Section](../README.md) · [All chapters](../../README.md) · [Source](../../../src/solar_plant_lab/lessons/design/ch21_orientation.py)

## Run

After [setup](../../../README.md#quick-start), run from the repository root.

```bash
python -m solar_plant_lab --chapter 21
```

The default study writes `results.csv` and `results.png` to `outputs/ch21_orientation/`.

## Model and assumptions

Discrete search over tilt and north-clockwise azimuth to maximize incident POA.

## Exercise

Find optimum from the returned table; add land, shading, temperature and grid constraints before optimizing energy.

---

[Model limits](../../../docs/model_limits.md) · [Provenance](../../../docs/course_map.md)
