# 13 · Meteorological data and quality checks

[Section](../README.md) · [All chapters](../../README.md) · [Source](../../../src/solar_plant_lab/lessons/systems/ch13_weather_data.py)

## Run

After [setup](../../../README.md#quick-start), run from the repository root.

```bash
python -m solar_plant_lab --chapter 13
```

The default study writes `results.csv` and `results.png` to `outputs/ch13_weather_data/`.

## Additional scripts

**[download_nasa.py](download_nasa.py)** — Explicit opt-in live NASA POWER downloader; optional network example.

```bash
python examples/08-18_systems/13_weather_data/download_nasa.py
```

## Model and assumptions

Synthetic daily irradiation aggregation and physical closure.

## Exercise

Run the quality checks; optional NASA download requires an explicit network command. Review header metadata and missing data.

---

[Model limits](../../../docs/model_limits.md) · [Provenance](../../../docs/course_map.md)
