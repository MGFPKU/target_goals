"""Interactive Plotly pilot of the energy intensity plot.

Rendered via fig.to_html() inside a @render.ui in app.py; plotly.js is
served locally from www/plotly.min.js.
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from i18n import i18n, get_font_family
from realised_data import ENERGY_INTENSITY_REALISED


YEARS = list(range(2010, 2027))

data = pd.DataFrame(
    {
        "year": YEARS,
        "target": [
            -5.2, -3.5, -3.5, np.nan, -3.9, -3.1, -3.4, -3.4, -3.0,
            -3.0, np.nan, -3.0, np.nan, np.nan, -2.5, -3.0, np.nan,
        ],
        "realised": [ENERGY_INTENSITY_REALISED.get(year, np.nan) for year in YEARS],
    }
)

PLOT_DATA = data.assign(target=data["target"].abs(), realised=data["realised"].abs())
PLOT_DATA = PLOT_DATA[PLOT_DATA["year"].between(2010, 2025)].copy()

REALISED_COLOR = "#4C6F6A"
BAR_EDGE_COLOR = "#3E5A56"
TARGET_EDGE_COLOR = "#2F2F2F"
GRID_COLOR = "#C7C7C7"


def make_energy_intensity_plotly():
    font_family = get_font_family()

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=PLOT_DATA["year"],
            y=PLOT_DATA["realised"],
            name=i18n("Realised reduction"),
            marker=dict(
                color=REALISED_COLOR,
                line=dict(color=BAR_EDGE_COLOR, width=0.8),
            ),
            hovertemplate=i18n("Realised reduction") + ": %{y}%<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=PLOT_DATA["year"],
            y=PLOT_DATA["target"],
            name=i18n("Target reduction"),
            mode="markers",
            marker=dict(
                size=14,
                color="white",
                line=dict(color=TARGET_EDGE_COLOR, width=1.4),
            ),
            hovertemplate=i18n("Target reduction") + ": %{y}%<extra></extra>",
        )
    )

    fig.update_layout(
        font=dict(family=font_family, size=10),
        title=dict(
            text="<b>" + i18n("Energy intensity reduction") + "</b>",
            x=0.01,
            xanchor="left",
            y=0.97,
            yanchor="top",
            font=dict(size=13),
        ),
        xaxis=dict(
            title=dict(text=i18n("Year"), font=dict(size=11)),
            tickmode="linear",
            dtick=1,
            linecolor="#555555",
            linewidth=0.8,
        ),
        yaxis=dict(
            title=dict(text=i18n("Annual reduction (%)"), font=dict(size=11)),
            range=[0, 7.2],
            dtick=1,
            gridcolor=GRID_COLOR,
            gridwidth=0.65,
            griddash="dash",
            zeroline=False,
            linecolor="#555555",
            linewidth=0.8,
        ),
        legend=dict(
            orientation="h",
            x=0.01,
            y=1.08,
            xanchor="left",
            yanchor="bottom",
            font=dict(size=10),
        ),
        hovermode="x unified",
        hoverlabel=dict(font=dict(family=font_family, size=12)),
        bargap=0.45,
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(l=56, r=16, t=66, b=52),
    )
    return fig


if __name__ == "__main__":
    make_energy_intensity_plotly().write_html(
        "energy_intensity_plotly_preview.html",
        full_html=True,
        include_plotlyjs=True,
    )
    print("Wrote energy_intensity_plotly_preview.html")
