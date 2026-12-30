# 25 · Digital twin, intelligent monitoring and fault diagnosis

[Section](../README.md) · [All chapters](../../README.md) · [Source](../../../src/solar_plant_lab/lessons/operations/ch25_digital_twin.py) · [Results](../../../docs/gallery/25_digital_twin/README.md)

## Run

After [setup](../../../README.md#quick-start), run from the repository root.

```bash
python -m solar_plant_lab --chapter 25
```

The default study writes `results.csv` and `results.png` to `outputs/ch25_digital_twin/`.

## Additional scripts

**[compare_telemetry.py](compare_telemetry.py)** — Compare user-standardized measured and simulated AC power CSV files. Supply your own normalized CSV files.

```bash
python examples/24-27_operations/25_digital_twin/compare_telemetry.py measured.csv modeled.csv --min-reference-kw 10
```

**[fault_detection.py](fault_detection.py)** — Export metrics, event delays, synthetic telemetry and diagnostic figures.

```bash
python examples/24-27_operations/25_digital_twin/fault_detection.py
```

**[state_estimators.py](state_estimators.py)** — Compare EWMA, CUSUM and scalar Kalman monitoring on a synthetic step.

```bash
python examples/24-27_operations/25_digital_twin/state_estimators.py
```

## Model and assumptions

The seeded 60-day simulation (5-minute intervals, six 120 kWp/100 kW inverter
channels) preserves the executed chapter experiment. Day numbers start at zero;
training is days 0–19. The test period contains synthetic local string loss,
outage, common soiling and irradiance sensor bias. Clipping, curtailment and
missing observations are masked. The local/common thresholds use only training
samples; gap intervals reset persistence. Sample-wise recall is not event-level
detection probability. Detection delay begins at the first eligible sample.
Common residuals cannot distinguish real soiling from an irradiance sensor bias.
Counterfactual energy loss is available only because the simulator has hidden
ground truth; do not infer actual energy losses directly from alarms.

The comparison script expects a column named `power_kw` and an ISO 8601
`timestamp` with an explicit UTC offset in each CSV. Convert PVsyst hourly interval
energy to average kW with the actual interval duration before comparison. Align
the interval-label convention, power boundary, units and status masks yourself.
The script rejects mismatched timestamps and duplicates and does not fill gaps.

Outputs are written under `outputs/ch25_digital_twin/`. Additional scalar state
estimators are teaching examples, not copies of a proprietary algorithm. None
of these methods has been validated against a real plant.

---

[Model limits](../../../docs/model_limits.md) · [Provenance](../../../docs/course_map.md)
