"""Blender (headless) builder for the Ranwar greybox map.

Run from evidence\\hill-road:
  & "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup --python greybox-map\\build_greybox.py -- [--no-render]
Reads greybox-map\\scene.json; writes ranwar-greybox.blend, ranwar-greybox.glb, render-*.png and cameras.json.
Frame: scene is in game x/z (Godot, y up). Blender X = x, Y = -z, Z = y, so the glTF export (+Y up) lands on game coordinates.
"""
import bpy, bmesh, json, math, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, "scene.json"), encoding="utf-8"))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
V = lambda x, z, y=0.0: Vector((x, -z, y))
_opt = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8")) if os.path.exists(os.path.join(HERE, f)) and "--no-" + f.split(".")[0] not in ARGS else None
K = _opt("kits.json") or {"groups": [], "trees": [], "cameras": [], "replace_buildings": [], "drop_extras": [], "clear_walls": [], "clear_trees": []}
GR = _opt("grass.json")
REPLACE = set(K["replace_buildings"])

def inside(pt, ring):
    x, z = pt; c = False
    for (ax, az), (bx, bz) in zip(ring, ring[1:] + ring[:1]):
        if (az > z) != (bz > z) and x < ax + (z - az) * (bx - ax) / (bz - az): c = not c
    return c
in_any = lambda pt, rings: any(inside(pt, r) for r in rings)
COUNTS = {"replaced_buildings": 0, "dropped_extras": 0, "cleared_walls": 0, "cleared_trees": 0}

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene; scn.unit_settings.system = "METRIC"

# ------------------------------------------------------------ greyscale materials
MATS = {}
def mat(name, v, emit=0.0, rough=0.85):
    if name in MATS: return MATS[name]
    v = v ** 2.2                                   # legend greys are display values; shaders want linear albedo
    m = bpy.data.materials.new("grey_" + name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (v, v, v, 1); p.inputs["Roughness"].default_value = rough
    if emit:
        p.inputs["Emission Color"].default_value = (1, 1, 1, 1); p.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (v, v, v, 1); MATS[name] = m; return m

BUILD_V = {"T1": 0.70, "T2": 0.66, "T3": 0.72, "T4": 0.78, "T5": 0.84, "T6": 0.60, "T7": 0.55, "T8": 0.55, "T9": 0.95, "T10": 0.50}
GROUND_V = {"earth": 0.50, "pitch": 0.36, "green": 0.33, "cemetery": 0.44, "campus": 0.52, "site": 0.47}

def coll(name):
    c = bpy.data.collections.new(name); scn.collection.children.link(c); return c
C_GROUND, C_GRASS, C_ROADS, C_BLD, C_LM, C_KIT, C_TREE, C_LAMP, C_CAM = (coll(n) for n in ("Ground", "Grass", "Streets", "Buildings", "Landmarks", "Kits", "Trees", "StreetLights", "Cameras"))

def obj_from_bm(bm, name, collection, material, mats=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in (mats or [material]): me.materials.append(m)
    o = bpy.data.objects.new(name, me); collection.objects.link(o); return o

def tri_mesh(tris, y, name, collection, material, thickness=0.0):
    bm = bmesh.new(); cache = {}
    def vert(x, z):
        k = (round(x, 2), round(z, 2))
        if k not in cache: cache[k] = bm.verts.new(V(x, z, y))
        return cache[k]
    for t in tris:
        vs = [vert(*c) for c in t]
        if len(set(vs)) == 3:
            try: bm.faces.new(vs)
            except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.normal.z < 0: f.normal_flip()
    if thickness > 0:      # raised slab: extrude only the outer boundary into kerbs
        r = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
        bmesh.ops.translate(bm, vec=Vector((0, 0, thickness)), verts=[e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)])
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.5], context="FACES_ONLY")
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(bm, name, collection, material)

def prism(bm, fp, y0, y1):
    vs = [bm.verts.new(V(x, z, y0)) for x, z in fp]
    try: f = bm.faces.new(vs)
    except ValueError: return None
    f.normal_update()
    if f.normal.z > 0: f.normal_flip()        # bottom faces down
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    top = [e for e in r["geom"] if isinstance(e, bmesh.types.BMFace)]
    bmesh.ops.translate(bm, vec=Vector((0, 0, y1 - y0)), verts=[e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return top[0] if top else None

def area2(fp):
    return 0.5 * abs(sum(fp[i][0] * fp[(i + 1) % len(fp)][1] - fp[(i + 1) % len(fp)][0] * fp[i][1] for i in range(len(fp))))

# ------------------------------------------------------------ ground, streets, open spaces, walls
x0, z0, x1, z1 = S["bounds_xz"]
tri_mesh([[[x0, z0], [x1, z0], [x1, z1]], [[x0, z0], [x1, z1], [x0, z1]]], 0.0, "ground", C_GROUND, mat("ground", 0.46))
for i, o in enumerate(S["opens"]):
    if o["tris"]: tri_mesh(o["tris"], 0.012 + 0.004 * o["layer"], "open_%02d_%s_%s" % (i, o["ground"], (o["name"] or o["kind"])[:24]), C_GROUND, mat("open_" + o["ground"], GROUND_V[o["ground"]]))
GRASS_V = {"lawn": 0.38, "rough": 0.42, "turf": 0.30}
if GR:     # one object per class + provenance, just above the highest open-space layer
    gy = 0.012 + 0.004 * max([o["layer"] for o in S["opens"]] + [0]) + 0.006
    for (cls, prov) in sorted({(p["cls"], p["prov"]) for p in GR["patches"]}):
        tris = [t for p in GR["patches"] if (p["cls"], p["prov"]) == (cls, prov) for t in p["tris"]]
        o = tri_mesh(tris, gy + 0.002 * list(GRASS_V).index(cls), "grass_%s_%s" % (cls, prov), C_GRASS, mat("grass_" + cls, GRASS_V[cls]))
        o["grass_class"] = cls; o["provenance"] = prov; o["area_m2"] = round(sum(p["area_m2"] for p in GR["patches"] if (p["cls"], p["prov"]) == (cls, prov)))
tri_mesh(S["roads"]["carriageway"], 0.04, "carriageway", C_ROADS, mat("asphalt", 0.20))
tri_mesh(S["roads"]["footway"], 0.05, "footways", C_ROADS, mat("footway", 0.58))
tri_mesh(S["roads"]["sidewalk"], 0.0, "sidewalks", C_ROADS, mat("sidewalk", 0.62), thickness=0.15)
bm = bmesh.new()
for (a, b, h) in S["walls"]:
    dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz)
    if L < 0.05: continue
    if in_any(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), K["clear_walls"]): COUNTS["cleared_walls"] += 1; continue
    nx, nz = -dz / L * 0.11, dx / L * 0.11
    fp = [[a[0] + nx, a[1] + nz], [b[0] + nx, b[1] + nz], [b[0] - nx, b[1] - nz], [a[0] - nx, a[1] - nz]]
    prism(bm, fp, 0.0, h)
obj_from_bm(bm, "boundary_walls_and_fences", C_GROUND, mat("wall", 0.68))

# ------------------------------------------------------------ buildings
roof_m = mat("roof_tile", 0.42)
def gable(bm, c, along01, y, rh, over=0.45):
    c = [Vector((p[0], p[1])) for p in c]; cen = sum(c, Vector((0, 0))) / 4
    u = (c[1] - c[0]); v = (c[3] - c[0]); Lu, Lv = u.length, v.length; u.normalize(); v.normalize()
    hu, hv = Lu / 2 + over, Lv / 2 + over
    corners = [cen - u * hu - v * hv, cen + u * hu - v * hv, cen + u * hu + v * hv, cen - u * hu + v * hv]
    if along01: r0, r1 = cen - u * hu, cen + u * hu; slopes = [(0, 1, "r1", "r0"), (2, 3, "r0", "r1")]; ends = [(0, "r0", 3), (1, 2, "r1")]
    else: r0, r1 = cen - v * hv, cen + v * hv; slopes = [(1, 2, "r1", "r0"), (3, 0, "r0", "r1")]; ends = [(0, 1, "r0"), (2, 3, "r1")]
    E = [bm.verts.new(V(p.x, p.y, y)) for p in corners]; R = {"r0": bm.verts.new(V(r0.x, r0.y, y + rh)), "r1": bm.verts.new(V(r1.x, r1.y, y + rh))}
    pick = lambda k: R[k] if isinstance(k, str) else E[k]
    fs = []
    for s in slopes + ends:
        try: fs.append(bm.faces.new([pick(k) for k in s]))
        except ValueError: pass
    try: fs.append(bm.faces.new(E))
    except ValueError: pass
    for f in fs: f.material_index = 1
    return fs

n_parapet = 0
for b in S["buildings"]:
    if b["way"] in REPLACE: COUNTS["replaced_buildings"] += 1; continue      # a photo-informed kit owns this footprint
    t = b["type"]; bm = bmesh.new(); fp = b["fp"]
    top = prism(bm, fp, 0.0, b["h"])
    if b["roof"] == "flat" and b["parapet"] > 0 and top is not None and area2(fp) > 30:
        try:
            r = bmesh.ops.inset_region(bm, faces=[top], thickness=0.25, use_even_offset=True)
            bmesh.ops.translate(bm, vec=Vector((0, 0, -b["parapet"])), verts=list(top.verts)); n_parapet += 1
        except Exception: pass
    mats = [mat("bld_" + t, BUILD_V[t]), roof_m]
    if b["roof"] == "gable": gable(bm, b["mrr"], b["ridge_along_01"], b["h"], b["roof_h"])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    nm = "%s_%s%s" % (t, b["way"], ("_" + b["name"].replace(" ", "_")[:28]) if b["name"] else "")
    o = obj_from_bm(bm, nm, C_LM if t == "T9" else C_BLD, None, mats)
    o["osm_way"] = b["way"]; o["type"] = t; o["height_m"] = b["h"]; o["in_game"] = b["in_game"]

for e in S["landmark_extras"]:
    if any(e["name"].startswith(d) for d in K["drop_extras"]): COUNTS["dropped_extras"] += 1; continue
    x, z = e["xz"]; s = e["size"] / 2
    if e["kind"] == "tower":
        bm = bmesh.new(); prism(bm, [[x - s, z - s], [x + s, z - s], [x + s, z + s], [x - s, z + s]], 0, e["h"])
        ap = bm.verts.new(V(x, z, e["h"] + 3.5)); ring = [bm.verts.new(V(x + dx * (s + 0.3), z + dz * (s + 0.3), e["h"])) for dx, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4): bm.faces.new([ring[i], ring[(i + 1) % 4], ap])
    else:
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=s, radius2=s, depth=e["h"], matrix=__import__("mathutils").Matrix.Translation(V(x, z, e["h"] / 2)))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=s * 1.3, radius2=0.05, depth=2.5, matrix=__import__("mathutils").Matrix.Translation(V(x, z, e["h"] + 1.25)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj_from_bm(bm, e["name"].replace(" ", "_").replace("'", ""), C_LM, mat("bld_T9", BUILD_V["T9"]))

for i, s_ in enumerate(S["shrines"]):
    x, z = s_["xz"]; bm = bmesh.new()
    if s_["kind"] == "cross":
        prism(bm, [[x - 0.6, z - 0.6], [x + 0.6, z - 0.6], [x + 0.6, z + 0.6], [x - 0.6, z + 0.6]], 0, 1.1)
        prism(bm, [[x - 0.11, z - 0.11], [x + 0.11, z - 0.11], [x + 0.11, z + 0.11], [x - 0.11, z + 0.11]], 1.1, 3.6)
        prism(bm, [[x - 0.6, z - 0.1], [x + 0.6, z - 0.1], [x + 0.6, z + 0.1], [x - 0.6, z + 0.1]], 2.75, 2.97)
    else:
        prism(bm, [[x - 0.9, z - 0.7], [x + 0.9, z - 0.7], [x + 0.9, z + 0.7], [x - 0.9, z + 0.7]], 0, 2.4)
    obj_from_bm(bm, "shrine_%02d_%s" % (i, s_.get("name", "wayside_cross")), C_LM, mat("bld_T9", BUILD_V["T9"]))

# ------------------------------------------------------------ photo-informed landmark kits (kits.json, from kits.py)
KIT_V = {"kit_white": 0.93, "kit_cream": 0.86, "kit_trim": 0.85, "kit_dome": 0.80, "kit_hall": 0.40, "kit_roof": 0.42, "kit_roof_metal": 0.45,
         "kit_dark": 0.12, "kit_iron": 0.15, "kit_signal": 0.10, "kit_redwall": 0.42, "kit_red": 0.35, "kit_wall": 0.68, "kit_hedge": 0.30,
         "kit_paving": 0.60, "kit_pitchstrip": 0.62}
import mathutils
def frame4(p, over=0.0):
    (cx, cz), (ux, uz) = p["c"], p["u"]; vx, vz = -uz, ux; hw, hd = p["w"] / 2 + over, p["d"] / 2 + over
    return [(cx + ux * su * hw + vx * sv * hd, cz + uz * su * hw + vz * sv * hd) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
def faces(bm, vs, idx):
    for f in idx:
        try: bm.faces.new([vs[i] for i in f])
        except ValueError: pass
def kit_roof(bm, p):
    c4 = frame4(p, p.get("over", 0.0)); y, rh = p["y"], p["rh"]
    (cx, cz), (ux, uz) = p["c"], p["u"]; vx, vz = -uz, ux
    hw, hd = p["w"] / 2 + p.get("over", 0), p["d"] / 2 + p.get("over", 0)
    E = [bm.verts.new(V(x, z, y)) for x, z in c4]
    if p["kind"] == "gable" or p["kind"] == "gable_d":
        if p["kind"] == "gable": r = [(cx - ux * hw, cz - uz * hw), (cx + ux * hw, cz + uz * hw)]; S4 = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)]
        else: r = [(cx - vx * hd, cz - vz * hd), (cx + vx * hd, cz + vz * hd)]; S4 = [(1, 2, 5, 4), (3, 0, 4, 5), (0, 1, 4), (2, 3, 5)]
    else:         # hip: ridge along the longer side, shortened by the shorter half-width
        if hw >= hd: k = hw - hd; r = [(cx - ux * k, cz - uz * k), (cx + ux * k, cz + uz * k)]; S4 = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)]
        else: k = hd - hw; r = [(cx - vx * k, cz - vz * k), (cx + vx * k, cz + vz * k)]; S4 = [(1, 2, 5, 4), (3, 0, 4, 5), (0, 1, 4), (2, 3, 5)]
    R = [bm.verts.new(V(x, z, y + rh)) for x, z in r]
    faces(bm, E + R, S4 + [(3, 2, 1, 0)])
def along(bm, a, b, mk):
    A, B = V(a[0], a[2], a[1]), V(b[0], b[2], b[1]); d = B - A; L = d.length
    if L < 1e-4: return
    M = mathutils.Matrix.Translation((A + B) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    mk(M, L)
def kit_prim(bm, p):
    k = p["p"]
    if k == "box": prism(bm, frame4(p), p["y0"], p["y1"])
    elif k == "roof": kit_roof(bm, p)
    elif k == "poly":
        ring = [q for i, q in enumerate(p["ring"]) if i == 0 or (abs(q[0] - p["ring"][i - 1][0]) + abs(q[1] - p["ring"][i - 1][1])) > 1e-3]
        if len(ring) > 3 and abs(ring[0][0] - ring[-1][0]) + abs(ring[0][1] - ring[-1][1]) < 1e-3: ring = ring[:-1]
        prism(bm, ring, p["y0"], p["y1"])
    elif k == "cyl":
        bmesh.ops.create_cone(bm, cap_ends=True, segments=p["seg"], radius1=p["r0"], radius2=p["r1"], depth=p["y1"] - p["y0"],
                              matrix=mathutils.Matrix.Translation(V(p["c"][0], p["c"][1], (p["y0"] + p["y1"]) / 2)))
    elif k == "dome":
        r = bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=p["r"], matrix=mathutils.Matrix.Translation(V(p["c"][0], p["c"][1], p["y"])))
        bmesh.ops.delete(bm, geom=[v for v in r["verts"] if v.co.z < p["y"] - 1e-3], context="VERTS")
    elif k == "beam":
        along(bm, p["a"], p["b"], lambda M, L: bmesh.ops.create_cube(bm, size=1, matrix=M @ mathutils.Matrix.Diagonal((p["t"], p["t"], L, 1))))
    elif k == "cylax":
        along(bm, p["a"], p["b"], lambda M, L: bmesh.ops.create_cone(bm, cap_ends=True, segments=p["seg"], radius1=p["r"], radius2=p["r"], depth=L, matrix=M))
n_kit_obj = 0
for g in K["groups"]:
    for m_ in sorted({p["m"] for p in g["prims"]}):
        bm = bmesh.new()
        for p in g["prims"]:
            if p["m"] == m_: kit_prim(bm, p)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        o = obj_from_bm(bm, "kit_%s_%s" % (g["name"], m_[4:]), C_KIT, mat(m_, KIT_V[m_]))
        o["kit_group"] = g["name"]; o["provenance"] = g["provenance"]; o["site"] = g.get("site", ""); n_kit_obj += 1

# ------------------------------------------------------------ trees and street lights (shared meshes -> instances)
import mathutils
def unit_mesh(name, build):
    bm = bmesh.new(); build(bm); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return me
trunk_me = unit_mesh("trunk_unit", lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=1, radius2=0.8, depth=1, matrix=mathutils.Matrix.Translation((0, 0, 0.5))))
crown_me = unit_mesh("crown_unit", lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1))
palm_crown_me = unit_mesh("palm_crown_unit", lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=1, radius2=0.15, depth=0.5))
trunk_me.materials.append(mat("trunk", 0.30)); crown_me.materials.append(mat("canopy", 0.40)); palm_crown_me.materials.append(mat("canopy", 0.40))
def inst(me, name, loc, scale, rot_z=0.0, col=C_TREE):
    o = bpy.data.objects.new(name, me); o.location = loc; o.scale = scale; o.rotation_euler = (0, 0, rot_z); col.objects.link(o); return o
for i, t in enumerate(S["trees"]):
    x, z = t["xz"]
    if in_any(t["xz"], K["clear_trees"]): COUNTS["cleared_trees"] += 1; continue
    if t["kind"] == "palm":
        inst(trunk_me, "palm_%03d_trunk" % i, V(x, z), (0.16, 0.16, t["h"])); inst(palm_crown_me, "palm_%03d_crown" % i, V(x, z, t["h"]), (t["crown_r"], t["crown_r"], 1.0), rot_z=i)
    else:
        cy = t["crown_y"]; inst(trunk_me, "tree_%03d_trunk" % i, V(x, z), (t["trunk_r"], t["trunk_r"], cy - t["crown_vr"] * 0.4))
        inst(crown_me, "tree_%03d_crown" % i, V(x, z, cy), (t["crown_r"], t["crown_r"], t["crown_vr"]))
cone_me = unit_mesh("conifer_crown_unit", lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=1, radius2=0.02, depth=1, matrix=mathutils.Matrix.Translation((0, 0, 0.5))))
cone_me.materials.append(mat("canopy", 0.40))
for i, t in enumerate(K["trees"]):      # photo-observed planting (names kept off the scene-tree pattern)
    x, z = t["xz"]; h, r = t["h"], t["crown_r"]; nm = "kitflora_%02d_%s" % (i, t["kind"])
    if t["kind"] == "palm":
        inst(trunk_me, nm + "_trunk", V(x, z), (0.16, 0.16, h)); inst(palm_crown_me, nm + "_crown", V(x, z, h), (r, r, 1.0), rot_z=i)
    elif t["kind"] == "araucaria":
        inst(trunk_me, nm + "_trunk", V(x, z), (0.18, 0.18, h)); inst(cone_me, nm + "_crown", V(x, z, h * 0.22), (r, r, h * 0.8))
    elif t["kind"] == "bush":
        inst(crown_me, nm + "_crown", V(x, z, h * 0.45), (r, r, h * 0.55))
    else:
        vr = min(r * 0.8, h * 0.4); inst(trunk_me, nm + "_trunk", V(x, z), (0.25, 0.25, h - vr * 1.4)); inst(crown_me, nm + "_crown", V(x, z, h - vr), (r, r, vr))

lamp_meshes = {}
def lamp_mesh(h, kind):
    k = (h, kind)
    if k in lamp_meshes: return lamp_meshes[k]
    def build(bm):
        M = mathutils.Matrix.Translation
        if kind == "pole":
            bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.10, radius2=0.07, depth=h, matrix=M((0, 0, h / 2)))
            bmesh.ops.create_cube(bm, size=1, matrix=M((0.8, 0, h - 0.05)) @ mathutils.Matrix.Diagonal((1.6, 0.08, 0.08, 1)))
            bmesh.ops.create_cube(bm, size=1, matrix=M((1.55, 0, h - 0.18)) @ mathutils.Matrix.Diagonal((0.55, 0.22, 0.12, 1)))
        else:     # wall bracket on a short post
            bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.06, radius2=0.06, depth=h, matrix=M((0, 0, h / 2)))
            bmesh.ops.create_cube(bm, size=1, matrix=M((0.45, 0, h - 0.05)) @ mathutils.Matrix.Diagonal((0.9, 0.06, 0.06, 1)))
            bmesh.ops.create_cube(bm, size=1, matrix=M((0.85, 0, h - 0.15)) @ mathutils.Matrix.Diagonal((0.35, 0.18, 0.1, 1)))
    me = unit_mesh("lamp_%s_%g" % (kind, h), build); me.materials.append(mat("lamp", 0.25)); lamp_meshes[k] = me; return me
for i, l in enumerate(S["lights"]):
    x, z = l["xz"]; ax, az = l["arm_dir"]; d = V(ax, az); rz = math.atan2(d.y, d.x)
    inst(lamp_mesh(l["h"], l["kind"]), "lamp_%03d_%s" % (i, l["hw"]), V(x, z), (1, 1, 1), rot_z=rz, col=C_LAMP)

# ------------------------------------------------------------ light, world, render settings
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.4; sun.angle = math.radians(2.5)
so = bpy.data.objects.new("sun", sun); scn.collection.objects.link(so); so.rotation_euler = (math.radians(48), 0, math.radians(35))
w = bpy.data.worlds.new("world"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.32
scn.world = w
scn.render.engine = "BLENDER_EEVEE"
try:
    scn.eevee.taa_render_samples = 48
    scn.eevee.use_shadows = True; scn.eevee.shadow_ray_count = 2; scn.eevee.shadow_step_count = 8
except Exception as ex: print("eevee opt", ex)
try: scn.eevee.use_raytracing = True
except Exception: pass
scn.view_settings.view_transform = "Standard"; scn.view_settings.look = "None"
scn.render.image_settings.file_format = "PNG"; scn.render.image_settings.color_mode = "BW"

# ------------------------------------------------------------ cameras
north = V(*S["north_xz"]); north.z = 0; north.normalize()
theta = math.atan2(-north.x, north.y)         # camera local +Y -> north (map is north-up)
right = Vector((math.cos(theta), math.sin(theta), 0)); up = Vector((-math.sin(theta), math.cos(theta), 0))
pts = [V(*c) for b in S["buildings"] for c in b["fp"]] + [V(*c) for l in S["road_lines"] for c in l["xz"]]
us = [p.dot(right) for p in pts]; vs = [p.dot(up) for p in pts]
pad = 15; u0, u1, v0, v1 = min(us) - pad, max(us) + pad, min(vs) - pad, max(vs) + pad
MPP = float(next((a.split("=")[1] for a in ARGS if a.startswith("--mpp=")), 0.25))
cams = {}
def add_cam(name, loc, rot, ortho=None, lens=28, res=(1920, 1080)):
    cd = bpy.data.cameras.new(name); cd.clip_end = 4000
    if ortho: cd.type = "ORTHO"; cd.ortho_scale = ortho
    else: cd.lens = lens
    o = bpy.data.objects.new(name, cd); o.location = loc; o.rotation_euler = rot; C_CAM.objects.link(o); cams[name] = (o, res); return o
cen = right * (u0 + u1) / 2 + up * (v0 + v1) / 2
W, H = u1 - u0, v1 - v0; rx, ry = int(W / MPP), int(H / MPP)
add_cam("top_down", Vector((cen.x, cen.y, 500)), (0, 0, theta), ortho=max(W, H), res=(rx, ry))

def look(name, eye_xz, eye_y, tgt_xz, tgt_y, lens=24, res=(2400, 1350)):
    e = V(eye_xz[0], eye_xz[1], eye_y); t = V(tgt_xz[0], tgt_xz[1], tgt_y)
    q = (t - e).to_track_quat("-Z", "Y"); add_cam(name, e, q.to_euler(), lens=lens, res=res)

def centre(name_part):
    for b in S["buildings"]:
        if name_part.lower() in b["name"].lower():
            n = len(b["fp"]); return [sum(c[0] for c in b["fp"]) / n, sum(c[1] for c in b["fp"]) / n]
def from_dir(c, dist, bearing_xz):
    return [c[0] + bearing_xz[0] * dist, c[1] + bearing_xz[1] * dist]
# map-relative directions in x/z: south = -north, east = rotate north clockwise
nx_, nz_ = S["north_xz"]; L = math.hypot(nx_, nz_); nx_, nz_ = nx_ / L, nz_ / L
south = (-nx_, -nz_)
cxz = [(x0 + x1) / 2, (z0 + z1) / 2]
# oblique overview from the south-south-west, looking north
ob_eye = [cxz[0] + south[0] * 620, cxz[1] + south[1] * 620]
look("oblique_overview", ob_eye, 430, cxz, 0, lens=30, res=(3000, 1800))
def nearest_on_road(c, pred):
    """Closest point on any road centreline matching pred, plus the unit tangent there."""
    best = None
    for l in S["road_lines"]:
        if not pred(l): continue
        P = l["xz"]
        for (ax, az), (bx, bz) in zip(P, P[1:]):
            dx, dz = bx - ax, bz - az; L2 = dx * dx + dz * dz
            if L2 < 1e-6: continue
            t = max(0, min(1, ((c[0] - ax) * dx + (c[1] - az) * dz) / L2)); px, pz = ax + t * dx, az + t * dz
            d = math.hypot(c[0] - px, c[1] - pz)
            if best is None or d < best[0]:
                L = math.sqrt(L2); best = (d, [px, pz], (dx / L, dz / L))
    return best
sp = centre("St. Peter's Church")
_, hp, ht = nearest_on_road(sp, lambda l: "Hill Road" in (l["name"] or ""))
aw = (hp[0] - sp[0], hp[1] - sp[1]); al = math.hypot(*aw); aw = (aw[0] / al, aw[1] / al)
look("st_peters_hill_road", [hp[0] + ht[0] * 35 + aw[0] * 3, hp[1] + ht[1] * 35 + aw[1] * 3], 4.0, sp, 12, lens=18)
cross = S["shrines"][0]["xz"] if S["shrines"] else cxz
core = [sum(s["xz"][0] for s in S["shrines"] if s["kind"] == "cross") / max(1, sum(1 for s in S["shrines"] if s["kind"] == "cross")),
        sum(s["xz"][1] for s in S["shrines"] if s["kind"] == "cross") / max(1, sum(1 for s in S["shrines"] if s["kind"] == "cross"))]
_, lp, lt = nearest_on_road(core, lambda l: l["hw"] in ("living_street", "residential", "unclassified", "footway", "path"))
look("ranwar_core", lp, 1.7, [lp[0] + lt[0] * 30, lp[1] + lt[1] * 30], 2.5, lens=18)
gr = next((o for o in S["opens"] if "Vaidya" in o["name"] and o["kind"] == "recreation_ground"), None)
if gr:
    gx = sum(c[0] for t in gr["tris"] for c in t) / (3 * len(gr["tris"])); gz = sum(c[1] for t in gr["tris"] for c in t) / (3 * len(gr["tris"]))
    look("vaidya_playground", from_dir([gx, gz], 90, (-south[0], -south[1])), 45, [gx, gz], 0, lens=22)

for c in K["cameras"]:     # Street View match cameras: same pose/HFOV as the study photo (36 mm sensor width)
    look(c["name"], c["eye_xz"], c["eye_y"], c["tgt_xz"], c["tgt_y"], lens=18 / math.tan(math.radians(c["hfov_deg"]) / 2), res=tuple(c["res"]))
if K["groups"]:            # aerial obliques of the two churches for review
    for nm, cen_en in (("st_peters_aerial", (390, 18)), ("st_andrews_aerial", (-130, 45))):
        a_, b_ = 0.11401, 0.99347; e_, n_ = cen_en
        tx, tz = a_ * e_ - b_ * n_, -(b_ * e_ + a_ * n_)
        ex, ez = a_ * (e_ + 45) - b_ * (n_ + 70), -(b_ * (e_ + 45) + a_ * (n_ + 70))      # from the NE, above Hill Road / St Paul Rd
        look(nm, [ex, ez], 55, [tx, tz], 4, lens=26, res=(2400, 1350))

json.dump({"top_down": {"theta_rad": theta, "u0": u0, "u1": u1, "v0": v0, "v1": v1, "mpp": W / rx, "res": [rx, ry],
           "note": "pixel = ((p.right - u0)/mpp, (v1 - p.up)/mpp), with p = Blender (x, -z); right=(cos t, sin t), up=(-sin t, cos t)"},
           "parapets": n_parapet,
           "overrides": dict(COUNTS, kit_objects=n_kit_obj, kit_flora=len(K["trees"]), sv_cameras=[c["name"] for c in K["cameras"]],
                             grass_objects=len({(p["cls"], p["prov"]) for p in GR["patches"]}) if GR else 0)},
          open(os.path.join(HERE, "cameras.json"), "w"), indent=1)
print("OVERRIDES", COUNTS, "kit objects", n_kit_obj)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "ranwar-greybox.blend"))
for o in C_CAM.objects: o.hide_render = True
bpy.ops.object.select_all(action="DESELECT")
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "ranwar-greybox.glb"), export_format="GLB", export_cameras=False, export_lights=False, export_yup=True, export_extras=True)
print("EXPORTED", len(bpy.data.objects), "objects; parapets", n_parapet)

if "--no-render" not in ARGS:
    only = next((a.split("=")[1].split(",") for a in ARGS if a.startswith("--only=")), None)
    for name, (o, res) in cams.items():
        if only and name not in only: continue
        scn.camera = o; scn.render.resolution_x, scn.render.resolution_y = res; scn.render.resolution_percentage = 100
        scn.render.filepath = os.path.join(HERE, "render-%s.png" % name)
        bpy.ops.render.render(write_still=True); print("RENDERED", name, res)
