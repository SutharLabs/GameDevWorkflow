import sys, math, json, numpy as np, cv2
sys.argv = [sys.argv[0]]
src = open(r"C:\Suresh\Software\Aamchi-Mumbai-Game\docs\workflows\evidence\hill-road\map\compare_reference.py", encoding="utf-8-sig").read()
exec(src.split("report = {")[0])
OUT = EV + r"\map\compare"; RES = 0.5
d = np.array(district); e0, e1 = d[:, 0].min(), d[:, 0].max(); n0, n1 = max(d[:, 1].min(), -470), min(d[:, 1].max(), 150)
img, cov = imagery(e0, e1, n0, n1, RES); m = road_mask(img)
Pp = lambda e, n: (int((e-e0)/RES), int((n1-n)/RES))
osm = np.zeros(m.shape, np.uint8)
for k, w in sn_ways.items():
    if w["tags"].get("highway") and len(w["pts"]) > 1: cv2.polylines(osm, [np.array([Pp(*p) for p in w["pts"]], np.int32)], False, 1, int(16/RES))
for k, w in sn_ways.items():   # also ignore building roofs that happen to be grey
    if "building" in w["tags"] and len(w["pts"]) > 3: cv2.fillPoly(osm, [np.array([Pp(*p) for p in w["pts"]], np.int32)], 1)
dmask = np.zeros(m.shape, np.uint8); cv2.fillPoly(dmask, [np.array([Pp(*p) for p in district], np.int32)], 1)
cand = (m & (1-osm) & dmask & (cov > 0.6)).astype(np.uint8)
cand = cv2.morphologyEx(cand, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
n, lab, st, cen = cv2.connectedComponentsWithStats(cand)
items = []; vis = img.copy()
for i in range(1, n):
    x, y, w, h, a = st[i]
    if a*RES*RES < 40: continue
    ys, xs = np.where(lab == i); pts = np.stack([xs, ys], 1).astype(np.float32)
    (cx, cy), (rw, rh), ang = cv2.minAreaRect(pts); L, W = max(rw, rh)*RES, min(rw, rh)*RES
    if L < 20 or W > 12 or L/W < 3: continue
    e, nn = e0 + cx*RES, n1 - cy*RES; lo, la = O[0] + e/E, O[1] + nn/N
    items.append({"id": "S%02d" % (len(items)+1), "centre_en_m": [round(e, 1), round(nn, 1)], "centre_lonlat": [round(lo, 7), round(la, 7)], "engine_xz": [round(v, 1) for v in en2xz(e, nn)],
                  "length_m": round(L, 1), "apparent_width_m": round(W, 1)})
    vis[lab == i] = (0, 0, 255); cv2.putText(vis, items[-1]["id"], (int(cx)+6, int(cy)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2, cv2.LINE_AA)
for k, w in sn_ways.items():
    if w["tags"].get("highway") and len(w["pts"]) > 1: cv2.polylines(vis, [np.array([Pp(*p) for p in w["pts"]], np.int32)], False, (255, 0, 255), 1, cv2.LINE_AA)
cv2.putText(vis, "red = grey road-overlay pixels in the imagery >8 m from any OSM way (candidates for FIELD SURVEY only; never traced). STUDY ONLY imagery.", (8, vis.shape[0]-10), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (80, 220, 255), 1, cv2.LINE_AA)
cv2.imwrite(OUT + r"\survey-candidates.jpg", vis, [cv2.IMWRITE_JPEG_QUALITY, 88])
rep = json.load(open(OUT + r"\compare.json", encoding="utf-8")); rep["imagery_only_lane_candidates"] = items
json.dump(rep, open(OUT + r"\compare.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print(len(items)); [print(i) for i in items]
