"""Page 2 — Define ranking views."""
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
    RankDef, RANK_MODES, add_ranking, remove_ranking, rank_entities,
)

st.set_page_config(page_title="Ranking — Analytics Builder", page_icon="🏆", layout="wide")
init_state()

with st.sidebar:
    st.markdown("## 📊 Analytics Builder")
    st.caption("APP-006 · OSEPA PMU Tool Suite")
    st.markdown("---")
    if has_data():
        job = get_job()
        st.info(f"**{len(job.rankings)}** ranking(s) defined")
    if st.button("🗑 Start Over", use_container_width=True): reset_state(); st.rerun()

st.markdown("# 🏆 Ranking Builder")
st.caption("Step 2 of 5 — Define how to rank entities")
st.markdown("---")

if not has_data():
    st.warning("Please upload a file first.")
    st.stop()

df  = get_df()
job = get_job()
all_cols     = list(df.columns)
numeric_cols = [c for c in all_cols if pd.api.types.is_numeric_dtype(df[c])]

# ── Existing rankings ─────────────────────────────────────────────────────────
if job.rankings:
    st.markdown("### Defined Rankings")
    for rd in job.rankings:
        with st.expander(f"**{rd.name}** · {rd.rank_mode.replace('_', ' ').title()}", expanded=False):
            col1, col2 = st.columns([4, 1])
            with col1:
                if rd.rank_mode == "weighted":
                    st.write(f"Entity: **{rd.entity_col}** · Weighted composite score")
                    wdict = rd.weight_dict()
                    for wc, wv in wdict.items():
                        st.write(f"  - {wc}: weight {int(wv)}"
                                 + (" (lower=better)" if wc in rd.invert_cols else ""))
                else:
                    direction = "ascending" if rd.ascending else "descending"
                    st.write(f"Entity: **{rd.entity_col}** · Value: **{rd.value_col}** · "
                             f"Sort {direction}"
                             + (f" · Top {rd.top_n}" if rd.rank_mode != "simple" else ""))
            with col2:
                if st.button("Remove", key=f"del_rank_{rd.rank_id}"):
                    remove_ranking(rd.rank_id)
                    st.rerun()
                if st.button("Preview", key=f"prev_rank_{rd.rank_id}"):
                    result = rank_entities(df, rd)
                    st.dataframe(result, use_container_width=True, hide_index=True)
    st.markdown("---")

# ── Add new ranking ───────────────────────────────────────────────────────────
st.markdown("### Add New Ranking")

with st.form("add_ranking_form", clear_on_submit=True):
    name = st.text_input("Ranking Name *", placeholder="e.g., District Attendance Ranking")
    entity_col = st.selectbox("Entity Column *", all_cols,
                               help="Column that identifies each entity (e.g., District, Block, School)")

    mode_label = st.radio("Rank Mode *",
                           list(RANK_MODES.keys()),
                           format_func=lambda m: RANK_MODES[m],
                           horizontal=False)

    st.markdown("---")

    if mode_label != "weighted":
        c1, c2 = st.columns(2)
        with c1:
            value_col = st.selectbox("Value Column *", numeric_cols or all_cols,
                                      help="The indicator to rank by")
            ascending = st.checkbox("Lower value = better rank (e.g., dropout rate)",
                                    value=False)
        with c2:
            if mode_label in ("top_n", "bottom_n"):
                top_n = st.number_input("Show how many entities (N)?",
                                         min_value=1, max_value=50, value=5, step=1)
            else:
                top_n = 999
        # Placeholders for weighted fields (unused)
        weight_cols_sel = []
        w_vals = {}
        invert_sel = []
        normalize = True
    else:
        st.markdown("**Select indicators and assign weights (total need not sum to 100 — weights are normalized)**")
        if not numeric_cols:
            st.warning("No numeric columns detected.")
        weight_cols_sel = st.multiselect("Indicator Columns *", numeric_cols,
                                          help="Select all indicators to include in the composite score")
        invert_sel = st.multiselect("Lower-is-better indicators (will be inverted)",
                                     weight_cols_sel)
        normalize   = st.checkbox("Normalize each indicator to 0–100 before combining", value=True)
        w_vals = {}
        if weight_cols_sel:
            st.markdown("Set weight for each indicator:")
            cols_per_row = 3
            for i in range(0, len(weight_cols_sel), cols_per_row):
                row_cols = st.columns(cols_per_row)
                for j, wc in enumerate(weight_cols_sel[i:i + cols_per_row]):
                    with row_cols[j]:
                        w_vals[wc] = st.number_input(wc, min_value=0, max_value=100,
                                                       value=50, step=5, key=f"w_{wc}")
        # Placeholders
        value_col = ""
        ascending = False
        top_n = 999

    submitted = st.form_submit_button("Save Ranking", type="primary")

    if submitted:
        if not name.strip():
            st.error("Ranking name is required.")
        elif mode_label == "weighted" and not weight_cols_sel:
            st.error("Select at least one indicator for weighted ranking.")
        elif mode_label != "weighted" and not value_col:
            st.error("Value column is required.")
        else:
            rdef = RankDef(
                name=name.strip(),
                entity_col=entity_col,
                value_col=value_col,
                rank_mode=mode_label,
                ascending=ascending,
                top_n=int(top_n),
                weight_cols=weight_cols_sel,
                weight_values=[float(w_vals.get(c, 50)) for c in weight_cols_sel],
                normalize=normalize,
                invert_cols=invert_sel,
            )
            add_ranking(rdef)
            st.success(f"Ranking **{name.strip()}** saved.")
            st.rerun()

st.markdown("---")
st.info("Define as many ranking views as needed, then proceed to **Variance** or **Generate**.")
