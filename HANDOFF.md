# HANDOFF

## M1 — Orbital data and provenance
- Historical ISS example TLE fixture (epoch 2008-09-20) with provenance.json + SHA-256; structure/checksum validation, stale-for-purpose flag. No debris inference, no live feed.
- Run: `.venv/bin/python -m pytest -q`
- Limitations: historical/stale element set, demonstration only.
- Next: M2 SGP4 propagation + visualization.
