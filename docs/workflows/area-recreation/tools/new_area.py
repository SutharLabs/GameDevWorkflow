"""Scaffold a new map area from an existing one (default: hill-road), keeping the shared world frame.

Copies the pipeline *code* (map/, typology/, greybox-map/, greybox-map/layers/, review/) from
docs/workflows/evidence/<from>/ to docs/workflows/evidence/<area>/, rewrites the evidence paths and the remote
staging names, and creates the empty input folders. It does not copy data (OSM, screenshots, scene.json, renders,
.blend/.glb); each area builds its own. It keeps area-specific landmark and layer code as *_example_<from>.py for reference.

Run from the game checkout root (C:/Suresh/Software/Aamchi-Mumbai-Game):
  python docs/workflows/area-recreation/tools/new_area.py --area chapel-road [--from hill-road] [--dry-run]

Everything it writes lands under docs/workflows/, which .git/info/exclude ignores, so tracked files never change.
"""
import argparse, os, re, shutil, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
EVID = os.path.join(ROOT, "docs", "workflows", "evidence")

CODE = {                      # folder -> pipeline files (listed explicitly so data is never copied)
    "map": ["georef.py", "georef_chain.py", "stitch_mosaic.py", "osm_detailed_map.py", "compare_reference.py",
            "compare_corridors.py", "survey_candidates.py", "street_network.py"],
    "typology": ["typology.py"],
    "greybox-map": ["prep_greybox.py", "grass.py", "build_greybox.py", "annotate.py", "sv_compare.py", "validate.py"],
    "greybox-map/layers": ["common.py", "build_layers.py", "remote_layer.ps1", "ue_import_check.py"],
    "review": ["measure.py", "sheets.py", "osm_load.py"],
}
EXAMPLES = {                  # area-specific code: copied for reference under a new name, never run as is
    "greybox-map": ["kits.py"],
    "greybox-map/layers": ["L1_ground.py", "L2_facades.py", "L2_gates.py", "L3_props.py", "L4_life.py", "L5_light.py"],
}
DIRS = ["osm", "reference/study-maps", "reference/street-view", "reference/user", "map", "typology", "greybox-map/layers/out",
        "greybox-map/layers/tex", "greybox-map/layers/review", "review", "sheets", "capture"]


def rewrite(text, src, dst):
    for sep in ("\\", "/", "\\\\"):
        text = text.replace("evidence" + sep + src, "evidence" + sep + dst)
    return text.replace("amg-layers-", "amg-%s-layers-" % dst) if dst != "hill-road" else text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--area", required=True, help="new area slug, e.g. chapel-road")
    ap.add_argument("--from", dest="src", default="hill-road")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", a.area): sys.exit("area slug must be lower-case letters, digits, dashes")
    src, dst = os.path.join(EVID, a.src), os.path.join(EVID, a.area)
    if not os.path.isdir(src): sys.exit("source area not found: " + src)
    if os.path.exists(dst) and os.listdir(dst): sys.exit("target exists and is not empty: " + dst)
    plan = [("dir", os.path.join(dst, d)) for d in DIRS]
    for folder, names in CODE.items():
        plan += [("code", folder, n, n) for n in names if os.path.exists(os.path.join(src, folder, n))]
    tag = "_example_" + a.src.replace("-", "_") + ".py"
    for folder, names in EXAMPLES.items():
        plan += [("code", folder, n, n[:-3] + tag) for n in names if os.path.exists(os.path.join(src, folder, n))]
    if os.path.isdir(os.path.join(src, "greybox-map", "layers", "tex")): plan.append(("tex",))
    for p in plan:
        if a.dry_run: print(p); continue
        if p[0] == "dir": os.makedirs(p[1], exist_ok=True)
        elif p[0] == "code":
            _, folder, n, out = p
            with open(os.path.join(src, folder, n), encoding="utf-8") as f: t = f.read()
            os.makedirs(os.path.join(dst, folder), exist_ok=True)
            with open(os.path.join(dst, folder, out), "w", encoding="utf-8", newline="") as f: f.write(rewrite(t, a.src, a.area))
        else:
            shutil.copytree(os.path.join(src, "greybox-map", "layers", "tex"), os.path.join(dst, "greybox-map", "layers", "tex"),
                            dirs_exist_ok=True)
    if not a.dry_run:
        with open(os.path.join(dst, "AREA.md"), "w", encoding="utf-8") as f:
            f.write(AREA_MD.format(area=a.area, src=a.src))
    print("%s %d items from %s to %s" % ("planned" if a.dry_run else "scaffolded", len(plan), src, dst))


AREA_MD = """# Area: {area}

Scaffolded from `{src}` by `area-recreation/tools/new_area.py`. Follow [AREA_RECREATION.md](../../AREA_RECREATION.md)
stage by stage and tick the gates here. Keep the shared world frame (origin, rotation, seed); change only the bounds.

| Stage | Gate | Status |
|---|---|---|
| 0 Brief | Bounds (lat/lon box and game x/z box), anchors, landmark list and the user's photos are recorded | |
| 1 References | `osm/*.osm` fetched and dated; reference manifest with licences; study maps saved | |
| 2 Stitched map | Screenshots georeferenced with RMS under 2 m; mosaic and OSM overlay viewed; CORRECTIONS.md written | |
| 3 Typology | TYPOLOGY.md written; buildings.json has a type and height for every footprint; open spaces and trees mapped | |
| 4 Greybox L0 | scene.json built; `validate.py` prints SCENE_OK and GLB_OK; every render viewed | |
| 5 Landmark kits | kits.py written for this area; Street View cameras solved; sv-compare sheets accepted | |
| 6 Layers L1 to L5 | Every layer passes its self-check and stays inside its budget; stacked renders made on the nodes | |
| 7 Access | Every building has an entrance; every public open space has at least one gate; clearances hold | |
| 8 Engines | Unreal import report; Godot load check | |
| 9 Review | LAYER_REVIEW.md has a verdict; defects are fixed or accepted | |
"""

if __name__ == "__main__":
    main()
