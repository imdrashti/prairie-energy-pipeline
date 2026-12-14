# the script will do 4 things:
# load your environment variables from the .env 
# read AESO key into a variable
# make request to the AESO API key
# print whatever comes back

import os
import json
import requests
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

api_key = os.getenv("AESO_API_KEY_PRIMARY")
engine = create_engine(os.getenv("DATABASE_URL"))

url = "https://apimgw.aeso.ca/public/currentsupplydemand-api/v1/csd/generation/assets/current"
headers = {"API-KEY": api_key}

response = requests.get(url, headers=headers)
response.raise_for_status()
data = response.json()

with engine.begin() as conn:
    conn.execute(text("""
        CREATE TABLE IF NOT EXISTS raw_aeso_demand (
            id BIGSERIAL PRIMARY KEY,
            ingested_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            payload JSONB NOT NULL
        )
    """))
    conn.execute(
        text("INSERT INTO raw_aeso_demand (payload) VALUES (CAST(:payload AS JSONB))"),
        {"payload": json.dumps(data)},
    )

print("Saved 1 row to raw_aeso_demand")