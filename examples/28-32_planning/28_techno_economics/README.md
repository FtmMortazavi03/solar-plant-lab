# 28 · Techno-economic analysis, financial risk and bankability

[Section](../README.md) · [All chapters](../../README.md) · [Source](../../../src/solar_plant_lab/lessons/planning/ch28_techno_economics.py) · [Results](../../../docs/gallery/28_techno_economics/README.md)

## Run

After [setup](../../../README.md#quick-start), run from the repository root.

```bash
python -m solar_plant_lab --chapter 28
```

The default study writes `results.csv` and `results.png` to `outputs/ch28_techno_economics/`.

## Additional scripts

**[financial_analysis.py](financial_analysis.py)** — Export deterministic project metrics, sensitivity and sizing cases.

```bash
python examples/28-32_planning/28_techno_economics/financial_analysis.py
```

**[financial_risk.py](financial_risk.py)** — Export seeded financial Monte Carlo samples and distribution.

```bash
python examples/28-32_planning/28_techno_economics/financial_risk.py
```

## Model and assumptions

This synthetic 10 MW AC case is linked to the Chapter 27 reference weather
profile and conditional mean availability. No actual site measurements, PPA,
tax or market data are claimed.

- `run.py`: annual cash-flow CSV and plot (31 rows including year zero).
- `financial_analysis.py`: NPV, IRR, MIRR, payback, LCOE, DSCR, break-even
  tariff, relative ±10% sensitivity, and discrete DC/AC sweep.
- `financial_risk.py`: 5,000 synthetic trials, summary quantiles, histogram.

Public APIs: `solar_plant_lab.finance.Project`, `cash_flows`, `metrics`,
`breakeven_ppa`; and the lesson module functions. Use dataclasses.replace to
change frozen assumptions. All monetary values are hypothetical nominal USD;
energy is MWh and rates are fractions. LCOE is simplified pre-tax unlevered
discounted cost divided by discounted delivered energy. CFADS uses levered
cash taxes and modeled replacement/closure; no reserve or working capital.
The 8% project hurdle is assumed independently of the 12% equity hurdle.
No bank loan underwriting, financial advice or PVsyst replication is implied.

---

[Model limits](../../../docs/model_limits.md) · [Provenance](../../../docs/course_map.md)
