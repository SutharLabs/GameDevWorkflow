import sys, math, json, numpy as np, cv2
sys.argv = [sys.argv[0]]
src = open(r"C:\Suresh\Software\Aamchi-Mumbai-Game\docs\workflows\evidence\hill-road\map\compare_reference.py", encoding="utf-8-sig").read()
exec(src.split("report = {")[0])
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP
OUT = EV + r"\map"
# proposed widths (carriageway, m). OSM has no width tags here; values are class defaults checked against
# building face-to-face corridors measured in compare.json (see CORRECTIONS.md).
W = {"secondary": 6.5, "tertiary": 6.0, "residential": 5.0, "living_street": 4.0, "unclassified": 5.0, "service": 3.5, "footway": 1.8, "steps": 1.5, "path": 1.5, "pedestrian": 3.0}
OVR = {"31152970": 6.0, "431825049": 6.0, "31152959": 7.0}   # Waroda E/W, St Peter's Road
dpoly = np.array(district, np.float32); grow = 25.0
def inside(p): return cv2.pointPolygonTest(dpoly, (float(p[0]), float(p[1])), True) >= -grow
modeled = dict(zip(ROAD_WAY, ROAD_NAMES)); modeled["31217220"] = "Nagrana gully"
HILL = {"1053511374", "31152564", "552505788", "552505789"}
feats = []
for k, w in sn_ways.items():
    hw = w["tags"].get("highway")
    if hw not in W or len(w["pts"]) < 2 or not any(inside(p) for p in w["pts"]): continue
    t = w["tags"]; nm = t.get("name", "")
    if k in modeled: status = "modelled-correct-geometry"
    elif k in HILL: status = "add-second-carriageway"
    elif hw in ("footway", "steps", "path", "pedestrian"): status = "add-footpath"
    elif nm: status = "add-named-street"
    else: status = "add-minor-street"
    lanes = t.get("lanes"); width = float(t["width"]) if t.get("width", "").replace(".", "").isdigit() else (float(lanes)*3.25 if lanes and lanes.isdigit() else OVR.get(k, W[hw]))
    if k in HILL: width = 6.5
    feats.append({"osm_way": int(k), "name": nm, "highway": hw, "oneway": t.get("oneway", "no"), "surface": t.get("surface"), "status": status,
                  "proposed_width_m": width, "width_source": "osm width tag" if "width" in t else ("osm lanes x 3.25" if lanes and lanes.isdigit() else "class default (verify by survey)"),
                  "game_width_m": ROAD_W[ROAD_WAY.index(k)] if k in ROAD_WAY else None,
                  "xz": [[round(v, 2) for v in en2xz(*p)] for p in w["pts"]], "lonlat": [[round(O[0]+p[0]/E, 7), round(O[1]+p[1]/N, 7)] for p in w["pts"]]})
cnt = {}
for f in feats: cnt[f["status"]] = cnt.get(f["status"], 0) + 1
net = {"schema": "amg-street-network/1", "source": "OpenStreetMap snapshot bandra-ranwar-modern-osm-2026-11-20 (ODbL; (c) OpenStreetMap contributors)",
       "projection": "phase1_world.gd ORIGIN (72.8260536, 19.0546940); engine XZ metres", "district_extent_xz": "Rect2(-108,-584,394,678) + 25 m margin",
       "imagery_note": "Google screenshots were used only to check alignment; no geometry here comes from them.",
       "status_counts": cnt, "ways": feats}
json.dump(net, open(OUT + r"\street-network.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(cnt, len(feats))
# preview (north-up e/n metres)
col = {"modelled-correct-geometry": "#1f9bd1", "add-second-carriageway": "#e8443a", "add-named-street": "#f29a1d", "add-minor-street": "#b9a37c", "add-footpath": "#3bb54a"}
fig, ax = plt.subplots(figsize=(13, 16), dpi=110); ax.set_facecolor("#f4f1ea")
for k, w in sn_ways.items():
    if "building" in w["tags"] and len(w["pts"]) > 3 and any(inside(p) for p in w["pts"]): ax.add_patch(MP(w["pts"], closed=True, fc="#d9d3c7", ec="#a89f90", lw=0.4, zorder=1))
ax.add_patch(MP(district, closed=True, fill=False, ec="#555", ls="--", lw=1.2, zorder=2))
for f in sorted(feats, key=lambda f: f["status"] == "modelled-correct-geometry"):
    p = np.array([[e, n] for e, n in [xz2en(*q) for q in f["xz"]]]); lw = f["proposed_width_m"] * 72 / 110 / 1.0 * (13*110/ (ax.get_xlim()[1]-ax.get_xlim()[0]) if False else 1)
    ax.plot(p[:, 0], p[:, 1], color=col[f["status"]], lw=max(0.8, f["proposed_width_m"]*0.62), solid_capstyle="round", zorder=4 if f["status"] != "add-footpath" else 3, alpha=0.9)
for nm, pl in zip(ROAD_NAMES, game_roads):
    p = np.array(pl); ax.plot(p[:, 0], p[:, 1], color="k", lw=0.8, ls=":", zorder=6)
cl = json.load(open(ROOT + r"\assets\maps\reference\bandra-ranwar-modern-osm-2026-11-20\candidate-layout.json", encoding="utf-8-sig"))
for k, (e, n) in {a["id"]: ll2en(a["lon"], a["lat"]) for a in cl["anchors"]}.items(): ax.plot(e, n, "o", color="gold", mec="k", zorder=7); ax.text(e+4, n+4, k, fontsize=11, weight="bold", zorder=7)
seen = set()
for f in feats:
    if f["name"] and f["name"] not in seen and f["highway"] not in ("footway", "steps"):
        seen.add(f["name"]); p = [xz2en(*q) for q in f["xz"]]; m = p[len(p)//2]; ax.text(m[0], m[1], f["name"], fontsize=8, ha="center", zorder=8, clip_on=True, bbox=dict(fc="white", ec="none", alpha=0.7, pad=1))
d = np.array(district); ax.set_xlim(d[:, 0].min()-40, d[:, 0].max()+40); ax.set_ylim(d[:, 1].min()-40, d[:, 1].max()+40); ax.set_aspect("equal")
from matplotlib.lines import Line2D
ax.legend([Line2D([], [], color=c, lw=4) for c in col.values()] + [Line2D([], [], color="k", ls=":")], [s.replace("-", " ") for s in col] + ["current game polyline"], loc="lower left", fontsize=9)
ax.set_title("Ranwar street network rebuilt from OSM (proposal, engine scale) — line weight ~ proposed width", fontsize=12)
ax.text(0.99, 0.005, "Data (c) OpenStreetMap contributors, ODbL. Metres east/north of game ORIGIN.", transform=ax.transAxes, ha="right", fontsize=8)
fig.savefig(OUT + r"\street-network-preview.png", bbox_inches="tight", pad_inches=0.15); print("ok")


