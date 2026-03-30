"""
BirdX - AI-powered web scraper for viral trend detection.

Export logic: CSV via pandas and Google Sheets via the Google Sheets API.
"""

import os

import pandas as pd
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

from config.settings import GOOGLE_CREDENTIALS_PATH

_SHEETS_SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
_SHEET_RANGE = "Sheet1!A:Z"
_OUTPUT_COLUMNS = ["url", "title", "summary", "viral_score", "category", "scraped_at"]


def save_to_csv(data: list, filename: str) -> None:
    """Saves data list to a CSV file using pandas."""
    os.makedirs(os.path.dirname(filename) or ".", exist_ok=True)
    df = pd.DataFrame(data)
    for col in _OUTPUT_COLUMNS:
        if col not in df.columns:
            df[col] = ""
    df = df[_OUTPUT_COLUMNS]
    df.to_csv(filename, index=False)
    print(f"[exporter] Saved {len(df)} rows to {filename}")


def push_to_sheets(data: list, sheet_id: str) -> None:
    """Pushes data to a Google Sheets spreadsheet using the Google Sheets API."""
    creds = Credentials.from_service_account_file(
        GOOGLE_CREDENTIALS_PATH, scopes=_SHEETS_SCOPES
    )
    service = build("sheets", "v4", credentials=creds)
    sheets = service.spreadsheets()

    df = pd.DataFrame(data)
    for col in _OUTPUT_COLUMNS:
        if col not in df.columns:
            df[col] = ""
    df = df[_OUTPUT_COLUMNS]

    values = [_OUTPUT_COLUMNS] + df.values.tolist()
    body = {"values": values}

    sheets.values().clear(spreadsheetId=sheet_id, range=_SHEET_RANGE).execute()
    sheets.values().update(
        spreadsheetId=sheet_id,
        range=_SHEET_RANGE,
        valueInputOption="RAW",
        body=body,
    ).execute()
    print(f"[exporter] Pushed {len(df)} rows to Google Sheet {sheet_id}")
