"""Plotting helpers for the Streamlit dashboard."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


sns.set_theme(style="whitegrid")


def plot_cardio_distribution(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(6, 4))
    counts = df["cardio"].value_counts().sort_index()
    counts.plot(kind="bar", ax=ax, color=["#4C78A8", "#F58518"])
    ax.set_title("Cardio Outcome Distribution")
    ax.set_xlabel("Cardio")
    ax.set_ylabel("Count")
    ax.set_xticklabels(["No", "Yes"], rotation=0)
    return fig


def plot_feature_distributions(df: pd.DataFrame, columns: list[str]):
    n_plots = len(columns)
    n_cols = 2
    n_rows = max(1, (n_plots + 1) // 2)
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(14, 4 * n_rows))
    axes = axes.flatten() if n_plots > 1 else [axes]

    for index, column in enumerate(columns):
        sns.histplot(df[column], kde=True, bins=30, ax=axes[index], color="#2A9D8F")
        axes[index].set_title(column)

    for index in range(n_plots, len(axes)):
        axes[index].axis("off")

    fig.tight_layout()
    return fig


def plot_correlation_heatmap(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(12, 8))
    correlation_matrix = df.select_dtypes(include="number").corr()
    sns.heatmap(correlation_matrix, cmap="coolwarm", center=0, ax=ax)
    ax.set_title("Correlation Heatmap")
    return fig


def plot_pca_clusters(cluster_frame: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(10, 7))
    sns.scatterplot(
        data=cluster_frame,
        x="pca_1",
        y="pca_2",
        hue="cluster",
        palette="viridis",
        s=70,
        ax=ax,
    )
    ax.set_title("PCA Cluster Visualization")
    ax.set_xlabel("PCA Component 1")
    ax.set_ylabel("PCA Component 2")
    ax.legend(title="Cluster", bbox_to_anchor=(1.02, 1), loc="upper left")
    fig.tight_layout()
    return fig


def plot_cluster_sizes(clustered_df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(8, 4))
    counts = clustered_df["cluster"].value_counts().sort_index()
    counts.plot(kind="bar", ax=ax, color="#264653")
    ax.set_title("Cluster Sizes")
    ax.set_xlabel("Cluster")
    ax.set_ylabel("Number of Patients")
    return fig


def plot_k_selection(k_results: pd.DataFrame):
    fig, ax1 = plt.subplots(figsize=(10, 5))

    ax1.plot(k_results["k"], k_results["inertia"], marker="o", color="#1D3557", label="Inertia")
    ax1.set_xlabel("Number of Clusters (k)")
    ax1.set_ylabel("Inertia", color="#1D3557")
    ax1.tick_params(axis="y", labelcolor="#1D3557")
    ax1.grid(True, alpha=0.3)

    ax2 = ax1.twinx()
    ax2.plot(k_results["k"], k_results["silhouette"], marker="s", color="#E76F51", label="Silhouette")
    ax2.set_ylabel("Silhouette Score", color="#E76F51")
    ax2.tick_params(axis="y", labelcolor="#E76F51")

    fig.suptitle("K Selection Guide")
    fig.tight_layout()
    return fig
