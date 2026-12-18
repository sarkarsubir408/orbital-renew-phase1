"""Fictional planning optimization (M4). Exact search over small fixture.
FICTIONAL items/scores only; historical orbit data is never used here."""
from __future__ import annotations
import itertools, json
from pathlib import Path
def load_fixture(data_dir: Path): return json.loads((data_dir/"fictional_planning.json").read_text())

def _options(item, allow_recovery=True):
    opts=[("skip",0,0,0)]
    for action in (["disposal","recovery"] if allow_recovery else ["disposal"]):
        r=item[action]
        if r.get("energy_kwh") is None or r.get("storage_kg") is None:
            opts.append((action,None,None,r["score"]))  # unknown, not zero
        else: opts.append((action,r["energy_kwh"],r["storage_kg"],r["score"]))
    return opts

def optimize(fixture, energy_budget, storage_budget, allow_recovery=True):
    if energy_budget is None or storage_budget is None:
        return {"status":"unresolved","reason":"missing budget (unknown, not zero)","plan":None}
    if energy_budget<0 or storage_budget<0: raise ValueError("budgets must be >= 0")
    items=fixture["items"]; best=None; unresolved=[]
    for combo in itertools.product(*[_options(i,allow_recovery) for i in items]):
        if any(c[1] is None for c in combo):
            unresolved.append(combo); continue
        e=sum(c[1] for c in combo); s=sum(c[2] for c in combo); score=sum(c[3] for c in combo)
        if e<=energy_budget and s<=storage_budget:  # exact boundary feasible
            if best is None or score>best["score"]:
                best={"status":"feasible","score":score,"energy_used":e,"storage_used":s,
                      "energy_budget":energy_budget,"storage_budget":storage_budget,
                      "plan":{items[i]["id"]:combo[i][0] for i in range(len(items))}}
    if best is None:
        return {"status":"infeasible","plan":None,"unresolved_combinations":len(unresolved)}
    best["unresolved_note"]=("Some combinations unresolved due to missing requirements "
        f"({len(unresolved)} combos); unknown treated as unknown, not zero.") if unresolved else ""
    best["binding_constraints"]=[n for n,u,b in
        (("energy",best["energy_used"],energy_budget),("storage",best["storage_used"],storage_budget)) if u==b]
    return best

def baseline_rule(fixture, energy_budget, storage_budget):
    """Simple greedy baseline: disposal in listed order until budgets run out."""
    e=s=score=0; plan={}
    for item in fixture["items"]:
        r=item["disposal"]
        if r["energy_kwh"] is not None and e+r["energy_kwh"]<=energy_budget and s+r["storage_kg"]<=storage_budget:
            plan[item["id"]]="disposal"; e+=r["energy_kwh"]; s+=r["storage_kg"]; score+=r["score"]
        else: plan[item["id"]]="skip"
    return {"status":"feasible","score":score,"energy_used":e,"storage_used":s,"plan":plan}

def compare(fixture, energy_budget, storage_budget):
    rec=optimize(fixture,energy_budget,storage_budget,True)
    disp=optimize(fixture,energy_budget,storage_budget,False)
    base=baseline_rule(fixture,energy_budget,storage_budget)
    return {"recovery_aware":rec,"disposal_only":disp,"baseline_greedy_disposal":base,
      "explanation":"Recovery-aware may win, tie, or lose depending on budgets; fictional score is not profit."}
