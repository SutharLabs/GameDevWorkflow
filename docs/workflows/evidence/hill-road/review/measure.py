"""Hill Road QA review: recreated model vs OSM layout (reproducible).

Inputs: review/model_dump.json (headless Godot dump of the L4 world, dump_model.gd),
        review/model_dump_l5.json (rendered dump with the L5 reference dressing; MultiMesh data is empty headless),
        the bundled OSM snapshot, reference/osm-plan.png and capture/L*-timing.json.
Outputs: review/metrics.json and review/plan-overlay.png.
Run from anywhere:
  $env:PYTHONIOENCODING='utf-8'; uv run --no-project --with pillow --with numpy python <this file>
"""
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from osm_load import FRAME_X, FRAME_Z, in_frame, load, project

HERE = os.path.dirname(os.path.abspath(__file__))
EV = os.path.dirname(HERE)
RES = 0.5
NX = int(round((FRAME_X[1] - FRAME_X[0]) / RES))
NZ = int(round((FRAME_Z[1] - FRAME_Z[0]) / RES))
XC = FRAME_X[0] + (np.arange(NX) + 0.5) * RES
ZC = FRAME_Z[0] + (np.arange(NZ) + 0.5) * RES
NOT_BUILDINGS = ("StPetersShadeTrees", "StPetersStopDetail")  # role 'building' by the AABB rule, but not buildings
HILL_W, HILL_E = 31152564, 1053511374  # OSM Hill Road: one-way carriageways toward B (west) and toward A (east)
NAGRANA = 31217220
ROUTE_Z = (-360.0, -150.0)
# Ground-level capture stations from hill_road_capture.gd (engine x, z).
STATIONS = {"s1-arrival": (21.03, -346.58), "s2-tea-room": (12.0, -338.0), "s3-st-peters": (3.5, -370.0),
            "s4-nagrana-mouth": (12.0, -192.0), "s5-nagrana-38m": (48.0, -165.2), "s6-meena": (9.0, -186.0),
            "r01-st-peters-photo": (20.5, -362.6)}


# ---------- raster helpers (cell centres, 0.5 m) ----------
def raster_tri(mask, ax, az, bx, bz, cx, cz):
    i0 = max(0, int(math.floor((min(ax, bx, cx) - FRAME_X[0]) / RES)))
    i1 = min(NX, int(math.ceil((max(ax, bx, cx) - FRAME_X[0]) / RES)))
    j0 = max(0, int(math.floor((min(az, bz, cz) - FRAME_Z[0]) / RES)))
    j1 = min(NZ, int(math.ceil((max(az, bz, cz) - FRAME_Z[0]) / RES)))
    if i0 >= i1 or j0 >= j1:
        return
    px, pz = np.meshgrid(XC[i0:i1], ZC[j0:j1], indexing="ij")
    d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz)
    if abs(d) < 1e-9:
        return
    l1 = ((bz - cz) * (px - cx) + (cx - bx) * (pz - cz)) / d
    l2 = ((cz - az) * (px - cx) + (ax - cx) * (pz - cz)) / d
    l3 = 1 - l1 - l2
    eps = -1e-6
    mask[i0:i1, j0:j1] |= (l1 >= eps) & (l2 >= eps) & (l3 >= eps)


def raster_poly(pts):
    mask = np.zeros((NX, NZ), bool)
    xs = [p[0] for p in pts]
    zs = [p[1] for p in pts]
    i0 = max(0, int(math.floor((min(xs) - FRAME_X[0]) / RES)))
    i1 = min(NX, int(math.ceil((max(xs) - FRAME_X[0]) / RES)))
    j0 = max(0, int(math.floor((min(zs) - FRAME_Z[0]) / RES)))
    j1 = min(NZ, int(math.ceil((max(zs) - FRAME_Z[0]) / RES)))
    if i0 >= i1 or j0 >= j1:
        return mask
    px, pz = np.meshgrid(XC[i0:i1], ZC[j0:j1], indexing="ij")
    inside = np.zeros(px.shape, bool)
    n = len(pts)
    for k in range(n):
        x1, z1 = pts[k]
        x2, z2 = pts[(k + 1) % n]
        if z1 == z2:
            continue
        cond = (z1 > pz) != (z2 > pz)
        xint = x1 + (pz - z1) * (x2 - x1) / (z2 - z1)
        inside ^= cond & (px < xint)
    mask[i0:i1, j0:j1] = inside
    return mask


def area(mask):
    return float(mask.sum()) * RES * RES


def centroid(mask):
    ii, jj = np.nonzero(mask)
    if len(ii) == 0:
        return None
    return (float(XC[ii].mean()), float(ZC[jj].mean()))


def iou(a, b):
    u = (a | b).sum()
    return float((a & b).sum() / u) if u else 0.0


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


# ---------- polyline helpers (x, z) ----------
def nearest_on(path, p):
    best = (1e18, None, 0.0, None)
    acc = 0.0
    for a, b in zip(path[:-1], path[1:]):
        sx, sz = b[0] - a[0], b[1] - a[1]
        L2 = sx * sx + sz * sz
        t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * sx + (p[1] - a[1]) * sz) / L2))
        q = (a[0] + sx * t, a[1] + sz * t)
        d = dist(p, q)
        if d < best[0]:
            best = (d, q, acc + math.sqrt(L2) * t, (sx, sz))
        acc += math.sqrt(L2)
    return best


def path_len(path):
    return sum(dist(a, b) for a, b in zip(path[:-1], path[1:]))


def sample(path, step):
    out = []
    acc = 0.0
    nxt = 0.0
    for a, b in zip(path[:-1], path[1:]):
        L = dist(a, b)
        while nxt <= acc + L and L > 0:
            t = (nxt - acc) / L
            out.append(((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), ((b[0] - a[0]) / L, (b[1] - a[1]) / L)))
            nxt += step
        acc += L
    return out


def xz(p3):
    return (p3[0], p3[2])


def main():
    model = json.load(open(os.path.join(HERE, "model_dump.json")))
    l5 = json.load(open(os.path.join(HERE, "model_dump_l5.json")))
    nodes, ways, rels = load()
    M = {"build": {"godot": model["godot"], "dump_headless": model["headless"], "l5_dump_headless": l5["headless"]}}

    # ---------- model building groups ----------
    bnodes = []
    misclassified = []
    for n in model["nodes"]:
        if n["role"] not in ("building", "landmark"):
            continue
        if any(k in n["path"] for k in NOT_BUILDINGS):
            misclassified.append({"path": n["path"], "role": n["role"], "aabb_min": n["aabb_min"], "aabb_max": n["aabb_max"]})
            continue
        m = np.zeros((NX, NZ), bool)
        for t in n.get("tris", []):
            raster_tri(m, *t[:6])
        if m.sum() == 0:
            continue
        bnodes.append({"path": n["path"], "mask": m, "height": n["aabb_max"][1], "role": n["role"]})
    parent = list(range(len(bnodes)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(len(bnodes)):
        for j in range(i + 1, len(bnodes)):
            inter = (bnodes[i]["mask"] & bnodes[j]["mask"]).sum()
            if inter and inter >= 0.5 * min(bnodes[i]["mask"].sum(), bnodes[j]["mask"].sum()):
                parent[find(i)] = find(j)
    groups = {}
    for i, b in enumerate(bnodes):
        g = groups.setdefault(find(i), {"paths": [], "mask": np.zeros((NX, NZ), bool), "height": 0.0, "landmark": False})
        g["paths"].append(b["path"])
        g["mask"] |= b["mask"]
        g["height"] = max(g["height"], b["height"])
        g["landmark"] |= b["role"] == "landmark"
    mgroups = []
    for g in groups.values():
        p0 = sorted(g["paths"])[0]
        kind = "mapped-osm" if "Footprint_" in p0 else ("landmark" if g["landmark"] else "placeholder")
        mgroups.append({"id": len(mgroups), "name": p0, "kind": kind, "mask": g["mask"], "height": round(g["height"], 2),
                        "area": area(g["mask"]), "centroid": centroid(g["mask"])})

    # ---------- OSM buildings ----------
    obuild = []
    for wid, w in ways.items():
        if "building" not in w["tags"] or len(w["pts"]) < 3 or not in_frame(w["pts"], 5):
            continue
        m = raster_poly(w["pts"])
        if area(m) < 10:
            continue
        full = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(w["pts"], w["pts"][1:] + w["pts"][:1]))) / 2
        obuild.append({"way": wid, "name": w["tags"].get("name", ""), "type": w["tags"].get("building"),
                       "levels": w["tags"].get("building:levels"), "mask": m, "area": area(m),
                       "in_frame": round(area(m) / full, 2) if full else 0, "centroid": centroid(m)})
    model_union = np.zeros((NX, NZ), bool)
    for g in mgroups:
        model_union |= g["mask"]
    osm_union = np.zeros((NX, NZ), bool)
    for o in obuild:
        osm_union |= o["mask"]
    inter = (model_union & osm_union).sum()
    M["footprint"] = {
        "raster_m": RES, "frame_x": FRAME_X, "frame_z": FRAME_Z,
        "iou": round(iou(model_union, osm_union), 3),
        "precision_model_on_osm": round(float(inter / model_union.sum()), 3),
        "recall_osm_covered": round(float(inter / osm_union.sum()), 3),
        "model_area_m2": round(area(model_union)), "osm_area_m2": round(area(osm_union)),
        "osm_buildings": len(obuild), "model_groups": len(mgroups),
        "excluded_role_building_not_building": misclassified,
    }
    per_osm = []
    for o in obuild:
        best = max(mgroups, key=lambda g: iou(o["mask"], g["mask"]))
        bi = iou(o["mask"], best["mask"])
        near = min(mgroups, key=lambda g: dist(o["centroid"], g["centroid"]))
        status = "match" if bi >= 0.5 else ("partial" if bi >= 0.1 else "missing")
        per_osm.append({"way": o["way"], "name": o["name"], "type": o["type"], "levels": o["levels"],
                        "area_in_frame_m2": round(o["area"]), "frac_in_frame": o["in_frame"],
                        "best_iou": round(bi, 3), "best_model": best["name"] if bi > 0 else None,
                        "best_model_kind": best["kind"] if bi > 0 else None,
                        "centroid_offset_m": round(dist(o["centroid"], best["centroid"]), 2) if bi > 0 else None,
                        "nearest_model_centroid_m": round(dist(o["centroid"], near["centroid"]), 2),
                        "osm_centroid": [round(c, 2) for c in o["centroid"]], "status": status})
    per_osm.sort(key=lambda r: -r["best_iou"])
    per_model = []
    for g in mgroups:
        best = max(obuild, key=lambda o: iou(o["mask"], g["mask"]))
        bi = iou(best["mask"], g["mask"])
        cover = float((g["mask"] & osm_union).sum() / g["mask"].sum())
        per_model.append({"id": g["id"], "name": g["name"], "kind": g["kind"], "height": g["height"],
                          "area_m2": round(g["area"]), "centroid": [round(c, 2) for c in g["centroid"]],
                          "best_iou": round(bi, 3), "best_osm_way": best["way"] if bi > 0 else None,
                          "on_osm_building_frac": round(cover, 2),
                          "status": "match" if bi >= 0.5 else ("partial" if bi >= 0.1 else "extra")})
    per_model.sort(key=lambda r: -r["best_iou"])
    by_kind = {}
    for kind in ("mapped-osm", "placeholder", "landmark"):
        ms = [r for r in per_model if r["kind"] == kind]
        if ms:
            by_kind[kind] = {"groups": len(ms), "median_best_iou": round(float(np.median([r["best_iou"] for r in ms])), 3),
                             "match>=0.5": sum(r["best_iou"] >= 0.5 for r in ms),
                             "extra<0.1": sum(r["best_iou"] < 0.1 for r in ms)}
    M["footprint"]["by_model_kind"] = by_kind
    M["footprint"]["osm_status_counts"] = {s: sum(r["status"] == s for r in per_osm) for s in ("match", "partial", "missing")}
    M["footprint"]["model_status_counts"] = {s: sum(r["status"] == s for r in per_model) for s in ("match", "partial", "extra")}
    M["per_osm_building"] = per_osm
    M["per_model_building"] = per_model

    # ---------- roads ----------
    hill = [xz(p) for p in model["roads"][0]]
    W = ways[HILL_W]["pts"]
    E = ways[HILL_E]["pts"]
    rows = []
    for p, d in sample(hill, 5.0):
        if not (ROUTE_Z[0] <= p[1] <= ROUTE_Z[1]):
            continue
        across = (-d[1], d[0])  # +x (east, church side) when heading toward B (-Z)
        dw, qw, _, _ = nearest_on(W, p)
        de, qe, _, _ = nearest_on(E, p)
        mid = ((qw[0] + qe[0]) / 2, (qw[1] + qe[1]) / 2)
        sgn = lambda q: (q[0] - p[0]) * across[0] + (q[1] - p[1]) * across[1]
        rows.append({"x": p[0], "z": p[1], "off_mid": -sgn(mid), "off_w": -sgn(qw), "off_e": -sgn(qe), "sep": dist(qw, qe)})
    hw = model["road_widths"][0] / 2
    M["hill_road"] = {
        "samples": len(rows), "step_m": 5.0, "route_z": ROUTE_Z,
        "model_carriageway_m": model["road_widths"][0], "model_footway_m": model["sidewalk_width"],
        "offset_to_osm_midline_mean_abs": round(float(np.mean([abs(r["off_mid"]) for r in rows])), 2),
        "offset_to_osm_midline_max_abs": round(float(np.max([abs(r["off_mid"]) for r in rows])), 2),
        "offset_to_osm_midline_mean_signed": round(float(np.mean([r["off_mid"] for r in rows])), 2),
        "offset_to_east_carriageway_mean_abs": round(float(np.mean([abs(r["off_e"]) for r in rows])), 2),
        "offset_to_east_carriageway_max_abs": round(float(np.max([abs(r["off_e"]) for r in rows])), 2),
        "offset_to_west_carriageway_mean_abs": round(float(np.mean([abs(r["off_w"]) for r in rows])), 2),
        "osm_carriageway_separation_mean": round(float(np.mean([r["sep"] for r in rows])), 2),
        "osm_carriageway_separation_min": round(float(np.min([r["sep"] for r in rows])), 2),
        "osm_carriageway_separation_max": round(float(np.max([r["sep"] for r in rows])), 2),
        "west_carriageway_centre_outside_model_asphalt": sum(abs(r["off_w"]) > hw for r in rows),
        "note_sign": "offset = model point minus OSM reference, + = model east of OSM",
        "rows": [{k: round(v, 2) for k, v in r.items()} for r in rows],
    }
    # Nagrana footway
    g = [xz(p) for p in model["gully"]]
    nag = ways[NAGRANA]["pts"]
    offs = [nearest_on(nag, p)[0] for p, _ in sample(g, 2.0)] + [nearest_on(nag, g[-1])[0]]
    offs_rev = [nearest_on(g, p)[0] for p, _ in sample(nag, 2.0)]
    M["nagrana"] = {
        "model_len": round(path_len(g), 2), "osm_len": round(path_len(nag), 2),
        "mean_offset": round(float(np.mean(offs)), 2), "max_offset": round(float(max(offs + offs_rev)), 2),
        "F_model": [round(c, 2) for c in g[-1]], "F_osm_way_end": [round(c, 2) for c in nag[-1]],
        "F_offset": round(dist(g[-1], nag[-1]), 2),
        "E_model": [round(c, 2) for c in g[0]], "E_osm_node_347181270": [round(c, 2) for c in nag[0]],
        "E_offset": round(dist(g[0], nag[0]), 2),
        "model_vertices": len(g), "osm_nodes": len(nag),
    }
    # other OSM roads in the frame vs the model road set
    mpaths = [[xz(p) for p in r] for r in model["roads"]] + [g]
    mwidth = list(model["road_widths"]) + [2.4]
    others = []
    for wid, w in ways.items():
        t = w["tags"]
        if "highway" not in t or wid in (HILL_W, HILL_E, NAGRANA) or not in_frame(w["pts"]):
            continue
        smp = [p for p, _ in sample(w["pts"], 2.0) if FRAME_X[0] <= p[0] <= FRAME_X[1] and FRAME_Z[0] <= p[1] <= FRAME_Z[1]]
        if not smp:
            continue
        cov = sum(any(nearest_on(mp, p)[0] <= mw / 2 + 2.0 for mp, mw in zip(mpaths, mwidth)) for p in smp) / len(smp)
        dm = [min(nearest_on(mp, p)[0] for mp in mpaths) for p in smp]
        others.append({"way": wid, "highway": t["highway"], "name": t.get("name", ""), "len_in_frame": round(2.0 * len(smp)),
                       "covered_by_model_road": round(cov, 2), "mean_dist_to_model_centreline": round(float(np.mean(dm)), 2),
                       "status": "present" if cov >= 0.5 else "missing"})
    others.sort(key=lambda r: (r["status"], -r["len_in_frame"]))
    M["other_osm_ways"] = others
    w3 = [xz(p) for p in model["roads"][3]]
    wr = ways[431825049]["pts"]
    s3 = [nearest_on(wr, p)[0] for p, _ in sample(w3, 5.0) if FRAME_X[0] <= p[0] <= FRAME_X[1] and FRAME_Z[0] <= p[1] <= FRAME_Z[1]]
    M["waroda_west"] = {"samples": len(s3), "mean_offset": round(float(np.mean(s3)), 2) if s3 else None,
                        "max_offset": round(float(np.max(s3)), 2) if s3 else None}

    # ---------- anchors ----------
    def osm_edge_mid(wid, k):
        pts = ways[wid]["pts"]
        a, b = pts[k], pts[(k + 1) % len(pts)]
        return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)

    def poly_edge_dist(pts, p):
        return nearest_on(pts + [pts[0]], p)[0]

    church = ways[511064344]["pts"]
    church_front = min((osm_edge_mid(511064344, k) for k in range(len(church) - 1)), key=lambda q: nearest_on(E, q)[0])
    tea = ways[360291657]["pts"]
    tea_entr = next(e for e in model["entrances"] if e["osm_way"] == 360291657)
    tea_mid = min((osm_edge_mid(360291657, k) for k in range(len(tea) - 1)), key=lambda q: dist(q, xz(tea_entr["threshold"])))
    hfh = ways[31213763]["pts"]
    hfh_cam = (47.28, -125.94)
    stop_pin_osm = project(72.82935, 19.05491)  # ChaloBEST stop 922 (not OSM)
    arrival = xz(model["arrival"])
    meena_model = next(g for g in mgroups if "MeenaHillRoad" in g["name"])
    meena_osm = next(o for o in obuild if o["way"] == 255362104)
    st_model = next(g for g in mgroups if "StPetersChurch" in g["name"])
    st_osm = next(o for o in obuild if o["way"] == 511064344)
    cam_cell = (int((hfh_cam[0] - FRAME_X[0]) / RES), int((hfh_cam[1] - FRAME_Z[0]) / RES))
    under_cam_model = [gg["name"] for gg in mgroups if gg["mask"][cam_cell]]
    on_osm_building = lambda p: [o["way"] for o in obuild if o["mask"][int((p[0] - FRAME_X[0]) / RES), int((p[1] - FRAME_Z[0]) / RES)]]
    A = []
    A.append({"anchor": "Arrival spawn", "model": arrival, "ref": "OSM east carriageway centreline (1053511374)",
              "lateral_m": round(nearest_on(E, arrival)[0], 2), "model_lateral_from_model_centreline": round(nearest_on(hill, arrival)[0], 2),
              "inside_osm_building": on_osm_building(arrival)})
    A.append({"anchor": "BEST stop pin", "model": xz(model["stop_pin"]), "ref": "ChaloBEST stop 922 (19.05491 N, 72.82935 E)",
              "distance_m": round(dist(xz(model["stop_pin"]), stop_pin_osm), 2),
              "lateral_to_osm_east_carriageway_m": round(nearest_on(E, xz(model["stop_pin"]))[0], 2)})
    A.append({"anchor": "Shelter deck centre", "model": xz(model["shelter"]), "ref": "OSM east carriageway",
              "lateral_m": round(nearest_on(E, xz(model["shelter"]))[0], 2), "inside_osm_building": on_osm_building(xz(model["shelter"]))})
    A.append({"anchor": "St Peter's front", "model": xz(model["st_peters_front"]), "ref": "OSM way 511064344 road-facing edge midpoint",
              "osm_point": church_front, "distance_m": round(dist(xz(model["st_peters_front"]), church_front), 2),
              "to_osm_outline_m": round(poly_edge_dist(church, xz(model["st_peters_front"])), 2),
              "church_iou": round(iou(st_model["mask"], st_osm["mask"]), 3),
              "church_centroid_offset_m": round(dist(st_model["centroid"], st_osm["centroid"]), 2)})
    A.append({"anchor": "Tea Room threshold", "model": xz(tea_entr["threshold"]), "ref": "OSM way 360291657 nearest edge midpoint",
              "osm_point": tea_mid, "distance_m": round(dist(xz(tea_entr["threshold"]), tea_mid), 2),
              "to_osm_outline_m": round(poly_edge_dist(tea, xz(tea_entr["threshold"])), 2)})
    A.append({"anchor": "F Nagrana mouth", "model": g[-1], "ref": "OSM node 10242737039 (Nagrana way end, on east carriageway)",
              "osm_point": nag[-1], "distance_m": round(dist(g[-1], nag[-1]), 2),
              "lateral_to_osm_east_carriageway_m": round(nearest_on(E, g[-1])[0], 2)})
    A.append({"anchor": "E Nagrana end", "model": g[0], "ref": "OSM node 347181270", "osm_point": nag[0],
              "distance_m": round(dist(g[0], nag[0]), 2)})
    A.append({"anchor": "HFH roof camera (r02)", "model": hfh_cam, "ref": "OSM Holy Family Hospital area 31213763",
              "inside_hfh": bool(raster_poly(hfh)[int((hfh_cam[0] - FRAME_X[0]) / RES), int((hfh_cam[1] - FRAME_Z[0]) / RES)]),
              "to_hfh_outline_m": round(poly_edge_dist(hfh, hfh_cam), 2), "on_osm_building": on_osm_building(hfh_cam),
              "on_model_building": under_cam_model,
              "side_of_hill_road": "east" if hfh_cam[0] > nearest_on(hill, hfh_cam)[1][0] else "west",
              "hfh_side": "west" if max(p[0] for p in hfh) < nearest_on(hill, hfh_cam)[1][0] else "mixed"})
    A.append({"anchor": "Meena footprint", "model": meena_model["centroid"], "ref": "OSM way 255362104",
              "osm_point": meena_osm["centroid"], "distance_m": round(dist(meena_model["centroid"], meena_osm["centroid"]), 2),
              "iou": round(iou(meena_model["mask"], meena_osm["mask"]), 3)})
    for a in A:
        for k, v in list(a.items()):
            if isinstance(v, tuple) or (isinstance(v, list) and v and isinstance(v[0], float)):
                a[k] = [round(c, 2) for c in v]
    M["anchors"] = A

    # ---------- L5 dressing checks (rendered dump) ----------
    def L(v):
        return math.sqrt(sum(c * c for c in v))

    fw_in, fw_out = hw, hw + model["sidewalk_width"]
    trunks = []
    for t in l5["l5_StreetTreeTrunks"]:
        o, by, bx = t["origin"], t["by"], t["bx"]
        base = (o[0] - by[0] / 2, o[1] - by[1] / 2, o[2] - by[2] / 2)
        r = L(bx) * 0.5
        d = nearest_on(hill, (base[0], base[2]))
        across = (-d[3][1], d[3][0])
        side = 1 if (base[0] - d[1][0]) * across[0] + (base[2] - d[1][1]) * across[1] > 0 else -1
        dc = d[0]
        clear_road = (dc - r) - fw_in
        clear_back = fw_out - (dc + r)
        h45 = (4.75 - base[1]) / by[1]
        p45 = (base[0] + by[0] * h45, base[2] + by[2] * h45)
        d45 = nearest_on(hill, p45)[0]
        dW = nearest_on(W, (base[0], base[2]))[0]
        in_building = bool(model_union[int((base[0] - FRAME_X[0]) / RES), int((base[2] - FRAME_Z[0]) / RES)]) \
            if FRAME_X[0] <= base[0] < FRAME_X[1] and FRAME_Z[0] <= base[2] < FRAME_Z[1] else None
        min_road = min(nearest_on([xz(p) for p in rd], (base[0], base[2]))[0] - w / 2 for rd, w in zip(model["roads"], model["road_widths"]))
        trunks.append({"base": [round(base[0], 2), round(base[2], 2)], "side": "east" if side > 0 else "west", "r": round(r, 3),
                       "from_centreline": round(dc, 2), "clear_road_side": round(clear_road, 2), "clear_back_side": round(clear_back, 2),
                       "max_clear": round(max(clear_road, clear_back), 2), "from_centreline_at_4_75m": round(d45, 2),
                       "lean_deg": round(math.degrees(math.acos(by[1] / L(by))), 1), "dist_osm_west_carriageway": round(dW, 2),
                       "min_dist_any_model_carriageway_edge": round(min_road, 2), "base_in_model_building": in_building,
                       "in_route": ROUTE_Z[0] <= base[2] <= ROUTE_Z[1]})
    blobs = []
    for b in l5["l5_StreetTreeCanopy"]:
        o = b["origin"]
        R, bv = L(b["bx"]), L(b["by"])
        dc = nearest_on(hill, (o[0], o[2]))[0]
        rho_c = max(0.0, dc - fw_in)
        clear_c = o[1] - bv * math.sqrt(max(0.0, 1 - (rho_c / R) ** 2)) if rho_c < R else None
        rho_f = 0.0 if fw_in <= dc <= fw_out else min(abs(dc - fw_in), abs(dc - fw_out))
        clear_f = o[1] - bv * math.sqrt(max(0.0, 1 - (rho_f / R) ** 2)) if rho_f < R else None
        blobs.append({"c": [round(o[0], 2), round(o[1], 2), round(o[2], 2)], "R": round(R, 2), "half_h": round(bv, 2),
                      "from_centreline": round(dc, 2), "min_y_over_carriageway": None if clear_c is None else round(clear_c, 2),
                      "min_y_over_footway": None if clear_f is None else round(clear_f, 2),
                      "reach_into_carriageway_m": round(max(0.0, fw_in - (dc - R)), 2)})
    def in_tri(px, pz, f):
        ax, az, bx, bz, cx, cz = f[:6]
        d1 = (px - bx) * (az - bz) - (ax - bx) * (pz - bz)
        d2 = (px - cx) * (bz - cz) - (bx - cx) * (pz - cz)
        d3 = (px - ax) * (cz - az) - (cx - ax) * (pz - az)
        return not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0))

    tanks = []
    for t in l5["l5_RooftopWaterTanks"]:
        rim = [v for v in t["roof_y_rim"] if v == v]
        gap_c = t["bottom_y"] - t["roof_y_center"] if t["roof_y_center"] == t["roof_y_center"] else None
        # Raycasts hit colliders; roof caps are visual-only slabs ~0.26 m above, so also test the visual top faces.
        tops = [f[6] for n in l5["nodes"] for f in (n.get("tris") or []) if in_tri(t["origin"][0], t["origin"][2], f)]
        below = [y for y in tops if y <= t["bottom_y"] + 0.05]
        tanks.append({"c": t["origin"], "bottom_y": t["bottom_y"], "roof_y_center": t["roof_y_center"],
                      "gap_center": None if gap_c is None else round(gap_c, 3),
                      "visual_gap": round(t["bottom_y"] - max(below), 3) if below else None,
                      "rim_min_gap": round(min(t["bottom_y"] - v for v in rim), 3) if rim else None,
                      "rim_max_gap": round(max(t["bottom_y"] - v for v in rim), 3) if rim else None})
    tarps = []
    for t in l5["l5_MonsoonTarpaulins"]:
        s = t["samples"]
        clears = [p[1] - p[3] for p in s if p[3] == p[3]]
        off = sum(1 for p in s if p[3] != p[3])
        high = sum(1 for p in s if p[3] == p[3] and p[1] - p[3] > 1.0)
        tarps.append({"c": t["origin"], "min_clear": round(min(clears), 3) if clears else None,
                      "max_clear": round(max(clears), 3) if clears else None, "samples": len(s),
                      "samples_below_roof": sum(1 for c in clears if c < 0.0), "samples_off_roof": off, "samples_gt_1m_above_collider": high})
    rt = [t for t in trunks if t["in_route"]]
    M["dressing"] = {
        "counts": l5["l5_counts"], "verify_rendered": l5["l5_verify"],
        "verify_headless_note": "verify() under --headless reports 72/72 violations because MultiMesh instance transforms are not stored by the dummy renderer (all identity); the rendered rerun reports 0.",
        "trunks": len(trunks), "trunks_in_route": len(rt),
        "trunk_footway_band_m": [fw_in, fw_out],
        "trunks_outside_footway_band": sum(not (fw_in <= t["from_centreline"] <= fw_out) for t in trunks),
        "trunks_max_clear_lt_1_2": sum(t["max_clear"] < 1.2 for t in trunks),
        "trunks_max_clear_lt_1_8": sum(t["max_clear"] < 1.8 for t in trunks),
        "trunks_max_clear_min": min(t["max_clear"] for t in trunks),
        "trunks_max_clear_median": round(float(np.median([t["max_clear"] for t in trunks])), 2),
        "trunks_over_carriageway_at_4_75m": sum(t["from_centreline_at_4_75m"] < fw_in for t in trunks),
        "trunks_in_model_carriageway": sum(t["min_dist_any_model_carriageway_edge"] < 0 for t in trunks),
        "trunks_base_in_model_building": sum(bool(t["base_in_model_building"]) for t in trunks),
        "west_trunks_within_3_5m_of_osm_west_carriageway": sum(t["side"] == "west" and t["dist_osm_west_carriageway"] < 3.5 for t in trunks),
        "west_trunks_in_route": sum(t["side"] == "west" for t in rt),
        "lean_deg_max": max(t["lean_deg"] for t in trunks),
        "canopy_blobs": len(blobs),
        "blobs_over_carriageway": sum(b["min_y_over_carriageway"] is not None for b in blobs),
        "blobs_over_carriageway_below_4_75m": sum(b["min_y_over_carriageway"] is not None and b["min_y_over_carriageway"] < 4.75 for b in blobs),
        "route_blobs_over_carriageway_below_4_75m": sum(b["min_y_over_carriageway"] is not None and b["min_y_over_carriageway"] < 4.75
                                                        and ROUTE_Z[0] <= b["c"][2] <= ROUTE_Z[1] for b in blobs),
        "trunks_near_capture_stations": [
            {"station": sid, "trunk": t["base"], "dist_m": round(dist(t["base"], p), 2)}
            for sid, p in STATIONS.items() for t in trunks if dist(t["base"], p) < 7.0],
        "min_canopy_y_over_carriageway": min((b["min_y_over_carriageway"] for b in blobs if b["min_y_over_carriageway"] is not None), default=None),
        "max_canopy_reach_into_carriageway_m": max(b["reach_into_carriageway_m"] for b in blobs),
        "blobs_over_footway_below_2_4m": sum(b["min_y_over_footway"] is not None and b["min_y_over_footway"] < 2.4 for b in blobs),
        "min_canopy_y_over_footway": min((b["min_y_over_footway"] for b in blobs if b["min_y_over_footway"] is not None), default=None),
        "tanks": len(tanks),
        "tanks_above_collider_gt_5cm": sum(t["gap_center"] is not None and t["gap_center"] > 0.05 for t in tanks),
        "tanks_with_visual_roof_faces": sum(t["visual_gap"] is not None for t in tanks),
        "tanks_floating_over_visual_roof_gt_5cm": sum(t["visual_gap"] is not None and t["visual_gap"] > 0.05 for t in tanks),
        "tanks_buried_gt_5cm": sum(t["gap_center"] is not None and t["gap_center"] < -0.05 for t in tanks),
        "tanks_rim_intersects_higher_face": sum(t["rim_min_gap"] is not None and t["rim_min_gap"] < -0.05 for t in tanks),
        "tanks_rim_overhang_gt_0_5m": sum(t["rim_max_gap"] is not None and t["rim_max_gap"] > 0.5 for t in tanks),
        "tanks_no_roof_hit": sum(t["gap_center"] is None for t in tanks),
        "tank_gap_center_range": [min(t["gap_center"] for t in tanks if t["gap_center"] is not None),
                                  max(t["gap_center"] for t in tanks if t["gap_center"] is not None)],
        "tarps": len(tarps),
        "tarps_with_samples_below_roof": sum(t["samples_below_roof"] > 0 for t in tarps),
        "tarps_with_samples_off_roof": sum(t["samples_off_roof"] > 0 for t in tarps),
        "tarps_with_tilt_high_side_gt_1m_above_collider": sum(t["samples_gt_1m_above_collider"] > 0 for t in tarps),
        "tarp_min_clear_range": [min(t["min_clear"] for t in tarps if t["min_clear"] is not None),
                                 max(t["min_clear"] for t in tarps if t["min_clear"] is not None)],
        "tarps_min_clear_lt_2cm": sum(t["min_clear"] is not None and 0 <= t["min_clear"] < 0.02 for t in tarps),
        "trunk_rows": trunks, "tank_rows": tanks, "tarp_rows": tarps,
    }

    # ---------- frame time ----------
    ft = {}
    for layer in range(6):
        p = os.path.join(EV, "capture", f"L{layer}-timing.json")
        if not os.path.exists(p):
            continue
        tj = json.load(open(p))
        v = tj["views"]
        ft[f"L{layer}"] = {"renderer": tj["renderer"], "api": tj["api"],
                           "max_median_ms": max(x["median_ms"] for x in v.values()),
                           "max_p95_ms": max(x["p95_ms"] for x in v.values()),
                           "worst_median_view": max(v, key=lambda k: v[k]["median_ms"]),
                           "worst_p95_view": max(v, key=lambda k: v[k]["p95_ms"]),
                           "r01_primitives": v["r01-st-peters-photo"]["primitives"],
                           "r01_draw_calls": v["r01-st-peters-photo"]["draw_calls"],
                           "budget_pass": all(x["median_ms"] <= 16.7 and x["p95_ms"] <= 33.0 for x in v.values())}
    M["frame_time"] = ft
    with open(os.path.join(HERE, "metrics.json"), "w", encoding="utf-8") as f:
        json.dump(M, f, indent=1, ensure_ascii=False)

    # ---------- plan overlay ----------
    osm_img = Image.open(os.path.join(EV, "reference", "osm-plan.png")).convert("RGB")
    S = 150.0 / 900.0

    def px(x, z):
        return (800 + (-(z + 250.0)) / S, 450 + (x - 25.0) / S)

    W_, H_ = osm_img.size
    out = Image.new("RGB", (W_, H_ + 130), (255, 255, 255))
    out.paste(osm_img, (0, 0))
    over = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    od = ImageDraw.Draw(over)
    # OSM-only (missing in model) buildings: orange hatch fill
    for o in obuild:
        r = next(r for r in per_osm if r["way"] == o["way"])
        if r["status"] == "missing":
            od.polygon([px(*p) for p in ways[o["way"]]["pts"]], fill=(255, 140, 0, 90))
    # model-only (extra) groups: translucent cyan fill
    fmask = Image.new("L", (W_, H_), 0)
    fd = ImageDraw.Draw(fmask)
    extra_mask = Image.new("L", (W_, H_), 0)
    ed = ImageDraw.Draw(extra_mask)
    extra_names = {r["name"] for r in per_model if r["status"] == "extra"}
    for n in model["nodes"]:
        if n["role"] not in ("building", "landmark") or any(k in n["path"] for k in NOT_BUILDINGS):
            continue
        for t in n.get("tris", []):
            tri = [px(t[0], t[1]), px(t[2], t[3]), px(t[4], t[5])]
            fd.polygon(tri, fill=255)
    for gg in mgroups:
        if gg["name"] in extra_names:
            ii, jj = np.nonzero(gg["mask"])
            for i, j in zip(ii, jj):
                u, v = px(XC[i], ZC[j])
                ed.rectangle([u - RES / S / 2, v - RES / S / 2, u + RES / S / 2, v + RES / S / 2], fill=255)
    fine = np.array(fmask) > 0
    er = fine.copy()
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)):
        er &= np.roll(np.roll(fine, di, 0), dj, 1)
    edge = fine & ~er
    ov = np.array(over)
    ex = np.array(extra_mask) > 0
    ov[ex] = (0, 200, 220, 70)
    ov[edge] = (0, 190, 230, 255)
    over = Image.fromarray(ov, "RGBA")
    od = ImageDraw.Draw(over)
    MAG = (230, 0, 200, 255)
    for k, rd in enumerate(model["roads"]):
        pts = [px(p[0], p[2]) for p in rd]
        od.line(pts, fill=MAG, width=4)
        w2 = model["road_widths"][k] / 2
        for sgn in (-1, 1):
            edge_pts = []
            for (pp, dd) in sample([xz(p) for p in rd], 2.0):
                across = (-dd[1], dd[0])
                edge_pts.append(px(pp[0] + across[0] * w2 * sgn, pp[1] + across[1] * w2 * sgn))
            od.line(edge_pts, fill=(230, 0, 200, 150), width=1)
    gp = [px(p[0], p[2]) for p in model["gully"]]
    for (a, b) in zip(gp[:-1], gp[1:]):
        L_ = dist(a, b)
        n_ = max(1, int(L_ / 12))
        for s in range(n_):
            if s % 2 == 0:
                t0, t1 = s / n_, (s + 1) / n_
                od.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0), (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=MAG, width=4)
    for a in M["anchors"]:
        if a["anchor"].startswith("Meena"):
            continue
        u, v = px(*a["model"])
        od.line([(u - 7, v), (u + 7, v)], fill=MAG, width=2)
        od.line([(u, v - 7), (u, v + 7)], fill=MAG, width=2)
    out.paste(Image.alpha_composite(Image.new("RGBA", (W_, H_), (0, 0, 0, 0)), over), (0, 0), over)
    d = ImageDraw.Draw(out)
    try:
        f = ImageFont.truetype("arial.ttf", 15)
        fb = ImageFont.truetype("arialbd.ttf", 16)
    except OSError:
        f = fb = ImageFont.load_default()
    y0 = H_ + 8
    d.text((10, y0), "Plan overlay: OSM layout (grey roads, beige buildings, red anchors) vs the recreated Godot model, same frame as capture 'plan' (150 m tall, 1 px = 0.167 m)", fill=(0, 0, 0), font=fb)
    items = [
        ((0, 190, 230), "outline", "Model building/landmark footprint (top faces of role building/landmark nodes, headless dump)"),
        ((0, 200, 220), "fill", "Model building with no OSM counterpart (best IoU < 0.1)"),
        ((255, 140, 0), "fill", "OSM building missing in the model (best IoU < 0.1)"),
        ((230, 0, 200), "line", "Model road centrelines (thin: carriageway edges at ROAD_WIDTHS/2); dashed = Nagrana footway; + = model anchors"),
    ]
    for i, (col, kind, label) in enumerate(items):
        yy = y0 + 28 + i * 22
        if kind == "outline":
            d.rectangle([12, yy, 40, yy + 14], outline=col, width=3)
        elif kind == "fill":
            d.rectangle([12, yy, 40, yy + 14], fill=tuple(int(c * 0.45 + 255 * 0.55) for c in col), outline=col)
        else:
            d.line([(12, yy + 7), (40, yy + 7)], fill=col, width=4)
        d.text((50, yy - 1), label, fill=(0, 0, 0), font=f)
    fp = M["footprint"]
    hr = M["hill_road"]
    d.text((1000, y0 + 28), f"Footprint IoU (0.5 m raster, frame): {fp['iou']:.2f}", fill=(0, 0, 0), font=f)
    d.text((1000, y0 + 50), f"Hill Road model vs OSM dual-carriageway midline: mean {hr['offset_to_osm_midline_mean_abs']:.1f} m, max {hr['offset_to_osm_midline_max_abs']:.1f} m", fill=(0, 0, 0), font=f)
    d.text((1000, y0 + 72), f"Model vs OSM east carriageway: mean {hr['offset_to_east_carriageway_mean_abs']:.2f} m", fill=(0, 0, 0), font=f)
    d.text((1000, y0 + 94), "Map data (c) OpenStreetMap contributors, ODbL 1.0. QA evidence, not shipped.", fill=(60, 60, 60), font=f)
    out.save(os.path.join(HERE, "plan-overlay.png"), optimize=True)
    print(json.dumps({k: M[k] for k in ("footprint",)}, indent=1, default=str)[:3000])
    print("hill_road", {k: v for k, v in M["hill_road"].items() if k != "rows"})
    print("nagrana", M["nagrana"])
    print("waroda_west", M["waroda_west"])
    print("anchors", json.dumps(M["anchors"], indent=0))
    print("dressing", {k: v for k, v in M["dressing"].items() if not k.endswith("_rows")})
    print("frame_time", json.dumps(M["frame_time"], indent=0))


if __name__ == "__main__":
    main()
