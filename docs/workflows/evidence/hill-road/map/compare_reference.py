"""Compare the game's original map reference (bundled OSM snapshot 2026-11-20 + hard-coded game geometry)
against the stitched imagery mosaic (STUDY ONLY) and the wider OSM mirror extract. Outputs compare/*.jpg|png|json."""
import cv2, numpy as np, json, os, re, math, xml.etree.ElementTree as ET
ROOT = r"C:\Suresh\Software\Aamchi-Mumbai-Game"; EV = ROOT + r"\docs\workflows\evidence\hill-road"
SCR = EV + r"\reference\study-maps\google-screens"; OUT = EV + r"\map\compare"
SNAP = ROOT + r"\assets\maps\reference\bandra-ranwar-modern-osm-2026-11-20\bandra-ranwar-modern.osm"
WIDE = EV + r"\osm\bandra-wide.osm"; WORLD = ROOT + r"\prototype\world"
O = (72.8260536, 19.0546940); E = 105220.0; N = 111320.0; A_, B_ = 0.11401, 0.99347
ll2en = lambda lo, la: ((lo-O[0])*E, (la-O[1])*N)
xz2en = lambda x, z: (A_*x - B_*z, -B_*x - A_*z)
en2xz = lambda e, n: (A_*e - B_*n, -B_*e - A_*n)
def load(path):
    r = ET.parse(path).getroot()
    nodes = {n.get("id"): ll2en(float(n.get("lon")), float(n.get("lat"))) for n in r.iter("node")}
    ways = {}
    for w in r.iter("way"):
        refs = [x.get("ref") for x in w.iter("nd")]
        ways[w.get("id")] = {"tags": {t.get("k"): t.get("v") for t in w.iter("tag")}, "refs": refs, "pts": [nodes[x] for x in refs if x in nodes]}
    return nodes, ways
sn_nodes, sn_ways = load(SNAP); wd_nodes, wd_ways = load(WIDE)
# ---------- game geometry parsed straight from the tracked scripts (read only)
src = open(WORLD + r"\phase1_world.gd", encoding="utf-8").read()
vec = lambda s: [(float(a), float(b)) for a, b in re.findall(r"Vector2\(\s*([-\d.]+)\s*,\s*([-\d.]+)\s*\)", s)]
block = src[src.index("const ROAD_SOURCE"):src.index("const GULLY_SOURCE")]
game_roads = [[ll2en(*p) for p in vec(row)] for row in re.findall(r"\[(Vector2\(72[^\]]+)\]", block)]
ROAD_NAMES = ["Hill Road", "St Peter's Road", "Waroda Road east", "Waroda Road west"]; ROAD_W = [14.0, 10.0, 8.0, 8.0]
ROAD_WAY = ["1053511374", "31152959", "31152970", "431825049"]
gully = [ll2en(*p) for p in vec(src[src.index("const GULLY_SOURCE"):].split("\n")[0])]
fp = open(WORLD + r"\ranwar_building_footprints.gd", encoding="utf-8").read()
setb = {int(k): (float(a), float(b)) for k, a, b in re.findall(r"(\d+):\s*Vector2\(([-\d.]+),\s*([-\d.]+)\)", fp[fp.index("SETBACKS"):fp.index("const SITES")])}
sites = [(int(w), float(h), [ (float(x), float(z)) for x, z in re.findall(r"Vector2\(([-\d.]+),\s*([-\d.]+)\)", poly)])
         for w, h, poly in re.findall(r"\[(\d+),\s*([\d.]+),\s*\d+,\s*\[(.*?)\]\]", fp[fp.index("const SITES"):], re.S)]
lm = open(WORLD + r"\bandra_landmarks.gd", encoding="utf-8").read(); mh = open(WORLD + r"\meena_hill_road.gd", encoding="utf-8").read()
fac = open(WORLD + r"\bandra_facilities.gd", encoding="utf-8").read(); de = open(WORLD + r"\ranwar_district_edges.gd", encoding="utf-8").read()
points = {"St Peter's Church (landmark)": vec(re.search(r'st_peters_church.*', lm).group(0))[0],
          "Meena (landmark point)": vec(re.search(r'"meena".*', lm).group(0))[0],
          "Waroda cross": vec(re.search(r'WARODA_CROSS.*', lm).group(0))[0],
          "Holy Family Hospital (facility)": vec(re.search(r'holy_family_hospital.*', fac).group(0))[0],
          "Arrival bus stop (facility)": vec(re.search(r'const ARRIVAL.*', fac).group(0))[0]}
meena = [ll2en(*p) for p in vec(mh)]
stubs = [(nm, [ll2en(*p) for p in vec(seg)]) for nm, seg in re.findall(r'"name": "([^"]+)".*?"points": \[(.*?)\]\}', de, re.S)]
ext = re.search(r"EXTENT := Rect2\(([-\d.]+), ([-\d.]+), ([-\d.]+), ([-\d.]+)\)", de).groups(); ex, ez, ew, eh = map(float, ext)
district = [xz2en(ex, ez), xz2en(ex+ew, ez), xz2en(ex+ew, ez+eh), xz2en(ex, ez+eh)]
# ---------- geometry helpers
def seg_dist(p, a, b):
    ax, ay = a; bx, by = b; px_, py = p; dx, dy = bx-ax, by-ay; L = dx*dx+dy*dy
    t = 0 if L == 0 else max(0, min(1, ((px_-ax)*dx+(py-ay)*dy)/L)); return math.hypot(px_-ax-t*dx, py-ay-t*dy)
def pl_dist(p, pl): return min(seg_dist(p, pl[i], pl[i+1]) for i in range(len(pl)-1))
def length(pl): return sum(math.hypot(pl[i+1][0]-pl[i][0], pl[i+1][1]-pl[i][1]) for i in range(len(pl)-1))
def resample(pl, step):
    out = []
    for i in range(len(pl)-1):
        (a, b), (c, d) = pl[i], pl[i+1]; L = math.hypot(c-a, d-b); k = max(1, int(L/step))
        for j in range(k): t = j/k; out.append(((a+(c-a)*t, b+(d-b)*t), ((c-a)/L, (d-b)/L) if L else (1, 0)))
    return out
def iou(p, q):
    allp = np.array(p+q); lo = allp.min(0)-1; s = 10.0
    sz = tuple((np.ceil((allp.max(0)+1-lo)*s)).astype(int)[::-1]); m1 = np.zeros(sz, np.uint8); m2 = m1.copy()
    cv2.fillPoly(m1, [((np.array(p)-lo)*s).astype(np.int32)], 1); cv2.fillPoly(m2, [((np.array(q)-lo)*s).astype(np.int32)], 1)
    u = (m1 | m2).sum(); return float((m1 & m2).sum()/u) if u else 0.0
R = json.load(open(EV + r"\map\georef.json"))
def ui_mask(h, w):
    m = np.ones((h, w), np.uint8); m[h-32:, :] = 0; m[h-140:, :170] = 0; m[h-150:, w-240:] = 0; m[:80, w-140:] = 0; m[300:460, :45] = 0
    m[:3, :] = 0; m[-3:, :] = 0; m[:, :3] = 0; m[:, -3:] = 0; return m
def imagery(e0, e1, n0, n1, res):
    W, H = int((e1-e0)/res), int((n1-n0)/res); acc = np.zeros((H, W, 3), np.float32); cov = np.zeros((H, W), np.float32)
    for f in ["g1-overview.png", "g5-bazar-boran.png", "g6-kc-marg.png", "g2-bj-road.png", "g3-st-roque.png", "g4-hill-road-waroda.png"]:
        r = R[f]; im = cv2.imread(os.path.join(SCR, f)).astype(np.float32); h, w = im.shape[:2]; s = r["m_per_px"]; te, tn = r["top_left_en"]
        M = np.float32([[s/res, 0, (te-e0)/res], [0, s/res, (n1-tn)/res]])
        a = np.clip(cv2.distanceTransform(ui_mask(h, w), cv2.DIST_L2, 5)/40.0, 0, 1)
        wi = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC); wa = cv2.warpAffine(a, M, (W, H))
        acc = acc*(1-wa[..., None]) + wi*wa[..., None]; cov = np.maximum(cov, wa)
    return (acc + 40*(1-cov[..., None])).clip(0, 255).astype(np.uint8), cov
def road_mask(im):
    b, g, r = [im[..., i].astype(np.int16) for i in range(3)]
    spread = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b); v = im.max(axis=2).astype(np.float32)
    std = np.sqrt(np.maximum(cv2.blur(v*v, (7, 7)) - cv2.blur(v, (7, 7))**2, 0))
    m = ((spread <= 12) & (v >= 110) & (v <= 195) & (std < 9)).astype(np.uint8)
    return cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
report = {"sources": {"game_snapshot": "bandra-ranwar-modern-osm-2026-11-20 (osm_base 2026-11-20T01:19:21Z)",
                      "mirror_extract": "osm/bandra-wide.osm (overpass.private.coffee, osm_base 2026-07-15T15:22:01Z - OLDER than the game snapshot)",
                      "imagery": "Google Maps screenshots g1-g6, georeferenced to ~1 m RMS (study only)"}}
# ---------- 1. imagery profile check of the game's road centrelines
RES = 0.5; EE0, EE1, NN0, NN1 = -600, 850, -470, 150
mos, cov = imagery(EE0, EE1, NN0, NN1, RES); mask = road_mask(mos)
def profile(pl, step=4.0, half=22.0):
    offs, wids = [], []
    for (x, y), (tx, ty) in resample(pl, step):
        nx, ny = -ty, tx; ks = np.arange(-half, half+0.01, RES)
        cols = ((x + nx*ks - EE0)/RES).astype(int); rows = ((NN1 - (y + ny*ks))/RES).astype(int)
        ok = (cols >= 0) & (cols < mask.shape[1]) & (rows >= 0) & (rows < mask.shape[0])
        if ok.mean() < 1 or cov[rows, cols].min() < 0.5: continue
        v = mask[rows, cols]; runs = []; i = 0
        while i < len(v):
            if v[i]:
                j = i
                while j+1 < len(v) and v[j+1]: j += 1
                if (j-i+1)*RES >= 4: runs.append((ks[i], ks[j]))
                i = j+1
            else: i += 1
        if not runs: continue
        a, b = min(runs, key=lambda r: 0 if r[0] <= 0 <= r[1] else min(abs(r[0]), abs(r[1])))
        if min(abs(a), abs(b)) > 8 and not (a <= 0 <= b): continue
        offs.append((a+b)/2); wids.append(b-a+RES)
    return np.array(offs), np.array(wids)
roads_out = []
for nm, pl, w, wid in zip(ROAD_NAMES, game_roads, ROAD_W, ROAD_WAY):
    full = sn_ways[wid]["pts"]; tg = sn_ways[wid]["tags"]
    i0 = min(range(len(full)), key=lambda i: math.hypot(full[i][0]-pl[0][0], full[i][1]-pl[0][1])); i1 = min(range(len(full)), key=lambda i: math.hypot(full[i][0]-pl[-1][0], full[i][1]-pl[-1][1]))
    full = full[min(i0, i1):max(i0, i1)+1]
    simp = max(pl_dist(p, pl) for p in full)
    offs, wids = profile(pl)
    row = {"road": nm, "game_width_m": w, "osm_way": wid, "osm_tags": {k: tg[k] for k in ("highway", "name", "oneway", "lanes", "width", "sidewalk") if k in tg},
           "game_nodes": len(pl), "osm_nodes": len(full), "length_m": round(length(pl), 1),
           "simplification_max_dev_m": round(simp, 2),
           "imagery_samples": int(len(offs)), "imagery_centre_offset_median_m": round(float(np.median(offs)), 2) if len(offs) else None,
           "imagery_centre_offset_p90_abs_m": round(float(np.percentile(np.abs(offs), 90)), 2) if len(offs) else None,
           "imagery_band_width_median_m": round(float(np.median(wids)), 1) if len(wids) else None}
    roads_out.append(row)
# Hill Road: second carriageway
hr = sn_ways["1053511374"]["pts"]
others = [(k, w) for k, w in sn_ways.items() if w["tags"].get("name") == "Hill Road" and k != "1053511374" and w["tags"].get("highway")]
near = []
for k, w in others:
    d = [pl_dist(p, hr) for p in w["pts"]]
    if w["pts"] and min(d) < 30 and length(w["pts"]) > 40: near.append((k, w, d))
hill = []
for k, w, d in near:
    hill.append({"way": k, "tags": {t: w["tags"][t] for t in ("highway", "oneway", "lanes", "width") if t in w["tags"]},
                 "length_m": round(length(w["pts"]), 1), "sep_from_game_carriageway_median_m": round(float(np.median(d)), 2)})
gt = sn_ways["1053511374"]["tags"]
report["hill_road"] = {"game_way": {"way": "1053511374", "tags": {t: gt[t] for t in ("highway", "oneway", "lanes", "width") if t in gt}}, "parallel_ways": hill}
report["roads"] = roads_out
# gully vs Nagrana footway
nag = sn_ways["31217220"]["pts"]; report["nagrana_gully"] = {"game_nodes": len(gully), "osm_nodes": len(nag), "max_dev_m": round(max(pl_dist(p, gully) for p in nag), 2),
    "osm_tags": {k: v for k, v in sn_ways["31217220"]["tags"].items() if k in ("highway", "name", "width", "surface")}}
# ---------- 2. buildings: game SITES (+ setbacks) vs snapshot and mirror footprints
bl = []
for w, h, poly in sites:
    sw = sn_ways.get(str(w)); ww = wd_ways.get(str(w))
    osm_xz = [en2xz(*p) for p in sw["pts"][:-1]] if sw else None
    sb = setb.get(w, (0.0, 0.0)); moved = [(x+sb[0], z+sb[1]) for x, z in poly]
    row = {"way": w, "game_height_m": h, "osm_levels": (sw or {"tags": {}})["tags"].get("building:levels"), "osm_name": (sw or {"tags": {}})["tags"].get("name"),
           "setback_xz_m": list(sb), "setback_m": round(math.hypot(*sb), 2),
           "setback_ground_dir": None, "iou_game_vs_snapshot": None, "iou_snapshot_vs_mirror": None, "in_mirror": ww is not None}
    if any(sb):
        e, n = xz2en(*sb); row["setback_ground_dir"] = "%s%s" % ("N" if n > 0.5 else ("S" if n < -0.5 else ""), "E" if e > 0.5 else ("W" if e < -0.5 else ""))
    if osm_xz:
        row["raw_poly_matches_snapshot_max_dev_m"] = round(max(min(math.hypot(x-a, z-b) for a, b in osm_xz) for x, z in poly), 2)
        row["iou_game_vs_snapshot"] = round(iou(moved, osm_xz), 3)
        if ww: row["iou_snapshot_vs_mirror"] = round(iou(osm_xz, [en2xz(*p) for p in ww["pts"][:-1]]), 3)
    bl.append(row)
report["buildings"] = bl
mp = [en2xz(*p) for p in meena]; mw = None
for k, w in sn_ways.items():
    if "building" in w["tags"] and len(w["pts"]) > 3:
        c = np.mean(w["pts"][:-1], 0); mc = np.mean(meena, 0)
        if math.hypot(*(c-mc)) < 8: mw = (k, iou(mp, [en2xz(*p) for p in w["pts"][:-1]]))
report["meena"] = {"nearest_osm_building": mw[0] if mw else None, "iou": round(mw[1], 3) if mw else None}
# ---------- 3. anchors & landmark points
cl = json.load(open(ROOT + r"\assets\maps\reference\bandra-ranwar-modern-osm-2026-11-20\candidate-layout.json", encoding="utf-8-sig"))
lay = json.load(open(WORLD + r"\layout.json", encoding="utf-8-sig")); lay_a = {a["id"]: (a["x"], a["z"]) for a in lay["anchors"]}
anc = []
for a in cl["anchors"]:
    nid = str(a["osm_node_id"]); s = sn_nodes.get(nid); m = wd_nodes.get(nid); xz = en2xz(*ll2en(a["lon"], a["lat"]))
    anc.append({"id": a["id"], "label": a["label"], "node": nid, "layout_json_vs_projection_m": round(math.hypot(xz[0]-lay_a[a["id"]][0], xz[1]-lay_a[a["id"]][1]), 2),
                "snapshot_vs_mirror_shift_m": round(math.hypot(s[0]-m[0], s[1]-m[1]), 2) if s and m else None})
report["anchors"] = anc
def named_feature(nm):
    best = None
    for k, w in list(sn_ways.items()):
        if w["tags"].get("name", "").lower().startswith(nm.lower()) and len(w["pts"]) > 2 and w["pts"][0] == w["pts"][-1]:
            c = tuple(np.mean(w["pts"][:-1], 0)); best = best or (k, c)
    return best
lp = []
for nm, (lo, la) in points.items():
    p = ll2en(lo, la); row = {"point": nm}
    key = {"St Peter's Church (landmark)": "St. Peter", "Holy Family Hospital (facility)": "Holy Family"}.get(nm)
    if key:
        f = named_feature(key)
        if f:
            inside = cv2.pointPolygonTest(np.array(sn_ways[f[0]]["pts"], np.float32), p, True)
            row.update({"osm_way": f[0], "dist_to_osm_centroid_m": round(math.hypot(p[0]-f[1][0], p[1]-f[1][1]), 1), "inside_osm_polygon": bool(inside >= 0)})
    lp.append(row)
sn_root = ET.parse(SNAP).getroot()
stops = [ll2en(float(n.get("lon")), float(n.get("lat"))) for n in sn_root.iter("node") if any(t.get("k") == "highway" and t.get("v") == "bus_stop" for t in n.iter("tag"))]
for row in lp:
    lo, la = points[row["point"]]; p = ll2en(lo, la)
    if row["point"].startswith("Meena"): row["inside_meena_polygon"] = bool(cv2.pointPolygonTest(np.array(meena, np.float32), p, False) >= 0)
    if row["point"] == "Waroda cross": row["dist_to_anchor_E_m"] = round(math.hypot(p[0]-sn_nodes["347181270"][0], p[1]-sn_nodes["347181270"][1]), 1); row["dist_to_waroda_way_m"] = round(pl_dist(p, sn_ways["431825049"]["pts"]), 2)
    if row["point"].startswith("Arrival"):
        row["dist_to_nearest_osm_bus_stop_m"] = round(min(math.hypot(p[0]-q[0], p[1]-q[1]) for q in stops), 1) if stops else None
        row["dist_to_hill_road_game_carriageway_m"] = round(pl_dist(p, sn_ways["1053511374"]["pts"]), 2); row["dist_to_other_carriageway_m"] = round(pl_dist(p, sn_ways["31152564"]["pts"]), 2)
report["landmark_points"] = lp
# ---------- 4. streets inside the game district that the game does not model
dpoly = np.array(district, np.float32)
modeled = set(ROAD_WAY) | {"31217220"}
missing = []
for k, w in sn_ways.items():
    hw = w["tags"].get("highway")
    if not hw or hw in ("bus_stop", "street_lamp", "crossing", "traffic_signals") or k in modeled or len(w["pts"]) < 2: continue
    inside = [p for p in w["pts"] if cv2.pointPolygonTest(dpoly, p, False) >= 0]
    if not inside: continue
    Lin = sum(math.hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(w["pts"], w["pts"][1:]) if cv2.pointPolygonTest(dpoly, a, False) >= 0)
    if Lin < 15: continue
    stubbed = any(min(pl_dist(q, w["pts"]) for q in s) < 3 for _, s in stubs)
    missing.append({"way": k, "name": w["tags"].get("name", "(unnamed)"), "highway": hw, "oneway": w["tags"].get("oneway"), "len_in_district_m": round(Lin, 1), "game_stub": stubbed})
missing.sort(key=lambda r: -r["len_in_district_m"]); report["unmodelled_streets_in_district"] = missing
# ---------- 5. snapshot vs mirror churn (inside snapshot bbox)
bb = (ll2en(72.8243, 19.0505), ll2en(72.8322, 19.0555))
inbb = lambda pts: any(bb[0][0] <= x <= bb[1][0] and bb[0][1] <= y <= bb[1][1] for x, y in pts)
churn = {}
for kind in ("highway", "building"):
    S = {k for k, w in sn_ways.items() if kind in w["tags"] and inbb(w["pts"])}; M = {k for k, w in wd_ways.items() if kind in w["tags"] and inbb(w["pts"])}
    both = S & M; geo = [k for k in both if sn_ways[k]["refs"] != wd_ways[k]["refs"]]
    tag = [k for k in both if sn_ways[k]["tags"] != wd_ways[k]["tags"]]
    churn[kind] = {"snapshot": len(S), "mirror": len(M), "only_snapshot": len(S-M), "only_mirror": len(M-S), "geometry_changed": len(geo), "tags_changed": len(tag),
                   "only_snapshot_named": sorted({sn_ways[k]["tags"].get("name", "") for k in S-M} - {""})[:20]}
report["snapshot_vs_mirror"] = churn
json.dump(report, open(OUT + r"\compare.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
# ---------- images
def put(img, t, o, sc=0.5, col=(255, 255, 255), th=1):
    cv2.putText(img, t, o, cv2.FONT_HERSHEY_SIMPLEX, sc, (0, 0, 0), th+2, cv2.LINE_AA); cv2.putText(img, t, o, cv2.FONT_HERSHEY_SIMPLEX, sc, col, th, cv2.LINE_AA)
STUDY = "STUDY ONLY: Google imagery (Airbus, Maxar) stitched for private QA - not shipped/traced. OSM (c) OpenStreetMap contributors, ODbL 1.0"
# (a) coverage
cvimg = mos.copy(); P = lambda e, n: (int((e-EE0)/RES), int((NN1-n)/RES))
def rect_ll(s, w, n_, e_, col, lbl, dash=False):
    pts = [P(*ll2en(w, s)), P(*ll2en(e_, s)), P(*ll2en(e_, n_)), P(*ll2en(w, n_))]
    cv2.polylines(cvimg, [np.array(pts)], True, col, 2, cv2.LINE_AA); put(cvimg, lbl, (pts[3][0]+6, pts[3][1]+18), 0.5, col)
rect_ll(19.0505, 72.8243, 19.0555, 72.8322, (0, 230, 255), "game OSM snapshot bbox (2026-11-20)")
c = cl["proposed_first_greybox_core"]["bbox_wgs84_south_west_north_east"]; rect_ll(c[0], c[1], c[2], c[3], (255, 255, 255), "proposed greybox core")
cv2.polylines(cvimg, [np.array([P(*p) for p in district], np.int32)], True, (0, 140, 255), 2, cv2.LINE_AA); put(cvimg, "game district EXTENT (collision)", (P(*district[1])[0]-260, P(*district[1])[1]-8), 0.5, (0, 140, 255))
for pl in game_roads: cv2.polylines(cvimg, [np.array([P(*p) for p in pl], np.int32)], False, (255, 255, 0), 3, cv2.LINE_AA)
put(cvimg, "cyan = game drivable loop   yellow box = game's OSM snapshot   white = proposed core   orange = district extent   whole frame = stitched mosaic", (10, 24), 0.55)
put(cvimg, STUDY, (10, cvimg.shape[0]-12), 0.45, (80, 220, 255)); cv2.imwrite(OUT + r"\coverage.jpg", cvimg, [cv2.IMWRITE_JPEG_QUALITY, 88])
# (b) game vs imagery, district zoom at 0.2 m/px
de_ = np.array(district); ZE0, ZE1, ZN0, ZN1 = de_[:, 0].min()-20, de_[:, 0].max()+20, max(de_[:, 1].min()-20, -470), min(de_[:, 1].max()+20, 150)
ZR = 0.25; zimg, _ = imagery(ZE0, ZE1, ZN0, ZN1, ZR); Q = lambda e, n: (int((e-ZE0)/ZR), int((ZN1-n)/ZR))
base = zimg.copy(); ov = zimg.copy()
for k, w in sn_ways.items():
    if "building" in w["tags"] and len(w["pts"]) > 3: cv2.polylines(ov, [np.array([Q(*p) for p in w["pts"]], np.int32)], True, (255, 255, 255), 1, cv2.LINE_AA)
for pl, wd in zip(game_roads, ROAD_W):
    band = np.zeros(ov.shape[:2], np.uint8); cv2.polylines(band, [np.array([Q(*p) for p in pl], np.int32)], False, 255, int(wd/ZR), cv2.LINE_AA)
    ov[band > 0] = (ov[band > 0]*0.6 + np.array([255, 200, 0])*0.4).astype(np.uint8)
for k, w in sn_ways.items():
    hw = w["tags"].get("highway")
    if hw and len(w["pts"]) > 1:
        foot = hw in ("footway", "steps", "path", "pedestrian")
        cv2.polylines(ov, [np.array([Q(*p) for p in w["pts"]], np.int32)], False, (120, 255, 120) if foot else (255, 0, 255), 1 if foot else 2, cv2.LINE_AA)
for w, h, poly in sites:
    sb = setb.get(w, (0, 0)); moved = [xz2en(x+sb[0], z+sb[1]) for x, z in poly]
    cv2.polylines(ov, [np.array([Q(*p) for p in moved], np.int32)], True, (40, 40, 255), 2, cv2.LINE_AA)
    if any(sb):
        a0 = np.mean([Q(*xz2en(x, z)) for x, z in poly], 0).astype(int); a1 = np.mean([Q(*p) for p in moved], 0).astype(int)
        cv2.arrowedLine(ov, tuple(map(int, a0)), tuple(map(int, a1)), (0, 0, 255), 2, tipLength=0.35)
cv2.polylines(ov, [np.array([Q(*p) for p in gully], np.int32)], False, (0, 255, 0), 3, cv2.LINE_AA)
cv2.polylines(ov, [np.array([Q(*p) for p in meena + meena[:1]], np.int32)], True, (0, 255, 255), 2, cv2.LINE_AA)
for nm, s in stubs: cv2.polylines(ov, [np.array([Q(*p) for p in s], np.int32)], False, (0, 165, 255), 5, cv2.LINE_AA)
for a in cl["anchors"]:
    q = Q(*ll2en(a["lon"], a["lat"])); cv2.circle(ov, q, 7, (0, 255, 255), -1); put(ov, a["id"], (q[0]+9, q[1]-9), 0.7, (0, 255, 255), 2)
for nm, (lo, la) in points.items():
    q = Q(*ll2en(lo, la)); cv2.drawMarker(ov, q, (0, 120, 255), cv2.MARKER_TILTED_CROSS, 18, 3); put(ov, nm, (q[0]+10, q[1]+18), 0.5, (0, 200, 255))
cv2.rectangle(ov, (20, 20), (20+int(50/ZR), 30), (255, 255, 255), -1); put(ov, "50 m", (20, 55), 0.6)
put(ov, "cyan band = game road at game width | magenta = OSM roads (snapshot) | green thin = OSM footways | white = OSM buildings | red = game footprints after SETBACKS (arrow = shift)", (10, ov.shape[0]-40), 0.5)
put(ov, "green thick = game Nagrana gully | yellow = Meena | yellow dots = anchors A-F | orange X = landmark/facility points | orange stubs = district stubs.  " + STUDY, (10, ov.shape[0]-14), 0.45, (80, 220, 255))
cv2.imwrite(OUT + r"\game-vs-imagery-district.jpg", ov, [cv2.IMWRITE_JPEG_QUALITY, 88])
sbs = np.concatenate([base, ov], 1); sbs = cv2.resize(sbs, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA); cv2.imwrite(OUT + r"\game-vs-imagery-side-by-side.jpg", sbs, [cv2.IMWRITE_JPEG_QUALITY, 85])

for b in bl: print("  B", b)
print(json.dumps(report["roads"], ensure_ascii=False)); print(json.dumps(lp, ensure_ascii=False))
print("buildings:", len(bl), "with setback:", sum(1 for b in bl if b["setback_m"] > 0), "unmodelled streets:", len(missing))


