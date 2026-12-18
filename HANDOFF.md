# HANDOFF

## M1 — Orbital data and provenance
- Historical ISS example TLE fixture (epoch 2008-09-20) with provenance.json + SHA-256; structure/checksum validation, stale-for-purpose flag. No debris inference, no live feed.
- Run: `.venv/bin/python -m pytest -q`
- Limitations: historical/stale element set, demonstration only.
- Next: M2 SGP4 propagation + visualization.

## M2 — Propagation and visualization
- SGP4 (TEME, km/km/s, UTC), bounded interval, failed samples preserved as gaps; Plotly Earth+trajectory; verification vs published period/altitude band. GMAT validation: not performed.
- M1 backup: remote commit f5503ca4d8cd2f984466e5bd9027240f7d30ae2b; Drive ZIP orbital-renew-phase1-M01-a23be01.zip sha256 8153721e227c8e25e373d4aa073d4d5f657894eeaebc635a4a29a9b5c5a5519b.
- Next: M3 seeded synthetic uncertainty.
