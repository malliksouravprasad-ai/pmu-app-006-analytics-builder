"""Orchestrates all analytics runs for APP-006."""
from typing import Any, Dict
import pandas as pd

from .analytics_model import AnalyticsJob
from .ranker import rank_entities
from .variance import calc_variance
from .trend import analyze_trend


def run_all(df: pd.DataFrame, job: AnalyticsJob) -> Dict[str, Any]:
    """Run all rankings, variances, and trends. Returns nested dict."""
    results: Dict[str, Any] = {"rankings": {}, "variances": {}, "trends": {}}

    for r in job.rankings:
        if r.enabled:
            results["rankings"][r.rank_id] = rank_entities(df, r)

    for v in job.variances:
        if v.enabled:
            results["variances"][v.var_id] = calc_variance(df, v)

    for t in job.trends:
        if t.enabled:
            results["trends"][t.trend_id] = analyze_trend(df, t)

    return results
