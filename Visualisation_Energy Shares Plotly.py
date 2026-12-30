"""Interactive Plotly version of the energy mix shares plot.

Rendered via fig.to_html() inside a @render.ui in app.py; plotly.js is
served locally from www/plotly.min.js.
"""

import re

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from i18n import i18n, get_font_family
from realised_data import ENERGY_SHARES_REALISED


# ------------------------------------------------------------
# 1. Policy target data
# ------------------------------------------------------------

data = [
    (2013, "coal", "around 65 percent", 2015),
    (2013, "coal", "below 65 percent", 2017),
    (2014, "coal", "62 percent", 2020),
    (2016, "coal", "below 58 percent", 2020),
    (2013, "gas", "7.5 percent", 2015),
    (2012, "gas", "5.3 percent", 2010),
    (2014, "gas", "10 percent", 2020),
    (2007, "non-fossil", "10 percent", 2010),
    (2011, "non-fossil", "11.4 percent", 2015),
    (2013, "non-fossil", "13 percent", 2017),
    (2014, "non-fossil", "15 percent", 2020),
    (2016, "non-fossil", "20 percent", 2030),
    (2021, "non-fossil", "25 percent", 2030),
    (2024, "non-fossil", "18.9 percent", 2024),
    (2021, "non-fossil", "20 percent", 2025),
    (2021, "non-fossil", "more than 80 percent", 2060),
    (2023, "non-fossil", "18.3 percent", 2023),
    (2024, "non-fossil", "more than 30 percent", 2035),
]


def parse_percent(value):
    match = re.search(r"([0-9]+\.?[0-9]*)", value)
    return float(match.group(1)) if match else np.nan


df = pd.DataFrame(
    data,
    columns=[
        "Announcement_Year",
        "Fuel",
        "Targeted_Change",
        "Target_Year",
    ],
)

df["Value"] = df["Targeted_Change"].apply(parse_percent)


fuel_map = {
    "coal": "Coal",
    "gas": "Gas",
    "non-fossil": "Non-fossil",
}

df = df[df["Fuel"].isin(fuel_map)].copy()
df["Fuel"] = df["Fuel"].map(fuel_map)


df_sorted = df.sort_values(["Fuel", "Target_Year", "Announcement_Year"])

df_grouped = (
    df_sorted.groupby(["Fuel", "Target_Year"])
    .last()
    .reset_index()[["Fuel", "Target_Year", "Value"]]
)

df_pivot = df_grouped.pivot(
    index="Target_Year",
    columns="Fuel",
    values="Value",
).sort_index()


revision_map = {}

for fuel in df["Fuel"].unique():
    revision_map[fuel] = (
        df[df["Fuel"] == fuel].groupby("Target_Year")["Value"].apply(list).to_dict()
    )


# ------------------------------------------------------------
# 2. Realised data (values live in realised_data.py)
# ------------------------------------------------------------

df_actual = (
    pd.DataFrame(ENERGY_SHARES_REALISED).sort_values("Year").reset_index(drop=True)
)


# ------------------------------------------------------------
# 3. Plot setup
# ------------------------------------------------------------

target_years = df_pivot.index.tolist()
x = np.arange(len(target_years))

year_to_x = {year: position for position, year in enumerate(target_years)}


colors = {
    "Coal": "#1a659b",
    "Gas": "#8E1B11",
    "Non-fossil": "#2A5F4A",
}

fuel_order = ["Coal", "Gas", "Non-fossil"]

GRID_COLOR = "#BEBEBE"
REVISION_ARROW_COLOR = "#202020"

# Distance from the dot centre to the marker centre, in y-units: with a
# 9px triangle the apex lands ~3.6 units from the dot centre, clear of the
# dot (radius ~2.3 units at plot scale).
REVISION_MARK_OFFSET = 4.9


def make_energy_mix_shares_plotly():
    font_family = get_font_family()

    fig = go.Figure()

    # --------------------------------------------------------
    # 4. Realised values
    # --------------------------------------------------------

    for fuel in fuel_order:
        realised_subset = df_actual[df_actual["Year"].isin(target_years)].copy()
        realised_subset["x"] = realised_subset["Year"].map(year_to_x)
        realised_subset = realised_subset.sort_values("x")

        fig.add_trace(
            go.Scatter(
                x=realised_subset["x"],
                y=realised_subset[fuel],
                name=i18n(fuel),
                legendgroup=i18n(fuel),
                mode="lines",
                line=dict(color=colors[fuel], width=2.1),
                customdata=realised_subset["Year"],
                hovertemplate=i18n("Realised")
                + " "
                + i18n(fuel)
                + " (%{customdata}): %{y}%<extra></extra>",
            )
        )

    # --------------------------------------------------------
    # 5. Target values
    # --------------------------------------------------------

    for fuel in fuel_order:
        y_values = df_pivot[fuel].reindex(target_years)

        fuel_rows = df_sorted[df_sorted["Fuel"] == fuel]
        hover_labels = []
        for year in target_years:
            rows = fuel_rows[fuel_rows["Target_Year"] == year]
            if rows.empty:
                hover_labels.append("")
                continue
            value = rows["Value"].iloc[-1]
            if "more than" in rows["Targeted_Change"].iloc[-1].lower():
                hover_labels.append(i18n("more than {value}%", value=f"{value:g}"))
            else:
                hover_labels.append(f"{value:g}%")

        fig.add_trace(
            go.Scatter(
                x=x,
                y=y_values,
                name=i18n(fuel),
                legendgroup=i18n(fuel),
                showlegend=False,
                mode="markers",
                marker=dict(
                    size=16,
                    color=colors[fuel],
                    line=dict(color="white", width=1.1),
                ),
                customdata=list(zip(target_years, hover_labels)),
                hovertemplate=i18n("Target")
                + " "
                + i18n(fuel)
                + " (%{customdata[0]}): %{customdata[1]}<extra></extra>",
            )
        )

    # --------------------------------------------------------
    # 6. Revised targets as triangle markers
    # --------------------------------------------------------

    revision_mark_x = []
    revision_mark_y = []
    revision_mark_symbols = []
    revision_mark_hover = []

    for fuel in fuel_order:
        for i, year in enumerate(target_years):
            values = revision_map.get(fuel, {}).get(year, [])

            if len(values) > 1:
                df_revision = df[
                    (df["Fuel"] == fuel) & (df["Target_Year"] == year)
                ].sort_values("Announcement_Year")

                ordered_values = df_revision["Value"].tolist()

                if len(ordered_values) >= 2:
                    start_value = ordered_values[0]
                    end_value = ordered_values[-1]

                    direction_key = "up" if end_value > start_value else "down"
                    toward_tail = 1 if start_value > end_value else -1

                    revision_mark_x.append(x[i])
                    revision_mark_y.append(
                        end_value + REVISION_MARK_OFFSET * toward_tail
                    )
                    revision_mark_symbols.append(
                        "triangle-up" if direction_key == "up" else "triangle-down"
                    )
                    revision_mark_hover.append(
                        i18n(
                            "The {fuel} target for {year} was revised "
                            + direction_key
                            + " from {start}% to {end}%.",
                            year=year,
                            fuel=i18n(fuel).lower(),
                            start=f"{start_value:g}",
                            end=f"{end_value:g}",
                        )
                    )

    fig.add_trace(
        go.Scatter(
            x=revision_mark_x,
            y=revision_mark_y,
            mode="markers",
            name=i18n("Revised target"),
            legend="legend2",
            legendgroup="Revised target",
            showlegend=False,
            marker=dict(
                size=9,
                color=REVISION_ARROW_COLOR,
                symbol=revision_mark_symbols,
            ),
            customdata=revision_mark_hover,
            hovertemplate="%{customdata}<extra></extra>",
        )
    )

    # --------------------------------------------------------
    # 7. Axis styling
    # --------------------------------------------------------

    fig.update_layout(
        font=dict(family=font_family, size=14),
        xaxis=dict(
            title=dict(text=i18n("Target year"), font=dict(size=14)),
            tickmode="array",
            tickvals=list(x),
            ticktext=[str(year) for year in target_years],
            range=[-0.55, len(target_years) - 0.45],
            linecolor="#4D4D4D",
            linewidth=1.1,
        ),
        yaxis=dict(
            title=dict(
                text=i18n("Share of primary energy consumption (%)"),
                font=dict(size=14),
            ),
            range=[0, 90],
            dtick=10,
            gridcolor=GRID_COLOR,
            gridwidth=0.65,
            griddash="dash",
            zeroline=False,
            linecolor="#4D4D4D",
            linewidth=1.1,
        ),
        legend=dict(
            orientation="h",
            x=0.5,
            xanchor="center",
            y=-0.18,
            yanchor="top",
            font=dict(size=14),
        ),
        legend2=dict(
            orientation="h",
            x=0.5,
            xanchor="center",
            y=-0.30,
            yanchor="top",
            font=dict(size=14),
        ),
        hovermode="closest",
        hoverlabel=dict(font=dict(family=font_family, size=12)),
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(l=72, r=24, t=16, b=175),
    )

    # --------------------------------------------------------
    # 8. Legend-only traces for symbol meaning
    # --------------------------------------------------------

    fig.add_trace(
        go.Scatter(
            x=[None],
            y=[None],
            name=i18n("Target"),
            legend="legend2",
            mode="markers",
            marker=dict(
                size=10,
                color="#404040",
                line=dict(color="white", width=1.0),
            ),
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[None],
            y=[None],
            name=i18n("Realised"),
            legend="legend2",
            mode="lines",
            line=dict(color="#404040", width=2.1),
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[None],
            y=[None],
            name=i18n("Revised target"),
            legend="legend2",
            legendgroup="Revised target",
            mode="markers",
            marker=dict(symbol="triangle-down", size=13, color=REVISION_ARROW_COLOR),
            hoverinfo="skip",
        )
    )

    return fig


if __name__ == "__main__":
    make_energy_mix_shares_plotly().write_html(
        "energy_shares_plotly_preview.html",
        full_html=True,
        include_plotlyjs=True,
    )
    print("Wrote energy_shares_plotly_preview.html")
