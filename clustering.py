"""Clustering utilities for the healthcare risk profile application."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler


@dataclass
class ClusterResult:
    k: int
    inertia: float
    silhouette: float


class HealthRiskClusterer:
    """K-Means clustering with scaling, PCA, and readable summaries."""

    def __init__(self, random_state: int = 42):
        self.random_state = random_state
        self.scaler = StandardScaler()
        self.kmeans = None
        self.pca = None
        self.feature_columns: list[str] = []
        self.scaled_features = None
        self.pca_features = None
        self.cluster_labels = None

    def fit(self, df: pd.DataFrame, feature_columns: list[str], n_clusters: int) -> pd.DataFrame:
        """Fit scaler, PCA, and K-Means on the selected features."""

        self.feature_columns = feature_columns
        features = df[feature_columns].copy()
        self.scaled_features = self.scaler.fit_transform(features)

        self.pca = PCA(n_components=2, random_state=self.random_state)
        self.pca_features = self.pca.fit_transform(self.scaled_features)

        self.kmeans = KMeans(n_clusters=n_clusters, random_state=self.random_state, n_init=10)
        self.cluster_labels = self.kmeans.fit_predict(self.scaled_features)

        clustered_df = df.copy()
        clustered_df["cluster"] = self.cluster_labels
        return clustered_df

    def evaluate_k_range(self, df: pd.DataFrame, feature_columns: list[str], max_k: int = 10) -> pd.DataFrame:
        """Compute inertia and silhouette scores for a range of cluster counts."""

        features = df[feature_columns].copy()
        scaled_features = self.scaler.fit_transform(features)

        results: list[ClusterResult] = []
        for k in range(2, max_k + 1):
            model = KMeans(n_clusters=k, random_state=self.random_state, n_init=10)
            labels = model.fit_predict(scaled_features)
            score = silhouette_score(scaled_features, labels)
            results.append(ClusterResult(k=k, inertia=float(model.inertia_), silhouette=float(score)))

        return pd.DataFrame(results)

    def transform_patient(self, patient_frame: pd.DataFrame) -> np.ndarray:
        """Scale a single patient record with the fitted scaler."""

        if self.scaler is None or not self.feature_columns:
            raise ValueError("The clusterer must be fitted before transforming patient data.")

        return self.scaler.transform(patient_frame[self.feature_columns])

    def predict_cluster(self, patient_frame: pd.DataFrame) -> Tuple[int, pd.DataFrame]:
        """Predict the closest cluster and return similarity scores for all clusters."""

        if self.kmeans is None:
            raise ValueError("The clusterer must be fitted before prediction.")

        scaled_patient = self.transform_patient(patient_frame)
        distances = np.linalg.norm(self.kmeans.cluster_centers_ - scaled_patient, axis=1)
        similarities = np.exp(-distances)
        similarities = similarities / similarities.sum()

        similarity_df = pd.DataFrame(
            {
                "cluster": np.arange(len(distances)),
                "distance_to_centroid": distances,
                "confidence_score": similarities * 100,
            }
        ).sort_values("confidence_score", ascending=False)

        predicted_cluster = int(similarity_df.iloc[0]["cluster"])
        return predicted_cluster, similarity_df

    def get_cluster_visualization_data(self) -> pd.DataFrame:
        """Return the 2D PCA projection with cluster labels."""

        if self.pca_features is None or self.cluster_labels is None:
            raise ValueError("Fit the clusterer before asking for visualization data.")

        return pd.DataFrame(
            {
                "pca_1": self.pca_features[:, 0],
                "pca_2": self.pca_features[:, 1],
                "cluster": self.cluster_labels,
            }
        )

    def summarize_clusters(self, df: pd.DataFrame) -> Dict[int, Dict[str, object]]:
        """Create readable summaries for each cluster."""

        if "cluster" not in df.columns:
            raise ValueError("Cluster labels are missing from the dataframe.")

        summaries: Dict[int, Dict[str, object]] = {}
        overall = df[self.feature_columns].median(numeric_only=True)

        for cluster_id in sorted(df["cluster"].unique()):
            cluster_df = df[df["cluster"] == cluster_id]
            medians = cluster_df[self.feature_columns].median(numeric_only=True)

            descriptors = []
            if "age_years" in medians:
                descriptors.append("older" if medians["age_years"] > overall["age_years"] else "younger")
            if "bmi" in medians:
                if medians["bmi"] >= 30:
                    descriptors.append("higher BMI")
                elif medians["bmi"] <= 23:
                    descriptors.append("lower BMI")
            if {"ap_hi", "ap_lo"}.issubset(medians.index):
                if medians["ap_hi"] >= 140 or medians["ap_lo"] >= 90:
                    descriptors.append("elevated blood pressure")
                elif medians["ap_hi"] <= 120 and medians["ap_lo"] <= 80:
                    descriptors.append("healthy blood pressure")
            if "cholesterol" in medians:
                if medians["cholesterol"] >= 2:
                    descriptors.append("higher cholesterol")
            if "gluc" in medians:
                if medians["gluc"] >= 2:
                    descriptors.append("higher glucose")

            cardio_rate = float(cluster_df["cardio"].mean()) if "cardio" in cluster_df.columns else np.nan
            summaries[int(cluster_id)] = {
                "size": int(len(cluster_df)),
                "cardio_rate": cardio_rate,
                "medians": medians.round(2).to_dict(),
                "summary_text": self._build_summary_text(cluster_id, len(cluster_df), cardio_rate, descriptors),
            }

        return summaries

    @staticmethod
    def _build_summary_text(cluster_id: int, size: int, cardio_rate: float, descriptors: List[str]) -> str:
        descriptor_text = ", ".join(descriptors) if descriptors else "mixed health patterns"
        if np.isnan(cardio_rate):
            cardio_text = "unknown cardio prevalence"
        else:
            cardio_text = f"about {cardio_rate * 100:.1f}% cardio prevalence"
        return f"Cluster {cluster_id}: {size} patients, {descriptor_text}, {cardio_text}."
