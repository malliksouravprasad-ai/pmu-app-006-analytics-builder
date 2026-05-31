"""Page 5 — Generate and download output files."""
import sys, os
_APP_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PMU_ROOT = os.path.dirname(os.path.dirname(_APP_DIR))
for _p in [_PMU_ROOT, _APP_DIR]:
    if _p not in sys.path: sys.path.insert(0, _p)

import streamlit as st
from engine import (
    init_state, reset_state,
    get_df, get_job, set_job,
    get_results, set_results,
    has_data, has_analyses, has_results,
    run_all, save_analysis, save_insights, register_outputs,
)
from shared import generate_id

st.set_page_config(page_title="Generate — Analytics Builder", page_icon="📥", layout="wide")
init_state()

with st.sidebar:
    st.markdown("## 📊 Analytics Builder")
    st.caption("APP-006 · OSEPA PMU Tool Suite")
    st.markdown("---")
    if has_results():
        res = get_results()
        n  = len(res.get("rankings", {})) + len(res.get("variances", {})) + len(res.get("trends", {}))
        st.success(f"**{n}** analyses ready")
    if st.button("🗑 Start Over", use_container_width=True): reset_state(); st.rerun()

st.markdown("# 📥 Generate Outputs")
st.caption("Step 5 of 5 — Run all analyses and download analysis.xlsx + insights.xlsx")
st.markdown("---")

if not has_data():
    st.warning("Please upload a file first.")
    st.stop()
if not has_analyses():
    st.warning("No analyses defined. Go back and define at least one Ranking, Variance, or Trend.")
    st.stop()

df  = get_df()
job = get_job()
project_code = job.project_code or "PMU"
artifact_id  = job.artifact_id or generate_id(project_code, "ANA")
job.artifact_id = artifact_id
set_job(job)

# Auto-run
if not has_results():
    with st.spinner("Running all analyses…"):
        set_results(run_all(df, job))

results = get_results()

# ── Summary metrics ───────────────────────────────────────────────────────────
m1, m2, m3, m4 = st.columns(4)
m1.metric("Rankings", len(job.rankings))
m2.metric("Variance Analyses", len(job.variances))
m3.metric("Trend Analyses", len(job.trends))
m4.metric("Artifact ID", artifact_id)

st.markdown("---")

# ── Preview by analysis type ──────────────────────────────────────────────────
if job.rankings:
    st.markdown("### Rankings")
    for rd in job.rankings:
        df_ = results.get("rankings", {}).get(rd.rank_id)
        if df_ is not None and not df_.empty:
            with st.expander(f"{rd.name}", expanded=True):
                st.dataframe(df_, use_container_width=True, hide_index=True)

if job.variances:
    st.markdown("### Variance Analyses")
    for vd in job.variances:
        df_ = results.get("variances", {}).get(vd.var_id)
        if df_ is not None and not df_.empty:
            with st.expander(f"{vd.name}", expanded=True):
                st.dataframe(df_, use_container_width=True, hide_index=True)

if job.trends:
    st.markdown("### Trend Analyses")
    for td in job.trends:
        tdata = results.get("trends", {}).get(td.trend_id, {})
        main_df = tdata.get("main")
        if main_df is not None and not main_df.empty:
            with st.expander(f"{td.name}", expanded=True):
                st.dataframe(main_df, use_container_width=True, hide_index=True)
                gm = tdata.get("growth_matrix")
                if gm is not None and not gm.empty:
                    st.caption("Period-on-Period Growth Matrix (%)")
                    st.dataframe(gm, use_container_width=True, hide_index=True)

st.markdown("---")

# ── Download buttons ──────────────────────────────────────────────────────────
b1, b2 = st.columns(2)

with b1:
    if st.button("📊 Generate analysis.xlsx", use_container_width=True, type="primary"):
        with st.spinner("Building analysis workbook…"):
            path, buf = save_analysis(results, job, artifact_id)
        st.download_button("⬇ Download analysis.xlsx", buf,
            file_name=os.path.basename(str(path)),
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True)

with b2:
    if st.button("💡 Generate insights.xlsx", use_container_width=True, type="primary"):
        with st.spinner("Building insights workbook…"):
            path, buf = save_insights(results, job, artifact_id)
        st.download_button("⬇ Download insights.xlsx", buf,
            file_name=os.path.basename(str(path)),
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True)

st.markdown("---")
if st.button("📦 Generate All Outputs", use_container_width=True):
    with st.spinner("Generating all outputs…"):
        ana_path, ana_buf = save_analysis(results, job, artifact_id)
        ins_path, ins_buf = save_insights(results, job, artifact_id)
        register_outputs(artifact_id, project_code, ana_path, ins_path)
    st.success(f"All outputs generated! Artifact ID: **{artifact_id}**")
    st.info(f"Saved to `PMU_Tools/outputs/APP-006_Analytics_Builder/`  |  Registry updated.")
    d1, d2 = st.columns(2)
    with d1:
        st.download_button("⬇ analysis.xlsx", ana_buf,
            file_name=os.path.basename(str(ana_path)),
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True, type="primary")
    with d2:
        st.download_button("⬇ insights.xlsx", ins_buf,
            file_name=os.path.basename(str(ins_path)),
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True, type="primary")
