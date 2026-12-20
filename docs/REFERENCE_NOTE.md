# Phase I sources and scope

## Original project references
- ORBITAL RENEW proposal PDF supplied by Subir, Sections 7, 10, 12 read for scope.
- Wikipedia, "Two-line element set" (accessed 2026-12-18): historical ISS example TLE and field definitions. https://en.wikipedia.org/wiki/Two-line_element_set
- python-sgp4 library documentation/API as installed (sgp4 2.27): Satrec.twoline2rv, sgp4init, WGS72.
- Streamlit AppTest documentation as installed (streamlit 1.68.0) for the original dashboard smoke test.
- GMAT: not run; validation not performed. No live TLE feeds used.

## Screening update

The only planning data are the five invented items and two presets in
`data/fictional_planning.json`. Usable yield is a hypothetical common sorting
fraction. There is no empirical calibration connecting the points to a mission.

The ISS fixture's 15.72125391 revolutions/day gives 1440 / 15.72125391 minutes.
The comparison repeats this same arithmetic. The altitude band of 300–400 km
is a coarse check for this historical example. Neither check independently
validates a trajectory. The plotted Earth and the altitude estimate assume a
sphere of radius 6378.137 km.

## Offline SGP4 functional check

[David Vallado, Paul Crawford, Richard Hujsak and T. S. Kelso, *Revisiting
Spacetrack Report #3*, AIAA 2006-6753](https://celestrak.org/publications/AIAA/2006-6753/).
The test uses the published verification data distributed with the existing
`sgp4==2.27` dependency. For Vanguard 1 (catalog 00005), see `SGP4-VER.TLE`
lines 3–4 (first 69 characters) and `tcppver.out` lines 2–3 (first seven fields).

- Epoch 2000-06-27 18:50:19.733568 UTC. Compare at epoch and +360 minutes.
- TEME Cartesian position in km and velocity in km/s, SGP4 default WGS-72.
- Absolute tolerance per component is 0.001 km and 0.000001 km/s respectively,
  with zero relative tolerance. These are regression tolerances allowing for
  printed precision and the propagation wrapper's single floating-point Julian date.
- This checks the parser and propagation path against a known SGP4 example.
  The library and reference share the same model. No measured orbital states,
  independent trajectory validation or GMAT results are involved.
