"""Data loading, cleaning, and feature engineering for the healthcare app."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple

import numpy as np
import pandas as pd


DEFAULT_COLUMNS = [
    "id",
    "age",
    "gender",
    "height",
    "weight",
    "ap_hi",
    "ap_lo",
    "cholesterol",
    "gluc",
    "smoke",
    "alco",
    "active",
    "cardio",
]


@dataclass
class PreprocessSummary:
    rows_before: int
    rows_after: int
    rows_removed: int
    age_converted_from_days: bool
    columns_used: list[str]


def load_cardio_data(source) -> pd.DataFrame:
    """Load the cardio dataset from a file path or upload object.

    The public dataset is often semicolon-delimited, so this function tries that
    first and falls back to comma-delimited parsing if needed.
    """

    if source is None:
        raise ValueError("No dataset source was provided.")

    if hasattr(source, "seek"):
        source.seek(0)

    last_error = None
    for separator in [";", ","]:
        try:
            df = pd.read_csv(source, sep=separator)
            if df.shape[1] > 1:
                return df
        except Exception as exc:  # pragma: no cover - fallback path
            last_error = exc
        finally:
            if hasattr(source, "seek"):
                source.seek(0)

    raise ValueError(f"Could not read the dataset. Last error: {last_error}")


def _ensure_numeric(df: pd.DataFrame) -> pd.DataFrame:
    numeric_df = df.copy()
    for column in numeric_df.columns:
        if column in {"gender", "cholesterol", "gluc", "smoke", "alco", "active", "cardio"}:
            numeric_df[column] = pd.to_numeric(numeric_df[column], errors="coerce").astype("Int64")
        elif column not in {"id"}:
            numeric_df[column] = pd.to_numeric(numeric_df[column], errors="coerce")
    return numeric_df


def add_health_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create human-friendly features used by the ML models."""

    data = df.copy()

    if "age" in data.columns:
        age_median = pd.to_numeric(data["age"], errors="coerce").median()
        if pd.notna(age_median) and age_median > 250:
            data["age_years"] = pd.to_numeric(data["age"], errors="coerce") / 365.25
        else:
            data["age_years"] = pd.to_numeric(data["age"], errors="coerce")
        data.drop(columns=["age"], inplace=True)

    if {"height", "weight"}.issubset(data.columns):
        height_m = pd.to_numeric(data["height"], errors="coerce") / 100.0
        weight_kg = pd.to_numeric(data["weight"], errors="coerce")
        bmi = weight_kg / (height_m ** 2)
        data["bmi"] = bmi.replace([np.inf, -np.inf], np.nan)

    if {"ap_hi", "ap_lo"}.issubset(data.columns):
        data["pulse_pressure"] = pd.to_numeric(data["ap_hi"], errors="coerce") - pd.to_numeric(
            data["ap_lo"], errors="coerce"
        )

    return data


def remove_unrealistic_outliers(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Remove rows with impossible or highly unrealistic values."""

    data = df.copy()
    before = len(data)

    required_columns = [
        "age_years",
        "gender",
        "height",
        "weight",
        "ap_hi",
        "ap_lo",
        "cholesterol",
        "gluc",
        "smoke",
        "alco",
        "active",
        "cardio",
    ]
    existing_required = [column for column in required_columns if column in data.columns]
    data = data.dropna(subset=existing_required)

    numeric_filters = pd.Series(True, index=data.index)
    if "age_years" in data.columns:
        numeric_filters &= data["age_years"].between(18, 100)
    if "height" in data.columns:
        numeric_filters &= data["height"].between(120, 220)
    if "weight" in data.columns:
        numeric_filters &= data["weight"].between(35, 250)
    if "bmi" in data.columns:
        numeric_filters &= data["bmi"].between(12, 70)
    if "ap_hi" in data.columns:
        numeric_filters &= data["ap_hi"].between(70, 250)
    if "ap_lo" in data.columns:
        numeric_filters &= data["ap_lo"].between(40, 150)
    if {"ap_hi", "ap_lo"}.issubset(data.columns):
        numeric_filters &= data["ap_hi"] > data["ap_lo"]
    if "cholesterol" in data.columns:
        numeric_filters &= data["cholesterol"].isin([1, 2, 3])
    if "gluc" in data.columns:
        numeric_filters &= data["gluc"].isin([1, 2, 3])
    for column in ["gender", "smoke", "alco", "active", "cardio"]:
        if column in data.columns:
            numeric_filters &= data[column].isin([0, 1, 2]) if column == "gender" else data[column].isin([0, 1])

    data = data.loc[numeric_filters].copy()
    after = len(data)

    summary = {
        "rows_before": before,
        "rows_after": after,
        "rows_removed": before - after,
    }
    return data, summary


def preprocess_cardio_data(raw_df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, object]]:
    """Clean the cardio dataset and prepare the model-ready features."""

    data = raw_df.copy()
    data = data.drop(columns=["id"], errors="ignore")
    data = _ensure_numeric(data)
    data = add_health_features(data)

    rows_before = len(data)
    data, removal_summary = remove_unrealistic_outliers(data)

    # Use simple median imputation for any remaining numeric missing values.
    numeric_columns = data.select_dtypes(include=[np.number]).columns
    for column in numeric_columns:
        data[column] = data[column].fillna(data[column].median())

    # Convert Int64 columns back to plain integers where possible.
    for column in ["gender", "cholesterol", "gluc", "smoke", "alco", "active", "cardio"]:
        if column in data.columns:
            data[column] = data[column].astype(int)

    feature_columns = [
        column
        for column in [
            "age_years",
            "gender",
            "height",
            "weight",
            "ap_hi",
            "ap_lo",
            "cholesterol",
            "gluc",
            "smoke",
            "alco",
            "active",
            "bmi",
            "pulse_pressure",
        ]
        if column in data.columns
    ]

    summary = {
        "rows_before": rows_before,
        "rows_after": len(data),
        "rows_removed": removal_summary["rows_removed"],
        "age_converted_from_days": bool(raw_df["age"].median() > 250) if "age" in raw_df.columns else False,
        "columns_used": feature_columns,
    }
    return data, summary


def build_single_patient_frame(patient_data: Dict[str, float]) -> pd.DataFrame:
    """Build a one-row dataframe that matches the training features."""

    frame = pd.DataFrame([patient_data])
    frame = _ensure_numeric(frame)
    frame = add_health_features(frame)
    frame = frame.drop(columns=["cardio"], errors="ignore")
    return frame


def get_default_feature_columns(df: pd.DataFrame) -> list[str]:
    """Return the feature columns used for clustering and prediction."""

    preferred_columns = [
        "age_years",
        "gender",
        "height",
        "weight",
        "ap_hi",
        "ap_lo",
        "cholesterol",
        "gluc",
        "smoke",
        "alco",
        "active",
        "bmi",
        "pulse_pressure",
    ]
    return [column for column in preferred_columns if column in df.columns]
