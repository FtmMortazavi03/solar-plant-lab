# 14 · Horizontal-to-plane irradiance transposition

[Section](../README.md) · [All chapters](../../README.md) · [Source](../../../src/solar_plant_lab/lessons/systems/ch14_transposition.py) · [Results](../../../docs/gallery/14_transposition/README.md)

## Run

After [setup](../../../README.md#quick-start), run from the repository root.

```bash
python -m solar_plant_lab --chapter 14
```

The default study writes `results.csv` and `results.png` to `outputs/ch14_transposition/`.

## Additional scripts

**[pvlib_crosscheck.py](pvlib_crosscheck.py)** — Independently compare isotropic POA and PVWatts DC implementations. Install `python -m pip install -e ".[pvlib]"` first.

```bash
python examples/08-18_systems/14_transposition/pvlib_crosscheck.py
```

## Model and assumptions

Isotropic beam projection + sky diffuse + ground reflected components.

## Exercise

Verify horizontal POA equals GHI under closure. Optional pvlib_crosscheck.py independently verifies the same equations.

---

[Model limits](../../../docs/model_limits.md) · [Provenance](../../../docs/course_map.md)
