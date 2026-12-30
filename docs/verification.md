# Verification report

## Version 2.0.0 — Solar Plant Lab

- Python 3.12.16 on Linux. All 92 tests passed, including two navigation checks.
- All 32 default studies ran. Each results CSV matched the preceding release byte for byte. The capstone plot title changed with the project terminology.
- Built and installed the wheel in a separate target directory and ran the installed CLI for Chapter 32.
- Local Markdown targets and chapter script paths were checked. No live GitHub Actions, PVsyst, or field validation was performed.

Earlier sections document historical runs and their original test counts.

## Version 1.0.0 — Chapters 01–24

### Environment

- Python 3.12.16; NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3, Matplotlib 3.10.8.
- Optional checks: SALib 1.6.0 and pvlib 0.16.2.
- Editable package installation succeeded using setuptools 84.2.1.
- Ruff 0.17.8 formatting and F/E9 checks passed.

### Executed

| Check | Result |
|---|---|
| Editable installation | Passed |
| 24 default chapter CSV/PNG studies | 24/24 passed |
| unittest suite, including 24 chapter subtests | 24 test methods passed |
| Offline extra examples: diode fit, PCM, backtracking, monthly energy, calibration, Monte Carlo, exact Sobol, bootstrap, clipping resolution | 9/9 passed |
| Optional pvlib isotropic and PVWatts agreement | Passed (asserted absolute tolerance 1e-8 with default relative tolerance) |
| Optional numerical Sobol | Passed; indices reproduced within sampling uncertainty |
| Standardized comparison CSV fixture and mismatched timestamp rejection | Passed |

### Numerical regression

- Utility-scale baseline exported 49534.0818378 MWh; net 49442.9778378 MWh.
- Faiman parameters U0=22.88167186 and U1=8.01032504; held-out RMSE=1.2028338 °C.
- Monte Carlo reference P90=14006.0891356 MWh.
- Sobol numerical (S1, ST) pairs: X1=(0.2182854, 0.5090767); X2=(0.4909768, 0.7818260).
- Chapter 24 grid search: ratio 1.6, 2635.1861 MWh, 1.83134% clipping; the next candidate 1.7 violates the chosen 3% ceiling.

### Not verified here

- Live NASA API retrieval; only the request and metadata-preserving code are provided.
- Actual PVsyst runs or actual commercial plant measurements. No PVsyst binary, PAN/OND files, measured dataset or authenticated software session used.
- Windows/macOS or Python 3.10 runtime: workflow configuration is included but has not run on GitHub.
- External user-supplied CSV comparison beyond local fixtures. There is no supplied real CSV.

Passing regression and synthetic tests establishes implementation consistency, not empirical accuracy, safety approval,
or universal suitability for professional engineering.

## Version 1.1.0 — Chapter 25

Re-executed all 25 default studies and the expanded 30-method unittest suite
using the same direct dependency versions listed above. The digital twin and
state-estimator examples produced their CSV and PNG outputs. CSV alignment,
ambiguous time rejection, persistence, peer isolation and Kalman covariance
are covered by the new tests.

| Detector | TP | FP | FN | TN | Precision | Recall |
|---|---:|---:|---:|---:|---:|---:|
| Local | 505 | 0 | 290 | 22455 | 1.0000 | 0.63522 |
| Common | 756 | 0 | 280 | 2839 | 1.0000 | 0.72973 |

The figures match the executed chapter experiment (synthetic only).
Ruff was not installed in the update runtime; the previous Ruff report applies
only to version 1.0.0. No claim of field or commercial PVsyst verification.

## Version 1.2.0 — Chapters 26–27

- Editable installation, Python 3.12.16; NumPy 2.3.5, pandas 2.2.3,
  SciPy 1.17.0, Matplotlib 3.10.8.
- 43 unittest methods passed (including the all-chapter smoke test).
- All 27 default chapter studies successfully generated CSV/PNG outputs.
- New standalone studies successfully executed: synthetic acceptance, capacity
  regression, scalar STC power correction, aligned energy CSV fixture,
  censored Weibull fit, Markov state probabilities, age replacement,
  reliability Monte Carlo and lead-time spare-parts calculation.
- Syntax compilation passed. Ruff was not installed in the update runtime.

| Regression | Reproduced value |
|---|---:|
| Chapter 26 capacity PPI | 0.9739488344 |
| Chapter 26 available EPI | 0.9762886565 |
| Chapter 26 temperature-corrected PR | 0.8651034961 |
| Chapter 26 energy-weighted availability | 0.9764888990 |
| Chapter 26 guard-band decision | INCONCLUSIVE |
| Chapter 27 Weibull shape | 2.065989 |
| Chapter 27 Weibull scale (years) | 5.157509 |
| Chapter 27 replacement age (years) | 3.145482 |
| Chapter 27 simulated mean lost energy, 72 h restoration (MWh) | 127.146701 |
| Chapter 27 simulated mean lost energy, 12 h restoration (MWh) | 52.423152 |

Chapter 27 Monte Carlo means agree with analytical expectations within one
Monte Carlo standard error in both seeded synthetic scenarios. This does not
validate the assumed failure rates, weather, independence or cost models.
No electrical field tests, actual PV data or PVsyst runs were performed.

## Version 1.3.0 — Chapter 28

- All 52 unit tests passed (including 9 new financial tests).
- All 28 default chapter calculations generated CSV and PNG outputs.
- Both additional financial scripts executed; observed results below are generated,
  not measured. The 5,000-trial financial risk case uses seed 28.

| Metric | Actual deterministic or seeded result |
|---|---:|
| Project NPV (USD) | 2,614,934.4246 |
| Equity NPV (USD) | 1,008,609.4341 |
| Project IRR | 10.7845% |
| Equity IRR | 14.6408% |
| Simplified pre-tax LCOE (USD/MWh) | 52.623778 |
| Year-one break-even tariff (USD/MWh) | 52.142069 |
| Minimum DSCR | 1.674535 |
| Scenario probability of negative project NPV | 4.06% |
| Discrete minimum LCOE DC/AC ratio | 1.60 |
| Highest tested NPV DC/AC ratio | 1.80 (boundary; not global optimum) |

Verification includes reference-profile equality to Chapter 27, loan principal
reconciliation, zero NPV at IRR and break-even tariff, zero pre-tax cost NPV at
LCOE, debt-invariant project NPV, monotonic tariff effects, reproducible simulation
and input checks. The model was not calibrated against real projects or PVsyst.

## Version 1.4.0 — Chapter 29

- All 61 unit tests passed (including 9 new storage tests).
- All 29 chapter studies executed and generated outputs.
- Three supplementary example scripts executed; gallery outputs are reproduced
  by those scripts. No field measurements or PVsyst comparisons.

| Metric | Actual synthetic calculation |
|---|---:|
| PV AC energy (MWh) | 22,059.2827 |
| No-storage export / curtailment (MWh) | 19,292.5625 / 2,766.7202 |
| Surplus-rule export / curtailment (MWh) | 21,206.6946 / 645.7983 |
| Optimal 4 MW / 12 MWh discharge (MWh) | 3,328.8000 |
| Optimal annual revenue (USD) | 1,207,881.22 |
| Optimal annual battery loss (MWh) | 359.6211 |
| Optimal incremental NPV (USD) | 131,443.08 |
| Optimal LCOS including PV charging opportunity (USD/MWh) | 125.3868 |
| Best tested incremental NPV: 3 MW / 12 MWh (USD) | 266,850.14 |
| Lowest tested LCOS: 2 MW / 8 MWh (USD/MWh) | 117.0068 |

Checks include independent two-step analytical optimum, equal-price no-cycle
case, half-hour timestep, constraints, no-storage equivalence, AC-bus and stored
energy closure, daily terminal state, objective comparison with a feasible rule,
numerical RC and thermal updates and a deterministic regression case. The assumed
zero-fade financial model and separately illustrated uncalibrated fade do not
constitute commercial life-cycle validation.

## Version 1.5.0 — Chapter 30

- All 69 unit tests passed (8 new forecasting tests).
- All 30 registered chapter studies executed; benchmark script generated tables
  and figures. CSV adapter was tested using controlled fixtures, not real data.
- Five synthetic years; train 2, validation 1, calibration 1, held-out 1.
- Scope: daylight, capacity 10 MW; issue and target inside each block.

| Held-out metric | 1-hour lead | 24-hour lead |
|---|---:|---:|
| Smart persistence RMSE (MW) | 0.8428 | 1.9794 |
| Weather proxy physics RMSE (MW) | 0.6445 | 1.3119 |
| Hybrid ridge RMSE (MW) | 0.5189 | 1.0032 |
| Hybrid boosting RMSE (MW) | 0.5124 | 1.0076 |
| Hybrid boosting empirical 90% target coverage (%) | 89.6347 | 90.7051 |
| Hybrid boosting mean interval width (MW) | 1.5877 | 3.3442 |

Tests include causal feature mutation (future observed power must not change
features), purged boundary checks, UTC CSV validation, hand-calculated point/
interval/quantile metrics, physical bounds and a deterministic regression.
No claim of real NWP forecasting performance, generalization to field data,
or formal coverage guarantee under temporal dependence.

## Version 1.6.0 — Chapter 31

- All 78 unit tests passed, including nine new optimization tests.
- All 31 registered chapter studies executed. LP/MILP and normalized variant
  adapter executed; the latter used a synthetic table, not actual PVsyst results.
- Exact enumeration: 216 designs, 126 feasible, 7 Pareto designs for worst
  scenario NPV versus gross land area.
- Maximum worst scenario NPV on grid: USD 0.194421 million (DC/AC 1.5,
  tilt 30°, GCR 0.55, area 14.256198 ha). Nominal energy 25,875.519657 MWh,
  nominal NPV USD 4.406793 million, nominal LCOE USD 48.383309/MWh,
  expected scenario-weighted NPV USD 3.704179 million.
- Nominal energy, NPV, LCOE, weighted mean NPV and worst NPV all select the
  same candidate for these assumptions. No general equivalence is implied.
- Ten seeds (31–40): GA and rounded PSO each reached exact scalar grid
  optimum 10/10 times. Simplified NSGA-II final front recovered all exact
  points 9/10 times, and 6/7 points once. Mean exact membership precision
  and recall both 98.5714%; 504 objective-table lookups per algorithm/seed.
- Full grid costs only 216 candidate evaluations (three scenario models each).
  The heuristic benchmark precomputes that grid and is not a speed comparison.
- Tests include independent row ray geometry, hand cash flow, exhaustive
  Pareto pair comparison, constraints, deterministic regression, feasible
  search results and rank/crowding checks.

All results are synthetic. No actual PVsyst simulation or measured data,
engineering approval, financial feasibility or out-of-sample robustness claimed.

## Version 1.7.0 — Chapter 32 / course completion

- All 90 unit tests passed (12 new capstone tests); all 32 chapter studies
  executed. The wheel built successfully, installed into a clean target
  directory and Chapter 32 ran using the installed package.
- Exact enumeration: 540 design candidates; 255 pass the specified electrical
  screening; 225 pass all specified constraints. 17 Pareto designs, 16 unique
  objective pairs. Independent pairwise check confirms membership.
- Selected robust design (on this grid only): 26 modules/string, 26 strings
  per inverter, 40 inverters; 14.872 MWp, 10 MWac; 30° tilt, GCR 0.55.
- Synthetic year-one export 24,970.731453 MWh, PR 80.746835%, AC capacity
  factor 28.505401%, clipping 2.130579%. Stage-by-stage losses telescope;
  monthly energy sums to hourly annual energy.
- Real, pre-tax unlevered NPV USD 3,719,273.64, IRR 12.044859%, LCOE
  USD 50.467582/MWh, discounted payback 12.474859 years.
- Best worst-scenario NPV USD -382,104.83, no feasible candidate has
  nonnegative NPV across all 3 specified scenarios.
- 2,000 reproducible assumed-risk draws, seed 3201: P50 24,927.471795 MWh,
  P90 23,607.023573 MWh, P95 23,267.686801 MWh; 19 of 2,000 draws NPV < 0.
  This fraction is conditional on assumed independent distributions.
- Tests check integer counts, voltage/current boundaries, invalid weather,
  export cap and nights, telescoping losses, independent two-year cash flow,
  constraints and exact optimum, independent pairwise Pareto reference,
  seeded draws and independent financial consistency, plus a controlled
  normalized monthly comparison fixture. Comparison interface also executed
  against its own generated CSV (zero difference as expected, not external validation).
- The benchmark generated all CSV/JSON/PNG outputs; curated results stored in
  docs/gallery. All previous lesson/example Python bytes preserved relative
  to the prior archive.

No actual PVsyst run, measured data, field validation, full regulatory compliance,
bankable P90 or GitHub publication. Read the scope in capstone_report.md.
