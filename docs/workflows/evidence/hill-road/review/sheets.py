"""Side-by-side review sheets: reference photos (top) vs matched L5 captures (bottom).

Run from this folder: uv run --no-project --with pillow python sheets.py
"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
EVID = os.path.dirname(HERE)
REF = os.path.join(EVID, "reference")
CAP = os.path.join(EVID, "capture")
TW, TH, LABEL = 640, 360, 22
BYSA = "study reference — CC BY-SA 4.0, not for shipping"

try:
    FONT = ImageFont.truetype("arial.ttf", 14)
except OSError:
    FONT = ImageFont.load_default()

MANIFEST = {m["file"]: m for m in json.load(open(os.path.join(REF, "manifest.json"), encoding="utf-8"))}


def tile(path, label, note=None):
    t = Image.new("RGB", (TW, TH + LABEL), (24, 24, 24))
    im = Image.open(path).convert("RGB")
    im.thumbnail((TW, TH))
    t.paste(im, ((TW - im.width) // 2, LABEL + (TH - im.height) // 2))
    d = ImageDraw.Draw(t)
    d.text((6, 3), label, fill=(235, 235, 235), font=FONT)
    if note:
        w = d.textlength(note, font=FONT)
        d.rectangle([TW - w - 12, LABEL + 2, TW - 2, LABEL + 22], fill=(160, 20, 20))
        d.text((TW - w - 7, LABEL + 4), note, fill=(255, 255, 255), font=FONT)
    return t


def ref_tile(name):
    m = MANIFEST[name]
    lic = m.get("licence") or m.get("license")
    return tile(os.path.join(REF, name), f"{name[:5]} ({m.get('author') or m.get('artist')}, {lic})",
                BYSA if "SA" in lic else None), lic


def sheet(out, top, bottom, title):
    cols = max(len(top), len(bottom))
    tiles = [ref_tile(n) for n in top]
    credits = "; ".join(f"{n[:5]}: {MANIFEST[n].get('author') or MANIFEST[n].get('artist')}, {lic}"
                        for n, (_, lic) in zip(top, tiles))
    S = Image.new("RGB", (cols * TW, 2 * (TH + LABEL) + 48), (16, 16, 16))
    for i, (t, _) in enumerate(tiles):
        S.paste(t, (i * TW, 0))
    for i, (view, layer) in enumerate(bottom):
        S.paste(tile(os.path.join(CAP, f"{layer}-{view}.png"), f"{layer} [{view}]  Godot 4.7.2 desktop render"),
                (i * TW, TH + LABEL))
    d = ImageDraw.Draw(S)
    d.text((6, 2 * (TH + LABEL) + 6), title, fill=(235, 235, 235), font=FONT)
    d.text((6, 2 * (TH + LABEL) + 26), "Credits: " + credits + ". Not traced or sampled; QA evidence only.",
           fill=(180, 180, 180), font=FONT)
    S.save(os.path.join(HERE, out))


if __name__ == "__main__":
    sheet("side-by-side-roofscape.png",
          ["ref02-birdseye-a-2018.jpg", "ref03-birdseye-b-2018.jpg", "ref04-birdseye-c-2018.jpg", "ref05-birdseye-d-2018.jpg"],
          [("r02-hfh-rooftop", "L5"), ("aerial", "L5"), ("plan", "L5"), ("r02-hfh-rooftop", "L4")],
          "Roofscape: Bandra rooftop references (top) vs L5 rooftop/aerial/plan and L4 rooftop (bottom).")
    sheet("side-by-side-street.png",
          ["ref08-hill-road-shops-2011.jpg", "ref09-hill-road-ferns-mansion.jpg", "ref10-hill-road-coconut.jpg"],
          [("s1-arrival", "L5"), ("s2-tea-room", "L5"), ("s4-nagrana-mouth", "L5")],
          "Street typology: Hill Road shopfronts, Ferns Mansion corner, leaning palm (top) vs L5 s1/s2/s4 (bottom).")
    sheet("side-by-side-church.png",
          ["ref01-st-peters-2018.jpg", "ref06-chapel-road-2006.jpg", "ref07-chapel-road-2006b.jpg"],
          [("r01-st-peters-photo", "L5"), ("s3-st-peters", "L5"), ("s6-meena", "L5")],
          "St Peter's and Bandra house typology: ref01/06/07 (top) vs L5 r01, s3 and s6 (bottom).")
