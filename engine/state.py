"""Session state management for APP-006 Analytics Builder."""
from dataclasses import dataclass, field
from typing import Any, Dict, Optional
import pandas as pd
import streamlit as st

from .analytics_model import AnalyticsJob, RankDef, VarianceDef, TrendDef

_KEY = "analytics_state"


@dataclass
class _State:
    df: Optional[pd.DataFrame] = None
    job: AnalyticsJob = field(default_factory=AnalyticsJob)
    results: Dict[str, Any] = field(default_factory=dict)


def init_state():
    if _KEY not in st.session_state:
        st.session_state[_KEY] = _State()


def reset_state():
    st.session_state[_KEY] = _State()


def _s() -> _State:
    return st.session_state[_KEY]


def get_df() -> Optional[pd.DataFrame]:        return _s().df
def set_df(df: pd.DataFrame):                  _s().df = df
def get_job() -> AnalyticsJob:                 return _s().job
def set_job(job: AnalyticsJob):                _s().job = job
def get_results() -> Dict[str, Any]:           return _s().results
def set_results(r: Dict[str, Any]):            _s().results = r

def has_data() -> bool:
    return _s().df is not None and not _s().df.empty

def has_analyses() -> bool:
    j = _s().job
    return bool(j.rankings or j.variances or j.trends)

def has_results() -> bool:
    return bool(_s().results)


def add_ranking(r: RankDef):
    _s().job.rankings.append(r)
    _s().results = {}

def remove_ranking(rank_id: str):
    _s().job.rankings = [r for r in _s().job.rankings if r.rank_id != rank_id]
    _s().results = {}

def add_variance(v: VarianceDef):
    _s().job.variances.append(v)
    _s().results = {}

def remove_variance(var_id: str):
    _s().job.variances = [v for v in _s().job.variances if v.var_id != var_id]
    _s().results = {}

def add_trend(t: TrendDef):
    _s().job.trends.append(t)
    _s().results = {}

def remove_trend(trend_id: str):
    _s().job.trends = [t for t in _s().job.trends if t.trend_id != trend_id]
    _s().results = {}
