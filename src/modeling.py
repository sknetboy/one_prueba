"""Modelado de clusters y EcoRisk Score."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
from sklearn.cluster import DBSCAN, KMeans
from sklearn.preprocessing import StandardScaler


def build_zipcode_frame(df: pd.DataFrame) -> pd.DataFrame:
    metrics = (
        df.groupby("zipcode", as_index=False)
        .agg(
            pm25_mean=("value", "mean"),
            anomaly_mean=("anomaly_score", "mean"),
            roll_30d_mean=("roll_30d", "mean"),
            roll_90d_mean=("roll_90d", "mean"),
        )
        .fillna(0)
    )
    return metrics


def cluster_zipcodes(df: pd.DataFrame, k_clusters: int = 6) -> pd.DataFrame:
    work = df.copy()
    feature_cols = ["pm25_mean", "anomaly_mean", "roll_30d_mean", "roll_90d_mean"]
    scaler = StandardScaler()
    x = scaler.fit_transform(work[feature_cols])

    work["cluster_kmeans"] = KMeans(n_clusters=k_clusters, n_init="auto", random_state=42).fit_predict(x)
    work["cluster_dbscan"] = DBSCAN(eps=0.9, min_samples=5).fit_predict(x)
    return work


def compute_ecorisk_score(df: pd.DataFrame) -> pd.DataFrame:
    work = df.copy()
    weights = {
        "pm25_mean": 0.40,
        "anomaly_mean": 0.20,
        "roll_30d_mean": 0.20,
        "roll_90d_mean": 0.20,
    }

    for feature in weights:
        work[f"pct_{feature}"] = work[feature].rank(pct=True)

    work["EcoRiskScore"] = 100 * sum(work[f"pct_{f}"] * w for f, w in weights.items())
    work["risk_label"] = pd.cut(
        work["EcoRiskScore"],
        bins=[0, 25, 50, 75, 100],
        labels=["Bajo", "Moderado", "Alto", "Crítico"],
        include_lowest=True,
    )
    return work


def modeling_pipeline(input_path: Path = Path("data/processed/features.csv"),
                      output_path: Path = Path("data/processed/zipcode_scores.csv")) -> pd.DataFrame:
    df = pd.read_csv(input_path)
    zipcode_df = build_zipcode_frame(df)
    zipcode_df = cluster_zipcodes(zipcode_df)
    zipcode_df = compute_ecorisk_score(zipcode_df)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    zipcode_df.to_csv(output_path, index=False)
    return zipcode_df


if __name__ == "__main__":
    out = modeling_pipeline()
    print(f"Zipcodes evaluados: {out.shape[0]}")
