import sys, math, json, numpy as np, cv2
sys.argv = [sys.argv[0]]
src = open(r"C:\Suresh\Software\Aamchi-Mumbai-Game\docs\workflows\evidence\hill-road\map\compare_reference.py", encoding="utf-8-sig").read()
exec(src.split("# ---------- 1. imagery profile check")[0])
OUT = EV + r"\map\compare"
# building edges (snapshot), as segments
segs = []
for k, w in sn_ways.items():
    if "building" in w["tags"] and len(w["pts"]) > 3: segs += list(zip(w["pts"], w["pts"][1:]))
S = np.array([[a[0], a[1], b[0], b[1]] for a, b in segs])
def ray(p, d, maxd=25.0):
    # first hit of ray p + t d against building edges
    px_, py = p; dx, dy = d; ax, ay, bx, by = S.T; ex, ey = bx-ax, by-ay
    den = dx*ey - dy*ex; ok = np.abs(den) > 1e-9
    t = np.where(ok, ((ax-px_)*ey - (ay-py)*ex)/np.where(ok, den, 1), np.inf); u = np.where(ok, ((ax-px_)*dy - (ay-py)*dx)/np.where(ok, den, 1), -1)
    hit = ok & (t > 0) & (u >= 0) & (u <= 1) & (t < maxd); return float(t[hit].min()) if hit.any() else None
def corridor(pl, step=3.0):
    L, Rr, W = [], [], []
    for (x, y), (tx, ty) in resample(pl, step):
        l = ray((x, y), (-ty, tx)); r = ray((x, y), (ty, -tx))
        if l is not None: L.append(l)
        if r is not None: Rr.append(r)
        if l is not None and r is not None: W.append(l+r)
    q = lambda a: {"n": len(a), "p10": round(float(np.percentile(a, 10)), 1), "median": round(float(np.median(a)), 1), "p90": round(float(np.percentile(a, 90)), 1)} if a else None
    return {"left_face_m": q(L), "right_face_m": q(R_ := Rr), "face_to_face_m": q(W)}
out = {}
for nm, pl, w in zip(ROAD_NAMES, game_roads, ROAD_W):
    c = corridor(pl); c["game_corridor_m"] = round(w + 2*2.3, 1); c["game_road_m"] = w; out[nm] = c
# Hill Road true midline: midpoint between the two carriageways
hs = sn_ways["31152564"]["pts"]; mid = []
for (x, y), _ in resample(game_roads[0], 3.0):
    best = None
    for a, b in zip(hs, hs[1:]):
        d = seg_dist((x, y), a, b)
        if best is None or d < best[0]:
            ax, ay = a; bx, by = b; dx, dy = bx-ax, by-ay; L = dx*dx+dy*dy; t = max(0, min(1, ((x-ax)*dx+(y-ay)*dy)/L)); best = (d, (ax+t*dx, ay+t*dy))
    if best[0] < 15: mid.append(((x+best[1][0])/2, (y+best[1][1])/2))
c = corridor(mid); c["note"] = "measured from the midline between both Hill Road carriageways (ways 1053511374 + 31152564)"; out["Hill Road (true midline)"] = c
sep = [pl_dist(p, hs) for p, _ in resample(game_roads[0], 3.0)]; out["Hill Road carriageway separation_m"] = {"median": round(float(np.median([s for s in sep if s < 15])), 2)}
named = {}
dpoly = np.array(district, np.float32); modeled = set(ROAD_WAY) | {"31217220"}
for k, w in sn_ways.items():
    hw = w["tags"].get("highway"); nm = w["tags"].get("name")
    if not nm or not hw or k in modeled or hw in ("footway", "steps", "path", "bus_stop"): continue
    Lin = sum(math.hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(w["pts"], w["pts"][1:]) if cv2.pointPolygonTest(dpoly, a, False) >= 0)
    if Lin > 15:
        r = named.setdefault(nm, {"highway": set(), "oneway": set(), "len_in_district_m": 0.0, "ways": []})
        r["highway"].add(hw); r["oneway"].add(w["tags"].get("oneway", "no")); r["len_in_district_m"] += Lin; r["ways"].append(k)
named = {k: {"highway": sorted(v["highway"]), "oneway": sorted(v["oneway"]), "len_in_district_m": round(v["len_in_district_m"], 1), "ways": v["ways"]} for k, v in sorted(named.items(), key=lambda kv: -kv[1]["len_in_district_m"])}
rep = json.load(open(OUT + r"\compare.json", encoding="utf-8")); rep["corridors"] = out; rep["unmodelled_named_streets"] = named
json.dump(rep, open(OUT + r"\compare.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print(json.dumps(out, indent=1)); print(json.dumps({k: (v["highway"], v["oneway"], v["len_in_district_m"]) for k, v in named.items()}, ensure_ascii=False))
# zoom crops of the district comparison
img = cv2.imread(OUT + r"\game-vs-imagery-district.jpg"); h, w = img.shape[:2]
for nm, (x0, y0, x1, y1) in {"crop-waroda-E-D": (0.14, 0.30, 0.54, 0.62), "crop-chapel-C": (0.58, 0.42, 0.95, 0.72), "crop-hill-road": (0.10, 0.12, 0.90, 0.40)}.items():
    cv2.imwrite(OUT + "\\" + nm + ".jpg", img[int(y0*h):int(y1*h), int(x0*w):int(x1*w)], [cv2.IMWRITE_JPEG_QUALITY, 88])

