"""Output generator for APP-006 Analytics Builder."""
import io
import os
import sys
import datetime

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

_APP_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PMU_ROOT = os.path.dirname(os.path.dirname(_APP_DIR))
for _p in [_PMU_ROOT, _APP_DIR]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

from shared import register
from .analytics_model import AnalyticsJob, RANK_MODES, VARIANCE_MODES

_OUT_DIR = os.path.join(_APP_DIR, "outputs")
os.makedirs(_OUT_DIR, exist_ok=True)

# â”€â”€ Styles â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
_HDR_FILL   = PatternFill("solid", fgColor="1F3864")
_HDR_FONT   = Font(color="FFFFFF", bold=True, size=10)
_TITLE_FONT = Font(size=13, bold=True, color="1F3864")
_LIGHT      = PatternFill("solid", fgColor="D9E1F2")
_BOLD       = Font(bold=True)

_GREEN  = PatternFill("solid", fgColor="C6EFCE")
_YELLOW = PatternFill("solid", fgColor="FFEB9C")
_ORANGE = PatternFill("solid", fgColor="FFCC99")
_RED    = PatternFill("solid", fgColor="FFC7CE")
_BLUE   = PatternFill("solid", fgColor="BDD7EE")

_STATUS_FILL = {
    "On Target": _GREEN, "Near Target": _YELLOW,
    "Below Target": _ORANGE, "Critical": _RED,
    "Improved": _GREEN, "Declined": _RED, "No Change": _BLUE,
    "Positive": _GREEN, "Negative": _RED, "Flat": _BLUE,
    "Significant Gain": _GREEN, "Significant Drop": _RED, "Stable": _BLUE,
    "Improving": _GREEN, "Declining": _RED,
    "High": _GREEN, "Medium": _YELLOW, "Low": _RED,
}


def _hdr(ws, row: int, labels: list, start_col: int = 1):
    for i, lbl in enumerate(labels):
        c = ws.cell(row=row, column=start_col + i, value=lbl)
        c.fill = _HDR_FILL
        c.font = _HDR_FONT
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def _auto_width(ws, min_w=10, max_w=42):
    for col in ws.columns:
        letter = get_column_letter(col[0].column)
        max_len = max((len(str(c.value or "")) for c in col), default=min_w)
        ws.column_dimensions[letter].width = min(max_w, max(min_w, max_len + 2))


def _write_df(ws, df: pd.DataFrame, start_row: int, status_col: str = "") -> int:
    """Write df to ws at start_row. Returns next available row number."""
    if df.empty:
        ws.cell(row=start_row, column=1, value="No data.").font = Font(italic=True, color="595959")
        return start_row + 2
    _hdr(ws, start_row, list(df.columns))
    ws.row_dimensions[start_row].height = 24
    for r_idx, (_, row) in enumerate(df.iterrows(), start=start_row + 1):
        status_val = str(row.get(status_col, "")) if status_col else ""
        sf = _STATUS_FILL.get(status_val)
        for c_idx, (col, val) in enumerate(row.items(), start=1):
            cell = ws.cell(row=r_idx, column=c_idx, value=val if pd.notna(val) else None)
            if sf:
                cell.fill = sf
            elif r_idx % 2 == 0:
                cell.fill = _LIGHT
            if c_idx == 1:
                cell.font = _BOLD
    return start_row + 1 + len(df)


# â”€â”€ analysis.xlsx â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def save_analysis(results: dict, job: AnalyticsJob, artifact_id: str) -> tuple:
    wb = Workbook()
    if "Sheet" in wb.sheetnames:
        del wb["Sheet"]

    # Overview
    ws0 = wb.create_sheet("Overview", 0)
    ws0["A1"].value = "Analytics Report"
    ws0["A1"].font = Font(size=16, bold=True, color="1F3864")
    ws0.cell(row=2, column=1,
             value=f"Artifact: {artifact_id}  |  "
             f"Generated: {datetime.datetime.now().strftime('%d %b %Y %H:%M')}").font = \
        Font(italic=True, color="595959")
    _hdr(ws0, 4, ["Type", "Name", "Entity Column", "Mode / Detail", "Rows"])
    r = 5
    for rd in job.rankings:
        ws0.cell(row=r, column=1, value="Ranking").font = _BOLD
        ws0.cell(row=r, column=2, value=rd.name)
        ws0.cell(row=r, column=3, value=rd.entity_col)
        ws0.cell(row=r, column=4, value=RANK_MODES.get(rd.rank_mode, rd.rank_mode))
        ws0.cell(row=r, column=5,
                 value=len(results.get("rankings", {}).get(rd.rank_id, pd.DataFrame())))
        r += 1
    for vd in job.variances:
        ws0.cell(row=r, column=1, value="Variance").font = _BOLD
        ws0.cell(row=r, column=2, value=vd.name)
        ws0.cell(row=r, column=3, value=vd.entity_col)
        ws0.cell(row=r, column=4, value=VARIANCE_MODES.get(vd.variance_mode, vd.variance_mode))
        ws0.cell(row=r, column=5,
                 value=len(results.get("variances", {}).get(vd.var_id, pd.DataFrame())))
        r += 1
    for td in job.trends:
        ws0.cell(row=r, column=1, value="Trend").font = _BOLD
        ws0.cell(row=r, column=2, value=td.name)
        ws0.cell(row=r, column=3, value=td.entity_col)
        ws0.cell(row=r, column=4, value=f"{len(td.period_cols)} periods: {', '.join(td.period_cols)}")
        ws0.cell(row=r, column=5,
                 value=len(results.get("trends", {}).get(td.trend_id, {}).get("main", pd.DataFrame())))
        r += 1
    _auto_width(ws0)

    # Ranking sheets
    for rd in job.rankings:
        df = results.get("rankings", {}).get(rd.rank_id, pd.DataFrame())
        ws = wb.create_sheet(f"Rank_{rd.name[:26]}"[:31])
        ws["A1"].value = f"Ranking â€” {rd.name}"
        ws["A1"].font = _TITLE_FONT
        ws.cell(row=2, column=1,
                value=f"Mode: {RANK_MODES.get(rd.rank_mode, rd.rank_mode)}").font = \
            Font(italic=True, color="595959")
        _write_df(ws, df, 4, status_col="Band")
        ws.freeze_panes = "A5"
        _auto_width(ws)

    # Variance sheets
    for vd in job.variances:
        df = results.get("variances", {}).get(vd.var_id, pd.DataFrame())
        ws = wb.create_sheet(f"Var_{vd.name[:27]}"[:31])
        ws["A1"].value = f"Variance â€” {vd.name}"
        ws["A1"].font = _TITLE_FONT
        ws.cell(row=2, column=1,
                value=f"Mode: {VARIANCE_MODES.get(vd.variance_mode, vd.variance_mode)}").font = \
            Font(italic=True, color="595959")
        sc = "Status" if vd.variance_mode in ("target_vs_achievement", "growth") else "Direction"
        _write_df(ws, df, 4, status_col=sc)
        ws.freeze_panes = "A5"
        _auto_width(ws)

    # Trend sheets (main table + growth matrix below)
    for td in job.trends:
        tdata = results.get("trends", {}).get(td.trend_id, {})
        main_df   = tdata.get("main", pd.DataFrame())
        growth_df = tdata.get("growth_matrix", pd.DataFrame())
        ws = wb.create_sheet(f"Trend_{td.name[:26]}"[:31])
        ws["A1"].value = f"Trend Analysis â€” {td.name}"
        ws["A1"].font = _TITLE_FONT
        ws.cell(row=2, column=1,
                value=f"Periods: {' | '.join(td.period_cols)}  |  "
                f"Threshold: {td.change_threshold_pct}%  |  "
                f"Interpretation: {td.value_interpretation.replace('_', ' ').title()}").font = \
            Font(italic=True, color="595959")
        next_r = _write_df(ws, main_df, 4, status_col="Alert")
        ws.freeze_panes = "A5"

        if not growth_df.empty:
            next_r += 1
            ws.cell(row=next_r, column=1,
                    value="Period-on-Period Growth Matrix (%)").font = \
                Font(bold=True, color="1F3864", size=11)
            _write_df(ws, growth_df, next_r + 1)

        _auto_width(ws)

    fname = f"{artifact_id}_analysis.xlsx"
    path  = os.path.join(_OUT_DIR, fname)
    buf   = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    with open(path, "wb") as f:
        f.write(buf.getvalue())
    buf.seek(0)
    return path, buf


# â”€â”€ insights.xlsx â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def save_insights(results: dict, job: AnalyticsJob, artifact_id: str) -> tuple:
    wb = Workbook()
    if "Sheet" in wb.sheetnames:
        del wb["Sheet"]

    _build_key_findings(wb, results, job, artifact_id)
    _build_top_performers(wb, results, job)
    _build_target_status(wb, results, job)
    _build_trend_alerts(wb, results, job)

    fname = f"{artifact_id}_insights.xlsx"
    path  = os.path.join(_OUT_DIR, fname)
    buf   = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    with open(path, "wb") as f:
        f.write(buf.getvalue())
    buf.seek(0)
    return path, buf


def _build_key_findings(wb, results, job, artifact_id):
    ws = wb.create_sheet("Key Findings", 0)
    ws["A1"].value = "Analytics Insights"
    ws["A1"].font = Font(size=16, bold=True, color="1F3864")
    ws.row_dimensions[1].height = 28
    ws.cell(row=2, column=1,
            value=f"Artifact: {artifact_id}  |  "
            f"Generated: {datetime.datetime.now().strftime('%d %b %Y %H:%M')}").font = \
        Font(italic=True, color="595959")
    ws.column_dimensions["A"].width = 38
    ws.column_dimensions["B"].width = 30

    r = 4
    if job.rankings:
        ws.cell(row=r, column=1, value="RANKINGS").fill = _HDR_FILL
        ws.cell(row=r, column=1).font = _HDR_FONT
        r += 1
        for rd in job.rankings:
            df = results.get("rankings", {}).get(rd.rank_id, pd.DataFrame())
            if df.empty:
                continue
            ws.cell(row=r, column=1, value=rd.name).font = _BOLD
            r += 1
            ec = rd.entity_col if rd.entity_col in df.columns else df.columns[1]
            if len(df) >= 1:
                top = df.iloc[0]
                ws.cell(row=r, column=1, value="  Top performer:")
                ws.cell(row=r, column=2, value=str(top.get(ec, "â€”"))).fill = _GREEN
                r += 1
            if len(df) >= 3:
                bot = df.iloc[-1]
                ws.cell(row=r, column=1, value="  Needs attention:")
                ws.cell(row=r, column=2, value=str(bot.get(ec, "â€”"))).fill = _RED
                r += 1
        r += 1

    if job.variances:
        ws.cell(row=r, column=1, value="VARIANCES").fill = _HDR_FILL
        ws.cell(row=r, column=1).font = _HDR_FONT
        r += 1
        for vd in job.variances:
            df = results.get("variances", {}).get(vd.var_id, pd.DataFrame())
            if df.empty:
                continue
            ws.cell(row=r, column=1, value=vd.name).font = _BOLD
            r += 1
            if "Status" in df.columns:
                for s in ["On Target", "Near Target", "Below Target", "Critical"]:
                    cnt = int((df["Status"] == s).sum())
                    if cnt > 0:
                        ws.cell(row=r, column=1, value=f"  {s}:")
                        c2 = ws.cell(row=r, column=2, value=cnt)
                        c2.fill = _STATUS_FILL.get(s, _LIGHT)
                        r += 1
                crit = df[df["Status"] == "Critical"]
                if not crit.empty:
                    ec = vd.entity_col if vd.entity_col in crit.columns else crit.columns[1]
                    names = ", ".join(str(v) for v in crit[ec].tolist()[:5])
                    ws.cell(row=r, column=1, value="  Critical entities:")
                    ws.cell(row=r, column=2, value=names).fill = _RED
                    r += 1
            elif "Direction" in df.columns:
                for s in ["Improved", "No Change", "Declined"]:
                    cnt = int((df["Direction"] == s).sum())
                    if cnt > 0:
                        ws.cell(row=r, column=1, value=f"  {s}:")
                        ws.cell(row=r, column=2, value=cnt).fill = _STATUS_FILL.get(s, _LIGHT)
                        r += 1
        r += 1

    if job.trends:
        ws.cell(row=r, column=1, value="TRENDS").fill = _HDR_FILL
        ws.cell(row=r, column=1).font = _HDR_FONT
        r += 1
        for td in job.trends:
            tdata = results.get("trends", {}).get(td.trend_id, {})
            df = tdata.get("main", pd.DataFrame())
            if df.empty:
                continue
            ws.cell(row=r, column=1, value=td.name).font = _BOLD
            r += 1
            if "Alert" in df.columns:
                for alert in ["Significant Gain", "Significant Drop"]:
                    subset = df[df["Alert"] == alert]
                    if not subset.empty:
                        vals = ", ".join(str(v) for v in subset[td.entity_col].tolist()[:5])
                        ws.cell(row=r, column=1, value=f"  {alert}:")
                        ws.cell(row=r, column=2, value=vals).fill = _STATUS_FILL.get(alert, _LIGHT)
                        r += 1


def _build_top_performers(wb, results, job):
    ws = wb.create_sheet("Top & Bottom Performers")
    ws["A1"].value = "Top & Bottom Performers"
    ws["A1"].font = _TITLE_FONT
    r = 3
    for rd in job.rankings:
        df = results.get("rankings", {}).get(rd.rank_id, pd.DataFrame())
        if df.empty:
            continue
        ws.cell(row=r, column=1, value=rd.name).font = Font(bold=True, color="1F3864", size=11)
        r += 1

        if rd.rank_mode in ("simple", "weighted"):
            ws.cell(row=r, column=1, value="Top 3").fill = PatternFill("solid", fgColor="375623")
            ws.cell(row=r, column=1).font = Font(color="FFFFFF", bold=True)
            r += 1
            r = _write_df(ws, df.head(3), r, status_col="Band")
            r += 1
            if len(df) >= 6:
                ws.cell(row=r, column=1, value="Bottom 3").fill = PatternFill("solid", fgColor="C00000")
                ws.cell(row=r, column=1).font = Font(color="FFFFFF", bold=True)
                r += 1
                r = _write_df(ws, df.tail(3), r, status_col="Band")
                r += 1
        elif rd.rank_mode == "top_n":
            ws.cell(row=r, column=1, value=f"Top {rd.top_n}").fill = PatternFill("solid", fgColor="375623")
            ws.cell(row=r, column=1).font = Font(color="FFFFFF", bold=True)
            r += 1
            r = _write_df(ws, df, r, status_col="Band")
            r += 1
        elif rd.rank_mode == "bottom_n":
            ws.cell(row=r, column=1, value=f"Bottom {rd.top_n} â€” Needs Attention").fill = \
                PatternFill("solid", fgColor="C00000")
            ws.cell(row=r, column=1).font = Font(color="FFFFFF", bold=True)
            r += 1
            r = _write_df(ws, df, r, status_col="Band")
            r += 1
        r += 1
    _auto_width(ws)


def _build_target_status(wb, results, job):
    ws = wb.create_sheet("Target Status")
    ws["A1"].value = "Target vs Achievement Status Summary"
    ws["A1"].font = _TITLE_FONT
    r = 3
    for vd in job.variances:
        df = results.get("variances", {}).get(vd.var_id, pd.DataFrame())
        if df.empty or "Status" not in df.columns:
            continue
        ws.cell(row=r, column=1, value=vd.name).font = Font(bold=True, color="1F3864", size=11)
        r += 1
        _hdr(ws, r, ["Status", "Count", "% of Total"])
        r += 1
        total = len(df)
        for status in ["On Target", "Near Target", "Below Target", "Critical"]:
            cnt = int((df["Status"] == status).sum())
            if cnt > 0:
                pct = round(cnt / total * 100, 1) if total > 0 else 0
                sf = _STATUS_FILL.get(status, _LIGHT)
                ws.cell(row=r, column=1, value=status).fill = sf
                ws.cell(row=r, column=2, value=cnt).fill = sf
                ws.cell(row=r, column=3, value=pct).fill = sf
                r += 1
        # List critical entities
        crit = df[df["Status"] == "Critical"]
        if not crit.empty:
            ec = vd.entity_col if vd.entity_col in crit.columns else crit.columns[1]
            for _, row_ in crit.iterrows():
                ws.cell(row=r, column=1, value=f"  {row_.get(ec, 'â€”')}").fill = _RED
                ws.cell(row=r, column=2, value=round(float(row_.get("Achievement %", 0)), 1)).fill = _RED
                ws.cell(row=r, column=3, value="Critical").fill = _RED
                r += 1
        r += 2
    _auto_width(ws)


def _build_trend_alerts(wb, results, job):
    ws = wb.create_sheet("Trend Alerts")
    ws["A1"].value = "Trend Change Alerts"
    ws["A1"].font = _TITLE_FONT
    r = 3
    for td in job.trends:
        tdata = results.get("trends", {}).get(td.trend_id, {})
        df = tdata.get("main", pd.DataFrame())
        if df.empty:
            continue
        ws.cell(row=r, column=1, value=td.name).font = Font(bold=True, color="1F3864", size=11)
        r += 1
        if "Alert" not in df.columns:
            ws.cell(row=r, column=1, value="  Insufficient periods for alert detection.").font = \
                Font(italic=True, color="595959")
            r += 2
            continue
        alert_df = df[df["Alert"].isin(["Significant Gain", "Significant Drop"])].copy()
        if alert_df.empty:
            ws.cell(row=r, column=1, value="  No significant changes detected.").font = \
                Font(italic=True, color="595959")
            r += 2
            continue
        cols = [c for c in [td.entity_col, "Overall Change", "Overall Change %", "Alert"]
                if c in alert_df.columns]
        r = _write_df(ws, alert_df[cols], r, status_col="Alert")
        r += 2
    _auto_width(ws)


# â”€â”€ Registry â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

def register_outputs(artifact_id, project_code, analysis_path, insights_path):
    for path, rtype in [(analysis_path, "Analysis"), (insights_path, "Insights")]:
        register(
            artifact_id=artifact_id,
            app_id="APP-006",
            project=project_code,
            report_type=rtype,
            output_file=str(path),
            status="Generated",
        )

