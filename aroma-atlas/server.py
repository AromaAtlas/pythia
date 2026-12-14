"""Aroma Atlas — fragrance wardrobe server.

Serves the app (static/index.html), the fragrance data (curated list + ~40,600 from Parfumo),
a shelf per person in your group, and an AI lookup for anything missing.

Environment (Hugging Face Space → Settings → Variables and secrets):
  HF_TOKEN        Hugging Face token with WRITE access. Saves your shelf to a private dataset
                  and pays for AI lookups out of your HF PRO inference credits.
  AROMA_DATASET   where to save, e.g. yourname/aroma-atlas-data (created automatically, private)
  APP_PASSWORD    group passcode — share it with your friends; keeps strangers out if the Space is public
  OWNER_NAME      the profile that gets the starting shelf (default Anthony)
  AI_MODEL        optional — chat model for lookups (default below)
  AI_DAILY_LIMIT  optional — max NEW AI lookups per day (default 40; repeats are cached and free)
  EXTENDED_DATA   "off" hides the Parfumo data (data/extended.json.gz)
  FRAGELLA_KEY    optional — Fragella API key (api.fragella.com). Adds current releases (through 2026), seasons,
                  occasions, longevity, prices, bottle photos and better "smells similar" matches.
  FRAGELLA_MONTHLY_LIMIT  optional, default 1000 — most Fragella calls per month (each result is cached, so a
                  fragrance only costs once). On pay-as-you-go 1000 calls is about $5.
  AI_MODELS       optional — comma-separated chat models to try in order
  KAGGLE_USERNAME + KAGGLE_KEY   optional (free kaggle.com account → Settings → API → Create New Token).
                  Downloads the Fragrantica catalog (ledecanteur/fragrantica-perfumes, ~140k perfumes, CC BY-NC-SA 4.0)
                  with real community votes for seasons, day/night, longevity and projection, plus "reminds me of"
                  votes used for crowd-sourced dupes. A new-style token (starts with KGAT_) works in KAGGLE_KEY alone.
                  Without it, the same votes (but not the dupe votes) come from a public copy on GitHub.
  FRAGRANTICA_DATA  "off" skips the Fragrantica catalog and keeps the older Parfumo data
  UPCITEMDB       "off" stops barcode lookups from asking upcitemdb.com (free trial API, about 100 lookups a day)
"""
import gzip
import datetime as dt
import json
import os
import re
import threading
import time

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse

VERSION = "2026.12.14.1"
HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get("AROMA_DATA_DIR", os.path.join(HERE, "userdata"))
os.makedirs(DATA_DIR, exist_ok=True)
STATE_FILE = os.path.join(DATA_DIR, "state.json")
AI_FILE = os.path.join(DATA_DIR, "ai_cache.json")
HF_TOKEN = os.environ.get("HF_TOKEN", "").strip()
DATASET = os.environ.get("AROMA_DATASET", "").strip()
PASSWORD = os.environ.get("APP_PASSWORD", "").strip()
AI_MODELS = [m.strip() for m in (os.environ.get("AI_MODELS") or os.environ.get("AI_MODEL") or
              "deepseek-ai/DeepSeek-V3.1,Qwen/Qwen3-235B-A22B-Instruct-2507,moonshotai/Kimi-K2-Instruct,"
              "meta-llama/Llama-3.3-70B-Instruct").split(",") if m.strip()]
FRAGELLA_KEY = os.environ.get("FRAGELLA_KEY", "").strip()
FRAGELLA_LIMIT = int(os.environ.get("FRAGELLA_MONTHLY_LIMIT", "1000") or 1000)
FRAGELLA_BASE = "https://api.fragella.com/api/v1"
FG_FILE = os.path.join(DATA_DIR, "fragella_cache.json")
FG_USE = os.path.join(DATA_DIR, "fragella_usage.json")
AI_DAILY_LIMIT = int(os.environ.get("AI_DAILY_LIMIT", "40") or 40)
OWNER = os.environ.get("OWNER_NAME", "Anthony").strip() or "Anthony"
USERS_FILE = os.path.join(DATA_DIR, "users.json")
SESS_FILE = os.path.join(DATA_DIR, "sessions.json")
_fails = {}

_lock = threading.Lock()
_sync = {"timer": None, "last": "", "error": ""}
_ai_count = {"day": "", "n": 0}
EXTENDED_ON = os.environ.get("EXTENDED_DATA", "on").strip().lower() not in ("off", "0", "false", "no")
BUDGET_HOUSES = {"armaf", "lattafa", "lattafa perfumes", "afnan", "maison alhambra", "al haramain", "rasasi", "fragrance world",
                 "paris corner", "zimaya", "french avenue", "khadlaj", "ard al zaafaran", "dossier", "alexandria fragrances",
                 "al wataniah", "emper", "ajmal", "swiss arabian", "nabeel", "milestone perfumes", "orientica", "riiffs",
                 "fragrance du bois", "zara", "dua fragrances", "oakcha", "montagne parfums", "pendora scents", "gulf orchid",
                 "le chameau", "camara", "my perfumes", "ahmed al maghribi", "arabiyat", "khadlaj perfumes", "lattafa pride",
                 "spirit of kings", "pocket scents", "scentiment", "sawalef", "al fakhr", "niche 4 all", "emir", "mango",
                 "ard al khaleej", "fa paris", "maison asrar", "rayhaan", "gulf orchid", "al rehab", "kayali dupe",
                 "alhambra", "paris corner perfumes", "afnan perfumes", "lattafa perfumes", "rasasi perfumes"}
_EXT = {"recs": [], "by_id": {}, "keys": [], "loaded": False, "idf": {}, "nsets": {}}
NOTE_ADJ = {"madagascar", "madagascan", "sicilian", "calabrian", "italian", "indian", "haitian", "virginia", "virginian",
            "australian", "turkish", "bulgarian", "moroccan", "egyptian", "chinese", "bourbon", "black", "white", "red",
            "pink", "green", "sweet", "dry", "wild", "fresh", "mysore", "tahitian", "mexican", "absolute", "accord",
            "notes", "note", "essence", "oil", "extract", "of", "the", "and", "leaf", "leaves", "berries", "berry",
            "tree", "wood", "woods", "resin", "flower", "flowers", "blossom", "bean", "beans", "seed", "seeds", "pod",
            "brazilian", "french", "english", "russian", "japanese", "guatemalan", "ceylon", "java", "laotian",
            "cambodian", "indonesian", "somalian", "omani", "jamaican", "peruvian", "spanish", "tunisian", "florentine"}


# ---------------------------------------------------------------- storage
def _read(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:  # noqa: BLE001
        return default


def _write(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False)
    os.replace(tmp, path)


def pull_backup():
    """On start: bring back everyone's shelves, profiles and AI lookups from the private dataset."""
    if not (HF_TOKEN and DATASET):
        return "Backup off (add HF_TOKEN and AROMA_DATASET to keep shelves across restarts)."
    try:
        from huggingface_hub import snapshot_download
        snapshot_download(DATASET, repo_type="dataset", token=HF_TOKEN, local_dir=DATA_DIR, allow_patterns=["*.json"])
        n = len([f for f in os.listdir(DATA_DIR) if f.startswith("state_")])
        return f"Restored {n} shelf(s) from {DATASET}."
    except Exception as err:  # noqa: BLE001
        return f"Nothing restored yet ({str(err)[:120]})."


def _push_now():
    if not (HF_TOKEN and DATASET):
        return
    try:
        from huggingface_hub import HfApi
        api = HfApi(token=HF_TOKEN)
        api.create_repo(DATASET, repo_type="dataset", private=True, exist_ok=True)
        api.upload_folder(folder_path=DATA_DIR, repo_id=DATASET, repo_type="dataset", allow_patterns=["*.json"],
                          commit_message="Aroma Atlas: save")
        _sync["last"] = dt.datetime.now().strftime("%b %-d, %-I:%M %p")
        _sync["error"] = ""
    except Exception as err:  # noqa: BLE001
        _sync["error"] = str(err)[:200]


def push_soon(delay=8):
    """Back up a few seconds after the last change (several quick edits = one upload)."""
    if _sync["timer"]:
        _sync["timer"].cancel()
    t = threading.Timer(delay, _push_now)
    t.daemon = True
    _sync["timer"] = t
    t.start()


# ---------------------------------------------------------------- profiles
def ukey(name):
    return re.sub(r"[^a-z0-9]+", "-", (name or "").lower()).strip("-")[:32]


def _hash(pin, salt):
    import hashlib
    return hashlib.pbkdf2_hmac("sha256", str(pin).encode(), bytes.fromhex(salt), 120_000).hex()


def users():
    u = _read(USERS_FILE, None)
    if not isinstance(u, dict):
        u = {}
    if ukey(OWNER) not in u:                      # the owner's profile exists from the start; PIN set on first sign-in
        u[ukey(OWNER)] = {"name": OWNER, "salt": "", "pin": "", "share": True, "created": time.time()}
        _write(USERS_FILE, u)
    return u


def state_file(k):
    return os.path.join(DATA_DIR, f"state_{k}.json")


def default_state(k):
    seed = _read(os.path.join(HERE, "data", "seed_shelf.json"), {}) if k == ukey(OWNER) else {}
    return {"shelf": seed.get("shelf", []), "wishlist": seed.get("wishlist", []), "wears": [],
            "settings": {"place": "Birmingham, AL", "lat": 33.52, "lon": -86.80}, "updated": time.time()}


def load_state(k):
    st = _read(state_file(k), None)
    if not isinstance(st, dict):
        old = _read(STATE_FILE, None) if k == ukey(OWNER) else None      # shelf saved before profiles existed
        st = old if isinstance(old, dict) else default_state(k)
        _write(state_file(k), st)
    return st


def session_user(request):
    tok = request.headers.get("x-session", "")
    k = _read(SESS_FILE, {}).get(tok) if tok else None
    if not k or k not in users():
        raise HTTPException(401, "Sign in to your profile.")
    return k


# ---------------------------------------------------------------- extended dataset (Parfumo)
def _norm(t):
    import unicodedata
    t = unicodedata.normalize("NFKD", str(t or "")).encode("ascii", "ignore").decode().lower().replace("'", "")
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


_EXT_LOCK = threading.Lock()


def load_extended():
    if _EXT["loaded"]:
        return
    with _EXT_LOCK:                       # a second caller waits for the first load instead of seeing half the data
        if _EXT["loaded"]:
            return
        _load_extended_now()
        _EXT["loaded"] = True


def _load_extended_now():
    if FR_ON and os.path.exists(FR_FILE):            # the Fragrantica catalog (real votes) beats the Parfumo estimates
        try:
            fr_activate(*fr_read(FR_FILE), lock=False)
            return
        except Exception as err:  # noqa: BLE001
            print(f"Couldn't load the Fragrantica data ({err}); using Parfumo.")
    path = os.path.join(HERE, "data", "extended.json.gz")
    if not (EXTENDED_ON and os.path.exists(path)):
        _build_idf(_curated())
        return
    try:
        with gzip.open(path, "rt", encoding="utf-8") as f:
            recs = json.load(f)["fragrances"]
    except Exception as err:  # noqa: BLE001
        print(f"Couldn't load the extended data: {err}")
        return
    _set_ext(recs, "parfumo")
    print(f"Extended data: {len(recs)} fragrances.")


def _set_ext(recs, source):
    for r in recs:
        r["budget"] = is_budget(r["house"])
    _NS_CACHE.clear()
    _build_idf(recs + _curated())
    _EXT["recs"] = recs
    _EXT["by_id"] = {r["id"]: r for r in recs}
    _EXT["keys"] = [_norm(r["house"] + " " + r["name"]) for r in recs]
    _EXT["source"] = source
    _EXT.pop("pool", None)
    _EXT.pop("layer", None)
    _REC_CACHE.clear()


def is_budget(house):
    h_ = _norm(house)
    return any(h_ == b or h_.startswith(b + " ") for b in BUDGET_HOUSES)


def canon_note(n):
    w = [x for x in _norm(n).split() if x not in NOTE_ADJ]
    return " ".join(w) or _norm(n)


_NS_CACHE = {}


def note_set(r):
    rid = r.get("id")
    if rid and rid in _NS_CACHE:
        return _NS_CACHE[rid]
    ns = frozenset(canon_note(n) for v in (r.get("notes") or {}).values() for n in (v or []) if n)
    if rid and r.get("source") in ("parfumo", "curated", "fragrantica"):
        _NS_CACHE[rid] = ns
    return ns


def _build_idf(recs):
    import math
    df = {}
    for r in recs:
        for n in note_set(r):
            df[n] = df.get(n, 0) + 1
    N = max(1, len(recs))
    _EXT["idf"] = {n: math.log(N / (1 + c)) + 0.5 for n, c in df.items()}
    _EXT["idf_default"] = math.log(N) + 0.5      # a note nobody else has is as distinctive as it gets


def _idf(n):
    return _EXT["idf"].get(n, _EXT.get("idf_default", 8.0))


_CUR = {"list": None}


def _curated():
    if _CUR["list"] is None:
        _CUR["list"] = _read(os.path.join(HERE, "data", "fragrances.json"), {"fragrances": []})["fragrances"]
    return _CUR["list"]


def _ai_recs():
    return list({r["id"]: r for r in _read(AI_FILE, {}).values() if isinstance(r, dict) and r.get("id")}.values())


def search_all(q, limit=12):
    load_extended()
    toks = _norm(q).split()
    if not toks:
        return []
    hits = []
    for r in _curated() + _ai_recs():
        k = _norm(r["house"] + " " + r["name"])
        if all(t in k for t in toks):
            hits.append((0 if _norm(r["name"]).startswith(toks[0]) else 1, -1e9, r))
    cur = _FR.get("cur") or {}
    for k, r in zip(_EXT["keys"], _EXT["recs"]):
        if r["id"] in cur:
            continue                                   # the hand-checked version is already listed
        if all(t in k for t in toks):
            hits.append((2 if _norm(r["name"]).startswith(toks[0]) else 3, -(r.get("votes") or 0), r))
    hits.sort(key=lambda x: (x[0], x[1]))
    out, seen = [], set()
    for _, _, r in hits:
        key = _norm(r["house"] + " " + re.sub(r"\(.*?\)", "", r["name"]))
        if r.get("source") in ("parfumo", "fragrantica") and key in seen:
            continue
        seen.add(key)
        out.append(r)
        if len(out) >= limit:
            break
    return out


def find_extended(query):
    """Best Parfumo match for a typed 'House Name' — used before spending an AI lookup. Whole words only,
    and every word you typed (apart from the house) has to be in the name, so 'Angels' Share Paradis'
    never falls back to plain 'Angels' Share'."""
    load_extended()
    skip = {"777", "edp", "edt", "parfum", "eau", "de", "extrait", "the", "by", "perfume", "cologne", "for", "men", "him"}
    qt = _norm(query).split()
    if not qt or not _EXT["recs"]:
        return None
    qs = set(qt)
    best = None
    for r in _EXT["recs"]:
        bt = _norm(re.sub(r"\(.*?\)", "", r["name"])).split()
        if not bt or not set(bt) <= qs:
            continue
        ht = _norm(r["house"]).split()
        if ht and ht[0] == "by" and len(ht) > 1:      # "By Kilian" is typed as "Kilian"
            ht = ht[1:]
        if ht and ht[0] not in qs:
            continue
        rest = qs - set(bt) - set(ht) - skip
        if rest:
            continue
        has_notes = bool(r["notes"]["top"] or r["notes"]["heart"] or r["notes"]["base"])
        conc = ((r.get("concentration") or "") + " " + r["name"]).lower()
        score = (len(bt), has_notes, "parfum" in conc and "extrait" not in conc, r.get("votes") or 0)
        if best is None or score > best[0]:
            best = (score, r)
    return ((_FR.get("cur") or {}).get(best[1]["id"]) or best[1]) if best else None


def similar_to(target, limit=12):
    """Ranks every fragrance by how well it covers the target's DISTINCTIVE notes (oud, tobacco, saffron count far
    more than bergamot or musk) plus how close the accords are. Fragrances from the target's own house (flankers)
    and ones without a note list are skipped, so results are real alternatives, not lookalike names."""
    load_extended()
    if not _EXT["idf"]:
        _build_idf(_curated())
    cur = _FR.get("cur") or {}
    return _similar(target, _curated() + [r for r in _EXT["recs"] if r["id"] not in cur], limit)


def _similar(target, pool, limit=12, exclude=()):
    ta = target.get("accords") or {}
    tn = note_set(target)
    t_house = _norm(target.get("house"))
    na = sum(v * v for v in ta.values()) ** 0.5 or 1
    t_w = sum(_idf(n) for n in tn) or 1
    use_notes = len(tn) >= 3
    scored = []
    for r in pool:
        if r.get("id") == target.get("id") or _norm(r["house"]) == t_house or r.get("id") in exclude:
            continue
        rn = note_set(r)
        if use_notes and len(rn) < 3:
            continue
        shared = tn & rn
        if use_notes and len(shared) < 2:
            continue
        ra = r.get("accords") or {}
        dot = sum(v * ra.get(k, 0) for k, v in ta.items())
        cos = dot / (na * (sum(v * v for v in ra.values()) ** 0.5 or 1)) if dot else 0
        if use_notes:
            sw = sum(_idf(n) for n in shared)
            cover = sw / t_w                                     # how much of the target's character it has
            prec = sw / (sum(_idf(n) for n in rn) or 1)          # how little else it adds on top
            score = 0.45 * cover + 0.2 * prec + 0.35 * cos
        else:
            score = cos
        if score < 0.3:
            continue
        votes = r.get("votes") or 0
        if votes:
            score += 0.03 * min(1, (len(str(votes)) - 1) / 3)    # a little credit for well-known scents
        scored.append((score, r))
    scored.sort(key=lambda x: -x[0])
    out, seen = [], set()
    for sc, r in scored:
        key = _norm(r["house"] + " " + re.sub(r"\(.*?\)", "", r["name"]))
        if key in seen:
            continue
        seen.add(key)
        out.append({**r, "match": round(min(sc, 0.99), 3), "budget": bool(r.get("budget") or r.get("price") == "$"),
                    "shared": sorted(tn & note_set(r), key=lambda n: -_idf(n))[:4]})
        if len(out) >= limit:
            break
    return out


# ---------------------------------------------------------------- Fragrantica catalog (real community votes)
FR_ON = os.environ.get("FRAGRANTICA_DATA", "on").strip().lower() not in ("off", "0", "false", "no")
FR_FILE = os.path.join(DATA_DIR, "fragrantica.json.gz")
FR_KAGGLE = "ledecanteur/fragrantica-perfumes"
FR_MIRROR = os.environ.get("FRAGRANTICA_MIRROR",
                           "https://raw.githubusercontent.com/darrific/perf-content-studio/main/data/stats/").strip()
FR_REFRESH_DAYS = 60
_FR = {"status": "", "meta": {}, "sim": {}, "rev": {}, "busy": False, "match": {}}
FR_ACCORD = {"white floral": "floral", "yellow floral": "floral", "tuberose": "floral", "violet": "floral",
             "marine": "aquatic", "salty": "aquatic", "mineral": "aquatic", "herbal": "aromatic", "anis": "aromatic",
             "camphor": "aromatic", "conifer": "green", "terpenic": "green", "cannabis": "green",
             "coffee": "gourmand", "cacao": "gourmand", "chocolate": "gourmand", "milky": "vanilla", "lactonic": "vanilla",
             "soapy": "musky", "aldehydic": "fresh", "mossy": "earthy", "patchouli": "earthy", "clay": "earthy",
             "soft spicy": "warm spicy", "cinnamon": "warm spicy", "spice": "warm spicy", "rum": "boozy", "whiskey": "boozy",
             "wine": "boozy", "champagne": "boozy", "vodka": "boozy", "sake": "boozy", "alcohol": "boozy",
             "beeswax": "honey", "oriental": "amber", "nutty": "almond", "sour": "citrus", "bitter": "green",
             "savory": "earthy", "sand": "earthy", "coca cola": "sweet", "plastic": "metallic", "vinyl": "metallic",
             "rubber": "smoky", "gasoline": "smoky", "asphault": "smoky", "hot iron": "metallic", "oily": "earthy"}
_BODY_RX = re.compile(r"hair mist|body (?:spray|mist|lotion|wash|cream|oil)|deodorant|shower gel|after ?shave|\bsoap\b|candle|"
                      r"hand cream|home fragrance|room spray|diffuser", re.I)


def _names(v):
    out = []
    for n in v or []:
        nm = n.get("name") if isinstance(n, dict) else n
        if isinstance(nm, str) and nm.strip():
            out.append(nm.strip())
    return out


def _estimate_wear(acc, strong=False):
    """Same estimates the Parfumo data uses, for perfumes nobody has voted on yet."""
    light = sum(v for k, v in acc.items() if k in LIGHT_ACC)
    heavy = sum(v for k, v in acc.items() if k in HEAVY_ACC)
    ratio = light / (light + heavy) if light + heavy else 0.5
    seasons = (["spring", "summer"] if ratio > 0.65 else ["spring", "summer", "fall"] if ratio > 0.48
               else ["spring", "fall", "winter"] if ratio > 0.3 else ["fall", "winter"])
    time_ = ["day"] if ratio > 0.55 else ["night"] if ratio < 0.3 else ["day", "night"]
    occ = ["casual"]
    if ratio > 0.35 and acc.get("oud", 0) < 60 and acc.get("animalic", 0) < 50:
        occ.append("office")
    if heavy >= light * 0.8 or acc.get("floral", 0) >= 60:
        occ.append("date")
    if ratio < 0.5 and (acc.get("sweet", 0) + acc.get("gourmand", 0) + acc.get("vanilla", 0)) >= 90:
        occ.append("club")
    if any(acc.get(k, 0) >= 55 for k in ("woody", "amber", "leather", "powdery", "iris", "incense")):
        occ.append("formal")
    if ratio > 0.7:
        occ += ["gym", "outdoor"]
    lon = max(2, min(5, 3 + (ratio < 0.35) + strong - (ratio > 0.7)))
    proj = max(2, min(5, 3 + (heavy > 250) + strong - (ratio > 0.75)))
    return seasons, time_, occ, lon, proj


def _avg(x):
    """Raw dataset: {'average': 3.4, 'histogram': [...]}; the GitHub copy: 3.4."""
    if isinstance(x, dict):
        x = x.get("average", x.get("avg"))
    try:
        x = float(x)
    except Exception:  # noqa: BLE001
        return None
    return x if x > 0 else None


def _hist_votes(x):
    if isinstance(x, dict):
        for k in ("count", "votes", "total"):
            if isinstance(x.get(k), (int, float)):
                return int(x[k])
        return sum(int(b.get("count") or 0) for b in x.get("histogram") or [] if isinstance(b, dict))
    return 0


def _counts(d, keys):
    if not isinstance(d, dict):
        return {}
    out = {}
    for k in keys:
        v = d.get(k)
        if isinstance(v, dict):
            v = v.get("count", v.get("votes"))
        try:
            out[k] = max(0.0, float(v or 0))
        except Exception:  # noqa: BLE001
            out[k] = 0.0
    return out


def fr_compact(r):
    """One perfume from the Kaggle file (or the GitHub copy of it) -> an Aroma Atlas record. None = skip."""
    try:
        fid = int(r.get("id"))
    except Exception:  # noqa: BLE001
        return None
    name, house = str(r.get("name") or "").strip(), str(r.get("brand") or r.get("house") or "").strip()
    if not name or not house or _BODY_RX.search(name):
        return None
    acc = {}
    for i, a in enumerate(r.get("accords") or []):
        if isinstance(a, dict):
            nm, st = a.get("name"), a.get("strength", a.get("value", a.get("weight")))
        elif isinstance(a, (list, tuple)) and a:
            nm, st = a[0], (a[1] if len(a) > 1 else None)
        elif isinstance(a, str):
            nm, _, st = a.rpartition(":") if ":" in a else (a, "", None)
        else:
            continue
        k = _norm(nm)
        if not k:
            continue
        k = FR_ACCORD.get(k, k)
        try:
            w = int(round(float(st)))
        except Exception:  # noqa: BLE001
            w = max(40, 95 - i * 10)
        acc[k] = max(acc.get(k, 0), max(1, min(100, w)))
    n = r.get("notes") or {}
    if isinstance(n, dict) and ("tiered" in n or "flat" in n or "untiered" in n):
        t = n.get("tiered") or {}
        top, heart, base = _names(t.get("top")), _names(t.get("middle") or t.get("heart")), _names(t.get("base"))
        flat = _names(n.get("flat") or n.get("untiered"))
    else:
        n = n if isinstance(n, dict) else {}
        top, heart, base, flat = _names(n.get("top")), _names(n.get("heart") or n.get("middle")), _names(n.get("base")), _names(n.get("all"))
    if not (top or heart or base) and flat:
        heart = flat
    notes = {"top": top, "heart": heart, "base": base}
    has_notes = bool(top or heart or base)
    if not has_notes and len(acc) < 3:
        return None
    rating = _avg(r.get("rating"))
    votes = int(r.get("ratingVotes") or 0) or _hist_votes(r.get("rating"))
    year = r.get("year")
    try:
        year = int(year) if year else None
    except Exception:  # noqa: BLE001
        year = None
    if votes < 2 and not (year and year >= 2023):
        return None
    conc = str(r.get("concentration") or "")
    strong = bool(re.search(r"extrait|elixir|intense|absolu|parfum$|^parfum", (conc + " " + name).lower()))
    e_seas, e_time, occ, e_lon, e_proj = _estimate_wear(acc, strong)
    estimated = ["occasions"]
    sv = _counts(r.get("seasons"), ("spring", "summer", "autumn", "winter"))
    tot = sum(sv.values())
    if tot >= 3:
        mx = max(sv.values())
        seasons = [("fall" if s == "autumn" else s) for s in ("spring", "summer", "autumn", "winter") if sv[s] >= 0.6 * mx]
        season_votes = {("fall" if s == "autumn" else s): round(100 * sv[s] / tot) for s in sv}
    else:
        seasons, season_votes = e_seas, None
        estimated.append("seasons")
    dp = _counts(r.get("daypart"), ("day", "night"))
    if sum(dp.values()) >= 3:
        mx = max(dp.values())
        time_ = [k for k in ("day", "night") if dp[k] >= 0.6 * mx]
        daynight = {k: round(100 * dp[k] / sum(dp.values())) for k in dp}
    else:
        time_, daynight = e_time, None
        estimated.append("time")
    lon_avg, sil_avg = _avg(r.get("longevity")), _avg(r.get("sillage"))
    lon = max(1, min(5, round(lon_avg))) if lon_avg else e_lon
    proj = max(1, min(5, round(1 + (sil_avg - 1) * 1.6))) if sil_avg else e_proj
    if not lon_avg:
        estimated.append("longevity")
    if not sil_avg:
        estimated.append("projection")
    g = _norm(r.get("gender"))
    rec = {"id": f"fr-{fid}", "name": name, "house": house, "accords": acc, "notes": notes, "seasons": seasons or e_seas,
           "time": time_ or e_time, "occasions": occ, "longevity": lon, "projection": proj, "price": "",
           "source": "fragrantica", "estimated": estimated,
           "gender": "feminine" if g.startswith(("female", "women")) else "masculine" if g.startswith(("male", "men")) else "unisex"}
    if season_votes:
        rec["season_votes"] = season_votes
    if daynight:
        rec["daynight"] = daynight
    if lon_avg:
        rec["longevity_avg"] = round(lon_avg, 2)
    if sil_avg:
        rec["sillage_avg"] = round(sil_avg, 2)
    if rating:
        rec["rating"] = round(rating * 2, 2)          # 1–5 stars -> the 0–10 scale the app uses
        rec["votes"] = votes
    if year:
        rec["year"] = year
    if conc:
        rec["concentration"] = conc
    perf = _names(r.get("perfumers"))
    if perf:
        rec["perfumers"] = perf[:3]
    url = r.get("url") if isinstance(r.get("url"), str) and r["url"].startswith("http") else None
    rec["url"] = url or ("https://www.fragrantica.com/perfume/" + re.sub(r"[^A-Za-z0-9]+", "-", house).strip("-") + "/"
                         + re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-") + f"-{fid}.html")
    for k in ("image", "image_url", "img", "photo"):
        v = r.get(k)
        if isinstance(v, dict):
            v = v.get("url")
        if isinstance(v, str) and v.startswith("http"):
            rec["image"] = v
            break
    return rec


def fr_sim_of(r):
    """'This perfume reminds me of' votes -> [[fr id, agree, disagree], ...] (best first)."""
    sim = (r.get("similar") or {}).get("reminds_me_of") if isinstance(r.get("similar"), dict) else None
    out = []
    for t in sim or []:
        if not isinstance(t, dict):
            continue
        try:
            tid, up, down = int(t.get("id")), int(t.get("up_votes") or 0), int(t.get("down_votes") or 0)
        except Exception:  # noqa: BLE001
            continue
        if up >= 2 and up > down:
            out.append([tid, up, down])
    out.sort(key=lambda x: -(x[1] - x[2]))
    return out[:10]


def fr_build(records, source):
    recs, sim = [], {}
    for raw in records:
        rec = fr_compact(raw)
        if rec:
            recs.append(rec)
        s = fr_sim_of(raw)
        if s:
            sim[str(raw.get("id"))] = s
    keep = {r["id"][3:] for r in recs}
    sim = {k: [x for x in v if str(x[0]) in keep] for k, v in sim.items() if k in keep}
    sim = {k: v for k, v in sim.items() if v}
    meta = {"source": source, "built": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "count": len(recs),
            "crowd_dupes": bool(sim), "license": "Fragrantica catalog via Kaggle ledecanteur/fragrantica-perfumes (CC BY-NC-SA 4.0) — personal, non-commercial use"}
    return recs, sim, meta


def fr_write(path, recs, sim, meta):
    tmp = path + ".tmp"
    with gzip.open(tmp, "wt", encoding="utf-8") as f:
        json.dump({"meta": meta, "fragrances": recs, "sim": sim}, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, path)


def fr_read(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        d = json.load(f)
    return d["fragrances"], d.get("sim") or {}, d.get("meta") or {}


def _jsonl_lines(path):
    import zipfile
    if zipfile.is_zipfile(path):
        z = zipfile.ZipFile(path)
        member = next((m for m in z.namelist() if m.endswith("perfumes.jsonl")), None) or \
            next((m for m in z.namelist() if m.endswith(".jsonl")), None)
        if not member:
            raise RuntimeError("the Kaggle download has no perfumes.jsonl inside")
        import io
        with z.open(member) as fh:
            for line in io.TextIOWrapper(fh, encoding="utf-8"):
                yield line
        return
    with open(path, "rb") as fh:
        magic = fh.read(2)
    opener = gzip.open if magic == b"\x1f\x8b" else open
    with opener(path, "rt", encoding="utf-8") as fh:
        yield from fh


def _parse_lines(lines):
    for line in lines:
        line = line.strip()
        if line:
            try:
                yield json.loads(line)
            except Exception:  # noqa: BLE001
                continue


def kaggle_ready():
    return bool((os.environ.get("KAGGLE_KEY") or os.environ.get("KAGGLE_API_TOKEN") or "").strip())


def kaggle_download(dst):
    """Downloads perfumes.jsonl (the file with the 'reminds me of' votes) with your free Kaggle token."""
    import requests
    user = os.environ.get("KAGGLE_USERNAME", "").strip()
    key = (os.environ.get("KAGGLE_KEY") or os.environ.get("KAGGLE_API_TOKEN") or "").strip()
    kw = {"headers": {"Authorization": f"Bearer {key}"}} if key.startswith("KGAT_") or not user else {"auth": (user, key)}
    base = f"https://www.kaggle.com/api/v1/datasets/download/{FR_KAGGLE}"
    last = ""
    for url in (base + "/perfumes.jsonl", base):
        try:
            with requests.get(url, stream=True, timeout=120, **kw) as r:
                if r.status_code in (401, 403):
                    raise RuntimeError("Kaggle rejected the token — check KAGGLE_USERNAME and KAGGLE_KEY")
                if not r.ok:
                    last = f"Kaggle answered {r.status_code}"
                    continue
                with open(dst, "wb") as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
            return dst
        except RuntimeError:
            raise
        except Exception as err:  # noqa: BLE001
            last = str(err)[:160]
    raise RuntimeError(last or "Kaggle download failed")


def mirror_records():
    """The same catalog's votes (no 'reminds me of' votes) from a public GitHub copy — no account needed."""
    import requests
    s = requests.Session()
    meta = s.get(FR_MIRROR + "meta.json", timeout=30).json()
    for i in range(int(meta.get("shards") or 512)):
        for _ in range(3):
            try:
                r = s.get(f"{FR_MIRROR}{i}.json", timeout=60)
                r.raise_for_status()
                yield from r.json().values()
                break
            except Exception:  # noqa: BLE001
                time.sleep(2)
        else:
            raise RuntimeError(f"couldn't download part {i} of the GitHub copy")


def fr_activate(recs, sim, meta, lock=True):
    def go():
        rev = {}
        for k, lst in sim.items():
            for tid, up, down in lst:
                rev.setdefault(str(tid), []).append([int(k), up, down])
        _FR.update(sim=sim, rev=rev, meta=meta, match={})
        _FR.pop("by_name", None)
        _set_ext(recs, "fragrantica")
        fr_enrich_curated()
        _EXT["loaded"] = True
        _FR["status"] = f"Fragrantica catalog: {len(recs):,} perfumes with real votes" + \
                        ("" if meta.get("crowd_dupes") else " (no crowd dupe votes — add a Kaggle token for those)")
        print(_FR["status"])
    if lock:
        with _EXT_LOCK:
            go()
    else:
        go()


def fr_find(target):
    """The catalog entry for a fragrance from another source (curated list, Fragella, AI) — exact house + name."""
    if not target:
        return None
    rid = str(target.get("id") or "")
    if rid.startswith("fr-"):
        return _EXT["by_id"].get(rid)
    if target.get("fr_id"):
        return _EXT["by_id"].get(target["fr_id"])
    if _EXT.get("source") != "fragrantica":
        return None
    k = _key_of(target)
    if k in _FR["match"]:
        return _EXT["by_id"].get(_FR["match"][k])
    if "by_name" not in _FR:
        idx = {}
        for r in _EXT["recs"]:
            idx.setdefault(_norm(r["name"]), []).append(r)
        _FR["by_name"] = idx
    name = _norm(re.sub(r"\(.*?\)", "", target.get("name") or ""))
    house = _norm(target.get("house")).replace("by ", "", 1) if _norm(target.get("house")).startswith("by ") else _norm(target.get("house"))
    hw = house.split()[:1]
    best = None
    for r in _FR["by_name"].get(name, []):
        rh = _norm(r["house"])
        rh = rh[3:] if rh.startswith("by ") else rh
        if hw and not (rh.startswith(hw[0]) or hw[0] in rh.split() or house.startswith(rh.split()[0] if rh else "~")):
            continue
        sc = r.get("votes") or 0
        if best is None or sc > best[0]:
            best = (sc, r)
    _FR["match"][k] = best[1]["id"] if best else None
    return best[1] if best else None


FR_ALIAS = {"tom-ford-ombre-leather": "fr-50239", "dior-dior-homme-intense": "fr-13016", "chanel-bleu-de-chanel-edp": "fr-25967",
            "emporio-armani-stronger-with-you": "fr-45258", "prada-luna-rossa-carbon": "fr-43402",
            "valentino-born-in-roma-uomo-intense": "fr-78740", "paco-rabanne-1-million": "fr-3747", "xerjoff-naxos": "fr-30529",
            "xerjoff-casamorati-lira": "fr-11801"}     # curated names that Fragrantica spells differently


def fr_enrich_curated():
    """The hand-curated list keeps its checked notes and clone links, but takes the catalog's real votes."""
    _FR["cur"] = {}
    for c in _curated():
        m = _EXT["by_id"].get(FR_ALIAS.get(c["id"], "")) or fr_find({"name": c["name"], "house": c["house"], "id": c["id"]})
        if not m:
            continue
        c["fr_id"] = m["id"]
        _FR["cur"][m["id"]] = c
        for k in ("season_votes", "daynight", "longevity_avg", "sillage_avg", "rating", "votes", "url", "perfumers"):
            if k in m:
                c[k] = m[k]
        for k in ("seasons", "time", "longevity", "projection"):
            if k not in (m.get("estimated") or []):
                c[k] = m[k]
        if m.get("year") and not c.get("year"):
            c["year"] = m["year"]
        c["crowd"] = True


def crowd_similar(target, limit=12):
    """People's 'reminds me of' votes, both ways: what this one reminds people of, and what reminds people of it."""
    m = fr_find(target)
    if not m or not (_FR["sim"] or _FR["rev"]):
        return []
    fid = m["id"][3:]
    agree = {}
    for tid, up, down in _FR["sim"].get(fid, []):
        agree[tid] = agree.get(tid, 0) + (up - down)
    for sid, up, down in _FR["rev"].get(fid, []):
        agree[sid] = agree.get(sid, 0) + (up - down)
    t_house = _norm(m["house"])
    out = []
    for tid, n in sorted(agree.items(), key=lambda kv: -kv[1]):
        r = _FR.get("cur", {}).get(f"fr-{tid}") or _EXT["by_id"].get(f"fr-{tid}")
        if not r or n < 2 or _norm(r["house"]) == t_house or r.get("id") == target.get("id"):
            continue
        import math
        shared = sorted(note_set(m) & note_set(r), key=lambda x: -_idf(x))[:4]
        out.append({**r, "match": round(min(0.99, 0.62 + 0.13 * math.log10(1 + n)), 3), "crowd": n, "via": "crowd",
                    "budget": bool(r.get("budget")), "shared": shared})
        if len(out) >= limit:
            break
    return out


def fr_prepare():
    """Background job at start: use the saved catalog, or fetch it from your private dataset, or build it."""
    if not FR_ON or _FR["busy"]:
        return
    _FR["busy"] = True
    try:
        have = os.path.exists(FR_FILE)
        if not have and HF_TOKEN and DATASET:
            try:
                from huggingface_hub import hf_hub_download
                hf_hub_download(DATASET, "fragrantica.json.gz", repo_type="dataset", token=HF_TOKEN, local_dir=DATA_DIR)
                have = os.path.exists(FR_FILE)
                if have:
                    _FR["status"] = "Loaded the saved Fragrantica catalog from your private dataset."
                    fr_activate(*fr_read(FR_FILE))
            except Exception:  # noqa: BLE001
                have = False
        meta = _FR.get("meta") or {}
        age = 0
        if have and meta.get("built"):
            try:
                age = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(meta["built"])).days
            except Exception:  # noqa: BLE001
                age = 0
        upgrade = have and kaggle_ready() and not meta.get("crowd_dupes")     # a token was added after a GitHub build
        if have and not upgrade and not (kaggle_ready() and age > FR_REFRESH_DAYS):
            return
        recs = sim = None
        if kaggle_ready():
            _FR["status"] = "Downloading the Fragrantica catalog from Kaggle…"
            tmp = os.path.join(DATA_DIR, "kaggle_download.tmp")
            try:
                kaggle_download(tmp)
                _FR["status"] = "Building the Fragrantica catalog…"
                recs, sim, meta = fr_build(_parse_lines(_jsonl_lines(tmp)), "kaggle")
            except Exception as err:  # noqa: BLE001
                _FR["status"] = f"Kaggle download failed ({str(err)[:140]})."
                print(_FR["status"])
            finally:
                if os.path.exists(tmp):
                    os.remove(tmp)
        if recs is None and not have:
            _FR["status"] = "Downloading the Fragrantica votes from GitHub…"
            try:
                recs, sim, meta = fr_build(mirror_records(), "github")
            except Exception as err:  # noqa: BLE001
                _FR["status"] = f"Couldn't get the Fragrantica catalog ({str(err)[:140]}); using Parfumo."
                print(_FR["status"])
                return
        if not recs:
            return
        fr_write(FR_FILE, recs, sim, meta)
        fr_activate(recs, sim, meta)
        if HF_TOKEN and DATASET:
            try:
                from huggingface_hub import HfApi
                api = HfApi(token=HF_TOKEN)
                api.create_repo(DATASET, repo_type="dataset", private=True, exist_ok=True)
                api.upload_file(path_or_fileobj=FR_FILE, path_in_repo="fragrantica.json.gz", repo_id=DATASET,
                                repo_type="dataset", commit_message="Aroma Atlas: Fragrantica catalog")
            except Exception as err:  # noqa: BLE001
                print(f"Couldn't save the catalog to the dataset: {err}")
    finally:
        _FR["busy"] = False


# ---------------------------------------------------------------- layering data
def layering_matrix():
    """How much more often two accords show up together in WELL-RATED perfumes than chance would predict.
    Perfumers combine accords that work; this is the closest free data to 'does A layer well with B'."""
    if "layer" in _EXT:
        return _EXT["layer"]
    load_extended()
    import math
    recs = [r for r in _EXT["recs"] if (r.get("votes") or 0) >= 50 and r.get("accords")]
    if len(recs) < 500:
        _EXT["layer"] = {"pairs": {}, "n": 0}
        return _EXT["layer"]
    one, two, rate = {}, {}, {}
    mean = sum(crowd10(r) or 7.4 for r in recs) / len(recs)
    for r in recs:
        top = [k for k, v in sorted(r["accords"].items(), key=lambda kv: -kv[1])[:5] if v >= 35]
        c = crowd10(r) or mean
        for a in top:
            one[a] = one.get(a, 0) + 1
        for i in range(len(top)):
            for j in range(i + 1, len(top)):
                k = "|".join(sorted((top[i], top[j])))
                two[k] = two.get(k, 0) + 1
                rate[k] = rate.get(k, 0) + c
    N = len(recs)
    pairs = {}
    for k, n in two.items():
        if n < 25:
            continue
        a, b = k.split("|")
        lift = N * n / (one[a] * one[b])
        bonus = rate[k] / n - mean                     # do perfumes that combine them rate higher than average?
        pairs[k] = round(max(0.05, min(0.95, 0.5 + 0.17 * math.log2(lift) + 0.35 * bonus)), 3)
    _EXT["layer"] = {"pairs": pairs, "n": N, "source": _EXT.get("source")}
    return _EXT["layer"]


# ---------------------------------------------------------------- spray requests between friends
REQ_FILE = os.path.join(DATA_DIR, "requests.json")


def _requests():
    v = _read(REQ_FILE, [])
    return v if isinstance(v, list) else []


# ---------------------------------------------------------------- barcode lookup
BAR_FILE = os.path.join(DATA_DIR, "barcodes.json")
UPC_ON = os.environ.get("UPCITEMDB", "on").strip().lower() not in ("off", "0", "false", "no")
_PROD_STOP = {"eau", "de", "du", "parfum", "toilette", "edp", "edt", "spray", "vaporisateur", "natural", "ml", "oz", "fl",
              "for", "men", "women", "man", "woman", "him", "her", "by", "cologne", "perfume", "fragrance", "new", "sealed",
              "box", "boxed", "pour", "homme", "femme", "unisex", "tester", "the", "and", "with", "authentic", "original",
              "100ml", "50ml", "30ml", "oz.", "concentree", "vapo"}


def barcode_product(code):
    """Product name + brand for a barcode: Open Beauty Facts (open data), then upcitemdb's free trial API."""
    import requests
    hdr = {"User-Agent": "AromaAtlas/1.0 (personal fragrance app)"}
    for host in ("world.openbeautyfacts.org", "world.openfoodfacts.org"):
        try:
            j = requests.get(f"https://{host}/api/v2/product/{code}.json",
                             params={"fields": "product_name,brands,quantity,generic_name"}, headers=hdr, timeout=12).json()
            p = j.get("product") or {}
            if j.get("status") == 1 and (p.get("product_name") or p.get("generic_name")):
                return {"name": p.get("product_name") or p.get("generic_name"), "brand": (p.get("brands") or "").split(",")[0].strip(),
                        "size": p.get("quantity") or "", "source": "Open Beauty Facts" if "beauty" in host else "Open Food Facts"}
        except Exception:  # noqa: BLE001
            pass
    if UPC_ON:
        try:
            r = requests.get("https://api.upcitemdb.com/prod/trial/lookup", params={"upc": code}, headers=hdr, timeout=12)
            if r.status_code == 429:
                return {"error": "The free barcode lookup is out of searches for today — search by name instead."}
            it = (r.json().get("items") or [None])[0]
            if it and it.get("title"):
                return {"name": it["title"], "brand": it.get("brand") or "", "size": it.get("size") or "", "source": "UPCitemdb"}
        except Exception:  # noqa: BLE001
            pass
    return None


def match_product(name, brand, limit=6):
    """'Armaf Club De Nuit Intense Man Eau de Toilette 105ml' -> the best catalog matches."""
    load_extended()
    q = [t for t in _norm(f"{brand} {name}").split() if t not in _PROD_STOP and not re.fullmatch(r"\d+(ml|oz)?", t)]
    if not q:
        return []
    qs = set(q)
    bw = _norm(brand).split()[:1] or q[:1]
    scored = []
    for r in _curated() + _EXT["recs"]:
        hk = _norm(r["house"])
        if bw and not (hk.startswith(bw[0]) or bw[0] in hk.split()):
            continue
        nt = [t for t in _norm(re.sub(r"\(.*?\)", "", r["name"])).split() if t not in _PROD_STOP]
        if not nt:
            continue
        hit = sum(1 for t in nt if t in qs)
        if hit < max(1, len(nt) - 1):
            continue
        sc = hit / len(nt) + 0.15 * hit - 0.08 * len(qs - set(nt) - set(hk.split())) + (0.3 if r.get("source") == "curated" else 0) \
            + 0.05 * min(4, len(str(r.get("votes") or 0)))
        scored.append((sc, r))
    scored.sort(key=lambda x: -x[0])
    out, seen = [], set()
    for _, r in scored:
        k = _key_of(r)
        if k in seen:
            continue
        seen.add(k)
        out.append(slim(r))
        if len(out) >= limit:
            break
    return out


# ---------------------------------------------------------------- taste, gaps & recommendations
LIGHT_ACC ={"citrus", "fresh", "aquatic", "green", "aromatic", "tea", "lavender", "fresh spicy", "ozonic", "metallic"}
HEAVY_ACC = {"amber", "vanilla", "sweet", "gourmand", "balsamic", "tobacco", "oud", "leather", "smoky", "animalic",
             "warm spicy", "honey", "boozy", "incense", "caramel", "cherry"}
POLARIZING = {"animalic": 1.0, "oud": 0.7, "smoky": 0.6, "leather": 0.5, "earthy": 0.5, "metallic": 0.6, "incense": 0.4,
              "cherry": 0.4, "coconut": 0.35, "powdery": 0.3, "iris": 0.3, "boozy": 0.15}
MASS = {"fresh": 1, "citrus": 1, "aromatic": 1, "vanilla": 1, "amber": 1, "woody": .9, "fresh spicy": 1, "lavender": .9,
        "sweet": .8, "warm spicy": .8, "fruity": .7, "musky": .7, "gourmand": .6}


def _acc(r, *keys):
    """Strength of the strongest of these accords — but only if it's one of the scent's top 3 (so a stray sea-salt note
    doesn't make a chocolate cologne 'aquatic')."""
    a = r.get("accords") or {}
    top3 = {k for k, _ in sorted(a.items(), key=lambda kv: -kv[1])[:3]}
    return max([a.get(k, 0) for k in keys if k in top3] or [0])


FEM_RX = re.compile(r"\b(femme|woman|women|her|she|mademoiselle|donna|lady|ladies|girl|elle|feminin[ea]?|fleur|pour elle|"
                    r"for her|madame|miss)\b", re.I)
MASC_RX = re.compile(r"\b(homme|man|men|him|uomo|pour lui|for him|masculin|gentleman|monsieur|male)\b", re.I)


def gender_of(r):
    g = r.get("gender")
    if g in ("masculine", "feminine", "unisex"):
        return g
    n = r.get("name") or ""
    if FEM_RX.search(n):
        return "feminine"
    if MASC_RX.search(n):
        return "masculine"
    a = r.get("accords") or {}
    if max(a.get("floral", 0), a.get("rose", 0), a.get("powdery", 0)) >= 85 and a.get("woody", 0) < 60:
        return "feminine"
    return "unisex"


def gender_pref(state):
    pref = (state.get("settings") or {}).get("rec_for") or "auto"
    if pref in ("masculine", "feminine", "all"):
        return pref
    gs = [gender_of(r) for r in (_item_rec(i) for i in state.get("shelf") or []) if r]
    m, f = gs.count("masculine"), gs.count("feminine")
    if m >= 2 * max(1, f):
        return "masculine"
    if f >= 2 * max(1, m):
        return "feminine"
    return "all"


def gender_ok(r, pref):
    g = gender_of(r)
    return pref == "all" or g == "unisex" or g == pref


def _light_ratio(r):
    a = r.get("accords") or {}
    light = sum(v for k, v in a.items() if k in LIGHT_ACC)
    heavy = sum(v for k, v in a.items() if k in HEAVY_ACC)
    return light / (light + heavy) if light + heavy else 0.5


def _has(r, field, val):
    return val in (r.get(field) or [])


GAPS = [  # key, title, why-it-matters, match(r) -> 0..1
    ("fresh_summer", "Fresh for hot days", "citrus, aquatic or green scents that hold up in heat",
     lambda r: (min(1, _light_ratio(r) / 0.6) * (1 if _has(r, "seasons", "summer") else 0.4))),
    ("office", "Quiet office scent", "clean and close to the skin, safe around coworkers",
     lambda r: (1 if _has(r, "occasions", "office") else 0.3) * (1 if (r.get("projection") or 3) <= 3 else 0.35)
     * (0.3 if _acc(r, "oud", "animalic") >= 50 else 1) * (0.6 if _acc(r, "sweet", "gourmand") >= 85 else 1)),
    ("gourmand", "Cozy gourmand", "vanilla, caramel or coffee warmth for cold nights",
     lambda r: _acc(r, "vanilla", "gourmand", "caramel", "honey", "sweet") / 100 * (1 if _has(r, "seasons", "winter") or _has(r, "seasons", "fall") else 0.5)),
    ("dark", "Dark & smoky", "oud, incense, leather or tobacco depth",
     lambda r: _acc(r, "oud", "smoky", "incense", "leather", "tobacco") / 100),
    ("aquatic", "Clean aquatic", "marine, salty and airy — the after-shower feeling",
     lambda r: _acc(r, "aquatic", "ozonic") / 100),
    ("spicy_evening", "Spicy evening", "warm cinnamon, cardamom and amber for nights out",
     lambda r: _acc(r, "warm spicy", "amber") / 100 * (1 if _has(r, "time", "night") else 0.6)),
    ("woody", "Woody signature", "an easy all-season wood you can wear anywhere",
     lambda r: _acc(r, "woody", "earthy") / 100 * min(1, len(r.get("seasons") or []) / 3)),
    ("green", "Green & aromatic", "herbs, lavender or tea — fresh without being sweet",
     lambda r: _acc(r, "green", "aromatic", "lavender", "tea") / 100 * (0.5 if _acc(r, "sweet", "vanilla") >= 70 else 1)),
    ("floral", "Floral or powdery", "rose, iris or white florals for something different",
     lambda r: _acc(r, "floral", "rose", "iris", "powdery") / 100),
    ("fruity", "Fruity crowd-pleaser", "juicy fruit that gets noticed",
     lambda r: _acc(r, "fruity", "tropical") / 100),
    ("formal", "Formal & weddings", "polished and refined for dressed-up events",
     lambda r: (1 if _has(r, "occasions", "formal") else 0.2) * (1 if 2 <= (r.get("projection") or 3) <= 4 else 0.6)),
]
GAP_ORDER = ["fresh_summer", "office", "gourmand", "dark", "aquatic", "spicy_evening", "woody", "green", "formal", "floral", "fruity"]


def crowd10(r):
    v = r.get("rating")
    try:
        v = float(v)
    except Exception:  # noqa: BLE001
        return None
    return v * 2 if v <= 5 else v


def crowd_adj(r):
    """Crowd rating pulled toward average when few people voted (8.9 from 25 votes isn't 8.9 from 2,000)."""
    c = crowd10(r)
    if c is None:
        return None
    v = r.get("votes")
    if not v:
        return c
    return (c * v + 7.4 * 120) / (v + 120)


def blind_safety(r):
    """0..10 — same idea as the app's blind-buy rating, used to keep risky picks out of recommendations."""
    s = 5.5
    c = crowd_adj(r)
    if c is not None:
        s += max(-2, min(2, (c - 7.4) * 1.6))
    else:
        s += 1.2 if r.get("source") == "curated" else 0
    s += {1: -0.6, 2: 0, 3: 0.5, 4: 0.8}.get(len(r.get("seasons") or []), 0)
    if len(r.get("time") or []) == 2:
        s += 0.3
    a = r.get("accords") or {}
    s -= min(2.5, sum(max(0, a.get(k, 0) - 40) / 60 * w * 1.6 for k, w in POLARIZING.items()))
    s += min(1.2, sum(min(85, a.get(k, 0)) * w for k, w in MASS.items()) / 330)
    return max(1, min(10, s))


def _item_rec(i):
    if not isinstance(i, dict):
        return None
    if i.get("rec"):
        return i["rec"]
    if i.get("ref"):
        return next((c for c in _curated() if c["id"] == i["ref"]), None) or _EXT["by_id"].get(i["ref"])
    return None


def _key_of(r):
    return _norm((r.get("house") or "") + " " + re.sub(r"\(.*?\)", "", r.get("name") or ""))


def taste_vector(shelf_items, wears):
    worn = {}
    for w in wears or []:
        worn[w.get("id")] = worn.get(w.get("id"), 0) + 1
    vec = {}
    for i in shelf_items:
        r = _item_rec(i)
        if not r:
            continue
        wt = 1.0 + (0.45 * ((i.get("rating") or 3) - 3)) + 0.12 * min(10, worn.get(r.get("id"), 0))
        for k, v in (r.get("accords") or {}).items():
            vec[k] = vec.get(k, 0) + v * max(0.2, wt)
    top = max(vec.values() or [1])
    return {k: round(v / top * 100) for k, v in sorted(vec.items(), key=lambda kv: -kv[1])}


def _cos(a, b):
    dot = sum(v * b.get(k, 0) for k, v in a.items())
    if not dot:
        return 0.0
    return dot / ((sum(v * v for v in a.values()) ** 0.5) * (sum(v * v for v in b.values()) ** 0.5))


def rec_pool():
    load_extended()
    if "pool" not in _EXT:
        cur = _FR.get("cur") or {}
        pop = [r for r in _EXT["recs"] if (r.get("votes") or 0) >= 25 and (r.get("rating") or 0) >= 7
               and len(note_set(r)) >= 3 and r["id"] not in cur]
        _EXT["pool"] = _curated() + pop
    return _EXT["pool"]


def slim(r, **extra):
    keep = ("id", "name", "house", "price", "accords", "notes", "seasons", "time", "occasions", "longevity", "projection",
            "source", "rating", "votes", "year", "image", "budget", "inspired_by", "blurb", "url", "estimated", "concentration",
            "gender", "purchase_url", "price_usd", "season_votes", "daynight", "longevity_avg", "sillage_avg", "perfumers",
            "fr_id", "crowd")
    out = {k: r[k] for k in keep if k in r}
    out.update(extra)
    return out


_REC_CACHE = {}


def recommend(state, budget_only=False):
    shelf = state.get("shelf") or []
    wish = state.get("wishlist") or []
    owned = [r for r in (_item_rec(i) for i in shelf) if r]
    owned_ids = {r.get("id") for r in owned}
    owned_keys = {_key_of(r) for r in owned} | {_key_of(r) for r in (_item_rec(i) for i in wish) if r}
    sig = json.dumps([sorted(owned_ids, key=str), [(i.get("rating"), i.get("uid")) for i in shelf],
                      len(state.get("wears") or []), len(wish), budget_only], sort_keys=True, default=str)
    hit = _REC_CACHE.get(sig)
    if hit and time.time() - hit[0] < 1800:
        return hit[1]
    pool = rec_pool()
    taste = taste_vector(shelf, state.get("wears"))
    owned_sets = [note_set(r) for r in owned if len(note_set(r)) >= 3]

    pref = gender_pref(state)

    def fresh(r):
        if r.get("id") in owned_ids or _key_of(r) in owned_keys or not gender_ok(r, pref):
            return False
        ns = note_set(r)
        if ns and any(len(ns & o) / max(1, len(ns | o)) > 0.6 for o in owned_sets):   # basically a bottle you have
            return False
        return not budget_only or r.get("budget") or r.get("price") == "$"

    def quality(r):
        import math
        votes = r.get("votes") or 0
        yr = r.get("year") or 0
        try:
            yr = int(yr)
        except Exception:  # noqa: BLE001
            yr = 0
        return (blind_safety(r) + 1.4 * _cos(taste, r.get("accords") or {})
                + (1.2 if r.get("source") == "curated" else 0)
                + 0.55 * min(3, math.log10(votes + 1))                      # well-known beats obscure
                - (1.2 if 0 < yr < 1995 else 0.4 if 0 < yr < 2008 else 0))   # modern, easy to find

    gaps = []
    for key, title, why, fn in GAPS:
        have = [r for r in owned if fn(r) >= 0.6]
        gaps.append({"key": key, "title": title, "why": why, "count": len(have),
                     "have": [r.get("name") for r in have[:3]]})
    gaps.sort(key=lambda g: (min(g["count"], 2), GAP_ORDER.index(g["key"])))
    fns = {k: f for k, _, _, f in GAPS}
    out_gaps = []
    for g in gaps[:5]:
        if g["count"] >= 2:
            continue
        fn = fns[g["key"]]
        cands = sorted((r for r in pool if fn(r) >= 0.65 and fresh(r)), key=lambda r: -(quality(r) + 1.5 * fn(r)))
        items, houses = [], set()
        for r in cands:
            hk = _norm(r["house"])
            if hk in houses:
                continue
            houses.add(hk)
            items.append(slim(r, safety=round(blind_safety(r), 1)))
            if len(items) >= 8:
                break
        if items:
            out_gaps.append({**g, "items": items})

    loves = []
    worn = {}
    for w in state.get("wears") or []:
        worn[w.get("id")] = worn.get(w.get("id"), 0) + 1
    favs = sorted((i for i in shelf if _item_rec(i) and len(note_set(_item_rec(i))) >= 3),
                  key=lambda i: -((i.get("rating") or 3) * 2 + min(6, worn.get(_item_rec(i).get("id"), 0))))
    for i in favs[:2]:
        r = _item_rec(i)
        sims = sorted([x for x in _similar(r, pool, 40) if fresh(x)], key=lambda x: -(x["match"] * 6 + quality(x) * 0.25))
        if sims:
            loves.append({"fav": {"id": r.get("id"), "name": r.get("name")},
                          "items": [slim(x, match=x["match"], shared=x.get("shared"), safety=round(blind_safety(x), 1)) for x in sims[:8]]})

    budget = []
    for i in wish[:4]:
        r = _item_rec(i)
        if not r or r.get("budget") or r.get("price") in ("$", "$$") or len(note_set(r)) < 3:
            continue
        sims = [x for x in _similar(r, pool, 40) if (x.get("budget") or x.get("price") == "$") and x.get("id") not in owned_ids][:6]
        if sims:
            budget.append({"for": {"id": r.get("id"), "name": r.get("name")},
                           "items": [slim(x, match=x["match"], shared=x.get("shared")) for x in sims]})

    tv = [[k, v] for k, v in list(taste.items())[:8]]
    res = {"taste": tv, "gaps": out_gaps, "coverage": gaps, "loves": loves, "budget": budget, "for": pref}
    _REC_CACHE[sig] = (time.time(), res)
    if len(_REC_CACHE) > 200:
        _REC_CACHE.pop(next(iter(_REC_CACHE)))
    return res


def browse(accord="", season="", budget_only=False, limit=24, pref="all"):
    pool = rec_pool()
    acc = _norm(accord)
    out = []
    for r in pool:
        a = r.get("accords") or {}
        if acc and a.get(acc, 0) < 70:
            continue
        if season and season not in (r.get("seasons") or []):
            continue
        if budget_only and not (r.get("budget") or r.get("price") == "$"):
            continue
        if not gender_ok(r, pref):
            continue
        import math
        c = crowd_adj(r) or (8.0 if r.get("source") == "curated" else 7)
        score = c + 0.45 * min(3, math.log10((r.get("votes") or 0) + 1)) + (0.8 if r.get("source") == "curated" else 0)
        out.append((score, r))
    out.sort(key=lambda x: -x[0])
    seen, res = set(), []
    for _, r in out:
        k = _key_of(r)
        if k in seen:
            continue
        seen.add(k)
        res.append(slim(r, safety=round(blind_safety(r), 1)))
        if len(res) >= limit:
            break
    return res


# ---------------------------------------------------------------- app icons (home-screen) — fetched on first start
ASSETS = ["static/apple-touch-icon.png", "static/icon-512.png", "static/icon-192.png", "static/manifest.webmanifest",
          "static/sw.js"]


def ensure_assets():
    """The Space's app.py only knows the original file list, so newer files are fetched here."""
    missing = [a for a in ASSETS if a.endswith(".js") or not os.path.exists(os.path.join(HERE, a))]   # the offline script always refreshes
    if not missing:
        return
    try:
        import requests
        base = f"https://raw.githubusercontent.com/{os.environ.get('AROMA_REPO', 'AromaAtlas/pythia')}/main/" \
               f"{os.environ.get('AROMA_PATH', 'aroma-atlas')}/"
        for a in missing:
            r = requests.get(base + a, timeout=20)
            if r.ok:
                os.makedirs(os.path.dirname(os.path.join(HERE, a)), exist_ok=True)
                with open(os.path.join(HERE, a), "wb") as f:
                    f.write(r.content)
    except Exception as err:  # noqa: BLE001
        print(f"Couldn't fetch app icons: {err}")


# ---------------------------------------------------------------- Fragella (current data, optional)
FG_ACCORD = {"white floral": "floral", "yellow floral": "floral", "tuberose": "floral", "violet": "floral",
             "marine": "aquatic", "salty": "aquatic", "ozonic": "ozonic", "herbal": "aromatic", "coffee": "gourmand",
             "cacao": "gourmand", "chocolate": "gourmand", "lactonic": "vanilla", "soapy": "musky", "mossy": "earthy",
             "patchouli": "earthy", "cinnamon": "warm spicy", "rum": "boozy", "whiskey": "boozy", "beeswax": "honey",
             "oriental": "amber", "spicy": "warm spicy", "nutty": "almond", "tropical": "tropical", "anis": "aromatic",
             "fresh": "fresh", "citrus": "citrus"}
FG_LEVEL = {"dominant": 100, "prominent": 80, "moderate": 62, "subtle": 45, "light": 45}


def _fg_usage():
    u = _read(FG_USE, {})
    month = dt.date.today().strftime("%Y-%m")
    if u.get("month") != month:
        u = {"month": month, "n": 0}
    return u


def fg_get(path, params):
    if not FRAGELLA_KEY:
        raise HTTPException(503, "Fragella isn't set up (add FRAGELLA_KEY to the Space).")
    u = _fg_usage()
    if u["n"] >= FRAGELLA_LIMIT:
        raise HTTPException(429, f"Fragella monthly limit reached ({FRAGELLA_LIMIT}). Raise FRAGELLA_MONTHLY_LIMIT to allow more.")
    import requests
    r = requests.get(FRAGELLA_BASE + path, params=params, headers={"x-api-key": FRAGELLA_KEY}, timeout=25)
    u["n"] += 1
    with _lock:
        _write(FG_USE, u)
    if r.status_code in (401, 403):
        raise HTTPException(502, "Fragella rejected the key — check FRAGELLA_KEY.")
    if r.status_code == 404:
        return None
    if not r.ok:
        raise HTTPException(502, f"Fragella didn't answer ({r.status_code}).")
    return r.json()


def _num(v):
    try:
        return float(re.sub(r"[^0-9.]", "", str(v)))
    except Exception:  # noqa: BLE001
        return None


def _rank(lst):
    """[{'name': 'winter', 'score': 0.9}, {'name': 'fall', 'x': 0.7}] -> {'winter': 0.9, 'fall': 0.7}"""
    out = {}
    for e in lst or []:
        if isinstance(e, dict) and e.get("name"):
            v = e.get("score")
            if v is None:
                v = next((x for k, x in e.items() if k != "name" and isinstance(x, (int, float))), 1)
            out[_norm(e["name"])] = float(v or 0)
    return out


def _level(text, table, default=3):
    t = _norm(text)
    if not t:
        return default
    n = _num(t)
    if n is not None and not re.search(r"[a-z]", t):
        return max(1, min(5, 1 + round(n / 25)))
    for k, v in table:
        if k in t:
            return v
    return default


def fg_to_rec(d):
    if not isinstance(d, dict) or not (d.get("Name") or d.get("name")):
        return None
    name = str(d.get("Name") or d.get("name")).strip()
    house = str(d.get("Brand") or d.get("brand") or "").strip()
    pct = {_norm(k): v for k, v in (d.get("Main Accords Percentage") or {}).items()} if isinstance(d.get("Main Accords Percentage"), dict) else {}
    acc = {}
    for i, a in enumerate(d.get("Main Accords") or []):
        a = _norm(a)
        k = FG_ACCORD.get(a, a)
        w = FG_LEVEL.get(_norm(pct.get(a, "")), max(40, 95 - i * 10))
        acc[k] = max(acc.get(k, 0), w)
    notes = {"top": [], "heart": [], "base": []}
    nd = d.get("Notes") or {}
    for src, dst in (("Top", "top"), ("Middle", "heart"), ("Heart", "heart"), ("Base", "base")):
        for n in nd.get(src) or nd.get(src.lower()) or []:
            nm = n.get("name") if isinstance(n, dict) else n
            if nm:
                notes[dst].append(str(nm))
    if not any(notes.values()):
        notes["heart"] = [str(n.get("name") if isinstance(n, dict) else n) for n in (d.get("General Notes") or []) if n]
    sr = _rank(d.get("Season Ranking"))
    seasons = [x for x in ("spring", "summer", "fall", "winter") if sr.get(x, 0) >= 0.6 * max([sr.get(y, 0) for y in ("spring", "summer", "fall", "winter")] or [0]) and sr.get(x, 0) > 0]
    if "autumn" in sr and "fall" not in seasons and sr["autumn"] >= 0.6 * max(sr.values()):
        seasons.append("fall")
    tm = [x for x in ("day", "night") if sr.get(x, 0) > 0 and sr.get(x, 0) >= 0.6 * max(sr.get("day", 0), sr.get("night", 0))]
    orank = _rank(d.get("Occasion Ranking"))
    omap = {"professional": "office", "business": "office", "work": "office", "office": "office", "night out": "club",
            "party": "club", "club": "club", "evening": "date", "date": "date", "romantic": "date", "casual": "casual",
            "leisure": "casual", "daily": "casual", "sport": "gym", "gym": "gym", "formal": "formal", "outdoor": "outdoor"}
    top = max(orank.values() or [0])
    occ = []
    for k, v in orank.items():
        if top and v >= 0.5 * top and omap.get(k) and omap[k] not in occ:
            occ.append(omap[k])
            if omap[k] == "club" and "date" not in occ:
                occ.append("date")
    price_n = _num(d.get("Price"))
    price = "" if price_n is None else "$" if price_n < 40 else "$$" if price_n < 100 else "$$$" if price_n < 250 else "$$$$"
    g = _norm(d.get("Gender"))
    rec = {"id": "fg-" + re.sub(r"[^a-z0-9]+", "-", _norm(f"{house} {name}")).strip("-"), "name": name, "house": house,
           "price": price, "accords": acc, "notes": notes, "seasons": seasons or ["spring", "fall"],
           "time": tm or ["day", "night"], "occasions": occ or ["casual"],
           "longevity": _level(d.get("Longevity"), [("eternal", 5), ("very long", 5), ("long", 4), ("moderate", 3), ("very weak", 1), ("weak", 2), ("short", 2)]),
           "projection": _level(d.get("Sillage"), [("enormous", 5), ("heavy", 5), ("strong", 4), ("moderate", 3), ("intimate", 2), ("soft", 2), ("weak", 1)]),
           "gender": "feminine" if g.startswith(("women", "female", "feminine")) else "masculine" if g.startswith(("men", "male", "masculine")) else "unisex",
           "source": "fragella", "looked_up": dt.date.today().isoformat()}
    for k_src, k_dst in (("Year", "year"), ("rating", "rating"), ("Image URL", "image"), ("Purchase URL", "purchase_url"),
                         ("OilType", "concentration")):
        if d.get(k_src):
            rec[k_dst] = d[k_src]
    if price_n:
        rec["price_usd"] = price_n
    return rec


def _fg_list(j):
    if isinstance(j, list):
        return j
    if isinstance(j, dict):
        for k in ("data", "results", "fragrances", "similar_fragrances"):
            if isinstance(j.get(k), list):
                return j[k]
    return []


def fragella_lookup(query):
    cache = _read(FG_FILE, {})
    k = "q:" + _key(query)
    if k in cache:
        return cache[k]
    items = [x for x in (fg_to_rec(d) for d in _fg_list(fg_get("/fragrances", {"search": query, "limit": 5}))) if x]
    if not items:
        cache[k] = None
        with _lock:
            _write(FG_FILE, cache)
        return None
    qs = set(_norm(query).split())
    best = max(items, key=lambda r: (len(set(_norm(r["name"]).split()) & qs) + 0.5 * len(set(_norm(r["house"]).split()) & qs)
                                     - 0.3 * len(set(_norm(r["name"]).split()) - qs)))
    cache[k] = best
    with _lock:
        _write(FG_FILE, cache)
    push_soon()
    return best


def fragella_similar(rec, limit=12):
    cache = _read(FG_FILE, {})
    k = "s:" + _key(f"{rec.get('house')} {rec.get('name')}")
    hit = cache.get(k)
    if hit and time.time() - hit.get("t", 0) < 30 * 86400:
        return hit["items"]
    j = fg_get("/fragrances/similar", {"name": rec.get("name"), "limit": limit})
    out = []
    for d in _fg_list(j):
        r = fg_to_rec(d)
        if not r or _norm(r["house"]) == _norm(rec.get("house")):
            continue
        sc = _num(d.get("SimilarityScore")) or 0
        r["match"] = round(min(0.99, sc / 100 if sc > 1 else sc), 3)
        r["budget"] = is_budget(r["house"]) or r.get("price") == "$"
        r["via"] = "fragella"
        out.append(r)
    cache[k] = {"t": time.time(), "items": out}
    with _lock:
        _write(FG_FILE, cache)
    push_soon()
    return out


# ---------------------------------------------------------------- AI lookup
SCHEMA_HINT = """Return ONLY a JSON object, no prose, with exactly these keys:
{"name": str, "house": str, "price": "$"|"$$"|"$$$"|"$$$$",   // $ under 40 USD, $$ 40-100, $$$ 100-250, $$$$ over 250 (typical 100 ml)
 "accords": {accord: 0-100, ...},   // 4-7 accords; use names from: citrus, fresh, aquatic, green, aromatic, lavender, tea,
                                     // fruity, tropical, coconut, cherry, sweet, vanilla, caramel, honey, almond, gourmand, boozy,
                                     // warm spicy, fresh spicy, amber, balsamic, woody, oud, smoky, incense, leather, tobacco,
                                     // earthy, floral, rose, iris, powdery, musky, animalic, metallic
 "notes": {"top": [str], "heart": [str], "base": [str]},
 "seasons": subset of ["spring","summer","fall","winter"],
 "time": subset of ["day","night"],
 "occasions": subset of ["office","date","club","casual","formal","gym","outdoor"],
 "longevity": 1-5, "projection": 1-5,
 "gender": "masculine"|"feminine"|"unisex",
 "inspired_by": {"name": str, "house": str} or null,   // ONLY if this is a widely known clone/dupe of another fragrance
 "dupes": [{"name": str, "house": str, "price": "$"|"$$", "closeness": "very close"|"close"|"similar vibe"}],  // up to 5 cheaper alternatives that are widely known; [] if none
 "blurb": str,   // one plain sentence on what it smells like
 "confidence": "high"|"medium"|"low"}   // how sure you are this fragrance exists and the notes are right
If you do not recognize the fragrance, still return the object with "confidence": "low" and your best guess at the name."""


def _key(name):
    return re.sub(r"[^a-z0-9]+", " ", (name or "").lower()).strip()


def ai_lookup(query, force=False, free=False):
    """Order: things already looked up (free) → Fragella (current data, if set up) → catalog (free) → AI.
    force=True skips the saved copy and the catalog, to refresh a bottle with current data.
    free=True only uses what costs nothing (saved lookups and the catalog) — used to fill in bottles automatically."""
    cache = _read(AI_FILE, {})
    k = _key(query)
    if k in cache and not force:
        return {**cache[k], "cached": True}
    if free:
        ext = find_extended(query)
        if ext and (any(ext["notes"].values()) or len(ext["accords"]) >= 3):
            return {**ext, "cached": True}
        raise HTTPException(404, "Not in the catalog.")
    if FRAGELLA_KEY:
        try:
            fg = fragella_lookup(query)
            if fg and (any(fg["notes"].values()) or len(fg["accords"]) >= 3):
                return fg
        except HTTPException:
            pass                          # over the limit or down — fall through to the free sources
    if not force:
        ext = find_extended(query)        # free: the big dataset already has it
        if ext and (ext["notes"]["top"] or ext["notes"]["heart"] or ext["notes"]["base"] or len(ext["accords"]) >= 3):
            return {**ext, "cached": True}
    today = dt.date.today().isoformat()
    if _ai_count["day"] != today:
        _ai_count.update(day=today, n=0)
    if _ai_count["n"] >= AI_DAILY_LIMIT:
        raise HTTPException(429, f"Daily AI lookup limit reached ({AI_DAILY_LIMIT}). Lookups you've already "
                                 "done still work. Raise AI_DAILY_LIMIT in the Space settings if you want more.")
    if not HF_TOKEN:
        raise HTTPException(503, "AI lookups need HF_TOKEN set in the Space's secrets.")
    from huggingface_hub import InferenceClient
    client = InferenceClient(token=HF_TOKEN, timeout=60)
    msgs = [{"role": "system", "content": "You are a fragrance expert with encyclopedic knowledge of Fragrantica-style "
                                          "note pyramids, designer, niche and Middle Eastern clone houses. " + SCHEMA_HINT},
            {"role": "user", "content": f"Fragrance: {query}"}]
    txt, last = "", ""
    for model in AI_MODELS:                      # newest models first; fall back if one isn't available
        try:
            out = client.chat_completion(messages=msgs, model=model, max_tokens=1100, temperature=0.2)
            txt = out.choices[0].message.content or ""
            if txt:
                break
        except Exception as err:  # noqa: BLE001
            last = str(err)[:160]
    if not txt:
        raise HTTPException(502, f"The AI lookup didn't answer ({last}). Try again in a minute.")
    _ai_count["n"] += 1
    m = re.search(r"\{.*\}", txt, re.S)
    if not m:
        raise HTTPException(502, "The AI answer couldn't be read. Try typing the full name with the house.")
    try:
        rec = json.loads(m.group(0))
    except Exception:  # noqa: BLE001
        raise HTTPException(502, "The AI answer couldn't be read. Try typing the full name with the house.")
    rec = clean_ai(rec, query)
    cache[_key(query)] = rec
    cache[_key(f"{rec['house']} {rec['name']}")] = rec
    with _lock:
        _write(AI_FILE, cache)
    push_soon()
    return rec


def clean_ai(r, query):
    def lst(v, allowed=None):
        v = [str(x).strip() for x in (v or []) if str(x).strip()]
        return [x.lower() for x in v if x.lower() in allowed] if allowed else v
    acc = {}
    for k_, v_ in (r.get("accords") or {}).items():
        try:
            acc[str(k_).lower().strip()] = max(0, min(100, int(float(v_))))
        except Exception:  # noqa: BLE001
            pass
    notes = r.get("notes") or {}
    name, house = str(r.get("name") or query).strip(), str(r.get("house") or "").strip()
    slug = re.sub(r"[^a-z0-9]+", "-", f"{house} {name}".lower()).strip("-")
    price = r.get("price") if r.get("price") in ("$", "$$", "$$$", "$$$$") else "$$"
    dupes = []
    for d in (r.get("dupes") or [])[:5]:
        if isinstance(d, dict) and d.get("name"):
            dupes.append({"name": str(d["name"]).strip(), "house": str(d.get("house") or "").strip(),
                          "price": d.get("price") if d.get("price") in ("$", "$$", "$$$") else "$",
                          "closeness": str(d.get("closeness") or "similar vibe")})
    ib = r.get("inspired_by")
    ib = {"name": str(ib.get("name")), "house": str(ib.get("house") or "")} if isinstance(ib, dict) and ib.get("name") else None
    return {
        "id": "ai-" + slug, "name": name, "house": house, "price": price, "accords": acc,
        "notes": {"top": lst(notes.get("top")), "heart": lst(notes.get("heart")), "base": lst(notes.get("base"))},
        "seasons": lst(r.get("seasons"), {"spring", "summer", "fall", "winter"}) or ["spring", "fall"],
        "time": lst(r.get("time"), {"day", "night"}) or ["day", "night"],
        "occasions": lst(r.get("occasions"), {"office", "date", "club", "casual", "formal", "gym", "outdoor"}) or ["casual"],
        "longevity": max(1, min(5, int(r.get("longevity") or 3))), "projection": max(1, min(5, int(r.get("projection") or 3))),
        "gender": r.get("gender") if r.get("gender") in ("masculine", "feminine", "unisex") else "unisex",
        "inspired_by_name": ib, "inspired_by": None, "dupes": dupes,
        "blurb": str(r.get("blurb") or "")[:240], "confidence": r.get("confidence") if r.get("confidence") in ("high", "medium", "low") else "medium",
        "source": "ai", "looked_up": dt.date.today().isoformat(),
    }


# ---------------------------------------------------------------- app
app = FastAPI(title="Aroma Atlas")


def _auth(request: Request):
    if PASSWORD and request.headers.get("x-passcode", "") != PASSWORD:
        raise HTTPException(403, "Enter the group passcode.")


@app.get("/api/profiles")
def profiles(request: Request):
    _auth(request)
    return {"profiles": [{"key": k, "name": v["name"], "has_pin": bool(v.get("pin"))}
                         for k, v in sorted(users().items(), key=lambda kv: kv[1]["name"].lower())]}


def _new_session(k):
    import secrets
    tok = secrets.token_urlsafe(24)
    with _lock:
        ss = _read(SESS_FILE, {})
        ss[tok] = k
        _write(SESS_FILE, ss)
    push_soon()
    return tok


@app.post("/api/login")
async def login(request: Request):
    _auth(request)
    b = await request.json()
    k, pin = ukey(b.get("name")), str(b.get("pin") or "").strip()
    u = users()
    if k not in u:
        raise HTTPException(404, "No profile with that name.")
    if not re.fullmatch(r"\d{4,8}", pin):
        raise HTTPException(400, "Your PIN is 4 to 8 digits.")
    f = _fails.get(k, [0, 0])
    if f[0] >= 5 and time.time() - f[1] < 60:
        raise HTTPException(429, "Too many wrong PINs. Wait a minute and try again.")
    rec = u[k]
    if not rec.get("pin"):                          # first sign-in sets the PIN
        import secrets
        rec["salt"] = secrets.token_hex(16)
        rec["pin"] = _hash(pin, rec["salt"])
        with _lock:
            _write(USERS_FILE, u)
    elif _hash(pin, rec["salt"]) != rec["pin"]:
        _fails[k] = [f[0] + 1, time.time()]
        raise HTTPException(401, "Wrong PIN.")
    _fails.pop(k, None)
    return {"session": _new_session(k), "name": rec["name"], "key": k}


@app.post("/api/profiles")
async def create_profile(request: Request):
    _auth(request)
    b = await request.json()
    name, pin = str(b.get("name") or "").strip()[:24], str(b.get("pin") or "").strip()
    k = ukey(name)
    if len(k) < 2:
        raise HTTPException(400, "Pick a name with at least 2 letters.")
    if not re.fullmatch(r"\d{4,8}", pin):
        raise HTTPException(400, "Pick a PIN of 4 to 8 digits.")
    u = users()
    if k in u:
        raise HTTPException(409, f"{u[k]['name']} already has a profile — sign in instead.")
    import secrets
    salt = secrets.token_hex(16)
    u[k] = {"name": name, "salt": salt, "pin": _hash(pin, salt), "share": True, "created": time.time()}
    with _lock:
        _write(USERS_FILE, u)
    load_state(k)
    return {"session": _new_session(k), "name": name, "key": k}


@app.post("/api/logout")
def logout(request: Request):
    tok = request.headers.get("x-session", "")
    with _lock:
        ss = _read(SESS_FILE, {})
        ss.pop(tok, None)
        _write(SESS_FILE, ss)
    return {"ok": True}


@app.get("/api/group")
def group(request: Request):
    """Everyone else's shelf and wishlist (if they share), so you can see who owns what."""
    _auth(request)
    me = session_user(request)
    out = []
    for k, v in users().items():
        if k == me or not v.get("share", True):
            continue
        st = _read(state_file(k), None)
        if not isinstance(st, dict):
            continue
        def slim(items):
            res = []
            for i in items or []:
                r = i.get("rec") or {}
                res.append({"ref": i.get("ref"), "rec": r if r else None,
                            "name": r.get("name") or (i.get("custom") or {}).get("name"),
                            "house": r.get("house") or (i.get("custom") or {}).get("house")})
            return res
        out.append({"key": k, "name": v["name"], "shelf": slim(st.get("shelf")), "wishlist": slim(st.get("wishlist"))})
    return {"people": out}


@app.get("/")
def index():
    return FileResponse(os.path.join(HERE, "static", "index.html"), headers={"Cache-Control": "no-cache"})


@app.get("/api/info")
def info():
    return {"version": VERSION, "needs_passcode": bool(PASSWORD), "backup": bool(HF_TOKEN and DATASET),
            "ai": bool(HF_TOKEN), "last_backup": _sync["last"], "backup_error": _sync["error"],
            "ai_left_today": max(0, AI_DAILY_LIMIT - (_ai_count["n"] if _ai_count["day"] == dt.date.today().isoformat() else 0)),
            "ai_limit": AI_DAILY_LIMIT, "extended": len(_EXT["recs"]) if _EXT["loaded"] else None,
            "fragella": bool(FRAGELLA_KEY), "fragella_used": _fg_usage()["n"], "fragella_limit": FRAGELLA_LIMIT,
            "data_source": _EXT.get("source") or "", "data_status": _FR["status"], "data_busy": _FR["busy"],
            "data_built": (_FR.get("meta") or {}).get("built", ""), "crowd_dupes": bool(_FR["sim"]), "kaggle": kaggle_ready()}


@app.get("/api/db")
def db():
    base = _curated()                      # with real votes merged in once the Fragrantica catalog has loaded
    ai = {r["id"]: r for r in _read(AI_FILE, {}).values() if isinstance(r, dict) and r.get("id")}
    return JSONResponse({"fragrances": base, "ai": list(ai.values())}, headers={"Cache-Control": "no-cache"})


@app.get("/sw.js")
def service_worker():
    p = os.path.join(HERE, "static", "sw.js")
    if not os.path.exists(p):
        raise HTTPException(404, "Not here yet.")
    return FileResponse(p, media_type="text/javascript", headers={"Cache-Control": "no-cache", "Service-Worker-Allowed": "/"})


@app.get("/api/layering")
def api_layering():
    m = layering_matrix()
    return {"pairs": m["pairs"], "n": m["n"], "source": m.get("source", "")}


def _req_out(x, me):
    return {**x, "mine": x["from"] == me, "for_me": x["to"] == me}


@app.get("/api/requests")
def get_requests(request: Request):
    _auth(request)
    me = session_user(request)
    cutoff = time.time() - 45 * 86400
    return {"requests": [_req_out(x, me) for x in _requests() if (x["from"] == me or x["to"] == me)
                         and (x["status"] == "open" or x.get("updated", 0) > cutoff)][::-1]}


@app.post("/api/requests")
async def new_request(request: Request):
    """Ask a friend for a spray (or a decant) of a bottle on their shelf."""
    _auth(request)
    me = session_user(request)
    b = await request.json()
    u = users()
    to = ukey(b.get("to"))
    if to not in u or to == me:
        raise HTTPException(400, "Pick a friend from your group.")
    name = str(b.get("name") or "").strip()[:80]
    if not name:
        raise HTTPException(400, "Which fragrance?")
    import secrets
    with _lock:
        lst = _requests()
        if any(x["from"] == me and x["to"] == to and _norm(x["name"]) == _norm(name) and x["status"] == "open" for x in lst):
            raise HTTPException(409, f"You already asked {u[to]['name']} about {name}.")
        x = {"id": secrets.token_hex(5), "from": me, "from_name": u[me]["name"], "to": to, "to_name": u[to]["name"],
             "name": name, "house": str(b.get("house") or "")[:60], "rec_id": str(b.get("rec_id") or "")[:80],
             "kind": "decant" if b.get("kind") == "decant" else "spray", "note": str(b.get("note") or "")[:200],
             "status": "open", "created": time.time(), "updated": time.time(), "reply": ""}
        lst.append(x)
        _write(REQ_FILE, lst[-400:])
    push_soon()
    return _req_out(x, me)


@app.post("/api/requests/{rid}")
async def answer_request(rid: str, request: Request):
    _auth(request)
    me = session_user(request)
    b = await request.json()
    st = b.get("status")
    with _lock:
        lst = _requests()
        x = next((y for y in lst if y["id"] == rid), None)
        if not x or me not in (x["to"], x["from"]):
            raise HTTPException(404, "That request is gone.")
        if x["from"] == me and st not in ("cancelled", "done"):
            raise HTTPException(403, "Only your friend can answer it.")
        if st not in ("yes", "no", "done", "cancelled"):
            raise HTTPException(400, "Answer yes, no or done.")
        x["status"], x["updated"] = st, time.time()
        if b.get("reply") is not None:
            x["reply"] = str(b.get("reply"))[:200]
        _write(REQ_FILE, lst)
    push_soon()
    return _req_out(x, me)


@app.get("/api/barcode")
def api_barcode(request: Request, code: str = ""):
    _auth(request)
    session_user(request)
    code = re.sub(r"\D", "", code)[:14]
    if len(code) < 8:
        raise HTTPException(400, "That barcode is too short — try scanning again.")
    known = _read(BAR_FILE, {}).get(code)
    if known:                                         # someone in your group already matched this barcode
        return {"code": code, "known": known, "product": None, "matches": []}
    p = barcode_product(code)
    if p and p.get("error"):
        raise HTTPException(429, p["error"])
    if not p:
        return {"code": code, "known": None, "product": None, "matches": []}
    return {"code": code, "known": None, "product": p, "matches": match_product(p["name"], p.get("brand") or "")}


@app.post("/api/barcode")
async def remember_barcode(request: Request):
    """Remember which fragrance a barcode is, so the next scan (yours or a friend's) is instant."""
    _auth(request)
    session_user(request)
    b = await request.json()
    code = re.sub(r"\D", "", str(b.get("code") or ""))[:14]
    r = b.get("rec")
    if len(code) < 8 or not isinstance(r, dict) or not r.get("id"):
        raise HTTPException(400, "Missing the barcode or the fragrance.")
    with _lock:
        m = _read(BAR_FILE, {})
        m[code] = slim(r)
        _write(BAR_FILE, m)
    push_soon()
    return {"ok": True}


@app.get("/apple-touch-icon.png")
@app.get("/icon-512.png")
@app.get("/icon-192.png")
@app.get("/manifest.webmanifest")
def asset(request: Request):
    name = request.url.path.lstrip("/")
    p = os.path.join(HERE, "static", name)
    if not os.path.exists(p):
        raise HTTPException(404, "Not here yet.")
    media = "application/manifest+json" if name.endswith(".webmanifest") else "image/png"
    return FileResponse(p, media_type=media, headers={"Cache-Control": "public, max-age=86400"})


@app.get("/api/recommend")
def api_recommend(request: Request, budget: int = 0):
    _auth(request)
    k = session_user(request)
    return recommend(load_state(k), bool(budget))


@app.post("/api/recommend")
async def api_recommend_live(request: Request):
    """Same as GET, but uses the shelf the app has right now (a just-added bottle may not be saved yet)."""
    _auth(request)
    k = session_user(request)
    b = await request.json()
    st = b.get("state") if isinstance(b, dict) and isinstance(b.get("state"), dict) else load_state(k)
    if not isinstance(st.get("shelf"), list):
        st = load_state(k)
    return recommend(st, bool(b.get("budget")) if isinstance(b, dict) else False)


@app.get("/api/browse")
def api_browse(request: Request, accord: str = "", season: str = "", budget: int = 0, limit: int = 24):
    pref = "all"
    try:
        pref = gender_pref(load_state(session_user(request)))
    except HTTPException:
        pass
    return {"results": browse(accord[:30], season[:10], bool(budget), max(1, min(60, limit)), pref)}


@app.get("/api/search")
def api_search(q: str = "", limit: int = 12):
    return {"results": search_all(q[:80], max(1, min(30, limit)))}


@app.post("/api/similar")
async def api_similar(request: Request):
    body = await request.json()
    rec = body.get("rec") if isinstance(body, dict) else None
    if not isinstance(rec, dict) or not rec.get("accords"):
        return {"results": []}
    limit = max(1, min(24, int(body.get("limit") or 12)))
    fg, note = [], ""
    if FRAGELLA_KEY:
        try:
            fg = fragella_similar(rec, limit)
        except HTTPException as err:
            note = err.detail
    local = similar_to(rec, limit)
    crowd = crowd_similar(rec, limit)
    seen = {_norm(r["house"] + " " + r["name"]) for r in crowd}
    fg = [r for r in fg if _norm(r["house"] + " " + r["name"]) not in seen]
    seen |= {_norm(r["house"] + " " + r["name"]) for r in fg}
    rest = fg + [r for r in local if _norm(r["house"] + " " + r["name"]) not in seen]
    rest.sort(key=lambda r: -(r["match"] + (0.04 if r.get("budget") else 0)))
    return {"results": [slim(r, match=r.get("match"), shared=r.get("shared"), via=r.get("via"), crowd=r.get("crowd"))
                        for r in crowd + rest][:limit + 6],
            "note": note, "crowd": len(crowd)}


@app.get("/api/state")
def get_state(request: Request):
    _auth(request)
    k = session_user(request)
    st = load_state(k)
    u = users()[k]
    return {**st, "profile": {"name": u["name"], "key": k, "share": u.get("share", True)}}


@app.put("/api/state")
async def put_state(request: Request):
    _auth(request)
    k = session_user(request)
    body = await request.json()
    if not isinstance(body, dict) or not isinstance(body.get("shelf"), list):
        raise HTTPException(400, "That doesn't look like a shelf.")
    prof = body.pop("profile", None)
    body["updated"] = time.time()
    with _lock:
        _write(state_file(k), body)
        if isinstance(prof, dict) and "share" in prof:
            u = users()
            u[k]["share"] = bool(prof["share"])
            _write(USERS_FILE, u)
    push_soon()
    return {"ok": True, "updated": body["updated"]}


@app.post("/api/lookup")
async def lookup(request: Request):
    _auth(request)
    session_user(request)
    b = await request.json()
    q = str(b.get("name") or "").strip()
    if len(q) < 3:
        raise HTTPException(400, "Type at least the fragrance name.")
    return ai_lookup(q[:120], force=bool(b.get("force")), free=bool(b.get("free")))


if __name__ == "__main__":
    import uvicorn
    print(pull_backup())
    threading.Thread(target=lambda: (load_extended(), rec_pool(), fr_prepare(), rec_pool(), layering_matrix()), daemon=True).start()
    threading.Thread(target=ensure_assets, daemon=True).start()
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 7860)))
