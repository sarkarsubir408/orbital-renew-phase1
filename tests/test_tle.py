import sys; sys.path.insert(0,"src")
from pathlib import Path
from datetime import datetime, timezone
import pytest
from orbital_renew.tle import parse_tle, load_fixture, TLEError, checksum
GOOD=Path("data/historical_tle.txt").read_text()
def test_fixture_valid_and_provenance():
    tle,prov=load_fixture(Path("data"))
    assert tle.catalog_number==25544 and prov["sha256_of_file"]
    assert tle.epoch.year==2008
def test_checksum_rejected():
    bad=GOOD.replace("2927","2928")
    with pytest.raises(TLEError,match="checksum"): parse_tle(bad)
def test_malformed_length_rejected():
    with pytest.raises(TLEError,match="69"): parse_tle("1 short\n2 short")
def test_wrong_line_order_rejected():
    lines=GOOD.strip().splitlines()
    with pytest.raises(TLEError): parse_tle("\n".join([lines[0],lines[2],lines[1]]))
def test_stale_flag():
    tle,_=load_fixture(Path("data"))
    assert tle.stale_for_purpose(datetime(2026,12,18,tzinfo=timezone.utc))
    assert not tle.stale_for_purpose(tle.epoch)
def test_period_approx():
    tle,_=load_fixture(Path("data")); assert 91 < tle.period_minutes < 92
