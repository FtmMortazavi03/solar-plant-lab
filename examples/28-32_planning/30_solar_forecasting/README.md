# 30 · Solar forecasting, machine learning and probabilistic prediction

[Section](../README.md) · [All chapters](../../README.md) · [Source](../../../src/solar_plant_lab/lessons/planning/ch30_solar_forecasting.py) · [Results](../../../docs/gallery/30_solar_forecasting/README.md)

## Run

After [setup](../../../README.md#quick-start), run from the repository root.

```bash
python -m solar_plant_lab --chapter 30
```

The default study writes `results.csv` and `results.png` to `outputs/ch30_solar_forecasting/`.

## Additional scripts

**[benchmark.py](benchmark.py)** — Export held-out forecast metrics, predictions and diagnostic figures.

```bash
python examples/28-32_planning/30_solar_forecasting/benchmark.py
```

**[check_csv.py](check_csv.py)** — Validate normalized UTC observations and genuinely as-issued forecasts. Supply your own normalized CSV files.

```bash
python examples/28-32_planning/30_solar_forecasting/check_csv.py observations.csv forecasts.csv --horizon 1
```

## Model and assumptions

Five synthetic 365-day years of weather and AC PV power are generated with
seed 30. The issue-indexed weather forecast is an artificial noisy proxy of
future weather, with assumed forecast error; it is not a real NWP forecast.
No field data, real operational accuracy, or PVsyst validation are claimed.

The benchmark fits direct 1-hour and 24-hour models separately. Years 1–2
train; year 3 tunes tree depth; year 4 calibrates the interval; year 5 is
held-out. Every issue and target must fall inside its corresponding
partition, excluding boundary-crossing samples. Observations are assumed
immediately available. Models fit on daylight only and forecasts are
clipped to the known 10 MW AC rating and deterministic night zero. Metrics
use daylight; all-hour RMSE is reported separately. A history-only ridge
ablation, persistence, smart persistence, physics using the weather proxy,
direct ridge, residual ridge and residual gradient boosting are compared.
Intervals use calibration-only absolute residuals and clipping to support.
Serial dependence invalidates an unconditional exchangeability guarantee.
The seven-day gallery is fixed at day 31 of the held-out synthetic year.

## Real-data adapter

Normalize observations to a regular hourly sequence with:
`timestamp_utc,actual_MW,clear_power_MW`.
Forecasts must include:
`issue_utc,target_utc,ghi_forecast,temperature_forecast_C`.
Use ISO 8601 explicit UTC timestamps, unique issue records for the requested
lead, observed power in MW, irradiance in W/m² and temperatures in °C.
The example assumes a 10 MW system, normalizes timestamps to an integer hour
clock, and requires a separately computed deterministic clear-power reference.
For real data, align timestamp labels to when measurements are available,
not the start of an unfinished hourly interval. The adapter rejects gaps
and duplicates; resolve them explicitly in preprocessing. Its calendar
features are relative to the first record, so use an aligned reference
origin or adapt them to the site calendar. Do not pass realized future
weather as forecast inputs. The adapter does not authenticate forecast
archive provenance or calibrate a site-specific physics model.

---

[Model limits](../../../docs/model_limits.md) · [Provenance](../../../docs/course_map.md)
