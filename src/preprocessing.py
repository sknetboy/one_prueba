"""Preprocesamiento y creación de features para EcoSentinel."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest


def add_temporal_features(df: pd.DataFrame) -> pd.DataFrame:
    work = df.copy()
    work["datetime"] = pd.to_datetime(work["datetime"])
    work = work.sort_values(["zipcode", "parameter", "datetime"])

    for window in (7, 30, 90):
        col = f"roll_{window}d"
        work[col] = (
            work.groupby(["zipcode", "parameter"])["value"]
            .transform(lambda s: s.rolling(window=window, min_periods=1).mean())
        )

    work["day_of_week"] = work["datetime"].dt.dayofweek
    work["month"] = work["datetime"].dt.month
    return work


def add_anomaly_scores(df: pd.DataFrame) -> pd.DataFrame:
    work = df.copy()
    features = [c for c in ["value", "roll_7d", "roll_30d", "roll_90d"] if c in work.columns]
    work = work.dropna(subset=features)

    iso = IsolationForest(n_estimators=300, contamination=0.05, random_state=42)
    work["anomaly_score"] = -iso.fit_predict(work[features])
    work["anomaly_raw"] = iso.decision_function(work[features])
    return work


def integrate_census(df: pd.DataFrame, census_path: Path = Path("data/external/census_zipcode.csv")) -> pd.DataFrame:
    if not census_path.exists():
        raise FileNotFoundError(
            f"No se encontró {census_path}. Crea este archivo con columnas zipcode,population,median_income,vulnerable_pct"
        )

    census = pd.read_csv(census_path, dtype={"zipcode": str})
    work = df.copy()
    work["zipcode"] = work["zipcode"].astype(str)
    merged = work.merge(census, on="zipcode", how="left")
    return merged


def preprocess_pipeline(input_path: Path = Path("data/raw/environmental_signals.csv"),
                        output_path: Path = Path("data/processed/features.csv")) -> pd.DataFrame:
    raw = pd.read_csv(input_path)
    feat = add_temporal_features(raw)
    feat = add_anomaly_scores(feat)
    feat.replace([np.inf, -np.inf], np.nan, inplace=True)
    feat.dropna(subset=["value"], inplace=True)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    feat.to_csv(output_path, index=False)
    return feat


if __name__ == "__main__":
    result = preprocess_pipeline()
    print(f"Features generadas: {result.shape}")
