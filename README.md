# BirdX

> AI-powered web scraper that detects next viral topics for content creators using Crawl4AI + DeepSeek via Groq API.

An AI-powered scraper that monitors web sources and identifies upcoming viral topics to help YouTubers and influencers stay ahead of trends.

---

## Tech Stack

| Tool | Role |
|---|---|
| Python 3.11 | Core language |
| Conda | Environment & dependency management |
| Crawl4AI | Async web scraping |
| DeepSeek via Groq API | Remote LLM inference (fast & free) |
| groq (Python SDK) | Client for Groq API calls |
| pandas | Data processing & CSV export |
| Google Sheets API | Final output presentation |

---

## Prerequisites

- A free Groq account and API key from [console.groq.com](https://console.groq.com)
- No local GPU or model download required — DeepSeek runs remotely on Groq's infrastructure
- Google Cloud project with Sheets API enabled and `credentials.json` downloaded

---

## Setup

```bash
git clone https://github.com/<your-username>/BirdX.git
cd BirdX
conda env create -f environment.yml
conda activate birdx
cp .env.example .env
# Add your GROQ_API_KEY and Google Sheet ID to .env
# Add credentials.json to config/
python main.py
```

---

## CLI Usage

```bash
# Full pipeline (scrape + analyze + CSV + Sheets)
python main.py

# Skip Google Sheets upload
python main.py --no-sheets

# Custom output filename
python main.py --output my_results.csv
```

---

## Google Sheets Setup

1. Go to the [Google Cloud Console](https://console.cloud.google.com/).
2. Create a new project (or select an existing one).
3. Enable the **Google Sheets API** for the project.
4. Create a **Service Account**, then download its JSON key as `credentials.json`.
5. Place `credentials.json` in the `config/` directory.
6. Share your Google Sheet with the service account email (with Editor access).
7. Copy the Sheet ID from the URL and add it to your `.env` as `GOOGLE_SHEET_ID`.

For detailed steps, see the [Google Sheets API quickstart](https://developers.google.com/sheets/api/quickstart/python).

---

## Output Format

The final CSV and Google Sheet contain the following columns:

| Column | Description |
|---|---|
| `url` | Source URL scraped |
| `title` | Page or article title |
| `summary` | 2-3 sentence LLM summary |
| `viral_score` | Score from 1–10 assigned by DeepSeek |
| `category` | Topic category (e.g., Tech, Lifestyle) |
| `scraped_at` | Timestamp of scraping |

---

## Contributing

1. Fork the repository.
2. Create a feature branch: `git checkout -b feature/my-feature`.
3. Commit your changes and open a Pull Request.

---

## License

MIT