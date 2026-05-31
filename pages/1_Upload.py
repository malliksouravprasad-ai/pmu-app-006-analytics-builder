"""Page 1 — Upload dataset."""
import sys, os
_APP_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PMU_ROOT = os.path.dirname(os.path.dirname(_APP_DIR))
for _p in [_PMU_ROOT, _APP_DIR]:
    if _p not in sys.path: sys.path.insert(0, _p)

import streamlit as st
import pandas as pd
from engine import init_state, reset_state, get_job, set_job, set_df, has_data, get_df

st.set_page_config(page_title="Upload — Analytics Builder", page_icon="📂", layout="wide")
init_state()

with st.sidebar:
    st.markdown("## 📊 Analytics Builder")
    st.caption("APP-006 · OSEPA PMU Tool Suite")
    st.markdown("---")
    if has_data():
        df_ = get_df()
        st.success(f"**{len(df_):,}** rows · **{len(df_.columns)}** columns loaded")
    if st.button("🗑 Start Over", use_container_width=True): reset_state(); st.rerun()

st.markdown("# 📂 Upload Dataset")
st.caption("Step 1 of 5 — Load the dataset you want to analyse")
st.markdown("---")

job = get_job()
col1, col2 = st.columns([2, 1])
with col1:
    project_code = st.text_input("Project Code", value=job.project_code or "PMU",
                                 placeholder="e.g., FLN, OSEPA, ADM")
with col2:
    st.caption("")

uploaded = st.file_uploader("Upload your dataset (XLSX or CSV)",
                             type=["xlsx", "xls", "csv"])

if uploaded:
    try:
        if uploaded.name.endswith(".csv"):
            df = pd.read_csv(uploaded)
        else:
            df = pd.read_excel(uploaded)

        df = df.dropna(how="all").reset_index(drop=True)
        set_df(df)
        job.project_code = project_code.strip().upper() or "PMU"
        set_job(job)

        st.success(f"Loaded **{len(df):,}** rows and **{len(df.columns)}** columns from **{uploaded.name}**")
        st.markdown("---")

        # Column overview
        st.markdown("### Column Summary")
        col_info = []
        for c in df.columns:
            dtype = str(df[c].dtype)
            nulls = int(df[c].isna().sum())
            uniq  = int(df[c].nunique())
            sample = str(df[c].dropna().iloc[0]) if df[c].notna().any() else "—"
            col_info.append({"Column": c, "Type": dtype, "Nulls": nulls,
                             "Unique": uniq, "Sample": sample[:50]})
        st.dataframe(pd.DataFrame(col_info), use_container_width=True, hide_index=True)

        st.markdown("### Data Preview (first 10 rows)")
        st.dataframe(df.head(10), use_container_width=True)

    except Exception as e:
        st.error(f"Could not read file: {e}")

elif has_data():
    df = get_df()
    st.info(f"Using previously uploaded data — **{len(df):,}** rows, **{len(df.columns)}** columns.")
    st.dataframe(df.head(5), use_container_width=True)
