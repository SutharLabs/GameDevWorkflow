"""Build the greybox scene description for the whole mapped district.

Inputs (all already in evidence/hill-road):
  typology/buildings.json            OSM footprints (ODbL) + type + height estimate
  typology/open-spaces-landmarks.json grounds, pitches, campuses, wayside crosses, shrines
  typology/trees-study.json          crown positions read from screenshots (STUDY ONLY: density guidance)
  map/street-network.json            OSM street centrelines with corrected/proposed widths

Output: scene.json (game x/z metres, y up) consumed by build_greybox.py inside Blender,
and street-lights.json (rule-based proposal: OSM has no highway=street_lamp here).
Run from evidence\\hill-road:
  uv run --no-project --with shapely python -X utf8 greybox-map\\prep_greybox.py
"""
import json, math, os, random
import shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree

HERE = os.path.dirname(os.path.abspath(__file__)); EV = os.path.dirname(HERE)
load = lambda p: json.load(open(os.path.join(EV, p), encoding="utf-8-sig"))
B = load(r"typology\buildings.json")["buildings"]
OS = load(r"typology\open-spaces-landmarks.json")
TR = load(r"typology\trees-study.json")["trees"]
SN = load(r"map\street-network.json")["ways"]
rnd = random.Random(20261127)
A, Bc = 0.11401, 0.99347                       # projection: x = a e - b n ; z = -(b e + a n)
en2xz_dir = lambda de, dn: (A * de - Bc * dn, -(Bc * de + A * dn))
r2 = lambda v: round(v, 2)


def polys(g):
    return [g] if g.geom_type == "Polygon" else [p for p in getattr(g, "geoms", []) if p.geom_type == "Polygon"]


def tris(g):
    """Constrained Delaunay triangles of a (multi)polygon, as [[x,z]*3]."""
    out = []
    for p in polys(g.buffer(0)):
        if p.area < 0.05: continue
        for t in shapely.constrained_delaunay_triangles(p).geoms:
            c = list(t.exterior.coords)[:3]
            if Polygon(c).area > 1e-4: out.append([[r2(x), r2(z)] for x, z in c])
    return out


# ---------------------------------------------------------------- streets
CARRIAGE = {"secondary", "tertiary", "residential", "service", "living_street", "unclassified"}
lines = []
for w in SN:
    ln = LineString(w["xz"])
    if ln.length < 0.5: continue
    lines.append({"ln": ln, "hw": w["highway"], "w": float(w["proposed_width_m"] or 3.0), "name": w["name"], "way": w["osm_way"]})
# keep streets only where the district is mapped (buildings + 45 m); OSM ways run on far beyond the footprint extract
study = unary_union([Polygon(b["footprint_xz"]).buffer(0) for b in B]).buffer(45).buffer(-20)
clipped = []
for l in lines:
    g = l["ln"].intersection(study)
    for part in ([g] if g.geom_type == "LineString" else [p for p in getattr(g, "geoms", []) if p.geom_type == "LineString"]):
        if part.length >= 0.5: clipped.append(dict(l, ln=part))
lines = clipped
carr_lines = [l for l in lines if l["hw"] in CARRIAGE]
carriage = unary_union([l["ln"].buffer(l["w"] / 2, cap_style="round", join_style="round") for l in carr_lines])
footway = unary_union([l["ln"].buffer(l["w"] / 2, cap_style="round") for l in lines if l["hw"] not in CARRIAGE]).difference(carriage)
bpoly = {b["way"]: Polygon(b["footprint_xz"]).buffer(0) for b in B}
bunion = unary_union(list(bpoly.values()))
side_src = [l for l in lines if l["hw"] in ("secondary", "tertiary")]
sidewalk = unary_union([l["ln"].buffer(l["w"] / 2 + 1.6, cap_style="flat") for l in side_src]).difference(carriage).difference(bunion.buffer(0.05)).difference(footway)
sidewalk = unary_union([p for p in polys(sidewalk) if p.area > 2])

# ---------------------------------------------------------------- buildings
def mrr(p):
    m = p.minimum_rotated_rectangle; c = list(m.exterior.coords)[:4]
    return c, math.dist(c[0], c[1]) >= math.dist(c[1], c[2])


def facing_vec(b):
    if b.get("facing_deg") is None: return None
    t = math.radians(b["facing_deg"]); return en2xz_dir(math.sin(t), math.cos(t))


LANDMARK_H = {"St. Peter's Church": 15.0, "St. Stanislaus High School": 12.2, "St. joseph convent": 12.2,
              "St. Joseph's Convent International School": 12.2, "Marry Grotto": 3.2, "mosque": 8.0}
buildings, extras = [], []
for b in B:
    t = b["type"].split()[0]; p = bpoly[b["way"]]
    h = float(b["height_est_m"] or 6.1); roof = "flat"; parapet = 0.9
    name = b["name"] or ("mosque" if b["osm_building"] == "mosque" else "")
    if t == "T1": roof, parapet, h = "gable", 0.0, 3.4 * max(1, b["levels_est"] or 1)
    elif t == "T8": h, parapet = 2.8, 0.0
    elif t == "T7": h, parapet = 5.4, 0.0
    elif t == "T10": h, parapet = 9.0, 0.0
    elif t == "T9":
        h = LANDMARK_H.get(name, 6.0 if "substation" in name.lower() else 9.0)
        if "substation" in name.lower(): parapet = 0.0
        if name == "St. Peter's Church": roof, parapet = "gable", 0.0
    rec = {"way": b["way"], "type": t, "name": name, "fp": [[r2(x), r2(z)] for x, z in p.exterior.coords][:-1], "h": r2(h),
           "roof": roof, "parapet": parapet, "in_game": b["in_game"]}
    if roof == "gable":
        c, long01 = mrr(p)
        rec.update({"mrr": [[r2(x), r2(z)] for x, z in c], "ridge_along_01": long01, "roof_h": 1.9 if t == "T1" else 6.0})
    buildings.append(rec)
    fv = facing_vec(b)
    if name == "St. Peter's Church" and fv:          # two towers flank the front (ref01)
        c, _ = mrr(p); cx, cz = p.centroid.x, p.centroid.y
        def score(e):
            mx, mz = (e[0][0] + e[1][0]) / 2 - cx, (e[0][1] + e[1][1]) / 2 - cz; L = math.hypot(mx, mz) or 1
            return (mx * fv[0] + mz * fv[1]) / L
        front = max([(c[i], c[(i + 1) % 4]) for i in range(4)], key=score)
        for k, q in enumerate(front):
            ox, oz = cx - q[0], cz - q[1]; L = math.hypot(ox, oz); s = 3.2 / L
            extras.append({"kind": "tower", "xz": [r2(q[0] + ox * s), r2(q[1] + oz * s)], "size": 5.5, "h": 27.0, "name": "St Peter's tower %d" % (k + 1)})
    if name == "mosque":
        c, _ = mrr(p); q = c[0]; ox, oz = p.centroid.x - q[0], p.centroid.y - q[1]; L = math.hypot(ox, oz)
        extras.append({"kind": "minaret", "xz": [r2(q[0] + ox * 1.4 / L), r2(q[1] + oz * 1.4 / L)], "size": 1.8, "h": 18.0, "name": "Mosque minaret"})

# ---------------------------------------------------------------- open spaces and boundary walls
GROUND = {"recreation_ground": "earth", "pitch": "pitch", "park": "green", "grass": "green", "grave_yard": "cemetery", "cemetery": "cemetery",
          "school": "campus", "education": "campus", "hospital": "campus", "place_of_worship": "campus", "studio": "campus", "construction": "site"}
WALLED = {"school", "education", "hospital", "grave_yard", "cemetery", "recreation_ground", "place_of_worship", "studio", "construction"}
ORDER = ["campus", "site", "cemetery", "green", "earth", "pitch"]      # later = drawn on top
opens, walls = [], []
road_cut = carriage.buffer(0.3)
for o in sorted(OS["open_spaces"], key=lambda o: ORDER.index(GROUND[o["kind"]]) if o["kind"] in GROUND else -1):
    kind = o["kind"]
    if kind not in GROUND: continue
    p = Polygon(o["polygon_xz"]).buffer(0); g = GROUND[kind]
    surf = p.difference(bunion).difference(carriage).difference(footway)
    opens.append({"name": o["name"], "kind": kind, "ground": g, "layer": ORDER.index(g), "tris": tris(surf), "area": o["area_m2"]})
    if kind in WALLED and o["area_m2"] >= 300:
        edge = p.exterior.difference(road_cut).difference(bunion.buffer(0.2))
        for seg in getattr(edge, "geoms", [edge]):
            cs = list(seg.coords)
            for a_, b_ in zip(cs, cs[1:]):
                if math.dist(a_, b_) > 0.3: walls.append([[r2(a_[0]), r2(a_[1])], [r2(b_[0]), r2(b_[1])], 1.8])
    if kind == "pitch":                                  # pitch fence
        edge = p.exterior.difference(road_cut).difference(bunion.buffer(0.2))
        for seg in getattr(edge, "geoms", [edge]):
            cs = list(seg.coords)
            for a_, b_ in zip(cs, cs[1:]):
                if math.dist(a_, b_) > 0.3: walls.append([[r2(a_[0]), r2(a_[1])], [r2(b_[0]), r2(b_[1])], 3.0])

shrines = []
for l in OS["landmarks"]:
    if l["kind"] == "wayside cross": shrines.append({"kind": "cross", "xz": l["xz"]})
    elif l["kind"] == "place_of_worship" and l.get("xz") and l.get("name") in ("Grotto", "Mandir"): shrines.append({"kind": "shrine", "xz": l["xz"], "name": l["name"]})

# ---------------------------------------------------------------- trees (study-only positions)
hill_u = unary_union([l["ln"] for l in lines if l["name"] == "Hill Road"])
trees, tstats = [], {"kept": 0, "dropped_in_building": 0, "moved_off_carriageway": 0, "palm": 0}
for t in TR:
    x, z = t["xz"]; r = float(t["crown_radius_m"]); pt = Point(x, z)
    if bunion.contains(pt): tstats["dropped_in_building"] += 1; continue       # trunk position unknowable under a roof
    if carriage.contains(pt):          # push the trunk to the nearest kerb; the crown still overhangs
        bd = carriage.boundary; q = bd.interpolate(bd.project(pt)); dx, dz = q.x - x, q.y - z; L = math.hypot(dx, dz) or 1
        x, z = q.x + dx / L * 0.6, q.y + dz / L * 0.6; tstats["moved_off_carriageway"] += 1
        if bunion.contains(Point(x, z)) or carriage.contains(Point(x, z)): tstats["dropped_in_building"] += 1; continue
    palm = t["context"] == "street-edge" and hill_u.distance(Point(x, z)) < 12
    cr = min(max(r, 1.8), 8.0); vr = cr * 0.72
    over_road = carriage.distance(Point(x, z)) < cr + 0.2   # any crown overhang of the final trunk position
    clear = 4.8 if over_road else 2.6               # crown base clearance (review defect D5: >= 4.5 m over roads)
    if palm:
        tstats["palm"] += 1; trees.append({"xz": [r2(x), r2(z)], "kind": "palm", "h": r2(8 + rnd.random() * 4), "crown_r": 2.4})
    else:
        trees.append({"xz": [r2(x), r2(z)], "kind": "broadleaf", "crown_r": r2(cr), "crown_vr": r2(vr), "crown_y": r2(clear + vr + rnd.random() * 0.8), "trunk_r": r2(0.14 + 0.035 * cr)})
    tstats["kept"] += 1

# ---------------------------------------------------------------- street lights (rule-based proposal)
RULE = {"secondary": (30, "both-outer", 9.0), "tertiary": (32, "staggered", 8.0), "residential": (35, "one", 7.0), "living_street": (30, "one", 6.0),
        "unclassified": (35, "one", 7.0), "service": (40, "one", 6.0), "footway": (25, "bracket", 4.5), "path": (25, "bracket", 4.5), "steps": (25, "bracket", 4.5)}
PRIO = list(RULE)
lights, lstats = [], {"placed": 0, "slid_building": 0, "slid_junction": 0, "skipped_spacing": 0, "median_side_skipped": 0, "no_valid_spot": 0}
ttree = STRtree([Point(*t["xz"]) for t in trees])
bbuf = bunion.buffer(0.3); bbound = bunion.boundary
sec = [l for l in lines if l["hw"] == "secondary"]
lamp_pts = []
for l in sorted([l for l in lines if l["hw"] in RULE], key=lambda l: (PRIO.index(l["hw"]), -l["ln"].length)):
    if l["ln"].length < 12: continue
    sp, mode, h = RULE[l["hw"]]; ln = l["ln"]
    n = max(1, int(ln.length // sp)); start = (ln.length - (n - 1) * sp) / 2
    for i in range(n):
        d = start + i * sp
        sides = {"both-outer": (1, -1), "staggered": ((1,) if i % 2 == 0 else (-1,)), "one": (1,), "bracket": ((1,) if i % 2 == 0 else (-1,))}[mode]
        for s in sides:
            done = False
            for shift in (0, 4, -4, 8, -8):          # slide along the road to dodge buildings, junctions and trunks
                dd = min(max(d + shift, 0.5), ln.length - 0.5)
                p0 = ln.interpolate(dd); pa = ln.interpolate(min(dd + 0.5, ln.length)); pb = ln.interpolate(max(dd - 0.5, 0))
                tx, tz = pa.x - pb.x, pa.y - pb.y; L = math.hypot(tx, tz) or 1; tx, tz = tx / L, tz / L; nx, nz = -tz * s, tx * s
                q = Point(p0.x + nx * (l["w"] / 2 + (0.35 if mode == "bracket" else 0.6)), p0.y + nz * (l["w"] / 2 + (0.35 if mode == "bracket" else 0.6)))
                if mode == "both-outer" and any(o is not l and o["name"] == l["name"] and o["ln"].distance(q) < 9 for o in sec):   # median side of a dual carriageway
                    lstats["median_side_skipped"] += 1; done = True; break
                if mode != "bracket" and carriage.contains(q): lstats["slid_junction"] += 1; continue
                if mode != "bracket" and bbuf.contains(q): lstats["slid_building"] += 1; continue
                if mode == "bracket":
                    if carriage.contains(q): continue
                    w_ = bbound.interpolate(bbound.project(q))
                    if w_.distance(q) < 3: q = Point(w_.x + (q.x - w_.x) * 0.02, w_.y + (q.y - w_.y) * 0.02)
                if any(int(k) >= 0 for k in ttree.query(q.buffer(1.2))): q = Point(q.x + tx * 2.0, q.y + tz * 2.0)
                if any(q.distance(o) < 10 for o in lamp_pts): lstats["skipped_spacing"] += 1; done = True; break
                lamp_pts.append(q); done = True; lstats["placed"] += 1
                lights.append({"xz": [r2(q.x), r2(q.y)], "h": h, "arm_dir": [r2(-nx), r2(-nz)], "kind": "bracket" if mode == "bracket" else "pole",
                               "street": l["name"] or "(unnamed %s)" % l["hw"], "hw": l["hw"], "osm_way": l["way"]})
                break
            if not done: lstats["no_valid_spot"] += 1

# ---------------------------------------------------------------- frame and output
allxz = [c for b in buildings for c in b["fp"]] + [c for l in lines for c in l["ln"].coords]
xs, zs = [c[0] for c in allxz], [c[1] for c in allxz]
bounds = [min(xs) - 25, min(zs) - 25, max(xs) + 25, max(zs) + 25]
scene = {"note": "Greybox of Ranwar/Hill Road. Geometry (c) OpenStreetMap contributors, ODbL. Trees: study-only density from screenshots. Street lights: rule-based proposal.",
         "frame": "game x/z metres, y up (Godot). Blender: X=x, Y=-z, Z=y.", "bounds_xz": [r2(v) for v in bounds],
         "north_xz": [r2(v) for v in en2xz_dir(0, 1)],
         "roads": {"carriageway": tris(carriage), "footway": tris(footway), "sidewalk": tris(sidewalk)},
         "road_lines": [{"name": l["name"], "hw": l["hw"], "w": l["w"], "xz": [[r2(x), r2(z)] for x, z in l["ln"].coords]} for l in lines],
         "buildings": buildings, "landmark_extras": extras, "opens": opens, "walls": walls, "shrines": shrines, "trees": trees, "lights": lights,
         "stats": {"buildings": len(buildings), "by_type": {}, "trees": tstats, "lights": lstats, "walls": len(walls), "opens": len(opens), "shrines": len(shrines),
                   "landmark_extras": len(extras), "carriageway_m2": round(carriage.area), "footway_m2": round(footway.area), "sidewalk_m2": round(sidewalk.area)}}
for b in buildings: scene["stats"]["by_type"][b["type"]] = scene["stats"]["by_type"].get(b["type"], 0) + 1
json.dump(scene, open(os.path.join(HERE, "scene.json"), "w", encoding="utf-8"), ensure_ascii=False)
json.dump({"note": "PROPOSAL: OSM has no highway=street_lamp in this area. Rule: secondary 30 m on both outer kerbs (9 m pole); tertiary 32 m staggered (8 m); "
                   "residential/unclassified 35 m one side (7 m); living street 30 m (6 m); service 40 m (6 m); footways/gullies 25 m wall brackets (4.5 m). "
                   "Lamps slide up to 8 m along the road to avoid buildings, junctions and tree trunks; min spacing 10 m. Confirm on site.",
           "lights": lights, "stats": lstats}, open(os.path.join(HERE, "street-lights.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps(scene["stats"], indent=1))
