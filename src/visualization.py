"""Visualizaciones y alertas para EcoSentinel."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px


def build_timeseries_figure(df: pd.DataFrame):
    return px.line(
        df,
        x="datetime",
        y="value",
        color="parameter",
        facet_row="zipcode",
        title="Series temporales ambientales",
    )


def build_risk_choropleth(df: pd.DataFrame):
    geo_cols = [c for c in ["zipcode", "EcoRiskScore"] if c in df.columns]
    return px.choropleth(
        df[geo_cols],
        geojson="https://raw.githubusercontent.com/OpenDataDE/State-zip-code-GeoJSON/master/pa_pennsylvania_zip_codes_geo.min.json",
        featureidkey="properties.ZCTA5CE10",
        locations="zipcode",
        color="EcoRiskScore",
        color_continuous_scale="Reds",
        title="Mapa coroplético EcoRisk por código postal",
    )


def generate_alerts(df: pd.DataFrame, threshold: float = 80.0) -> pd.DataFrame:
    alerts = df[df["EcoRiskScore"] >= threshold].copy()
    alerts["alert_level"] = "CRITICO"
    alerts["message"] = alerts.apply(
        lambda r: f"ZIP {r['zipcode']} supera umbral ({r['EcoRiskScore']:.1f})",
        axis=1,
    )
    return alerts[["zipcode", "EcoRiskScore", "alert_level", "message"]]


def export_alerts(input_scores: Path = Path("data/processed/zipcode_scores.csv"),
                  output_alerts: Path = Path("data/processed/alerts.csv")) -> pd.DataFrame:
    df = pd.read_csv(input_scores, dtype={"zipcode": str})
    alerts = generate_alerts(df)
    output_alerts.parent.mkdir(parents=True, exist_ok=True)
    alerts.to_csv(output_alerts, index=False)
    return alerts


if __name__ == "__main__":
    alerts = export_alerts()
    print(f"Alertas generadas: {alerts.shape[0]}")
