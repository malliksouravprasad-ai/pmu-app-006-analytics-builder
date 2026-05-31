"""APP-006 Analytics Builder — entry point."""
import sys, os
_APP_DIR  = os.path.dirname(os.path.abspath(__file__))
_PMU_ROOT = os.path.dirname(os.path.dirname(_APP_DIR))
for _p in [_PMU_ROOT, _APP_DIR]:
    if _p not in sys.path: sys.path.insert(0, _p)

import streamlit as st
from engine import init_state

st.set_page_config(page_title="Analytics Builder — OSEPA PMU Tools",
                   page_icon="📊", layout="wide")
init_state()

st.markdown("# 📊 Analytics Builder")
st.markdown("**APP-006 · OSEPA PMU Tool Suite**")
st.markdown("---")
st.markdown("""
### What this tool does

Generate ranked lists, target vs achievement analysis, period comparisons,
and trend analysis from any district, block, or school-level dataset.

Identify top performers, flag entities missing targets, and detect significant
changes across reporting periods — without building formulas manually.

---

### Workflow

| Step | Page | What you do |
|------|------|-------------|
| 1 | **Upload** | Load your dataset |
| 2 | **Ranking** | Define ranking views (who is top, who needs attention) |
| 3 | **Variance** | Define target vs achievement or period comparisons |
| 4 | **Trend** | Define trend analysis across multiple periods |
| 5 | **Generate** | Download analysis.xlsx + insights.xlsx |

---

### Outputs

| File | Contents |
|------|----------|
| **analysis.xlsx** | Full ranked tables, variance results, trend tables with growth matrix |
| **insights.xlsx** | Key findings, top/bottom performers, target status, trend alerts |
""")
st.info("👈 Use the sidebar to navigate between steps.")
