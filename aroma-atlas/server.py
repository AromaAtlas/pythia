"""Aroma Atlas — fragrance wardrobe server.

Serves the app (static/index.html), the curated fragrance database, your saved shelf,
and an AI lookup for fragrances that aren't in the database.

Environment (Hugging Face Space → Settings → Variables and secrets):
  HF_TOKEN        Hugging Face token with WRITE access. Saves your shelf to a private dataset
                  and pays for AI lookups out of your HF PRO inference credits.
  AROMA_DATASET   where to save, e.g. yourname/aroma-atlas-data (created automatically, private)
  APP_PASSWORD    optional — needed to see or change your shelf if the Space is public
  AI_MODEL        optional — chat model for lookups (default below)
  AI_DAILY_LIMIT  optional — max NEW AI lookups per day (default 40; repeats are cached and free)
  EXTENDED_DATA   "off" hides the ~40,000-fragrance Parfumo dataset (data/extended.json.gz). That data was
                  scraped by a third party with no license — switch it off (or delete the file) for any
                  version you sell. The curated list and AI lookups keep working without it.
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

VERSION = "2026.12.08.2"
HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get("AROMA_DATA_DIR", os.path.join(HERE, "userdata"))
os.makedirs(DATA_DIR, exist_ok=True)
STATE_FILE = os.path.join(DATA_DIR, "state.json")
AI_FILE = os.path.join(DATA_DIR, "ai_cache.json")
HF_TOKEN = os.environ.get("HF_TOKEN", "").strip()
DATASET = os.environ.get("AROMA_DATASET", "").strip()
PASSWORD = os.environ.get("APP_PASSWORD", "").strip()
AI_MODEL = os.environ.get("AI_MODEL", "meta-llama/Llama-3.3-70B-Instruct")
AI_DAILY_LIMIT = int(os.environ.get("AI_DAILY_LIMIT", "40") or 40)

_lock = threading.Lock()
_sync = {"timer": None, "last": "", "error": ""}
_ai_count = {"day": "", "n": 0}
EXTENDED_ON = os.environ.get("EXTENDED_DATA", "on").strip().lower() not in ("off", "0", "false", "no")
BUDGET_HOUSES = {"armaf", "lattafa", "lattafa perfumes", "afnan", "maison alhambra", "al haramain", "rasasi", "fragrance world",
                 "paris corner", "zimaya", "french avenue", "khadlaj", "ard al zaafaran", "dossier", "alexandria fragrances",
                 "al wataniah", "emper", "ajmal", "swiss arabian", "nabeel", "milestone perfumes", "orientica", "riiffs",
                 "fragrance du bois", "zara", "dua fragrances", "oakcha", "montagne parfums", "pendora scents", "gulf orchid",
                 "le chameau", "camara", "my perfumes", "ahmed al maghribi", "arabiyat", "khadlaj perfumes", "lattafa pride"}
_EXT = {"recs": [], "by_id": {}, "keys": [], "loaded": False}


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
    """On start: bring back the shelf and AI lookups from the private dataset."""
    if not (HF_TOKEN and DATASET):
        return "Backup off (add HF_TOKEN and AROMA_DATASET to keep your shelf across restarts)."
    try:
        from huggingface_hub import hf_hub_download
        got = []
        for name in ("state.json", "ai_cache.json"):
            try:
                p = hf_hub_download(DATASET, name, repo_type="dataset", token=HF_TOKEN, force_download=True)
                with open(p, encoding="utf-8") as f:
                    data = json.load(f)
                _write(os.path.join(DATA_DIR, name), data)
                got.append(name)
            except Exception:  # noqa: BLE001
                pass
        return f"Restored {', '.join(got) or 'nothing yet'} from {DATASET}."
    except Exception as err:  # noqa: BLE001
        return f"Couldn't reach the backup: {err}"


def _push_now():
    if not (HF_TOKEN and DATASET):
        return
    try:
        from huggingface_hub import HfApi
        api = HfApi(token=HF_TOKEN)
        api.create_repo(DATASET, repo_type="dataset", private=True, exist_ok=True)
        for name in ("state.json", "ai_cache.json"):
            p = os.path.join(DATA_DIR, name)
            if os.path.exists(p):
                api.upload_file(path_or_fileobj=p, path_in_repo=name, repo_id=DATASET,
                                repo_type="dataset", commit_message=f"Aroma Atlas: save {name}")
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


def default_state():
    seed = _read(os.path.join(HERE, "data", "seed_shelf.json"), {})
    return {"shelf": seed.get("shelf", []), "wishlist": seed.get("wishlist", []), "wears": [],
            "settings": {"place": "Birmingham, AL", "lat": 33.52, "lon": -86.80}, "updated": time.time()}


def load_state():
    st = _read(STATE_FILE, None)
    if not isinstance(st, dict):
        st = default_state()
        _write(STATE_FILE, st)
    return st


# ---------------------------------------------------------------- extended dataset (Parfumo)
def _norm(t):
    import unicodedata
    t = unicodedata.normalize("NFKD", str(t or "")).encode("ascii", "ignore").decode().lower().replace("'", "")
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def load_extended():
    if _EXT["loaded"]:
        return
    _EXT["loaded"] = True
    path = os.path.join(HERE, "data", "extended.json.gz")
    if not (EXTENDED_ON and os.path.exists(path)):
        return
    try:
        with gzip.open(path, "rt", encoding="utf-8") as f:
            recs = json.load(f)["fragrances"]
    except Exception as err:  # noqa: BLE001
        print(f"Couldn't load the extended data: {err}")
        return
    for r in recs:
        r["budget"] = _norm(r["house"]) in BUDGET_HOUSES
    _EXT["recs"] = recs
    _EXT["by_id"] = {r["id"]: r for r in recs}
    _EXT["keys"] = [_norm(r["house"] + " " + r["name"]) for r in recs]
    print(f"Extended data: {len(recs)} fragrances.")


def _curated():
    return _read(os.path.join(HERE, "data", "fragrances.json"), {"fragrances": []})["fragrances"]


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
    for k, r in zip(_EXT["keys"], _EXT["recs"]):
        if all(t in k for t in toks):
            hits.append((2 if _norm(r["name"]).startswith(toks[0]) else 3, -(r.get("votes") or 0), r))
    hits.sort(key=lambda x: (x[0], x[1]))
    out, seen = [], set()
    for _, _, r in hits:
        key = _norm(r["house"] + " " + re.sub(r"\(.*?\)", "", r["name"]))
        if r.get("source") == "parfumo" and key in seen:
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
    return best[1] if best else None


def similar_to(target, limit=12):
    load_extended()
    ta = target.get("accords") or {}
    tn = {_norm(n) for v in (target.get("notes") or {}).values() for n in v}
    tname = _norm(target.get("name", "")).split(" (")[0]
    na = sum(v * v for v in ta.values()) ** 0.5 or 1
    scored = []
    for r in _curated() + _EXT["recs"]:
        if r.get("id") == target.get("id") or _norm(r["name"]).startswith(tname) and _norm(r["house"]) == _norm(target.get("house")):
            continue
        ra = r.get("accords") or {}
        dot = sum(v * ra.get(k, 0) for k, v in ta.items())
        if not dot:
            continue
        cos = dot / (na * (sum(v * v for v in ra.values()) ** 0.5 or 1))
        if cos < 0.66:
            continue
        rn = {_norm(n) for v in (r.get("notes") or {}).values() for n in v}
        inter = len(tn & rn)
        jac = inter / (len(tn | rn) or 1)
        scored.append((0.72 * cos + 0.28 * min(1, jac * 1.6), r))
    scored.sort(key=lambda x: -x[0])
    out, seen = [], set()
    for sc, r in scored:
        key = _norm(r["house"] + " " + re.sub(r"\(.*?\)", "", r["name"]))
        if key in seen:
            continue
        seen.add(key)
        out.append({**r, "match": round(sc, 3), "budget": r.get("budget") or r.get("price") == "$"})
        if len(out) >= limit:
            break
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


def ai_lookup(query):
    cache = _read(AI_FILE, {})
    k = _key(query)
    if k in cache:
        return {**cache[k], "cached": True}
    ext = find_extended(query)            # free: the big dataset already has it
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
    try:
        out = client.chat_completion(messages=msgs, model=AI_MODEL, max_tokens=1100, temperature=0.2)
        txt = out.choices[0].message.content or ""
    except Exception as err:  # noqa: BLE001
        raise HTTPException(502, f"The AI lookup didn't answer ({str(err)[:160]}). Try again in a minute.")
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
        raise HTTPException(401, "Enter your passcode to open your shelf.")


@app.get("/")
def index():
    return FileResponse(os.path.join(HERE, "static", "index.html"), headers={"Cache-Control": "no-cache"})


@app.get("/api/info")
def info():
    return {"version": VERSION, "needs_passcode": bool(PASSWORD), "backup": bool(HF_TOKEN and DATASET),
            "ai": bool(HF_TOKEN), "last_backup": _sync["last"], "backup_error": _sync["error"],
            "ai_left_today": max(0, AI_DAILY_LIMIT - (_ai_count["n"] if _ai_count["day"] == dt.date.today().isoformat() else 0)),
            "ai_limit": AI_DAILY_LIMIT, "extended": len(_EXT["recs"]) if _EXT["loaded"] else None}


@app.get("/api/db")
def db():
    base = _read(os.path.join(HERE, "data", "fragrances.json"), {"fragrances": []})["fragrances"]
    ai = {r["id"]: r for r in _read(AI_FILE, {}).values() if isinstance(r, dict) and r.get("id")}
    return JSONResponse({"fragrances": base, "ai": list(ai.values())}, headers={"Cache-Control": "no-cache"})


@app.get("/api/search")
def api_search(q: str = "", limit: int = 12):
    return {"results": search_all(q[:80], max(1, min(30, limit)))}


@app.post("/api/similar")
async def api_similar(request: Request):
    body = await request.json()
    rec = body.get("rec") if isinstance(body, dict) else None
    if not isinstance(rec, dict) or not rec.get("accords"):
        return {"results": []}
    return {"results": similar_to(rec, max(1, min(24, int(body.get("limit") or 12))))}


@app.get("/api/state")
def get_state(request: Request):
    _auth(request)
    return load_state()


@app.put("/api/state")
async def put_state(request: Request):
    _auth(request)
    body = await request.json()
    if not isinstance(body, dict) or not isinstance(body.get("shelf"), list):
        raise HTTPException(400, "That doesn't look like a shelf.")
    body["updated"] = time.time()
    with _lock:
        _write(STATE_FILE, body)
    push_soon()
    return {"ok": True, "updated": body["updated"]}


@app.post("/api/lookup")
async def lookup(request: Request):
    _auth(request)
    q = str((await request.json()).get("name") or "").strip()
    if len(q) < 3:
        raise HTTPException(400, "Type at least the fragrance name.")
    return ai_lookup(q[:120])


if __name__ == "__main__":
    import uvicorn
    print(pull_backup())
    threading.Thread(target=load_extended, daemon=True).start()
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 7860)))
