# Agent prompts for area recreation

Copy-paste templates for each role in [AREA_RECREATION.md](../AREA_RECREATION.md). Before using one, replace the `<...>` placeholders and paste the matching contract from `.github/agents/amg-*.agent.md` where it says so. Each prompt names exactly one owned file or folder, budgets, a verification command and a short return format, so an agent can run unattended and in parallel with the others.

The common header goes at the top of every prompt:

```text
You are the <ROLE> agent for the Aamchi Mumbai Game: a stylized-realistic open world of <AREA NAME>, Bandra West,
Mumbai. Engine targets are Godot 4.7.2, Unreal 5.8 and Blender 5.3.
Contract (follow it): <paste .github/agents/amg-<role>.agent.md body>
AREA = C:\Suresh\Software\Aamchi-Mumbai-Game\docs\workflows\evidence\<area>   (git-ignored evidence)
Hard rules:
- Never edit tracked game files. `git -C C:\Suresh\Software\Aamchi-Mumbai-Game status --porcelain` must show <N> lines
  at the end, as it did at the start.
- Google, Street View, MapaPlan and user photos are study only: never trace them or use them as textures. OSM is ODbL.
  Textures are CC0 copies or seeded generated maps. No cloud image, voice or 3D generators.
- Deterministic: seed 20261127; no network calls inside builds.
- Python: uv run --no-project --with <pkgs> python -X utf8 <script>, run from AREA.
  Blender: "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python <script> -- <args>
- Verify by viewing the PNGs you render, not only by reading the numbers.
```

## 1. Reference scout (stages 0–1)

```text
<HEADER with ROLE=reference scout, contract amg-reference-scout>
Task: build the reference packet for <AREA NAME>, bounded by lat <S>..<N>, lon <W>..<E>.
1. Fetch OSM for the bounds plus a 150 m margin from Overpass into AREA\osm\<area>-wide.osm and record osm_base.
2. Use docs\workflows\area-recreation\tools\commons_geo.py (set the anchor points to <anchors>) to list Commons photos
   within 400 m, then fetch_refs.py to download the useful ones with their licences into AREA\reference\ (manifest.json,
   contact.jpg). Class each photo as study, typology or shippable from its licence.
3. Render AREA\reference\osm-plan.png with tools\osm_plan.py (set OSM, OUT, CX, CZ).
4. List the landmarks, open spaces and user photos in AREA\AREA.md, stage 0.
Return (200 words or fewer): file list, counts by licence, anchors, and any gaps the user must fill (Street View
screenshots, Google screenshots at fixed zoom with the scale bar).
```

## 2. Map stitcher (stage 2)

```text
<HEADER with ROLE=map and survey, contract amg-reference-scout>
Inputs: the user's Google Maps screenshots in AREA\reference\study-maps\google-screens\g1..gN.png and AREA\osm\*.osm.
Task: georeference every screenshot (map\georef.py; for failures use map\georef_chain.py), stitch the mosaic
(map\stitch_mosaic.py, extents <EMIN,EMAX,NMIN,NMAX>), render the licence-clean OSM maps (map\osm_detailed_map.py), build
map\street-network.json (map\street_network.py), and compare the mosaic with the game reference
assets\maps\reference\<snapshot> (map\compare_reference.py, compare_corridors.py).
Write AREA\map\CORRECTIONS.md: one row per difference (what, where in game x/z, evidence, which source wins, and the
change to make). Gates: RMS 2 m or less per screenshot; overlays viewed.
Return: the m/px and RMS for each screenshot, the corrections count by kind, and the paths.
```

## 3. Typology (stage 3)

```text
<HEADER with ROLE=typology, contract amg-reference-scout>
Task: run typology\typology.py, then view typology-over-imagery.jpg and type-samples.jpg against the study photos and
correct types and heights by hand where they disagree. Every footprint needs a type T1..T10 and a height. Every open
space needs a kind (garden, play_area, pitch, campus, cemetery, forecourt) and a ground (grass, earth, paved, turf).
Landmarks need facing and entrance side. Trees go in trees-study.json (density guidance only).
Write TYPOLOGY.md with the per-type count and description, and the per-landmark notes.
Return: type histogram, open-space kinds, the landmarks with their facing, and open questions.
```

## 4. Greybox builder (stages 4–5; contract amg-world-layout)

```text
<HEADER with ROLE=world layout, contract amg-world-layout>
Task A: build the L0 greybox. Run greybox-map\prep_greybox.py, grass.py and build_greybox.py, then validate.py (SCENE_OK)
and validate.py -- --glb (GLB_OK). Then annotate.py, and view every render.
Task B: landmark kits from Street View. For each photo reference\street-view\svNN_<name>.png:
  - Solve the camera. Heading = 360 minus the clockwise angle of the red compass needle from up. The eye is the minimap
    pin in game x/z at 1.8 m. Check hfov with two features at known bearings: xn = tan(rel) / tan(hfov / 2). Photos
    from one pano share the same eye.
  - In greybox-map\kits.py, model the landmark from primitives inside its OSM footprint: facade side, towers, gate
    recess and arch, fences, kiosks, lamps. Use replace_buildings, clear_walls and clear_trees where the OSM blocks it.
  - Rebuild with --only=<sv cameras>, run sv_compare.py, and iterate until the silhouettes and positions match.
Return: kit groups and prims, the camera table (eye, heading, pitch, hfov), what still differs from each photo, and
validate output.
```

## 5. Layer agents (stage 6)

Add this block after the header in every layer prompt:

```text
Framework: AREA\greybox-map\layers\common.py (read it fully: rules, rng, coll, supersede, pbr, gen_texture, box_uv,
add_access, access_points, near_access) and build_layers.py (driver; runs every L<n>_*.py of a layer in name order).
Inputs: AREA\greybox-map\scene.json, kits.json, grass.json, typology\TYPOLOGY.md, reference\street-view\*.png (study).
Rules: you own ONLY <FILE> and collections <COLLS> with name prefix <PREFIX>. Never move or delete greybox geometry
(material swaps and supersede() are fine). glTF base colour must be a constant or an image. Put your self-check in
ctx["info"]: counts, overlaps, rejects, budget use.
Budget (added on top of the stack): <TRIS> tris, <MATS> materials, <DRAWS> draw-call proxy.
Verify:
  1. Data check: blender ... build_layers.py -- --upto=<n> --tag=test_L<n> --no-render --no-export   (read the LAYER lines)
  2. Renders on a node: powershell -File greybox-map\layers\remote_layer.ps1 -Upto <n> -Node <epyc24|xeon32> -Name <unique>
     -Tag test_L<n> -Extra "--only=<cams> --no-export". Collect by re-running with -Collect (exit 4 means still running:
     wait 45 s and retry). View greybox-map\layers\out\test_L<n>\*.png against the study photos and iterate.
Return (250 words or fewer): what you built, self-check values, stats delta vs budget, render paths, known gaps.
```

Per-layer task lines (put them after the framework block):

| Layer | `<FILE>` / `<COLLS>` / `<PREFIX>` | Task |
|---|---|---|
| L1 ground | `L1_ground.py` / `L1_*` / `L1_` | Swap road and footway greys for asphalt, pavers and kerbs (CC0 tex). Add markings and zebras as decals 2–3 cm above the surface (`decal=True`, no shadows), patches and manholes. Give open spaces their ground (turf, earth, paving). Write `site_<name>.json` for any place with a user satellite image (pitches with markings, parking bays, courts, a cemetery grid, fence lines with gate gaps) and model its surfaces. |
| L2 facades | `L2_facades.py` / `L2_Facades*`, `L2_Landmarks`, `L2_Facades_LOD1` / `L2_` | Facades by type (TYPOLOGY.md): windows, balconies, shopfronts, roofs, landmark colours from the photos. Merge into roughly 100 m culling tiles, with a LOD1 per tile (`hide_render`, `lod=1`). Give **every** building one consistent main entrance on the edge facing the nearest public road: `building_door` T1–T3, `society_door` T4/T5, `shop_stair_door` for shop rows, `landmark_door` T9 and landmarks (register a kit doorway instead of duplicating it). Add a second entrance when the perimeter is over 120 m. Register each with `C.add_access(x, z, heading, width, kind, owner=way, layer=2)`. Report `entrances_by_kind` and `buildings_without_entrance` = 0. |
| L2 gates | `L2_gates.py` / `L2_Gates` / `L2_gate_` | Gate catalogue: society, campus, school, church, playground, cemetery, garden, service. Cut openings in `scene.json` walls (supersede the wall object and rebuild the segments with a gap). Every public open space gets at least one gate, facing the nearest road or path. Register existing kit gates; don't duplicate them. `add_access` for each, with kind `*_gate`. Budget +80k tris, ≤8 materials, +150 draws. |
| L3 props | `L3_props.py` / `L3_*` / `L3_` | Replace greybox trees one for one (same XY; crown size from the photos; seeded species mix). Lamps at their exact greybox transforms with lens materials named `lamp_*`. Add water tanks, tarps, bins, boxes, benches, bollards and signals. Skip or nudge props where `C.near_access(x, z, 1.5)`, and report `rejected_near_access`. From `site_*.json` add goals and nets, fences with gate gaps, floodlights, graves and hoops. No prop may intersect a wall or building. |
| L4 life | `L4_life.py` / `L4_Vehicles`, `L4_People` / `L4_` | Vehicles (autos 2.65 m long × 1.8 m tall, cars, scooters, buses) and people as placeholders. Each object carries `npc_role`, `spawn=True` and `heading_deg`. Reject parked vehicles where `near_access(x, z, 3.0)` and people inside openings (`near_access(x, z, 0.5)`). Also reject any footprint that intersects an `L3_*` bounding box + 0.3 m or a building. Counts follow the photos (for example, an auto stand with 2–3 autos). Use left-hand traffic. |
| L5 light | `L5_light.py` / world, sun, lights / `L5_` | Physical sky (MULTIPLE_SCATTERING), sun for `<date> <time> IST` at the area's lat/lon, mist-pass haze density ≤ 0.00025, AgX. `--night` preset: about 19:00, one pool light per lamp at 3,000–4,000 K, glowing heads, a warm low horizon. Under 20 s per camera on the nodes. Lamp emission applies only to materials whose names contain lamp, lens, emit, light, glow or bulb. |

### Takeover prompt (when a layer agent died partway through)

```text
<HEADER + framework block for the layer>
You take over layer <Ln> from a previous agent that died partway through a fix pass (network outage). Its file <FILE>
compiles and may already contain some fixes. FIRST read the file and its docstring and list what is done, then
finish the rest of this list: <defect list from LAYER_REVIEW.md + new requests>.
Return: what was already done, what you did, then the usual layer return.
```

## 6. Engine import check (stage 7)

```text
<HEADER with ROLE=lighting and performance, contract amg-lighting-perf>
Task: import AREA\greybox-map\layers\out\ranwar-L5.glb headless into the scratch project
C:\Suresh\Software\AMG-UE-Scratch\AMGScratch.uproject. Set AMG_GLB, AMG_TAG and AMG_REPORT, then run
UnrealEditor-Cmd.exe ... -run=pythonscript -script=<AREA>\greybox-map\layers\ue_import_check.py -unattended -nullrhi -nosplash -nosound -stdout.
Report actors, static meshes, material instances (textured), Texture2D, Nanite-enabled meshes and import seconds.
Note that the triangle counts reported with Nanite on are fallback counts. Never touch the game's unreal/ project.
```

## 7. Review agent (stage 8)

```text
<HEADER with ROLE=QA and review, contract amg-qa-playtest>
You did not build any layer; review the stack honestly. Inputs: out\ranwar-greybox (L0), out\ranwar-L1..L5.blend/.glb,
stats-*.json, out\<tag>\render-*.png (day and night), ue-L5.json, the study photos, the site_*.json files and the user
images in reference\user\.
Write AREA\greybox-map\layers\LAYER_REVIEW.md plus scripts and panels in layers\review\:
 1. Layout identity: dump every greybox object's matrix from L0 and from the final file; the delta must be 0. Do a
    top-down image diff (shift (0,0) px), check that tree XY and lamp transforms are unchanged, and list superseded
    objects.
 2. Scale: autos, cars, people, doors, lamp poles, tree crowns against real sizes.
 3. Overlap: people and vehicles in props, buildings or openings; props in walls; gates blocked (use access_points).
 4. Access: every building has an entrance, every public open space has at least one gate, kinds are consistent
    (count by kind), and doors face roads.
 5. Matched panels: for each camera, the L0..L5 strip and the study photo, day and dusk.
 6. Budgets: per-layer triangles, materials, draw-call proxy and texture memory against the budgets; the Unreal
    import (Nanite note); Godot risk.
 7. Defect table: ID, severity S1..S4, owner layer, evidence path, fix. Verdict: PASS / PASS WITH DEFECTS / FAIL.
Return (300 words or fewer): verdict, defects by owner, and the top three risks.
```
