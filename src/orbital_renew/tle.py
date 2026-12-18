"""TLE parsing/validation (M1). Historical fixture only; no live feeds."""
from __future__ import annotations
import hashlib, json
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

class TLEError(ValueError): pass

def checksum(line: str) -> int:
    return (sum(int(c) for c in line[:68] if c.isdigit()) + line[:68].count("-")) % 10

@dataclass(frozen=True)
class TLE:
    name: str; line1: str; line2: str
    @property
    def catalog_number(self): return int(self.line1[2:7])
    @property
    def epoch(self) -> datetime:
        yy=int(self.line1[18:20]); year=2000+yy if yy<57 else 1900+yy
        day=float(self.line1[20:32])
        return datetime(year,1,1,tzinfo=timezone.utc)+timedelta(days=day-1)
    @property
    def inclination_deg(self): return float(self.line2[8:16])
    @property
    def eccentricity(self): return float("0."+self.line2[26:33].strip())
    @property
    def mean_motion_rev_day(self): return float(self.line2[52:63])
    @property
    def period_minutes(self): return 1440.0/self.mean_motion_rev_day
    def age_days(self, at: datetime) -> float: return (at-self.epoch).total_seconds()/86400
    def stale_for_purpose(self, at: datetime, max_age_days: float=14) -> bool:
        return self.age_days(at) > max_age_days

def parse_tle(text: str) -> TLE:
    lines=[l.rstrip("\n") for l in text.strip().splitlines() if l.strip()]
    if len(lines)==3: name, l1, l2 = lines
    elif len(lines)==2: name, l1, l2 = "UNNAMED", lines[0], lines[1]
    else: raise TLEError(f"Expected 2 or 3 lines, got {len(lines)}")
    for i,(l,exp) in enumerate(((l1,"1"),(l2,"2")),1):
        if len(l)!=69: raise TLEError(f"Line {i} must be 69 characters, got {len(l)}")
        if l[0]!=exp: raise TLEError(f"Line {i} must start with '{exp}'")
        if not l[68].isdigit() or checksum(l)!=int(l[68]):
            raise TLEError(f"Line {i} checksum mismatch: computed {checksum(l)}, found {l[68]!r}")
    if l1[2:7]!=l2[2:7]: raise TLEError("Catalog numbers differ between lines")
    tle=TLE(name.strip(),l1,l2)
    # numeric field validation
    try:
        _=tle.epoch; _=tle.inclination_deg; _=tle.eccentricity; mm=tle.mean_motion_rev_day
    except ValueError as e: raise TLEError(f"Non-numeric orbital field: {e}") from e
    if not (0 <= tle.eccentricity < 1): raise TLEError("Eccentricity out of range [0,1)")
    if mm<=0: raise TLEError("Mean motion must be positive")
    return tle

def load_fixture(data_dir: Path):
    tle_text=(data_dir/"historical_tle.txt").read_text()
    prov=json.loads((data_dir/"provenance.json").read_text())
    actual=hashlib.sha256(tle_text.encode()).hexdigest()
    if actual!=prov["sha256_of_file"]:
        raise TLEError(f"Fixture SHA-256 mismatch: {actual} != {prov['sha256_of_file']}")
    return parse_tle(tle_text), prov
