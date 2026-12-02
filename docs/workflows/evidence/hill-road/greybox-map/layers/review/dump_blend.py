"""Headless data dump of a layer .blend (QA, read-only: never saves).
blender -b --factory-startup <file.blend> --python dump_blend.py -- <out.json>"""
import bpy, json, sys, numpy as np
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]
KEEP = ("osm_way", "superseded_by", "npc_role", "spawn", "heading_deg", "facing_xz", "kind", "type")
objs = []
meshsum = {}
for me in bpy.data.meshes:
    n = len(me.vertices); a = np.empty(n * 3, np.float64); me.vertices.foreach_get("co", a)
    meshsum[me.name] = [n, len(me.polygons), round(float(a.sum()), 3), round(float(np.abs(a).sum()), 3)]
for o in bpy.context.scene.objects:
    mw = o.matrix_world
    bb = [mw @ Vector(c) for c in o.bound_box] if o.type in ("MESH", "CURVE", "FONT") else [mw.translation]
    mn = [min(v[i] for v in bb) for i in range(3)]; mx = [max(v[i] for v in bb) for i in range(3)]
    r = {"name": o.name, "type": o.type, "coll": [c.name for c in o.users_collection], "loc": list(o.location), "rot": list(o.rotation_euler),
         "scale": list(o.scale), "mw": [list(row) for row in mw], "hide_render": o.hide_render, "bb_min": mn, "bb_max": mx, "parent": o.parent.name if o.parent else None,
         "props": {k: (o[k] if isinstance(o[k], (int, float, str, bool)) else list(o[k])) for k in o.keys() if k in KEEP or k.startswith("L")}}
    if o.type == "MESH":
        r["mesh"] = o.data.name; r["msum"] = meshsum.get(o.data.name); r["mats"] = [m.name if m else None for m in o.data.materials]
    if o.type == "LIGHT":
        r["light"] = {"type": o.data.type, "energy": o.data.energy, "color": list(o.data.color)}
    objs.append(r)
imgs = [{"name": i.name, "filepath": i.filepath, "abs": bpy.path.abspath(i.filepath), "packed": bool(i.packed_file), "size": list(i.size), "users": i.users} for i in bpy.data.images]
scn = bpy.context.scene
sc = {"engine": scn.render.engine, "view": scn.view_settings.view_transform, "look": scn.view_settings.look, "exposure": scn.view_settings.exposure,
      "frame": scn.frame_current, "unit_scale": scn.unit_settings.scale_length, "world": scn.world.name if scn.world else None, "blender": bpy.app.version_string}
mats = {}
for m in bpy.data.materials:
    if not m.use_nodes or not m.node_tree: continue
    em = [(n.inputs["Emission Strength"].default_value) for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED" and "Emission Strength" in n.inputs]
    bc = [list(n.inputs["Base Color"].default_value) for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"]
    im = [n.image.name for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]
    mats[m.name] = {"emit": em, "base": bc, "images": im, "users": m.users}
json.dump({"file": bpy.data.filepath, "scene": sc, "objects": objs, "images": imgs, "materials": mats}, open(out, "w"))
print("DUMPED", len(objs), "objects ->", out)
