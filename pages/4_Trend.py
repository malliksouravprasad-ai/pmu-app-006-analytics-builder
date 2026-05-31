"""Page 4 — Define trend analyses."""
import sys, os
_APP_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PMU_ROOT = os.path.dirname(os.path.dirname(_APP_DIR))
for _p in [_PMU_ROOT, _APP_DIR]:
    if _p not in sys.path: sys.path.insert(0, _p)

import streamlit as st
import pandas as pd
from engine import (
    init_state, reset_state,
    get_df, get_job, has_data,
    TrendDef, TREND_INTERPRETATIONS, add_trend, remove_trend, analyze_trend,
)

st.set_page_config(page_title="Trend — Analytics Builder", page_icon="📈", layout="wide")
init_state()

with st.sidebar:
    st.markdown("## 📊 Analytics Builder")
    st.caption("APP-006 · OSEPA PMU Tool Suite")
    st.markdown("---")
    if has_data():
        job = get_job()
        st.info(f"**{len(job.trends)}** trend analysis(es) defined")
    if st.button("🗑 Start Over", use_container_width=True): reset_state(); st.rerun()

st.markdown("# 📈 Trend Analysis")
st.caption("Step 4 of 5 — Track changes across multiple reporting periods")
st.markdown("---")

if not has_data():
    st.warning("Please upload a file first.")
    st.stop()

df  = get_df()
job = get_job()
all_cols     = list(df.columns)
numeric_cols = [c for c in all_cols if pd.api.types.is_numeric_dtype(df[c])]

# ── Existing trends ───────────────────────────────────────────────────────────
if job.trends:
    st.markdown("### Defined Trend Analyses")
    for td in job.trends:
        with st.expander(f"**{td.name}** · {len(td.period_cols)} periods", expanded=False):
            col1, col2 = st.columns([4, 1])
            with col1:
                st.write(f"Entity: **{td.entity_col}** · Periods: {' → '.join(td.period_cols)}")
                st.write(f"Interpretation: **{TREND_INTERPRETATIONS.get(td.value_interpretation, '')}**"
                         f" · Alert threshold: **{td.change_threshold_pct}%**")
            with col2:
                if st.button("Remove", key=f"del_tr_{td.trend_id}"):
                    remove_trend(td.trend_id)
                    st.rerun()
                if st.button("Preview", key=f"prev_tr_{td.trend_id}"):
                    result = analyze_trend(df, td)
                    if not result["main"].empty:
                        st.dataframe(result["main"], use_container_width=True, hide_index=True)
                        if not result["growth_matrix"].empty:
                            st.caption("Period-on-Period Growth %")
                            st.dataframe(result["growth_matrix"], use_container_width=True,
                                         hide_index=True)
                    else:
                        st.warning("Could not generate trend results. Check column names.")
    st.markdown("---")

# ── Add new trend ─────────────────────────────────────────────────────────────
st.markdown("### Add New Trend Analysis")

with st.form("add_trend_form", clear_on_submit=True):
    name = st.text_input("Trend Analysis Name *", placeholder="e.g., District Attendance Trend")
    entity_col = st.selectbox("Entity Column *", all_cols,
                               help="Column that identifies each entity (e.g., District)")

    period_cols = st.multiselect(
        "Period Columns — select in chronological order *",
        numeric_cols,
        help="Select the columns representing each time period in order (oldest first). "
             "Example: Q1 Rate, Q2 Rate, Q3 Rate, Q4 Rate")

    c1, c2 = st.columns(2)
    with c1:
        interpretation = st.radio(
            "Value interpretation *",
            list(TREND_INTERPRETATIONS.keys()),
            format_func=lambda k: TREND_INTERPRETATIONS[k])
    with c2:
        threshold = st.slider(
            "Alert threshold (%)",
            min_value=5, max_value=50, value=10, step=5,
            help="Entities with overall change beyond this threshold are flagged as alerts")

    submitted = st.form_submit_button("Save Trend Analysis", type="primary")

    if submitted:
        if not name.strip():
            st.error("Trend analysis name is required.")
        elif not period_cols or len(period_cols) < 2:
            st.error("Select at least 2 period columns.")
        else:
            tdef = TrendDef(
                name=name.strip(),
                entity_col=entity_col,
                period_cols=period_cols,
                value_interpretation=interpretation,
                change_threshold_pct=float(threshold),
            )
            add_trend(tdef)
            st.success(f"Trend analysis **{name.strip()}** saved with **{len(period_cols)}** periods.")
            st.rerun()

st.markdown("---")
st.info("You can skip this step if trend analysis is not needed. Proceed to **Generate** when ready.")
