"""QA comparison panels for the layer pass (study photos are study-only; panels are evidence, never textures).
uv run --no-project --with pillow --with numpy python -X utf8 panels.py   -> review/panel-*.jpg, review/topdown.json"""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.abspath(__file__)); LAY = os.path.dirname(R); MAP = os.path.dirname(LAY); HR = os.path.dirname(MAP)
OUT = os.path.join(LAY, "out"); REF = os.path.join(HR, "reference", "street-view")
K = json.load(open(os.path.join(MAP, "kits.json"), encoding="utf-8")); S = json.load(open(os.path.join(MAP, "scene.json"), encoding="utf-8"))
CAM = json.load(open(os.path.join(MAP, "cameras.json")))["top_down"]
try: F = ImageFont.truetype("arial.ttf", 20); FB = ImageFont.truetype("arialbd.ttf", 26)
except OSError: F = FB = ImageFont.load_default()
def fit(im, W):
    im = im.convert("RGB"); return im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
def label(im, text, col=(255, 255, 0)):
    d = ImageDraw.Draw(im); d.rectangle([0, 0, im.width, 30], fill=(0, 0, 0)); d.text((8, 4), text, fill=col, font=F); return im
def grid(im, n=8):
    d = ImageDraw.Draw(im)
    for k in range(1, n): d.line([(k * im.width // n, 30), (k * im.width // n, im.height)], fill=(255, 0, 255), width=1)
    return im
def stack(ims, gap=6):
    W = max(i.width for i in ims); H = sum(i.height for i in ims) + gap * (len(ims) - 1)
    out = Image.new("RGB", (W, H), (255, 0, 255)); y = 0
    for i in ims: out.paste(i, (0, y)); y += i.height + gap
    return out
def tile(ims, cols, W):
    cw = (W - 6 * (cols - 1)) // cols; ims = [fit(i, cw) if i else None for i in ims]
    rh = max(i.height for i in ims if i); rows = math.ceil(len(ims) / cols)
    out = Image.new("RGB", (W, rows * rh + 6 * (rows - 1)), (30, 30, 30))
    for k, i in enumerate(ims):
        if i: out.paste(i, ((k % cols) * (cw + 6), (k // cols) * (rh + 6)))
    return out
def render(tag, cam): return Image.open(os.path.join(OUT, tag, "render-%s.png" % cam))
def save(im, name):
    p = os.path.join(R, name); im.save(p, "JPEG", quality=85, optimize=True); print("wrote", name, im.size)
# ------------------------------------------------------------ 1. street-view panels: photo / L0 / L5
for c in K["cameras"]:
    W = 1600
    a = grid(label(fit(Image.open(os.path.join(REF, c["photo"])), W), "STUDY PHOTO (Google Street View, study only, never a texture) - %s" % c["photo"]))
    b = grid(label(fit(render("L0", c["name"]), W), "L0 greybox  %s  eye %s y%.1f heading %.0f hfov %.0f" % (c["name"], c["eye_xz"], c["eye_y"], c["heading_deg"], c["hfov_deg"])))
    d = grid(label(fit(render("L5", c["name"]), W), "L5 full stack (L1..L5, day 16:30 IST)  %s" % c["name"]))
    save(stack([a, b, d]), "panel-sv-%s.jpg" % c["name"])
# ------------------------------------------------------------ 2. layer progression strips
STEPS = [("L0", "L0 greybox"), ("L1", "L1 ground"), ("L2", "+L2 facades/roofs"), ("L3", "+L3 props/vegetation"), ("L4", "+L4 life"), ("L5", "+L5 light (day)"), ("L5_night", "L5 dusk 19:00")]
for cam in ("sv01_st_peters", "st_peters_aerial", "vaidya_playground", "ranwar_core", "sv02_st_andrews_gate"):
    ims = [label(fit(render(t, cam), 800), "%s  [%s]" % (lab, cam)) for t, lab in STEPS]
    ph = next((c["photo"] for c in K["cameras"] if c["name"] == cam), None)
    ims.append(label(fit(Image.open(os.path.join(REF, ph)), 800), "study photo (study only)") if ph else None)
    save(tile(ims, 2, 1600), "panel-layers-%s.jpg" % cam)
# ------------------------------------------------------------ 3. dusk panel
rows = []
for cam in ("sv01_st_peters", "st_peters_hill_road", "sv05_vaidya_ground", "oblique_overview"):
    rows += [label(fit(render("L5", cam), 800), "L5 day 16:30  [%s]" % cam), label(fit(render("L5_night", cam), 800), "L5 dusk 19:00  [%s]" % cam)]
save(tile(rows, 2, 1600), "panel-dusk.jpg")
# ------------------------------------------------------------ 4. top-down: L0 vs L5 alignment
a0 = np.asarray(render("L0", "top_down").convert("L"), np.float32); a5 = np.asarray(render("L5", "top_down").convert("L"), np.float32)
H, W = a0.shape; sc = CAM["res"][0] / W; mpp = CAM["mpp"] * sc; t = CAM["theta_rad"]; ct, st = math.cos(t), math.sin(t)
def to_px(x, z):
    bx, by = x, -z; right = bx * ct + by * st; up = -bx * st + by * ct
    return (right - CAM["u0"]) / mpp, (CAM["v1"] - up) / mpp
def grad(a):
    gx = np.zeros_like(a); gy = np.zeros_like(a); gx[:, 1:-1] = a[:, 2:] - a[:, :-2]; gy[1:-1] = a[2:] - a[:-2]; return np.hypot(gx, gy)
def phase(a, b):
    A = np.fft.fft2(a - a.mean()); B = np.fft.fft2(b - b.mean()); Rr = A * np.conj(B); Rr /= np.abs(Rr) + 1e-9
    r = np.real(np.fft.ifft2(Rr)); i, j = np.unravel_index(np.argmax(r), r.shape)
    if i > a.shape[0] // 2: i -= a.shape[0]
    if j > a.shape[1] // 2: j -= a.shape[1]
    return int(i), int(j), float(r.max())
# building-only masks via footprint raster: mean gradient on projected footprint outlines (L0 vs L5) and offsets
g0, g5 = grad(a0), grad(a5)
gi, gj, gp = phase(g0, g5)
tiles = []
T = 128
for y in range(0, H - T + 1, T):
    for x in range(0, W - T + 1, T):
        i, j, p = phase(g0[y:y + T, x:x + T], g5[y:y + T, x:x + T]); tiles.append((y, x, i, j, p))
good = [tl for tl in tiles if tl[4] > 0.15]
shifts = [math.hypot(tl[2], tl[3]) for tl in good]
# footprint outline edge score at offsets -3..3 px along x/y (best offset should be 0,0 in both)
outl = []
for b in S["buildings"]:
    ring = b["fp"] + b["fp"][:1]
    for (x0, z0), (x1, z1) in zip(ring, ring[1:]):
        n = max(2, int(math.hypot(x1 - x0, z1 - z0) / mpp))
        for k in range(n):
            u = k / n; outl.append(to_px(x0 + (x1 - x0) * u, z0 + (z1 - z0) * u))
outl = np.array(outl); ins = (outl[:, 0] > 4) & (outl[:, 0] < W - 4) & (outl[:, 1] > 4) & (outl[:, 1] < H - 4); outl = outl[ins]
def best_off(g):
    sc_ = {}
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            px = np.round(outl[:, 0] + dx).astype(int); py = np.round(outl[:, 1] + dy).astype(int); sc_[(dx, dy)] = float(g[py, px].mean())
    return max(sc_, key=sc_.get), sc_
o0, s0 = best_off(g0); o5, s5 = best_off(g5)
# visible greybox building pixels: fraction of footprint pixels whose colour changed (L2 recolour) is expected; layout = edges
res = {"render_px": [W, H], "m_per_px": round(mpp, 4), "global_phase_shift_px": [gi, gj], "global_peak": round(gp, 3),
       "tiles": len(tiles), "tiles_confident": len(good), "tile_shift_px": {"max": max(shifts) if shifts else None, "nonzero": sum(1 for s in shifts if s > 0)},
       "footprint_outline_best_offset_px": {"L0": o0, "L5": o5}, "outline_edge_score_at_0": {"L0": round(s0[(0, 0)], 2), "L5": round(s5[(0, 0)], 2)},
       "nonzero_tiles": [tl for tl in good if math.hypot(tl[2], tl[3]) > 0][:20]}
json.dump(res, open(os.path.join(R, "topdown.json"), "w"), indent=1); print(res)
# overlay image: L0 edges red, L5 edges green, footprints cyan; plus diff heatmap
def norm(g): return np.clip(g / np.percentile(g, 98), 0, 1)
ov = np.zeros((H, W, 3), np.float32); ov[..., 0] = norm(g0); ov[..., 1] = norm(g5); ov[..., 2] = 0.0
ovi = Image.fromarray((ov * 255).astype(np.uint8)); d = ImageDraw.Draw(ovi)
for b in S["buildings"]:
    d.line([to_px(*p) for p in b["fp"] + b["fp"][:1]], fill=(0, 200, 255), width=1)
label(ovi, "edges: red = L0 greybox, green = L5 full stack, yellow = both; cyan = scene.json footprints (projected)")
diff = np.abs(np.asarray(render("L0", "top_down").convert("RGB"), np.float32) - np.asarray(render("L5", "top_down").convert("RGB"), np.float32)).mean(2)
diff = np.asarray(Image.fromarray(diff.astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)), np.float32)
hm = np.clip(diff / 80, 0, 1); heat = np.stack([hm, hm ** 2 * 0.6, 1 - hm], 2) * 255
hmi = label(Image.fromarray(heat.astype(np.uint8)), "|L5 - L0| colour difference (blue 0, red >= 80/255): change is material/vegetation, not position")
top = Image.new("RGB", (W * 2 + 6, H), (255, 0, 255)); top.paste(label(render("L0", "top_down").convert("RGB"), "L0 greybox top_down"), (0, 0)); top.paste(label(render("L5", "top_down").convert("RGB"), "L5 full stack top_down"), (W + 6, 0))
bot = Image.new("RGB", (W * 2 + 6, H), (255, 0, 255)); bot.paste(ovi, (0, 0)); bot.paste(hmi, (W + 6, 0))
save(fit(stack([top, bot]), 1600), "panel-topdown-L0-vs-L5.jpg")
# ------------------------------------------------------------ 5. top-down vs stitched study mosaic (Google, study only)
mos = np.asarray(Image.open(os.path.join(HR, "reference", "study-maps", "google-mosaic.jpg")).convert("RGB"))
A_, B_ = 0.11401, 0.99347
yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
right = CAM["u0"] + xx * mpp; up = CAM["v1"] - yy * mpp
bx = right * ct - up * st; by = right * st + up * ct; gx_, gz_ = bx, -by
e = A_ * gx_ - B_ * gz_; n = -B_ * gx_ - A_ * gz_
mx_ = np.round((e + 600) / 0.5).astype(int); my_ = np.round((150 - n) / 0.5).astype(int)
okm = (mx_ >= 0) & (mx_ < mos.shape[1]) & (my_ >= 0) & (my_ < mos.shape[0])
warp = np.full((H, W, 3), 40, np.uint8); warp[okm] = mos[my_[okm], mx_[okm]]
wi = Image.fromarray(warp); d = ImageDraw.Draw(wi)
for b in S["buildings"]:
    d.line([to_px(*p) for p in b["fp"] + b["fp"][:1]], fill=(0, 255, 255), width=1)
label(wi, "STUDY mosaic (Google Maps, study only) resampled into the top_down frame; cyan = scene.json footprints")
l5 = render("L5", "top_down").convert("RGB").copy(); d = ImageDraw.Draw(l5)
for b in S["buildings"]:
    d.line([to_px(*p) for p in b["fp"] + b["fp"][:1]], fill=(0, 255, 255), width=1)
label(l5, "L5 full stack top_down; cyan = scene.json footprints")
pan = Image.new("RGB", (W * 2 + 6, H), (255, 0, 255)); pan.paste(wi, (0, 0)); pan.paste(l5, (W + 6, 0))
save(fit(pan, 1600), "panel-topdown-vs-study-map.jpg")
# crops at full res for the three landmarks
for nm, (x, z, half) in {"st_peters": (40, -350, 70), "st_andrews": (-50, 110, 70), "vaidya": (290, -400, 80)}.items():
    px, py = to_px(x, z); r_ = half / mpp; box = (int(px - r_), int(py - r_), int(px + r_), int(py + r_))
    ims = [label(Image.fromarray(warp).crop(box).resize((520, 520), Image.LANCZOS), "study mosaic"),
           label(render("L0", "top_down").convert("RGB").crop(box).resize((520, 520), Image.LANCZOS), "L0"),
           label(render("L5", "top_down").convert("RGB").crop(box).resize((520, 520), Image.LANCZOS), "L5 " + nm)]
    save(tile(ims, 3, 1572), "panel-topdown-crop-%s.jpg" % nm)
