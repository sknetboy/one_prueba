# EcoSentinel

EcoSentinel es un proyecto de Data Science que integra señales ambientales abiertas (OpenAQ, NOAA y NASA FIRMS) con datos de censo para construir un **índice de vulnerabilidad ambiental por código postal (EcoRisk Score 0-100)**.

## Objetivo

Procesar los últimos 3 años de datos ambientales, generar variables temporales y de anomalías, descubrir patrones espaciales con clustering y exponer resultados en un dashboard interactivo de Streamlit.

## Estructura del proyecto

```text
EcoSentinel/
├── app/
│   └── dashboard.py
├── data/
│   ├── raw/
│   ├── processed/
│   └── external/
├── notebooks/
│   ├── 01_eda.ipynb
│   ├── 02_feature_engineering.ipynb
│   └── 03_modeling.ipynb
├── reports/
│   └── EcoSentinel_report.pdf
├── scripts/
│   └── generate_report.py
├── src/
│   ├── ingestion.py
│   ├── preprocessing.py
│   ├── modeling.py
│   └── visualization.py
├── Makefile
└── requirements.txt
```

## Metodología

1. **Ingesta de datos (`src/ingestion.py`)**
   - OpenAQ: PM2.5 y O3.
   - NOAA: temperatura diaria.
   - NASA FIRMS: actividad de incendios (opcional, vía API key).
2. **Feature engineering (`src/preprocessing.py`)**
   - Rolling averages 7d, 30d y 90d por ZIP/parámetro.
   - Anomaly score con `IsolationForest`.
3. **Modelado (`src/modeling.py`)**
   - Clustering dual: `KMeans + DBSCAN`.
   - EcoRisk Score 0-100 basado en percentiles ponderados.
4. **Visualización y alertas (`src/visualization.py` + `app/dashboard.py`)**
   - Coroplético por ZIP.
   - Series temporales por zona/parámetro.
   - Alertas automáticas sobre umbral configurable.

## Ejecución reproducible

```bash
make install
make pipeline
make dashboard
```

## Datos de censo esperados

Crea `data/external/census_zipcode.csv` con:

- `zipcode`
- `population`
- `median_income`
- `vulnerable_pct`

## Hallazgos esperados

- ZIP codes con alta carga de contaminación + anomalías persistentes.
- Segmentación de zonas con comportamientos similares para priorización de políticas públicas.
- Detección temprana con alertas de riesgo crítico.

## Reporte PDF

Puedes regenerarlo con:

```bash
make report
```

Esto actualiza `reports/EcoSentinel_report.pdf` con gráficos exportados y resumen metodológico.
