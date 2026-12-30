"""Interactive Plotly version of the installed capacity plot.

Layout mirrors the original matplotlib gridspec: a tall stacked-bar panel
on the left (targets vs realized by year) and three achievement-gap panels
stacked on the right.

Rendered via fig.to_html() inside a @render.ui in app.py; plotly.js is
served locally from www/plotly.min.js.
"""

import plotly.graph_objects as go
from plotly.subplots import make_subplots

from i18n import i18n, get_font_family
from realised_data import INSTALLED_CAPACITY_REALISED


# Hydro is regular hydro (excl. pumped storage) across all years;
# pumped storage is listed separately.
TARGET_DATA = {
    2015: {
        "thermal": 960 + 56,
        "hydro": 260,
        "wind": 100,
        "solar": 35,
        "nuclear": 40,
        "pumped storage": 30,
    },
    2020: {
        "thermal": 1100 + 110,
        "hydro": 350,
        "wind": 210,
        "solar": 110,
        "nuclear": 58,
        "pumped storage": 40,
    },
    2025: {
        # 14th FYP Modern Energy System Plan; no official 2025 targets
        # for thermal/wind/solar
        "hydro": 380,
        "nuclear": 70,
        "pumped storage": 62,
    },
    2030: {
        "wind+solar": 1200,
        "new energy storage": 120,
    },
    2035: {
        "wind+solar": 3600,
    },
}

# Realised values live in realised_data.py
ACHIEVED_DATA = INSTALLED_CAPACITY_REALISED

TARGET_ORDER = [
    "thermal",
    "nuclear",
    "hydro",
    "wind",
    "solar",
    "wind+solar",
    "pumped storage",
    "new energy storage",
]

ACHIEVED_ORDER = ["thermal", "nuclear", "hydro", "wind", "solar", "pumped storage"]

COLOR_MAP = {
    "thermal": "#7A7A7A",  # mid gray
    "nuclear": "#8E1B11",  # logo red
    "hydro": "#2E6FB8",  # blue, distinct from the teal/green storage colors
    "wind": "#2A5F4A",  # logo green
    "solar": "#6E8B4E",  # muted olive-green
    "wind+solar": "#A7C8A0",  # pale green
    "pumped storage": "#E3C047",  # muted yellow
    "new energy storage": "#D97B29",  # muted orange
}

TARGET_POS = {2015: 0, 2020: 2.4, 2025: 4.8, 2030: 7.2, 2035: 9.6}
ACHIEVED_POS = {2015: 0.84, 2020: 3.24, 2025: 5.64}

# Thermal intentionally excluded from the achievement-gap panels
OVERLAP_TECH = ["nuclear", "hydro", "wind", "solar", "pumped storage"]

BAR_WIDTH = 0.62
TARGET_EDGE = "#666666"
ACHIEVED_EDGE = "#000000"
GROUP_LABEL_OFFSET = 220


def _gap_panel_axes(year):
    diffs = [
        ACHIEVED_DATA[year][tech] - TARGET_DATA[year][tech]
        for tech in OVERLAP_TECH
        if tech in TARGET_DATA[year]
    ]
    neg = min(0.0, min(diffs))
    pos = max(0.0, max(diffs))
    span = max(pos - neg, 1.0)
    return diffs, [neg - 0.15 * span, pos + 0.2 * span], 0.05 * span


def make_installed_capacity_plotly():
    font_family = get_font_family()

    fig = make_subplots(
        rows=3,
        cols=2,
        specs=[[{"rowspan": 3}, {}], [None, {}], [None, {}]],
        column_widths=[0.625, 0.375],
        row_heights=[1, 1, 1],
        vertical_spacing=0.16,
        horizontal_spacing=0.16,
    )

    legend_shown = set()

    def add_main_bar(x_pos, value, technology, edge_color, hover_label):
        show = technology not in legend_shown
        if show:
            legend_shown.add(technology)
        fig.add_trace(
            go.Bar(
                x=[x_pos],
                y=[value],
                width=BAR_WIDTH,
                name=i18n(technology.capitalize()),
                legendgroup=technology,
                showlegend=show,
                marker=dict(
                    color=COLOR_MAP[technology],
                    line=dict(color=edge_color, width=0.9),
                ),
                hovertemplate=(
                    f"{hover_label}<br>"
                    + i18n(technology.capitalize())
                    + ": %{y} GW<extra></extra>"
                ),
            ),
            row=1,
            col=1,
        )

    for year, values in TARGET_DATA.items():
        bottom = 0
        for technology in TARGET_ORDER:
            value = values.get(technology, 0)
            if value <= 0:
                continue
            add_main_bar(
                TARGET_POS[year], value, technology, TARGET_EDGE,
                f"{i18n('Target')} {year}",
            )
            bottom += value
        fig.add_annotation(
            x=TARGET_POS[year],
            y=bottom + GROUP_LABEL_OFFSET,
            xref="x",
            yref="y",
            text=i18n("Target"),
            textangle=90,
            xanchor="center",
            yanchor="bottom",
            showarrow=False,
            font=dict(size=14, color="#333333"),
        )

    for year, values in ACHIEVED_DATA.items():
        bottom = 0
        for technology in ACHIEVED_ORDER:
            value = values.get(technology, 0)
            if value <= 0:
                continue
            add_main_bar(
                ACHIEVED_POS[year], value, technology, ACHIEVED_EDGE,
                f"{i18n('Realized')} {year}",
            )
            bottom += value
        fig.add_annotation(
            x=ACHIEVED_POS[year],
            y=bottom + GROUP_LABEL_OFFSET,
            xref="x",
            yref="y",
            text=i18n("Realized"),
            textangle=90,
            xanchor="center",
            yanchor="bottom",
            showarrow=False,
            font=dict(size=14, color="#333333"),
        )

    # --------------------------------------------------------
    # Achievement-gap panels
    # --------------------------------------------------------

    for row, year in enumerate([2015, 2020, 2025], start=1):
        diffs, y_range, text_lift = _gap_panel_axes(year)

        for idx, tech in enumerate(OVERLAP_TECH):
            if tech in TARGET_DATA[year]:
                fig.add_trace(
                    go.Bar(
                        x=[idx],
                        y=[ACHIEVED_DATA[year][tech] - TARGET_DATA[year][tech]],
                        width=0.7,
                        name=i18n(tech.capitalize()),
                        legendgroup=tech,
                        showlegend=False,
                        marker=dict(
                            color=COLOR_MAP[tech],
                            line=dict(color="black", width=0.8),
                        ),
                        hovertemplate=(
                            i18n(tech.capitalize())
                            + ": %{y} GW<extra></extra>"
                        ),
                    ),
                    row=row,
                    col=2,
                )
            else:
                fig.add_trace(
                    go.Scatter(
                        x=[idx],
                        y=[text_lift],
                        mode="text",
                        text=[i18n("No target")],
                        textposition="bottom center",
                        textfont=dict(size=11, color="#666666"),
                        showlegend=False,
                        hoverinfo="skip",
                    ),
                    row=row,
                    col=2,
                )

        xaxis = f"xaxis{row + 1}"
        yaxis = f"yaxis{row + 1}"
        fig.layout[xaxis].update(
            tickmode="array",
            tickvals=list(range(len(OVERLAP_TECH))),
            ticktext=[
                i18n("Nuclear"),
                i18n("Hydro"),
                i18n("Wind"),
                i18n("Solar"),
                i18n("Pumped\nstorage").replace("\n", "<br>"),
            ],
            tickfont=dict(size=14),
            range=[-0.5, len(OVERLAP_TECH) - 0.5],
            linecolor="#555555",
            linewidth=0.8,
        )
        fig.layout[yaxis].update(
            title=dict(text=i18n("GW"), font=dict(size=14)),
            range=y_range,
            zeroline=True,
            zerolinecolor="black",
            zerolinewidth=0.8,
            gridcolor="rgba(0, 0, 0, 0.3)",
            griddash="dash",
            gridwidth=0.5,
            linecolor="#555555",
            linewidth=0.8,
        )
        fig.add_annotation(
            x=0,
            y=1.06,
            xref=f"x{row + 1} domain",
            yref=f"y{row + 1} domain",
            xanchor="left",
            yanchor="bottom",
            text=i18n("Target achievement gap ({})", year),
            showarrow=False,
            font=dict(size=14, color="#000000"),
        )

    # --------------------------------------------------------
    # Main panel axes
    # --------------------------------------------------------

    x_ticks = [
        (TARGET_POS[2015] + ACHIEVED_POS[2015]) / 2,
        (TARGET_POS[2020] + ACHIEVED_POS[2020]) / 2,
        (TARGET_POS[2025] + ACHIEVED_POS[2025]) / 2,
        TARGET_POS[2030],
        TARGET_POS[2035],
    ]
    max_target = max(sum(values.values()) for values in TARGET_DATA.values())
    max_achieved = max(sum(values.values()) for values in ACHIEVED_DATA.values())

    fig.update_xaxes(
        tickmode="array",
        tickvals=x_ticks,
        ticktext=["2015", "2020", "2025", "2030", "2035"],
        range=[-0.9, 10.6],
        linecolor="#555555",
        linewidth=0.8,
        row=1,
        col=1,
    )
    fig.update_yaxes(
        title=dict(text=i18n("Installed capacity (GW)"), font=dict(size=14)),
        range=[0, max(max_target, max_achieved) + 400],
        gridcolor="rgba(0, 0, 0, 0.35)",
        griddash="dash",
        gridwidth=0.5,
        zeroline=False,
        linecolor="#555555",
        linewidth=0.8,
        row=1,
        col=1,
    )

    fig.update_layout(
        barmode="stack",
        font=dict(family=font_family, size=14),
        legend=dict(
            orientation="h",
            x=0.5,
            xanchor="center",
            y=-0.08,
            yanchor="top",
            font=dict(size=14),
        ),
        hoverlabel=dict(font=dict(family=font_family, size=12)),
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(l=56, r=16, t=24, b=150),
    )
    return fig


if __name__ == "__main__":
    make_installed_capacity_plotly().write_html(
        "installed_capacity_plotly_preview.html",
        full_html=True,
        include_plotlyjs=True,
    )
    print("Wrote installed_capacity_plotly_preview.html")
