"""Interactive Plotly version of the annual carbon intensity plot.

Rendered via fig.to_html() inside a @render.ui in app.py; plotly.js is
served locally from www/plotly.min.js.
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from i18n import i18n, get_font_family
from realised_data import CARBON_INTENSITY_REALISED


YEARS = list(range(2010, 2027))

data = pd.DataFrame(
    {
        "year": YEARS,
        "target": [
            np.nan, -3.5, -3.5, np.nan, -4.0, -3.1, -3.9, np.nan, -3.9,
            -3.6, np.nan, np.nan, np.nan, np.nan, -3.9, np.nan, -3.8,
        ],
        "realised": [CARBON_INTENSITY_REALISED.get(year, np.nan) for year in YEARS],
    }
)

PLOT_DATA = data.assign(target=data["target"].abs(), realised=data["realised"].abs())
PLOT_DATA = PLOT_DATA[PLOT_DATA["year"] >= 2011].copy()

REALISED_COLOR = "#4C6F6A"
BAR_EDGE_COLOR = "#3E5A56"
TARGET_EDGE_COLOR = "#2F2F2F"
GRID_COLOR = "#C7C7C7"


def _hover_labels(values):
    na_label = i18n("N/A")
    return [f"{v:g}%" if pd.notna(v) else na_label for v in values]


def make_carbon_intensity_plotly():
    font_family = get_font_family()

    target_hover = _hover_labels(PLOT_DATA["target"])
    realised_hover = _hover_labels(PLOT_DATA["realised"])

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=PLOT_DATA["year"],
            y=PLOT_DATA["realised"].fillna(0),
            customdata=realised_hover,
            name=i18n("Realised reduction"),
            marker=dict(
                color=REALISED_COLOR,
                line=dict(color=BAR_EDGE_COLOR, width=0.8),
                opacity=[1 if pd.notna(v) else 0 for v in PLOT_DATA["realised"]],
            ),
            hovertemplate=i18n("Realised reduction") + ": %{customdata}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=PLOT_DATA["year"],
            y=PLOT_DATA["target"].fillna(0),
            customdata=target_hover,
            name=i18n("Target reduction"),
            mode="markers",
            marker=dict(
                size=14,
                color="white",
                line=dict(color=TARGET_EDGE_COLOR, width=1.4),
                opacity=[1 if pd.notna(v) else 0 for v in PLOT_DATA["target"]],
            ),
            hovertemplate=i18n("Target reduction") + ": %{customdata}<extra></extra>",
        )
    )

    fig.update_layout(
        font=dict(family=font_family, size=14),
        xaxis=dict(
            title=dict(text=i18n("Year"), font=dict(size=14)),
            tickmode="linear",
            dtick=1,
            range=[2010.4, 2026.6],
            linecolor="#555555",
            linewidth=0.8,
        ),
        yaxis=dict(
            title=dict(text=i18n("Annual reduction (%)"), font=dict(size=14)),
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
            x=0.5,
            xanchor="center",
            y=-0.14,
            yanchor="top",
            font=dict(size=14),
        ),
        hovermode="x unified",
        hoverlabel=dict(font=dict(family=font_family, size=12)),
        bargap=0.45,
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(l=56, r=16, t=16, b=80),
    )
    return fig


if __name__ == "__main__":
    make_carbon_intensity_plotly().write_html(
        "carbon_intensity_plotly_preview.html",
        full_html=True,
        include_plotlyjs=True,
    )
    print("Wrote carbon_intensity_plotly_preview.html")
