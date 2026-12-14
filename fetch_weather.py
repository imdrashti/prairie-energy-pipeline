import os
import json
import requests
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))

url = "https://api.weather.gc.ca/collections/swob-realtime/items"
params = {"f": "json", "limit": 50, "bbox": "-104.9,50.2,-104.4,50.6"}

response = requests.get(url, params=params, timeout=60)
response.raise_for_status()
data = response.json()

features = data.get("features", [])
print("Records returned:", len(features))

if features:
    props = features[0]["properties"]
    print("Station:", props.get("stn_nam-value"))
    print("Wind fields:", [k for k in props if "wnd" in k.lower() or "wind" in k.lower()])

    with engine.begin() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS raw_eccc_weather (
                id BIGSERIAL PRIMARY KEY,
                ingested_at TIMESTAMPTZ NOT NULL DEFAULT now(),
                payload JSONB NOT NULL
            )
        """))
        conn.execute(
            text("INSERT INTO raw_eccc_weather (payload) VALUES (CAST(:payload AS JSONB))"),
            {"payload": json.dumps(data)},
        )
    print("Saved to raw_eccc_weather")
    