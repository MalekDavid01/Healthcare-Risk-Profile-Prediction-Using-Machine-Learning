"""Smoke tests for the healthcare analytics pipeline."""

from pathlib import Path
import unittest

from clustering import HealthRiskClusterer
from data_processing import build_single_patient_frame, get_default_feature_columns, load_cardio_data, preprocess_cardio_data
from prediction import ClusterPredictor


DATA_PATH = Path(__file__).resolve().parents[1] / "cardio_train.csv"


class PipelineSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw_df = load_cardio_data(DATA_PATH)
        cls.cleaned_df, cls.summary = preprocess_cardio_data(raw_df)
        cls.feature_columns = get_default_feature_columns(cls.cleaned_df)

    def test_preprocessing_keeps_expected_features(self):
        self.assertIn("age_years", self.cleaned_df.columns)
        self.assertIn("bmi", self.cleaned_df.columns)
        self.assertGreater(len(self.cleaned_df), 0)
        self.assertGreater(len(self.feature_columns), 0)

    def test_clustering_and_prediction_run(self):
        clusterer = HealthRiskClusterer()
        clustered_df = clusterer.fit(self.cleaned_df, self.feature_columns, n_clusters=4)

        predictor = ClusterPredictor()
        report = predictor.train(clustered_df, self.feature_columns)

        self.assertIn("cluster", clustered_df.columns)
        self.assertIn("train_accuracy", report)
        self.assertIn("test_accuracy", report)

    def test_patient_prediction_and_similarity(self):
        clusterer = HealthRiskClusterer()
        clustered_df = clusterer.fit(self.cleaned_df, self.feature_columns, n_clusters=4)

        predictor = ClusterPredictor()
        predictor.train(clustered_df, self.feature_columns)

        patient = build_single_patient_frame(
            {
                "age_years": 50,
                "gender": 1,
                "height": 170,
                "weight": 70,
                "ap_hi": 120,
                "ap_lo": 80,
                "cholesterol": 1,
                "gluc": 1,
                "smoke": 0,
                "alco": 0,
                "active": 1,
            }
        )
        patient = patient.reindex(columns=self.feature_columns)
        patient = patient.fillna(patient.median(numeric_only=True))

        cluster_id, similarity_scores = clusterer.predict_cluster(patient)
        classifier_cluster, confidence = predictor.predict(patient)

        self.assertIsInstance(cluster_id, int)
        self.assertFalse(similarity_scores.empty)
        self.assertIsInstance(classifier_cluster, int)
        self.assertGreaterEqual(confidence, 0.0)


if __name__ == "__main__":
    unittest.main()