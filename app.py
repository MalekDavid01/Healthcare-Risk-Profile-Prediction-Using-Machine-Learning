"""Streamlit dashboard for the healthcare data analytics application."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from clustering import HealthRiskClusterer
from data_processing import build_single_patient_frame, get_default_feature_columns, load_cardio_data, preprocess_cardio_data
from prediction import ClusterPredictor
from visualizations import (
    plot_cardio_distribution,
    plot_cluster_sizes,
    plot_correlation_heatmap,
    plot_feature_distributions,
    plot_pca_clusters,
    plot_k_selection,
)


st.set_page_config(
    page_title="Healthcare Data Analytics Application",
    page_icon="❤️",
    layout="wide",
)


@st.cache_data
def load_and_prepare_dataset(uploaded_file=None):
    if uploaded_file is not None:
        raw_df = load_cardio_data(uploaded_file)
    else:
        raw_df = load_cardio_data(Path(__file__).with_name("cardio_train.csv"))
    cleaned_df, summary = preprocess_cardio_data(raw_df)
    return raw_df, cleaned_df, summary


def fit_models(cleaned_df: pd.DataFrame, feature_columns: list[str], n_clusters: int):
    clusterer = HealthRiskClusterer()
    clustered_df = clusterer.fit(cleaned_df, feature_columns, n_clusters)
    predictor = ClusterPredictor()
    prediction_summary = predictor.train(clustered_df, feature_columns)
    return clusterer, clustered_df, predictor, prediction_summary


st.title("Healthcare Data Analytics Application Using Machine Learning")
st.caption("Educational dashboard for exploring cardiovascular risk patterns, clustering patients, and estimating the closest risk profile for a new record.")

st.info("This application is for educational data analysis only. It does not provide medical advice, diagnosis, or treatment recommendations.")

with st.sidebar:
    st.header("Dataset")
    uploaded_file = st.file_uploader("Upload cardio_train.csv", type=["csv"])
    n_clusters = st.slider("Number of clusters", min_value=2, max_value=8, value=4)
    max_k = st.slider("Silhouette range for guidance", min_value=3, max_value=10, value=6)

raw_df, cleaned_df, preprocess_summary = load_and_prepare_dataset(uploaded_file)
feature_columns = get_default_feature_columns(cleaned_df)

st.subheader("Dataset Preview")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Rows", len(raw_df))
col2.metric("Rows after cleaning", len(cleaned_df))
col3.metric("Features used", len(feature_columns))
col4.metric("Rows removed", preprocess_summary["rows_removed"])

st.write("Original data preview")
st.dataframe(raw_df.head(10), use_container_width=True)

st.write("Cleaned data preview")
st.dataframe(cleaned_df.head(10), use_container_width=True)

st.subheader("Basic Statistics")
st.dataframe(cleaned_df.describe(include="all").transpose(), use_container_width=True)

st.subheader("Preprocessing Summary")
st.write(
    {
        "Age converted from days": preprocess_summary["age_converted_from_days"],
        "Rows before cleaning": preprocess_summary["rows_before"],
        "Rows after cleaning": preprocess_summary["rows_after"],
        "Rows removed": preprocess_summary["rows_removed"],
        "Features used for ML": preprocess_summary["columns_used"],
    }
)

st.subheader("Exploratory Data Analysis")
eda_col1, eda_col2 = st.columns(2)
with eda_col1:
    st.pyplot(plot_cardio_distribution(cleaned_df), clear_figure=True)
    st.pyplot(plot_correlation_heatmap(cleaned_df), clear_figure=True)
with eda_col2:
    chart_columns = [column for column in ["age_years", "height", "weight", "ap_hi", "ap_lo", "bmi"] if column in cleaned_df.columns]
    st.pyplot(plot_feature_distributions(cleaned_df, chart_columns), clear_figure=True)

st.subheader("Clustering and Risk Profiles")
clusterer, clustered_df, predictor, prediction_summary = fit_models(cleaned_df, feature_columns, n_clusters)

silhouette_table = clusterer.evaluate_k_range(cleaned_df, feature_columns, max_k=max_k)
st.write("Silhouette guidance for selecting k")
st.dataframe(silhouette_table, use_container_width=True)
st.pyplot(plot_k_selection(silhouette_table), clear_figure=True)

st.pyplot(plot_pca_clusters(clusterer.get_cluster_visualization_data().assign(cluster=clustered_df["cluster"])), clear_figure=True)
st.pyplot(plot_cluster_sizes(clustered_df), clear_figure=True)

cluster_summaries = clusterer.summarize_clusters(clustered_df)
for cluster_id, info in cluster_summaries.items():
    with st.expander(f"Cluster {cluster_id}"):
        st.write(info["summary_text"])
        st.write({"size": info["size"], "cardio_rate": info["cardio_rate"]})
        st.json(info["medians"])

st.subheader("Supervised Cluster Prediction")
st.write(
    {
        "Training accuracy": round(prediction_summary["train_accuracy"], 3),
        "Validation accuracy": round(prediction_summary["test_accuracy"], 3),
    }
)
st.text("Classification report")
st.code(prediction_summary["classification_report"])

st.subheader("Predict a New Patient Profile")
with st.form("patient_form"):
    form_col1, form_col2, form_col3 = st.columns(3)
    with form_col1:
        age_years = st.number_input("Age (years)", min_value=1.0, max_value=120.0, value=50.0, step=1.0)
        gender = st.selectbox("Gender code", [1, 2])
        height = st.number_input("Height (cm)", min_value=100.0, max_value=220.0, value=170.0, step=1.0)
        weight = st.number_input("Weight (kg)", min_value=30.0, max_value=250.0, value=70.0, step=1.0)
    with form_col2:
        ap_hi = st.number_input("Systolic blood pressure", min_value=50.0, max_value=250.0, value=120.0, step=1.0)
        ap_lo = st.number_input("Diastolic blood pressure", min_value=30.0, max_value=180.0, value=80.0, step=1.0)
        cholesterol = st.selectbox("Cholesterol level", [1, 2, 3])
        gluc = st.selectbox("Glucose level", [1, 2, 3])
    with form_col3:
        smoke = st.selectbox("Smoking status", [0, 1])
        alco = st.selectbox("Alcohol status", [0, 1])
        active = st.selectbox("Physical activity status", [0, 1])

    submitted = st.form_submit_button("Predict risk profile")

if submitted:
    patient_data = {
        "age_years": age_years,
        "gender": gender,
        "height": height,
        "weight": weight,
        "ap_hi": ap_hi,
        "ap_lo": ap_lo,
        "cholesterol": cholesterol,
        "gluc": gluc,
        "smoke": smoke,
        "alco": alco,
        "active": active,
    }
    patient_frame = build_single_patient_frame(patient_data)
    patient_frame = patient_frame.reindex(columns=feature_columns)
    patient_frame = patient_frame.fillna(patient_frame.median(numeric_only=True))

    similarity_cluster, similarity_scores = clusterer.predict_cluster(patient_frame)
    classifier_cluster, classifier_confidence = predictor.predict(patient_frame)

    st.success(f"Closest health risk cluster: Cluster {similarity_cluster}")
    st.write(f"Classifier prediction: Cluster {classifier_cluster} with confidence {classifier_confidence:.2%}")
    st.write("Similarity and confidence scores for all clusters")
    st.dataframe(similarity_scores, use_container_width=True)

    if similarity_cluster in cluster_summaries:
        st.write(cluster_summaries[similarity_cluster]["summary_text"])

st.divider()
st.caption("Project files: app.py, data_processing.py, clustering.py, prediction.py, visualizations.py, requirements.txt, README.md")
