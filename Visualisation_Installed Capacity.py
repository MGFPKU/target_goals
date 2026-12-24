import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

from i18n import i18n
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
    "hydro": "#4C6F6A",  # muted blue-green, brand-adjacent
    "wind": "#2A5F4A",  # logo green
    "solar": "#6E8B4E",  # muted olive-green
    "wind+solar": "#A7C8A0",  # pale green
    "pumped storage": "#BFD3CF",  # pale teal-gray
    "new energy storage": "#7FB7A3",  # soft green-teal
}

TARGET_POS = {2015: 0, 2020: 2.4, 2025: 4.8, 2030: 7.2, 2035: 9.6}
ACHIEVED_POS = {2015: 0.84, 2020: 3.24, 2025: 5.64}

# Thermal intentionally excluded from the achievement-gap panels
OVERLAP_TECH = ["nuclear", "hydro", "wind", "solar", "pumped storage"]


def _setup_diff_panel(axis, year):
    axis.axhline(0, color="black", linewidth=0.8)
    axis.set_title(
        i18n("Target achievement gap ({})", year), loc="left", fontweight="bold"
    )
    axis.set_ylabel(i18n("GW"))
    axis.grid(axis="y", linestyle="--", alpha=0.3)
    axis.set_xticks(range(len(OVERLAP_TECH)))
    axis.set_xticklabels(
        [
            i18n("Nuclear"),
            i18n("Hydro"),
            i18n("Wind"),
            i18n("Solar"),
            i18n("Pumped\nstorage"),
        ],
        fontsize=9,
    )


def _draw_diff_panel(axis, year):
    diffs = [
        ACHIEVED_DATA[year][tech] - TARGET_DATA[year][tech]
        for tech in OVERLAP_TECH
        if tech in TARGET_DATA[year]
    ]
    neg = min(0.0, min(diffs))
    pos = max(0.0, max(diffs))
    span = max(pos - neg, 1.0)
    axis.set_ylim(neg - 0.15 * span, pos + 0.2 * span)
    text_lift = 0.05 * span

    for idx, tech in enumerate(OVERLAP_TECH):
        if tech in TARGET_DATA[year]:
            axis.bar(
                idx,
                ACHIEVED_DATA[year][tech] - TARGET_DATA[year][tech],
                color=COLOR_MAP[tech],
                edgecolor="black",
                linewidth=0.8,
            )
        else:
            axis.text(
                idx, text_lift, i18n("No target"), ha="center", va="bottom",
                fontsize=8.5, color="#666666",
            )
    _setup_diff_panel(axis, year)


def make_installed_capacity_plot():
    fig = plt.figure(figsize=(15, 12))
    grid = fig.add_gridspec(
        3,
        2,
        width_ratios=[2.5, 1.5],
        height_ratios=[1, 1, 1],
        left=0.075,
        right=0.94,
        top=0.90,
        bottom=0.12,
        wspace=0.3,
        hspace=0.45,
    )

    ax_main = fig.add_subplot(grid[:, 0])
    ax_diff_2015 = fig.add_subplot(grid[0, 1])
    ax_diff_2020 = fig.add_subplot(grid[1, 1])
    ax_diff_2025 = fig.add_subplot(grid[2, 1])

    width = 0.62
    target_edge = "#666666"
    achieved_edge = "#000000"
    line_width = 0.9

    for year, values in TARGET_DATA.items():
        bottom = 0
        for technology in TARGET_ORDER:
            value = values.get(technology, 0)
            if value <= 0:
                continue
            ax_main.bar(
                TARGET_POS[year],
                value,
                width,
                bottom=bottom,
                color=COLOR_MAP[technology],
                edgecolor=target_edge,
                linewidth=line_width,
            )
            bottom += value
        ax_main.text(
            TARGET_POS[year],
            bottom + 25,
            i18n("Target"),
            ha="center",
            va="bottom",
            rotation=90,
        )

    for year, values in ACHIEVED_DATA.items():
        bottom = 0
        for technology in ACHIEVED_ORDER:
            value = values.get(technology, 0)
            if value <= 0:
                continue
            ax_main.bar(
                ACHIEVED_POS[year],
                value,
                width,
                bottom=bottom,
                color=COLOR_MAP[technology],
                edgecolor=achieved_edge,
                linewidth=line_width,
            )
            bottom += value
        ax_main.text(
            ACHIEVED_POS[year],
            bottom + 25,
            i18n("Realized"),
            ha="center",
            va="bottom",
            rotation=90,
        )

    ax_main.set_ylabel(i18n("Installed capacity (GW)"))
    ax_main.grid(axis="y", linestyle="--", alpha=0.35)
    ax_main.set_axisbelow(True)

    x_ticks = [
        (TARGET_POS[2015] + ACHIEVED_POS[2015]) / 2,
        (TARGET_POS[2020] + ACHIEVED_POS[2020]) / 2,
        (TARGET_POS[2025] + ACHIEVED_POS[2025]) / 2,
        TARGET_POS[2030],
        TARGET_POS[2035],
    ]
    ax_main.set_xticks(x_ticks)
    ax_main.set_xticklabels(["2015", "2020", "2025", "2030", "2035"])

    max_target = max(sum(values.values()) for values in TARGET_DATA.values())
    max_achieved = max(sum(values.values()) for values in ACHIEVED_DATA.values())
    ax_main.set_ylim(0, max(max_target, max_achieved) + 400)

    legend_order = [
        "thermal",
        "nuclear",
        "hydro",
        "wind",
        "solar",
        "wind+solar",
        "pumped storage",
        "new energy storage",
    ]
    legend_items = [
        Patch(
            facecolor=COLOR_MAP[technology],
            edgecolor="black",
            linewidth=line_width,
            label=i18n(technology.capitalize()),
        )
        for technology in legend_order
    ]
    fig.legend(
        handles=legend_items,
        frameon=False,
        ncol=4,
        title=i18n("Technology"),
        loc="lower center",
        bbox_to_anchor=(0.5, 0.015),
        bbox_transform=fig.transFigure,
    )

    _draw_diff_panel(ax_diff_2015, 2015)
    _draw_diff_panel(ax_diff_2020, 2020)
    _draw_diff_panel(ax_diff_2025, 2025)

    ax_main.set_title(
        i18n(
            "Installed capacity targets, realized values, and\nachievement gaps for major power technologies"
        ),
        loc="left",
        fontweight="bold",
    )

    return fig


if __name__ == "__main__":
    make_installed_capacity_plot()
    plt.show()
