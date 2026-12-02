"""Street View match panels: study photo (top) over the greybox render from the matched camera (bottom).

  uv run --no-project --with pillow python -X utf8 greybox-map/sv_compare.py
Reads kits.json cameras and reference/street-view/<photo>; writes greybox-map/sv-compare-<camera>.png.
Photos are Google Street View captures kept for study only (never textures, never traced, never shipped).
"""
import json, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "..", "reference", "street-view")
K = json.load(open(os.path.join(HERE, "kits.json"), encoding="utf-8"))
W = 1600
try: F = ImageFont.truetype("arial.ttf", 22)
except OSError: F = ImageFont.load_default()

def fit(im):
    return im.convert("RGB").resize((W, round(im.height * W / im.width)), Image.LANCZOS)
def label(im, text):
    d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 34], fill=(0, 0, 0)); d.text((10, 6), text, fill=(255, 255, 0), font=F); return im
def grid(im, n=8):
    d = ImageDraw.Draw(im)
    for k in range(1, n): d.line([(k * W // n, 34), (k * W // n, im.height)], fill=(255, 0, 255), width=1)
    return im

for c in K["cameras"]:
    ph, rd = os.path.join(REF, c["photo"]), os.path.join(HERE, "render-%s.png" % c["name"])
    if not (os.path.exists(ph) and os.path.exists(rd)): print("skip", c["name"]); continue
    a = grid(label(fit(Image.open(ph)), "STUDY PHOTO (Google Street View, study only) - %s" % c["photo"]))
    b = grid(label(fit(Image.open(rd)), "GREYBOX %s  eye %s y%.1f  heading %.0f  hfov %.0f" % (c["name"], c["eye_xz"], c["eye_y"], c["heading_deg"], c["hfov_deg"])))
    out = Image.new("RGB", (W, a.height + b.height + 6), (255, 0, 255)); out.paste(a, (0, 0)); out.paste(b, (0, a.height + 6))
    out.save(os.path.join(HERE, "sv-compare-%s.png" % c["name"])); print("wrote", c["name"], out.size)
