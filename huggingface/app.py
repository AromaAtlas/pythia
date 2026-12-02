"""Pythia — Hugging Face Space entry point.

Every time the Space starts it downloads the newest pythia.py from GitHub, so
updates arrive by restarting the Space (or Settings → Updates → Install update
inside the app). If GitHub can't be reached it uses the last copy it had.

Secrets to add on the Space (Settings → Variables and secrets):
  HF_TOKEN        a Hugging Face token with WRITE access (saves your picks to a private
                  dataset, and lets the app restart itself after an update)
  PYTHIA_DATASET  where to save them, e.g.  yourname/pythia-data  (created automatically, private)
  APP_PASSWORD    optional — a password for the app if the Space is public
  CFBD_API_KEY    optional — your free collegefootballdata.com key
"""
import os
import time

import requests

REPO = os.environ.get("PYTHIA_REPO", "AromaAtlas/pythia")
URL = f"https://raw.githubusercontent.com/{REPO}/main/pythia.py"

try:
    r = requests.get(URL, params={"t": int(time.time())}, timeout=30)
    r.raise_for_status()
    compile(r.text, "pythia.py", "exec")          # never install a broken download
    with open("pythia.py.new", "w", encoding="utf-8") as f:
        f.write(r.text)
    os.replace("pythia.py.new", "pythia.py")
    print("Downloaded the newest Pythia from GitHub.")
except Exception as err:  # noqa: BLE001
    print(f"Couldn't download the newest version ({err}); using the copy already here.")

import pythia  # noqa: E402

print(pythia.pull_data())        # bring back your saved picks, entries, settings and line history
pythia.launch_app()
