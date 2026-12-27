"""Plotly-Figuren: Punkte je Person, die Reihum-Falle und die Wirkung der Wünsche. Alle Achsen fest (Touch-Scrollen)."""

import plotly.graph_objects as go
from plotly.subplots import make_subplots

import ftd_constants as C


def build_points(result: dict, person: int):
    """Je Regel eine Reihe: Punkte jeder Person nach allen Jahren, gleiche Höhenachse; die gewählte Person ist hervorgehoben."""
    fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.09, subplot_titles=[C.RULE_NAME[r] for r in C.RULES])
    top = max(max(result[r].points) for r in C.RULES) * 1.1
    for row, rule in enumerate(C.RULES, start=1):
        points = result[rule].points
        xs = list(range(1, len(points) + 1))
        fig.add_trace(go.Bar(x=xs, y=list(points), marker=dict(color=C.RULE_COLOR[rule], opacity=[1.0 if i == person else 0.5 for i in range(len(points))]),
                             hovertemplate="Person %{x}: %{y} Punkte<extra></extra>"), row=row, col=1)
        fig.update_yaxes(range=[0, top], fixedrange=True, row=row, col=1)
        fig.update_xaxes(fixedrange=True, row=row, col=1)
    fig.update_xaxes(title="Person", row=3, col=1)
    fig.update_layout(showlegend=False, height=520, margin=dict(l=10, r=10, t=30, b=10))
    return fig


def build_rota_trap(free_rota: dict, persons: int):
    """Abstand der Reihum-Liste ohne Ausfall je Gruppengröße; rot, wenn dieselbe Person Heiligabend wiederholt bekommt."""
    sizes = sorted(free_rota)
    colors = [C.RULE_COLOR["lottery"] if free_rota[n][1] else C.RULE_COLOR["rota"] for n in sizes]
    fig = go.Figure(go.Bar(x=sizes, y=[free_rota[n][0] for n in sizes], marker=dict(color=colors, opacity=[1.0 if n == persons else 0.5 for n in sizes]),
                           customdata=[free_rota[n][1] for n in sizes],
                           hovertemplate="%{x} Personen: Abstand %{y} Punkte, Heiligabend wiederholt: %{customdata}<extra></extra>"))
    fig.update_xaxes(title="Personen auf der Liste", fixedrange=True)
    fig.update_yaxes(title="Abstand (Punkte)", fixedrange=True, rangemode="tozero")
    fig.update_layout(showlegend=False, height=280, margin=dict(l=10, r=10, t=10, b=10))
    return fig


def build_wishes(curve: list, kappa: float):
    """Zwei Balkenreihen über das Wunschgewicht: gefühlte Last und Abstand der Punkte."""
    labels = [f"{r['kappa']:g}".replace(".", ",") for r in curve]
    opacity = [1.0 if r["kappa"] == kappa else 0.5 for r in curve]
    fig = make_subplots(rows=1, cols=2, subplot_titles=("Gefühlte Last (Summe)", "Abstand der Punkte"), horizontal_spacing=0.12)
    for col, key, color in ((1, "felt", C.RULE_COLOR["account"]), (2, "spread", C.RULE_COLOR["lottery"])):
        fig.add_trace(go.Bar(x=labels, y=[r[key] for r in curve], marker=dict(color=color, opacity=opacity),
                             hovertemplate="Wunschgewicht %{x}: %{y:.1f}<extra></extra>"), row=1, col=col)
        fig.update_xaxes(title="Wunschgewicht", type="category", fixedrange=True, row=1, col=col)
        fig.update_yaxes(fixedrange=True, rangemode="tozero", row=1, col=col)
    fig.update_layout(showlegend=False, height=300, margin=dict(l=10, r=10, t=30, b=10))
    return fig
