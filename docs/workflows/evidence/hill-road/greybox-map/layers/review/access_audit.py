"""Access audit on a stacked layer .blend (QA, read-only: never saves).
blender -b --factory-startup ranwar-L5.blend --python access_audit.py -- <out.json>

Reads scene["access_points"] (game x/z, heading_deg Godot: 0 = -Z, outward normal game (-sin h, -cos h) = Blender
(-sin h, +cos h)) and checks only live objects (hide_render False, no superseded_by):
  doors : owner building exists and is visible, point on its footprint edge, normal points out, a door mesh is really
          there, nothing (tree, lamp, prop, vehicle, person, wall, other building) within 1.5 m in front, and a public
          road/path line in front of it reachable without crossing another footprint.
  gates : the opening is really open (rays through the gap at 0.6/1.2/1.8 m hit nothing but the gate's own leaves),
          the gate stands in a wall/fence line, the 1.5 m aprons on both sides are clear, it lies on its enclosure ring.
  enclosures : every scene.json open space whose ring carries walls/fences (>= 30 % of its perimeter) has >= 1 gate.
Re-review r2 (D17-D21) additions: a gate registered with internal=true (St Andrew's church gate, ~2 m before the church
facade) has its inward opening rays limited to 2.5 + CLEAR m; gates_wall_within_6m lists gates whose opening rays meet a
rebuilt wall within 6 m on either side; ring-scan samples inside a visible building footprint count as "building"; each ring-scan
sample also fires at +-0.25 m along the ring and, if still open, a 25-ray fan 0.02 m apart at 1.2 m, so a bar railing (0.025 m bars
0.45 m apart, e.g. the Vaidya kit railing) reads as closed instead of as a row of gaps; flat surfacing (every vertex in the zone below 0.1 m: paving, kerb-free slabs) does not block an apron.
  St Peter's turf : what a viewer sees first from outside / inside along each turf edge (L2 wall vs L3 chain-link).
"""
import bpy, bmesh, json, math, os, re, sys, collections
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

OUT = sys.argv[sys.argv.index("--") + 1]
HERE = os.path.dirname(os.path.abspath(__file__)); LAYERS = os.path.dirname(HERE); MAP = os.path.dirname(LAYERS)
S = json.load(open(os.path.join(MAP, "scene.json"), encoding="utf-8"))
SITE = json.load(open(os.path.join(LAYERS, "site_st_peters.json"), encoding="utf-8"))
DATA = json.loads(re.search(r"_DATA = r'''(.*?)'''", open(os.path.join(LAYERS, "L2_gates.py"), encoding="utf-8").read(), re.S).group(1))
scn = bpy.context.scene
AP = json.loads(scn.get("access_points", "[]"))
CLEAR = 1.5

def top(o): return o.users_collection[0].name if o.users_collection else "-"
def live(o): return o.type == "MESH" and not o.hide_render and o.get("superseded_by") is None
SKIP = {"Ground", "Grass", "Streets", "L1_Markings", "L1_RoadDetail", "L1_Site"}
objs = [o for o in scn.objects if live(o) and top(o) not in SKIP]
def cat(o):
    c = top(o)
    if c == "L3_Trees" or (c == "L3_StPetersSite" and "tree" in o.name): return "tree"
    if c == "L3_StreetLights": return "lamp"
    if c == "L3_StPetersSite":
        return "site_fence" if "fence" in o.name else "floodlight" if "flood" in o.name else "site_prop"
    if c == "L3_Props": return "prop"
    if c == "L4_People": return "person"
    if c == "L4_Vehicles": return "vehicle"
    if c == "L2_Gates": return "wall" if o.name == "L2_gate_walls" else "gate"
    if c in ("Buildings", "L2_Facades"): return "building" if c == "Buildings" else "facade"
    if c in ("Kits", "Landmarks", "L2_Landmarks"): return "kit"
    if c == "Trees": return "greybox_tree"
    if c == "StreetLights": return "greybox_lamp"
    return c
CAT = {o.name: cat(o) for o in objs}
def aabb(o):
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return np.array([min(c[i] for c in cs) for i in range(3)]), np.array([max(c[i] for c in cs) for i in range(3)])
BOX = {o.name: aabb(o) for o in objs}
NAMES = [o.name for o in objs]; BMIN = np.array([BOX[n][0] for n in NAMES]); BMAX = np.array([BOX[n][1] for n in NAMES])
OBJ = {o.name: o for o in objs}
_bvh, _verts = {}, {}
def bvh(n):
    if n not in _bvh:
        o = OBJ[n]; bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); _bvh[n] = BVHTree.FromBMesh(bm); bm.free()
    return _bvh[n]
def verts(n):
    if n not in _verts:
        o = OBJ[n]; me = o.data; a = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3)
        M = np.array(o.matrix_world); _verts[n] = a @ M[:3, :3].T + M[:3, 3]
    return _verts[n]
def near(lo, hi):
    m = np.all(BMAX >= lo, axis=1) & np.all(BMIN <= hi, axis=1)
    return [NAMES[i] for i in np.nonzero(m)[0]]
def ray(orig, d, dist, exclude=()):
    """First hit (name, distance, category) along d from orig (Blender coords), or None."""
    e = orig + d * dist; lo = np.minimum(orig, e) - 0.05; hi = np.maximum(orig, e) + 0.05; best = None
    for n in near(np.array(lo), np.array(hi)):
        if n in exclude: continue
        loc, nor, idx, dd = bvh(n).ray_cast(orig, d, dist)
        if loc is not None and (best is None or dd < best[1]): best = (n, dd, CAT[n])
    return best

# ------------------------------------------------------------------ footprints, roads
B = S["buildings"]; RING = {str(b["way"]): b["fp"] for b in B}; TYPE = {str(b["way"]): b["type"] for b in B}
NAME = {str(b["way"]): b["name"] for b in B}
by_way = {str(o.get("osm_way")): o for o in scn.objects if o.get("osm_way") is not None}
def inside(pt, ring):
    x, z = pt; c = False
    for (ax, az), (bx, bz) in zip(ring, ring[1:] + ring[:1]):
        if (az > z) != (bz > z) and x < ax + (z - az) * (bx - ax) / (bz - az): c = not c
    return c
def segd(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az; L2 = dx * dx + dz * dz
    t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / L2))
    qx, qz = ax + t * dx, az + t * dz; return math.hypot(px - qx, pz - qz), qx, qz
def ring_dist(x, z, ring): return min(segd(x, z, *a, *b)[0] for a, b in zip(ring, ring[1:] + ring[:1]))
FPC = {w: (sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r), max(math.hypot(p[0] - sum(q[0] for q in r) / len(r), p[1] - sum(q[1] for q in r) / len(r)) for p in r)) for w, r in RING.items()}
def in_other(x, z, me):
    return next((w for w, (cx, cz, rr) in FPC.items() if w != me and math.hypot(x - cx, z - cz) <= rr and inside((x, z), RING[w])), None)
def seg_cross(p, q, a, b):
    def o(u, v, w): return (v[0] - u[0]) * (w[1] - u[1]) - (v[1] - u[1]) * (w[0] - u[0])
    return (o(p, q, a) > 0) != (o(p, q, b) > 0) and (o(a, b, p) > 0) != (o(a, b, q) > 0)
def crosses_footprint(p, q, me):
    mx, mz = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2; L = math.dist(p, q) / 2
    for w, (cx, cz, rr) in FPC.items():
        if w == me or math.hypot(mx - cx, mz - cz) > rr + L: continue
        r = RING[w]
        if any(seg_cross(p, q, a, b) for a, b in zip(r, r[1:] + r[:1])): return w
    return None
SEGS = [(a[0], a[1], b[0], b[1], l["hw"], l.get("w", 5.0), l.get("name", "")) for l in S["road_lines"] for a, b in zip(l["xz"], l["xz"][1:])]
def road_front(x, z, nx, nz, me, maxd=60.0):
    """Nearest road/path line edge in the front half-space (cos >= 0.3) reachable in a straight line without
    crossing another building footprint: (gap_m, hw, name) or None."""
    cands = []
    for ax, az, bx, bz, hw, w, nm in SEGS:
        d, qx, qz = segd(x, z, ax, az, bx, bz)
        if d < 0.3 or d - w / 2 > maxd: continue
        if ((qx - x) * nx + (qz - z) * nz) / d < 0.3: continue
        cands.append((max(0.0, d - w / 2), qx, qz, hw, nm, d, w))
    for g, qx, qz, hw, nm, d, w in sorted(cands)[:12]:
        f = max(0.0, (d - w / 2)) / d; ex, ez = x + (qx - x) * f, z + (qz - z) * f
        if crosses_footprint((x + nx * 0.3, z + nz * 0.3), (ex, ez), me) is None: return round(g, 2), hw, nm
    return None
def BL(x, z, y=0.0): return Vector((x, -z, y))

# ------------------------------------------------------------------ per access point
DOOR_KINDS = {"building_door", "society_door", "shop_stair_door", "landmark_door"}
GATE_OBJ = {}
for o in objs:
    if CAT[o.name] == "gate": GATE_OBJ[(round(o.location.x, 1), round(-o.location.y, 1))] = o.name
def own_gate(p):
    if p.get("gate_object") in OBJ: return p["gate_object"]
    best = None
    for (gx, gz), n in GATE_OBJ.items():
        d = math.hypot(gx - p["x"], gz - p["z"])
        if d < 1.0 and (best is None or d < best[0]): best = (d, n)
    return best[1] if best else None
LOWCATS = {"tree", "lamp", "prop", "person", "vehicle", "site_prop", "floodlight", "site_fence", "greybox_tree", "greybox_lamp", "gate", "kit"}
def zone_hits(x, z, nx, nz, half, d0, d1, exclude=(), zmax=2.0):
    """Objects with a vertex below zmax inside the front rectangle [d0, d1] x [-half, half] (thin poles, trunks, people)."""
    tx, tz = -nz, nx; corners = [(x + nx * a + tx * b, z + nz * a + tz * b) for a in (d0, d1) for b in (-half, half)]
    xs = [c[0] for c in corners]; zs = [c[1] for c in corners]
    lo = np.array([min(xs), -max(zs), -1.0]); hi = np.array([max(xs), -min(zs), zmax]); res = []
    for n in near(lo, hi):
        if n in exclude or CAT[n] not in LOWCATS: continue
        v = verts(n); v = v[v[:, 2] < zmax]
        if not len(v): continue
        gx, gz = v[:, 0], -v[:, 1]; a = (gx - x) * nx + (gz - z) * nz; b = (gx - x) * tx + (gz - z) * tz
        m = (a >= d0) & (a <= d1) & (np.abs(b) <= half)
        if m.any() and float(v[m][:, 2].max()) >= 0.1: res.append((n, CAT[n], round(float(a[m].min()), 2)))
    return res

doors, gates = [], []
for i, p in enumerate(AP):
    h = math.radians(p["heading_deg"]); nx, nz = -math.sin(h), -math.cos(h); tx, tz = -nz, nx
    x, z, w = p["x"], p["z"], p["width"]; n3 = Vector((nx, -nz, 0.0)); t3 = Vector((tx, -tz, 0.0))
    r = {"i": i, "kind": p["kind"], "owner": p["owner"], "x": x, "z": z, "heading": p["heading_deg"], "width": w,
         "entrance": p.get("entrance"), "src": p.get("source") or p.get("src")}
    if p["kind"] in DOOR_KINDS:
        own = p["owner"]; ring = RING.get(own); r["type"] = TYPE.get(own, "kit"); r["name"] = NAME.get(own, own)
        go = by_way.get(own); r["owner_visible"] = (go is not None and not go.hide_render) or r["type"] == "kit" or own == "511064344"
        if ring:
            r["edge_dist"] = round(ring_dist(x, z, ring), 2)
            r["normal_out"] = (not inside((x + nx * 0.6, z + nz * 0.6), ring)) and inside((x - nx * 0.6, z - nz * 0.6), ring)
        r["front_in_building"] = in_other(x + nx * 1.0, z + nz * 1.0, own)
        # door mesh present: ray from 1.2 m out back to the wall at 1.0 m height
        hit = ray(BL(x, z, 1.0) + n3 * 1.2, -n3, 2.0)
        r["door_probe"] = [hit[2], round(hit[1], 2), hit[0]] if hit else None
        # blocking: rays forward (start 0.25 m out, 0.6/1.0/1.6 m high, 3 lateral) + low-vertex zone test
        blk = {}
        for lat in (-w / 2 + 0.1, 0.0, w / 2 - 0.1):
            for y in (0.6, 1.0, 1.6):
                hh = ray(BL(x, z, y) + n3 * 0.25 + t3 * lat, n3, CLEAR - 0.25)
                if hh and not (hh[2] in ("facade", "building", "kit") and hh[1] < 0.35):
                    blk.setdefault(hh[0], (hh[2], round(hh[1] + 0.25, 2)))
        for n, c, d in zone_hits(x, z, nx, nz, w / 2 + 0.25, 0.3, CLEAR):
            blk.setdefault(n, (c, d))
        r["blocked_by"] = sorted([[c, d, n] for n, (c, d) in blk.items()], key=lambda q: q[1])
        fw = ray(BL(x, z, 1.0) + n3 * 0.25, n3, 4.0)
        r["faces_solid_within_4m"] = [fw[2], round(fw[1] + 0.25, 2), fw[0]] if fw and fw[2] in ("building", "facade", "wall", "kit") else None
        r["road"] = road_front(x, z, nx, nz, own)
        doors.append(r)
    else:
        go = own_gate(p); r["gate_obj"] = go; ex = {go} if go else set()
        r["enclosure"] = p.get("enclosure"); r["role"] = p.get("role")
        half_open = max(0.3, w / 2 - 0.35); reach = 2.5 + CLEAR if p.get("internal") else 5.0
        res = collections.Counter(); first = []
        for lat in np.linspace(-half_open, half_open, 5):
            for y in (0.6, 1.2, 1.8):
                hh = ray(BL(x, z, y) + n3 * 2.5 + t3 * float(lat), -n3, reach, ex)
                k = "clear" if hh is None else hh[2]; res[k] += 1
                if hh: first.append([hh[2], round(hh[1], 2), hh[0]])
        r["opening_rays"] = dict(res); r["opening_hits"] = first[:6]
        r["own_leaf_hits"] = 0
        if go:
            for y in (0.6, 1.2):
                hh = ray(BL(x, z, y) + n3 * 2.5, -n3, 5.0)
                if hh and hh[0] == go: r["own_leaf_hits"] += 1
        side = []
        for sgn in (-1, 1):
            hh = ray(BL(x, z, 1.0) + n3 * 2.0 + t3 * (sgn * (w / 2 + 1.6)), -n3, 4.0, ex)
            side.append(None if hh is None else [hh[2], round(hh[1], 2)])
        r["wall_beside"] = side
        w6 = []
        for lat in np.linspace(-half_open, half_open, 5):
            hh = ray(BL(x, z, 1.0) + n3 * 6.0 + t3 * float(lat), -n3, 12.0, ex)
            if hh and hh[2] == "wall": w6.append(round(6.0 - hh[1], 2))
        r["wall_within_6m"] = w6
        r["apron_out"] = [[c, d, n] for n, c, d in zone_hits(x, z, nx, nz, w / 2, 0.3, CLEAR, ex)]
        r["apron_in"] = [[c, d, n] for n, c, d in zone_hits(x, z, -nx, -nz, w / 2, 0.3, CLEAR, ex)]
        r["road"] = road_front(x, z, nx, nz, None)
        gates.append(r)

# ------------------------------------------------------------------ enclosures
def ring_area(r): return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1]))) / 2
def ring_c(r): return sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r)
opens = []
for o in S["opens"]:
    pts = [q for t in o["tris"] for q in t]
    opens.append(dict(name=o["name"], kind=o["kind"], area=o["area"], c=(sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts)) if pts else None))
encl = []
for oid, ring in DATA["open_rings"]:
    A = ring_area(ring); cx, cz = ring_c(ring)
    m = sorted(opens, key=lambda o: (abs(o["area"] - A) / max(A, 1) + (0 if o["c"] is None else 0.002 * math.hypot(o["c"][0] - cx, o["c"][1] - cz))))[0]
    per = sum(math.dist(a, b) for a, b in zip(ring, ring[1:] + ring[:1]))
    wl = sum(math.dist(a, b) for a, b, hgt in S["walls"] if ring_dist(*a, ring) < 2.0 and ring_dist(*b, ring) < 2.0)
    gs = [g for g in gates if ring_dist(g["x"], g["z"], ring) < 3.0]
    ds = [d for d in doors if ring_dist(d["x"], d["z"], ring) < 1.0]
    encl.append(dict(osm=oid, name=m["name"] or "%s %s" % (m["kind"], oid), kind=m["kind"], area=round(A), perimeter=round(per),
                     wall_cover=round(min(1.0, wl / per), 2), gates=[[g["kind"], g["x"], g["z"], g["opening_rays"].get("clear", 0)] for g in gs],
                     gates_open=sum(1 for g in gs if g["opening_rays"].get("clear", 0) >= 8), doors_on_ring=len(ds)))

# ------------------------------------------------------------------ St Peter's turf edge: wall vs chain-link
T = SITE["turf"]; P = SITE["fence"]["polyline_xz"][:-1]; cx, cz = T["centre_xz"]; turf = []
for k in range(len(P)):
    a, b = P[k], P[(k + 1) % len(P)]
    for f in (0.25, 0.5, 0.75):
        mx, mz = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f; dx, dz = mx - cx, mz - cz; L = math.hypot(dx, dz); ox, oz = dx / L, dz / L
        o3 = Vector((ox, -oz, 0))
        seq = []; orig = BL(mx, mz, 1.5) + o3 * 6.0; ex = set()
        for _ in range(3):
            hh = ray(orig, -o3, 12.0, ex)
            if not hh: break
            seq.append([hh[2], round(6.0 - hh[1], 2), hh[0]]); ex.add(hh[0])
        turf.append({"edge": k, "f": f, "from_outside_first_hits": seq})

# ------------------------------------------------------------------ ring scan: real openings in each enclosure's wall/fence
WALLISH = {"wall", "kit", "site_fence"}
def ring_scan(ring, step=0.5):
    """Walk the ring; at each sample cast a 5 m horizontal ray across it (1.0 m high). Returns per-sample class
    (wall / gate / building / open) and the open runs (gaps) as [centre_x, centre_z, width_m, what_is_there]."""
    samples = []
    for a, b in zip(ring, ring[1:] + ring[:1]):
        L = math.dist(a, b)
        if L < 1e-6: continue
        tx, tz = (b[0] - a[0]) / L, (b[1] - a[1]) / L; nx, nz = -tz, tx
        for k in range(int(L / step) + 1):
            x, z = a[0] + tx * k * step, a[1] + tz * k * step; n3 = Vector((nx, -nz, 0))
            got = set()
            for y, lat in ((y_, l_) for y_ in (0.8, 1.6) for l_ in (0.0, -0.25, 0.25)):
                orig = BL(x, z, y) + n3 * 2.5 + Vector((tx, -tz, 0.0)) * lat; ex = set()
                for _ in range(3):
                    hh = ray(orig, -n3, 5.0, ex)
                    if not hh: break
                    got.add(hh[2]); ex.add(hh[0])
            if not got & (WALLISH | {"gate", "building", "facade"}):     # bar railings: 0.025 m bars 0.45 m apart -> dense 0.02 m fan
                for lat in (k_ * 0.02 for k_ in range(-12, 13)):
                    hh = ray(BL(x, z, 1.2) + n3 * 2.5 + Vector((tx, -tz, 0.0)) * lat, -n3, 5.0, set())
                    if hh and hh[2] in WALLISH: got.add(hh[2]); break
            if not got & (WALLISH | {"gate", "building", "facade"}):
                w_in = in_other(x, z, None)
                if w_in is not None and w_in in by_way and not by_way[w_in].hide_render: got.add("building")
            c = "wall" if got & WALLISH else "gate" if "gate" in got else "building" if got & {"building", "facade"} else "open"
            samples.append((x, z, c))
    gaps, run = [], []
    for s in samples + [(0, 0, "wall")]:
        if s[2] == "open": run.append(s)
        elif run:
            w = step * len(run)
            if w >= 1.0: gaps.append([round(sum(q[0] for q in run) / len(run), 1), round(sum(q[1] for q in run) / len(run), 1), w])
            run = []
    cc = collections.Counter(s[2] for s in samples)
    return {"samples": len(samples), "wall_frac": round((cc["wall"] + cc["gate"]) / max(1, len(samples)), 2), "classes": dict(cc), "gaps": gaps}
for e, (oid, ring) in zip(encl, DATA["open_rings"]):
    sc = ring_scan(ring); e["scan"] = sc
    for gp in sc["gaps"]:
        gp.append("gate" if any(math.hypot(g["x"] - gp[0], g["z"] - gp[1]) < 3.0 + gp[2] / 2 for g in gates) else
                  "door" if any(math.hypot(d["x"] - gp[0], d["z"] - gp[1]) < 3.0 + gp[2] / 2 for d in doors) else "unregistered")
    e["real_openings"] = len(sc["gaps"]); e["gate_openings"] = sum(1 for gp in sc["gaps"] if gp[3] == "gate")

# ------------------------------------------------------------------ summary
def cnt(rows, key): return dict(collections.Counter(key(r) for r in rows))
blk_d = [d for d in doors if d["blocked_by"]]
summ = {
    "access_points": len(AP), "doors": len(doors), "gates": len(gates), "by_kind": cnt(AP, lambda p: p["kind"]),
    "doors_owner_hidden": [[d["owner"], d["x"], d["z"]] for d in doors if not d["owner_visible"]],
    "doors_off_edge_gt_0_3m": [[d["owner"], d["type"], d["x"], d["z"], d["edge_dist"]] for d in doors if d.get("edge_dist", 0) > 0.3],
    "doors_normal_wrong": [[d["owner"], d["x"], d["z"]] for d in doors if d.get("normal_out") is False],
    "doors_front_inside_other_building": [[d["owner"], d["front_in_building"], d["x"], d["z"]] for d in doors if d["front_in_building"]],
    "door_probe_hit": cnt(doors, lambda d: d["door_probe"][0] if d["door_probe"] else "none"),
    "doors_blocked": len(blk_d),
    "doors_blocked_by_cat": dict(collections.Counter(c for d in doors for c in {q[0] for q in d["blocked_by"]})),
    "doors_facing_solid_within_2m": len([d for d in doors if d["faces_solid_within_4m"] and d["faces_solid_within_4m"][1] < 2.0]),
    "doors_facing_solid_2_4m": len([d for d in doors if d["faces_solid_within_4m"] and d["faces_solid_within_4m"][1] >= 2.0]),
    "doors_no_road_within_60m": len([d for d in doors if d["road"] is None]),
    "door_road_gap_hist": cnt(doors, lambda d: "none" if d["road"] is None else "<=5" if d["road"][0] <= 5 else "<=15" if d["road"][0] <= 15 else "<=30" if d["road"][0] <= 30 else ">30"),
    "door_kind_by_type": {t: cnt([d for d in doors if d["type"] == t], lambda d: d["kind"]) for t in sorted({d["type"] for d in doors})},
    "door_width_by_kind": {k: sorted({d["width"] for d in doors if d["kind"] == k}) for k in DOOR_KINDS},
    "buildings_visible": 0, "buildings_with_door": 0, "buildings_without_door": [],
    "gates_opening_blocked": [[g["kind"], g["enclosure"], g["x"], g["z"], g["opening_rays"], g["opening_hits"][:3]] for g in gates if g["opening_rays"].get("clear", 0) < 8],
    "gates_not_in_wall": [[g["kind"], g["enclosure"], g["x"], g["z"], g["src"], g["wall_beside"]] for g in gates if not all(s and s[0] in ("wall", "kit", "site_fence", "building", "facade") for s in g["wall_beside"])],
    "gates_wall_within_6m": [[g["kind"], g["enclosure"], g["x"], g["z"], g["src"], g["wall_within_6m"]] for g in gates if g["wall_within_6m"]],
    "gates_apron_blocked": [[g["kind"], g["enclosure"], g["x"], g["z"], g["apron_out"][:3], g["apron_in"][:3]] for g in gates if g["apron_out"] or g["apron_in"]],
    "enclosures": len(encl), "enclosures_walled": len([e for e in encl if e["wall_cover"] >= 0.3]),
    "walled_enclosures_without_open_gate": [[e["name"], e["kind"], e["wall_cover"], e["gates"], e["doors_on_ring"]] for e in encl if e["wall_cover"] >= 0.3 and e["gates_open"] == 0],
    "ring_scan": [[e["name"], e["kind"], e["scan"]["wall_frac"], e["real_openings"], e["gate_openings"], e["scan"]["gaps"]] for e in encl],
}
vis = [b for b in B if (str(b["way"]) in by_way and not by_way[str(b["way"])].hide_render)]
have = {d["owner"] for d in doors}
summ["buildings_visible"] = len(vis); summ["buildings_with_door"] = len([b for b in vis if str(b["way"]) in have])
summ["buildings_without_door"] = [[b["way"], b["type"], b["name"], round(FPC[str(b["way"])][0], 1), round(FPC[str(b["way"])][1], 1)] for b in vis if str(b["way"]) not in have]
summ["doors_per_building"] = cnt([b for b in vis], lambda b: sum(1 for d in doors if d["owner"] == str(b["way"])))
summ["entrance_role"] = cnt(doors, lambda d: d["entrance"])
res = {"file": bpy.data.filepath, "summary": summ, "doors": doors, "gates": gates, "enclosures": encl, "turf_edges": turf}
json.dump(res, open(OUT, "w"), indent=1, default=str)
print("AUDIT", json.dumps(summ, default=str)[:6000])
