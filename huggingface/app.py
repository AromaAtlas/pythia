"""Pythia — Hugging Face Space entry point.

Every time the Space starts it downloads the newest pythia.py from GitHub, so updates
arrive by restarting the Space (or Settings → Updates → Install update inside the app).
It never replaces the copy here with an OLDER one, and it uses the exact latest commit,
so GitHub's short-lived cache can't hand it a stale file. If GitHub can't be reached it
uses the last copy it had.

Secrets to add on the Space (Settings → Variables and secrets):
  HF_TOKEN        a Hugging Face token with WRITE access (saves your picks to a private
                  dataset, and lets the app restart itself after an update)
  PYTHIA_DATASET  where to save them, e.g.  yourname/pythia-data  (created automatically, private)
  ODDS_API_KEY    optional — your the-odds-api.com key
  CFBD_API_KEY    optional — your free collegefootballdata.com key
  APP_PASSWORD    optional — a password for the app if the Space is public
"""
import os
import re
import time

import requests

REPO = os.environ.get("PYTHIA_REPO", "AromaAtlas/pythia")


def _version(text):
    m = re.search(r'^VERSION = "([0-9.]+)"', text or "", re.M)
    return tuple(int(x) for x in m.group(1).split(".")) if m else (0,)


def _newest_url():
    try:
        r = requests.get(f"https://api.github.com/repos/{REPO}/commits/main",
                         headers={"Accept": "application/vnd.github.sha"}, timeout=10)
        sha = r.text.strip() if r.ok else ""
        if len(sha) == 40:
            return f"https://raw.githubusercontent.com/{REPO}/{sha}/pythia.py"
    except Exception:  # noqa: BLE001
        pass
    return f"https://raw.githubusercontent.com/{REPO}/main/pythia.py?t={int(time.time())}"


try:
    r = requests.get(_newest_url(), timeout=30)
    r.raise_for_status()
    compile(r.text, "pythia.py", "exec")          # never install a broken download
    here = open("pythia.py", encoding="utf-8").read() if os.path.exists("pythia.py") else ""
    if _version(r.text) >= _version(here):
        with open("pythia.py.new", "w", encoding="utf-8") as f:
            f.write(r.text)
        os.replace("pythia.py.new", "pythia.py")
        print("Using the newest Pythia from GitHub.")
    else:
        print("GitHub sent an older copy than the one here — keeping this one.")
except Exception as err:  # noqa: BLE001
    print(f"Couldn't download the newest version ({err}); using the copy already here.")

import pythia  # noqa: E402

print(pythia.pull_data())        # bring back your saved picks, entries, settings and line history
pythia.launch_app()
