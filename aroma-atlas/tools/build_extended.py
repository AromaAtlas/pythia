"""Builds data/extended.json.gz from the Parfumo dataset (TidyTuesday 2024-12-10).

Source: https://raw.githubusercontent.com/rfordatascience/tidytuesday/main/data/2024/2024-12-10/parfumo_data_clean.csv
That data was web-scraped from parfumo.com by a third party and published WITHOUT a license.
It is kept in its own file so it can be switched off (EXTENDED_DATA=off) or deleted before
Aroma Atlas is ever sold. Parfumo lists accords in order without strengths and has no seasons,
occasions or performance — those are ESTIMATED here from the accords and notes (marked "estimated").

Run:  python tools/build_extended.py path/to/parfumo_data_clean.csv
"""
import gzip
import json
import os
import re
import sys
import unicodedata

import pandas as pd

ACCORD_MAP = {"sweet": "sweet", "gourmand": "gourmand", "spicy": "warm spicy", "woody": "woody", "oriental": "amber",
              "fresh": "fresh", "citrus": "citrus", "fruity": "fruity", "smoky": "smoky", "powdery": "powdery",
              "creamy": "vanilla", "synthetic": "musky", "resinous": "balsamic", "leathery": "leather", "animal": "animalic",
              "green": "green", "floral": "floral", "aquatic": "aquatic", "earthy": "earthy", "chypre": "earthy",
              "fougère": "aromatic", "fougere": "aromatic", "aromatic": "aromatic", "musky": "musky"}
# notes that should show up as an accord even when Parfumo's accord list doesn't name it
NOTE_ACCORDS = [(r"vanill", "vanilla", 60), (r"tobacco", "tobacco", 65), (r"\boud\b|agarwood|oudh", "oud", 70),
                (r"lavender|lavandin", "lavender", 55), (r"\brose\b|rose absolute|damask|taif", "rose", 55),
                (r"\biris\b|orris", "iris", 55), (r"leather|suede", "leather", 55), (r"coconut", "coconut", 60),
                (r"cherr", "cherry", 60), (r"honey", "honey", 55), (r"coffee|cacao|cocoa|chocolate|praline|caramel", "gourmand", 50),
                (r"cinnamon|clove|nutmeg|cardamom|saffron", "warm spicy", 45), (r"pepper|ginger", "fresh spicy", 45),
                (r"sea |marine|sea salt|seaweed|aquatic", "aquatic", 50), (r"\bmint|peppermint", "fresh", 40),
                (r"bergamot|lemon|grapefruit|mandarin|orange|lime|citron|yuzu", "citrus", 40), (r"incense|olibanum|frankincense|myrrh", "incense", 50),
                (r"\btea\b", "tea", 45), (r"almond|tonka", "sweet", 35), (r"cognac|rum|whisk|bourbon|liqueur|wine", "boozy", 55),
                (r"pineapple|apple|pear|peach|raspberr|blackcurrant|black currant|mango|plum|fig", "fruity", 40),
                (r"amber|labdanum|benzoin", "amber", 40), (r"musk", "musky", 35), (r"sandalwood|cedar|vetiver|guaiac|patchouli", "woody", 40)]
LIGHT = {"citrus", "fresh", "aquatic", "green", "aromatic", "tea", "lavender", "fresh spicy"}
HEAVY = {"amber", "vanilla", "sweet", "gourmand", "balsamic", "tobacco", "oud", "leather", "smoky", "animalic", "warm spicy",
         "honey", "boozy", "incense", "cherry"}


def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def split_list(v):
    if not isinstance(v, str):
        return []
    return [x.strip() for x in v.split(",") if x.strip()]


def clean_name(name, brand):
    """'Spicebomb Infrared Viktor & Rolf 2021 Eau de Toilette' -> 'Spicebomb Infrared (2021 Eau de Toilette)'"""
    name = str(name).strip()
    b = str(brand).strip()
    i = name.lower().find(" " + b.lower())
    if b and i > 0:
        base, rest = name[:i].strip(), name[i + len(b) + 1:].strip()
        return f"{base} ({rest})" if rest else base
    return name


def build(csv_path):
    d = pd.read_csv(csv_path)
    d = d[d["Name"].notna() & d["Brand"].notna()]
    d = d[d["Main_Accords"].notna() | d["Top_Notes"].notna() | d["Middle_Notes"].notna() | d["Base_Notes"].notna()]
    d = d[~d["Name"].str.contains(r"hair mist|body (?:spray|mist|lotion|wash|cream)|deodorant|shower gel|after ?shave|soap|candle",
                                  case=False, regex=True)]
    out, seen = [], set()
    for r in d.itertuples(index=False):
        acc = {}
        for i, a in enumerate(split_list(r.Main_Accords)):
            k = ACCORD_MAP.get(a.lower())
            if k and k not in acc:
                acc[k] = max(40, 100 - i * 14)
        notes = {"top": split_list(r.Top_Notes), "heart": split_list(r.Middle_Notes), "base": split_list(r.Base_Notes)}
        alln = " ".join(n.lower() for v in notes.values() for n in v) + " "
        listed = bool(acc)
        for pat, k, w in NOTE_ACCORDS:
            if re.search(pat, alln):          # a note alone counts for less than an accord Parfumo lists
                acc[k] = max(acc.get(k, 0), round(w * (0.6 if listed else 1)))
        if not acc:
            continue
        light = sum(v for k, v in acc.items() if k in LIGHT)
        heavy = sum(v for k, v in acc.items() if k in HEAVY)
        ratio = light / (light + heavy) if light + heavy else 0.5
        if ratio > 0.65:
            seasons = ["spring", "summer"]
        elif ratio > 0.48:
            seasons = ["spring", "summer", "fall"]
        elif ratio > 0.3:
            seasons = ["spring", "fall", "winter"]
        else:
            seasons = ["fall", "winter"]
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
        conc = str(r.Concentration or "")
        strong = bool(re.search(r"extrait|parfum$|^parfum|elixir|intense|absolu", conc.lower() + " " + str(r.Name).lower()))
        lon = max(2, min(5, 3 + (ratio < 0.35) + strong - (ratio > 0.7)))
        proj = max(2, min(5, 3 + (heavy > 250) + strong - (ratio > 0.75)))
        name = clean_name(r.Name, r.Brand)
        house = str(r.Brand).strip()
        base_id = "p-" + slug(f"{house} {name}")
        pid, n = base_id, 2
        while pid in seen:
            pid, n = f"{base_id}-{n}", n + 1
        seen.add(pid)
        rec = {"id": pid, "name": name, "house": house, "accords": acc, "notes": notes, "seasons": seasons, "time": time_,
               "occasions": occ, "longevity": lon, "projection": proj, "price": "", "source": "parfumo", "estimated": True,
               "url": r.URL}
        if pd.notna(r.Release_Year):
            rec["year"] = int(r.Release_Year)
        if pd.notna(r.Rating_Value):
            rec["rating"] = round(float(r.Rating_Value), 1)
            rec["votes"] = int(r.Rating_Count or 0)
        if conc and conc != "nan":
            rec["concentration"] = conc
        out.append(rec)
    return out


if __name__ == "__main__":
    recs = build(sys.argv[1])
    dst = os.path.join(os.path.dirname(__file__), "..", "data", "extended.json.gz")
    with gzip.open(dst, "wt", encoding="utf-8") as f:
        json.dump({"source": "Parfumo via TidyTuesday 2024-12-10 (scraped, no license)", "fragrances": recs},
                  f, ensure_ascii=False, separators=(",", ":"))
    print(f"{len(recs)} fragrances -> {os.path.normpath(dst)} ({os.path.getsize(dst) / 1e6:.1f} MB)")
