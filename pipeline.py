"""Extract, clean and load hourly air quality data for Indian cities."""
import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
CITIES = {
    "Bengaluru": (12.97, 77.59),
    "Delhi": (28.61, 77.21),
    "Mumbai": (19.08, 72.88),
    "Chennai": (13.08, 80.27),
}
METRICS = ["pm10", "pm2_5", "nitrogen_dioxide", "ozone"]


def extract(city, lat, lon, raw_dir=Path("data/raw")):
    params = {"latitude": lat, "longitude": lon, "hourly": ",".join(METRICS),
              "past_days": 2, "forecast_days": 1, "timezone": "UTC"}
    res = requests.get(URL, params=params, timeout=30)
    res.raise_for_status()
    payload = res.json()
    raw_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    (raw_dir / f"{city}_{stamp}.json").write_text(json.dumps(payload))
    return payload


def transform(city, payload, now=None):
    now = now or datetime.now(timezone.utc).replace(tzinfo=None)
    df = pd.DataFrame(payload["hourly"])
    df["time"] = pd.to_datetime(df["time"])
    df = df[df["time"] <= now]  # drop forecast hours
    df = df.drop_duplicates("time").dropna(subset=METRICS, how="all")
    df[METRICS] = df[METRICS].where(df[METRICS] >= 0)  # negatives are invalid
    df.insert(0, "city", city)
    return df[["city", "time", *METRICS]]


def load(df):
    import mysql.connector

    db = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", "your_local_password"),
        database=os.getenv("DB_NAME", "air_quality"),
    )
   
    cols = ["city", "time", *METRICS]
    sql = (f"INSERT INTO readings ({','.join(cols)}) VALUES ({','.join(['%s'] * len(cols))}) "
           "ON DUPLICATE KEY UPDATE " + ",".join(f"{m}=VALUES({m})" for m in METRICS))
    clean = df.astype(object).where(df.notna(), None)
    rows = [(r[0], r[1].to_pydatetime(), *r[2:]) for r in clean.itertuples(index=False)]
    try:
        db.cursor().executemany(sql, rows)
        db.commit()
    finally:
        db.close()


def save_csv(df, path=Path("data/readings.csv")):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        df = pd.concat([pd.read_csv(path, parse_dates=["time"]), df])
    df.drop_duplicates(["city", "time"], keep="last").sort_values(["city", "time"]).to_csv(path, index=False)


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--csv", action="store_true", help="save to CSV instead of MySQL")
    use_csv = args.parse_args().csv
    df = pd.concat([transform(c, extract(c, *pos)) for c, pos in CITIES.items()])
    save_csv(df) if use_csv else load(df)
    print(f"Processed {len(df)} rows")


if __name__ == "__main__":
    main()
