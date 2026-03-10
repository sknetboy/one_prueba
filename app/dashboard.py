from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.visualization import build_risk_choropleth, generate_alerts

st.set_page_config(page_title="EcoSentinel", layout="wide")
st.title("🌎 EcoSentinel — Índice de Vulnerabilidad Ambiental")

scores_path = Path("data/processed/zipcode_scores.csv")
features_path = Path("data/processed/features.csv")

if not scores_path.exists() or not features_path.exists():
    st.warning("No hay datos procesados. Ejecuta `make pipeline` primero.")
    st.stop()

scores = pd.read_csv(scores_path, dtype={"zipcode": str})
features = pd.read_csv(features_path, parse_dates=["datetime"], dtype={"zipcode": str})

st.subheader("Mapa coroplético por EcoRisk Score")
st.plotly_chart(build_risk_choropleth(scores), use_container_width=True)

col1, col2 = st.columns(2)
with col1:
    st.subheader("Comparador de zonas")
    options = sorted(scores["zipcode"].dropna().unique().tolist())
    selected = st.multiselect("Selecciona ZIPs", options=options, default=options[:2])
    comp = scores[scores["zipcode"].isin(selected)]
    st.dataframe(comp[["zipcode", "EcoRiskScore", "risk_label", "cluster_kmeans", "cluster_dbscan"]])

with col2:
    st.subheader("Alertas automáticas")
    threshold = st.slider("Umbral crítico", min_value=50, max_value=95, value=80)
    alerts = generate_alerts(scores, threshold=threshold)
    st.dataframe(alerts)

st.subheader("Series de tiempo")
zip_selected = st.selectbox("ZIP a visualizar", sorted(features["zipcode"].dropna().unique()))
param_selected = st.multiselect("Parámetros", sorted(features["parameter"].dropna().unique()), default=None)

ts = features[features["zipcode"] == zip_selected]
if param_selected:
    ts = ts[ts["parameter"].isin(param_selected)]
fig = px.line(ts, x="datetime", y="value", color="parameter", title=f"Evolución ambiental para {zip_selected}")
st.plotly_chart(fig, use_container_width=True)
