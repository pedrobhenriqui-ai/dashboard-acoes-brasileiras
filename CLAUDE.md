# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Setup & Running

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Architecture

Single-file Streamlit dashboard (`app.py`) for visualizing 2025 trading data for three Brazilian stocks: Petrobras (PETR4.SA), Bradesco (BBDC4.SA), and Ambev (ABEV3.SA).

**Data flow:**
1. `carregar_dados()` fetches historical data via `yfinance` for Jan–Dec 2025, caches it with `@st.cache_data`
2. Summary metrics (price, % change, high/low) are displayed per stock
3. Three tabs show interactive Plotly charts: closing prices, normalized performance, and monthly average volume

**Key constants at the top of `app.py`:** `TICKERS`, `START`/`END` date range, `CORES` (hex color per stock).

**Stack:** Streamlit (UI), yfinance (data), Plotly (charts), pandas (data manipulation). No build step, no test framework, no linting config.
