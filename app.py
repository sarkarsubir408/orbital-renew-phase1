"""ORBITAL RENEW Phase I dashboard. Historical -> Orbit -> Uncertainty -> Fictional planning."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent/"src"))
import streamlit as st
from orbital_renew.tle import load_fixture
from orbital_renew.propagate import propagate, verification
from orbital_renew.viz import orbit_figure
from orbital_renew.uncertainty import run_study
from orbital_renew.planning import load_fixture as load_planning, compare

st.set_page_config(page_title="ORBITAL RENEW Phase I", layout="wide")
st.title("ORBITAL RENEW — Phase I Computational Prototype")
st.warning("Phase I research prototype only. Historical data, synthetic uncertainty, fictional planning. "
           "No live tracking, rendezvous, capture, hardware or commercial claims.")
DATA=Path(__file__).parent/"data"
tle, prov = load_fixture(DATA)
fx = load_planning(DATA)

st.header("1. Historical data")
st.write(f"**{tle.name}** · catalog {tle.catalog_number} · epoch {tle.epoch.isoformat()} (UTC)")
st.code(tle.line1+"\n"+tle.line2)
st.json(prov)
st.error("This element set is historical and stale for operational use. No debris status is inferred.")

st.header("2. Orbit view (SGP4, TEME, km)")
duration=st.slider("Duration (minutes)",30,720,180,step=30,key="duration")
step=st.slider("Step (minutes)",1,30,2,key="step")
try:
    samples=propagate(tle,0,duration,step)
    ok=[s for s in samples if s.position_km]
    st.plotly_chart(orbit_figure(samples),use_container_width=True)
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Period (min)",f"{tle.period_minutes:.2f}")
    c2.metric("Altitude at epoch (km)",f"{ok[0].altitude_km:.1f}")
    c3.metric("Speed at epoch (km/s)",f"{ok[0].speed_km_s:.3f}")
    c4.metric("Failed samples",len(samples)-len(ok))
    st.json(verification(tle))
except ValueError as e:
    st.error(str(e))

st.header("3. Uncertainty (synthetic, seeded)")
st.info("Synthetic assumed perturbations only — not measured covariance or predictive accuracy.")
seed=st.number_input("Seed",0,100000,42,key="seed")
n=st.slider("Samples",10,1000,200,step=10,key="n")
sigma=st.slider("Sigma mean anomaly (deg)",0.0,0.1,0.01,step=0.005,key="sigma")
horizon=st.slider("Horizon (minutes)",30,720,180,step=30,key="horizon")
try:
    res=run_study(tle,seed=int(seed),n=int(n),horizon_min=float(horizon),sigma_mean_anomaly_deg=float(sigma))
    c1,c2,c3=st.columns(3)
    c1.metric("Spread mean (km)",f"{res['spread_km_mean']:.3f}")
    c2.metric("Spread p95 (km)",f"{res['spread_km_p95']:.3f}")
    c3.metric("Valid / failed",f"{res['n_valid']} / {res['n_failed']}")
    st.json({k:v for k,v in res.items() if k!="deterministic_position_km"})
except ValueError as e:
    st.error(str(e))

st.header("4. Fictional planning (invented fixture)")
st.warning(fx["label"])
preset=st.selectbox("Preset",["tight","generous","custom"],key="preset")
if preset in fx["presets"]:
    e0=fx["presets"][preset]["energy_kwh"]; s0=fx["presets"][preset]["storage_kg"]
else:
    e0,s0=200,100
energy=st.number_input("Energy budget (kWh, fictional)",0,1000,int(e0),key=f"energy_{preset}")
storage=st.number_input("Storage budget (kg, fictional)",0,1000,int(s0),key=f"storage_{preset}")
try:
    cmp=compare(fx,float(energy),float(storage))
    for name in ("recovery_aware","disposal_only","baseline_greedy_disposal"):
        r=cmp[name]; st.subheader(name.replace("_"," ").title())
        st.write(f"Status: **{r['status']}** · fictional score: **{r.get('score')}** · "
                 f"energy used: {r.get('energy_used')} · storage used: {r.get('storage_used')}")
        st.json(r.get("plan") or {})
        if r.get("unresolved_note"): st.info(r["unresolved_note"])
    st.write(cmp["explanation"])
except ValueError as e:
    st.error(str(e))

st.header("Assumptions and limitations")
st.markdown("- Historical TLE (2008) — demonstration only, stale for operations.\n"
 "- SGP4/TEME, spherical-Earth altitude approximation. GMAT validation: not performed.\n"
 "- Uncertainty inputs are synthetic assumptions.\n"
 "- Planning items, requirements and scores are fictional; score is not profit.\n"
 "- Later research: robotics, capture, disassembly, digital twin, commercial validation.")
