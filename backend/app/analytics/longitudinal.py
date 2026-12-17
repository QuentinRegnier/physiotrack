"""Longitudinal time-series analysis, period aggregation, date comparison, and composition deltas.

Uses Pandas/NumPy strictly for structured aggregation and observational trend summaries.
Always preserves raw observations alongside optional smoothing.
Explicitly distinguishes observational longitudinal associations from causal intervention effects.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

import numpy as np
import pandas as pd


PERIOD_FREQ_MAP = {
    "daily": "D",
    "weekly": "W",
    "monthly": "ME",
    "quarterly": "QE",
    "yearly": "YE",
}


def build_longitudinal_series(
    records: list[dict[str, Any]],
    *,
    date_field: str = "observed_at",
    value_field: str = "value",
    granularity: str = "daily",
    smoothing_window: int | None = None,
) -> dict[str, Any]:
    """Return raw dated series, period-aggregated series, optional rolling average, and summary stats."""
    valid = [r for r in records if r.get(value_field) is not None and r.get(date_field) is not None]
    if not valid:
        return {
            "count": 0,
            "raw": [],
            "aggregated": [],
            "summary": None,
            "scientific_note": "No dated observations available for longitudinal analysis.",
        }

    valid_sorted = sorted(valid, key=lambda x: x[date_field])
    raw_points = [
        {
            "date": (r[date_field].isoformat() if isinstance(r[date_field], datetime) else str(r[date_field])),
            "value": round(float(r[value_field]), 4),
            "unit": r.get("unit"),
            "source_category": r.get("source_category"),
            "method": r.get("method"),
        }
        for r in valid_sorted
    ]

    df = pd.DataFrame(
        {
            "ts": pd.to_datetime([r[date_field] for r in valid_sorted], utc=True),
            "val": [float(r[value_field]) for r in valid_sorted],
        }
    ).set_index("ts")

    freq = PERIOD_FREQ_MAP.get(granularity, "D")
    if granularity == "daily" and len(df) <= 1:
        agg_df = df.rename(columns={"val": "mean"})
        agg_df["min"] = agg_df["mean"]
        agg_df["max"] = agg_df["mean"]
        agg_df["count"] = 1
    else:
        agg_df = df["val"].resample(freq).agg(["mean", "min", "max", "count"]).dropna(subset=["mean"])

    if smoothing_window and smoothing_window >= 2 and len(agg_df) >= smoothing_window:
        agg_df["smoothed"] = agg_df["mean"].rolling(window=smoothing_window, min_periods=2).mean()
    else:
        agg_df["smoothed"] = np.nan

    aggregated_points = []
    for idx, row in agg_df.iterrows():
        aggregated_points.append(
            {
                "date": idx.isoformat(),
                "mean": round(float(row["mean"]), 3),
                "min": round(float(row["min"]), 3),
                "max": round(float(row["max"]), 3),
                "count": int(row["count"]),
                "smoothed": None if pd.isna(row["smoothed"]) else round(float(row["smoothed"]), 3),
            }
        )

    first_val = float(df["val"].iloc[0])
    last_val = float(df["val"].iloc[-1])
    delta = last_val - first_val
    pct_change = (delta / first_val * 100.0) if first_val != 0 else None
    span_days = (df.index[-1] - df.index[0]).total_seconds() / 86400.0

    slope_per_30d: float | None = None
    if len(df) >= 3 and span_days >= 7:
        x_days = np.array([(t - df.index[0]).total_seconds() / 86400.0 for t in df.index], dtype=float)
        y_vals = df["val"].to_numpy(dtype=float)
        if np.std(x_days) > 0:
            slope_day = float(np.polyfit(x_days, y_vals, 1)[0])
            slope_per_30d = round(slope_day * 30.0, 3)

    return {
        "count": len(raw_points),
        "raw": raw_points,
        "aggregated": aggregated_points,
        "summary": {
            "first_date": df.index[0].isoformat(),
            "last_date": df.index[-1].isoformat(),
            "span_days": round(span_days, 1),
            "first_value": round(first_val, 3),
            "last_value": round(last_val, 3),
            "delta": round(delta, 3),
            "percent_change": None if pct_change is None else round(pct_change, 2),
            "min_value": round(float(df["val"].min()), 3),
            "max_value": round(float(df["val"].max()), 3),
            "mean_value": round(float(df["val"].mean()), 3),
            "std_dev": round(float(df["val"].std(ddof=0)), 3) if len(df) > 1 else 0.0,
            "observational_slope_per_30_days": slope_per_30d,
        },
        "scientific_note": (
            "Short-term fluctuations (e.g., hydration, glycogen, measurement timing) should not be confused with long-term trends. "
            "Linear slope summarizes observational history only and does not imply a causal intervention model."
        ),
    }


def compute_body_composition_deltas(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Track longitudinal ΔFM, ΔFFM, Δlean_mass, ΔSMM, Δvisceral_fat with method-compatibility guard."""
    if len(records) < 2:
        return {
            "comparable": False,
            "message": "At least two dated body-composition observations are required to compute deltas.",
            "deltas": {},
        }

    ordered = sorted(records, key=lambda x: x["measured_at"])
    first, last = ordered[0], ordered[-1]
    same_method = first.get("method_type") == last.get("method_type")
    metrics = [
        ("total_body_mass_kg", "kg"),
        ("body_fat_percentage", "%"),
        ("fat_mass_kg", "kg"),
        ("fat_free_mass_kg", "kg"),
        ("lean_mass_kg", "kg"),
        ("skeletal_muscle_mass_kg", "kg"),
        ("visceral_adipose_estimate", first.get("visceral_adipose_unit") or "index"),
    ]
    deltas: dict[str, Any] = {}
    for field, unit in metrics:
        v0, v1 = first.get(field), last.get(field)
        if v0 is not None and v1 is not None:
            d = float(v1) - float(v0)
            pct = (d / float(v0) * 100.0) if float(v0) != 0 else None
            deltas[field] = {
                "from_value": round(float(v0), 2),
                "to_value": round(float(v1), 2),
                "delta": round(d, 2),
                "percent_change": None if pct is None else round(pct, 2),
                "unit": unit,
            }

    uncertainty_note = (
        "Methods match across baseline and follow-up; BIA hydration variance still applies (~1–2% BF)."
        if same_method
        else f"WARNING: Baseline method ('{first.get('method_type')}') differs from follow-up ('{last.get('method_type')}'). Cross-method deltas have high systematic uncertainty."
    )
    return {
        "comparable": same_method,
        "from_date": first["measured_at"].isoformat() if isinstance(first["measured_at"], datetime) else str(first["measured_at"]),
        "to_date": last["measured_at"].isoformat() if isinstance(last["measured_at"], datetime) else str(last["measured_at"]),
        "from_method": first.get("method_type"),
        "to_method": last.get("method_type"),
        "deltas": deltas,
        "uncertainty_note": uncertainty_note,
    }
