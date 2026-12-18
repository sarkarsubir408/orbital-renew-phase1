import sys; sys.path.insert(0,"src")
from pathlib import Path
import pytest
from orbital_renew.tle import load_fixture
from orbital_renew.uncertainty import run_study
tle,_=load_fixture(Path("data"))
def test_seeded_reproducible():
    a=run_study(tle,seed=7,n=50); b=run_study(tle,seed=7,n=50)
    assert a==b
def test_different_seed_differs():
    assert run_study(tle,seed=7,n=50)["spread_km_mean"]!=run_study(tle,seed=8,n=50)["spread_km_mean"]
def test_zero_sigma_zero_spread():
    r=run_study(tle,seed=1,n=10,sigma_mean_anomaly_deg=0,sigma_mean_motion_frac=0)
    assert r["spread_km_max"]<1e-3 and r["n_valid"]==10 and r["n_failed"]==0
def test_spread_grows_with_sigma():
    small=run_study(tle,seed=3,n=100,sigma_mean_anomaly_deg=0.001)
    big=run_study(tle,seed=3,n=100,sigma_mean_anomaly_deg=0.1)
    assert big["spread_km_mean"]>small["spread_km_mean"]
def test_invalid_n():
    with pytest.raises(ValueError): run_study(tle,n=1)
