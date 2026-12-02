"""Building typology, facing, open spaces, trees and landmarks for the Ranwar district.

Geometry and identity: OSM (game snapshot 2026-11-20, plus the older wide extract only where the snapshot has no data). ODbL.
Visual reading (roof colour, canopy): the user's Google screenshots, georeferenced. STUDY ONLY: they inform the
type and placement notes; no outline is traced from them, and nothing here is shipped as-is.
"""
import sys, json, math, re, collections, numpy as np, cv2, xml.etree.ElementTree as ET
from shapely.geometry import Polygon, LineString, Point
from shapely.strtree import STRtree
from shapely.ops import unary_union
sys.argv = [sys.argv[0]]
SRC = r"C:\Suresh\Software\Aamchi-Mumbai-Game\docs\workflows\evidence\hill-road\map\compare_reference.py"
exec(open(SRC, encoding="utf-8-sig").read().split("report = {")[0])
OUT = EV + r"\typology"; RES = 0.3; MARGIN = 40.0
DIST = Polygon(district).buffer(MARGIN)
e0, n0, e1, n1 = DIST.bounds; n1 = min(n1, 148.0); n0 = max(n0, -468.0)
def snap_bbox_contains(p):  # snapshot bbox in e/n
    lo0, la0 = ll2en(72.8243, 19.0505); lo1, la1 = ll2en(72.8322, 19.0555); return lo0 <= p[0] <= lo1 and la0 <= p[1] <= la1
compass = lambda deg: ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][int(((deg % 360) + 22.5) // 45) % 8]

# ---------------- OSM objects (snapshot first; wide only outside the snapshot bbox)
def nodes_with_tags(path):
    out = {}
    for n in ET.parse(path).getroot().iter("node"):
        t = {x.get("k"): x.get("v") for x in n.iter("tag")}
        if t: out[n.get("id")] = (ll2en(float(n.get("lon")), float(n.get("lat"))), t)
    return out
sn_tag_nodes = nodes_with_tags(SNAP); wd_tag_nodes = nodes_with_tags(WIDE)
def pick_ways(pred):
    res = {}
    for k, w in sn_ways.items():
        if pred(w["tags"]) and len(w["pts"]) > 1: res[k] = (w, "snapshot")
    for k, w in wd_ways.items():
        if k not in res and pred(w["tags"]) and len(w["pts"]) > 1 and not snap_bbox_contains(np.mean(w["pts"], 0)): res[k] = (w, "wide-2026-07")
    return res
B = {}
for k, (w, src) in pick_ways(lambda t: "building" in t).items():
    if len(w["pts"]) < 4: continue
    try: poly = Polygon(w["pts"]).buffer(0)
    except Exception: continue
    if poly.area < 6 or not DIST.contains(poly.centroid): continue
    B[k] = {"way": k, "src": src, "tags": w["tags"], "poly": poly}
streets = []
for k, (w, src) in pick_ways(lambda t: t.get("highway") in ("primary", "secondary", "tertiary", "residential", "unclassified", "living_street", "service", "footway", "steps", "path", "pedestrian")).items():
    ls = LineString(w["pts"])
    if ls.distance(DIST) < 60: streets.append({"way": k, "name": w["tags"].get("name", ""), "hw": w["tags"]["highway"], "geom": ls})
ROAD_HALF = {"primary": 5, "secondary": 3.5, "tertiary": 3.0, "residential": 2.5, "unclassified": 2.5, "living_street": 2.0, "service": 1.75, "footway": 0.9, "steps": 0.75, "path": 0.75, "pedestrian": 1.5}
st_tree = STRtree([s["geom"] for s in streets])
areas = pick_ways(lambda t: any(k in t for k in ("leisure", "landuse")) or t.get("amenity") in ("school", "hospital", "place_of_worship", "grave_yard", "parking", "studio"))
gates = [p for p, t in sn_tag_nodes.values() if t.get("barrier") == "gate" and DIST.contains(Point(p))]
gates += [p for p, t in wd_tag_nodes.values() if t.get("barrier") == "gate" and DIST.contains(Point(p)) and not snap_bbox_contains(p)]
pois = [(p, t) for p, t in sn_tag_nodes.values() if DIST.contains(Point(p)) and any(k in t for k in ("amenity", "shop", "tourism", "office", "craft")) and t.get("amenity") not in ("parking_entrance", "bicycle_parking")]
crosses = [(p, t) for p, t in sn_tag_nodes.values() if t.get("historic") == "wayside_cross" and DIST.contains(Point(p))]

# ---------------- imagery classes (study only)
img, cov = imagery(e0, e1, n0, n1, RES)
H_, W_ = img.shape[:2]; px = lambda e, n: ((e - e0) / RES, (n1 - n) / RES)
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV); h, s, v = [hsv[..., i].astype(np.int16) for i in range(3)]
vv = v.astype(np.float32); tex = np.sqrt(np.maximum(cv2.blur(vv * vv, (5, 5)) - cv2.blur(vv, (5, 5)) ** 2, 0))
CLS = collections.OrderedDict([
    ("tile_red", ((h <= 12) | (h >= 168)) & (s >= 85) & (v >= 85)),
    ("tile_brown", (h >= 6) & (h <= 22) & (s >= 45) & (s < 120) & (v >= 60) & (v < 175)),
    ("tarp_blue", (h >= 92) & (h <= 130) & (s >= 60) & (v >= 70)),
    ("sheet_grey", (s < 28) & (v >= 95) & (v < 178)),
    ("concrete_light", (s < 45) & (v >= 178)),
    ("cream_paint", (h >= 10) & (h <= 32) & (s >= 25) & (s < 75) & (v >= 150)),
    ("canopy", (h >= 28) & (h <= 95) & (s >= 40) & (v >= 35) & (v < 210) & (tex >= 7)),
    ("turf", (h >= 40) & (h <= 95) & (s >= 60) & (tex < 7)),
    ("dirt", (h >= 8) & (h <= 24) & (s >= 50) & (v >= 120) & (tex < 9)),
    ("dark", v < 65)])
def poly_mask(poly, erode_m=0.0):
    m = np.zeros((H_, W_), np.uint8)
    polys = [poly] if poly.geom_type == "Polygon" else list(poly.geoms)
    for p in polys:
        cv2.fillPoly(m, [np.array([px(*c) for c in p.exterior.coords], np.int32)], 1)
    if erode_m > 0: m = cv2.erode(m, np.ones((int(2 * erode_m / RES) + 1,) * 2, np.uint8))
    return m.astype(bool) & (cov > 0.6)
def fractions(m):
    n = int(m.sum())
    return ({k: round(float((c & m).sum()) / n, 3) for k, c in CLS.items()}, n) if n else ({}, 0)

# ---------------- canopy -> crowns (study-only placement hints)
can = (CLS["canopy"] & (cov > 0.6)).astype(np.uint8)
can = cv2.morphologyEx(cv2.morphologyEx(can, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
dt = cv2.distanceTransform(can, cv2.DIST_L2, 5) * RES
peaks = (dt >= 1.6) & (dt == cv2.dilate(dt, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(5.0 / RES) | 1,) * 2)))
ys, xs = np.where(peaks); order = np.argsort(-dt[ys, xs]); taken = np.zeros_like(can); trees = []
bld_union = unary_union([b["poly"] for b in B.values()]); street_buf = unary_union([s["geom"].buffer(ROAD_HALF[s["hw"]] + 2.3) for s in streets if s["hw"] not in ("footway", "steps", "path")])
for i in order:
    x, y = xs[i], ys[i]
    if taken[y, x]: continue
    r = float(min(dt[y, x] * 1.15, 9.0)); e, n = e0 + x * RES, n1 - y * RES; pt = Point(e, n)
    if not DIST.contains(pt): continue
    cv2.circle(taken, (int(x), int(y)), int(r / RES * 0.8), 1, -1)
    ctx = "over-building" if bld_union.contains(pt) else ("street-edge" if street_buf.contains(pt) else "compound-or-open")
    trees.append({"id": "T%03d" % (len(trees) + 1), "en": [round(e, 1), round(n, 1)], "xz": [round(c, 1) for c in en2xz(e, n)], "crown_radius_m": round(r, 1), "context": ctx})

# ---------------- per building
def nearest_street(pt, maxd=45):
    best = None
    for i in st_tree.query(pt.buffer(maxd)):
        s = streets[int(i)]; d = s["geom"].distance(pt)
        if best is None or d < best[0]: best = (d, s)
    return best
def facing(poly, cen, big=False):
    """Front edge = edge whose outward normal ray reaches a street soonest (roads preferred over footpaths)."""
    ring = list(poly.exterior.coords) if poly.geom_type == "Polygon" else list(max(poly.geoms, key=lambda g: g.area).exterior.coords)
    ccw = Polygon(ring).exterior.is_ccw; best = None
    for a, b in zip(ring, ring[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 2.0: continue
        tx, ty = (b[0] - a[0]) / L, (b[1] - a[1]) / L; nx, ny = (ty, -tx) if ccw else (-ty, tx)
        m = ((a[0] + b[0]) / 2 + nx * 0.2, (a[1] + b[1]) / 2 + ny * 0.2); ray = LineString([m, (m[0] + nx * 40, m[1] + ny * 40)])
        for i in st_tree.query(ray):
            s = streets[int(i)]; inter = ray.intersection(s["geom"])
            if inter.is_empty: continue
            d = Point(m).distance(inter); blocked = ray.intersection(bld_union.difference(poly.buffer(0.3)))
            if not blocked.is_empty and Point(m).distance(blocked) < d - 0.5: continue
            pen = {"footway": 2.6 if big else 1.35, "steps": 2.6 if big else 1.35, "path": 2.6 if big else 1.35, "service": 1.25 if big else 1.0}.get(s["hw"], 1.0) * (0.8 if s["name"] else 1.0)
            score = d * pen - min(L, 12) * 0.15
            if best is None or score < best[0]: best = (score, d, s, (nx, ny), L)
    return best
NAME_APT = re.compile(r"apartment|apts|chs|heights?|tower|residency|manor|plaza|court|mansion|building|blossoms|estate|heritage|park|nagar|sadan|palace", re.I)
NAME_HOUSE = re.compile(r"villa|cottage|house|ville|manzil|kunj|ranch|bungalow|home", re.I)
INST = {"church": "church", "chapel": "church", "mosque": "mosque", "convent": "school", "grotto": "shrine", "school": "school", "college": "school", "hospital": "hospital", "studio": "film studio", "substation": "utility"}
bpolys = [b["poly"] for b in B.values()]; bkeys = list(B); btree = STRtree(bpolys)
def outer(g): return max(g.geoms, key=lambda q: q.area) if g.geom_type == "MultiPolygon" else g
poi_at = collections.defaultdict(list)
for p, t in pois:
    pt = Point(p); cand = [(bpolys[int(i)].distance(pt), bkeys[int(i)]) for i in btree.query(pt.buffer(12))]
    if cand: poi_at[min(cand)[1]].append(t.get("name") or t.get("amenity") or t.get("shop"))
in_area = {}
for k, (w, src) in areas.items():
    if len(w["pts"]) < 4: continue
    ap = Polygon(w["pts"]).buffer(0)
    for i in btree.query(ap):
        if ap.contains(bpolys[int(i)].centroid): in_area.setdefault(bkeys[int(i)], w["tags"].get("name") or w["tags"].get("amenity") or w["tags"].get("leisure") or w["tags"].get("landuse"))
recs = []
for k, b in B.items():
    t, poly = b["tags"], b["poly"]; c = poly.centroid; area = poly.area
    mrr = poly.minimum_rotated_rectangle; xy = list(mrr.exterior.coords); s1 = math.dist(xy[0], xy[1]); s2 = math.dist(xy[1], xy[2])
    fr, npx = fractions(poly_mask(poly, 0.6 if area > 40 else 0.0))
    nb = [bkeys[int(i)] for i in btree.query(poly.buffer(0.8)) if bkeys[int(i)] != k and bpolys[int(i)].distance(poly) < 0.8]
    nm = t.get("name", ""); bt = t.get("building", "yes"); low = (nm + " " + bt + " " + t.get("amenity", "")).lower()
    f = facing(poly, c, big=area > 400 or "amenity" in t or bt in ("church", "school", "mosque")); ns = nearest_street(c)
    ring15 = c.buffer(15); cover = sum(bpolys[int(i)].intersection(ring15).area for i in btree.query(ring15)) / ring15.area
    gate = min(gates, key=lambda g: c.distance(Point(g)), default=None); gd = c.distance(Point(gate)) if gate else 1e9
    lv = t.get("building:levels"); lv = int(float(lv)) if lv and re.match(r"^\d+(\.\d+)?$", lv) else None
    tile = fr.get("tile_red", 0) + fr.get("tile_brown", 0); tin = fr.get("tarp_blue", 0) + fr.get("sheet_grey", 0); tarp = fr.get("tarp_blue", 0); light = fr.get("concrete_light", 0) + fr.get("cream_paint", 0)
    # ---- classification
    inst = next((v for kk, v in INST.items() if kk in low or t.get("amenity") == kk or bt == kk), None)
    if t.get("power") == "substation" or "substation" in low: inst = "utility"
    if inst: typ = "T9 institution / landmark"
    elif bt == "construction": typ = "T10 under construction"
    elif bt in ("shed", "garage", "garages", "hut") or area < 18: typ = "T8 ancillary / shed / kiosk"
    elif (lv or 0) >= 10: typ = "T5 high-rise tower"
    elif bt in ("commercial", "retail", "office") or (poi_at.get(k) and bt not in ("apartments", "residential") and (lv or 3) <= 3 and area < 400): typ = "T6 shop-house / commercial frontage"
    elif bt in ("apartments", "residential") or (lv or 0) >= 3 or (bt == "yes" and area >= 300) or (NAME_APT.search(nm) and not NAME_HOUSE.search(nm)):
        typ = "T4 mid-rise apartment block (CHS)"
    elif area < 60 and cover >= 0.45 and (tarp >= 0.06 or tin >= 0.75) and tile < 0.2: typ = "T7 informal / chawl low-rise (tin and tarp)"
    elif tile >= 0.22 and area < 320: typ = "T1 East Indian cottage (tiled pitched roof)"
    elif bt != "detached" and area < 200 and (len(nb) >= 1 or cover >= 0.33): typ = "T2 gaothan house (dense village plot, flat RCC or tin roof)"
    else: typ = "T3 bungalow / villa (detached, flat or mixed roof)"
    est = lv or {"T1": 1, "T2": 2, "T3": 2, "T4": 4 if area < 200 else (5 if area < 400 else (7 if area < 800 else 8)), "T5": 14, "T6": 2, "T7": 2, "T8": 1, "T9": 2, "T10": 0}[typ.split()[0]]
    rec = {"way": int(k), "src": b["src"], "name": nm, "osm_building": bt, "type": typ, "levels_osm": lv, "levels_est": est,
           "height_est_m": round(est * 3.05 + (1.8 if typ.startswith("T1") else 0.0), 1),
           "area_m2": round(area, 1), "dims_m": [round(max(s1, s2), 1), round(min(s1, s2), 1)],
           "long_axis_bearing_deg": round((math.degrees(math.atan2(*((xy[1][0] - xy[0][0], xy[1][1] - xy[0][1]) if s1 >= s2 else (xy[2][0] - xy[1][0], xy[2][1] - xy[1][1])))) + 360) % 180, 0),
           "centroid_en": [round(c.x, 1), round(c.y, 1)], "centroid_xz": [round(v, 1) for v in en2xz(c.x, c.y)],
           "shared_walls": len(nb), "built_cover_15m": round(cover, 2), "ground_floor_shops": bool(poi_at.get(k)), "roof_mix_study": {k2: v2 for k2, v2 in fr.items() if v2 >= 0.03}, "roof_px": npx,
           "tile_share": round(tile, 2), "tin_share": round(tin, 2), "light_share": round(light, 2), "canopy_over_roof": fr.get("canopy", 0),
           "pois": poi_at.get(k, []), "within": in_area.get(k), "in_game": False,
           "footprint_xz": [[round(v, 2) for v in en2xz(x, y)] for x, y in list(outer(poly).exterior.coords)[:-1]]}
    if f:
        sc, d, s, (nx, ny), L = f; brg = (math.degrees(math.atan2(nx, ny)) + 360) % 360
        rec.update({"faces_street": s["name"] or ("(unnamed %s)" % s["hw"]), "faces_street_way": int(s["way"]), "faces_hw": s["hw"],
                    "facing_deg": round(brg), "facing": compass(brg), "front_edge_m": round(L, 1), "front_gap_m": round(max(0.0, d - ROAD_HALF[s["hw"]]), 1)})
    elif ns:
        rec.update({"faces_street": (ns[1]["name"] or "(unnamed %s)" % ns[1]["hw"]) + " (no clear ray: inner plot)", "faces_hw": ns[1]["hw"], "facing": None, "front_gap_m": None})
    rec["gate_m"] = round(gd, 1) if gd < 25 else None
    rec["setting"] = ("compound with gate" if rec["gate_m"] and (rec.get("front_gap_m") or 0) >= 3 else
                      "street wall (built to the edge)" if (rec.get("front_gap_m") is not None and rec["front_gap_m"] < 2.0) else
                      "front yard / forecourt" if (rec.get("front_gap_m") or 0) >= 2.0 else "inner plot (reached by gully)")
    recs.append(rec)
sites = set(); fp_src = open(WORLD + r"\ranwar_building_footprints.gd", encoding="utf-8").read()
for w in re.findall(r"\[(\d+),\s*[\d.]+,\s*\d+,\s*\[", fp_src[fp_src.index("const SITES"):]): sites.add(int(w))
for r in recs: r["in_game"] = r["way"] in sites

# ---------------- open spaces, landmarks, trees context
opens = []
for k, (w, src) in areas.items():
    if len(w["pts"]) < 4: continue
    t = w["tags"]; ap = Polygon(w["pts"]).buffer(0)
    if not DIST.intersects(ap) or ap.area < 40: continue
    kind = t.get("leisure") or t.get("landuse") or t.get("amenity")
    fr, _ = fractions(poly_mask(ap.difference(bld_union) if ap.difference(bld_union).area > 10 else ap, 0.5))
    tr = [x["id"] for x in trees if ap.contains(Point(*x["en"]))]
    opens.append({"way": int(k), "name": t.get("name", ""), "kind": kind, "sport": t.get("sport"), "surface_osm": t.get("surface"), "area_m2": round(ap.area),
                  "centroid_en": [round(ap.centroid.x, 1), round(ap.centroid.y, 1)], "centroid_xz": [round(v, 1) for v in en2xz(ap.centroid.x, ap.centroid.y)],
                  "ground_read_study": {k2: v2 for k2, v2 in fr.items() if v2 >= 0.05}, "trees_inside": len(tr),
                  "buildings_inside": sum(1 for r in recs if r["within"] == (t.get("name") or kind)),
                  "polygon_xz": [[round(v, 2) for v in en2xz(x, y)] for x, y in list(outer(ap).exterior.coords)[:-1]]})
lm = []
for p, t in crosses:
    ns = nearest_street(Point(p), 30); lm.append({"kind": "wayside cross", "name": t.get("name", ""), "en": [round(p[0], 1), round(p[1], 1)], "xz": [round(v, 1) for v in en2xz(*p)],
                                             "street": (ns[1]["name"] or ns[1]["hw"]) if ns else None, "dist_to_street_m": round(ns[0], 1) if ns else None})
for p, t in pois:
    if t.get("amenity") in ("place_of_worship", "school", "hospital", "kindergarten", "clinic") or t.get("tourism"):
        lm.append({"kind": t.get("amenity") or t.get("tourism"), "name": t.get("name", ""), "en": [round(p[0], 1), round(p[1], 1)], "xz": [round(v, 1) for v in en2xz(*p)]})
for r in recs:
    if r["type"].startswith("T9"): lm.append({"kind": "landmark building", "name": r["name"] or r["osm_building"], "way": r["way"], "en": r["centroid_en"], "xz": r["centroid_xz"], "faces": r.get("faces_street"), "facing": r.get("facing")})

# ---------------- street frontage summary
front = collections.defaultdict(lambda: collections.Counter())
for r in recs:
    if r.get("faces_street") and r.get("facing"): front[r["faces_street"]][r["type"].split()[0]] += 1
tree_street = collections.Counter()
for x in trees:
    if x["context"] == "street-edge":
        ns = nearest_street(Point(*x["en"]), 15)
        if ns: tree_street[ns[1]["name"] or "(unnamed)"] += 1
summary = {"buildings": len(recs), "by_type": collections.Counter(r["type"] for r in recs), "by_setting": collections.Counter(r["setting"] for r in recs),
           "facing_by_type": {ty: collections.Counter(r.get("facing") for r in recs if r["type"] == ty) for ty in sorted(set(r["type"] for r in recs))},
           "frontage_by_street": {k: dict(v) for k, v in sorted(front.items(), key=lambda kv: -sum(kv[1].values())) if sum(v.values()) >= 4},
           "trees": len(trees), "trees_by_context": collections.Counter(x["context"] for x in trees), "street_trees_by_street": dict(tree_street.most_common()),
           "canopy_cover_district": round(float(can[poly_mask(Polygon(district))].mean()), 3), "gates": len(gates), "wayside_crosses": len(crosses), "pois": len(pois),
           "in_game_buildings": sum(r["in_game"] for r in recs)}
json.dump({"note": "OSM geometry (ODbL). roof_mix_study / ground_read_study / trees come from Google screenshots: STUDY ONLY hints.", "summary": summary, "buildings": recs},
          open(OUT + r"\buildings.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=dict)
json.dump({"open_spaces": opens, "landmarks": lm}, open(OUT + r"\open-spaces-landmarks.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
json.dump({"note": "STUDY ONLY: crown positions read from Google screenshots. Use as density/placement guidance and confirm on site; do not ship as surveyed data.",
           "trees": trees}, open(OUT + r"\trees-study.json", "w", encoding="utf-8"), indent=1)
import csv
with open(OUT + r"\buildings.csv", "w", newline="", encoding="utf-8-sig") as fh:
    cols = ["way", "name", "type", "osm_building", "levels_osm", "levels_est", "height_est_m", "area_m2", "dims_m", "faces_street", "facing", "facing_deg", "front_gap_m", "setting", "shared_walls", "gate_m", "tile_share", "tin_share", "light_share", "canopy_over_roof", "pois", "within", "in_game", "centroid_xz", "src"]
    wr = csv.writer(fh); wr.writerow(cols)
    for r in sorted(recs, key=lambda r: (r["type"], -r["area_m2"])): wr.writerow([r.get(c) if not isinstance(r.get(c), list) else " | ".join(map(str, r.get(c))) for c in cols])

# ---------------- maps
COL = {"T1": (40, 70, 200), "T2": (60, 140, 230), "T3": (90, 200, 240), "T4": (200, 160, 90), "T5": (150, 60, 60), "T6": (200, 60, 200),
       "T7": (200, 120, 40), "T8": (150, 150, 150), "T9": (30, 30, 30), "T10": (120, 120, 120)}
LBL = {"T1": "T1 East Indian cottage (tile roof)", "T2": "T2 gaothan house (dense plot)", "T3": "T3 bungalow / villa", "T4": "T4 mid-rise apartment (CHS)", "T5": "T5 high-rise tower",
       "T6": "T6 shop-house / commercial", "T7": "T7 informal / chawl (tin, tarp)", "T8": "T8 shed / kiosk", "T9": "T9 institution / landmark", "T10": "T10 under construction"}
def draw(base, alpha):
    im = base.copy(); ov = im.copy()
    for o in opens:
        w = areas[str(o["way"])][0]; col = (60, 170, 60) if o["kind"] in ("park", "garden", "grass", "playground", "recreation_ground", "pitch") else (90, 110, 160)
        cv2.polylines(im, [np.array([px(*p) for p in w["pts"]], np.int32)], True, col, 2, cv2.LINE_AA)
    for r in recs:
        poly = B[str(r["way"])]["poly"]; c = COL[r["type"].split()[0]]
        for p in ([poly] if poly.geom_type == "Polygon" else poly.geoms):
            pts = np.array([px(*q) for q in p.exterior.coords], np.int32); cv2.fillPoly(ov, [pts], c); cv2.polylines(im, [pts], True, c, 1, cv2.LINE_AA)
    im = cv2.addWeighted(ov, alpha, im, 1 - alpha, 0)
    for s in streets:
        if s["hw"] not in ("footway", "steps", "path"): cv2.polylines(im, [np.array([px(*p) for p in s["geom"].coords], np.int32)], False, (255, 255, 255), 1, cv2.LINE_AA)
    for x in trees:
        cv2.circle(im, tuple(int(v) for v in px(*x["en"])), int(x["crown_radius_m"] / RES), (40, 190, 40), 1, cv2.LINE_AA)
    for r in recs:
        if r.get("facing_deg") is None: continue
        cx, cy = px(*r["centroid_en"]); a = math.radians(r["facing_deg"]); L = 10 / RES if r["area_m2"] > 150 else 6 / RES
        cv2.arrowedLine(im, (int(cx), int(cy)), (int(cx + math.sin(a) * L), int(cy - math.cos(a) * L)), (0, 0, 0), 2, cv2.LINE_AA, tipLength=0.35)
        cv2.arrowedLine(im, (int(cx), int(cy)), (int(cx + math.sin(a) * L), int(cy - math.cos(a) * L)), (255, 255, 255), 1, cv2.LINE_AA, tipLength=0.35)
    for g in gates: cv2.drawMarker(im, tuple(int(v) for v in px(*g)), (0, 220, 255), cv2.MARKER_TILTED_CROSS, 9, 2)
    for p, t in crosses:
        q = tuple(int(v) for v in px(*p)); cv2.line(im, (q[0], q[1] - 9), (q[0], q[1] + 9), (0, 0, 255), 3); cv2.line(im, (q[0] - 6, q[1] - 4), (q[0] + 6, q[1] - 4), (0, 0, 255), 3)
    cv2.polylines(im, [np.array([px(*p) for p in district], np.int32)], True, (0, 140, 255), 2, cv2.LINE_AA)
    y = 24
    for k2, l in LBL.items():
        cv2.rectangle(im, (10, y - 14), (28, y + 2), COL[k2], -1); cv2.putText(im, "%s  (%d)" % (l, sum(1 for r in recs if r["type"].startswith(k2 + " "))), (34, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 3, cv2.LINE_AA)
        cv2.putText(im, "%s  (%d)" % (l, sum(1 for r in recs if r["type"].startswith(k2 + " "))), (34, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA); y += 21
    for l in ["arrow = facing (front edge to street)", "green circle = tree crown (study read)", "yellow x = gate (OSM)", "red cross = wayside cross (OSM)", "green/blue outline = open space / institution (OSM)"]:
        cv2.putText(im, l, (12, y), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(im, l, (12, y), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (255, 255, 255), 1, cv2.LINE_AA); y += 19
    return im
cv2.imwrite(OUT + r"\typology-over-imagery.jpg", draw(img, 0.42), [cv2.IMWRITE_JPEG_QUALITY, 88])
paper = np.full_like(img, 236); paper[..., 0] = 226
clean = draw(paper, 0.85)
cv2.putText(clean, "Building data (c) OpenStreetMap contributors, ODbL. Tree crowns: study read of screenshots, placement guidance only.", (10, H_ - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (40, 40, 40), 1, cv2.LINE_AA)
cv2.imwrite(OUT + r"\typology-map.png", clean)
# type sample sheet (study): up to 6 examples per type, 40 m crops centred on the building
tiles = []
for k2 in LBL:
    ex = sorted([r for r in recs if r["type"].startswith(k2 + " ")], key=lambda r: (-(r["roof_px"] > 30), -r["area_m2"]))
    ex = ex[:: max(1, len(ex) // 6)][:6]; row = []
    for r in ex:
        cx, cy = px(*r["centroid_en"]); hw = int(20 / RES); x0, y0 = int(cx) - hw, int(cy) - hw
        crop = np.full((2 * hw, 2 * hw, 3), 40, np.uint8); xa, ya, xb, yb = max(0, x0), max(0, y0), min(W_, x0 + 2 * hw), min(H_, y0 + 2 * hw)
        if xb > xa and yb > ya: crop[ya - y0:yb - y0, xa - x0:xb - x0] = img[ya:yb, xa:xb]
        poly = B[str(r["way"])]["poly"]; pp = poly if poly.geom_type == "Polygon" else max(poly.geoms, key=lambda g: g.area)
        cv2.polylines(crop, [np.array([(px(*q)[0] - x0, px(*q)[1] - y0) for q in pp.exterior.coords], np.int32)], True, COL[k2], 2, cv2.LINE_AA)
        crop = cv2.resize(crop, (200, 200)); cv2.putText(crop, (r["name"] or str(r["way"]))[:22], (4, 194), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1, cv2.LINE_AA)
        row.append(crop)
    while len(row) < 6: row.append(np.full((200, 200, 3), 30, np.uint8))
    lab = np.full((200, 230, 3), 30, np.uint8)
    for j, wd in enumerate(re.findall(r".{1,22}(?:\s|$)", LBL[k2] + " (%d)" % sum(1 for r in recs if r["type"].startswith(k2 + " ")))):
        cv2.putText(lab, wd.strip(), (8, 40 + j * 24), cv2.FONT_HERSHEY_SIMPLEX, 0.55, COL[k2], 2, cv2.LINE_AA)
    tiles.append(np.hstack([lab] + row))
sheet = np.vstack(tiles); cv2.putText(sheet, "STUDY ONLY - Google imagery crops, 40 m square, OSM outline overlaid", (240, sheet.shape[0] - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (80, 220, 255), 1, cv2.LINE_AA)
cv2.imwrite(OUT + r"\type-samples.jpg", sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])
print(json.dumps(summary, indent=1, default=dict, ensure_ascii=False))


