import sys; sys.path.insert(0,"src")
from pathlib import Path
import pytest
from orbital_renew.planning import load_fixture, optimize, compare, baseline_rule
fx=load_fixture(Path("data"))
def test_presets_feasible_and_recovery_not_presumed():
    for name,p in fx["presets"].items():
        c=compare(fx,p["energy_kwh"],p["storage_kg"])
        assert c["recovery_aware"]["status"]=="feasible"
        assert c["recovery_aware"]["score"]>=c["disposal_only"]["score"]
        assert c["recovery_aware"]["score"]>=c["baseline_greedy_disposal"]["score"]
def test_exact_boundary_feasible():
    # F4 disposal exactly 15 kWh
    r=optimize(fx,15,0,allow_recovery=False); assert r["status"]=="feasible" and r["energy_used"]<=15
    r0=optimize(fx,0,0); assert r0["status"]=="feasible" and r0["score"]==0
def test_missing_requirement_unknown_not_zero():
    r=optimize(fx,400,300)
    assert r["plan"]["F4"]!="recovery"  # unknown energy never assumed zero/free
    assert "unresolved" in r["unresolved_note"]
def test_missing_budget_unresolved():
    assert optimize(fx,None,100)["status"]=="unresolved"
def test_negative_budget_rejected():
    with pytest.raises(ValueError): optimize(fx,-1,10)
def test_tight_budget_tradeoff():
    c=compare(fx,120,60); print(c)
    assert c["recovery_aware"]["energy_used"]<=120 and c["recovery_aware"]["storage_used"]<=60
