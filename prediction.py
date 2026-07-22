"""Supervised cluster prediction and similarity scoring."""

from __future__ import annotations

from typing import Dict, Tuple

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split


class ClusterPredictor:
    """Train a supervised model to predict the cluster label."""

    def __init__(self, random_state: int = 42):
        self.random_state = random_state
        self.model = RandomForestClassifier(
            n_estimators=200,
            random_state=random_state,
            class_weight="balanced",
        )
        self.feature_columns: list[str] = []
        self.train_score = None
        self.test_score = None
        self.classification_text = ""

    def train(self, df: pd.DataFrame, feature_columns: list[str], target_column: str = "cluster") -> Dict[str, object]:
        """Train and evaluate the classifier."""

        self.feature_columns = feature_columns
        X = df[feature_columns].copy()
        y = df[target_column].copy()

        x_train, x_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=0.2,
            random_state=self.random_state,
            stratify=y if y.nunique() > 1 else None,
        )

        self.model.fit(x_train, y_train)
        train_predictions = self.model.predict(x_train)
        test_predictions = self.model.predict(x_test)

        self.train_score = float(accuracy_score(y_train, train_predictions))
        self.test_score = float(accuracy_score(y_test, test_predictions))
        self.classification_text = classification_report(y_test, test_predictions, zero_division=0)

        return {
            "train_accuracy": self.train_score,
            "test_accuracy": self.test_score,
            "classification_report": self.classification_text,
        }

    def predict(self, patient_frame: pd.DataFrame) -> Tuple[int, float]:
        """Predict the cluster label for a single patient record."""

        if not self.feature_columns:
            raise ValueError("The classifier must be trained before prediction.")

        prediction = int(self.model.predict(patient_frame[self.feature_columns])[0])
        if hasattr(self.model, "predict_proba"):
            confidence = float(self.model.predict_proba(patient_frame[self.feature_columns]).max())
        else:
            confidence = 0.0
        return prediction, confidence
