"""Exact search and a greedy comparator on fictional Phase I items only."""

from __future__ import annotations

import itertools
import json
import math
from decimal import Decimal
from pathlib import Path
from typing import NamedTuple


def load_fixture(data_dir: Path):
    return json.loads((data_dir / "fictional_planning.json").read_text(encoding="utf-8"))


class Option(NamedTuple):
    action: str
    energy: float
    storage: float
    points: Decimal
    usable_kg: Decimal = Decimal(0)


SKIP = Option("skip", 0, 0, Decimal(0))
REQUIREMENTS = {
    "energy_kwh": "energy (kWh)",
    "storage_kg": "storage (kg)",
    "score": "score",
}


def _missing_inputs(energy, storage, yield_pct=100):
    missing = []
    for name, value in (
        ("energy budget (kWh)", energy),
        ("storage budget (kg)", storage),
        ("usable yield (%)", yield_pct),
    ):
        if value is None:
            missing.append(name)
        elif not math.isfinite(value) or value < 0:
            raise ValueError(f"{name} must be finite and nonnegative")
    if yield_pct is not None and yield_pct > 100:
        raise ValueError("Usable yield cannot exceed 100%")
    return missing


def _unresolved(missing):
    return {
        "status": "unresolved",
        "missing": missing,
        "plan": None,
        "score": None,
        "usable_kg": None,
        "reason": f"Insufficient information. Missing {', '.join(missing)}.",
    }


def _choices(items, allow_recovery, yield_pct):
    """Exclude unknown actions from search while retaining their information gaps."""
    fraction = Decimal(str(yield_pct)) / 100
    actions = ("disposal", "recovery") if allow_recovery else ("disposal",)
    missing = []
    choices = []
    for item in items:
        options = [SKIP]
        for action in actions:
            rule = item[action]
            gaps = [label for key, label in REQUIREMENTS.items() if rule.get(key) is None]
            if gaps:
                missing.extend(f"{item['id']} {action} {gap}" for gap in gaps)
                continue
            points = Decimal(str(rule["score"]))
            usable_kg = Decimal(0)
            if action == "recovery":
                points *= fraction
                usable_kg = Decimal(str(rule["storage_kg"])) * fraction
            options.append(Option(action, rule["energy_kwh"], rule["storage_kg"], points, usable_kg))
        choices.append(options)
    return choices, missing


def _result(items, plan, energy_budget, storage_budget, missing):
    energy = sum(o.energy for o in plan)
    storage = sum(o.storage for o in plan)
    limits = (("energy", energy, energy_budget), ("storage", storage, storage_budget))
    return {
        "status": "feasible",
        "score": float(sum(o.points for o in plan)),
        "usable_kg": float(sum(o.usable_kg for o in plan)),
        "plan": {item["id"]: o.action for item, o in zip(items, plan, strict=True)},
        "energy_used": energy,
        "storage_used": storage,
        "energy_budget": energy_budget,
        "storage_budget": storage_budget,
        "binding_constraints": [name for name, used, limit in limits if used == limit],
        "missing_requirements": missing,
        "unresolved_note": f"Excluded unresolved actions. Missing {', '.join(missing)}." if missing else "",
    }


def optimize(fixture, energy_budget, storage_budget, allow_recovery=True, yield_pct=100):
    """Maximize fictional points. Assumed yield scales recovery points and usable mass.

    Recovery storage is the mass collected before sorting. Its energy and
    capacity requirements stay fixed regardless of the usable fraction.
    At equal scores prefer fewer recoveries. Decimal arithmetic avoids floating
    point tie breaks. Skipping all items is feasible even with zero budgets.
    """
    if not allow_recovery:
        yield_pct = 100  # Disposal has no yield input.
    missing = _missing_inputs(energy_budget, storage_budget, yield_pct)
    if missing:
        return _unresolved(missing)
    items = fixture["items"]
    choices, gaps = _choices(items, allow_recovery, yield_pct)
    best = best_key = None
    for combo in itertools.product(*choices):
        if sum(o.energy for o in combo) > energy_budget or sum(o.storage for o in combo) > storage_budget:
            continue  # Known requirements exceed a limit, so this plan is infeasible.
        key = (sum(o.points for o in combo), -sum(o.action == "recovery" for o in combo))
        if best_key is None or key > best_key:
            best, best_key = combo, key
    if best is None:
        return {"status": "infeasible", "plan": None, "score": None, "usable_kg": None}
    return _result(items, best, energy_budget, storage_budget, gaps)


def baseline_rule(fixture, energy_budget, storage_budget):
    """Greedily dispose in fixture order when known requirements fit."""
    missing = _missing_inputs(energy_budget, storage_budget)
    if missing:
        return _unresolved(missing)
    items = fixture["items"]
    choices, gaps = _choices(items, False, 100)
    plan = []
    energy = storage = 0
    for options in choices:
        # The only non-skip action in this search is disposal, if fully specified.
        option = options[-1]
        if energy + option.energy > energy_budget or storage + option.storage > storage_budget:
            option = SKIP
        plan.append(option)
        energy += option.energy
        storage += option.storage
    return _result(items, plan, energy_budget, storage_budget, gaps)


def compare(fixture, energy_budget, storage_budget, yield_pct=100):
    """Compare only fully specified choices under identical fictional budgets."""
    recovery = optimize(fixture, energy_budget, storage_budget, yield_pct=yield_pct)
    disposal = optimize(fixture, energy_budget, storage_budget, allow_recovery=False)
    result = {
        "recovery_aware": recovery,
        "disposal_only": disposal,
        "baseline_greedy_disposal": baseline_rule(fixture, energy_budget, storage_budget),
        "status": recovery["status"],
        "missing": recovery.get("missing", []),
        "delta": None,
    }
    if result["missing"]:
        result["explanation"] = recovery["reason"] + " No comparison or recommendation is possible."
    elif recovery["status"] == "infeasible" or disposal["status"] == "infeasible":
        result["status"] = "infeasible"
        result["explanation"] = "No feasible comparison fits the known limits."
    else:
        delta = Decimal(str(recovery["score"])) - Decimal(str(disposal["score"]))
        result["delta"] = float(delta)
        finding = (
            "A tie means allowing recovery adds no points under these assumptions."
            if delta == 0
            else "Allowing recovery adds points among the fully specified options."
        )
        result["explanation"] = (
            f"{finding} The exact recovery-aware search can still dispose or skip every item. "
            "It includes every disposal-only plan, so its score can only tie or exceed the "
            "disposal-only optimum. This fictional result gives no real-world recommendation."
        )
    return result


def first_gain_yield(fixture, energy_budget, storage_budget):
    """First whole yield percent with a gain. None if unknown or no gain.

    Interpret this only for feasible comparisons. compare() names missing budgets.
    """
    disposal = optimize(fixture, energy_budget, storage_budget, allow_recovery=False)
    if disposal["status"] != "feasible":
        return None
    # The fixture has only five items. Re-optimize rather than holding one plan fixed.
    for pct in range(101):
        plan = optimize(fixture, energy_budget, storage_budget, yield_pct=pct)
        if plan["score"] > disposal["score"]:
            return pct
    return None
