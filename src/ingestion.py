"""Ingesta de datos ambientales para EcoSentinel."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

import pandas as pd
import requests


OPENAQ_URL = "https://api.openaq.org/v3/sensors/{sensor_id}/measurements"
NOAA_URL = "https://www.ncei.noaa.gov/access/services/data/v1"
NASA_FIRMS_URL = "https://firms.modaps.eosdis.nasa.gov/api/area/csv/{api_key}/{source}/{area}/{days}"


@dataclass
class IngestionConfig:
    output_dir: Path = Path("data/raw")
    openaq_sensor_pm25: int = 2
    openaq_sensor_o3: int = 9
    noaa_dataset: str = "global-summary-of-the-day"
    noaa_station: str = "USW00094728"  # Ejemplo
    years_back: int = 3


class EcoIngestion:
    def __init__(self, config: Optional[IngestionConfig] = None):
        self.config = config or IngestionConfig()
        self.config.output_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _date_range(years_back: int) -> tuple[str, str]:
        end = datetime.now(timezone.utc).date()
        start = end - timedelta(days=365 * years_back)
        return start.isoformat(), end.isoformat()

    def fetch_openaq_measurements(self, sensor_id: int, parameter: str) -> pd.DataFrame:
        start_date, end_date = self._date_range(self.config.years_back)
        rows: list[dict] = []
        page = 1

        while True:
            resp = requests.get(
                OPENAQ_URL.format(sensor_id=sensor_id),
                params={"datetime_from": start_date, "datetime_to": end_date, "limit": 1000, "page": page},
                timeout=30,
            )
            resp.raise_for_status()
            payload = resp.json()
            results = payload.get("results", [])
            if not results:
                break

            for item in results:
                rows.append(
                    {
                        "datetime": item.get("period", {}).get("datetimeFrom", {}).get("utc"),
                        "value": item.get("value"),
                        "unit": item.get("unit"),
                        "latitude": item.get("coordinates", {}).get("latitude"),
                        "longitude": item.get("coordinates", {}).get("longitude"),
                        "zipcode": item.get("location", {}).get("name", "unknown"),
                        "parameter": parameter,
                        "source": "openaq",
                    }
                )

            meta = payload.get("meta", {})
            if page >= meta.get("pages", page):
                break
            page += 1

        return pd.DataFrame(rows)

    def fetch_noaa_temperature(self) -> pd.DataFrame:
        start_date, end_date = self._date_range(self.config.years_back)
        resp = requests.get(
            NOAA_URL,
            params={
                "dataset": self.config.noaa_dataset,
                "stations": self.config.noaa_station,
                "startDate": start_date,
                "endDate": end_date,
                "format": "json",
                "units": "metric",
            },
            timeout=30,
        )
        resp.raise_for_status()
        df = pd.DataFrame(resp.json())
        if df.empty:
            return df
        df = df.rename(columns={"DATE": "datetime", "TEMP": "value", "LATITUDE": "latitude", "LONGITUDE": "longitude"})
        df["unit"] = "C"
        df["zipcode"] = "NOAA_STATION"
        df["parameter"] = "temperature"
        df["source"] = "noaa"
        return df[["datetime", "value", "unit", "latitude", "longitude", "zipcode", "parameter", "source"]]

    def fetch_firms_fire_activity(self, api_key: str, area: str = "-125,24,-66,50", days: int = 30) -> pd.DataFrame:
        url = NASA_FIRMS_URL.format(api_key=api_key, source="VIIRS_SNPP_NRT", area=area, days=days)
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
        df = pd.read_csv(pd.io.common.StringIO(resp.text))
        if df.empty:
            return df
        df = df.rename(columns={"acq_date": "datetime", "latitude": "latitude", "longitude": "longitude", "bright_ti4": "value"})
        df["unit"] = "brightness"
        df["zipcode"] = "FIRE_GRID"
        df["parameter"] = "fire_intensity"
        df["source"] = "nasa_firms"
        return df[["datetime", "value", "unit", "latitude", "longitude", "zipcode", "parameter", "source"]]

    def run(self, nasa_api_key: Optional[str] = None) -> pd.DataFrame:
        pm25 = self.fetch_openaq_measurements(self.config.openaq_sensor_pm25, "pm25")
        o3 = self.fetch_openaq_measurements(self.config.openaq_sensor_o3, "o3")
        temp = self.fetch_noaa_temperature()
        frames = [pm25, o3, temp]

        if nasa_api_key:
            frames.append(self.fetch_firms_fire_activity(nasa_api_key))

        merged = pd.concat(frames, ignore_index=True)
        merged["datetime"] = pd.to_datetime(merged["datetime"], errors="coerce")
        merged = merged.dropna(subset=["datetime", "value"]).sort_values("datetime")
        merged.to_csv(self.config.output_dir / "environmental_signals.csv", index=False)
        return merged


if __name__ == "__main__":
    df = EcoIngestion().run()
    print(f"Registros descargados: {len(df):,}")
