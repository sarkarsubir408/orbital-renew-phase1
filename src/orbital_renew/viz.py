"""Plotly orbit view (M2): Earth sphere + trajectory, gaps preserved."""
import numpy as np, plotly.graph_objects as go
from .propagate import EARTH_RADIUS_KM
def orbit_figure(samples):
    ok=[s for s in samples if s.position_km]
    # insert None breaks where failures occur
    xs,ys,zs=[],[],[]
    for s in samples:
        if s.position_km: xs.append(s.position_km[0]); ys.append(s.position_km[1]); zs.append(s.position_km[2])
        else: xs.append(None); ys.append(None); zs.append(None)
    u=np.linspace(0,2*np.pi,40); v=np.linspace(0,np.pi,20)
    ex=EARTH_RADIUS_KM*np.outer(np.cos(u),np.sin(v)); ey=EARTH_RADIUS_KM*np.outer(np.sin(u),np.sin(v)); ez=EARTH_RADIUS_KM*np.outer(np.ones_like(u),np.cos(v))
    fig=go.Figure()
    fig.add_trace(go.Surface(x=ex,y=ey,z=ez,opacity=0.55,showscale=False,name="Earth (spherical approx.)"))
    fig.add_trace(go.Scatter3d(x=xs,y=ys,z=zs,mode="lines",name="SGP4 trajectory (TEME, km)"))
    if ok: fig.add_trace(go.Scatter3d(x=[ok[0].position_km[0]],y=[ok[0].position_km[1]],z=[ok[0].position_km[2]],mode="markers",name="Start"))
    fig.update_layout(title="Historical orbit — SGP4/TEME, km (gaps = failed samples)",
      scene=dict(xaxis_title="x km",yaxis_title="y km",zaxis_title="z km",aspectmode="data"),
      margin=dict(l=0,r=0,t=40,b=0))
    return fig
