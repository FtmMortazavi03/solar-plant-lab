# 29 · Battery energy storage, hybrid PV-BESS and energy management

[Section](../README.md) · [All chapters](../../README.md) · [Source](../../../src/solar_plant_lab/lessons/planning/ch29_battery_storage.py) · [Results](../../../docs/gallery/29_battery_storage/README.md)

## Run

After [setup](../../../README.md#quick-start), run from the repository root.

```bash
python -m solar_plant_lab --chapter 29
```

The default study writes `results.csv` and `results.png` to `outputs/ch29_battery_storage/`.

## Additional scripts

**[cell_models.py](cell_models.py)** — Illustrate equivalent-circuit, thermal and uncalibrated capacity fade.

```bash
python examples/28-32_planning/29_battery_storage/cell_models.py
```

**[dispatch_analysis.py](dispatch_analysis.py)** — Export annual metrics and a representative day of each dispatch policy.

```bash
python examples/28-32_planning/29_battery_storage/dispatch_analysis.py
```

**[sizing_economics.py](sizing_economics.py)** — Export discrete battery power/energy sizing and illustrative economics.

```bash
python examples/28-32_planning/29_battery_storage/sizing_economics.py
```

## Model and assumptions

All inputs are illustrative. No measured weather, battery test data, tariffs
or vendor quotes are claimed. Model boundaries are AC-bus power in MW and
stored energy in MWh. The 10 MW PV profile is reused from Chapter 27; the
grid-point export cap is 6 MW. Inverter clipping cannot be recovered by this
AC-coupled model. The battery is PV-charged only.

- `run.py`: annual baseline, surplus-only rule and linear-program dispatch.
- `dispatch_analysis.py`: hourly energy balances, a representative day and annual metrics.
- `sizing_economics.py`: ten discrete joint energy/power cases, including zero storage.
- `cell_models.py`: illustrative RC transient, lumped heat balance and uncalibrated fade.

Optimization uses perfect day-ahead knowledge and daily return to minimum SOC.
Positive discharge throughput cost and nonnegative prices allow a continuous
LP without simultaneous charge/discharge; no grid charging is permitted.
The economic model uses constant annual results over 15 years and an 8%
discount rate, with no fade, augmentation, replacement, taxes, financing,
auxiliary loads or self-discharge. Fade is shown separately, not fed into
the economics, so financial estimates are conditional and may overstate
value. LCOS includes the charging opportunity cost, not double counted in
incremental NPV. Sizing is a discrete screening experiment, not a global
optimum or procurement recommendation. No PVsyst or commercial BESS validation.

---

[Model limits](../../../docs/model_limits.md) · [Provenance](../../../docs/course_map.md)
