# Final concept design report — synthetic 10 MWac plant

## Decision and scope

This report accompanies the executed capstone. It is an educational concept
screening with hypothetical equipment and cost, a deterministic synthetic
weather profile, and uncalibrated uncertainty assumptions. It is **not**
a field assessment, certified design, bankable report or PVsyst output.

## Selected design

| Item | Result |
|---|---:|
| Nominal AC capacity | 10 MW |
| DC nameplate | 14.872 MWp |
| Inverter count | 40 |
| Modules per string | 26 |
| Strings per inverter | 26 |
| Total strings | 1040 |
| Total modules | 27040 |
| Tilt / GCR | 30 degrees / 0.55 |
| Gross area | 14.134545 ha |
| Cold Voc including assumed tolerance | 1450.1242 V |
| Hot/cold Vmp | 917.15 / 1192.295 V |
| Max MPPT design current / Isc | 43.73494 / 53.8125 A |
| Per-inverter DC | 371.8 kWp |

These checks are not actual equipment certification. Balanced allocation per
inverter is two MPPTs with three strings and ten with two strings.

## Verified output

| Item | Result |
|---|---:|
| Complete finite candidates | 540 |
| Electrical screening pass | 255 |
| All defined constraints pass | 225 |
| Exact Pareto designs / unique objective pairs | 17 / 16 |
| Year-one grid energy | 24,970.731453 MWh |
| GHI / unshaded POA | 1,848.282048 / 2,079.392035 kWh/m2 |
| Final yield | 1,679.043266 kWh/kWp |
| PR | 0.807468 |
| AC capacity factor | 0.285054 |
| Nominal inverter clipping | 0.021306 |
| CAPEX | USD 10,603,636.36 |
| OPEX y1 | USD 200,802.55 |
| Nominal NPV | USD 3,719,273.64 |
| LCOE | USD 50.467582/MWh |
| IRR | 12.044859% |
| Discounted/simple payback | 12.474859 / 7.597647 years |
| Adverse NPV | USD -382,104.83 |
| Favorable NPV | USD 5,997,363.02 |
| Sample P50 / P90 / P95 energy | 24,927.472 / 23,607.024 / 23,267.687 MWh |
| Sample fraction NPV negative | 19/2000 (0.95%) |

The maximum worst-scenario NPV among the defined feasible designs is
negative; no screened design achieves nonnegative NPV in all three
stress scenarios. This is not a positive robust investment claim.
The separate Monte Carlo uncertainty distribution does not have the discrete
scenario weights, so its negative fraction is not the stress scenario
frequency or a measured risk probability. Equal objective vectors retain
both design records, explaining 17 designs and 16 unique pairs.

## Handover checklist for real feasibility

- [ ] Site boundary, land ownership, topography, geotechnical and drainage review
- [ ] Independently sourced multi-year weather, uncertainty and clock convention
- [ ] Real module/inverter datasheets, manufacturer sizing rules and warranties
- [ ] Exact string/MPPT grouping, layout, cable schedule and protection design
- [ ] Detailed energy yield model with documented POI/loss boundaries
- [ ] Actual PVsyst project, variants, 3D shading and exported loss/energy results
- [ ] Independent model comparison using aligned weather and equipment
- [ ] Grid code, interconnection, reactive capability, load flow and fault studies
- [ ] Transformer, AC switchgear, earthing and auxiliary consumption
- [ ] Civil, structural, environmental, permit and safety reviews
- [ ] Actual procurement/civil quotations, tariff, financing, legal/tax model
- [ ] Correlated uncertainty and historical validation for bankable risk results
- [ ] Inspection, commissioning, performance acceptance and O&M plan
- [ ] Independent qualified engineering approval before construction

## Reproduction

Run the benchmark in `examples/28-32_planning/32_capstone/`; actual generated summary,
tables and plots are included in the curated gallery. The full weather and
hourly outputs are generated locally to keep the archive compact. No date
fields are added to code headers; MIT attribution is maintained. Earlier
chapters 1–22 are pedagogical reconstructions, not a complete transcript of
the original chat. The repository is prepared for GitHub but not published.
