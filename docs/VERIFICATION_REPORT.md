# Verification report (actual results, 2026-12-18)

- Environment: Python 3.12.3; numpy 2.5.5, plotly 7.2.0, pytest 9.2.0, sgp4 2.27, streamlit 1.68.0 (pinned in requirements.txt).
- TLE fixture checksums validated; file SHA-256 in data/provenance.json.
- Propagation epoch check: period 91.596 min (matches published mean-motion period, diff 0.0 min in test), epoch altitude ~342.1 km, speed ~7.705 km/s — within expected ISS-like band for this historical element set.
- GMAT validation: **not performed**.
- Uncertainty: seeded reproducibility tested; zero-sigma spread <1 mm (reconstruction tolerance); default study seed 42 n=200 horizon 180 min: mean spread ~0.93 km, p95 ~2.40 km, 200 valid / 0 failed. Synthetic inputs only.
- Planning: exact search; tight preset recovery-aware fictional score 104 vs disposal-only 92 vs greedy baseline 92; generous 309 vs 137 vs 137. Fictional scores, not profit.
- Dashboard: Streamlit AppTest smoke (both presets + changed inputs) in tests/test_dashboard.py.
- Not verified: GMAT comparison, real-world accuracy, hardware, commercial claims, projector legibility on physical projector.
