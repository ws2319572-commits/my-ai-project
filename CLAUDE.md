# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Running the App

```bash
pip install -r requirements.txt
streamlit run calculator.py
```

The app runs at `http://localhost:8501` by default.

## Architecture

This is a **single-file Streamlit app** (`calculator.py`). All logic, styling, and UI live in that one file.

### Structure within `calculator.py`

1. **Global CSS** (lines 12–169) — injected via `st.markdown(..., unsafe_allow_html=True)`. Covers the dark glassmorphism theme, custom card styles, and Streamlit widget overrides.

2. **Shared helpers**:
   - `fmt(n, prefix, suffix)` — formats numbers as currency strings
   - `card(label, value, delta, delta_type)` — returns an HTML string for a glass-card metric display
   - `CHART_LAYOUT` dict — shared Plotly layout config (dark theme, fonts, grid colors) applied to every chart via `fig.update_layout(**CHART_LAYOUT)`

3. **Sidebar navigation** — a `st.radio` widget selects the active mode. Each mode renders its own sidebar inputs inside a `with st.sidebar:` block, keeping inputs co-located with the logic that uses them.

4. **Four calculation modes** (mutually exclusive `if/elif` branches):
   - `📈 複利計算` — compound interest with configurable compounding frequency
   - `💹 投資報酬率 (ROI)` — ROI and annualized return from cost/gain/hold-years
   - `📅 定期定額 (DCA)` — dollar-cost averaging with initial principal + monthly contributions
   - `⚖️ 多方案比較` — side-by-side comparison of 2–5 user-defined investment scenarios

   Each mode follows the same pattern: **sidebar inputs → summary metric cards → Plotly chart → optional detail table in `st.expander`**.

### UI Language

The UI is in **Traditional Chinese** (Taiwan). Keep labels, headers, and user-facing strings in Chinese when editing UI text.

### Key Constants (multi-scenario mode)

```python
DEFAULT_NAMES = ["保守型", "穩健型", "積極型", "高風險型", "激進型"]
DEFAULT_RATES = [3.0, 7.0, 12.0, 18.0, 25.0]
COLORS = ["#4facfe", "#00f2fe", "#f6d365", "#fda085", "#f093fb"]
```

These are the preset scenario names, rates, and chart colors for the comparison mode. The number of active scenarios is controlled by the `n_scenarios` slider (2–5).
