"""Headless scale measurement on ranwar-L5.blend (QA, read-only). blender -b --factory-startup ranwar-L5.blend --python scale.py -- <out.json>"""
import bpy, bmesh, json, sys, statistics as st
from collections import defaultdict
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]
res = {}
def q(v):
    v = sorted(v); n = len(v)
    return {"n": n, "min": round(v[0], 2), "p50": round(v[n // 2], 2), "max": round(v[-1], 2)} if n else {"n": 0}
roles = defaultdict(lambda: {"len": [], "wid": [], "h": []})
for o in bpy.context.scene.objects:
    r = o.get("npc_role")
    if r is None or o.type != "MESH": continue
    d = o.dimensions; roles[r]["len"].append(max(d.x, d.y)); roles[r]["wid"].append(min(d.x, d.y)); roles[r]["h"].append(d.z)
res["L4_roles"] = {r: {k: q(v) for k, v in d.items()} for r, d in roles.items()}
lam = defaultdict(list)
for o in bpy.data.collections["L3_StreetLights"].objects:
    mw = o.matrix_world; z = [(mw @ Vector(c)).z for c in o.bound_box]; lam[o.data.name].append(max(z) - min(z))
res["L3_lamp_height_by_mesh"] = {k: q(v) for k, v in lam.items()}
tr = defaultdict(list)
for o in bpy.data.collections["L3_Trees"].objects:
    mw = o.matrix_world; z = [(mw @ Vector(c)).z for c in o.bound_box]; tr[o.name.split("_")[-1] if "kitflora" not in o.name else "kit"].append(max(z) - min(z))
res["L3_tree_height_by_var"] = {k: q(v) for k, v in tr.items()}
def islands(name):
    o = bpy.data.objects.get(name)
    if not o: return []
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bm.faces.ensure_lookup_table()
    seen = set(); isl = []
    for f in bm.faces:
        if f.index in seen: continue
        stack = [f]; seen.add(f.index); vs = set()
        while stack:
            g = stack.pop(); vs.update(v.index for v in g.verts)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen: seen.add(h.index); stack.append(h)
        co = [bm.verts[i].co for i in vs] if False else None
        isl.append(vs)
    bm.verts.ensure_lookup_table()
    boxes = []
    for vs in isl:
        cs = [bm.verts[i].co for i in vs]
        boxes.append([min(c.x for c in cs), min(c.y for c in cs), min(c.z for c in cs), max(c.x for c in cs), max(c.y for c in cs), max(c.z for c in cs)])
    bm.free(); return boxes
db = islands("L2_doors")
res["L2_door_islands"] = {"n": len(db), "h": q([b[5] - b[2] for b in db]), "w": q([max(b[3] - b[0], b[4] - b[1]) for b in db])}
gb = islands("L2_window_glass")
# storey pitch: for each pane, nearest pane directly above (same x/y within 0.25 m)
from collections import defaultdict as dd
cell = dd(list)
for b in gb: cell[(round((b[0] + b[3]) / 2 / 0.25), round((b[1] + b[4]) / 2 / 0.25))].append(b[2])
gaps = []
for zs in cell.values():
    zs.sort(); gaps += [b - a for a, b in zip(zs, zs[1:]) if b - a > 1.5]
res["L2_window_panes"] = {"n": len(gb), "pane_h": q([b[5] - b[2] for b in gb]), "storey_pitch_from_stacked_panes": q(gaps)}
sb = islands("L2_rolling_shutters")
res["L2_shutter_islands"] = {"n": len(sb), "h": q([b[5] - b[2] for b in sb])}
json.dump(res, open(out, "w"), indent=1); print(json.dumps(res, indent=1))
