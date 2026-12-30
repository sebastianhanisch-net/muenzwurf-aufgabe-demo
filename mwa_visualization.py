"""Die zwei Bilder: Lernkurven und die 20 Griffe als Balken (wie gut gekonnt, wie oft geübt)."""

import plotly.graph_objects as go
from plotly.subplots import make_subplots

import mwa_constants as C


def bild_kurven(fall):
    fig = go.Figure()
    for regel in C.REGELN:
        name = C.NAME[regel]
        fig.add_trace(go.Scatter(
            x=fall.schritte, y=fall.kurven[regel], mode="lines", name=name,
            line=dict(color=C.FARBE[regel], dash=C.STRICH[regel], width=2.5),
            hovertemplate="Nach %{x} Übungen: %{y:.0%}<extra>" + name + "</extra>",
        ))
    fig.add_vline(x=C.ZEITEN[1], line=dict(color="rgba(128,128,128,0.45)", width=1))
    fig.update_layout(
        height=420, margin=dict(l=10, r=10, t=10, b=10), showlegend=True,
        legend=dict(orientation="h", yanchor="top", y=-0.2, x=0),
        xaxis=dict(title="Übungen", fixedrange=True, range=[0, int(fall.schritte[-1])]),
        yaxis=dict(title="richtiger Griff (Mittel über alle 20)", fixedrange=True, range=[0, 1.03], tickformat=".0%"),
    )
    return fig


def bild_griffe(pstern, pi, anzahl, anzahl_max):
    """Oben je Griff die Wahrscheinlichkeit für den richtigen, unten die bisherigen Übungen; Münzwürfe orange."""
    namen = [str(i + 1) for i in range(len(pstern))]
    farben = [C.FARBE_GLUECK if p < 1 else C.FARBE_SICHER for p in pstern]
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08, row_heights=[0.55, 0.45])
    fig.add_trace(go.Bar(x=namen, y=pi, marker_color=farben, hovertemplate="Griff %{x}: richtig in %{y:.0%}<extra></extra>"), row=1, col=1)
    fig.add_trace(go.Bar(x=namen, y=anzahl, marker_color=farben, hovertemplate="Griff %{x}: %{y:.0f}-mal geübt<extra></extra>"), row=2, col=1)
    fig.update_yaxes(title_text="gekonnt", range=[0, 1.03], tickformat=".0%", row=1, col=1)
    fig.update_yaxes(title_text="geübt", range=[0, anzahl_max * 1.05], row=2, col=1)
    fig.update_xaxes(title_text="Griff (links anfangs schwer)", row=2, col=1)
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    fig.update_layout(height=360, margin=dict(l=10, r=10, t=10, b=10), showlegend=False, bargap=0.15)
    return fig
