# Ranwar & Hill Road: greyscale district map

A grey 3D model of the whole mapped district, in game coordinates. It contains:
- 450 buildings (449 OSM plus a photo kit for St Peter's), landmarks, streets, sidewalks, open spaces and walls;
- 39,341 m² of grass;
- 514 trees, 243 street lights and 11 wayside crosses;
- photo-informed landmark kits for St Peter's, St Andrew's and the Vaidya Playground.

It is the blockout that [TYPOLOGY.md](../typology/TYPOLOGY.md) describes, built so layout, scale and sight lines can be judged before any art. The landmark kits are checked against Street View study photos from matching cameras ([STREET_VIEW_NOTES.md](../reference/street-view/STREET_VIEW_NOTES.md)).

The art layers L1–L5 (ground, facades with entrances and gates, props, life, light) are stacked on this greybox without changing it. Their stats, Unreal import and access points are in [layers/LAYERS.md](layers/LAYERS.md), and their review is in [layers/LAYER_REVIEW.md](layers/LAYER_REVIEW.md).

![Annotated top-down greybox](greybox-map-annotated-preview.jpg)

## Outputs

| File | What it is |
|---|---|
| [greybox-map-annotated.png](greybox-map-annotated.png) | North-up orthographic render, 0.25 m per pixel, with street names, landmarks, photo kits, Street View cameras with view cones, lamps, crosses, legend (incl. grass), scale and credits ([preview](greybox-map-annotated-preview.jpg)) |
| [render-top_down.png](render-top_down.png) | The same render without labels |
| [render-oblique_overview.png](render-oblique_overview.png) | Whole district from the south |
| [render-st_peters_hill_road.png](render-st_peters_hill_road.png) | St Peter's from Hill Road, bus-top height (4 m) |
| [render-ranwar_core.png](render-ranwar_core.png) | Eye level (1.7 m) in a Ranwar lane, looking at a wayside cross |
| [render-vaidya_playground.png](render-vaidya_playground.png) | Vaidya playground and garden with walls and trees |
| [render-st_peters_aerial.png](render-st_peters_aerial.png), [render-st_andrews_aerial.png](render-st_andrews_aerial.png) | Aerial views of the two church kits |
| `render-sv0N_*.png` | Renders from the six Street View match cameras |
| `sv-compare-sv0N_*.png` | Study photo stacked over the matching render, same grid (review aid; photos are study only) |
| `grass.json` | Grass layer: 137 patches, classes turf / lawn / rough, provenance osm / study / rule, from `grass.py` |
| `kits.json` | Photo-informed landmark kits, kit flora, building/wall/tree overrides and Street View cameras, from `kits.py` |
| `ranwar-greybox.glb` | Export for Godot/Unreal: glTF Y-up, metres, already in game x/z. Buildings carry `osm_way`, `type`, `height_m`, `in_game` as extras |
| `ranwar-greybox.blend` | Blender source scene (collections: ground, roads, buildings, landmarks, trees, lamps, cameras) |
| `scene.json` | Every element the builder uses, in game x/z |
| `street-lights.json` | The lamp proposal with street, class, height and arm direction per lamp |

## How to rebuild

From `docs/workflows/evidence/hill-road`:

```powershell
uv run --no-project --with shapely python -X utf8 greybox-map\prep_greybox.py
uv run --no-project --with opencv-python-headless --with numpy --with shapely python -X utf8 greybox-map\grass.py
uv run --no-project --with shapely python -X utf8 greybox-map\kits.py
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python greybox-map\build_greybox.py -- [--no-render] [--only=top_down,...] [--mpp=0.25] [--no-kits] [--no-grass]
uv run --no-project --with pillow python -X utf8 greybox-map\annotate.py
uv run --no-project --with pillow python -X utf8 greybox-map\sv_compare.py
uv run --no-project --with shapely python -X utf8 greybox-map\validate.py
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python greybox-map\validate.py -- --glb
```

The build is deterministic: the seed is fixed (20261127) and there are no network calls. A full build with all 13 renders (five district views, six Street View cameras and two aerials) takes a few minutes with EEVEE. If `typology/buildings.json` changes, run `typology\typology.py` first; it exports `footprint_xz` and `polygon_xz`. `--no-kits` and `--no-grass` rebuild the plain OSM baseline.

## Method

| Layer | Source | Rule |
|---|---|---|
| Ground | Bounds of buildings and streets + 25 m | Flat plane at y = 0 |
| Carriageway | [street-network.json](../map/street-network.json) | `proposed_width_m` from [CORRECTIONS.md](../map/CORRECTIONS.md). Hill Road is two 6.5 m one-way carriageways. Streets are clipped to the mapped area: building footprints + 45 m, closed by 20 m |
| Sidewalk | Derived | 1.6 m kerbs along secondary and tertiary roads, minus carriageway, buildings and footways; raised 0.15 m |
| Footways | OSM footway, path and steps | Their own width, cut out of the carriageway |
| Open spaces | `open-spaces-landmarks.json` | Grounds, pitches, gardens, cemeteries and campuses as flat patches, layered by kind |
| Grass | `grass.py` → `grass.json` | **osm:** explicit OSM grass (turf on the two pitches, lawn on gardens). **rule:** the open land of each role (campus, cemetery, T1/T3/T9 plots, a few T4 lawns) gets a role prior. **study:** that prior is confirmed by the green share of the Google screenshot mosaic per parcel × 8 m cell. The mosaic only votes; edges always come from OSM parcels, buildings and streets. Maidans, pitches with earth, verges and T2/T5–T8 plots get none. The Vaidya maidan is bare earth per sv05–07 |
| Walls | Same | 1.8 m boundary walls around schools, hospital, cemeteries, grounds, worship and studio plots ≥ 300 m²; 3 m fences around pitches. Cut at road mouths and building faces |
| Buildings | OSM footprints + typology | Extruded to the typology height. Flat roofs over 30 m² get a 0.9 m parapet. T1 cottages get 3.4 m walls under a 1.9 m gable over the minimum rotated rectangle, with a 0.45 m overhang |
| Landmarks | Typology T9 | Schools and convent 12.2 m. Mosque 8 m with an 18 m minaret. Grotto 3.2 m. Substation 6 m. St Peter's and St Andrew's come from the photo kits (next row) |
| Photo kits | `kits.py` → `kits.json`, from Street View study photos | Boxes, roofs, cylinders, domes, beams and polygons per landmark. Each carries `provenance: photo-inferred` and a note. They can replace an OSM building, drop a generated extra, and clear OSM-derived walls or study trees inside given rings. See [Landmark kits](#landmark-kits-photo-informed) |
| Traffic signals | OSM `highway=traffic_signals` | 3.6 m pole with a 3-aspect head on the kerb beside each node (8) |
| Crosses / shrines | Typology wayside crosses | 1.1 m plinth with a 3.6 m cross, or a 2.4 m shrine box |
| Trees | `trees-study.json` (study only) | Dropped when the crown centre is under a roof. A trunk on the carriageway moves 0.6 m past the kerb. Crown base ≥ 4.8 m wherever the crown overhangs a road (review defect D5), 2.6 m elsewhere. Street-edge trees on Hill Road become 8–12 m palms |
| Street lights | **Rule-based proposal**; OSM has no `highway=street_lamp` here | See the next table |

### Street-light rule

| Street class | Spacing | Side | Pole |
|---|---|---|---|
| Secondary (Hill Road) | 30 m | both outer kerbs; the median side is skipped | 9 m |
| Tertiary | 32 m | staggered | 8 m |
| Residential / unclassified | 35 m | one side | 7 m |
| Living street | 30 m | one side | 6 m |
| Service | 40 m | one side | 6 m |
| Footway / gully / steps | 25 m | wall bracket | 4.5 m |

How lamps are adjusted:
- A lamp slides up to ±8 m along the street to clear buildings and junctions.
- It moves 2 m away from a tree trunk.
- No two lamps stand closer than 10 m.

This run placed 243 lamps:
- 80 were slid off buildings and 42 off junctions;
- 61 median-side positions were skipped on purpose;
- 12 were skipped for spacing;
- 13 had no valid spot.

### Greys (target display values)

| Element | Grey | Element | Grey |
|---|---|---|---|
| T9 landmark / institution | 0.95 | Carriageway | 0.20 |
| T5 tower | 0.84 | Sidewalk | 0.62 |
| T4 CHS block | 0.78 | Footway | 0.58 |
| T3 villa | 0.72 | Wall / fence | 0.68 |
| T1 tile cottage | 0.70 | Roof tile (gable) | 0.42 |
| T2 gaothan house | 0.66 | Ground | 0.46 |
| T6 shop-house | 0.60 | Pitch / playground | 0.36 |
| T7 informal, T8 shed | 0.55 | Garden / green | 0.33 |
| T10 construction | 0.50 | Tree canopy / trunk | 0.40 / 0.30 |
| Grass: turf | 0.30 | Grass: lawn / rough | 0.38 / 0.42 |

Materials use these values as linear albedo after gamma (v^2.2), and renders use the Standard view transform, so a value reads roughly as itself on screen. Sun and sky change the actual pixels.

## Landmark kits (photo-informed)

Each kit was modelled from the user's Street View photos, then a camera was posed to the photo's viewpoint and the render compared with the photo. Poses, compass headings, per-panel verdicts and open questions are in [STREET_VIEW_NOTES.md](../reference/street-view/STREET_VIEW_NOTES.md).

| Kit | Prims | What changed from the OSM greybox |
|---|---|---|
| St Peter's Church | 62 | Replaces OSM building 511064344 and the two generic towers. The façade is at the **east** end, facing the forecourt and Hill Road gate, with two domed towers (square shaft, octagonal drum, dome, lantern, cross). Nave eave 15 m with a 6 m gable, aisles 9 m, apse at the west |
| St Peter's hall | 32 | New, not in OSM. A long single-storey green hall on the Hill Road frontage, e 411–449, with a hipped corrugated roof. Its two-storey gabled wing is at the east end |
| St Peter's frontage | 409 | Low wall with cream piers and railing along Hill Road; small pedimented gate at e 409.5; palms, araucaria and bushes in the forecourt |
| St Andrew's Church | 35 | New: OSM has only the worship area. Nave e −176..−134, white baroque façade screen at the east end, belfry on its north side |
| St Andrew's gate and wall | 73 | White lettered arch with a saltire and iron gate, **recessed about 7 m** behind the St Paul Road frontage on a sloped apron between splayed lattice walls. Red wall with white lattice and chain-link above along the frontage |
| Vaidya Playground | 262 | Bare earth with no grass. About 2.2 m vertical-bar railing on the garden side, with a shrub bed, lamp poles and a brick perimeter path inside. Curving shrub island at the north end. Entrance frame with a red board, bins and a kiosk off Vaidya Marg |
| Traffic signals | 16 | From OSM nodes (see Method) |

Overrides applied in this build:
- 1 OSM building replaced;
- 2 generated towers dropped;
- 7 wall segments cleared (St Andrew's apron, Vaidya fence line and gate);
- 5 study trees cleared (Vaidya open ground);
- 9 kit flora trees added.

## Counts

| Item | Count |
|---|---|
| Buildings | 450 in `scene.json`: T4 172, T2 139, T3 58, T1 34, T6 22, T5 7, T9 7, T7 5, T8 3, T10 3. 449 are exported; St Peter's is replaced by its kit |
| Parapets | 399 |
| Landmark extras | 1 minaret (the two generic St Peter's towers are dropped for the kit) |
| Photo kits | 7 groups, 889 prims, 28 kit objects, 9 kit flora trees |
| Grass | 39,341 m² in 137 patches: lawn 35,267 m² (OSM 1,670, study 326, rule 33,271), turf 3,367 m² (OSM pitches), rough 707 m² |
| Trees | 514 (6 palms), 509 exported after 5 were cleared for the Vaidya ground. 56 dropped as under a roof, 34 trunks moved off the carriageway |
| Street lights | 243 |
| Crosses / shrines | 11 |
| Wall segments | 185 |
| Open spaces | 30 |
| Carriageway / sidewalk / footway | 43,986 / 8,961 / 1,904 m² |

## Validation (`validate.py`)

| Check | Result |
|---|---|
| Lamp inside a building | 0 |
| Pole lamp on the carriageway | 0 |
| Trunk on the carriageway or inside a building | 0 |
| Crown over a road with base < 4.5 m | 0 (13 found and fixed: the "over road" test now uses the crown edge, not the trunk) |
| Lamps closer than 10 m | 0 |
| Grass on the carriageway or under a building (> 0.5 m² + 1% per patch) | 0 |
| Kit tree on the carriageway or inside a kept building; camera inside a building; empty kit group | 0 |
| `.glb` re-import | 449 buildings, 509 trunks, 243 lamps, 11 shrines, 28 kit objects, 6 kit-flora trunks and 5 grass meshes. Matches `scene.json` minus the overrides recorded in `cameras.json` (`GLB_OK`) |

## Using it in Godot

Place `ranwar-greybox.glb` into a **separate test scene**; the axes already match the game (x/z metres, y up). Do not merge it into `prototype/` or replace the locked greybox. Promotion goes through [GREYBOX_LOCK.md](../../../GREYBOX_LOCK.md) and a human decision.

The model is a reference blockout. Before anything becomes collision or nav data:
- merge the buildings per block;
- use the typology kit meshes;
- instance trees and lamps with MultiMesh.

## Limits

- **Flat terrain.** Hill Road's real slope and the Ranwar steps are ignored. Add a height field before judging sight lines up Hill Road.
- **Heights are estimates.** Only 33 OSM ways carry `building:levels`. Everything else uses the type and area estimate from the typology, so the skyline is only indicative.
- **Landmark kits are photo-inferred.** St Peter's, St Andrew's and Vaidya now follow the Street View photos. Their remaining unknowns are listed in [STREET_VIEW_NOTES.md](../reference/street-view/STREET_VIEW_NOTES.md): St Peter's north tower and hall depth, St Andrew's gate recess and nave length, and the Vaidya entrance position. Other churches and institutions are still coarse typology massing. The cross-plan footprint labelled St Stanislaus is the school, per OSM.
- **Grass is a layer of priors.** Only the two pitches and three gardens are explicit in OSM. The rest is role rules checked against the study mosaic; confirm lawns on private plots on the walk.
- **Trees are study-only.** Positions come from screenshot crowns and set density, not exact trunks. Confirm the street-edge trees on the walk.
- **Lights are a proposal.** Check pole types, sides and spacing on site; the Hill Road median may carry its own poles.
- **Edges.** Streets stop 45 m beyond the last mapped footprint. The north side of Hill Road is mapped less densely than Ranwar.

---
Geometry © OpenStreetMap contributors, ODbL. The Google screenshots and Street View photos were used only as study references: for the tree layer, grass votes and landmark kit proportions. They were never traced, textured or redistributed.

Related: [TYPOLOGY.md](../typology/TYPOLOGY.md), [CORRECTIONS.md](../map/CORRECTIONS.md), [STREET_VIEW_NOTES.md](../reference/street-view/STREET_VIEW_NOTES.md), [HILL_ROAD_REFERENCE_PACKET.md](../../HILL_ROAD_REFERENCE_PACKET.md).
