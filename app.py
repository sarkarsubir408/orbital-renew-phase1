"""Orbital Renew Phase I. The planner consumes only the fictional fixture."""

import sys
from base64 import b64encode
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from orbital_renew.planning import compare, first_gain_yield
from orbital_renew.planning import load_fixture as load_planning
from orbital_renew.propagate import propagate, verification
from orbital_renew.tle import load_fixture
from orbital_renew.uncertainty import run_study
from orbital_renew.viz import orbit_figure

DATA = ROOT / "data"
st.set_page_config(page_title="Orbital Renew · Phase I", layout="wide")


def illustration(name):
    svg = (ROOT / "assets" / name).read_bytes()
    return "data:image/svg+xml;base64," + b64encode(svg).decode("ascii")


def choose_preset(presets):
    name = st.session_state.get("preset", "tight")
    limits = presets.get(name, {"energy_kwh": 200, "storage_kg": 100})
    st.session_state.update(energy=limits["energy_kwh"], storage=limits["storage_kg"], yield_pct=100)


def mark_custom():
    st.session_state.preset = "custom"


def scenario_inputs(fixture):
    presets = fixture["presets"]
    if "energy" not in st.session_state:
        choose_preset(presets)
    with st.container(key="scenario"):
        columns = st.columns([1.05, 1, 1, 1])
        columns[0].selectbox(
            "Fictional scenario", [*presets, "custom"], format_func=str.title, key="preset",
            on_change=choose_preset, args=(presets,), persist_state="page",
        )
        for column, key, label, limit in zip(
            columns[1:],
            ("energy", "storage", "yield_pct"),
            ("Energy budget (kWh)", "Storage limit (kg)", "Assumed yield (%)"),
            (1000, 1000, 100),
        ):
            column.number_input(
                label, 0, limit, value=None, step=1, key=key, placeholder="Unknown",
                on_change=mark_custom, persist_state="page",
            )
        st.markdown("Yield is the assumed usable share after sorting. Presets start at 100%. "
                   "Clear a field for unknown. Zero is a valid limit.")
    return st.session_state.energy, st.session_state.storage, st.session_state.yield_pct


def resource_bar(label, amount, limit, unit):
    # A zero limit is a known, empty budget. Never divide by it.
    width = 100 * amount / limit if limit else 0
    return (
        f'<div class="resource"><span>{label}</span><b>{amount:g} / {limit:g} {unit}</b></div>'
        f'<div class="track" aria-hidden="true"><i style="width:{width:.2f}%"></i></div>'
    )


def action_ids(plan, action):
    return ", ".join(key for key, value in plan.items() if value == action) or "None"


def outcome(title, result, recovery):
    # Only numeric outputs and IDs from the bundled, fictional fixture appear here.
    kind = "recovery" if recovery else "disposal"
    plan = result["plan"]
    actions = "".join(
        f"<div><dt>{label}</dt><dd>{action_ids(plan, action)}</dd></div>"
        for action, label in (("recovery", "Recover"), ("disposal", "Dispose"), ("skip", "Skip"))
    )
    return (
        f'<section class="outcome {kind}"><h3>{title}</h3>'
        f'<div class="tally"><div><strong>{result["score"]:g}</strong> points</div>'
        f'<div><strong>{result["usable_kg"]:g}</strong> kg usable</div></div>'
        + resource_bar("Energy", result["energy_used"], result["energy_budget"], "kWh")
        + resource_bar("Storage", result["storage_used"], result["storage_budget"], "kg")
        + f'<dl>{actions}</dl></section>'
    )


def tradeoff(fixture, results, yield_pct):
    """Explain the selected alternatives, including what was displaced."""
    rec = results["recovery_aware"]
    disp = results["disposal_only"]
    energy, storage = rec["energy_budget"], rec["storage_budget"]
    if results["delta"] == 0:
        known = [i["recovery"] for i in fixture["items"] if i["recovery"].get("energy_kwh") is not None
                 and i["recovery"].get("storage_kg") is not None]
        if not energy:
            return "With zero energy, neither plan can process an item. Both skip all five."
        if not any(r["energy_kwh"] <= energy and r["storage_kg"] <= storage for r in known):
            return (f"No fully specified recovery fits both {energy:g} kWh and {storage:g} kg. "
                    "Both plans can still dispose of items or skip them.")
        return (f"At {yield_pct:g}% yield, recovery earns too few points to improve on disposal "
                "within these limits. Equal scores favor fewer recoveries.")

    recovered = action_ids(rec["plan"], "recovery")
    changes = [f"At {yield_pct:g}% yield, recovering {recovered} provides {rec['usable_kg']:g} kg of usable material."]
    displaced = [item for item in fixture["items"] if disp["plan"][item["id"]] == "disposal"
                 and rec["plan"][item["id"]] == "skip"]
    if displaced:
        energy_needed = sum(i["disposal"]["energy_kwh"] for i in displaced)
        shortfall = rec["energy_used"] + energy_needed - energy
        ids = ", ".join(i["id"] for i in displaced)
        changes.append(f"Also disposing of {ids} would exceed the energy budget "
                       f"by {shortfall:g} kWh.")
    else:
        changes.append(f"The plan leaves {energy - rec['energy_used']:g} kWh and "
                       f"{storage - rec['storage_used']:g} kg of storage unused.")
    return " ".join(changes)


def show_details(fixture, results):
    with st.expander("Scoring, item assumptions and greedy baseline"):
        st.write(results["explanation"])
        st.markdown(
            "Each item has three choices. Skip earns zero. Disposal earns fixed points. "
            "Recovery earns its full-yield points × assumed yield / 100. The same fraction "
            "applied to collected kg gives usable kg. Energy and pre-sorting storage stay fixed. "
            "Collected material is only a portion of each fictional object."
        )
        st.write("A known option over budget is infeasible. An option with a missing "
                 "requirement stays unresolved. Skipping everything is always feasible.")
        rows = []
        for item in fixture["items"]:
            for action in ("disposal", "recovery"):
                rule = item[action]
                rows.append({
                    "Item": item["id"], "Action": action.title(),
                    "Energy (kWh)": str(rule["energy_kwh"]) if rule["energy_kwh"] is not None else "Missing",
                    "Storage (kg)": rule["storage_kg"], "Base points": rule["score"],
                })
        st.dataframe(rows, hide_index=True, width="stretch")
        base = results["baseline_greedy_disposal"]
        if base["status"] == "feasible":
            st.write(f"Greedy disposal takes items in listed order when they fit. "
                     f"It scores {base['score']:g} points using {base['energy_used']:g} kWh "
                     f"and {base['storage_used']:g} kg of storage.")
            st.json(base["plan"])


def planning():
    fixture = load_planning(DATA)
    energy, storage, yield_pct = scenario_inputs(fixture)
    results = compare(fixture, energy, storage, yield_pct)
    if results["status"] != "feasible":
        st.warning(results["explanation"])
        if energy is None or storage is None:
            st.write("Both budgets are needed to check which actions fit. Enter zero only for a known zero limit.")
        if yield_pct is None:
            st.write("Enter an assumed yield to estimate usable material and the benefit of recovery.")
        return

    rec, disp = results["recovery_aware"], results["disposal_only"]
    delta = results["delta"]
    badge = f"+{delta:g} points" if delta else "Tie · no extra points"
    st.html(
        f'<div class="section-line"><h2>Plan comparison</h2><span>{badge}</span></div>'
        '<p class="qualifier">Fictional scores represent assumed benefits, never profit '
        'or probability of success. Both plans can dispose or skip. No flight recommendation.</p>'
        '<div class="pair">'
        + outcome("Recovery-aware", rec, True) + outcome("Disposal only", disp, False)
        + "</div>"
    )
    missing = ", ".join(rec["missing_requirements"])
    verify = (f"Missing {missing}. This action is excluded. "
              "Check its energy requirement and measure sorting yield before judging real feasibility."
              if missing else "Verify energy requirements, available storage and actual sorting yield.")
    first_gain = first_gain_yield(fixture, energy, storage)
    sensitivity = (f"At these limits, {first_gain}% is the lowest whole percentage "
                   "that beats disposal alone." if first_gain is not None else
                   "Even 100% yield adds no points under these limits.")
    st.html(
        f'<div class="notes"><section><h3>{"Why the plans differ" if delta else "Why the plans tie"}</h3>'
        f'<p>{tradeoff(fixture, results, yield_pct)} {sensitivity}</p></section>'
        f'<section><h3>What to verify next</h3><p>{verify}</p></section></div>'
    )
    show_details(fixture, results)


def historical_orbit():
    tle, provenance = load_fixture(DATA)
    st.subheader("Historical orbit · ISS example")
    st.info(f"{tle.name} · Catalog {tle.catalog_number} · {tle.epoch:%d %b %Y, %H:%M:%S} UTC. "
            "This historical element set is stale. It does not describe a debris target or feed the planner.")
    left, right = st.columns(2)
    duration = left.slider("Duration (minutes)", 30, 720, 180, step=30, key="duration", persist_state="page")
    step = right.slider("Step (minutes)", 1, 30, 2, key="step", persist_state="page")
    samples = propagate(tle, 0, duration, step)
    epoch = samples[0]
    failed = sum(s.error != 0 for s in samples)
    columns = st.columns(4)
    columns[0].metric("Period (min)", f"{tle.period_minutes:.2f}")
    columns[1].metric("Epoch altitude (km)", f"{epoch.altitude_km:.1f}" if not epoch.error else "Unavailable")
    columns[2].metric("Epoch speed (km/s)", f"{epoch.speed_km_s:.3f}" if not epoch.error else "Unavailable")
    columns[3].metric("Failed samples", f"{failed} / {len(samples)}")
    st.plotly_chart(orbit_figure(samples), width="stretch", theme=None,
                    config={"displayModeBar": False, "scrollZoom": False})
    st.caption("SGP4 in TEME coordinates (km). Drag to rotate. Gaps mark failed samples. "
               "Altitude uses a spherical Earth.")
    st.write("The period comparison is an arithmetic consistency check using the same mean motion. "
             "It cannot validate a trajectory. No GMAT or real-world accuracy validation was performed.")
    with st.expander("Historical elements, provenance and checks"):
        st.code(tle.line1 + "\n" + tle.line2)
        st.json(provenance)
        st.json(verification(tle))
        st.write("A separate offline test checks the SGP4 implementation against the published "
                 "Vanguard 1 example at epoch and six hours later. It does not verify this ISS orbit.")


def synthetic_uncertainty():
    tle, _ = load_fixture(DATA)
    st.subheader("Synthetic uncertainty · sensitivity study")
    st.info("Assumed perturbations around the historical example illustrate sensitivity. "
            "They do not measure covariance or prediction accuracy. This view never changes planning.")
    left, right = st.columns(2)
    seed = left.number_input("Seed", 0, 100000, 42, key="seed", persist_state="page", required=True)
    n = left.slider("Samples", 10, 1000, 200, step=10, key="n", persist_state="page")
    sigma = right.slider("Mean anomaly σ (degrees)", 0.0, 0.1, 0.01, step=0.005, key="sigma", persist_state="page")
    horizon = right.slider("Horizon (minutes)", 30, 720, 180, step=30, key="horizon", persist_state="page")
    try:
        result = run_study(tle, seed=seed, n=n, horizon_min=horizon, sigma_mean_anomaly_deg=sigma)
    except ValueError as exc:
        st.error(str(exc))
        return
    metrics = st.columns(3)
    for col, label, key in zip(
        metrics[:2], ("Mean spread (km)", "P95 spread (km)"), ("spread_km_mean", "spread_km_p95")
    ):
        col.metric(label, f"{result[key]:.3f}" if result[key] is not None else "Unavailable")
    metrics[2].metric("Valid / failed", f"{result['n_valid']} / {result['n_failed']}")
    with st.expander("Assumptions and statistics"):
        st.write("Mean motion fractional σ is fixed at 0.000001. Spread is the distance from "
                 "the unperturbed position at the selected horizon.")
        st.json(result)


st.html(ROOT / "assets" / "screen.css")
st.html(f"""
    <div class="mast">
        <img class="flight" alt="" src="{illustration('orbits.svg')}">
        <div class="brand">
            <img width="41" height="41" alt="" src="{illustration('mark.svg')}">
            <h1>Orbital Renew</h1><span>Phase I</span>
        </div>
        <div class="strap">Space debris recovery screening</div>
    </div>
""")
views = {"Planning": planning, "Historical Orbit": historical_orbit, "Synthetic Uncertainty": synthetic_uncertainty}
for tab, render in zip(st.tabs(list(views), key="view", on_change="rerun"), views.values()):
    if tab.open:
        with tab:
            render()
