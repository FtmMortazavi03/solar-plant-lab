# 11 · 3D solar geometry and near shading

[Section](../README.md) · [All chapters](../../README.md) · [Source](../../../src/solar_plant_lab/lessons/systems/ch11_near_shading.py)

## Run

After [setup](../../../README.md#quick-start), run from the repository root.

```bash
python -m solar_plant_lab --chapter 11
```

The default study writes `results.csv` and `results.png` to `outputs/ch11_near_shading/`.

## Additional scripts

**[backtracking.py](backtracking.py)** — Level-ground horizontal single-axis tracking and idealized backtracking geometry.

```bash
python examples/08-18_systems/11_near_shading/backtracking.py
```

## Model and assumptions

Shadow length h/tan(elevation) on level ground.

## Exercise

Vary elevation and obstacle height; run backtracking.py to examine tracker geometry. Use PVsyst Near Shadings for full 3D geometry.

---

[Model limits](../../../docs/model_limits.md) · [Provenance](../../../docs/course_map.md)
