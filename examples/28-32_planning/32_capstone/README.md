# 32 · Utility-scale solar plant capstone

[Section](../README.md) · [All chapters](../../README.md) · [Source](../../../src/solar_plant_lab/lessons/planning/ch32_capstone.py) · [Results](../../../docs/gallery/32_capstone/README.md)

## Run

After [setup](../../../README.md#quick-start), run from the repository root.

```bash
python -m solar_plant_lab --chapter 32
```

The default study writes `results.csv` and `results.png` to `outputs/ch32_capstone/`.

## Additional scripts

**[benchmark.py](benchmark.py)** — Export the full final project design, energy, loss and risk audit.

```bash
python examples/28-32_planning/32_capstone/benchmark.py
```

**[compare_pvsyst.py](compare_pvsyst.py)** — Compare monthly model energy with user-normalized PVsyst results. Supply your own normalized CSV files.

```bash
python examples/28-32_planning/32_capstone/compare_pvsyst.py outputs/ch32_capstone/capstone_monthly.csv pvsyst_monthly_normalized.csv
```

For a custom run, append `--weather normalized_weather.csv` to the benchmark command. Generate the monthly table before comparing it.

## Model and assumptions

This is a concept-level, offline, reproducible 10 MWac project. All equipment
ratings, weather, costs, scenario multipliers and uncertainty distributions are
hypothetical. Nothing in the results constitutes a certified design, actual
PVsyst run, measured plant data or investment recommendation.

The benchmark generates the full candidate matrix, selected configuration,
electrical checks, a normalized weather file, hourly energy chain, monthly
summary, annual loss chain, scenario table, annual cash flow, 2,000 fixed-seed
risk draws, JSON summary and two plots. Outputs go to `outputs/ch32_capstone/`,
or set `--output`. Use `--draws 2000` for the documented risk results.

## Scope and input assumptions

- 40 hypothetical 250 kW inverters, 12 MPPT each, 875–1300 V MPPT, 1500 V
  maximum, 45 A operating / 60 A short-circuit per MPPT, 400 kWp assumed DC
  nameplate limit and at most three strings per MPPT.
- Hypothetical 550 W, 22% efficient module, Voc 49.8 V, Vmp 41.5 V, Isc 14 A,
  voltage coefficients −0.28% and −0.30%/K, power coefficient −0.35%/K.
- Assumed cell design temperatures −10 and 75 C, cold Voc tolerance +2%,
  operating current factor 1.10, short-circuit factor 1.25 with Isc thermal
  correction. These factors are examples, not universal code requirements.
- Enumerate 24–27 series modules × 20–28 strings per inverter × 20–40° tilt
  (5° spacing) × GCR .45/.55/.65. GCR = sloped collector length/pitch.
- Max land 20 ha; adverse CAPEX <= USD 12M; nominal inverter clipping <= 5%.
  Max AC export 10 MW. Maximize minimum scenario NPV among feasible points;
  Pareto objectives are worst NPV and gross land. No continuous global claim.
- Synthetic weather from Chapter 31, with synthetic wind. Isotropic diffuse,
  simplified beam shading, beam IAM b0=.05, diffuse IAM=.98, soiling=.98,
  cell temperature Ta + shaded POA/(25+6.84*wind), quality=.99,
  mismatch=.99, DC wiring=.985, inverter=.98, AC wiring=.99, availability=.99.
  All fixed derates are assumed, sequential and explicitly attributed.
- CAPEX: USD 2M + USD .55M/MWp + USD 30k/ha. OPEX: USD 90k + USD 6.5k/MWp
  + USD 1k/ha. 25 years, 8% real discount, 0.5%/year yield degradation,
  USD 65/MWh, constant real OPEX/tariff, replacement USD 400k at year 13
  and net closure cost USD 150k at year 25. Pre-tax unlevered.
- Scenario tuples resource/CAPEX/tariff/illustrative weight: nominal
  (1,1,1,.6), adverse (.90,1.12,.90,.25), favorable (1.08,.95,1.05,.15).
- Risk seed 3201: independent unit-mean lognormal multipliers on resource,
  annual model-energy error, CAPEX and tariff, log SD .045/.025/.08/.07;
  availability clipped normal mean .99, SD .003. Each annual energy draw
  persists through the DCF with degradation, not a correlated multi-year
  weather process. P90 = 10th quantile. No measured calibration.

## External input and PVsyst comparison

The optional weather file uses the exact contract emitted by the benchmark:
`hour,month,sun_up_z,sun_south,dni_Wm2,dhi_Wm2,ambient_C,wind_ms`.
Exactly 8760 contiguous non-leap local-solar-clock hourly midpoint samples,
month numbering 1–12. Solar components are z/up and south components of a
unit vector. The midpoint radiation contract expects zero at night;
for real hourly values straddling sunrise/sunset, reconcile the interval
convention before import. No automatic time-zone conversion or NASA API
download is performed. The validator checks shape, indices, month sequence,
finite values, night radiation, geometry and positive radiation/wind ranges.
Only use data from an independently documented transformation.

The comparison script expects two tables with `month,energy_MWh`, not
native PVsyst files; user must map units and match weather, design, loss and
meter boundaries before interpreting differences. A controlled comparison
fixture is tested, not actual PVsyst outputs. The chapter 32 result is an
independent simplified model, not a PVsyst replacement.

See [capstone report](../../../docs/capstone_report.md) and model boundaries.

---

[Model limits](../../../docs/model_limits.md) · [Provenance](../../../docs/course_map.md)
