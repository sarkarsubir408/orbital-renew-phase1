# Phase I screening verification

## Scope and baseline

The starting main commit `d7c0e99911dee87f2719668ae5a0a7cc9386f4db` matched
the audited version. A clean Python 3.12.14 environment with the existing
pinned requirements passed **23 tests in 1.26 s** before edits. After the changes,
**49 tests passed in 1.50 s** in that environment. Browser checks ran separately.
Run `.venv/bin/python -m pytest -q` from the repository root.

## Planning results

All inputs are fictional. Scores are benefit points. Usable kg is for the
selected recovery-aware plan. The final column shows the first whole yield
percentage with a strictly higher exact score at the same budgets.

| Budgets | Yield | Recovery-aware | Disposal only | Greedy disposal | Usable kg | First gain |
|---|---:|---:|---:|---:|---:|---:|
| Tight · 120 kWh / 60 kg | 100% | 104 | 92 | 92 | 60 | 83% |
| Tight limits | 80% | 92 | 92 | 92 | 0 | 83% |
| Generous · 400 kWh / 300 kg | 100% | 309 | 137 | 137 | 290 | 36% |
| Generous limits | 80% | 254 | 137 | 137 | 232 | 36% |

The two 100% rows preserve the original preset scores. At 80% the model
prefers disposing of F1 and F5 together over recovering F5 under Tight.
Generous still recovers F1, F3 and F5. Every result excludes F4 recovery
because its energy requirement is unknown. A tie favors fewer recoveries.

An unknown budget now stops both exact searches and the greedy baseline.
Unknown yield prevents comparison. An explicit zero energy budget permits
only skip here. Zero storage still permits disposal. The tests cover both
missing budgets together, single missing values, missing action requirements,
exact limits and the tie-or-exceed rule across 80 budget/yield combinations.

## Dashboard and data

- Streamlit AppTest checks the rendered fictional disclosures, changing scores,
  actions, missing inputs, zeroes and separate view controls.
- Local Chromium exercised the running Streamlit app on loopback. It switched
  presets, changed yield, cleared each input, entered zeroes, opened the historical
  chart and synthetic metrics, and returned to the same custom plan. Desktop
  and narrow captures used 1440 and 390 CSS pixels. Width checks from 320 to
  1440 px found no horizontal page overflow. These are browser viewport checks.
- The historical TLE, provenance and planning fixture are unchanged. The TLE
  SHA-256 matches `data/provenance.json`. The period of 91.596 minutes checks
  arithmetic consistency only. The 342.1 km epoch altitude and 7.705 km/s speed
  remain approximate demonstration values. The chart leaves failed samples
  as gaps. The display now shows failed / total and uses the actual epoch sample.
- The unchanged synthetic study at seed 42, 200 samples, 180 minutes and
  default perturbations displayed mean spread 0.925 km and P95 2.403 km,
  with 200 valid and zero failed. This is sensitivity to assumed inputs.

## Offline SGP4 regression

The [published Vanguard 1 case](REFERENCE_NOTE.md#offline-sgp4-functional-check)
matched at epoch and +360 minutes. The largest absolute component differences
across both TEME states were 0.00001612 km and 0.00000001969 km/s. The test
allows 0.001 km and 0.000001 km/s respectively. This checks implementation
consistency against published SGP4 output, without independent observations.

## Open limits

No GMAT comparison, real-world accuracy study, material measurements,
operational feasibility assessment, physical-device testing or human pilot
has been performed. Exact enumeration is intended only for this tiny fixture.
