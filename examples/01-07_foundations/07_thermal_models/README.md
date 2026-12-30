# 07 · NOCT, Faiman, PVsyst and transient cooling

[Section](../README.md) · [All chapters](../../README.md) · [Source](../../../src/solar_plant_lab/lessons/foundations/ch07_thermal_models.py) · [Results](../../../docs/gallery/07_thermal_models/README.md)

## Run

After [setup](../../../README.md#quick-start), run from the repository root.

```bash
python -m solar_plant_lab --chapter 7
```

The default study writes `results.csv` and `results.png` to `outputs/ch07_thermal_models/`.

## Additional scripts

**[transient_pcm.py](transient_pcm.py)** — Lumped transient module/PCM enthalpy illustration; reconstructed.

```bash
python examples/01-07_foundations/07_thermal_models/transient_pcm.py
```

## Model and assumptions

NOCT, Faiman, simplified PVsyst heat balance, Sandia coefficients.

## Exercise

Compare steady-state predictions and then run transient_pcm.py; vary latent heat and explain temperature plateau assumptions.

---

[Model limits](../../../docs/model_limits.md) · [Provenance](../../../docs/course_map.md)
