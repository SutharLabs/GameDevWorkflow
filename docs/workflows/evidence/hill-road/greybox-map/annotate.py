"""Annotate the orthographic top-down greybox render: street names, landmarks, lamps, crosses, legend, north, scale, credits.

Run from docs/workflows/evidence/hill-road:
  uv run --no-project --with pillow python -X utf8 greybox-map/annotate.py
"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, "scene.json"), encoding="utf-8"))
C = json.load(open(os.path.join(HERE, "cameras.json"), encoding="utf-8"))["top_down"]
t = C["theta_rad"]; R = (math.cos(t), math.sin(t)); U = (-math.sin(t), math.cos(t)); mpp = C["mpp"]


def px(xz):
    bx, by = xz[0], -xz[1]                        # game x/z -> Blender X/Y
    return ((bx * R[0] + by * R[1] - C["u0"]) / mpp, (C["v1"] - (bx * U[0] + by * U[1])) / mpp)


def font(size, bold=False):
    for f in (("segoeuib.ttf" if bold else "segoeui.ttf"), ("arialbd.ttf" if bold else "arial.ttf")):
        try: return ImageFont.truetype(os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts", f), size)
        except OSError: pass
    return ImageFont.load_default()


base = Image.open(os.path.join(HERE, "render-top_down.png")).convert("L").convert("RGBA")
MARGIN = 680                                       # legend lives in a left margin, never over the map
canvas = Image.new("RGBA", (base.width + MARGIN, base.height), (250, 250, 250, 255)); canvas.paste(base, (MARGIN, 0)); base = canvas
W, H = base.size
_px = px
px = lambda xz: (lambda p: (p[0] + MARGIN, p[1]))(_px(xz))
ov = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
INK, HALO = (15, 15, 15, 255), (255, 255, 255, 235)


def label(text, xy, size, angle=0.0, bold=False, ink=INK, halo=HALO):
    f = font(size, bold); bb = d.textbbox((0, 0), text, font=f); w, h = bb[2] - bb[0] + 12, bb[3] - bb[1] + 12
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.text((6 - bb[0], 6 - bb[1]), text, font=f, fill=ink, stroke_width=max(2, size // 7), stroke_fill=halo)
    if angle: im = im.rotate(angle, expand=True, resample=Image.BICUBIC)
    ov.alpha_composite(im, (int(xy[0] - im.width / 2), int(xy[1] - im.height / 2)))


# lamps and crosses first so text sits on top
for l in S["lights"]:
    x, y = px(l["xz"]); r = 5 if l["kind"] == "pole" else 4
    d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=2)
for s in S["shrines"]:
    x, y = px(s["xz"]); d.line((x - 8, y, x + 8, y), fill=INK, width=4); d.line((x, y - 11, x, y + 9), fill=INK, width=4)

# street names: longest stretch of each named carriageway, text along the street
named = {}
for l in S["road_lines"]:
    if not l["name"] or l["hw"] in ("footway", "path", "steps"): continue
    P = [px(c) for c in l["xz"]]
    segs = [(math.dist(a, b), a, b) for a, b in zip(P, P[1:])]
    L = sum(s[0] for s in segs)
    if L > named.get(l["name"], (0,))[0]: named[l["name"]] = (L, segs)
placed = []
for name, (L, segs) in sorted(named.items(), key=lambda kv: -kv[1][0]):
    if L < 180: continue                           # px; ~45 m
    seg = max(segs, key=lambda s: s[0]); _, a, b = seg
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    if any(math.dist((mx, my), q) < 160 for q in placed): continue
    ang = -math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    if ang > 90: ang -= 180
    if ang < -90: ang += 180
    size = 34 if name == "Hill Road" else 24
    label(name, (mx, my), size, ang, bold=(name == "Hill Road")); placed.append((mx, my))

# landmarks: named landmark buildings and named open spaces
def cen(pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
seen, taken = set(), []
def place(text, xy, size, bold=False):
    x, y = xy
    for _ in range(6):                             # nudge down until clear of earlier landmark labels
        if all(abs(x - a) > (len(text) + n) * size * 0.27 or abs(y - b) > size * 1.25 for a, b, n in taken): break
        y += size * 1.3
    taken.append((x, y, len(text))); label(text, (x, y), size, bold=bold)
for b in S["buildings"]:
    if b["type"].startswith("T9") and b["name"] and b["name"] not in seen:
        seen.add(b["name"]); place(b["name"][0].upper() + b["name"][1:], px(cen(b["fp"])), 26, bold=True)
for o in S["opens"]:
    if o["name"] and o["tris"] and o["name"] not in seen:
        seen.add(o["name"]); place(o["name"], px(cen([c for t_ in o["tris"] for c in t_])), 22)

# photo-informed landmark kits and Street View match cameras (kits.json, when present)
KP = os.path.join(HERE, "kits.json")
K = json.load(open(KP, encoding="utf-8")) if os.path.exists(KP) else {"groups": [], "cameras": []}
HERO = (196, 30, 58, 255)
for cam in K["cameras"]:
    x, y = px(cam["eye_xz"]); L = 150
    for side in (-1, 1):                           # heading is a compass bearing; map north is up after the top_down rotation
        a = math.radians(cam["heading_deg"] + side * cam["hfov_deg"] / 2)
        ex, ez = cam["eye_xz"][0], cam["eye_xz"][1]
        e = 0.11401 * ex - 0.99347 * ez; n = -0.99347 * ex - 0.11401 * ez
        e2, n2 = e + 40 * math.sin(a), n + 40 * math.cos(a)
        tx, ty = px((0.11401 * e2 - 0.99347 * n2, -(0.99347 * e2 + 0.11401 * n2)))
        d.line((x, y, x + (tx - x) * L / max(1, math.dist((x, y), (tx, ty))), y + (ty - y) * L / max(1, math.dist((x, y), (tx, ty)))), fill=HERO, width=3)
    d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=HERO, outline=(255, 255, 255, 255), width=3)
    label(cam["name"].split("_")[0], (x + 34, y - 26), 20, bold=True, ink=HERO)
KIT_LABEL = {"st_peters": "St Peter's Church (photo kit)", "st_andrews_church": "St Andrew's Church (photo kit)",
             "st_andrews_gate": "St Andrew's gate (recessed 7 m)", "vaidya": "Vaidya Playground (photo kit)"}
for g in K["groups"]:
    t_ = next((v for k, v in KIT_LABEL.items() if g["name"].startswith(k)), None)
    pts = [p_["c"][:2] for p_ in g["prims"] if p_.get("c")]
    if t_ and pts and t_ not in seen: seen.add(t_); place(t_, px(cen(pts)), 22, bold=True)

# legend, north arrow, scale, credits
LEG = [("Landmark / institution (T9)", 0.95), ("Mid-rise apartments (T4/T5)", 0.80), ("Bungalow / chawl / row house (T1-T3)", 0.70),
       ("Shop-house / mixed (T6)", 0.60), ("Shed / slum / works (T7/T8/T10)", 0.53), ("Roof tile (gable)", 0.42),
       ("Sidewalk / footway", 0.60), ("Carriageway", 0.20), ("Playground / pitch / green", 0.36), ("Ground", 0.46),
       ("Grass: turf / maidan", 0.30), ("Grass: lawn / garden", 0.38), ("Grass: rough / verge", 0.42)]
bx, by, bw = 24, 30, MARGIN - 48; bh = 70 + 40 * len(LEG) + 240
d.rounded_rectangle((bx, by, bx + bw, by + bh), 14, fill=(255, 255, 255, 230), outline=INK, width=2)
d.text((bx + 20, by + 16), "Ranwar & Hill Road - greybox map", font=font(30, True), fill=INK)
for i, (txt, v) in enumerate(LEG):
    y = by + 66 + 40 * i; g = int(round(v * 255))
    d.rectangle((bx + 20, y, bx + 64, y + 28), fill=(g, g, g, 255), outline=INK, width=1)
    d.text((bx + 80, y + 2), txt, font=font(22), fill=INK)
y = by + 66 + 40 * len(LEG)
d.ellipse((bx + 36, y + 8, bx + 48, y + 20), fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=2)
d.text((bx + 80, y + 2), "Street light (rule-based proposal, %d)" % len(S["lights"]), font=font(22), fill=INK)
y += 40; d.line((bx + 34, y + 14, bx + 50, y + 14), fill=INK, width=4); d.line((bx + 42, y + 3, bx + 42, y + 24), fill=INK, width=4)
d.text((bx + 80, y + 2), "Wayside cross / shrine (%d)" % len(S["shrines"]), font=font(22), fill=INK)
y += 40; d.text((bx + 20, y + 2), "Trees: %d (positions study-only)" % len(S["trees"]), font=font(22), fill=INK)
y += 40; d.ellipse((bx + 33, y + 5, bx + 51, y + 23), fill=HERO, outline=(255, 255, 255, 255), width=3)
d.text((bx + 80, y + 2), "Street View match camera + view cone (%d)" % len(K["cameras"]), font=font(22), fill=INK)
y += 40; d.text((bx + 20, y + 2), "Kits: %d photo-informed groups, %d prims" % (len(K["groups"]), sum(len(g["prims"]) for g in K["groups"])), font=font(22), fill=INK)
y += 40; d.text((bx + 20, y + 2), "Swatches = target greys; lit renders vary.", font=font(20), fill=(70, 70, 70, 255))

ax, ay = W - 90, 150
d.polygon([(ax, ay - 70), (ax - 26, ay + 10), (ax, ay - 8), (ax + 26, ay + 10)], fill=INK)
label("N", (ax, ay + 40), 34, bold=True)
sb = 100 / mpp; sx, sy = W - 60 - sb, H - 110
d.rectangle((sx - 14, sy - 46, sx + sb + 14, sy + 30), fill=(255, 255, 255, 230))
for k in range(4):
    d.rectangle((sx + k * sb / 4, sy, sx + (k + 1) * sb / 4, sy + 14), fill=INK if k % 2 == 0 else (255, 255, 255, 255), outline=INK, width=2)
d.text((sx, sy - 40), "0", font=font(22), fill=INK); d.text((sx + sb - 60, sy - 40), "100 m", font=font(22), fill=INK)
cred = ("Buildings, streets, open spaces: (c) OpenStreetMap contributors, ODbL. Heights by typology estimate. Flat terrain (Hill Road slope ignored). "
        "Lights: rule-based proposal (OSM has none). Trees: study-only density, not traced. Kits/grass: photo-informed, confirm on site.")
f = font(20); bb = d.textbbox((0, 0), cred, font=f)
d.rectangle((20, H - 46, 32 + bb[2], H - 12), fill=(255, 255, 255, 230)); d.text((26, H - 42), cred, font=f, fill=INK)

out = Image.alpha_composite(base, ov).convert("RGB")
out.save(os.path.join(HERE, "greybox-map-annotated.png"), optimize=True)
pv = out.copy(); pv.thumbnail((2400, 2400)); pv.save(os.path.join(HERE, "greybox-map-annotated-preview.jpg"), quality=88)
print("annotated", out.size, "streets labelled", len(placed), "landmarks", len(seen))
