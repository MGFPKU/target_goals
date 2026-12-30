import importlib.util
import os
from pathlib import Path

from shiny import App, reactive, render, ui

from i18n import i18n, set_language


def _load_plot_builder(module_name, script_name, function_name):
    script_path = Path(__file__).with_name(script_name)
    spec = importlib.util.spec_from_file_location(module_name, script_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return getattr(module, function_name)


make_carbon_intensity_plotly = _load_plot_builder(
    "annual_carbon_intensity_viz_plotly",
    "Visualisation_Annual Carbon Intensity Plotly.py",
    "make_carbon_intensity_plotly",
)
make_energy_intensity_plotly = _load_plot_builder(
    "annual_energy_intensity_viz_plotly",
    "Visualisation_Energy Intensity Plotly.py",
    "make_energy_intensity_plotly",
)
make_energy_mix_shares_plotly = _load_plot_builder(
    "energy_shares_viz_plotly",
    "Visualisation_Energy Shares Plotly.py",
    "make_energy_mix_shares_plotly",
)
make_installed_capacity_plotly = _load_plot_builder(
    "installed_capacity_viz_plotly",
    "Visualisation_Installed Capacity Plotly.py",
    "make_installed_capacity_plotly",
)
make_forest_stock_plotly = _load_plot_builder(
    "forest_viz_plotly",
    "Visualisation_Forest stock volume Plotly.py",
    "make_forest_stock_plotly",
)


def _plotly_html(fig, height):
    return ui.HTML(
        fig.to_html(
            full_html=False,
            include_plotlyjs=False,
            default_width="100%",
            default_height=height,
            config={"displaylogo": False, "responsive": True},
        )
    )

app_ui = ui.page_fluid(
    ui.tags.style(
        """
        .plot-shell {
            max-width: 1000px;
            margin-left: auto;
            margin-right: auto;
        }
        .nav-tabs .nav-link {
            color: #4B7C6A !important;
        }

        .nav-tabs .nav-link.active {
            color: #000000 !important;
        }

        /* Center the entire app content */
        body {
            display: flex;
            flex-direction: column;
            min-height: 100vh;
            margin: 0;
            font-family: -apple-system, BlinkMacSystemFont, 'Microsoft YaHei',
                '微软雅黑', 'PingFang SC', 'STHeiti', SimHei,
                'Noto Sans SC', 'Noto Sans CJK SC',
                Arial, Helvetica, sans-serif;
        }

        .container-fluid {
            flex: 1;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
        }
        """
    ),
    ui.output_ui("tabset"),
    ui.include_js(Path(__file__).parent / "www" / "iframe-height.js"),
    ui.include_js(Path(__file__).parent / "www" / "plotly.min.js"),
    ui.tags.footer(
        ui.tags.a(
            "京ICP备2026080251号-1",
            href="https://beian.miit.gov.cn/",
            target="_blank",
            style="text-decoration: none; color: #888;",
        ),
        style="text-align: center; padding: 12px 0; font-size: 0.85em;",
    ),
)


def server(input, output, session):

    @reactive.calc
    def lang():
        query = session.clientdata.url_search()
        params = {}
        if query.startswith("?"):
            query = query[1:]
        for pair in query.split("&"):
            if "=" in pair:
                k, v = pair.split("=", 1)
                params[k] = v
        # Query param takes precedence; fall back to env var; ultimate default EN
        return params.get("lang") or os.getenv("LANGUAGE", "EN")

    @render.ui
    def tabset():
        set_language(lang())
        return ui.navset_tab(
            ui.nav_panel(
                i18n("Carbon intensity"),
                ui.div(
                    ui.output_ui("carbon_intensity_plotly"),
                    class_="plot-shell",
                ),
                ui.div(
                    ui.p(
                        i18n("Note: Data are shown only for years in which they were reported in official sources.")
                    ),
                    ui.p(
                        i18n("Sources: Target data is from the Target Tracker; realised data from Statistical Communiques of the PRC, State Council Reports on the Work of the Government, Reports on the Implementation of the Plans for Economic and Social Development, and China's Policies and Actions on Climate Change Annual Reports.")
                    ),
                    class_="plot-shell",
                ),
            ),
            ui.nav_panel(
                i18n("Energy intensity"),
                ui.div(
                    ui.output_ui("energy_intensity_plotly"),
                    class_="plot-shell",
                ),
                ui.div(
                    ui.p(
                        i18n("Note: Data are shown only for years in which they were reported in official sources.")
                    ),
                    ui.p(
                        i18n("Sources: Target data is from the Target Tracker; realised data from Statistical Communiques of the PRC, State Council Reports on the Work of the Government, Reports on the Implementation of the Plans for Economic and Social Development, and China's Policies and Actions on Climate Change Annual Reports.")
                    ),
                    class_="plot-shell",
                ),
            ),
            ui.nav_panel(
                i18n("Energy mix shares"),
                ui.div(
                    ui.output_ui("energy_mix_shares_plotly"),
                    class_="plot-shell",
                ),
                ui.div(
                    ui.p(
                        i18n("Note: Data are shown only for years in which they were reported in official sources. Non-fossil refers to the energy consumption from hydropower, nuclear power, wind power, solar power, biomass energy, and geothermal energy.")
                    ),
                    ui.p(
                        i18n("Source: Target data is from the Target Tracker; the realized data is from official Chinese policy documents and national statistics.")
                    ),
                    class_="plot-shell",
                ),
            ),
            ui.nav_panel(
                i18n("Installed power generation capacity"),
                ui.div(
                    ui.output_ui("installed_capacity_plotly"),
                    class_="plot-shell",
                ),
                ui.div(
                    ui.p(
                        i18n("Note: Installed capacity refers to the total power output of all power generation units at rated conditions. Coal- and gas-fired capacity targets are combined as a thermal power target for comparison with realised data. Hydro is shown as regular hydro, excluding pumped storage, which is listed separately. No official policy document sets 2025 capacity targets for coal-fired, gas-fired, wind, or solar power. A positive achievement gap means the realized value exceeds the target; a negative gap means it falls short.")
                    ),
                    ui.p(
                        i18n("Source: Target data is from the Target Tracker; the realized data is from the National Energy Administration and China Electricity Council.")
                    ),
                    class_="plot-shell",
                ),
            ),
            ui.nav_panel(
                i18n("Forest stock volume"),
                ui.div(
                    ui.output_ui("forest_stock_plotly"),
                    class_="plot-shell",
                ),
                ui.div(
                    ui.p(
                        i18n("Note: Forest stock volume refers to the total trunk volume of all trees in the forest.")
                    ),
                    ui.p(
                        i18n("Source: Target data is from the Target Tracker; the realized data is from official Chinese forestry statistics and sector reports.")
                    ),
                    class_="plot-shell",
                ),
            ),
            id="tab",
            selected=i18n("Energy intensity"),
        )

    @render.ui
    def carbon_intensity_plotly():
        set_language(lang())
        return _plotly_html(make_carbon_intensity_plotly(), "460px")

    @render.ui
    def energy_intensity_plotly():
        set_language(lang())
        return _plotly_html(make_energy_intensity_plotly(), "460px")

    @render.ui
    def energy_mix_shares_plotly():
        set_language(lang())
        return _plotly_html(make_energy_mix_shares_plotly(), "500px")

    @render.ui
    def installed_capacity_plotly():
        set_language(lang())
        return _plotly_html(make_installed_capacity_plotly(), "880px")

    @render.ui
    def forest_stock_plotly():
        set_language(lang())
        return _plotly_html(make_forest_stock_plotly(), "430px")


app = App(app_ui, server)
