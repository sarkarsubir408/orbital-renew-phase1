import sys; sys.path.insert(0,"src")
from pathlib import Path
import pytest
from orbital_renew.tle import load_fixture
from orbital_renew.propagate import propagate, verification
from orbital_renew.viz import orbit_figure
tle,_=load_fixture(Path("data"))
def test_propagation_samples():
    s=propagate(tle,0,180,2); assert len(s)==91
    assert all(x.error==0 and x.position_km for x in s)
    assert 300 < s[0].altitude_km < 400 and 7 < s[0].speed_km_s < 8.5
def test_invalid_interval():
    with pytest.raises(ValueError): propagate(tle,0,0,1)
    with pytest.raises(ValueError): propagate(tle,0,999999,1)
def test_failure_preserved_as_gap(monkeypatch):
    import orbital_renew.propagate as p
    orig=p.Satrec.twoline2rv
    class Fake:
        jdsatepoch=2454729.5; jdsatepochF=0.51782528
        def sgp4(self,jd,fr): return (6,(0,0,0),(0,0,0))
    monkeypatch.setattr(p.Satrec,"twoline2rv",staticmethod(lambda a,b: Fake()))
    s=p.propagate(tle,0,4,2); assert len(s)==3 and all(x.error==6 and x.position_km is None for x in s)
def test_verification():
    v=verification(tle); assert v["period_diff_min"]<1e-6; assert v["altitude_in_expected_band"]; assert v["gmat_validation"]=="not performed"
def test_figure_builds():
    fig=orbit_figure(propagate(tle,0,60,5)); assert len(fig.data)>=2
