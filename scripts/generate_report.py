from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages

scores_path = Path("data/processed/zipcode_scores.csv")
output_path = Path("reports/EcoSentinel_report.pdf")
output_path.parent.mkdir(parents=True, exist_ok=True)

if scores_path.exists():
    scores = pd.read_csv(scores_path)
else:
    scores = pd.DataFrame({"zipcode": ["00000"], "EcoRiskScore": [0], "cluster_kmeans": [0]})

with PdfPages(output_path) as pdf:
    fig, ax = plt.subplots(figsize=(8.27, 11.69))
    ax.axis("off")
    ax.text(0.05, 0.95, "EcoSentinel - Reporte Ejecutivo", fontsize=18, va="top")
    ax.text(
        0.05,
        0.85,
        "Metodología:\n"
        "1) Ingesta OpenAQ + NOAA + NASA FIRMS\n"
        "2) Features temporales (7d/30d/90d)\n"
        "3) Anomalías con Isolation Forest\n"
        "4) Clustering KMeans + DBSCAN\n"
        "5) EcoRisk Score (0-100) por percentiles ponderados",
        fontsize=11,
        va="top",
    )
    pdf.savefig(fig)
    plt.close(fig)

    fig2, ax2 = plt.subplots(figsize=(10, 5))
    top = scores.sort_values("EcoRiskScore", ascending=False).head(15)
    ax2.bar(top["zipcode"].astype(str), top["EcoRiskScore"])
    ax2.set_title("Top 15 ZIP por EcoRiskScore")
    ax2.set_ylabel("EcoRiskScore")
    ax2.tick_params(axis="x", rotation=45)
    fig2.tight_layout()
    pdf.savefig(fig2)
    plt.close(fig2)

print(f"Reporte generado en {output_path}")
