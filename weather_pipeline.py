"""
weather_pipeline.py
Fetches hourly weather data from Open-Meteo (free, no API key),
stores it incrementally in SQLite.
"""

import requests
import pandas as pd
import sqlite3
import logging
from datetime import datetime, date, timedelta

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)

# ── Config ────────────────────────────────────────────────────────────────────
CITY      = "Chennai"
LATITUDE  = 13.0827
LONGITUDE = 80.2707
DB_FILE   = "weather.db"
TABLE     = "hourly_weather"

BASE_URL  = "https://api.open-meteo.com/v1/forecast"


# ── EXTRACT ───────────────────────────────────────────────────────────────────
def fetch_weather(lat: float, lon: float, days: int = 7) -> dict:
    """Call Open-Meteo API and return raw JSON."""
    params = {
        "latitude":       lat,
        "longitude":      lon,
        "hourly":         "temperature_2m,relativehumidity_2m,windspeed_10m",
        "forecast_days":  days,
        "timezone":       "auto",
    }
    log.info(f"[EXTRACT] Fetching weather for {CITY} (lat={lat}, lon={lon})")
    resp = requests.get(BASE_URL, params=params, timeout=15)
    resp.raise_for_status()
    log.info("[EXTRACT] API call successful.")
    return resp.json()


# ── TRANSFORM ─────────────────────────────────────────────────────────────────
def parse_weather(raw: dict) -> pd.DataFrame:
    """Flatten hourly JSON into a tidy DataFrame."""
    log.info("[TRANSFORM] Parsing API response ...")
    hourly = raw["hourly"]

    df = pd.DataFrame({
        "timestamp":   pd.to_datetime(hourly["time"]),
        "temperature": hourly["temperature_2m"],
        "humidity":    hourly["relativehumidity_2m"],
        "wind_speed":  hourly["windspeed_10m"],
    })

    df["city"]      = CITY
    df["date"]      = df["timestamp"].dt.date.astype(str)
    df["hour"]      = df["timestamp"].dt.hour
    df["loaded_at"] = datetime.utcnow().isoformat()

    # Drop rows where all weather values are null
    df = df.dropna(subset=["temperature", "humidity", "wind_speed"], how="all")

    log.info(f"[TRANSFORM] {len(df)} hourly records parsed.")
    return df


# ── LOAD ──────────────────────────────────────────────────────────────────────
def load_incremental(df: pd.DataFrame, db_path: str, table: str) -> None:
    """Load only new records — skip timestamps already in DB."""
    log.info(f"[LOAD] Connecting to {db_path} ...")
    with sqlite3.connect(db_path) as conn:
        # Create table if not exists
        conn.execute(f"""
            CREATE TABLE IF NOT EXISTS {table} (
                timestamp   TEXT PRIMARY KEY,
                city        TEXT,
                date        TEXT,
                hour        INTEGER,
                temperature REAL,
                humidity    REAL,
                wind_speed  REAL,
                loaded_at   TEXT
            )
        """)

        # Find existing timestamps
        existing = pd.read_sql(f"SELECT timestamp FROM {table}", conn)["timestamp"].tolist()
        df["timestamp"] = df["timestamp"].astype(str)
        new_rows = df[~df["timestamp"].isin(existing)]

        if new_rows.empty:
            log.info("[LOAD] No new records to insert (all already exist).")
        else:
            new_rows.to_sql(table, conn, if_exists="append", index=False)
            log.info(f"[LOAD] Inserted {len(new_rows)} new records.")


# ── SUMMARY ───────────────────────────────────────────────────────────────────
def daily_summary(db_path: str, table: str) -> None:
    """Print daily averages from the database."""
    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql(f"SELECT * FROM {table}", conn)

    summary = df.groupby("date").agg(
        avg_temp  =("temperature", "mean"),
        max_temp  =("temperature", "max"),
        min_temp  =("temperature", "min"),
        avg_humid =("humidity",    "mean"),
        avg_wind  =("wind_speed",  "mean"),
    ).round(1)

    print("\n" + "="*60)
    print(f"       DAILY WEATHER SUMMARY — {CITY}")
    print("="*60)
    print(summary.to_string())
    print("="*60 + "\n")


# ── MAIN ──────────────────────────────────────────────────────────────────────
def run():
    log.info("===== WEATHER PIPELINE STARTED =====")
    raw  = fetch_weather(LATITUDE, LONGITUDE)
    df   = parse_weather(raw)
    load_incremental(df, DB_FILE, TABLE)
    daily_summary(DB_FILE, TABLE)
    log.info("===== WEATHER PIPELINE COMPLETE ✅ =====")


if __name__ == "__main__":
    run()
