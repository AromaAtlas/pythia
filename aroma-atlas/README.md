# 🧴 Aroma Atlas

A fragrance wardrobe app: keep your shelf, see notes and accords, get "what to wear today" picks from
the weather and occasion, find dupes (and spot the ones you already own), get layering ideas, and keep
a wishlist with shop links.

- `server.py` — the app server (FastAPI)
- `static/index.html` — the app itself
- `data/fragrances.json` — curated database (built by `tools/build_db.py`)
- `data/seed_shelf.json` — the starting shelf on first run
- `huggingface/` — the three files to put in a Hugging Face Docker Space

Your shelf lives in a private Hugging Face dataset, never in this repo.
