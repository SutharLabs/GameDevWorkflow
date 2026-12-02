"""Licence-clean detailed top-down map of Ranwar / Bandra West from OSM only (ODbL). North-up, ground metres."""
import xml.etree.ElementTree as ET, math, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.patheffects as pe
from matplotlib.patches import Polygon
EV = r"C:\Suresh\Software\Aamchi-Mumbai-Game\docs\workflows\evidence\hill-road"
O = (72.8260536, 19.0546940); E = 105220.0; N = 111320.0
root = ET.parse(EV + r"\osm\bandra-wide.osm").getroot()
nodes = {}; ntags = {}
for n in root.iter("node"):
    nodes[n.get("id")] = ((float(n.get("lon"))-O[0])*E, (float(n.get("lat"))-O[1])*N)
    t = {g.get("k"): g.get("v") for g in n.iter("tag")}
    if t: ntags[n.get("id")] = t
ways = []
for w in root.iter("way"):
    t = {g.get("k"): g.get("v") for g in w.iter("tag")}
    pts = [nodes[r.get("ref")] for r in w.iter("nd") if r.get("ref") in nodes]
    if len(pts) > 1: ways.append((w.get("id"), t, pts))
FOOT = ("footway", "path", "steps", "pedestrian", "cycleway", "track", "corridor")
DEF = {"primary": 13, "secondary": 11, "tertiary": 9, "residential": 6.5, "unclassified": 6.5, "living_street": 5, "service": 4,
       "primary_link": 7, "secondary_link": 7, "tertiary_link": 6, "pedestrian": 4, "footway": 2, "path": 1.6, "steps": 2,
       "cycleway": 2, "track": 3, "corridor": 2}
COL = {"primary": "#e8a74e", "secondary": "#f2cf6b", "tertiary": "#fbf3c0", "residential": "#ffffff", "unclassified": "#ffffff",
       "living_street": "#ededed", "service": "#ffffff", "primary_link": "#e8a74e", "secondary_link": "#f2cf6b", "tertiary_link": "#fbf3c0"}
def width(hw, t):
    try:
        if "width" in t: return float(t["width"].split()[0].replace(",", "."))
    except ValueError: pass
    if hw not in FOOT and "lanes" in t:
        try: return 3.5*int(t["lanes"].split(";")[0]) + (0.5 if t.get("oneway") == "yes" else 1.0)
        except ValueError: pass
    if hw not in FOOT and t.get("oneway") == "yes" and hw in ("primary", "secondary"): return 7.5
    return DEF.get(hw, 0)
GAME = [[(72.8260536,19.0546940),(72.8278068,19.0547279),(72.8283741,19.0547747),(72.8294289,19.0549497),(72.8300536,19.0550739),(72.8308263,19.0552115)],
        [(72.8308263,19.0552115),(72.8307538,19.0546559),(72.8306910,19.0541219),(72.8306934,19.0539441),(72.8307258,19.0537922)],
        [(72.8307258,19.0537922),(72.8302674,19.0537625),(72.8297316,19.0537443),(72.8293725,19.0538226),(72.8286970,19.0540686),(72.8284513,19.0541089)],
        [(72.8284513,19.0541089),(72.8275960,19.0541387),(72.8273395,19.0541344),(72.8269875,19.0541631),(72.8266270,19.0542347),(72.8264071,19.0543412),(72.8260753,19.0546043),(72.8260536,19.0546940)]]
def render(ext, res, out, title, game=True, label_min=70):
    e0, e1, n0, n1 = ext; Wp, Hp = (e1-e0)/res, (n1-n0)/res; dpi = 100
    fig = plt.figure(figsize=(Wp/dpi, Hp/dpi), dpi=dpi); ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(e0, e1); ax.set_ylim(n0, n1); ax.set_aspect("equal"); ax.axis("off"); fig.patch.set_facecolor("#efebe3")
    pt = 72/dpi/res   # points per metre
    halo = [pe.withStroke(linewidth=3, foreground="white")]
    cnt = {}
    def poly(pts, **k): ax.add_patch(Polygon(pts, closed=True, **k))
    for _, t, p in ways:   # areas
        if p[0] != p[-1]: 
            if t.get("natural") == "coastline": ax.plot(*zip(*p), color="#7fb2d9", lw=3, zorder=1.5)
            continue
        lu, le, na, am = t.get("landuse"), t.get("leisure"), t.get("natural"), t.get("amenity")
        if le in ("park", "garden") or lu in ("grass", "village_green", "recreation_ground") or na in ("wood", "scrub", "grassland"): poly(p, fc="#c6dfae", ec="none", zorder=1)
        elif le in ("pitch", "playground", "sports_centre", "stadium", "track"): poly(p, fc="#aad9b6", ec="#78b98a", lw=0.6, zorder=1.2)
        elif na in ("water", "beach", "sand") or t.get("water"): poly(p, fc="#aacfee" if na != "beach" and na != "sand" else "#f0e2b6", ec="none", zorder=1)
        elif am in ("school", "college", "university", "hospital", "place_of_worship") or lu in ("religious", "education") : poly(p, fc="#eadfcf", ec="#d2c3ac", lw=0.5, zorder=0.9)
        elif lu in ("residential", "commercial", "retail"): poly(p, fc="#e6e1d8", ec="none", zorder=0.8)
        elif am == "parking": poly(p, fc="#e4e4e4", ec="#c8c8c8", lw=0.4, zorder=1.1)
    for _, t, p in ways:   # buildings
        if "building" in t and p[0] == p[-1]:
            try: lv = float(t.get("building:levels", "0").split(";")[0])
            except ValueError: lv = 0
            if not lv and "height" in t:
                try: lv = float(t["height"].split()[0])/3.2
                except ValueError: pass
            shade = "#d8cfc2" if lv == 0 else ("#c9bba8" if lv <= 4 else ("#b19e86" if lv <= 10 else "#8f7a62"))
            poly(p, fc=shade, ec="#8b7f70", lw=0.5, zorder=2); cnt["building"] = cnt.get("building", 0)+1
    roads = [(t, p, t["highway"]) for _, t, p in ways if t.get("highway") in DEF and t.get("area") != "yes"]
    for pas in (0, 1):     # casing then fill
        for t, p, hw in roads:
            w = width(hw, t); x, y = zip(*p); z = 3 + (0.1 if t.get("layer", "0") not in ("0", "-1") else 0)
            if hw in FOOT:
                if pas == 1:
                    if hw == "steps": ax.plot(x, y, color="#c0563f", lw=max(1.2, w*pt), ls=(0, (0.6, 0.6)), zorder=z+0.3, solid_capstyle="butt")
                    else: ax.plot(x, y, color="#d06a55", lw=1.0, ls=(0, (3, 2)), zorder=z+0.3)
                    cnt[hw] = cnt.get(hw, 0)+1
                continue
            if pas == 0: ax.plot(x, y, color="#9c958a", lw=w*pt+1.6, solid_capstyle="round", solid_joinstyle="round", zorder=z)
            else:
                ax.plot(x, y, color=COL.get(hw, "#ffffff"), lw=w*pt, solid_capstyle="round", solid_joinstyle="round", zorder=z+0.1); cnt[hw] = cnt.get(hw, 0)+1
                if t.get("oneway") == "yes" and len(p) > 1:
                    i = len(p)//2 - 1 if len(p) > 2 else 0; (a, b), (c, d) = p[i], p[i+1]; L = math.hypot(c-a, d-b)
                    if L > 12: ax.annotate("", xy=(a+(c-a)*0.6, b+(d-b)*0.6), xytext=(a+(c-a)*0.4, b+(d-b)*0.4), arrowprops=dict(arrowstyle="-|>", color="#6d7fa8", lw=1), zorder=z+0.2)
    # labels along roads (one per name per 180 m)
    placed = {}
    for t, p, hw in sorted(roads, key=lambda r: -len(r[1])):
        nm = t.get("name") or t.get("name:en")
        if not nm or hw in FOOT: continue
        L = sum(math.hypot(p[i+1][0]-p[i][0], p[i+1][1]-p[i][1]) for i in range(len(p)-1))
        if L < label_min: continue
        best = max(range(len(p)-1), key=lambda i: math.hypot(p[i+1][0]-p[i][0], p[i+1][1]-p[i][1]))
        (a, b), (c, d) = p[best], p[best+1]; mx, my = (a+c)/2, (b+d)/2
        if not (e0 < mx < e1 and n0 < my < n1): continue
        if any(math.hypot(mx-u, my-v) < 180 for u, v in placed.get(nm, [])): continue
        ang = math.degrees(math.atan2(d-b, c-a)); ang = ang-180 if ang > 90 else (ang+180 if ang < -90 else ang)
        ax.text(mx, my, nm, rotation=ang, rotation_mode="anchor", ha="center", va="center", fontsize=max(6, min(10, 2.2/res*1.6)),
                color="#3a3530", zorder=9, path_effects=halo); placed.setdefault(nm, []).append((mx, my))
    # POIs
    KEEP = {"hospital", "place_of_worship", "school", "college", "university", "police", "fire_station", "bus_station", "post_office", "library", "theatre", "cinema", "marketplace"}
    pois = [(nodes[i], t) for i, t in ntags.items() if "name" in t and (t.get("amenity") in KEEP or "tourism" in t or t.get("leisure") in ("park", "sports_centre", "stadium") or t.get("historic"))]
    for _, t, p in ways:
        if "name" in t and p[0] == p[-1] and (t.get("amenity") in KEEP or "tourism" in t or t.get("leisure") in ("park", "sports_centre", "stadium", "pitch") or t.get("historic")):
            pois.append(((sum(q[0] for q in p[:-1])/(len(p)-1), sum(q[1] for q in p[:-1])/(len(p)-1)), t))
    for (x, y), t in pois:
        if not (e0 < x < e1 and n0 < y < n1): continue
        c = {"hospital": "#d0342c", "place_of_worship": "#6b4ca0", "school": "#a0702c", "college": "#a0702c"}.get(t.get("amenity"), "#2c7a5a")
        ax.plot(x, y, "o", ms=6, mfc=c, mec="white", mew=1.2, zorder=10)
        ax.text(x+4*res*2, y+4*res*2, t["name"], fontsize=7.5, color=c, weight="bold", zorder=10, path_effects=halo)
    for i, t in ntags.items():
        if t.get("highway") == "bus_stop":
            x, y = nodes[i]
            if e0 < x < e1 and n0 < y < n1: ax.plot(x, y, "s", ms=4, mfc="#1f5fa8", mec="white", mew=0.8, zorder=10)
    if game:
        for g, w in zip(GAME, [14, 10, 8, 8]):
            ax.plot([(lo-O[0])*E for lo, la in g], [(la-O[1])*N for lo, la in g], color="#00b5d8", lw=2.2, alpha=0.9, zorder=11)
        a_, b_ = 0.11401, 0.99347
        cs = [(90+dx, -245+dz) for dx, dz in ((-210, -350), (210, -350), (210, 350), (-210, 350), (-210, -350))]
        ax.plot([a_*x - b_*z for x, z in cs], [-b_*x - a_*z for x, z in cs], color="#ff8c1a", lw=1.6, ls="--", zorder=11)
    # scale bar, north, legend, attribution
    sb = 100 if (e1-e0) > 500 else 50
    bx, by = e0 + 20*res*2, n0 + 40*res*2
    ax.plot([bx, bx+sb], [by, by], color="black", lw=4, solid_capstyle="butt", zorder=12); ax.text(bx, by+8*res*2, f"{sb} m", fontsize=9, zorder=12, path_effects=halo)
    ax.annotate("N", xy=(e1-25*res*2, n1-20*res*2), xytext=(e1-25*res*2, n1-80*res*2), ha="center", fontsize=12, weight="bold",
                arrowprops=dict(arrowstyle="-|>", lw=2, color="black"), zorder=12)
    leg = "Roads drawn at mapped/estimated widths (width tag > lanes x 3.5 m > class default) - arrows: one-way - red dashes: footways - red ticks: steps - blue squares: bus stops"
    if game: leg += "\ncyan: current game roads (phase1_world.gd ROAD_SOURCE) - orange dashed: game ground box"
    ax.text(e0+10*res*2, n0+12*res*2, leg + "\nMap data (c) OpenStreetMap contributors, ODbL 1.0 - openstreetmap.org/copyright", fontsize=7.5, zorder=12, path_effects=halo, va="bottom")
    ax.text(e0+10*res*2, n1-12*res*2, title, fontsize=13, weight="bold", va="top", zorder=12, path_effects=halo)
    fig.savefig(out, dpi=dpi); plt.close(fig); print(out, cnt)
render((-650, 900, -520, 200), 0.5, EV + r"\map\bandra-ranwar-osm-detailed.png", "Bandra West - Ranwar / Hill Road / Waroda / Chapel Rd / KC Marg  (north-up, 0.5 m/px)")
render((-120, 420, -300, 110), 0.2, EV + r"\map\ranwar-core-osm-detailed.png", "Ranwar core - game zone (north-up, 0.2 m/px)", label_min=30)
