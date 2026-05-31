"""Page 3 — Define variance analyses."""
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
    VarianceDef, VARIANCE_MODES, add_variance, remove_variance, calc_variance,
)

st.set_page_config(page_title="Variance — Analytics Builder", page_icon="🎯", layout="wide")
init_state()

with st.sidebar:
    st.markdown("## 📊 Analytics Builder")
    st.caption("APP-006 · OSEPA PMU Tool Suite")
    st.markdown("---")
    if has_data():
        job = get_job()
        st.info(f"**{len(job.variances)}** variance analysis(es) defined")
    if st.button("🗑 Start Over", use_container_width=True): reset_state(); st.rerun()

st.markdown("# 🎯 Variance Analyser")
st.caption("Step 3 of 5 — Target vs achievement, period comparisons, and growth analysis")
st.markdown("---")

if not has_data():
    st.warning("Please upload a file first.")
    st.stop()

df  = get_df()
job = get_job()
all_cols     = list(df.columns)
numeric_cols = [c for c in all_cols if pd.api.types.is_numeric_dtype(df[c])]

# ── Existing variances ────────────────────────────────────────────────────────
if job.variances:
    st.markdown("### Defined Variance Analyses")
    for vd in job.variances:
        with st.expander(f"**{vd.name}** · {VARIANCE_MODES.get(vd.variance_mode, '')}",
                         expanded=False):
            col1, col2 = st.columns([4, 1])
            with col1:
                if vd.variance_mode == "target_vs_achievement":
                    tgt = f"column **{vd.target_col}**" if vd.target_col else f"fixed **{vd.target_fixed}**"
                    st.write(f"Entity: **{vd.entity_col}** · Actual: **{vd.actual_col}** · Target: {tgt}")
                else:
                    st.write(f"Entity: **{vd.entity_col}** · "
                             f"Period A: **{vd.period_a_col}** · Period B: **{vd.period_b_col}**")
            with col2:
                if st.button("Remove", key=f"del_var_{vd.var_id}"):
                    remove_variance(vd.var_id)
                    st.rerun()
                if st.button("Preview", key=f"prev_var_{vd.var_id}"):
                    result = calc_variance(df, vd)
                    st.dataframe(result, use_container_width=True, hide_index=True)
    st.markdown("---")

# ── Add new variance ──────────────────────────────────────────────────────────
st.markdown("### Add New Variance Analysis")

with st.form("add_variance_form", clear_on_submit=True):
    name = st.text_input("Analysis Name *", placeholder="e.g., Attendance vs Target")
    entity_col = st.selectbox("Entity Column *", all_cols,
                               help="Column that identifies each entity (e.g., District, Block)")

    mode_label = st.radio("Analysis Mode *",
                           list(VARIANCE_MODES.keys()),
                           format_func=lambda m: VARIANCE_MODES[m],
                           horizontal=False)

    st.markdown("---")

    if mode_label == "target_vs_achievement":
        c1, c2 = st.columns(2)
        with c1:
            actual_col  = st.selectbox("Actual Value Column *", numeric_cols or all_cols,
                                        help="The column containing actual values (e.g., Attendance Rate)")
        with c2:
            target_type = st.radio("Target source", ["Column in data", "Fixed target value"])

        if target_type == "Column in data":
            target_col   = st.selectbox("Target Column *",
                                         [c for c in numeric_cols if c != actual_col] or numeric_cols,
                                         help="Column containing per-entity target values")
            target_fixed = None
        else:
            target_col   = ""
            target_fixed = st.number_input("Fixed Target Value *", value=100.0, step=1.0,
                                            help="Same target applies to all entities")
        # Unused fields
        period_a_col = period_b_col = ""

    else:  # period_diff or growth
        c1, c2 = st.columns(2)
        with c1:
            period_a_col = st.selectbox("Baseline Column (Period A) *", numeric_cols or all_cols,
                                         help="Earlier period or baseline (e.g., Q1 enrolment)")
        with c2:
            period_b_col = st.selectbox("Comparison Column (Period B) *",
                                         [c for c in (numeric_cols or all_cols) if c != period_a_col]
                                         or numeric_cols,
                                         help="Later period to compare against (e.g., Q3 enrolment)")
        actual_col   = ""
        target_col   = ""
        target_fixed = None

    submitted = st.form_submit_button("Save Variance Analysis", type="primary")

    if submitted:
        err = None
        if not name.strip():
            err = "Analysis name is required."
        elif mode_label == "target_vs_achievement":
            if not actual_col:
                err = "Actual value column is required."
            elif target_type == "Column in data" and not target_col:
                err = "Target column is required."
            elif target_type == "Fixed target value" and target_fixed is None:
                err = "Target value is required."
        else:
            if not period_a_col or not period_b_col:
                err = "Both period columns are required."
            elif period_a_col == period_b_col:
                err = "Period A and Period B must be different columns."

        if err:
            st.error(err)
        else:
            vdef = VarianceDef(
                name=name.strip(),
                entity_col=entity_col,
                actual_col=actual_col,
                variance_mode=mode_label,
                target_col=target_col,
                target_fixed=float(target_fixed) if target_fixed is not None else None,
                period_a_col=period_a_col,
                period_b_col=period_b_col,
            )
            add_variance(vdef)
            st.success(f"Variance analysis **{name.strip()}** saved.")
            st.rerun()

st.markdown("---")
st.info("Define as many variance analyses as needed, then proceed to **Trend** or **Generate**.")
