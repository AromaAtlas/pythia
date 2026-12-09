"""Builds static/index.html from static/index.template.html by embedding the traced logo (tools/logo.json).
Run after editing the template:  python tools/build_index.py"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(HERE, "..", "static", "index.template.html"), encoding="utf-8").read()
L = json.load(open(os.path.join(HERE, "logo.json")))
rnd = lambda d: re.sub(r"(\d+\.\d)\d*", r"\1", d)
L["icon"]["body"], L["icon"]["dot"] = rnd(L["icon"]["body"]), rnd(L["icon"]["dot"])
L["icon"]["viewBox"] = [round(x, 1) for x in L["icon"]["viewBox"]]
L["icon"].pop("dotBox", None)
for l in L["full"]["letters"]:
    l["d"] = rnd(l["d"])
out = t.replace("__LOGO__", json.dumps(L, separators=(",", ":")))
open(os.path.join(HERE, "..", "static", "index.html"), "w", encoding="utf-8").write(out)
print(f"static/index.html: {len(out):,} bytes")
