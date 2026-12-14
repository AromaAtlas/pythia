# 🧴 Aroma Atlas

A fragrance wardrobe app: keep your shelf, see notes and accords, get "what to wear today" picks from
the weather and occasion, find dupes (and spot the ones you already own), get layering ideas, and keep
a wishlist with shop links.

- `server.py` — the app server (FastAPI)
- `static/index.html` — the app itself (built from `static/index.template.html` by `tools/build_index.py`,
  which embeds the traced logo from `tools/logo.json`)
- `static/*.png`, `manifest.webmanifest` — home-screen icons (fetched by the server on first start)
- `data/fragrances.json` — curated database (built by `tools/build_db.py`)
- `data/seed_shelf.json` — the starting shelf on first run
- `data/extended.json.gz` — ~40,600 fragrances with notes from Parfumo (built by `tools/build_extended.py`)
- `huggingface/` — the three files to put in a Hugging Face Docker Space

Your shelf lives in a private Hugging Face dataset, never in this repo.

## Data
- **Curated list (`fragrances.json`)** — hand-checked notes and clone links. Once the Fragrantica catalog loads,
  these also take its real season, day/night, longevity and projection votes.
- **Fragrantica catalog (default)** — ~118,000 perfumes (through 2026 releases) from the Kaggle dataset
  `ledecanteur/fragrantica-perfumes` (CC BY-NC-SA 4.0, personal non-commercial use). Real community votes for
  seasons, day/night, longevity and projection. Occasions are still estimated from the accords.
  - With `KAGGLE_USERNAME` + `KAGGLE_KEY` the Space downloads the full file, which adds the "reminds me of" votes
    used for crowd-sourced dupes, and refreshes it every 60 days.
  - Without them it uses a public GitHub copy of the same votes (no dupe votes).
  - Built once on the Space and saved to your **private** dataset (`fragrantica.json.gz`), never to this repo.
- **Parfumo data (`extended.json.gz`)** — the older ~40,600-fragrance set, used only until the catalog is ready
  or if `FRAGRANTICA_DATA=off`.
- **Fragella (optional, `FRAGELLA_KEY`)** — current releases with photos and buy links. Each fragrance is cached.
- **AI lookups** — anything still missing, cached in your private dataset.
- **Barcodes** — Open Beauty Facts (open data), then UPCitemdb's free trial API (about 100 lookups a day,
  `UPCITEMDB=off` to skip it). Once anyone in the group matches a barcode, it's remembered for everyone.
- **Weather** — Open-Meteo (free for non-commercial use), including the hourly forecast for planned outfits.

## Friends
Everyone signs in with their name and a PIN and gets their own shelf, wishlist and wear log.
`APP_PASSWORD` is the group passcode you share with friends. The owner profile (`OWNER_NAME`,
default Anthony) starts with the pre-loaded shelf — sign in to it first so you set its PIN.
