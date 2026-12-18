# ORBITAL RENEW — Phase I Computational Research Prototype

Phase I only: orbital data preparation, SGP4 propagation, synthetic uncertainty
analysis, mathematical modelling and preliminary (fictional-fixture) mission
optimization. Not the full nine-milestone project or integrated digital twin.
No autonomous flight/control, live rendezvous, real capture/disassembly,
hardware or commercial claims.

## Setup (exact)
```bash
cd orbital-renew-phase1
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```
## Tests
```bash
.venv/bin/python -m pytest -q
```
## Dashboard (from M5)
```bash
.venv/bin/streamlit run app.py
```
Offline after setup: bundled historical TLE fixture; no live feeds.
Environment recorded: Python 3.12.3; pinned deps in requirements.txt.
