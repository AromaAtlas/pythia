"""Aroma Atlas — Hugging Face Space entry point.

Every time the Space starts (or restarts) it downloads the newest Aroma Atlas from GitHub,
so updates arrive by restarting the Space. If GitHub can't be reached it uses the last copy.

Secrets (Settings → Variables and secrets):
  HF_TOKEN        Hugging Face token with WRITE access — backs up your shelf and runs AI lookups
  AROMA_DATASET   where to back up, e.g. yourname/aroma-atlas-data (created for you, private)
  APP_PASSWORD    group passcode you share with friends (keeps strangers out)
  OWNER_NAME      optional, default Anthony — the profile that starts with the pre-loaded shelf
  AI_DAILY_LIMIT  optional, default 40 new AI lookups a day
  FRAGELLA_KEY    optional — api.fragella.com key for current (2026) data, photos and better matches
  FRAGELLA_MONTHLY_LIMIT  optional, default 1000 calls a month
  KAGGLE_USERNAME + KAGGLE_KEY  optional, free — adds crowd "reminds me of" dupe votes from the Fragrantica catalog
"""
import os
import runpy
import time

import requests

REPO = os.environ.get("AROMA_REPO", "AromaAtlas/pythia")
ROOT = os.environ.get("AROMA_PATH", "aroma-atlas")
FILES = ["server.py", "static/index.html", "data/fragrances.json", "data/seed_shelf.json", "data/extended.json.gz"]


def base_url():
    try:
        r = requests.get(f"https://api.github.com/repos/{REPO}/commits/main",
                         headers={"Accept": "application/vnd.github.sha"}, timeout=10)
        sha = r.text.strip() if r.ok else ""
        if len(sha) == 40:
            return f"https://raw.githubusercontent.com/{REPO}/{sha}/{ROOT}/", ""
    except Exception:  # noqa: BLE001
        pass
    return f"https://raw.githubusercontent.com/{REPO}/main/{ROOT}/", f"?t={int(time.time())}"


base, bust = base_url()
got = {}
try:
    for f in FILES:
        r = requests.get(base + f + bust, timeout=30)
        r.raise_for_status()
        got[f] = r.content
    compile(got["server.py"], "server.py", "exec")          # never install a broken download
    for f, data in got.items():
        os.makedirs(os.path.dirname(f) or ".", exist_ok=True)
        with open(f + ".new", "wb") as fh:
            fh.write(data)
        os.replace(f + ".new", f)
    print("Using the newest Aroma Atlas from GitHub.")
except Exception as err:  # noqa: BLE001
    print(f"Couldn't download the newest version ({err}); using the copy already here.")

runpy.run_path("server.py", run_name="__main__")
