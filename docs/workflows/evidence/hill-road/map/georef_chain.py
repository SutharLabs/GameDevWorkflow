"""Chain g1/g2 to the road-matched screenshots with SIFT (scale+translation only), then stitch a north-up mosaic."""
import cv2, numpy as np, json, os
EV = r"C:\Suresh\Software\Aamchi-Mumbai-Game\docs\workflows\evidence\hill-road"
SCR = EV + r"\reference\study-maps\google-screens"
R = json.load(open(EV + r"\map\georef.json"))
for k in ("g1-overview.png", "g2-bj-road.png"): R[k] = {kk: R[k][kk] for kk in ("size_px",)} | {"m_per_px": 1, "top_left_en": [0, 0]}
GOOD = ["g3-st-roque.png", "g4-hill-road-waroda.png", "g5-bazar-boran.png", "g6-kc-marg.png"]
def ui_mask(im):
    h, w = im.shape[:2]; m = np.full((h, w), 255, np.uint8)
    m[h-32:, :] = 0; m[h-140:, :170] = 0; m[h-150:, w-240:] = 0; m[:80, w-140:] = 0; m[300:460, :45] = 0
    return m
sift = cv2.SIFT_create(6000); feats = {}
for f in R:
    im = cv2.imread(os.path.join(SCR, f)); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    feats[f] = sift.detectAndCompute(g, ui_mask(im))
def to_ground(f, p):
    s = R[f]["m_per_px"]; e0, n0 = R[f]["top_left_en"]
    return np.stack([e0 + p[:, 0]*s, n0 - p[:, 1]*s], 1)
bf = cv2.BFMatcher()
def fit(src, refs):
    """least-squares e = e0 + s*x, n = n0 - s*y over RANSAC inliers pooled across refs"""
    P, G, used = [], [], []
    for r in refs:
        k1, d1 = feats[src]; k2, d2 = feats[r]
        ms = [m for m, n in bf.knnMatch(d1, d2, k=2) if m.distance < 0.75*n.distance]
        if len(ms) < 8: continue
        a = np.float32([k1[m.queryIdx].pt for m in ms]); b = np.float32([k2[m.trainIdx].pt for m in ms])
        M, inl = cv2.estimateAffinePartial2D(a, b, method=cv2.RANSAC, ransacReprojThreshold=4.0)
        inl = inl.ravel().astype(bool); rot = np.degrees(np.arctan2(M[1, 0], M[0, 0]))
        print(f"  {src}->{r}: {len(ms)} matches, {inl.sum()} inliers, rot {rot:.2f} deg, scale {np.hypot(M[0,0],M[1,0]):.4f}")
        if inl.sum() >= 40 and inl.sum() >= 0.3*len(ms): used.append(r); P.append(a[inl]); G.append(to_ground(r, b[inl]))
    P, G = np.concatenate(P), np.concatenate(G)
    A = np.zeros((2*len(P), 3)); y = np.zeros(2*len(P))
    A[0::2, 0] = P[:, 0]; A[0::2, 1] = 1; y[0::2] = G[:, 0]
    A[1::2, 0] = -P[:, 1]; A[1::2, 2] = 1; y[1::2] = G[:, 1]
    sol, *_ = np.linalg.lstsq(A, y, rcond=None); res = A @ sol - y
    rms = float(np.sqrt(np.mean(res**2)))
    return {"m_per_px": round(float(sol[0]), 4), "top_left_en": [round(float(sol[1]), 2), round(float(sol[2]), 2)],
            "size_px": R[src]["size_px"], "method": "SIFT chain to " + ",".join(used), "inliers": int(len(P)), "rms_m": round(rms, 2)}
for f in GOOD: R[f]["method"] = "road-mask template match vs OSM"
R["g1-overview.png"] = fit("g1-overview.png", GOOD); print("g1", R["g1-overview.png"])
R["g2-bj-road.png"] = fit("g2-bj-road.png", ["g1-overview.png"] + GOOD); print("g2", R["g2-bj-road.png"])
json.dump(R, open(EV + r"\map\georef.json", "w"), indent=2)

