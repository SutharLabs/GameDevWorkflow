"""Georeference north-up Google Maps screenshots (study only) against OSM roads and stitch them.
Ground frame = game metres east/north of ORIGIN (equirectangular, same constants as phase1_world.gd)."""
import cv2, numpy as np, json, os, sys, math, xml.etree.ElementTree as ET
EV = r"C:\Suresh\Software\Aamchi-Mumbai-Game\docs\workflows\evidence\hill-road"
SCR = EV + r"\reference\study-maps\google-screens"
OSM = EV + r"\osm\bandra-wide.osm"
O = (72.8260536, 19.0546940); E = 105220.0; N = 111320.0
WID = {"motorway":16,"trunk":14,"primary":13,"secondary":11,"tertiary":9,"residential":6,"unclassified":6,"living_street":5,"service":4,
       "primary_link":7,"secondary_link":7,"tertiary_link":6,"pedestrian":4,"footway":2,"path":2,"steps":2}
root = ET.parse(OSM).getroot()
nodes = {n.get("id"): ((float(n.get("lon"))-O[0])*E, (float(n.get("lat"))-O[1])*N) for n in root.iter("node")}
roads = []
for w in root.iter("way"):
    tg = {t.get("k"): t.get("v") for t in w.iter("tag")}
    if tg.get("highway") in WID and tg.get("highway") not in ("motorway","footway","path","steps") and tg.get("layer","0") in ("0",):
        pts = [nodes[r.get("ref")] for r in w.iter("nd") if r.get("ref") in nodes]
        if len(pts) > 1: roads.append((tg["highway"], pts))
EMIN, EMAX, NMIN, NMAX = -790, 1720, -790, 750
def raster(res):
    h, w = int((NMAX-NMIN)/res), int((EMAX-EMIN)/res)
    img = np.zeros((h, w), np.float32)
    for hw, pts in roads:
        p = np.array([[(e-EMIN)/res, (NMAX-n)/res] for e, n in pts], np.int32)
        cv2.polylines(img, [p], False, 1.0, max(1, int(round(WID[hw]/res))))
    img = cv2.GaussianBlur(img, (0, 0), max(1.0, 3.0/res))
    return img + np.random.default_rng(7).random(img.shape, np.float32)*0.02
def ui_mask(im):
    h, w = im.shape[:2]; m = np.ones((h, w), np.uint8)
    m[h-32:, :] = 0; m[h-140:, :170] = 0; m[h-150:, w-240:] = 0; m[:80, w-140:] = 0; m[330:430, :40] = 0
    return m
def road_mask(im):
    b, g, r = [im[..., i].astype(np.int16) for i in range(3)]
    spread = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)
    v = im.max(axis=2).astype(np.float32)
    std = np.sqrt(np.maximum(cv2.blur(v*v, (7, 7)) - cv2.blur(v, (7, 7))**2, 0))
    m = ((spread <= 12) & (v >= 110) & (v <= 190) & (std < 9)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) * ui_mask(im)
    return m.astype(np.float32)
def match(mask, res, scales, region=None):
    base = raster(res); best = (-1, None, None)
    for s in scales:
        f = s/res; t = cv2.resize(mask, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
        t = cv2.GaussianBlur(t, (0, 0), max(1.0, 3.0/res))
        img = base; ox = oy = 0
        if region:
            x0, y0, x1, y1 = [int(v) for v in region(res)]; x0, y0 = max(0, x0), max(0, y0); img = base[y0:y1, x0:x1]; ox, oy = x0, y0
        if t.shape[0] >= img.shape[0] or t.shape[1] >= img.shape[1]: continue
        r = cv2.matchTemplate(img, t, cv2.TM_CCOEFF_NORMED); r = np.nan_to_num(r, nan=-1, posinf=-1, neginf=-1); r[r > 0.99] = -1; _, mv, _, ml = cv2.minMaxLoc(r)
        if mv > best[0]: best = (mv, s, (EMIN + (ml[0]+ox)*res, NMAX - (ml[1]+oy)*res))
    return best
results = {}
files = sorted(f for f in os.listdir(SCR) if f.startswith("g") and f.endswith(".png"))
for f in files:
    im = cv2.imread(os.path.join(SCR, f)); mask = road_mask(im)
    sc, s, (e0, n0) = match(mask, 2.0, np.geomspace(0.3, 1.2, 48))
    h, w = mask.shape
    reg = lambda res: ((e0-EMIN-40)/res, (NMAX-n0-40)/res, (e0-EMIN+w*s*1.1+40)/res, (NMAX-n0+h*s*1.1+40)/res)
    sc2, s2, (e2, n2) = match(mask, 0.5, np.linspace(s*0.95, s*1.05, 21), reg)
    results[f] = {"score_coarse": round(float(sc), 3), "score": round(float(sc2), 3), "m_per_px": round(float(s2), 4),
                  "top_left_en": [round(e2, 2), round(n2, 2)], "size_px": [w, h]}
    print(f, results[f], flush=True)
json.dump(results, open(EV + r"\map\georef.json", "w"), indent=2)

