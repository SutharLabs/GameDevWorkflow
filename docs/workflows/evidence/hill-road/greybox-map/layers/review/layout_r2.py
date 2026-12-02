"""Layout fidelity checks from the headless dumps (dump-greybox.json, dump-L5.json) and scene.json/kits.json. Writes layout-r2.json (re-review copy of layout.py: reads dump-L5-r2.json and scale-r2.json)."""
import json, math, os, re, collections
import numpy as np
R = os.path.dirname(os.path.abspath(__file__)); MAP = os.path.dirname(os.path.dirname(R))
G = json.load(open(os.path.join(R, "dump-greybox.json"))); L = json.load(open(os.path.join(R, "dump-L5-r2.json")))
S = json.load(open(os.path.join(MAP, "scene.json"), encoding="utf-8")); K = json.load(open(os.path.join(MAP, "kits.json"), encoding="utf-8"))
SC = json.load(open(os.path.join(R, "scale-r2.json")))
g = {o["name"]: o for o in G["objects"]}; l = {o["name"]: o for o in L["objects"]}
out = {}
# ---------------------------------------------------------------- A. greybox objects unchanged
missing = [n for n in g if n not in l]
dmax = 0; dname = None; geo_changed = []; mat_changed = collections.Counter(); hidden_new = []; hidden_bad = []; sup = collections.Counter()
for n, a in g.items():
    b = l.get(n)
    if not b: continue
    # loc/rot/scale (matrix_world of hidden superseded objects is stale in the saved file, so it is not used)
    d = max(max(abs(x - y) for x, y in zip(a[k], b[k])) for k in ("loc", "rot", "scale"))
    if d > dmax: dmax, dname = d, n
    if a.get("msum") != b.get("msum"): geo_changed.append(n)
    if a.get("mats") != b.get("mats"): mat_changed[a["coll"][0]] += 1
    if b["hide_render"] and not a["hide_render"]:
        hidden_new.append(n); s = b["props"].get("superseded_by")
        if s: sup[s] += 1
        else: hidden_bad.append(n)
out["A_greybox_objects"] = {"greybox": len(g), "missing_in_L5": missing, "max_matrix_delta": dmax, "worst": dname,
    "geometry_changed": geo_changed[:20], "geometry_changed_n": len(geo_changed), "material_swaps_by_collection": dict(mat_changed),
    "newly_hidden": len(hidden_new), "superseded_by": dict(sup), "hidden_without_superseded_by": hidden_bad}
bw = [o for o in G["objects"] if o["props"].get("osm_way") is not None]
out["A_buildings"] = {"scene_buildings": len(S["buildings"]), "greybox_osm_objects": len(bw),
    "osm_ways_unique": len({o["props"]["osm_way"] for o in bw}),
    "visible_in_L5": sum(1 for o in bw if not l[o["name"]]["hide_render"]),
    "scene_ways_without_object": [b["way"] for b in S["buildings"] if b["way"] not in {o["props"]["osm_way"] for o in bw}]}
# ---------------------------------------------------------------- B. trees
def hext(o): return ((o["bb_max"][0] - o["bb_min"][0]) + (o["bb_max"][1] - o["bb_min"][1])) / 4
tr = []
for o in L["objects"]:
    m = re.match(r"^L3_(?:tree|palm)_(\d+)", o["name"]); km = re.match(r"^L3_kitflora_(\d+)_", o["name"])
    if m:
        i = int(m.group(1)); t = S["trees"][i]; src = "scene"; gp = [g.get("tree_%d_crown" % i) or g.get("palm_%d_crown" % i), g.get("tree_%d_trunk" % i) or g.get("palm_%d_trunk" % i)]
    elif km:
        i = int(km.group(1)); t = K["trees"][i]; src = "kit"; gp = [x for x in G["objects"] if re.match(r"^kitflora_%d_" % i, x["name"])]
        gp = [x for x in gp if x["name"].endswith("crown")] + [x for x in gp if x["name"].endswith("trunk")]
    else: continue
    x, z = t["xz"]; loc = o["loc"]
    gc = gp[0] if gp and gp[0] else None; gt = gp[1] if len(gp) > 1 and gp[1] else gc
    r = {"name": o["name"], "src": src, "d_scene": math.hypot(loc[0] - x, loc[1] + z),
         "d_greybox_trunk": math.hypot(loc[0] - gt["loc"][0], loc[1] - gt["loc"][1]) if gt else None,
         "crown_r": t["crown_r"], "L3_half_extent": hext(o), "L3_top": o["bb_max"][2],
         "grey_top": max(p["bb_max"][2] for p in gp if p) if gc else None, "grey_half_extent": hext(gc) if gc else None}
    tr.append(r)
def q(v):
    v = sorted(v); n = len(v); return {"n": n, "min": round(v[0], 3), "p05": round(v[n // 20], 3), "p50": round(v[n // 2], 3), "p95": round(v[(19 * n) // 20], 3), "max": round(v[-1], 3)}
out["B_trees"] = {"n": len(tr), "xy_delta_vs_scene_json": q([r["d_scene"] for r in tr]), "xy_delta_vs_greybox_trunk": q([r["d_greybox_trunk"] for r in tr if r["d_greybox_trunk"] is not None]),
    "crown_ratio_L3_halfextent_over_crown_r": q([r["L3_half_extent"] / r["crown_r"] for r in tr]),
    "crown_ratio_L3_over_greybox_halfextent": q([r["L3_half_extent"] / r["grey_half_extent"] for r in tr if r["grey_half_extent"]]),
    "top_ratio_L3_over_greybox": q([r["L3_top"] / r["grey_top"] for r in tr if r["grey_top"]]),
    "top_delta_m": q([r["L3_top"] - r["grey_top"] for r in tr if r["grey_top"]]),
    "worst_xy": sorted(tr, key=lambda r: -(r["d_greybox_trunk"] or 0))[:5],
    "worst_top": sorted([r for r in tr if r["grey_top"]], key=lambda r: abs(r["L3_top"] / r["grey_top"] - 1))[-5:]}
# ---------------------------------------------------------------- C. lamps
ld = []; lmiss = []
for n, a in g.items():
    if not n.startswith("lamp_"): continue
    b = l.get("L3_" + n)
    if not b: lmiss.append(n); continue
    ld.append(max(max(abs(x - y) for x, y in zip(a[k], b[k])) for k in ("loc", "rot", "scale")))
out["C_lamps"] = {"greybox": sum(1 for n in g if n.startswith("lamp_")), "replaced": len(ld), "missing": lmiss, "max_matrix_delta": max(ld) if ld else None}
# ---------------------------------------------------------------- geometry helpers
fps = [(b, np.array(b["fp"])) for b in S["buildings"]]
def pip(x, z, ring):
    c = False; n = len(ring)
    for i in range(n):
        ax, az = ring[i]; bx, bz = ring[(i + 1) % n]
        if (az > z) != (bz > z) and x < ax + (z - az) * (bx - ax) / (bz - az): c = not c
    return c
def seg_dist(px, pz, ring):
    best = 1e9; n = len(ring)
    for i in range(n):
        ax, az = ring[i]; bx, bz = ring[(i + 1) % n]; dx, dz = bx - ax, bz - az; L2 = dx * dx + dz * dz or 1e-9
        t = max(0, min(1, ((px - ax) * dx + (pz - az) * dz) / L2)); best = min(best, math.hypot(px - ax - t * dx, pz - az - t * dz))
    return best
def in_building(x, z, pad=0.0):
    for b, ring in fps:
        if ring[:, 0].min() - pad > x or ring[:, 0].max() + pad < x or ring[:, 1].min() - pad > z or ring[:, 1].max() + pad < z: continue
        if pip(x, z, ring): return b, -seg_dist(x, z, ring)
        if pad and seg_dist(x, z, ring) < pad: return b, seg_dist(x, z, ring)
    return None, None
# kits / landmarks AABBs (visible, non-ground) from the L5 dump
kit_boxes = [o for o in L["objects"] if o["coll"] and o["coll"][0] in ("Kits", "Landmarks") and not o["hide_render"] and o["type"] == "MESH" and (o["bb_max"][2] - o["bb_min"][2]) > 1.0]
def in_kit(x, y):
    return [o["name"] for o in kit_boxes if o["bb_min"][0] < x < o["bb_max"][0] and o["bb_min"][1] < y < o["bb_max"][1]]
cw = np.array(S["roads"]["carriageway"])  # [n,3,2]
def tri_hit(x, z, T):
    a, b, c = T[:, 0], T[:, 1], T[:, 2]
    def s(p, q): return (x - q[:, 0]) * (p[:, 1] - q[:, 1]) - (p[:, 0] - q[:, 0]) * (z - q[:, 1])
    d1, d2, d3 = s(a, b), s(b, c), s(c, a)
    return bool(np.any(~(((d1 < 0) | (d2 < 0) | (d3 < 0)) & ((d1 > 0) | (d2 > 0) | (d3 > 0)))))
on_cw = lambda x, z: tri_hit(x, z, cw)
foot = np.array(S["roads"]["footway"] + S["roads"]["sidewalk"])
on_foot = lambda x, z: tri_hit(x, z, foot)
# ---------------------------------------------------------------- D. L4 life
DIM = {r: (v["len"]["p50"], v["wid"]["p50"]) for r, v in SC["L4_roles"].items()}
life = [o for o in L["objects"] if o["props"].get("npc_role")]
roles = collections.Counter(o["props"]["npc_role"] for o in life)
tag_missing = [o["name"] for o in life if not all(k in o["props"] for k in ("npc_role", "spawn", "heading_deg"))]
veh_roles = {"bus", "rickshaw", "parked_car", "scooter"}
inside_bld = []; corner_bld = []; veh_off = []; ppl_on_cw = 0; in_kits = []; head_err = []
for o in life:
    x, y = o["loc"][0], o["loc"][1]; z = -y; r = o["props"]["npc_role"]
    b, d = in_building(x, z)
    if b: inside_bld.append((o["name"], b["way"], round(-d, 2)))
    ln, wd = DIM[r]; f = o["props"].get("facing_xz", [0, -1]); fx, fz = f; px, pz = -fz, fx
    for sx, sz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        cx = x + fx * sx * ln / 2 + px * sz * wd / 2; cz = z + fz * sx * ln / 2 + pz * sz * wd / 2
        bb, dd = in_building(cx, cz)
        if bb: corner_bld.append((o["name"], bb["way"], round(-dd, 2))); break
    kk = in_kit(x, y)
    if kk: in_kits.append((o["name"], kk[:2]))
    if r in veh_roles and r != "scooter":
        if not on_cw(x, z): veh_off.append((o["name"], r, round(x, 1), round(z, 1), on_foot(x, z)))
    if r in ("pedestrian",) and on_cw(x, z): ppl_on_cw += 1
    # heading vs facing: 0 = facing -Z, 90 = facing -X
    hd = o["props"]["heading_deg"]; ex = (-math.sin(math.radians(hd)), -math.cos(math.radians(hd)))
    if math.hypot(ex[0] - fx, ex[1] - fz) > 0.05: head_err.append((o["name"], hd, f))
scoot_off = sum(1 for o in life if o["props"]["npc_role"] == "scooter" and not on_cw(o["loc"][0], -o["loc"][1]))
out["D_life"] = {"roles": dict(roles), "vehicles": sum(v for k, v in roles.items() if k in veh_roles), "people": sum(v for k, v in roles.items() if k not in veh_roles),
    "missing_tags": tag_missing[:10], "centre_inside_building_fp": inside_bld, "corner_inside_building_fp": corner_bld[:30], "corner_inside_n": len(corner_bld),
    "inside_kit_aabb": in_kits[:20], "inside_kit_aabb_n": len(in_kits), "cars_autos_bus_centre_off_carriageway": veh_off, "scooters_off_carriageway": scoot_off,
    "pedestrians_on_carriageway": ppl_on_cw, "heading_facing_mismatch": head_err[:10], "heading_facing_mismatch_n": len(head_err)}
# ---------------------------------------------------------------- E. L4 vs L3 clipping (trunks, lamps, ground props)
trunks = [(t["xz"][0], t["xz"][1], max(0.25, t.get("trunk_r", 0.3))) for t in S["trees"]] + [(t["xz"][0], t["xz"][1], 0.35) for t in K["trees"]]
lamps = [(o["loc"][0], -o["loc"][1], 0.15) for o in L["objects"] if o["name"].startswith("L3_lamp_")]
gprops = [o for o in L["objects"] if o["coll"] and o["coll"][0] == "L3_Props" and o["bb_min"][2] < 1.0]
def rect_circle(o, cx, cz, cr):
    x, z = o["loc"][0], -o["loc"][1]; ln, wd = DIM[o["props"]["npc_role"]]; fx, fz = o["props"].get("facing_xz", [0, -1]); px, pz = -fz, fx
    dx, dz = cx - x, cz - z; u = dx * fx + dz * fz; v = dx * px + dz * pz
    qu = max(-ln / 2, min(ln / 2, u)); qv = max(-wd / 2, min(wd / 2, v)); return math.hypot(u - qu, v - qv) < cr
clip = collections.Counter(); clip_ex = []
for o in life:
    x, z = o["loc"][0], -o["loc"][1]
    for kind, lst in (("trunk", trunks), ("lamp", lamps)):
        for cx, cz, cr in lst:
            if abs(cx - x) < 8 and abs(cz - z) < 8 and rect_circle(o, cx, cz, cr): clip[kind] += 1; clip_ex.append((o["name"], kind, round(cx, 1), round(cz, 1))); break
    for p in gprops:
        if p["bb_min"][0] - 0.05 < x < p["bb_max"][0] + 0.05 and p["bb_min"][1] - 0.05 < o["loc"][1] < p["bb_max"][1] + 0.05:
            clip["ground_prop"] += 1; clip_ex.append((o["name"], p["name"])); break
out["E_L4_vs_L3_clipping"] = {"counts": dict(clip), "examples": clip_ex[:15]}
# ---------------------------------------------------------------- F. L3 ground props
pp = []
for p in gprops:
    x, z = p["loc"][0], -p["loc"][1]; b, d = in_building(x, z)
    pp.append({"name": p["name"], "in_building": b["way"] if b else None, "depth": round(-d, 2) if b else None, "on_carriageway": on_cw(x, z), "in_kit": in_kit(x, p["loc"][1])[:1]})
roof = [o for o in L["objects"] if o["coll"] and o["coll"][0] == "L3_Props" and o["bb_min"][2] >= 1.0]
roof_off = []
for p in roof:
    x, z = p["loc"][0], -p["loc"][1]; b, d = in_building(x, z)
    if not b and not in_kit(x, p["loc"][1]): roof_off.append(p["name"])
out["F_L3_props"] = {"ground_props": len(gprops), "ground_in_building": [r for r in pp if r["in_building"]], "ground_on_carriageway": [r["name"] for r in pp if r["on_carriageway"]],
    "ground_in_kit_aabb": [r for r in pp if r["in_kit"]], "roof_props": len(roof), "roof_props_not_over_footprint": roof_off}
# ---------------------------------------------------------------- G. L1 marking heights vs road surfaces
streets = [o for o in L["objects"] if o["coll"] and o["coll"][0] in ("Streets",)]
out["G_L1"] = {o["name"]: {"z_min": round(o["bb_min"][2], 4), "z_max": round(o["bb_max"][2], 4)} for o in L["objects"] if o["name"].startswith("L1_")}
out["G_L1"].update({"street:" + o["name"]: {"z_min": round(o["bb_min"][2], 4), "z_max": round(o["bb_max"][2], 4)} for o in streets})
# ---------------------------------------------------------------- H. images / provenance
imgs = L["images"]
out["H_images"] = [{"name": i["name"], "filepath": i["filepath"], "packed": i["packed"], "size": i["size"], "users": i["users"]} for i in imgs]
out["H_reference_used"] = [i["filepath"] for i in imgs if "reference" in i["filepath"].lower() or "street-view" in i["filepath"].lower() or "google" in i["filepath"].lower()]
json.dump(out, open(os.path.join(R, "layout-r2.json"), "w"), indent=1, default=str)
for k, v in out.items():
    s = json.dumps(v, default=str); print(k, s[:1500]); print()
