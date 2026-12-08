# Weather Report & Farm Advisory
# Run with: py -3.11 -m streamlit run app.py

import os
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

# ----------------------------- APP SETTINGS -----------------------------
st.set_page_config(
    page_title="Weather Report & Farm Advisory",
    page_icon="🌦️",
    layout="wide",
)

load_dotenv()

REQUIRED_COLUMNS = [
    "date",
    "location",
    "temp_max_c",
    "temp_min_c",
    "rain_mm",
    "humidity_pct",
    "wind_kmph",
]
NUMERIC_COLUMNS = [
    "temp_max_c",
    "temp_min_c",
    "rain_mm",
    "humidity_pct",
    "wind_kmph",
]
HEAVY_RAIN_MM = 64.5
EXTREME_HEAT_C = 40.0
MODEL_NAME = "openai/gpt-oss-20b"


# ----------------------------- HELPER FUNCTIONS -----------------------------
def get_api_key():
    """Read the Groq key from Streamlit secrets first, then .env."""
    try:
        key = st.secrets.get("GROQ_API_KEY", "")
        if key:
            return str(key).strip()
    except Exception:
        pass
    return os.getenv("GROQ_API_KEY", "").strip()


def load_sample_data():
    """Load the project's sample CSV, or create a small demo dataset."""
    csv_path = Path("data") / "weather_daily.csv"
    if csv_path.exists():
        return pd.read_csv(csv_path)

    # Fallback demo data is clearly labelled as synthetic sample data.
    dates = pd.date_range("2025-01-01", periods=200, freq="D")
    rows = []
    for i, day in enumerate(dates):
        rows.append(
            {
                "date": day,
                "location": "Hyderabad",
                "temp_max_c": round(29 + (i % 18) * 0.8, 1),
                "temp_min_c": round(18 + (i % 10) * 0.5, 1),
                "rain_mm": 72.0 if i % 37 == 0 else round((i % 8) * 1.7, 1),
                "humidity_pct": 45 + (i % 45),
                "wind_kmph": 5 + (i % 20),
            }
        )
    return pd.DataFrame(rows)


def validate_and_prepare(uploaded_df):
    """Validate columns and safely prepare date and numeric fields."""
    missing_columns = [c for c in REQUIRED_COLUMNS if c not in uploaded_df.columns]
    if missing_columns:
        return None, [f"Missing required column(s): {', '.join(missing_columns)}"]

    if uploaded_df.empty:
        return None, ["The uploaded CSV is empty. Please upload a CSV with data rows."]

    df = uploaded_df[REQUIRED_COLUMNS].copy()
    problems = []

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    invalid_dates = int(df["date"].isna().sum())
    if invalid_dates:
        problems.append(f"{invalid_dates} row(s) have an invalid or missing date.")

    df["location"] = df["location"].astype("string").str.strip()