from __future__ import annotations

import math
import streamlit as st

from .kpi_card import render_kpi_card


def render_kpi_grid(metrics: list[dict]):
    if not metrics:
        return

    total = len(metrics)
    cols_per_row = 4 if total >= 4 else total
    rows = math.ceil(total / cols_per_row)

    for row_idx in range(rows):
        row_metrics = metrics[row_idx * cols_per_row : (row_idx + 1) * cols_per_row]
        cols = st.columns(len(row_metrics), gap="medium")
        for col, metric in zip(cols, row_metrics):
            with col:
                render_kpi_card(
                    metric.get("title", ""),
                    metric.get("value", ""),
                    metric.get("subtitle", ""),
                    metric.get("trend"),
                    metric.get("icon"),
                )
