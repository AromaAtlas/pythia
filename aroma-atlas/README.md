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
- **Curated list (`fragrances.json`)** — hand-checked notes and clone links.
- **Parfumo data (`extended.json.gz`)** — ~40,600 fragrances from the TidyTuesday 2024-12-10 dataset
  (scraped from parfumo.com by a third party). Seasons, occasions and performance are estimated
  from the accords; the data stops around 2024. For personal and friends-only use.
- **Fragella (optional, `FRAGELLA_KEY`)** — current releases through 2026 with seasons, occasions,
  longevity, prices, photos and its own "similar" matches. Each fragrance is cached, so it costs one call once.
- **AI lookups** — anything still missing, cached in your private dataset.

## Friends
Everyone signs in with their name and a PIN and gets their own shelf, wishlist and wear log.
`APP_PASSWORD` is the group passcode you share with friends. The owner profile (`OWNER_NAME`,
default Anthony) starts with the pre-loaded shelf — sign in to it first so you set its PIN.
