"""
BirdX - Central configuration.

Loads all settings from environment variables (via .env) using python-dotenv.
"""

import os

from dotenv import load_dotenv

load_dotenv()

# Groq / models
GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
FILTER_MODEL: str = "llama-3.1-8b-instant"    # High volume: 14,400 RPD — bulk filtering
ANALYSIS_MODEL: str = "llama-3.3-70b-versatile"  # Quality: 1,000 RPD — final scoring only

# Scraping targets
_raw_urls: str = os.getenv("TARGET_URLS", "")
TARGET_URLS: list[str] = [u.strip() for u in _raw_urls.split(",") if u.strip()]

# Google Sheets
GOOGLE_SHEET_ID: str = os.getenv("GOOGLE_SHEET_ID", "")
GOOGLE_CREDENTIALS_PATH: str = os.getenv("GOOGLE_CREDENTIALS_PATH", "config/credentials.json")

# Output
OUTPUT_DIR: str = os.getenv("OUTPUT_DIR", "outputs/")
