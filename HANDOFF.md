# HANDOFF

## M1 — Orbital data and provenance
- Historical ISS example TLE fixture (epoch 2008-09-20) with provenance.json + SHA-256; structure/checksum validation, stale-for-purpose flag. No debris inference, no live feed.
- Run: `.venv/bin/python -m pytest -q`
- Limitations: historical/stale element set, demonstration only.
- Next: M2 SGP4 propagation + visualization.

## M2 — Propagation and visualization
- SGP4 (TEME, km/km/s, UTC), bounded interval, failed samples preserved as gaps; Plotly Earth+trajectory; period arithmetic consistency and a rough altitude sanity check only. No GMAT validation.
- M1 backup: remote commit f5503ca4d8cd2f984466e5bd9027240f7d30ae2b; Drive ZIP orbital-renew-phase1-M01-a23be01.zip sha256 8153721e227c8e25e373d4aa073d4d5f657894eeaebc635a4a29a9b5c5a5519b.
- Next: M3 seeded synthetic uncertainty.

## M3 — Uncertainty analysis
- Seeded synthetic perturbations (mean anomaly + mean motion), deterministic comparison, spread mean/std/p95/max, valid/failed counts. Explicitly not measured covariance/accuracy.
- M2 backup: remote 2f728ef6f9204b3773ff77c91d822a161fecfee0; Drive ZIP orbital-renew-phase1-M02-1ac1848.zip sha256 f4eee8fe128b012da6df2c7e956680058a4e2ab8dc775a95a692be92f8ef31ea.
- Next: M4 fictional planning optimization.

## M4 — Fictional planning optimization
- Exact search, disposal vs recovery, disposal-only + greedy baseline comparisons, feasible/infeasible/unresolved, missing requirement = unknown. The exact recovery-aware optimum includes disposal-only choices and can tie or exceed their score. Points represent fictional benefits.
- M3 backup: remote cde275109d1b945e2a3f882cd23ab3d15a8b31d0; Drive ZIP orbital-renew-phase1-M03-dfc8b41.zip sha256 cba535ffa4ee0bc16817fcc3a8e86d84db29007f1c7a8bef70552dff3b0ea702.
- Next: M5 Streamlit dashboard + deliverables.

## M5 — Dashboard and deliverables
- Streamlit app.py: Planning opens first. Historical Orbit and Synthetic Uncertainty are separate demonstrations. Tight, Generous and Custom recalculate on input.
- Docs: VERIFICATION_REPORT, PRESENTER_WALKTHROUGH, REFERENCE_NOTE.
- M4 backup: remote 5b0d8cebe271ab94fd102ac9d3cf645de2ce298c; Drive ZIP orbital-renew-phase1-M04-51bd4b3.zip sha256 9943015fcc446a70f012b0b5b32b5872480484869034d2fe164da34aeaab17bb.
- Phase I screening update based on audited main `d7c0e99911dee87f2719668ae5a0a7cc9386f4db`. No changes to the fixtures, uncertainty algorithm, propagation calculations or pinned dependencies.
- Planning separates missing budgets from zero throughout the exact and greedy paths. The usable-yield assumption changes the benefit and usable kg without reducing energy or collection storage.
- See [checks and result changes](docs/VERIFICATION_REPORT.md) and the [proposed pilot](docs/PRESENTER_WALKTHROUGH.md). No participant results or flight recommendations.
