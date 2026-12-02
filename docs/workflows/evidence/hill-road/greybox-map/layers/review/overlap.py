"""Mesh-level interpenetration check on ranwar-L5.blend (QA, read-only).
Dynamic set: L4 people/vehicles and L3 ground props. Static set: visible Buildings, Kits, Landmarks, L2_Facades, L3 props/lamps/trees, other L4.
blender -b --factory-startup ranwar-L5.blend --python overlap.py -- <out.json>"""
import bpy, bmesh, json, sys, collections
from mathutils.bvhtree import BVHTree
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]
dg = bpy.context.evaluated_depsgraph_get()
def top(o): return o.users_collection[0].name if o.users_collection else "-"
def aabb(o):
    mw = o.matrix_world; cs = [mw @ Vector(c) for c in o.bound_box]
    return [min(c[i] for c in cs) for i in range(3)], [max(c[i] for c in cs) for i in range(3)]
cache = {}
def bvh(o):
    if o.name not in cache:
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); cache[o.name] = BVHTree.FromBMesh(bm); bm.free()
    return cache[o.name]
STATIC = ("Buildings", "Kits", "Landmarks", "L2_Facades", "L3_Props", "L3_StreetLights", "L3_Trees", "L4_People", "L4_Vehicles")
objs = [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.hide_render and top(o) in STATIC]
box = {o.name: aabb(o) for o in objs}
dyn = [o for o in objs if top(o) in ("L4_People", "L4_Vehicles") or (top(o) == "L3_Props" and box[o.name][0][2] < 1.0)]
# grid over static for speed (large objects go in a global list)
CELL = 20.0; grid = collections.defaultdict(list); big = []
for o in objs:
    mn, mx = box[o.name]
    if (mx[0] - mn[0]) > 200 or (mx[1] - mn[1]) > 200: big.append(o); continue
    for i in range(int(mn[0] // CELL), int(mx[0] // CELL) + 1):
        for j in range(int(mn[1] // CELL), int(mx[1] // CELL) + 1): grid[(i, j)].append(o)
hits = collections.Counter(); ex = collections.defaultdict(list); seen = set()
for d in dyn:
    mn, mx = box[d.name]; cand = set(big)
    for i in range(int(mn[0] // CELL), int(mx[0] // CELL) + 1):
        for j in range(int(mn[1] // CELL), int(mx[1] // CELL) + 1): cand.update(grid[(i, j)])
    for s in cand:
        if s is d: continue
        key = tuple(sorted((d.name, s.name)))
        if key in seen: continue
        smn, smx = box[s.name]
        if any(mn[k] > smx[k] or mx[k] < smn[k] for k in range(3)): continue
        seen.add(key)
        pairs = bvh(d).overlap(bvh(s))
        if pairs:
            dr = d.get("npc_role") or d.name.split("_")[1]; k = "%s x %s" % (dr, top(s)); hits[k] += 1
            if len(ex[k]) < 8: ex[k].append([d.name, s.name, len(pairs), [round(v, 1) for v in d.location]])
res = {"dynamic": len(dyn), "static": len(objs), "hits": dict(hits), "examples": ex}
json.dump(res, open(out, "w"), indent=1); print(json.dumps(res, indent=1))
