"""Checks on the greybox scene and its exported .glb.

  uv run --no-project --with shapely python -X utf8 greybox-map/validate.py          (scene.json rules)
  blender -b --factory-startup --python greybox-map/validate.py -- --glb              (re-import ranwar-greybox.glb, count objects)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))

if "--glb" in sys.argv:
    import bpy, re
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, "ranwar-greybox.glb"))
    names = [o.name for o in bpy.data.objects]
    cnt = lambda rx: sum(1 for n in names if re.match(rx, n))
    res = {"objects": len(names), "buildings": cnt(r"T\d+_\d+"), "trees_trunks": cnt(r"(tree|palm)_\d+_trunk"), "lamps": cnt(r"lamp_\d+"),
           "shrines": cnt(r"shrine_\d+"), "roads": cnt(r"(carriageway|footways|sidewalks)"), "ground": cnt(r"ground$")}
    s = json.load(open(os.path.join(HERE, "scene.json"), encoding="utf-8"))
    ov = json.load(open(os.path.join(HERE, "cameras.json"), encoding="utf-8")).get("overrides", {}) if os.path.exists(os.path.join(HERE, "cameras.json")) else {}
    kits_on = os.path.exists(os.path.join(HERE, "kits.json")) and ov
    res.update({"kit_objects": cnt(r"kit_"), "kit_flora_trunks": cnt(r"kitflora_\d+_.*_trunk"), "grass": cnt(r"grass_")})
    exp_b = len(s["buildings"]) - ov.get("replaced_buildings", 0)
    exp_t = len(s["trees"]) - ov.get("cleared_trees", 0)
    ok = res["buildings"] == exp_b and res["lamps"] == len(s["lights"]) and res["trees_trunks"] == exp_t
    if kits_on: ok = ok and res["kit_objects"] > 0 and res["kit_flora_trunks"] > 0
    if os.path.exists(os.path.join(HERE, "grass.json")): ok = ok and res["grass"] > 0
    print("GLB", json.dumps(res))
    print("EXPECTED", json.dumps({"buildings": exp_b, "lamps": len(s["lights"]), "trees_trunks": exp_t, "overrides": ov}))
    print("GLB_OK" if ok else "GLB_MISMATCH")
    sys.exit(0)

from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

S = json.load(open(os.path.join(HERE, "scene.json"), encoding="utf-8"))
carr = unary_union([Polygon(t) for t in S["roads"]["carriageway"]]).buffer(0)
blds = unary_union([Polygon(b["fp"]).buffer(0) for b in S["buildings"]])
fails = {}
def fail(k, item): fails.setdefault(k, []).append(item)

for l in S["lights"]:
    p = Point(l["xz"])
    if blds.buffer(-0.05).contains(p): fail("lamp_inside_building", l["xz"])
    if l["kind"] == "pole" and carr.buffer(-0.05).contains(p): fail("pole_on_carriageway", l["xz"])
for t in S["trees"]:
    p = Point(t["xz"])
    if carr.buffer(-0.05).contains(p): fail("trunk_on_carriageway", t["xz"])
    if blds.buffer(-0.05).contains(p): fail("trunk_inside_building", t["xz"])
    if t["kind"] == "broadleaf" and carr.intersects(p.buffer(t["crown_r"])):
        base = t["crown_y"] - t["crown_vr"]
        if base < 4.5: fail("crown_over_road_below_4.5m", [t["xz"], round(base, 2)])
pts = [Point(l["xz"]) for l in S["lights"]]
close = sum(1 for i, a in enumerate(pts) for b in pts[i + 1:] if a.distance(b) < 10)
if close: fail("lamps_closer_than_10m", close)

extra = {}
gp = os.path.join(HERE, "grass.json")
if os.path.exists(gp):      # grass may touch kerbs/walls but must not cover carriageway or sit under roofs (0.5 m2 per patch tolerance)
    GR = json.load(open(gp, encoding="utf-8"))
    for p in GR["patches"]:
        g = Polygon(p["ring_xz"], p.get("holes_xz") or []).buffer(0)
        if g.intersection(carr).area > 0.5 + 0.01 * g.area: fail("grass_on_carriageway", [p.get("cls"), round(g.intersection(carr).area, 1)])
        if g.intersection(blds).area > 0.5 + 0.01 * g.area: fail("grass_under_building", [p.get("cls"), round(g.intersection(blds).area, 1)])
    extra["grass_patches"] = len(GR["patches"]); extra["grass_m2"] = round(sum(p["area_m2"] for p in GR["patches"]))
kp = os.path.join(HERE, "kits.json")
if os.path.exists(kp):
    K = json.load(open(kp, encoding="utf-8"))
    kept = unary_union([Polygon(b["fp"]).buffer(0) for b in S["buildings"] if b["way"] not in set(K["replace_buildings"])])
    for t in K["trees"]:
        p = Point(t["xz"])
        if carr.buffer(-0.05).contains(p): fail("kit_tree_on_carriageway", t["xz"])
        if kept.buffer(-0.05).contains(p): fail("kit_tree_inside_building", t["xz"])
    for c in K["cameras"]:
        if kept.contains(Point(c["eye_xz"])): fail("camera_inside_building", c["name"])
    for g in K["groups"]:
        if not g["prims"]: fail("empty_kit_group", g["name"])
    extra["kit_groups"] = len(K["groups"]); extra["kit_prims"] = sum(len(g["prims"]) for g in K["groups"]); extra["kit_trees"] = len(K["trees"])
    extra["cameras"] = len(K["cameras"])

print("SCENE", json.dumps({"buildings": len(S["buildings"]), "lights": len(S["lights"]), "trees": len(S["trees"]), **extra,
                           "checks_failed": {k: (len(v) if isinstance(v, list) else v) for k, v in fails.items()}}))
for k, v in fails.items(): print(" ", k, v[:5] if isinstance(v, list) else v)
print("SCENE_OK" if not fails else "SCENE_ISSUES")
