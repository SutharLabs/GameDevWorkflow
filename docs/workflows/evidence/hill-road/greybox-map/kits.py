"""Landmark detail kits for the greybox, informed by Street View study photos.

Adds what the OSM footprints cannot say: church massing (towers, domes, facade, apse), the green hall on Hill Road,
gate arches, frontage walls and railings, the Vaidya ground's fence, path, shrub bed, pitch strip and gate, and
traffic-signal poles from OSM nodes. Every group carries its provenance:
  osm             geometry from OSM (ODbL)
  photo-inferred  placed or sized by reading a study-only Street View photo (reference/street-view/), never traced. Confirm on site.
Writes kits.json (consumed by build_greybox.py) with primitives in game x/z (y up) and the Street View match cameras.
Run from evidence\\hill-road:
  uv run --no-project --with shapely python -X utf8 greybox-map\\kits.py
"""
import json, math, os
import xml.etree.ElementTree as ET
from shapely.geometry import LineString, Point, Polygon, box as sbox
from shapely.ops import unary_union, linemerge

HERE = os.path.dirname(os.path.abspath(__file__)); EV = os.path.dirname(HERE)
S = json.load(open(os.path.join(HERE, "scene.json"), encoding="utf-8"))
OSL = {str(o["way"]): o for o in json.load(open(os.path.join(EV, r"typology\open-spaces-landmarks.json"), encoding="utf-8-sig"))["open_spaces"]}
A, B = 0.11401, 0.99347
en2xz = lambda e, n: (A * e - B * n, -(B * e + A * n))
xz2en = lambda x, z: (A * x - B * z, -B * x - A * z)
dir_xz = lambda de, dn: (A * de - B * dn, -(B * de + A * dn))          # e/n direction -> x/z direction (rotation, no shift)
brg_xz = lambda deg: dir_xz(math.sin(math.radians(deg)), math.cos(math.radians(deg)))
r2 = lambda v: round(v, 2)
P2 = lambda p: [r2(p[0]), r2(p[1])]

groups, trees, cams = [], [], []
replace_buildings, drop_extras, clear_walls, clear_trees = [], [], [], []


def group(name, site, prov, note):
    g = {"name": name, "site": site, "provenance": prov, "note": note, "prims": []}; groups.append(g); return g["prims"]


class Frame:
    """Local frame: origin o (x/z), u = unit axis, v = u turned left (+90 deg). loc(a, b) -> x/z."""
    def __init__(s, o, u):
        L = math.hypot(*u); s.o, s.u = o, (u[0] / L, u[1] / L); s.v = (-s.u[1], s.u[0])
    def loc(s, a, b): return (s.o[0] + s.u[0] * a + s.v[0] * b, s.o[1] + s.u[1] * a + s.v[1] * b)
    def box(s, a0, a1, b0, b1, y0, y1, m):
        c = s.loc((a0 + a1) / 2, (b0 + b1) / 2)
        return {"p": "box", "c": P2(c), "u": [round(s.u[0], 5), round(s.u[1], 5)], "w": r2(a1 - a0), "d": r2(b1 - b0), "y0": r2(y0), "y1": r2(y1), "m": m}
    def beam(s, a0, b0, y0, a1, b1, y1, t, m):
        p, q = s.loc(a0, b0), s.loc(a1, b1)
        return {"p": "beam", "a": [r2(p[0]), r2(y0), r2(p[1])], "b": [r2(q[0]), r2(y1), r2(q[1])], "t": t, "m": m}
    def roof(s, kind, a0, a1, b0, b1, y, rh, m, over=0.5):
        c = s.loc((a0 + a1) / 2, (b0 + b1) / 2)
        return {"p": "roof", "kind": kind, "c": P2(c), "u": [round(s.u[0], 5), round(s.u[1], 5)], "w": r2(a1 - a0), "d": r2(b1 - b0), "y": r2(y), "rh": r2(rh), "over": over, "m": m}
    def cyl(s, a, b, y0, y1, r0, m, r1=None, seg=16):
        c = s.loc(a, b); return {"p": "cyl", "c": P2(c), "y0": r2(y0), "y1": r2(y1), "r0": r2(r0), "r1": r2(r0 if r1 is None else r1), "seg": seg, "m": m}
    def dome(s, a, b, y, r, m):
        c = s.loc(a, b); return {"p": "dome", "c": P2(c), "y": r2(y), "r": r2(r), "m": m}
    def disc(s, a, b, y, r, t, m):            # vertical disc facing +u (rose window)
        p, q = s.loc(a, b), s.loc(a + t, b)
        return {"p": "cylax", "a": [r2(p[0]), r2(y), r2(p[1])], "b": [r2(q[0]), r2(y), r2(q[1])], "r": r, "seg": 20, "m": m}


def arch(F, a, half_span, spring, rise, t, depth, m, n=9):
    """Segmental arch across the local v axis at local u = a (beams through a circle). Returns prims."""
    R = (half_span ** 2 + rise ** 2) / (2 * rise); cy = spring + rise - R
    th0 = math.asin(half_span / R); out = []
    pts = [(math.sin(-th0 + 2 * th0 * i / n) * R, cy + math.cos(-th0 + 2 * th0 * i / n) * R) for i in range(n + 1)]
    for (b0, y0), (b1, y1) in zip(pts, pts[1:]):
        for da in (-depth / 2 + t / 2, depth / 2 - t / 2) if depth > t * 1.5 else (0,):
            out.append(F.beam(a + da, b0, y0, a + da, b1, y1, t, m))
    return out


def tree(xz, kind, h, crown_r, why):
    trees.append({"xz": P2(xz), "kind": kind, "h": h, "crown_r": crown_r, "why": why})


def road(name_part, hw=None):
    sel = [l for l in S["road_lines"] if name_part.lower() in (l["name"] or "").lower() and (hw is None or l["hw"] == hw)]
    if not sel: return None, 0.0
    g = unary_union([LineString(l["xz"]) for l in sel]); g = linemerge(g) if g.geom_type == "MultiLineString" else g
    return g, max(l["w"] for l in sel)


def side_offset(line, dist, toward_xz):
    """Offset a (multi)line by dist to the side of toward_xz; returns list of LineStrings."""
    parts = [line] if line.geom_type == "LineString" else list(line.geoms)
    p = Point(toward_xz); part = min(parts, key=lambda q: q.distance(p))
    d = part.project(p); a = part.interpolate(max(0, d - 1)); b = part.interpolate(min(part.length, d + 1)); c = part.interpolate(d)
    cross = (b.x - a.x) * (p.y - c.y) - (b.y - a.y) * (p.x - c.x)
    off = part.offset_curve(dist if cross > 0 else -dist)
    return off


def clip_en(line, e0, e1, n0=-1e9, n1=1e9):
    """Clip an x/z line to an e/n box."""
    corners = [en2xz(e0, n0 if n0 > -1e8 else -5000), en2xz(e1, n0 if n0 > -1e8 else -5000), en2xz(e1, n1 if n1 < 1e8 else 5000), en2xz(e0, n1 if n1 < 1e8 else 5000)]
    g = line.intersection(Polygon(corners))
    parts = [g] if g.geom_type == "LineString" else [q for q in getattr(g, "geoms", []) if q.geom_type == "LineString"]
    return max(parts, key=lambda q: q.length) if parts else None


def fence_run(prims, line, gap_pts=(), gap=0.0, wall_h=0.0, top_h=2.0, post=2.5, m_wall="kit_wall", m_iron="kit_iron", pier=None, bars=True):
    """Low wall (optional) + posts + rails (+ vertical bars) along a polyline, leaving gaps around gap_pts."""
    L = line.length; nseg = max(1, int(L / post)); gp = [line.project(Point(q)) for q in gap_pts]
    ingap = lambda d: any(abs(d - g) < gap / 2 for g in gp)
    pts = [line.interpolate(L * i / nseg) for i in range(nseg + 1)]
    for i in range(nseg):
        d0, d1 = L * i / nseg, L * (i + 1) / nseg
        if ingap((d0 + d1) / 2): continue
        a, b = pts[i], pts[i + 1]
        u = (b.x - a.x, b.y - a.y); F = Frame((a.x, a.y), u); Ls = math.hypot(*u)
        if wall_h > 0: prims.append(F.box(0, Ls, -0.12, 0.12, 0, wall_h, m_wall))
        prims.append(F.box(-0.09, 0.09, -0.09, 0.09, 0, top_h, pier or m_iron) if not pier else F.box(-0.22, 0.22, -0.22, 0.22, 0, top_h + 0.15, pier))
        prims.append(F.beam(0, 0, top_h - 0.08, Ls, 0, top_h - 0.08, 0.05, m_iron))
        prims.append(F.beam(0, 0, max(wall_h, 0.15) + 0.12, Ls, 0, max(wall_h, 0.15) + 0.12, 0.05, m_iron))
        if bars:
            nb = int(Ls / 0.45)
            for k in range(1, nb): prims.append(F.beam(Ls * k / nb, 0, max(wall_h, 0.1), Ls * k / nb, 0, top_h - 0.08, 0.025, m_iron))


def ring_of(poly): return [P2(c) for c in poly.exterior.coords][:-1]


# =============================================================== St Peter's Church (Hill Road)
sp = next(b for b in S["buildings"] if b["name"] == "St. Peter's Church")
spP = Polygon(sp["fp"]).buffer(0); mrr = list(spP.minimum_rotated_rectangle.exterior.coords)[:4]
edges = [((mrr[i][0] - mrr[(i + 1) % 4][0]), (mrr[i][1] - mrr[(i + 1) % 4][1])) for i in range(2)]
lu = max(edges, key=lambda d: math.hypot(*d)); Lc = math.hypot(*lu); Wc = min(math.hypot(*d) for d in edges)
east = dir_xz(1, 0); u = lu if lu[0] * east[0] + lu[1] * east[1] > 0 else (-lu[0], -lu[1])   # u points to the east end (facade)
F = Frame((spP.minimum_rotated_rectangle.centroid.x, spP.minimum_rotated_rectangle.centroid.y), u)
nv = dir_xz(0, 1); vn = 1 if F.v[0] * nv[0] + F.v[1] * nv[1] > 0 else -1                            # +b toward Hill Road (north)
a_e, a_w, hb = Lc / 2, -Lc / 2, Wc / 2
pr = group("st_peters_church", "St Peter's Church, Hill Road", "photo-inferred",
           "OSM way 511064344 footprint ({:.1f} x {:.1f} m). Facade at the EAST end facing the forecourt and Hill Road gate, two flanking towers "
           "(square shafts, octagonal drum, dome, lantern, cross) per ref01 + sv01; nave 15 m eave with 6 m gable, aisles 9 m, apse at the west end. "
           "Replaces the old guess (two square towers on the north long side).".format(Lc, Wc))
nave_b = 7.5; tw = 7.0; apse_r = nave_b
pr += [F.box(a_w + apse_r, a_e, -nave_b, nave_b, 0, 15.0, "kit_cream"),
       F.roof("gable", a_w + apse_r, a_e + 0.3, -nave_b, nave_b, 15.0, 6.0, "kit_roof", over=0.6)]
for s_ in (-1, 1):
    b0, b1 = sorted((s_ * nave_b, s_ * (hb - 0.5)))
    pr += [F.box(a_w + apse_r + 2, a_e - tw, b0, b1, 0, 9.0, "kit_cream"), F.roof("shed" if False else "hip", a_w + apse_r + 2, a_e - tw, b0, b1, 9.0, 1.4, "kit_roof", over=0.4)]
    for k in range(7):     # arched side windows (dark recesses) on the aisle walls
        a = a_w + apse_r + 5 + k * (Lc - apse_r - tw - 8) / 6; bw = s_ * (hb - 0.5) + s_ * 0.06
        pr.append(F.box(a - 0.8, a + 0.8, bw - 0.08, bw + 0.08, 2.6, 6.8, "kit_dark"))
        pr.append(F.cyl(a, bw, 6.8, 6.95, 0.8, "kit_dark", seg=10))
    bt0, bt1 = sorted((s_ * (nave_b + 0.7), s_ * (hb - 0.5)))
    ta = (a_e - tw, a_e); tb = (bt0, bt1); tc = ((ta[0] + ta[1]) / 2, (tb[0] + tb[1]) / 2)
    pr += [F.box(ta[0], ta[1], tb[0], tb[1], 0, 19.0, "kit_cream"), F.box(ta[0] - 0.3, ta[1] + 0.3, tb[0] - 0.3, tb[1] + 0.3, 19.0, 19.8, "kit_trim"),
           F.cyl(tc[0], tc[1], 19.8, 24.0, 3.0, "kit_cream", seg=8), F.cyl(tc[0], tc[1], 24.0, 24.5, 3.4, "kit_trim", seg=8),
           F.dome(tc[0], tc[1], 24.5, 3.1, "kit_dome"), F.cyl(tc[0], tc[1], 27.4, 29.0, 0.55, "kit_cream", seg=8),
           F.beam(tc[0], tc[1], 29.0, tc[0], tc[1], 31.2, 0.18, "kit_iron"), F.beam(tc[0], tc[1] - 0.6, 30.5, tc[0], tc[1] + 0.6, 30.5, 0.16, "kit_iron")]
    for yy in (8.0, 14.0):     # belfry / tower openings facing east and outward
        pr.append(F.box(ta[1] - 0.05, ta[1] + 0.08, tc[1] - 0.8, tc[1] + 0.8, yy, yy + 2.6, "kit_dark"))
pr += [F.cyl(a_w + apse_r, 0, 0, 12.0, apse_r, "kit_cream", seg=16), F.dome(a_w + apse_r, 0, 12.0, apse_r * 0.98, "kit_roof")]
pr += [F.disc(a_e + 0.02, 0, 16.6, 2.0, 0.12, "kit_dark"),                                    # rose window under the pediment
       F.box(a_e, a_e + 0.15, -2.6, 2.6, 0, 6.5, "kit_dark"), F.cyl(a_e + 0.07, 0, 6.5, 6.6, 2.6, "kit_dark", seg=12),   # great arched entrance (ref01)
       F.box(a_e, a_e + 0.6, -nave_b - 0.3, nave_b + 0.3, 14.6, 15.4, "kit_trim"),                # cornice band with roundels (ref01)
       F.beam(a_e + 0.3, 0, 21.0, a_e + 0.3, 0, 23.4, 0.22, "kit_iron"), F.beam(a_e + 0.3, -0.7, 22.7, a_e + 0.3, 0.7, 22.7, 0.2, "kit_iron")]
replace_buildings.append(sp["way"]); drop_extras.append("St Peter's tower")
clear_trees.append(ring_of(spP.buffer(0.5)))

# frontage: green hall (L-shaped), gate, low wall + railing, forecourt planting
hr, hw = road("Hill Road")
front = side_offset(hr, hw / 2 + 1.6 + 0.35, F.o)                     # wall line just behind the sidewalk on the church side
fr = clip_en(front, 336, 462)
def at_e(line, e):
    """Point and unit tangent where line crosses easting e."""
    best = None
    for i in range(int(line.length) + 1):
        p = line.interpolate(i); pe = xz2en(p.x, p.y)[0]
        if best is None or abs(pe - e) < best[0]: best = (abs(pe - e), i)
    d = best[1]; p = line.interpolate(d); q = line.interpolate(min(line.length, d + 1)); o = line.interpolate(max(0, d - 1))
    t = (q.x - o.x, q.y - o.y); L = math.hypot(*t); return (p.x, p.y), (t[0] / L, t[1] / L)
gate_pt, gt = at_e(fr, 409.5)
in_dir = (F.o[0] - gate_pt[0], F.o[1] - gate_pt[1])
G = Frame(gate_pt, gt)
if G.v[0] * in_dir[0] + G.v[1] * in_dir[1] < 0: G = Frame(gate_pt, (-gt[0], -gt[1]))   # +b = inside the compound
hall_e0, hall_e1, wing_e0 = 411.5, 449.0, 437.0       # from sv01 rays (hall W end x=+0.21, wing -0.85..-0.68) off the solved eye
proj = lambda p: (p[0] - G.o[0]) * G.u[0] + (p[1] - G.o[1]) * G.u[1]
aW, aE, aK = (proj(at_e(fr, e)[0]) for e in (hall_e0, hall_e1, wing_e0))
a0, wl = sorted((aW, aK)); wl2, wr = sorted((aK, aE))          # main hall a0..wl, wing wl2..wr (orientation-independent)
if aE < aW: a0, wl, wl2, wr = aK, aW, aE, aK                     # frame runs west: main hall aK..aW, wing aE..aK
wl_main_end = wl
pr = group("st_peters_hall", "St Peter's / St Stanislaus green hall on Hill Road", "photo-inferred",
           "Not in OSM. sv01 shows a long single-storey green hall (cream window frames, ~10 bays, brown corrugated hipped roof) along the Hill Road "
           "frontage east of the gate, with a two-storey gabled wing at its east end. Extent e 411-449 comes from the sv01 rays off the solved camera "
           "(the earlier mosaic read of e 403-454 did not fit the photo). Front 1.2 m behind the railing, 7.5 m deep; wing 12 m wide, 19 m deep. "
           "Confirm use, length and depth on site.")
b_f = 1.2
pr += [G.box(a0, wl, b_f, b_f + 7.5, 0, 4.6, "kit_hall"), G.roof("hip", a0, wl, b_f, b_f + 7.5, 4.6, 2.0, "kit_roof_metal", over=0.7),
       G.box(wl2, wr, b_f, b_f + 19.0, 0, 7.6, "kit_hall"), G.roof("gable_d", wl2, wr, b_f, b_f + 19.0, 7.6, 2.6, "kit_roof_metal", over=0.6)]
nb = 10
for k in range(nb):            # cream-framed windows (frame proud, dark pane)
    a = a0 + 2.0 + k * (wl - a0 - 4.0) / (nb - 1)
    pr += [G.box(a - 0.75, a + 0.75, b_f - 0.1, b_f, 1.0, 3.6, "kit_trim"), G.box(a - 0.5, a + 0.5, b_f - 0.14, b_f - 0.1, 1.2, 3.4, "kit_dark")]
for a in (wl2 + 2.5, wr - 2.5):
    for y in (1.0, 4.4):
        pr += [G.box(a - 0.75, a + 0.75, b_f - 0.1, b_f, y, y + 2.4, "kit_trim"), G.box(a - 0.5, a + 0.5, b_f - 0.14, b_f - 0.1, y + 0.2, y + 2.2, "kit_dark")]
hall_fp = unary_union([Polygon([G.loc(a0, b_f), G.loc(wl, b_f), G.loc(wl, b_f + 7.5), G.loc(a0, b_f + 7.5)]),
                       Polygon([G.loc(wl2, b_f), G.loc(wr, b_f), G.loc(wr, b_f + 19), G.loc(wl2, b_f + 19)])])
clear_trees.append(ring_of(hall_fp.buffer(0.8).convex_hull if hall_fp.geom_type != "Polygon" else hall_fp.buffer(0.8)))

pr = group("st_peters_frontage", "St Peter's Hill Road frontage", "photo-inferred",
           "sv01: continuous low wall with cream piers and metal railing along the Hill Road footpath from the church to past the hall; a small ornate "
           "pedimented gate between the hall and the church forecourt. Gate easting 409.5 from the sv01 ray, matching the OSM footway into the "
           "compound at e 406-407; confirm on site.")
fence_run(pr, fr, gap_pts=[gate_pt], gap=4.2, wall_h=0.6, top_h=1.7, post=2.8, m_wall="kit_trim", pier="kit_trim")
pr += [G.box(-2.6, -1.8, -0.4, 0.4, 0, 3.6, "kit_trim"), G.box(1.8, 2.6, -0.4, 0.4, 0, 3.6, "kit_trim"),
       G.box(-2.9, 2.9, -0.55, 0.55, 3.6, 4.3, "kit_trim"), G.roof("gable_d", -2.9, 2.9, -0.6, 0.6, 4.3, 0.9, "kit_trim", over=0.1)]
pr += arch(G, 0, 1.8, 2.6, 0.7, 0.3, 0.6, "kit_trim")
clear_walls.append(ring_of(fr.buffer(1.2)))
tree(G.loc(-3.5, 2.5), "palm", 12.0, 3.2, "sv01: coconut palms in the forecourt behind the gate")
tree(G.loc(-7.0, 5.5), "palm", 14.0, 3.4, "sv01: coconut palms in the forecourt behind the gate")
tree(G.loc(-11.0, 3.0), "palm", 11.0, 3.0, "sv01: palm by the facade")
tree(G.loc(-12.5, 9.0), "araucaria", 17.0, 2.6, "sv01: tall conical Araucaria in front of the facade")
for k, a in enumerate((-4.5, -8.0, 3.5)):
    tree(G.loc(a, 1.3), "bush", 2.4, 1.6, "sv01: bougainvillea over the railing near the gate")

# =============================================================== St Andrew's Church (St Paul Road)
sa = OSL["192598442"]; saP = Polygon(sa["polygon_xz"]).buffer(0)
pr = group("st_andrews_church", "St Andrew's Church, St Paul Road / Hill Road", "photo-inferred",
           "Church 1575, facade 1616. OSM way 192598442 is a place_of_worship area with no building, so the church was missing from the greybox. "
           "Nave e -176..-134 along n 41 (red-tiled roof in the study mosaic), white baroque facade screen at the EAST end facing the forecourt and the "
           "St Paul Road gate (sv02), square belfry on the facade's north side (seen through the gate arch). Confirm dimensions on site.")
E = Frame(en2xz(-155.0, 41.0), dir_xz(1, 0))
nvn = 1 if (E.v[0] * dir_xz(0, 1)[0] + E.v[1] * dir_xz(0, 1)[1]) > 0 else -1
fa = 21.0                                                    # facade plane (local u): e -134
pr += [E.box(-21.0, fa, -6.5, 6.5, 0, 11.0, "kit_white"), E.roof("gable", -21.0, fa, -6.5, 6.5, 11.0, 4.2, "kit_roof", over=0.6),
       E.box(-21.0, -12.0, -6.5 - 4.5, -6.5, 0, 6.0, "kit_white"), E.roof("hip", -21.0, -12.0, -11.0, -6.5, 6.0, 1.4, "kit_roof", over=0.3),
       E.box(-21.0, -12.0, 6.5, 11.0, 0, 6.0, "kit_white"), E.roof("hip", -21.0, -12.0, 6.5, 11.0, 6.0, 1.4, "kit_roof", over=0.3),
       E.box(fa, fa + 1.4, -8.0, 8.0, 0, 14.0, "kit_white"),                                   # facade screen, wider and taller than the nave
       E.box(fa - 0.1, fa + 1.6, -8.4, 8.4, 9.0, 9.7, "kit_trim"),                              # entablature band
       E.roof("gable", fa, fa + 1.4, -6.0, 6.0, 14.0, 3.0, "kit_white", over=0.05),
       E.box(fa + 1.4, fa + 1.5, -1.6, 1.6, 0, 4.4, "kit_dark"), E.cyl(fa + 1.45, 0, 4.4, 4.5, 1.6, "kit_dark", seg=10),
       E.box(fa + 1.4, fa + 1.5, -0.7, 0.7, 10.6, 12.6, "kit_dark")]
for s_ in (-1, 1):
    pr += [E.box(fa + 1.4, fa + 1.5, s_ * 4.5 - 0.6, s_ * 4.5 + 0.6, 1.5, 3.8, "kit_dark"),
           E.box(fa, fa + 1.4, s_ * 8.0 - 0.6, s_ * 8.0 + 0.6, 14.0, 15.6, "kit_white"), E.cyl(fa + 0.7, s_ * 8.0, 15.6, 16.6, 0.35, "kit_white", r1=0.05, seg=8)]
    for k in range(5):
        a = -18 + k * 7.2
        pr.append(E.box(a - 0.6, a + 0.6, s_ * 6.56 - 0.04, s_ * 6.56 + 0.04, 3.5, 7.0, "kit_dark"))
pr += [E.beam(fa + 0.7, 0, 17.0, fa + 0.7, 0, 19.0, 0.18, "kit_iron"), E.beam(fa + 0.7, -0.6, 18.4, fa + 0.7, 0.6, 18.4, 0.16, "kit_iron")]
bt = nvn * 11.0                                               # belfry on the north side, its face flush with the facade
pr += [E.box(fa - 4.6, fa + 0.6, bt - 2.6, bt + 2.6, 0, 18.0, "kit_white"), E.box(fa - 4.9, fa + 0.9, bt - 2.9, bt + 2.9, 18.0, 18.6, "kit_trim"),
       E.roof("hip", fa - 4.6, fa + 0.6, bt - 2.6, bt + 2.6, 18.6, 2.8, "kit_white", over=0.2)]
for yy in (6.0, 13.5):
    pr.append(E.box(fa + 0.6, fa + 0.7, bt - 0.6, bt + 0.6, yy, yy + 2.2, "kit_dark"))
saCh = Polygon([E.loc(-21.5, -11.5), E.loc(fa + 2, -11.5), E.loc(fa + 2, 11.5), E.loc(-21.5, 11.5)]).union(
    Polygon([E.loc(fa - 5, bt - 3), E.loc(fa + 1, bt - 3), E.loc(fa + 1, bt + 3), E.loc(fa - 5, bt + 3)]).buffer(0))
clear_trees.append(ring_of(saCh.convex_hull.buffer(0.5)))

spr, spw = road("Paul")
sa_front = clip_en(side_offset(spr, spw / 2 + 0.6, E.o), -120, -80, 4, 66) if spr is not None else None
gate_xz = en2xz(-99.0, 44.0)
if sa_front is not None:
    gd = sa_front.project(Point(gate_xz)); gp = sa_front.interpolate(gd); q = sa_front.interpolate(min(sa_front.length, gd + 1)); o_ = sa_front.interpolate(max(0, gd - 1))
    gate_xz = (gp.x, gp.y); gtan = (q.x - o_.x, q.y - o_.y)
else:
    gtan = dir_xz(0, 1)
GA0 = Frame(gate_xz, gtan)
if GA0.v[0] * (E.o[0] - gate_xz[0]) + GA0.v[1] * (E.o[1] - gate_xz[1]) < 0: GA0 = Frame(gate_xz, (-gtan[0], -gtan[1]))
SA_RECESS = 7.0     # sv02: arch posts span photo x -0.21..+0.11 (≈12 m away at hfov 105) behind a sloped apron with a car parked on it
GA = Frame(GA0.loc(0, SA_RECESS), GA0.u)
pr = group("st_andrews_gate_and_wall", "St Andrew's gate arch and compound wall on St Paul Road", "photo-inferred",
           "sv02/sv04: white arched gateway (lettered SAINT ANDREW CHURCH, saltire cross on top) with white piers and a black iron gate, "
           "recessed ~7 m behind the St Paul Road frontage on a sloped apron, reached between splayed lattice walls; "
           "frontage of a low red wall with white lattice panels and chain-link fencing above; wayside cross on the fence. Gate on the "
           "church axis (St Paul Road frontage near e -88 n 46); recess and post spacing from the sv02 arch angles; confirm on site.")
pr += [GA.box(-3.3, -2.1, -0.5, 0.5, 0, 5.2, "kit_white"), GA.box(2.1, 3.3, -0.5, 0.5, 0, 5.2, "kit_white")]
pr += arch(GA, 0, 2.7, 5.0, 1.4, 0.7, 0.9, "kit_white", n=10)
pr += [GA.beam(0, -0.9, 6.2, 0, 0.9, 8.0, 0.22, "kit_white"), GA.beam(0, 0.9, 6.2, 0, -0.9, 8.0, 0.22, "kit_white")]    # St Andrew's cross
for s_ in (-1, 1):            # side pedestrian gates: smaller piers + iron leaves, then splayed walls back to the frontage
    pr += [GA.box(s_ * 5.0 - 0.45, s_ * 5.0 + 0.45, -0.45, 0.45, 0, 2.8, "kit_white"), GA.box(s_ * 5.0 - 0.55, s_ * 5.0 + 0.55, -0.55, 0.55, 2.8, 3.1, "kit_white")]
    pr.append(GA.box(min(s_ * 2.1, s_ * 4.55), max(s_ * 2.1, s_ * 4.55), -0.05, 0.05, 0.05, 1.9, "kit_iron"))
    fence_run(pr, LineString([GA0.loc(s_ * 6.2, 0), GA.loc(s_ * 5.5, 0)]), wall_h=0.95, top_h=2.3, post=2.4, m_wall="kit_redwall", bars=False)
apron = Polygon([GA0.loc(-6.2, 0), GA0.loc(6.2, 0), GA.loc(5.5, -0.5), GA.loc(-5.5, -0.5)])
pr.append({"p": "poly", "ring": ring_of(apron), "y0": 0.0, "y1": 0.08, "m": "kit_paving"})
clear_walls.append(ring_of(apron.buffer(1.0)))
if sa_front is not None:
    fence_run(pr, sa_front, gap_pts=[gate_xz], gap=12.4, wall_h=0.95, top_h=2.3, post=3.0, m_wall="kit_redwall", bars=False)
    clear_walls.append(ring_of(sa_front.buffer(1.2)))
tree(E.loc(fa + 8, 7.5 * nvn), "tree", 15.0, 6.5, "sv02: large rain tree north of the forecourt path")
tree(E.loc(fa + 13, -7.0 * nvn), "tree", 14.0, 6.0, "sv02: large banyan south of the forecourt path")

# =============================================================== General Arun Kumar Vaidya Playground
P = Polygon(OSL["39903051"]["polygon_xz"]).buffer(0); Gd = Polygon(OSL["479425377"]["polygon_xz"]).buffer(0)
pr = group("vaidya_ground", "General Arun Kumar Vaidya Playground and Garden", "photo-inferred",
           "sv05-sv07 (Jan 2019): bare earth maidan; the garden side is a ~2.2 m vertical-bar iron railing with a shrub bed in front and a ~2 m "
           "brick-paved perimeter path inside it, with tall lamp poles in the bed; a curving shrub island at the north end; the entrance "
           "on the Vaidya Marg side has a steel frame carrying a red board and blue bins; a small red-awning kiosk near it. "
           "Fence line = OSM playground edge within 4 m of the OSM garden; other placements from the photos. Confirm on site.")
edge = P.exterior.intersection(Gd.buffer(4.0))
edge = linemerge(edge) if edge.geom_type == "MultiLineString" else edge
fl = max([edge] if edge.geom_type == "LineString" else list(edge.geoms), key=lambda q: q.length)
fence_run(pr, fl, wall_h=0.35, top_h=2.2, post=3.0, m_wall="kit_wall", pier=None)
clear_walls.append(ring_of(fl.buffer(1.5)))          # sv06/sv07: railing on a low plinth, not the OSM-derived solid wall
inner = P.buffer(-0.01)
bed = fl.buffer(1.3, cap_style="flat").intersection(inner).buffer(0)
path = fl.buffer(3.3, cap_style="flat").intersection(inner).difference(bed).buffer(0)
for g_, m_, y0, y1 in ((bed, "kit_hedge", 0.0, 0.7), (path, "kit_paving", 0.0, 0.06)):
    for q in ([g_] if g_.geom_type == "Polygon" else list(g_.geoms)):
        if q.area > 1: pr.append({"p": "poly", "ring": ring_of(q.simplify(0.2)), "y0": y0, "y1": y1, "m": m_})
for k in range(1, 4):           # lamp poles in the shrub bed
    p = fl.interpolate(fl.length * k / 4); q = fl.interpolate(min(fl.length, fl.length * k / 4 + 1))
    LF = Frame((p.x, p.y), (q.x - p.x, q.y - p.y))
    if not inner.contains(Point(LF.loc(0, 1))): LF = Frame((p.x, p.y), (p.x - q.x, p.y - q.y))
    pr += [LF.beam(0, 0.8, 0, 0, 0.8, 8.0, 0.16, "kit_iron"), LF.beam(0, 0.8, 7.9, 0, 2.2, 8.1, 0.08, "kit_iron"), LF.box(-0.2, 0.2, 2.0, 2.6, 7.75, 7.95, "kit_iron")]
mr = list(P.minimum_rotated_rectangle.exterior.coords)[:4]
e01 = (mr[1][0] - mr[0][0], mr[1][1] - mr[0][1]); e12 = (mr[2][0] - mr[1][0], mr[2][1] - mr[1][1])
ax = e01 if math.hypot(*e01) > math.hypot(*e12) else e12
c = P.difference(fl.buffer(6)).centroid
PF = Frame((c.x, c.y), ax)
pr.append(PF.box(-11.0, 11.0, -1.5, 1.5, 0.0, 0.035, "kit_pitchstrip"))
icc = en2xz(446.5, -194.5)   # sv06: island spans photo x -0.82..-0.24 (bearing 330..2), base ~9-11 m ahead of the pano eye
bedF = Frame(icc, (fl.coords[1][0] - fl.coords[0][0], fl.coords[1][1] - fl.coords[0][1]))
isl = Point(0, 0).buffer(1.0, quad_segs=10)
pr.append({"p": "poly", "ring": [P2(bedF.loc(x * 5.0, z * 2.4)) for x, z in list(isl.exterior.coords)[:-1]], "y0": 0.0, "y1": 0.55, "m": "kit_hedge"})
# sv05/sv06/sv07 are three views of ONE pano (same minimap pin). Compass needles read headings 185.9 / 22.8 / 107.8; the red entrance
# board sits at bearing 147 (sv05 x=-0.49) and 142 (sv07 x=+0.415), the green-netted tower at 158.5 in both (confirms hfov 117).
# Railing N end (OSM 455.4,-184.7) at ~5-14 deg and the entrance on the Vaidya Marg frontage at ~145 deg solve the eye below.
VD_EYE, VD_GATE_BRG = (449.5, -205.5), 145.0
open_near = P.buffer(-1.5).intersection(Point(en2xz(*VD_EYE)).buffer(13.0, quad_segs=8)).buffer(0)
open_near = open_near if open_near.geom_type == "Polygon" else max(open_near.geoms, key=lambda q: q.area)
clear_trees.append(ring_of(open_near))   # the pano stands on open ground; sv06 shows only the shrub island within ~13 m
gate_pt_v = None
ray = LineString([en2xz(*VD_EYE), en2xz(VD_EYE[0] + math.sin(math.radians(VD_GATE_BRG)) * 200, VD_EYE[1] + math.cos(math.radians(VD_GATE_BRG)) * 200)])
hit = P.exterior.intersection(ray)
hits = [hit] if hit.geom_type == "Point" else [q for q in getattr(hit, "geoms", []) if q.geom_type == "Point"]
if hits:
    gp_ = min(hits, key=lambda q: q.distance(Point(ray.coords[0]))); s_ = P.exterior.project(gp_)
    q = P.exterior.interpolate(s_ + 1.0); gate_pt_v = (gp_.x, gp_.y)
    VG = Frame(gate_pt_v, (q.x - gp_.x, q.y - gp_.y))
    if not P.contains(Point(VG.loc(0, 2))): VG = Frame(gate_pt_v, (gp_.x - q.x, gp_.y - q.y))
    corner = Point(en2xz(487.3, -251.3))         # railing meets the frontage; kiosk is on this side of the board, bins on the other
    sk = 1.0 if (corner.x - gp_.x) * VG.u[0] + (corner.y - gp_.y) * VG.u[1] > 0 else -1.0
    pr += [VG.box(-2.2, -1.9, -0.15, 0.15, 0, 4.0, "kit_iron"), VG.box(1.9, 2.2, -0.15, 0.15, 0, 4.0, "kit_iron"),
           VG.box(-2.4, 2.4, -0.06, 0.06, 3.2, 4.1, "kit_red"), VG.box(-1.9, 1.9, -0.04, 0.04, 0.05, 1.6, "kit_iron"),
           VG.box(*sorted((sk * 3.0, sk * 5.5)), 2.0, 4.5, 0, 2.5, "kit_wall"), VG.roof("hip", *sorted((sk * 2.6, sk * 5.9)), 1.6, 4.9, 2.5, 0.7, "kit_red", over=0.3)]
    for k in range(3): pr.append(VG.cyl(-sk * (3.0 + k * 0.8), 1.2, 0, 1.0, 0.3, "kit_iron", seg=8))
    clear_walls.append(ring_of(Point(gate_pt_v).buffer(3.0)))

# =============================================================== traffic signals (OSM nodes)
root = ET.parse(os.path.join(EV, r"osm\bandra-wide.osm")).getroot()
ll2en = lambda lon, lat: ((lon - 72.8260536) * 105220, (lat - 19.0546940) * 111320)
lines = [(LineString(l["xz"]), l) for l in S["road_lines"] if l["hw"] not in ("footway", "path", "steps", "pedestrian", "cycleway")]
bld_u = unary_union([Polygon(b["fp"]).buffer(0) for b in S["buildings"]])
pr = group("traffic_signals", "Traffic signals", "osm",
           "OSM highway=traffic_signals nodes inside the mapped streets; pole set on the kerb beside the node (side of the node, else the right-hand kerb), "
           "3.6 m pole with a 3-aspect head facing the approaching traffic; sv01 shows them at the Hill Road / Manuel Gonsalves Road junction.")
n_sig = 0
for nd in root.iter("node"):
    t = {x.get("k"): x.get("v") for x in nd.iter("tag")}
    if t.get("highway") != "traffic_signals": continue
    e, n = ll2en(float(nd.get("lon")), float(nd.get("lat"))); p = Point(en2xz(e, n))
    near = [(ln.distance(p), ln, l) for ln, l in lines]
    if not near: continue
    d, ln, l = min(near, key=lambda q: q[0])
    if d > 6: continue
    s0 = ln.project(p); a = ln.interpolate(max(0, s0 - 1)); b = ln.interpolate(min(ln.length, s0 + 1)); c0 = ln.interpolate(s0)
    tx, tz = b.x - a.x, b.y - a.y; L = math.hypot(tx, tz) or 1; tx, tz = tx / L, tz / L
    nx, nz = -tz, tx
    side = (p.x - c0.x) * nx + (p.y - c0.y) * nz
    sgn = (1 if side > 0 else -1) if abs(side) > 0.8 else -1
    off = l["w"] / 2 + 0.5; px, pz = c0.x + nx * off * sgn, c0.y + nz * off * sgn
    if bld_u.contains(Point(px, pz)): continue
    SF = Frame((px, pz), (tx, tz))
    pr += [SF.beam(0, 0, 0, 0, 0, 3.6, 0.12, "kit_signal"), SF.box(-0.18, 0.18, -0.2 * sgn - 0.18, -0.2 * sgn + 0.18, 2.5, 3.5, "kit_signal")]
    n_sig += 1

# =============================================================== Street View match cameras
def cam(name, photo, eye_en, eye_y, heading, hfov, pitch=0.0, res=(1920, 800), note=""):
    ex, ez = en2xz(*eye_en); d = brg_xz(heading)
    cams.append({"name": name, "photo": photo, "eye_xz": [r2(ex), r2(ez)], "eye_y": eye_y, "heading_deg": heading, "hfov_deg": hfov, "pitch_deg": pitch,
                 "tgt_xz": [r2(ex + d[0] * 50), r2(ez + d[1] * 50)], "tgt_y": r2(eye_y + math.tan(math.radians(pitch)) * 50), "res": list(res), "note": note})
cam("sv01_st_peters", "sv01-st-peters-from-hill-road-junction.png", (418.0, 57.0), 2.5, 176.3, 117.0, 4.0,
    note="Mouth of Manuel Gonsalves Road, ~10 m N of the Hill Road junction, looking S across Hill Road. Heading puts the facade gable at "
         "photo x=+0.42 (half-width units); eave/base heights put the hall front ~25 m away; pitch from the tuk-tuk roofline")
ge, gn = xz2en(*gate_xz)
sp_c = spr.interpolate(spr.project(Point(gate_xz))) if spr is not None else Point(gate_xz)
dv_ = (sp_c.x - gate_xz[0], sp_c.y - gate_xz[1]); L_ = math.hypot(*dv_) or 1.0
sa_eye = xz2en(sp_c.x + dv_[0] / L_ * 1.5, sp_c.y + dv_[1] / L_ * 1.5)
ae = xz2en(*GA.o); h2 = (math.degrees(math.atan2(ae[0] - sa_eye[0], ae[1] - sa_eye[1])) + 3.7) % 360
cam("sv02_st_andrews_gate", "sv02-st-andrews-gate-st-pauls-rd.png", sa_eye, 2.5, round(h2, 1), 105.0, 2.0,
    note="27 St Paul's Rd: Street View car on the east lane of St Paul's Rd opposite the gate; arch centre at photo x=-0.05, "
         "posts span -0.21..+0.11 which puts the recessed arch ~12 m away; looking W through the arch to the facade, splayed lattice wall left")
cam("sv04_st_pauls_rd_south", "sv04-st-pauls-rd-to-hill-road.png", sa_eye, 2.5, 164.0, 105.0, 2.0,
    note="Same pano, looking SSE along St Paul's Rd toward Hill Road: road (bearing ~155) vanishes at photo x=-0.12; lattice wall + chain-link on the right")
cam("sv05_vaidya_ground", "sv05-vaidya-ground-looking-east.png", VD_EYE, 1.8, 185.9, 117.0, 5.0,
    note="One pano for sv05-07, eye solved from compass headings + entrance/tower bearings. sv05 looks S (compass 186) across the ground: "
         "entrance, kiosk and bins at left (bearing ~145), green-netted tower at 158, office blocks across Vaidya Marg at right; pitch from walker heights")
cam("sv06_vaidya_garden_edge", "sv06-vaidya-ground-garden-edge.png", VD_EYE, 1.8, 22.8, 117.0, -2.5,
    note="Same pano, compass 23 (NNE): shrub island ahead-left, brick path curving right along the shrub bed and railing, lamp pole at right")
cam("sv07_vaidya_fence_gate", "sv07-vaidya-ground-fence-gate.png", VD_EYE, 1.8, 107.8, 117.0, 8.5,
    note="Same pano, compass 108 (ESE): railing runs from left-near toward the entrance (red board x=+0.415, bins right of it)")

out = {"note": __doc__.split("\n\n")[1].strip(), "groups": groups, "trees": trees, "cameras": cams,
       "replace_buildings": replace_buildings, "drop_extras": drop_extras, "clear_walls": clear_walls, "clear_trees": clear_trees,
       "stats": {"groups": len(groups), "prims": sum(len(g["prims"]) for g in groups), "trees": len(trees), "traffic_signals": n_sig, "cameras": len(cams)}}
json.dump(out, open(os.path.join(HERE, "kits.json"), "w", encoding="utf-8"), ensure_ascii=False)
print(json.dumps(out["stats"]))
for g in groups: print(" ", g["name"], g["provenance"], len(g["prims"]))
for c_ in cams: print(" cam", c_["name"], c_["eye_xz"], c_["heading_deg"])
