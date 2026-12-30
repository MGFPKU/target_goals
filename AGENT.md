# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Run the app (development)
shiny run app.py --port 8000

# Visit with Chinese language
# http://localhost:8000?lang=CN

# Preview any plot standalone (writes a *_plotly_preview.html file, gitignored)
python "Visualisation_Energy Intensity Plotly.py"
python "Visualisation_Annual Carbon Intensity Plotly.py"
python "Visualisation_Energy Shares Plotly.py"
python "Visualisation_Installed Capacity Plotly.py"
python "Visualisation_Forest stock volume Plotly.py"
```

## Architecture

Shiny for Python app with five interactive Plotly plots comparing China's climate/energy targets against realized data (carbon intensity, energy intensity, energy mix shares, installed capacity, forest stock volume). English/Chinese bilingual via URL query param (`?lang=CN`) or `LANGUAGE` env var.

### Font rendering

- **UI text (CSS)**: `font-family` on `body` in `app.py`'s inline `<style>` — matches the embedding website's stack (`Microsoft YaHei` → `PingFang SC` → `STHeiti` → `SimHei` → `Noto Sans CJK SC` → system fallbacks)
- **Plot text (Plotly)**: each module passes `get_font_family()` from `i18n.py` to `layout.font.family`; the browser renders the text with its own font fallback. For CN, `get_font_family()` uses matplotlib's `fontManager` to detect system CJK fonts (CSS-stack first, bundled `fonts/NotoSansCJKsc-Regular.ttf` second) — hence matplotlib stays in `requirements.txt` even though no plot is rendered with it.
- Bundled font registered once via `fontManager.addfont()`; 16 MB, SIL OFL licensed

### Language flow

1. `app.py`'s `lang()` reactive reads `?lang=` query param, falls back to `LANGUAGE` env var (default `"EN"`)
2. `set_language(lang)` sets a `contextvars.ContextVar` (per-session isolation for Shiny concurrency)
3. Every `@render.ui` calls `set_language()` at top
4. All user-facing strings go through `i18n(key)` — looks up `translation.json` for CN, returns key verbatim for EN

### Plot loading

`app.py` dynamically imports five `Visualisation_*.py` modules via `importlib.util._load_plot_builder()`. Each exports a parameterless `make_*_plotly()` function returning a `plotly.graph_objects.Figure`; the shared `_plotly_html(fig, height)` helper embeds it via `fig.to_html(full_html=False, include_plotlyjs=False)` inside a `@render.ui` (Shiny 1.7 has no `render.plotly`; `www/plotly.min.js`, copied from the plotly package, is included with `ui.include_js`). Targets are hardcoded in each plot module; realised values live in `realised_data.py` (still no CSV/JSON data files).

Default selected tab: `i18n("Energy intensity")`.

### Realised data maintenance

- All realised values live in `realised_data.py`, grouped per plot, each block annotated with its source and a `last_updated` marker.
- **Annual screening**: after the prior-year statistical releases land (NBS Statistical Communiqué ~Feb, NEA/CEC year-end power statistics ~Jan, NFGA land-greening report ~spring), review each block in `realised_data.py` for superseding values; update the numbers and the `last_updated` marker.
- Sources marked "(verify)" are best-guess attributions; confirm before citing.

### Key patterns across all plot modules

- Colors defined as module-level constants (`TARGET_COLOR = '#2F6B58'`, `ACHIEVED_COLOR = '#405A79'`)
- Legend placed horizontally below the x-axis (`legend.orientation="h"`, `x=0.5`, negative `y` + generous `margin.b`); no in-plot titles — the tab header serves as the title
- Dashed gridlines via `gridcolor`/`gridwidth`/`griddash`; `zeroline=False` except the achievement-gap panels
- Each file has `if __name__ == "__main__":` block writing a `*_plotly_preview.html` file (gitignored) for standalone visual checks
- Energy Shares: categorical x is encoded as positions (`year_to_x`) with `tickvals`/`ticktext`, matching the original equal spacing (a numeric axis would stretch the 2035→2060 gap); revision arrows are `fig.add_annotation` with `ax`/`ay`
- Installed capacity: `make_subplots(rows=3, cols=2)` with the left panel `rowspan=3`; stacked bars via layout-level `barmode="stack"` (same-x traces stack in insertion order)

## Gotchas

- **Plotly 7.x API removals**: `go.Bar` has no `stackgroup`/`offsetgroup` and `go.Scatter` has no `textangle` anymore. Stacking is controlled by layout `barmode="stack"`; rotated text must use `go.layout.Annotation` (which still has `textangle`).
- **Plotly rendering**: Shiny's `renderContent` uses jQuery `.html()`, which executes the inline `Plotly.newPlot` script emitted by `fig.to_html()`. Keep `include_plotlyjs=False`; the library is served locally from `www/plotly.min.js` (no CDN, needed for China access). If `www/plotly.min.js` ever lags the installed plotly version, re-copy it from `plotly/package_data/plotly.min.js`.
- **Installed capacity alignment**: targets split coal/gas separately; realized data combines them as "火电" (thermal). Hydro is **regular hydro (excl. pumped storage)** on both target and realized sides — realized regular hydro is derived by subtracting NEA/CEC pumped-storage figures from their hydro totals; pumped storage is listed separately. The 2025 target follows the 14th FYP Modern Energy System Plan; wind/solar had no official 2025 capacity targets, so the gap panel marks them "No target"; the scope notes live in the app-level Note under the plot (not in the figure).
- **Translation keys** may contain literal `\n` newlines (Plotly tick labels need `<br>` — see `"Pumped\nstorage"`, which the installed capacity module converts with `.replace("\n", "<br>")`). Keys with `{}` placeholders are resolved via `str.format()`.
