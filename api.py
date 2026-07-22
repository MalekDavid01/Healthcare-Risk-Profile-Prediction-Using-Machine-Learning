"""FastAPI backend for healthcare analytics application."""

from pathlib import Path
from typing import Dict, List

import pandas as pd
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from clustering import HealthRiskClusterer
from data_processing import (
    build_single_patient_frame,
    get_default_feature_columns,
    load_cardio_data,
    preprocess_cardio_data,
)
from prediction import ClusterPredictor

app = FastAPI(title="Healthcare Analytics API", version="1.0.0")

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state for models and data
_state = {
    "cleaned_df": None,
    "raw_df": None,
    "feature_columns": None,
    "clusterer": None,
    "predictor": None,
    "preprocess_summary": None,
    "cluster_summaries": None,
}


class PatientData(BaseModel):
    age_years: float
    gender: int
    height: float
    weight: float
    ap_hi: float
    ap_lo: float
    cholesterol: int
    gluc: int
    smoke: int
    alco: int
    active: int


class ClusteringRequest(BaseModel):
    n_clusters: int


class KSelectionResponse(BaseModel):
    k: int
    inertia: float
    silhouette: float


def ensure_data_loaded():
    """Load and preprocess data if not already loaded."""
    if _state["cleaned_df"] is None:
        try:
            data_path = Path(__file__).with_name("cardio_train.csv")
            raw_df = load_cardio_data(data_path)
            cleaned_df, summary = preprocess_cardio_data(raw_df)
            feature_columns = get_default_feature_columns(cleaned_df)

            _state["raw_df"] = raw_df
            _state["cleaned_df"] = cleaned_df
            _state["feature_columns"] = feature_columns
            _state["preprocess_summary"] = summary
        except Exception as exc:
            raise HTTPException(status_code=500, detail=f"Failed to load data: {str(exc)}")


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.get("/dataset/info")
async def get_dataset_info():
    ensure_data_loaded()
    return {
        "raw_rows": len(_state["raw_df"]),
        "cleaned_rows": len(_state["cleaned_df"]),
        "rows_removed": _state["preprocess_summary"]["rows_removed"],
        "age_converted_from_days": _state["preprocess_summary"]["age_converted_from_days"],
        "features_used": _state["feature_columns"],
    }


@app.get("/dataset/preview")
async def get_dataset_preview(limit: int = 10):
    ensure_data_loaded()
    return {
        "raw_data": _state["raw_df"].head(limit).to_dict(orient="records"),
        "cleaned_data": _state["cleaned_df"].head(limit).to_dict(orient="records"),
    }


@app.get("/dataset/statistics")
async def get_dataset_statistics():
    ensure_data_loaded()
    stats = _state["cleaned_df"].describe(include="all").to_dict()
    cardio_counts = _state["cleaned_df"]["cardio"].value_counts().to_dict()
    return {
        "statistics": stats,
        "cardio_distribution": cardio_counts,
    }


@app.get("/clustering/k-selection")
async def get_k_selection(max_k: int = 10):
    ensure_data_loaded()
    if _state["cleaned_df"] is None or _state["feature_columns"] is None:
        raise HTTPException(status_code=400, detail="Data not loaded")

    clusterer = HealthRiskClusterer()
    results_df = clusterer.evaluate_k_range(_state["cleaned_df"], _state["feature_columns"], max_k=max_k)

    return {
        "results": [
            {
                "k": int(row["k"]),
                "inertia": float(row["inertia"]),
                "silhouette": float(row["silhouette"]),
            }
            for _, row in results_df.iterrows()
        ]
    }


@app.post("/clustering/perform")
async def perform_clustering(request: ClusteringRequest):
    ensure_data_loaded()
    if _state["cleaned_df"] is None or _state["feature_columns"] is None:
        raise HTTPException(status_code=400, detail="Data not loaded")

    try:
        clusterer = HealthRiskClusterer()
        clustered_df = clusterer.fit(_state["cleaned_df"], _state["feature_columns"], request.n_clusters)

        predictor = ClusterPredictor()
        prediction_summary = predictor.train(clustered_df, _state["feature_columns"])

        cluster_summaries = clusterer.summarize_clusters(clustered_df)
        pca_data = clusterer.get_cluster_visualization_data()

        _state["clusterer"] = clusterer
        _state["predictor"] = predictor
        _state["cluster_summaries"] = cluster_summaries

        return {
            "n_clusters": request.n_clusters,
            "train_accuracy": prediction_summary["train_accuracy"],
            "test_accuracy": prediction_summary["test_accuracy"],
            "cluster_sizes": clustered_df["cluster"].value_counts().sort_index().to_dict(),
            "pca_points": [
                {"pca_1": float(row["pca_1"]), "pca_2": float(row["pca_2"]), "cluster": int(row["cluster"])}
                for _, row in pca_data.iterrows()
            ],
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Clustering failed: {str(exc)}")


@app.get("/clusters/summaries")
async def get_cluster_summaries():
    if _state["cluster_summaries"] is None:
        raise HTTPException(status_code=400, detail="Clustering not performed yet")

    summaries = {}
    for cluster_id, info in _state["cluster_summaries"].items():
        summaries[str(cluster_id)] = {
            "summary_text": info["summary_text"],
            "size": info["size"],
            "cardio_rate": float(info["cardio_rate"]) if not pd.isna(info["cardio_rate"]) else None,
            "medians": info["medians"],
        }
    return summaries


@app.post("/predict/patient")
async def predict_patient(patient: PatientData):
    if _state["clusterer"] is None or _state["predictor"] is None:
        raise HTTPException(status_code=400, detail="Clustering not performed yet")

    try:
        patient_dict = patient.dict()
        patient_frame = build_single_patient_frame(patient_dict)
        patient_frame = patient_frame.reindex(columns=_state["feature_columns"])
        patient_frame = patient_frame.fillna(patient_frame.median(numeric_only=True))

        similarity_cluster, similarity_scores = _state["clusterer"].predict_cluster(patient_frame)
        classifier_cluster, confidence = _state["predictor"].predict(patient_frame)

        return {
            "similarity_cluster": int(similarity_cluster),
            "classifier_cluster": int(classifier_cluster),
            "classifier_confidence": float(confidence),
            "similarity_scores": [
                {
                    "cluster": int(row["cluster"]),
                    "distance": float(row["distance_to_centroid"]),
                    "confidence": float(row["confidence_score"]),
                }
                for _, row in similarity_scores.iterrows()
            ],
            "cluster_summary": _state["cluster_summaries"][similarity_cluster]["summary_text"]
            if similarity_cluster in _state["cluster_summaries"]
            else "No summary available",
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(exc)}")


@app.get("/about")
async def get_about():
    return {
        "title": "Healthcare Data Analytics Application",
        "description": "Educational dashboard for exploring cardiovascular risk patterns, clustering patients, and estimating the closest risk profile for a new record.",
        "disclaimer": "This application is for educational data analysis only. It does not provide medical advice, diagnosis, or treatment recommendations.",
        "features": [
            "Dataset loading and preprocessing",
            "Exploratory data analysis",
            "K-Means clustering for risk profiling",
            "PCA visualization",
            "Supervised classification",
            "Centroid-based similarity scoring",
        ],
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
