"""Interactive Plotly version of the forest stock volume plot.

Rendered via fig.to_html() inside a @render.ui in app.py; plotly.js is
served locally from www/plotly.min.js.
"""

import plotly.graph_objects as go

from i18n import i18n, get_font_family
from realised_data import FOREST_STOCK_REALISED


STOCK_TARGET_POINTS = [
    {"year": 2015, "value": 14.3, "label": "14.3"},
    {"year": 2020, "value": 16.5, "label": "16.5"},
    {"year": 2025, "value": 18.0, "label": "18.0"},
    {"year": 2030, "value": 19.0, "label": "19.0"},
    {"year": 2035, "value": 24.0, "label": "24.0"},
]

# Realised values live in realised_data.py
STOCK_ACHIEVED_POINTS = FOREST_STOCK_REALISED

TARGET_COLOR = "#2F6B58"
ACHIEVED_COLOR = "#405A79"


def _to_arrays(points):
    sorted_points = sorted(points, key=lambda point: point["year"])
    years = [point["year"] for point in sorted_points]
    values = [point["value"] for point in sorted_points]
    labels = [point["label"] for point in sorted_points]
    return years, values, labels


def make_forest_stock_plotly():
    font_family = get_font_family()

    stock_years, stock_vals, stock_labels = _to_arrays(STOCK_TARGET_POINTS)
    stock_ach_years, stock_ach_vals, stock_ach_labels = _to_arrays(
        STOCK_ACHIEVED_POINTS
    )

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=stock_years,
            y=stock_vals,
            name=i18n("Target"),
            mode="lines+markers+text",
            text=stock_labels,
            textposition="middle right",
            textfont=dict(size=12, color=TARGET_COLOR),
            line=dict(color=TARGET_COLOR, width=2.1, dash="dash"),
            marker=dict(
                size=13,
                color="white",
                line=dict(color=TARGET_COLOR, width=1.4),
            ),
            hovertemplate=i18n("Target") + " (%{x}): %{y}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=stock_ach_years,
            y=stock_ach_vals,
            name=i18n("Realized"),
            mode="lines+markers+text",
            text=stock_ach_labels,
            textposition="top right",
            textfont=dict(size=12, color=ACHIEVED_COLOR),
            line=dict(color=ACHIEVED_COLOR, width=2.0),
            marker=dict(
                size=12,
                color=ACHIEVED_COLOR,
                line=dict(color="white", width=0.8),
            ),
            hovertemplate=i18n("Realized") + " (%{x}): %{y}<extra></extra>",
        )
    )

    fig.update_layout(
        font=dict(family=font_family, size=14),
        xaxis=dict(
            title=dict(text=i18n("Year"), font=dict(size=14)),
            tickmode="array",
            tickvals=[2015, 2020, 2025, 2030, 2035],
            gridcolor="rgba(0.8, 0.8, 0.8, 0.2)",
            gridwidth=0.5,
            griddash="dot",
            zeroline=False,
            linecolor="#404040",
            linewidth=0.9,
        ),
        yaxis=dict(
            title=dict(
                text=i18n("Forest stock volume (billion m³)"), font=dict(size=14)
            ),
            range=[13.5, 24.8],
            tickmode="array",
            tickvals=[14, 16, 18, 20, 22, 24],
            gridcolor="rgba(0.6, 0.6, 0.6, 0.35)",
            gridwidth=0.7,
            griddash="dot",
            zeroline=False,
            linecolor="#404040",
            linewidth=0.9,
        ),
        legend=dict(
            orientation="h",
            x=0.5,
            xanchor="center",
            y=-0.16,
            yanchor="top",
            font=dict(size=14),
        ),
        hovermode="closest",
        hoverlabel=dict(font=dict(family=font_family, size=12)),
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(l=60, r=24, t=16, b=100),
    )
    return fig


if __name__ == "__main__":
    make_forest_stock_plotly().write_html(
        "forest_stock_plotly_preview.html",
        full_html=True,
        include_plotlyjs=True,
    )
    print("Wrote forest_stock_plotly_preview.html")
