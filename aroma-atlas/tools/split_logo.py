import json, re, sys
T = json.load(open(sys.argv[1]))

def subpaths(d):
    return [m for m in re.findall(r"M[^M]*", d)]

def bbox(d):
    nums = list(map(float, re.findall(r"-?\d+\.?\d*", d)))
    xs, ys = nums[0::2], nums[1::2]
    return [min(xs), min(ys), max(xs), max(ys)]

icon = T["icon"][0]
subs = subpaths(icon["d"])
info = [(s, bbox(s)) for s in subs]
dot = [s for s, b in info if 80 < b[2] - b[0] < 160 and abs((b[2] - b[0]) - (b[3] - b[1])) < 12]
assert len(dot) == 1, [(b) for s, b in info]
body = "".join(s for s in subs if s not in dot)
ib = icon["bbox"]
full = T["full"]
ficon = max(full, key=lambda g: g["area"])
letters = [g for g in full if g is not ficon]
# order letters along the arc: left-bottom A first … S last, by angle around the arc centre
import math
cx, cy = 640, 760
letters.sort(key=lambda g: math.atan2(((g["bbox"][1] + g["bbox"][3]) / 2) - cy, ((g["bbox"][0] + g["bbox"][2]) / 2) - cx))
fb = ficon["bbox"]
s = ((fb[2] - fb[0]) / (ib[2] - ib[0]) + (fb[3] - fb[1]) / (ib[3] - ib[1])) / 2
tx = (fb[0] + fb[2]) / 2 - s * (ib[0] + ib[2]) / 2
ty = (fb[1] + fb[3]) / 2 - s * (ib[1] + ib[3]) / 2
out = {
    "icon": {"viewBox": [ib[0] - 20, ib[1] - 20, ib[2] - ib[0] + 40, ib[3] - ib[1] + 40], "body": body, "dot": dot[0],
             "dotBox": bbox(dot[0])},
    "full": {"viewBox": [150, 250, 990, 610], "iconTransform": [round(tx, 2), round(ty, 2), round(s, 5)],
             "letters": [{"d": g["d"], "c": [round((g["bbox"][0] + g["bbox"][2]) / 2, 1), round((g["bbox"][1] + g["bbox"][3]) / 2, 1)]} for g in letters]},
}
json.dump(out, open(sys.argv[2], "w"))
print("icon viewBox", out["icon"]["viewBox"], "dot", out["icon"]["dotBox"], "scale", s, "letters", len(letters), "bytes", len(json.dumps(out)))
