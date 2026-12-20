"""Historical SGP4 samples in TEME coordinates, with a spherical Earth."""
import numpy as np
import plotly.graph_objects as go

from .propagate import EARTH_RADIUS_KM


def orbit_figure(samples):
    longitude = np.linspace(0, 2 * np.pi, 72)
    polar = np.linspace(0, np.pi, 36)
    fig = go.Figure()
    fig.add_surface(
        x=EARTH_RADIUS_KM * np.outer(np.cos(longitude), np.sin(polar)),
        y=EARTH_RADIUS_KM * np.outer(np.sin(longitude), np.sin(polar)),
        z=EARTH_RADIUS_KM * np.outer(np.ones_like(longitude), np.cos(polar)),
        colorscale=[[0, "#102944"], [1, "#346785"]],
        opacity=0.8, showscale=False, showlegend=False, hoverinfo="skip",
        name="Earth (spherical approximation)",
    )

    # Preserve each failed sample as a break rather than drawing through it.
    positions = [s.position_km or (None, None, None) for s in samples]
    fig.add_scatter3d(
        x=[p[0] for p in positions], y=[p[1] for p in positions], z=[p[2] for p in positions],
        customdata=[s.minutes_from_epoch for s in samples],
        mode="lines", line=dict(width=5, color="#5BF4E5"), connectgaps=False,
        name="SGP4 path",
        hovertemplate=(
            "%{customdata:g} min from epoch · TEME<br>"
            "x %{x:.1f} km<br>y %{y:.1f} km<br>z %{z:.1f} km<extra></extra>"
        ),
    )
    first = next((s for s in samples if s.position_km), None)
    if first:
        x, y, z = first.position_km
        fig.add_scatter3d(
            x=[x], y=[y], z=[z], mode="markers", name="First valid",
            marker=dict(size=6, color="#FFCB67", line=dict(color="#0A1728", width=1)),
            hovertemplate=f"First valid sample · {first.minutes_from_epoch:g} min from epoch<extra></extra>",
        )
    fig.update_layout(
        height=400, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="#0A1728",
        scene=dict(
            aspectmode="data", camera=dict(eye=dict(x=1.35, y=-0.8, z=0.65)),
            xaxis_visible=False, yaxis_visible=False, zaxis_visible=False,
        ),
        legend=dict(orientation="h", x=0.5, xanchor="center", y=0.02, yanchor="bottom",
                    font=dict(size=13, color="#F0F7FF"), bgcolor="#0A1728"),
    )
    return fig
