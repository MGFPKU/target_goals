"""Realised (achieved) values for all plots, centralized for the annual
screening workflow: once a year, check each block against the latest
release of its source, update any superseded values, and bump the
`last_updated` marker.

Targets stay hardcoded in the plot modules — policy targets change rarely
and are tied to the plot narrative.

Sources marked "(verify)" are best-guess attributions; confirm against the
original releases before citing them anywhere.
"""

# ---------------------------------------------------------------------------
# Annual carbon intensity reductions (% per year)
# Source: derived from CO2 emissions estimates and GDP — no single official
#         series (verify)
# Last updated: 2026-12-24 — values through 2025
# ---------------------------------------------------------------------------
CARBON_INTENSITY_REALISED = {
    2013: -4.3,
    2014: -6.1,
    2015: -6.0,
    2016: -6.6,
    2017: -5.1,
    2018: -4.0,
    2019: -4.1,
    2020: -1.0,
    2021: -3.8,
    2022: -0.8,
    2023: -0.0,
    2024: -3.4,
    2025: -5.0,
}

# ---------------------------------------------------------------------------
# Annual energy intensity reductions (% per year)
# Source: NBS Statistical Communiqué (国民经济和社会发展统计公报) (verify)
# Last updated: 2026-12-24 — values through 2025
# ---------------------------------------------------------------------------
ENERGY_INTENSITY_REALISED = {
    2010: -4.01,
    2011: -2.01,
    2012: -3.6,
    2013: -3.7,
    2014: -4.8,
    2015: -5.6,
    2016: -5.0,
    2017: -3.7,
    2018: -3.1,
    2019: -2.6,
    2020: -0.1,
    2021: -2.7,
    2022: -0.1,
    2023: -0.5,
    2024: -3.8,
    2025: -5.1,
}

# ---------------------------------------------------------------------------
# Energy mix shares (%), primary energy consumption by fuel
# Source: NBS Statistical Communiqué (2025 communiqué published 2026-02-28)
# Last updated: 2026-12-24 — values through 2025
# ---------------------------------------------------------------------------
ENERGY_SHARES_REALISED = {
    "Year": [
        2025,
        2024,
        2023,
        2022,
        2021,
        2020,
        2019,
        2018,
        2017,
        2016,
        2015,
        2010,
    ],
    "Coal": [
        51.4,
        53.2,
        54.8,
        56.0,
        55.9,
        56.9,
        57.7,
        59.0,
        60.6,
        62.2,
        63.8,
        69.2,
    ],
    "Gas": [
        8.7,
        8.8,
        8.5,
        8.4,
        8.8,
        8.4,
        8.0,
        7.6,
        6.9,
        6.1,
        5.8,
        4.0,
    ],
    "Non-fossil": [
        21.7,
        19.8,
        17.9,
        17.6,
        16.7,
        15.9,
        15.3,
        14.5,
        13.6,
        13.0,
        12.0,
        9.4,
    ],
}

# ---------------------------------------------------------------------------
# Installed capacity (GW), year-end — realised
# Source: NEA 2025 national power statistics (全口径); CEC for 2015/2020
# Last updated: 2026-12-24 — values through 2025
# Note: hydro includes pumped storage as NEA/CEC report it; pumped is also
#       listed separately, matching the 2015/2020 convention (stacked totals
#       therefore double-count pumped storage).
# ---------------------------------------------------------------------------
INSTALLED_CAPACITY_REALISED = {
    2015: {
        "thermal": 990,
        "hydro": 319,
        "wind": 129,
        "solar": 43,
        "nuclear": 26,
        "pumped storage": 23,
    },
    2020: {
        "thermal": 1245,
        "hydro": 370,
        "wind": 281,
        "solar": 253,
        "nuclear": 50,
        "pumped storage": 31,
    },
    2025: {
        "thermal": 1539,
        "hydro": 448,
        "wind": 640,
        "solar": 1202,
        "nuclear": 62,
        "pumped storage": 66,
    },
}

# ---------------------------------------------------------------------------
# Forest coverage rate (%) — realised
# Source: NFGA national land-greening status communiqué / forest resource
#         inventory (verify)
# Last updated: 2026-12-24 — values through 2025
# ---------------------------------------------------------------------------
FOREST_COVERAGE_REALISED = [
    {"year": 2010, "value": 20.36, "label": "20.36"},
    {"year": 2015, "value": 21.66, "label": "21.66"},
    {"year": 2020, "value": 23.04, "label": "23.04"},
    {"year": 2025, "value": 25.09, "label": "25.09"},
]

# ---------------------------------------------------------------------------
# Forest stock volume (billion m³) — realised
# Source: NFGA national land-greening status communiqué / forest resource
#         inventory (verify)
# Last updated: 2026-12-24 — values through 2025
# ---------------------------------------------------------------------------
FOREST_STOCK_REALISED = [
    {"year": 2015, "value": 15.10, "label": "15.10"},
    {"year": 2020, "value": 17.56, "label": "17.56"},
    {"year": 2025, "value": 20.99, "label": "20.99"},
]
