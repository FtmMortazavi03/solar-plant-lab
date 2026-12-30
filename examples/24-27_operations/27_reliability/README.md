# 27 · Reliability engineering and maintenance optimization

[Section](../README.md) · [All chapters](../../README.md) · [Source](../../../src/solar_plant_lab/lessons/operations/ch27_reliability.py) · [Results](../../../docs/gallery/27_reliability/README.md)

## Run

After [setup](../../../README.md#quick-start), run from the repository root.

```bash
python -m solar_plant_lab --chapter 27
```

The default study writes `results.csv` and `results.png` to `outputs/ch27_reliability/`.

## Additional scripts

**[markov_states.py](markov_states.py)** — Explore repairable-system Markov probabilities and constrained repair crews.

```bash
python examples/24-27_operations/27_reliability/markov_states.py
```

**[optimal_replacement.py](optimal_replacement.py)** — Illustrative Weibull age-replacement optimization, excluding policy mandates.

```bash
python examples/24-27_operations/27_reliability/optimal_replacement.py
```

**[pv_reliability_monte_carlo.py](pv_reliability_monte_carlo.py)** — Export both simulated outage distributions and analytical verification.

```bash
python examples/24-27_operations/27_reliability/pv_reliability_monte_carlo.py
```

**[spare_parts.py](spare_parts.py)** — Illustrative Poisson lead-time demand and stock coverage.

```bash
python examples/24-27_operations/27_reliability/spare_parts.py
```

**[weibull_censored_fit.py](weibull_censored_fit.py)** — Fit lifetime models with right-censored synthetic observations.

```bash
python examples/24-27_operations/27_reliability/weibull_censored_fit.py
```

## Model and assumptions

The course's numerical experiments are refactored into reusable functions
and reproducible scripts. Inputs are illustrative, not empirical failure data.

The Monte Carlo case uses 10 identical 1 MW AC inverters, a shared transformer,
the original seeded hourly synthetic plant profile, and independent
stationary exponential component outage processes. Exact event times are
integrated under a piecewise-constant hourly power approximation. Overlapping
local and common outage intervals are merged. The sample mean is checked
against the closed-form stationary expectation. The 2,000-trial estimates
in each scenario use seeds 271 and 272; runtime varies by computer.

The reported P90 is conditional on the fixed synthetic weather, assumed
failure/restoration rates and model structure. It is not a full bankability
estimate. No repair-resource contention, ageing, changing weather, inverter
power redistribution or real-world failure rates are implied by this case.
The separate count-state Markov example illustrates finite repair crews.
The replacement optimization compares a bounded age search against
run-to-failure under instantaneous, as-good-as-new renewal assumptions.

Generated CSVs and PNGs are located under `outputs/ch27_reliability/`.

---

[Model limits](../../../docs/model_limits.md) · [Provenance](../../../docs/course_map.md)
