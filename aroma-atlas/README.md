# 🧴 Aroma Atlas

A fragrance wardrobe app: keep your shelf, see notes and accords, get "what to wear today" picks from
the weather and occasion, find dupes (and spot the ones you already own), get layering ideas, and keep
a wishlist with shop links.

- `server.py` — the app server (FastAPI)
- `static/index.html` — the app itself
- `data/fragrances.json` — curated database (built by `tools/build_db.py`)
- `data/seed_shelf.json` — the starting shelf on first run
- `data/extended.json.gz` — ~40,600 fragrances with notes from Parfumo (built by `tools/build_extended.py`)
- `huggingface/` — the three files to put in a Hugging Face Docker Space

Your shelf lives in a private Hugging Face dataset, never in this repo.

## Data and selling
- **Curated list (`fragrances.json`)** — written for this app. Safe to keep in a version you sell.
- **AI lookups** — generated on demand and cached in your private dataset.
- **Parfumo data (`extended.json.gz`)** — from the TidyTuesday 2024-12-10 dataset, which a third party
  web-scraped from parfumo.com and published with **no license**. Fine for personal use; **remove it**
  (delete the file, or set `EXTENDED_DATA=off` on the Space) before selling. Seasons, occasions and
  performance for these are estimated from their accords. Data stops around 2024.
