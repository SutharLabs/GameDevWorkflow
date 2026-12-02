"""Grass layer for the greybox map -> greybox-map/grass.json (read by build_greybox.py and annotate.py).

Run from docs/workflows/evidence/hill-road after prep_greybox.py:
  uv run --no-project --with opencv-python-headless --with numpy --with shapely python -X utf8 greybox-map/grass.py [--no-hint]

Sources, in priority order (each patch keeps its provenance):
  osm   explicit OSM grass: landuse=grass/meadow/greenfield/village_green, leisure=park/garden,
        natural=grassland/scrub/heath, pitch with surface=grass. Always grass.
  study open ground whose role prior (below) is confirmed or rejected by the user's Google screenshots.
        The mosaic only VOTES per parcel x 8 m cell (green-ground share outside tree crowns);
        every edge comes from OSM parcels, buildings and streets. Never traced. STUDY ONLY.
  rule  same priors where the mosaic has no coverage (or with --no-hint): grass when the prior >= 0.5.
Free land = study area - buildings (+0.6 m plinth) - carriageway - sidewalk - footways (+0.3 m).
Villa / campus front paths (2.5 m) from the door side to the street stay paved.
"""
import json, math, os, sys, collections
import numpy as np, cv2, shapely
from shapely.geometry import Polygon, Point, LineString, MultiPoint, box
from shapely.ops import unary_union
from shapely.strtree import STRtree

HERE = os.path.dirname(os.path.abspath(__file__)); EVD = os.path.dirname(HERE)
NO_HINT = "--no-hint" in sys.argv
ARGS = list(sys.argv)
sys.argv = [sys.argv[0]]
exec(open(os.path.join(EVD, "map", "compare_reference.py"), encoding="utf-8-sig").read().split("report = {")[0])
load = lambda p: json.load(open(os.path.join(EVD, p), encoding="utf-8-sig"))
S = json.load(open(os.path.join(HERE, "scene.json"), encoding="utf-8"))
BLD = {b["way"]: b for b in load(r"typology\buildings.json")["buildings"]}
OSL = load(r"typology\open-spaces-landmarks.json")["open_spaces"]
TRS = load(r"typology\trees-study.json")["trees"]
a, b_ = 0.11401, 0.99347
xz2en_ = lambda x, z: (a * x - b_ * z, -b_ * x - a * z)
en2xz_ = lambda e, n: (a * e - b_ * n, -(b_ * e + a * n))
r2 = lambda v: round(v, 2)
TYPE_OF = {b["way"]: b["type"].split()[0] for b in S["buildings"]}


def pick_ways(pred):
    """Snapshot ways first; the wide extract only outside the snapshot bbox (same rule as typology.py)."""
    lo0, la0 = ll2en(72.8243, 19.0505); lo1, la1 = ll2en(72.8322, 19.0555)
    inside = lambda p: lo0 <= p[0] <= lo1 and la0 <= p[1] <= la1
    res = {k: (w, "snapshot") for k, w in sn_ways.items() if pred(w["tags"]) and len(w["pts"]) > 1}
    for k, w in wd_ways.items():
        if k not in res and pred(w["tags"]) and len(w["pts"]) > 1 and not inside(np.mean(w["pts"], 0)): res[k] = (w, "wide-2026-07")
    return res


def polys(g):
    return [g] if g.geom_type == "Polygon" else [p for p in getattr(g, "geoms", []) if p.geom_type == "Polygon"]


def tris(g):
    out = []
    for p in polys(g.buffer(0)):
        if p.area < 0.05: continue
        for t in shapely.constrained_delaunay_triangles(p).geoms:
            c = list(t.exterior.coords)[:3]
            if Polygon(c).area > 1e-4: out.append([[r2(x), r2(z)] for x, z in c])
    return out


# ---------------------------------------------------------------- free land
tri_union = lambda T: unary_union([Polygon(t) for t in T]).buffer(0.01).buffer(-0.01)
carr, side, foot = tri_union(S["roads"]["carriageway"]), tri_union(S["roads"]["sidewalk"]), tri_union(S["roads"]["footway"])
bpoly = {b["way"]: Polygon(b["fp"]).buffer(0) for b in S["buildings"]}
bunion = unary_union(list(bpoly.values()))
study = bunion.buffer(45).buffer(-20)
x0, z0, x1, z1 = S["bounds_xz"]
hard = unary_union([carr, side, foot.buffer(0.3), bunion.buffer(0.6)] + [Point(s["xz"]).buffer(0.9) for s in S["shrines"]])
free = study.intersection(box(x0, z0, x1, z1)).difference(hard).buffer(0)

# ---------------------------------------------------------------- OSM grass (explicit)
GRASS_TAGS = {("landuse", "grass"): "lawn", ("landuse", "village_green"): "lawn", ("leisure", "park"): "lawn", ("leisure", "garden"): "lawn",
              ("landuse", "meadow"): "rough", ("landuse", "greenfield"): "rough", ("natural", "grassland"): "rough", ("natural", "scrub"): "rough",
              ("natural", "heath"): "rough"}
osm_grass = []
for k, (w, src) in pick_ways(lambda t: any((kk, t.get(kk)) in GRASS_TAGS for kk in ("landuse", "leisure", "natural"))
                             or (t.get("leisure") == "pitch" and t.get("surface") in ("grass", "artificial_turf"))).items():
    if len(w["pts"]) < 4: continue
    t = w["tags"]; cls = next((GRASS_TAGS[(kk, t.get(kk))] for kk in ("landuse", "leisure", "natural") if (kk, t.get(kk)) in GRASS_TAGS), "lawn")
    if t.get("surface") == "artificial_turf": cls = "turf"
    try: p = Polygon([en2xz_(*q) for q in w["pts"]]).buffer(0)
    except Exception: continue
    p = p.intersection(free)
    if p.area >= 2: osm_grass.append({"way": k, "name": t.get("name", ""), "tag": next(f"{kk}={t[kk]}" for kk in ("leisure", "landuse", "natural", "surface") if kk in t), "cls": cls, "geom": p})
osm_u = unary_union([g["geom"] for g in osm_grass]) if osm_grass else Polygon()

# ---------------------------------------------------------------- roles: open-space regions, then building plots
ROLE_OF_KIND = {"pitch": "pitch", "recreation_ground": "maidan", "grave_yard": "cemetery", "cemetery": "cemetery", "school": "campus",
                "education": "campus", "hospital": "campus", "place_of_worship": "campus", "construction": "site", "park": "park", "grass": "park"}
ROLE_PRIOR = {"park": (0.9, "lawn"), "campus": (0.5, "lawn"), "cemetery": (0.6, "rough"), "maidan": (0.3, "rough"), "site": (0.3, "rough"),
              "pitch": (0.0, "rough"), "open": (0.35, "rough")}
TYPE_PRIOR = {"T1": (0.6, "lawn"), "T3": (0.6, "lawn"), "T4": (0.4, "lawn"), "T5": (0.45, "lawn"), "T9": (0.55, "lawn"), "T2": (0.15, "rough"),
              "T6": (0.1, "rough"), "T7": (0.05, "rough"), "T8": (0.15, "rough"), "T10": (0.25, "rough")}
SETTING_ADJ = {"compound with gate": 0.1, "front yard / forecourt": 0.0, "inner plot": -0.05, "street wall": -0.15}
remaining = free.difference(osm_u)
regions = []
order = ["park", "pitch", "cemetery", "maidan", "campus", "site"]
for role in order:
    for o in OSL:
        if ROLE_OF_KIND.get(o["kind"]) != role or not o.get("polygon_xz"): continue
        g = Polygon(o["polygon_xz"]).buffer(0).intersection(remaining)
        if g.area < 2: continue
        remaining = remaining.difference(g)
        regions.append({"role": role, "name": o["name"] or o["kind"], "geom": g, "surface": o.get("surface_osm")})

# building plots: leftover land is split per 8 m cell piece below and owned by the nearest building within 18 m
BW = list(bpoly.keys()); btree = STRtree([bpoly[w] for w in BW])
regions.append({"role": "rest", "name": "plots / verges", "geom": remaining})

# front paths stay paved: villas, landmarks, CHS compounds
paths = []
for b in S["buildings"]:
    bt = BLD.get(b["way"], {}); t = b["type"].split()[0]
    if t not in ("T1", "T3", "T4", "T5", "T9") or bt.get("facing_deg") is None: continue
    th = math.radians(bt["facing_deg"]); dx, dz = en2xz_(math.sin(th), math.cos(th))
    c = bpoly[b["way"]].centroid; L = max(bt.get("dims_m") or [10]) / 2 + (bt.get("front_gap_m") or 3) + 4
    paths.append(LineString([(c.x, c.y), (c.x + dx * L, c.y + dz * L)]).buffer(1.25, cap_style="flat"))
path_u = unary_union(paths).difference(bunion) if paths else Polygon()

# ---------------------------------------------------------------- imagery hint (study only)
hint_ok = False
if not NO_HINT:
    en_pts = [xz2en_(x, z) for x, z in (free.bounds[:2], free.bounds[2:], (free.bounds[0], free.bounds[3]), (free.bounds[2], free.bounds[1]))]
    E0, E1 = min(p[0] for p in en_pts), max(p[0] for p in en_pts); N0, N1 = max(min(p[1] for p in en_pts), -468.0), min(max(p[1] for p in en_pts), 148.0)
    RES = 0.5
    img, cov = imagery(E0, E1, N0, N1, RES)
    Hh, Ww = img.shape[:2]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV); h, s, v = [hsv[..., i].astype(np.int16) for i in range(3)]
    vv = v.astype(np.float32); tex = np.sqrt(np.maximum(cv2.blur(vv * vv, (5, 5)) - cv2.blur(vv, (5, 5)) ** 2, 0))
    turf = ((h >= 35) & (h <= 95) & (s >= 60) & (v >= 75) & (tex < 7)).astype(np.uint8)
    turf = cv2.morphologyEx(turf, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))   # >= 2.5 m smooth patches
    canopy = ((h >= 28) & (h <= 110) & (s >= 35) & ((v < 75) | (tex >= 7))).astype(np.uint8)
    crowns = np.zeros((Hh, Ww), np.uint8)
    for t in TRS:
        e, n = xz2en_(*t["xz"]); cv2.circle(crowns, (int((e - E0) / RES), int((N1 - n) / RES)), int(float(t["crown_radius_m"]) / RES), 1, -1)
    hidden = cv2.dilate(np.maximum(canopy & (1 - turf), crowns), np.ones((3, 3), np.uint8))
    ground_green = turf.astype(bool)
    valid = (cov > 0.6) & (hidden == 0)          # ground under tree crowns is unseen: those cells fall back to the rule
    hint_ok = True

    def hint(poly):
        """Green-ground share inside an x/z polygon, outside tree crowns. None when the mosaic does not cover it."""
        ring = [((e - E0) / RES, (N1 - n) / RES) for e, n in (xz2en_(x, z) for x, z in poly.exterior.coords)]
        xs, ys = [p[0] for p in ring], [p[1] for p in ring]
        c0, r0, c1, r1 = max(int(min(xs)), 0), max(int(min(ys)), 0), min(int(max(xs)) + 2, Ww), min(int(max(ys)) + 2, Hh)
        if c1 <= c0 or r1 <= r0: return None
        m = np.zeros((r1 - r0, c1 - c0), np.uint8)
        cv2.fillPoly(m, [np.array([(x - c0, y - r0) for x, y in ring], np.int32)], 1)
        m = m.astype(bool); tot = int(m.sum()); vm = m & valid[r0:r1, c0:c1]; nv = int(vm.sum())
        if tot == 0 or nv < 24 or nv < 0.35 * tot: return None
        return float(ground_green[r0:r1, c0:c1][vm].mean())

# ---------------------------------------------------------------- decide per region x 8 m cell
CELL = 8.0
gx = np.arange(math.floor(x0 / CELL) * CELL, x1 + CELL, CELL); gz = np.arange(math.floor(z0 / CELL) * CELL, z1 + CELL, CELL)
grid = [box(x, z, x + CELL, z + CELL) for x in gx for z in gz]; gtree = STRtree(grid)
acc = collections.defaultdict(list)          # (cls, prov) -> polygons
stats = collections.Counter(); role_area = collections.Counter(); role_grass = collections.Counter()
def prior_for(r, pc):
    if r["role"] == "rest":
        j = btree.nearest(pc.centroid); w = BW[int(j)]
        if bpoly[w].distance(pc.centroid) > 18: return (*ROLE_PRIOR["open"], "open verge")
        t = TYPE_OF[w]; p0, cls = TYPE_PRIOR.get(t, (0.2, "rough"))
        return p0 + SETTING_ADJ.get(BLD.get(w, {}).get("setting"), 0.0), cls, "plot " + t
    if r["name"] in PHOTO_OVERRIDE: return PHOTO_OVERRIDE[r["name"]]
    p0, cls = ROLE_PRIOR[r["role"]]
    if r["role"] == "pitch" and r.get("surface") == "grass": p0, cls = 1.0, "lawn"
    return p0, cls, r["role"]
# Street View observations override the role prior (study only: reference/street-view/STREET_VIEW_NOTES.md)
PHOTO_OVERRIDE = {"General Arun Kumar Vaidya Playground": (-1.0, "rough", "maidan (photo sv05-07: bare earth to the perimeter path)")}


for r in regions:
    core = r["geom"].buffer(-6) if r["role"] == "maidan" else Polygon()   # playgrounds: worn earth middle, grass at the edges
    for g in polys(r["geom"]):
        if g.area < 3: continue
        for i in gtree.query(g):
            piece = g.intersection(grid[int(i)])
            for pc in polys(piece):
                if pc.area < 1.5 or 2 * pc.area / pc.length < 0.9: continue
                p0, cls, key = prior_for(r, pc); role_area[key] += pc.area
                pr = p0 - (0.25 if (not core.is_empty and core.contains(pc.centroid)) else 0.0)
                hv = hint(pc) if hint_ok else None
                if hv is None:
                    ok, prov = pr >= 0.5, "rule"
                else:
                    ok, prov = 0.4 * pr + 0.6 * min(1.0, hv / 0.40) >= 0.5, "study"
                stats[(prov, ok)] += 1
                if ok: acc[(cls, prov)].append(pc); role_grass[key] += pc.area

# ---------------------------------------------------------------- smooth, de-overlap, output
def smooth(gs):
    g = unary_union(gs)
    g = g.buffer(1.5, join_style="round").buffer(-1.5, join_style="round").buffer(-0.6).buffer(0.6)
    return g.intersection(free).difference(path_u).buffer(0)

layers = []
taken = Polygon()
for cls_, prov, geom in ([(g["cls"], "osm", g["geom"]) for g in osm_grass] +
                         [(c, p, smooth(acc[(c, p)])) for p in ("study", "rule") for c in ("lawn", "rough") if acc[(c, p)]]):
    geom = geom.difference(taken).buffer(0)
    parts = [q for q in polys(geom) if q.area >= 5]
    if not parts: continue
    geom = unary_union(parts); taken = unary_union([taken, geom])
    layers.append({"cls": cls_, "prov": prov, "area_m2": round(geom.area), "geom": geom})

out = {"note": "Grass layer. osm = explicit OSM grass (ODbL). rule = role prior only. study = role prior confirmed by the Google-screenshot "
               "green-ground share per parcel x 8 m cell (STUDY ONLY: votes, never traced; edges are OSM parcels/buildings/streets). Confirm on site.",
       "hint_used": hint_ok, "cell_m": CELL,
       "totals_m2": {}, "by_role": {k: {"open_m2": round(role_area[k]), "grass_m2": round(role_grass[k]),
                                        "share": round(role_grass[k] / role_area[k], 2) if role_area[k] else 0} for k in sorted(role_area)},
       "osm_features": [{"way": g["way"], "name": g["name"], "tag": g["tag"], "cls": g["cls"], "area_m2": round(g["geom"].area)} for g in osm_grass],
       "decisions": {f"{p}_{'grass' if ok else 'no'}": n for (p, ok), n in sorted(stats.items())},
       "free_land_m2": round(free.area),
       "patches": []}
for L in layers:
    for q in polys(L["geom"]):
        out["patches"].append({"cls": L["cls"], "prov": L["prov"], "area_m2": round(q.area, 1),
                               "ring_xz": [[r2(x), r2(z)] for x, z in q.exterior.coords],
                               "holes_xz": [[[r2(x), r2(z)] for x, z in h_.coords] for h_ in q.interiors], "tris": tris(q)})
    k = f"{L['cls']}_{L['prov']}"; out["totals_m2"][k] = out["totals_m2"].get(k, 0) + L["area_m2"]
out["totals_m2"]["all"] = sum(v for k, v in out["totals_m2"].items())
json.dump(out, open(os.path.join(HERE, "grass.json"), "w", encoding="utf-8"), ensure_ascii=False)
print(json.dumps({k: v for k, v in out.items() if k not in ("patches", "note")}, indent=1, ensure_ascii=False))
print("patches", len(out["patches"]))

if hint_ok and "--diag" in ARGS:
    ov = img.copy(); gm = ground_green.astype(bool)
    tint = ov.copy(); tint[gm] = (255, 0, 255); tint[hidden.astype(bool) & ~gm] = (255, 160, 0)
    ov = cv2.addWeighted(ov, 0.6, tint, 0.4, 0)
    col = {"osm": (255, 255, 255), "study": (0, 255, 255), "rule": (0, 140, 255)}
    for p in out["patches"]:
        ring = np.array([((e - E0) / RES, (N1 - n) / RES) for e, n in (xz2en_(x, z) for x, z in p["ring_xz"])], np.int32)
        cv2.polylines(ov, [ring], True, col[p["prov"]], 1, cv2.LINE_AA)
    cv2.imwrite(os.path.join(HERE, "_grass-diag.jpg"), ov, [cv2.IMWRITE_JPEG_QUALITY, 85])
    print("diag", ov.shape)
