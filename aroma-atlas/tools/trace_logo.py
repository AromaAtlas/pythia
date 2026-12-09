"""Trace the Aroma Atlas logo into SVG paths, grouped by shape (icon body, dot, each letter)."""
import json, sys
import numpy as np
from PIL import Image
import potrace
INVERT = True

def trace(path):
    im = np.array(Image.open(path).convert("RGB")).astype(int)
    gold = (abs(im[:, :, 0] - 191) + abs(im[:, :, 1] - 174) + abs(im[:, :, 2] - 120)) < 90
    bm = potrace.Bitmap(~gold if INVERT else gold)
    plist = bm.trace(turdsize=8, turnpolicy=potrace.POTRACE_TURNPOLICY_MINORITY, alphamax=1.0,
                     opticurve=True, opttolerance=0.2)
    curves = []
    for c in plist:
        f = lambda p: f"{p.x:.1f},{p.y:.1f}"
        d = [f"M{f(c.start_point)}"]
        pts = [(c.start_point.x, c.start_point.y)]
        for s in c.segments:
            if s.is_corner:
                d.append(f"L{f(s.c)}L{f(s.end_point)}")
                pts += [(s.c.x, s.c.y), (s.end_point.x, s.end_point.y)]
            else:
                d.append(f"C{f(s.c1)} {f(s.c2)} {f(s.end_point)}")
                pts += [(s.c1.x, s.c1.y), (s.c2.x, s.c2.y), (s.end_point.x, s.end_point.y)]
        d.append("Z")
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        curves.append({"d": "".join(d), "bbox": [min(xs), min(ys), max(xs), max(ys)]})
    # group holes into the shape that contains them
    def inside(a, b):
        return a[0] >= b[0] and a[1] >= b[1] and a[2] <= b[2] and a[3] <= b[3] and a != b
    groups = []
    for c in curves:
        parents = [g for g in curves if inside(c["bbox"], g["bbox"])]
        if not parents:
            groups.append({"bbox": c["bbox"], "d": [c["d"]]})
    for c in curves:
        parents = [g for g in curves if inside(c["bbox"], g["bbox"])]
        if parents:
            p = min(parents, key=lambda g: (g["bbox"][2] - g["bbox"][0]) * (g["bbox"][3] - g["bbox"][1]))
            # attach to the outermost group whose bbox contains it
            for g in groups:
                if inside(c["bbox"], g["bbox"]) or g["bbox"] == p["bbox"]:
                    g["d"].append(c["d"]); break
    for g in groups:
        g["d"] = "".join(g["d"])
        g["area"] = (g["bbox"][2] - g["bbox"][0]) * (g["bbox"][3] - g["bbox"][1])
    return groups

if __name__ == "__main__":
    out = {k: trace(v) for k, v in (("icon", sys.argv[1]), ("full", sys.argv[2]))}
    for k, gs in out.items():
        print(k, len(gs), [ (round(g["bbox"][0]), round(g["bbox"][1]), round(g["bbox"][2]), round(g["bbox"][3])) for g in gs])
    json.dump(out, open(sys.argv[3], "w"))
