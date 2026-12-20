import sys
from copy import deepcopy
from pathlib import Path

import pytest

sys.path.insert(0, "src")
from orbital_renew.planning import baseline_rule, compare, first_gain_yield, load_fixture, optimize

fx = load_fixture(Path("data"))
METHODS = ("recovery_aware", "disposal_only", "baseline_greedy_disposal")


@pytest.mark.parametrize("preset,scores", [("tight", (104, 92, 92)), ("generous", (309, 137, 137))])
def test_presets_feasible_and_recovery_not_presumed(preset, scores):
    p = fx["presets"][preset]
    result = compare(fx, p["energy_kwh"], p["storage_kg"])
    assert all(result[key]["status"] == "feasible" for key in METHODS)
    assert tuple(result[key]["score"] for key in METHODS) == scores
    assert result["delta"] == scores[0] - scores[1]


def test_exact_boundary_feasible():
    result = optimize(fx, 15, 0, allow_recovery=False)
    assert result["status"] == "feasible"
    assert result["energy_used"] == 15
    assert result["plan"]["F4"] == "disposal"


def test_missing_requirement_unknown_not_zero():
    result = optimize(fx, 400, 300)
    assert result["plan"]["F4"] != "recovery"
    assert "unresolved" in result["unresolved_note"]
    assert result["missing_requirements"] == ["F4 recovery energy (kWh)"]


@pytest.mark.parametrize("field", ["energy_kwh", "storage_kg"])
def test_missing_disposal_requirement_is_excluded_even_in_greedy_plan(field):
    fixture = deepcopy(fx)
    del fixture["items"][0]["disposal"][field]
    result = compare(fixture, 400, 300)
    for method in METHODS:
        assert result[method]["plan"]["F1"] != "disposal"
        assert any("F1 disposal" in entry for entry in result[method]["missing_requirements"])


@pytest.mark.parametrize(
    "energy,storage,missing",
    [
        (None, 100, ["energy budget (kWh)"]),
        (120, None, ["storage budget (kg)"]),
        (None, None, ["energy budget (kWh)", "storage budget (kg)"]),
    ],
)
def test_missing_budget_unresolved(energy, storage, missing):
    result = compare(fx, energy, storage)
    assert result["status"] == "unresolved"
    assert result["missing"] == missing
    assert result["delta"] is None
    assert "Insufficient information" in result["explanation"]
    plans = [result[k] for k in METHODS]
    plans.extend([optimize(fx, energy, storage), baseline_rule(fx, energy, storage)])
    for plan in plans:
        assert plan["status"] == "unresolved"
        assert plan["plan"] is None and plan["score"] is None
        assert plan["usable_kg"] is None
        assert all(name in plan["reason"] for name in missing)


@pytest.mark.parametrize("energy,storage,score", [(0, 0, 0), (0, 60, 0), (120, 0, 92)])
def test_zero_is_a_known_budget(energy, storage, score):
    result = compare(fx, energy, storage)
    assert result["status"] == "feasible" and result["missing"] == []
    assert result["recovery_aware"]["score"] == result["disposal_only"]["score"] == score
    assert all(result[key]["usable_kg"] == 0 for key in METHODS)
    assert result["delta"] == 0
    assert "tie" in result["explanation"].lower()


def test_negative_budget_rejected():
    for method in (optimize, compare, baseline_rule):
        with pytest.raises(ValueError):
            method(fx, -1, 10)


def test_tight_budget_tradeoff():
    result = compare(fx, 120, 60)
    assert result["recovery_aware"]["energy_used"] <= 120
    assert result["recovery_aware"]["storage_used"] <= 60


def test_recovery_aware_can_only_tie_or_exceed_disposal():
    for energy in (0, 15, 80, 120, 400):
        for storage in (0, 40, 60, 300):
            for yield_pct in (0, 20, 75.5, 100):
                result = compare(fx, energy, storage, yield_pct)
                assert result["delta"] >= 0
                assert result["recovery_aware"]["score"] >= result["disposal_only"]["score"]
                assert result["disposal_only"]["score"] >= result["baseline_greedy_disposal"]["score"]


def test_yield_scales_recovery_points_and_usable_mass_and_tie_prefers_disposal():
    # F5 costs 80 kWh + 60 kg for 70 points, disposal earns 28 points.
    single = {"items": [fx["items"][4]]}
    full = compare(single, 80, 60)
    half = compare(single, 80, 60, yield_pct=50)
    tie = compare(single, 80, 60, yield_pct=40)
    assert half["recovery_aware"]["score"] == 35
    assert half["delta"] == 7
    assert half["recovery_aware"]["energy_used"] == 80
    assert half["recovery_aware"]["storage_used"] == 60
    assert full["recovery_aware"]["usable_kg"] == 60
    assert half["recovery_aware"]["usable_kg"] == 30
    assert half["disposal_only"]["usable_kg"] == half["baseline_greedy_disposal"]["usable_kg"] == 0
    assert full["disposal_only"] == half["disposal_only"] == tie["disposal_only"]
    assert tie["delta"] == 0
    assert tie["recovery_aware"]["plan"]["F5"] == "disposal"


def test_zero_yield_and_unknown_yield_are_different():
    zero = compare(fx, 400, 300, yield_pct=0)
    assert zero["delta"] == 0
    assert zero["recovery_aware"]["plan"] == zero["disposal_only"]["plan"]
    unknown = compare(fx, 400, 300, yield_pct=None)
    assert unknown["status"] == "unresolved"
    assert unknown["missing"] == ["usable yield (%)"]
    assert unknown["recovery_aware"]["usable_kg"] is None
    assert unknown["delta"] is None


def test_disposal_storage_cannot_contribute_to_usable_mass():
    fixture = deepcopy(fx)
    fixture["items"][3]["disposal"]["storage_kg"] = 2
    plan = optimize(fixture, 400, 300, yield_pct=80)
    assert plan["plan"]["F4"] == "disposal"
    assert plan["storage_used"] == 292
    assert plan["usable_kg"] == 290 * 0.8


@pytest.mark.parametrize("yield_pct", [-1, 101, float("nan")])
def test_invalid_yield_rejected(yield_pct):
    with pytest.raises(ValueError):
        compare(fx, 400, 300, yield_pct)


@pytest.mark.parametrize(
    "energy,storage,expected", [(120, 60, 83), (400, 300, 36), (120, 0, None), (0, 60, None)]
)
def test_first_whole_yield_reoptimizes_with_same_limits(energy, storage, expected):
    assert first_gain_yield(fx, energy, storage) == expected
    if expected is not None:
        assert compare(fx, energy, storage, expected - 1)["delta"] == 0
        assert compare(fx, energy, storage, expected)["delta"] > 0
    else:
        assert compare(fx, energy, storage, 100)["delta"] == 0


def test_yield_sensitivity_unavailable_for_unknown_limits():
    assert first_gain_yield(fx, None, 60) is None
    assert first_gain_yield(fx, 120, None) is None
