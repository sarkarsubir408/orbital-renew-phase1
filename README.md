# Orbital Renew · Phase I

A Streamlit screening prototype for a research discussion. Under which assumptions
would studying debris recovery add value over disposal? The planner uses five
**fictional** items. It cannot recommend what to fly.

## Run locally

From the project root with Python 3.12, create the environment once, then run the
tests and start the dashboard. The app uses bundled data and artwork offline.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest -q
.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8512 --server.headless true
```

Open <http://127.0.0.1:8512>. On Windows use `py -3.12 -m venv .venv` and
`.\.venv\Scripts\python.exe` in place of `.venv/bin/python`.

## Try a comparison

1. Start in **Planning**. Tight assumes 120 kWh and 60 kg. Generous assumes
   400 kWh and 300 kg. Selecting either resets usable yield to 100% to reproduce
   the original scores. Editing a field switches the scenario to Custom.
2. Compare item decisions, energy, storage and usable kg. With Tight, change
   only yield to 80%. Look for the disposal decision that changes and the
   resource that prevents doing both.
3. Read **What to verify next**. F4 lacks a recovery energy estimate, so the
   search excludes that action while keeping disposal and skip available.
   Clear a budget or the yield to see how missing scenario inputs stop the
   comparison. A zero budget is known and can still allow a valid plan.

### What the numbers mean

- The exact searches sum arbitrary benefit points from
  [the fictional fixture](data/fictional_planning.json). Points have no monetary,
  profit or success-probability interpretation. Skip earns zero. Disposal earns
  its fixed points. The greedy comparator takes each known disposal that fits
  in list order. Expand the scoring section to see its result and the item inputs.
- For a recovery, assume the storage requirement equals the kg collected
  **before** sorting, which can be less than the object mass. Multiply both
  those kg and its full-yield points by the assumed usable fraction (yield % / 100).
  Energy and storage requirements stay fixed. One common yield applies to all
  items. No material properties or yields were measured.
- With identical limits the recovery-aware search includes every disposal-only
  plan. Its exact optimum can only tie or exceed the disposal-only optimum.
  A tie means recovery adds no points here. Equal scores favor fewer recoveries.
  The displayed first gain re-optimizes at whole percentages from 0 to 100
  for the current budgets. It describes only this model and its known actions.
- A known option that exceeds a budget is infeasible. Missing data leave an
  option unresolved. If a scenario input is unknown there is insufficient
  information to compare. Skipping all items fits any valid budgets.

## Separate demonstrations

**Historical Orbit** uses a stale 2008 ISS element set. The period comparison is
an arithmetic consistency check using the same mean motion. **Synthetic
Uncertainty** perturbs that example using seeded assumptions. Neither view
identifies debris, measures prediction accuracy or supplies planning inputs.
There is no live tracking, collision detection, flight control or hardware.

[Proposed teammate pilot](docs/PRESENTER_WALKTHROUGH.md) ·
[Verification report](docs/VERIFICATION_REPORT.md) ·
[Sources and limitations](docs/REFERENCE_NOTE.md)
