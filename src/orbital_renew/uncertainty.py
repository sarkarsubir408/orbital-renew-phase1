"""Seeded SYNTHETIC uncertainty study (M3).
Perturbations are assumed inputs for sensitivity illustration only.
This is NOT measured orbital covariance or real-world predictive accuracy."""
from __future__ import annotations
import math
import numpy as np
from sgp4.api import Satrec, WGS72

def _perturbed_sat(tle, d_mean_anomaly_rad, d_mean_motion_frac):
    base=Satrec.twoline2rv(tle.line1,tle.line2)
    s=Satrec()
    epoch_days=base.jdsatepoch+base.jdsatepochF-2433281.5  # days since 1949-12-31 (SGP4 epoch convention)
    s.sgp4init(WGS72,"i",base.satnum,epoch_days,base.bstar,base.ndot,base.nddot,
               base.ecco,base.argpo,base.inclo,base.mo+d_mean_anomaly_rad,
               base.no_kozai*(1+d_mean_motion_frac),base.nodeo)
    return s

def run_study(tle, seed=42, n=200, horizon_min=180.0,
              sigma_mean_anomaly_deg=0.01, sigma_mean_motion_frac=1e-6):
    if n<2 or n>5000: raise ValueError("n must be in [2,5000]")
    if horizon_min<=0 or horizon_min>10080: raise ValueError("horizon out of range")
    rng=np.random.default_rng(seed)
    base=Satrec.twoline2rv(tle.line1,tle.line2)
    jd=base.jdsatepoch+base.jdsatepochF+horizon_min/1440.0
    err,r0,v0=base.sgp4(jd,0.0)
    if err!=0: raise ValueError(f"deterministic propagation failed, SGP4 error {err}")
    dists=[]; failed=0
    for _ in range(n):
        dma=float(rng.normal(0,math.radians(sigma_mean_anomaly_deg)))
        dmm=float(rng.normal(0,sigma_mean_motion_frac))
        s=_perturbed_sat(tle,dma,dmm)
        e,r,v=s.sgp4(jd,0.0)
        if e!=0: failed+=1; continue
        dists.append(math.dist(r,r0))
    a=np.array(dists)
    return {"label":"SYNTHETIC perturbations - assumed inputs only, not measured covariance",
      "seed":seed,"n_requested":n,"n_valid":int(len(a)),"n_failed":failed,
      "horizon_min":horizon_min,"sigma_mean_anomaly_deg":sigma_mean_anomaly_deg,
      "sigma_mean_motion_frac":sigma_mean_motion_frac,
      "deterministic_position_km":tuple(r0),
      "spread_km_mean":float(a.mean()) if len(a) else None,
      "spread_km_std":float(a.std(ddof=1)) if len(a)>1 else None,
      "spread_km_p95":float(np.percentile(a,95)) if len(a) else None,
      "spread_km_max":float(a.max()) if len(a) else None}
