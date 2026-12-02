"""Stitch the georeferenced screenshots (STUDY ONLY, Google imagery) into a north-up mosaic + OSM/game overlay."""
import cv2, numpy as np, json, os, xml.etree.ElementTree as ET
EV = r"C:\Suresh\Software\Aamchi-Mumbai-Game\docs\workflows\evidence\hill-road"
SCR = EV + r"\reference\study-maps\google-screens"; OUT = EV + r"\reference\study-maps"
R = json.load(open(EV + r"\map\georef.json"))
O = (72.8260536, 19.0546940); E = 105220.0; N = 111320.0
RES = 0.5; EMIN, EMAX, NMIN, NMAX = -600, 850, -470, 150
W, H = int((EMAX-EMIN)/RES), int((NMAX-NMIN)/RES)
def ui_mask(h, w):
    m = np.ones((h, w), np.uint8)
    m[h-32:, :] = 0; m[h-140:, :170] = 0; m[h-150:, w-240:] = 0; m[:80, w-140:] = 0; m[300:460, :45] = 0
    m[:3, :] = 0; m[-3:, :] = 0; m[:, :3] = 0; m[:, -3:] = 0
    return m
acc = np.zeros((H, W, 3), np.float32); cov = np.zeros((H, W), np.float32)
order = ["g1-overview.png", "g5-bazar-boran.png", "g6-kc-marg.png", "g2-bj-road.png", "g3-st-roque.png", "g4-hill-road-waroda.png"]
for f in order:
    r = R[f]; im = cv2.imread(os.path.join(SCR, f)).astype(np.float32); h, w = im.shape[:2]
    s = r["m_per_px"]; e0, n0 = r["top_left_en"]
    # canvas px = ((e-EMIN)/RES, (NMAX-n)/RES); e = e0 + s*x ; n = n0 - s*y
    M = np.float32([[s/RES, 0, (e0-EMIN)/RES], [0, s/RES, (NMAX-n0)/RES]])
    dist = cv2.distanceTransform(ui_mask(h, w), cv2.DIST_L2, 5)
    a = np.clip(dist/40.0, 0, 1)
    wi = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC)
    wa = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR)
    acc = acc*(1-wa[..., None]) + wi*wa[..., None]; cov = np.maximum(cov, wa)
bg = np.full((H, W, 3), 40, np.float32)
mos = (acc + bg*(1-cov[..., None])).clip(0, 255).astype(np.uint8)
def put(img, txt, org, sc=0.55, col=(255, 255, 255)):
    cv2.putText(img, txt, org, cv2.FONT_HERSHEY_SIMPLEX, sc, (0, 0, 0), 3, cv2.LINE_AA)
    cv2.putText(img, txt, org, cv2.FONT_HERSHEY_SIMPLEX, sc, col, 1, cv2.LINE_AA)
foot = "STUDY ONLY - Google Maps imagery (Airbus, Maxar), stitched for private comparison. Do not ship, trace or redistribute."
m1 = mos.copy(); put(m1, foot, (10, H-12), 0.5, (80, 220, 255))
cv2.imwrite(OUT + r"\google-mosaic.jpg", m1, [cv2.IMWRITE_JPEG_QUALITY, 90])
# overlay
root = ET.parse(EV + r"\osm\bandra-wide.osm").getroot()
nodes = {n.get("id"): ((float(n.get("lon"))-O[0])*E, (float(n.get("lat"))-O[1])*N) for n in root.iter("node")}
px = lambda e, n: (int(round((e-EMIN)/RES)), int(round((NMAX-n)/RES)))
ov = mos.copy(); named = {}
for w in root.iter("way"):
    tg = {t.get("k"): t.get("v") for t in w.iter("tag")}
    hw = tg.get("highway")
    if not hw or hw in ("motorway",): continue
    pts = [nodes[r.get("ref")] for r in w.iter("nd") if r.get("ref") in nodes]
    p = np.array([px(*q) for q in pts], np.int32)
    foot_like = hw in ("footway", "path", "steps", "pedestrian", "cycleway")
    cv2.polylines(ov, [p], False, (120, 255, 120) if foot_like else (255, 0, 255), 1 if foot_like else 2, cv2.LINE_AA)
    nm = tg.get("name")
    if nm and not foot_like:
        L = sum(np.hypot(*(np.array(pts[i+1])-pts[i])) for i in range(len(pts)-1))
        if L > named.get(nm, (0,))[0]: named[nm] = (L, p[len(p)//2])
for nm, (L, c) in named.items():
    if L > 60: put(ov, nm, (int(c[0])+4, int(c[1])-4), 0.42, (255, 200, 255))
game = [[(72.8260536,19.0546940),(72.8278068,19.0547279),(72.8283741,19.0547747),(72.8294289,19.0549497),(72.8300536,19.0550739),(72.8308263,19.0552115)],
        [(72.8308263,19.0552115),(72.8307538,19.0546559),(72.8306910,19.0541219),(72.8306934,19.0539441),(72.8307258,19.0537922)],
        [(72.8307258,19.0537922),(72.8302674,19.0537625),(72.8297316,19.0537443),(72.8293725,19.0538226),(72.8286970,19.0540686),(72.8284513,19.0541089)],
        [(72.8284513,19.0541089),(72.8275960,19.0541387),(72.8273395,19.0541344),(72.8269875,19.0541631),(72.8266270,19.0542347),(72.8264071,19.0543412),(72.8260753,19.0546043),(72.8260536,19.0546940)]]
for g, wd in zip(game, [14, 10, 8, 8]):
    p = np.array([px((lo-O[0])*E, (la-O[1])*N) for lo, la in g], np.int32)
    cv2.polylines(ov, [p], False, (255, 255, 0), 3, cv2.LINE_AA)
# game ground box (engine XZ centre (90,-245) size 420x700) -> EN corners
a, b = 0.11401, 0.99347
cs = [(90+dx, -245+dz) for dx, dz in ((-210, -350), (210, -350), (210, 350), (-210, 350))]
p = np.array([px(a*x - b*z, -b*x - a*z) for x, z in cs], np.int32)
cv2.polylines(ov, [p], True, (0, 200, 255), 2, cv2.LINE_AA)
# scale bar + north arrow
cv2.rectangle(ov, (20, 20), (20+int(100/RES), 28), (255, 255, 255), -1); put(ov, "100 m", (20, 50))
cv2.arrowedLine(ov, (W-40, 80), (W-40, 25), (255, 255, 255), 3, tipLength=0.3); put(ov, "N", (W-48, 100))
put(ov, "magenta = OSM roads (names)  green = OSM footways/steps  cyan = current game roads  orange = game ground box", (10, H-34), 0.5, (255, 255, 255))
put(ov, foot + "  OSM: (c) OpenStreetMap contributors, ODbL 1.0", (10, H-12), 0.45, (80, 220, 255))
cv2.imwrite(OUT + r"\google-mosaic-osm-overlay.jpg", ov, [cv2.IMWRITE_JPEG_QUALITY, 90])
print(W, H, "named roads labelled:", sum(1 for v in named.values() if v[0] > 60))

