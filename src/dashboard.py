"""Streamlit dashboard — displays the running event log + benchmark table.

Run:
    streamlit run src/dashboard.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.config import BENCHMARK_CSV, BIAS_CSV, EVENT_LOG

st.set_page_config(page_title="Smart Doorbell — Dashboard", layout="wide")
st.title("Smart Doorbell — Local Event Dashboard")
st.caption("All inference is on-device. Nothing on this page ever leaves your machine.")

col_a, col_b = st.columns([2, 1])

with col_a:
    st.subheader("Live event log")
    if EVENT_LOG.exists():
        events = pd.read_csv(EVENT_LOG)
        st.metric("Total events", len(events))
        by_class = events["class"].value_counts().rename_axis("class").reset_index(name="count")
        st.bar_chart(by_class, x="class", y="count")
        st.dataframe(events.tail(50), use_container_width=True)
    else:
        st.info("No events yet. Run `python src/detect_live.py` and trigger a few detections.")

with col_b:
    st.subheader("Model comparison")
    if BENCHMARK_CSV.exists():
        st.dataframe(pd.read_csv(BENCHMARK_CSV).round(3), use_container_width=True)
    else:
        st.info("Run `python src/benchmark.py` first.")

    st.subheader("Bias / robustness")
    if BIAS_CSV.exists():
        st.dataframe(pd.read_csv(BIAS_CSV).round(3), use_container_width=True)
    else:
        st.info("Run `python src/evaluate_bias.py` first.")

st.divider()
st.caption("Refresh the page to reload the CSVs.")
