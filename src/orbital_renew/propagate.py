"""SGP4 propagation (M2). Frame: TEME; units km, km/s; time UTC."""
from __future__ import annotations
import math
from dataclasses import dataclass
from sgp4.api import Satrec
EARTH_RADIUS_KM=6378.137
@dataclass
class Sample:
    minutes_from_epoch: float; error: int
    position_km: tuple|None; velocity_km_s: tuple|None
    @property
    def altitude_km(self):
        if not self.position_km: return None
        return math.sqrt(sum(c*c for c in self.position_km))-EARTH_RADIUS_KM
    @property
    def speed_km_s(self):
        if not self.velocity_km_s: return None
        return math.sqrt(sum(c*c for c in self.velocity_km_s))

def propagate(tle, start_min: float=0, duration_min: float=180, step_min: float=2):
    if duration_min<=0 or duration_min>7*24*60: raise ValueError("duration must be in (0, 10080] minutes")
    if step_min<=0 or step_min>duration_min: raise ValueError("step must be in (0, duration]")
    sat=Satrec.twoline2rv(tle.line1,tle.line2)
    out=[]; t=start_min
    while t<=start_min+duration_min+1e-9:
        jd=sat.jdsatepoch + sat.jdsatepochF + t/1440.0
        err,r,v=sat.sgp4(jd,0.0)
        if err!=0: out.append(Sample(t,err,None,None))  # failure preserved as gap
        else: out.append(Sample(t,0,tuple(r),tuple(v)))
        t+=step_min
    return out

def verification(tle):
    """Check the historical ISS fixture's arithmetic and rough altitude band.

    Both periods use the same TLE mean motion. Agreement cannot verify a
    propagated state vector. The 300–400 km band is a rough sanity check.
    """
    epoch = propagate(tle, 0, 2, 2)[0]
    fixture_period = 1440 / 15.72125391  # Minutes per day / fixture revolutions per day.
    return {
        "period_check": "Arithmetic consistency only. Both periods use the same TLE mean motion.",
        "period_min": tle.period_minutes,
        "period_reference_min": fixture_period,
        "period_diff_min": abs(tle.period_minutes - fixture_period),
        "epoch_altitude_km": epoch.altitude_km,
        "epoch_speed_km_s": epoch.speed_km_s,
        "altitude_in_expected_band": epoch.altitude_km is not None and 300 < epoch.altitude_km < 400,
        "gmat_validation": "not performed",
    }
