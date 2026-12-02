# Handoff: Ranwar / Hill Road v1 area (for Codex to resume)

## Current checkout handoff · 1 December 2026

Start with the [area recreation workflow](AREA_RECREATION.md) and the [active map and build procedure](REPLACE_AREA_MODEL.md#current-v1-entry-and-recovery). The historical 28 November notes below record the earlier preview and integration decisions. Establish current status from the worktree and build receipts. Their old porcelain counts, opt-in default and tentative decision list apply to those earlier checkpoints.

- The installed Windows Development package uses `/Game/Ranwar/RanwarV1` and lives at `builds/local/unreal-windows/Windows/AamchiMumbaiUnreal.exe`. Its receipt SHA-256 is `0910d96b22f27020485bc4b79f03b87968defc4f766149a8b7134910149a6b83`. The shared compact GLB SHA-256 is `29b84500e0f3196b08c40c46d3e86608498b94c7933be62a7918197fe4b2d336`. Verify current bytes before reusing this dated proof. [Area build record](evidence/hill-road/greybox-map/layers/GAME_AREA_BUILD.md)
- Reuse named street and overhead cameras for the latest Shams Palace and Carmel gate frontage, and use separately logged on-foot and driving runs to check access and road ownership. The last installed package passed the normal smoke, 16 DX11 site captures and the 10.70 m Wanton House walk. The 1.10 m Carmel ground-floor recess is a photo-based estimate. The exported gate leaf clears the resulting wall by 1.16 m. [Playtest and evidence procedure](PLAYTEST.md)
- The outdoor electrical feeder pillar beside Carmel Gate No. 1 shares a generator with the editable and portable exports. Place `BP_MumbaiOutdoorElectricalFeederPillar` from `/Game/ModelLibrary/MumbaiOutdoorElectricalFeederPillar` for new locations. Unreal verified new instance numbers, duplication, a leading-zero override and persistence after reopening a level. [Asset design and reuse](ASSET_DESIGN.md)
- The patch-set base is `339b1b2c5c2c3a3d5848ccbcedea5b55f09392e6`. The corrected game-only ZIP SHA-256 is `5f5f43d971187c45779d80ff3c6aaa0d4a13a501cee315a7c12d7127e5ed0f3e`. An isolated checkout with only that archive compiled, cooked and passed `AamchiMumbai.Ranwar.Playable` on Unreal 5.8.4. It packaged both existing maps with RanwarV1 as the default. The packaged Ranwar v1 OSM notice matched the input file hash. [Patch archive workflow](GIT_AND_RELEASE.md#create-a-local-patch-archive) · [Game-only Windows test](UNREAL.md#package-from-the-game-zip)

## Historical handoff · 28 November 2026

Written 2026-11-28 09:05 IST at the end of a Copilot session. Read the repository's `AGENTS.md`, then [AREA_RECREATION.md](AREA_RECREATION.md) (the full method) and [area-recreation/PROMPTS.md](area-recreation/PROMPTS.md).

The [Codex continuation](#codex-continuation-28-november-2026) records the newer verification and deliverables.

### Rules

- At that checkpoint, the evidence files lived under the local-ignored `docs/workflows/` tree. The recorded Git porcelain baseline was 150 entries.
- Never commit or push from Windows (see `AGENTS.md`).
- The greybox lock is unsigned, so every layer is a non-destructive preview.
- Google, Street View, MapaPlan and user photos are study-only. OSM data is ODbL. Textures are CC0 or generated. No cloud generators.
- PowerShell 5 garbles UTF-8: use Python for text I/O.

**Paths**
- `HR` = `docs\workflows\evidence\hill-road`
- `LAY` = `HR\greybox-map\layers`

### Done

1. **Greybox L0** in `HR\greybox-map`; see `GREYBOX_MAP.md`, which now links to the layers.
2. **Layers L1–L5** in `LAY`, stacked by `build_layers.py`:

   | Module | Content |
   |---|---|
   | `L1_ground.py` | Ground surfaces |
   | `L2_facades.py` | Facades |
   | `L2_gates.py` | Gates |
   | `L3_props.py` | Props |
   | `L4_life.py` | Vehicles and people |
   | `L5_light.py` | Lighting |
   | `site_st_peters.json` | St Peter's playground site data |

   - The latest stacked day build is in `LAY\out\ranwar-L5.glb`, `stats-L5.json` and `out\L5\*.png`. Its totals: 1.925M triangles, 72 materials, draw-call proxy 4,100, 596 access points.
   - The night build is in `out\L5_night\`.
3. **Unreal 5.8 headless import** into the scratch project `C:\Suresh\Software\AMG-UE-Scratch`: 0 errors, 913 static meshes (Nanite), 2,473 actors. The report is `out\ue-L5.json`.
4. **Documents**
   - `LAY\LAYERS.md`: layer stats, Unreal results, access points, the St Peter's site and open issues.
   - `LAY\LAYER_REVIEW.md`: the first review plus a re-review. The re-review verdict is PASS WITH DEFECTS.
5. **Codex playbook:** `AREA_RECREATION.md`, `area-recreation\PROMPTS.md`, `area-recreation\tools\new_area.py` (scaffolder) and the skill `.agents\skills\amg-area-recreation\SKILL.md`.
6. **Cleanup:** the remote-node and local staging folders `MotionGraphics\projects\_scratch\amg-layers-*` were deleted.

### In flight when the session ended (verify first)

#### A. Gate fixes D17–D21 (a background agent was editing `L2_gates.py` and `L3_props.py`)

Defaults the orchestrator chose:

| Defect | Fix |
|---|---|
| D17 | Feed the kit gates into the wall-opening cutter. Kit gates must never be walled shut: St Peter's frontage at (12.24, −410.34) and the Vaidya kit gate at (307.07, −451.13). |
| D18 | Cut an internal `church_gate` in the wall shared by St Andrew's church (OSM ring 192598442) and the cemetery, on the line from the arch to the church door. Clear the wall from in front of the church door at (−55.83, 126.96). |
| D19 | L3 shifts trees out of gate aprons by at most 4 m (`L3_tree_408_peepal` stands in the St Andrew's arch). Each moved tree records `orig_xy`. |
| D20 | Build a 0.6 m plinth, not a 3 m wall, where L3 draws the St Peter's turf chain-link fence. |
| D21 | Register gaps ≥ 2.5 m as gates and close smaller ones. Leave the 73 m St Stanislaus frontage open; it is a user decision. |

To check:
1. Does `LAY\LAYER_REVIEW.md` end with "### Gate fixes after re-review (D17-D21)"?
2. Run `python -c "import ast;[ast.parse(open(f,encoding='utf-8').read()) for f in ['L2_gates.py','L3_props.py']]"` in `LAY`.
3. Run the data build from `HR`:
   ```
   blender -b --factory-startup --python greybox-map\layers\build_layers.py -- --upto=5 --tag=fixr2 --no-render --no-export
   ```
   Then run `LAY\review\access_audit.py` on `out\ranwar-fixr2.blend`.
   - Targets: 0 gates walled shut, 0 walled enclosures without an opening, St Andrew's enterable, no tree in a gate apron.
4. Rebuild the stack on a node from `HR`:
   ```
   powershell -File greybox-map\layers\remote_layer.ps1 -Upto 5 -Node xeon32 -Name g2 -Tag L5
   ```
   Rerun it with `-Collect` until it exits 0 (exit 4 means it is still running).
   - Render the night stack with `-Node epyc24 -Name g2n -Tag L5_night -Extra "--night --no-export"`.
   - View `out\L5\render-sv02_st_andrews_gate.png`, `render-st_peters_aerial.png` and `render-sv07_vaidya_fence_gate.png`.
5. Rerun the Unreal check. Set the environment variables `AMG_GLB=<LAY>\out\ranwar-L5.glb`, `AMG_TAG=L5` and `AMG_REPORT=<LAY>\out\ue-L5.json`, then run:
   ```
   UnrealEditor-Cmd.exe C:\Suresh\Software\AMG-UE-Scratch\AMGScratch.uproject -run=pythonscript -script="<LAY>\ue_import_check.py" -unattended -nullrhi -nosplash -nosound -stdout
   ```
   It takes about 4 minutes.
6. Update the numbers in `LAYERS.md`.
7. Delete the `fixr2` outputs, `__pycache__` and the `_scratch\amg-layers-*` staging folders.

#### B. Whole-city map: user request 2

The user wants the whole Mumbai city map, with this area marked **v1** and everything else marked **TBD / locked**.

- `docs\workflows\city-map\fetch_city.py` was written and run once; the result is under Open points, item 2. It writes `city-map\osm\<layer>.json` and `osm\FETCHED.json` for these layers: districts (relations 7964376 City and 7964375 Suburban), zones (admin_level 9), wards (admin_level 10/11 inside the districts), coast, roads (motorway to secondary), rail, water, parks and places.
- Overpass is flaky (502 errors and timeouts). The script retries. Rerun it for any missing layer with `python fetch_city.py <layer>`. If it fails, run it on a render node; see MotionGraphics `remote-render`.

Still to do:
1. **`city-map\areas.json`:** the status registry.
   - One entry per BMC ward, each with `status` set to `"TBD"` and `locked` set to true.
   - A v1 entry `ranwar-hill-road`, H/West ward, `"v1"`, holding the polygon below.
   - Fields: id, name, status (v1 / in-progress / TBD), locked, game_frame_bounds_xz, lonlat_polygon, evidence path, review verdict, date.
2. **`city-map\render_city_map.py`:**
   - Draw the districts, wards (labelled), coast, water, parks, rail and major roads.
   - Hatch every TBD ward grey and mark it LOCKED. Fill the v1 polygon in the hero colour, labelled "v1 Ranwar / Hill Road", with an inset zoom on Bandra.
   - Credit "© OpenStreetMap contributors, ODbL".
   - Output `city-map\mumbai-development-map.png` (and an SVG).
   - Use `uv run --no-project --with matplotlib --with shapely python ...`.
3. **`city-map\CITY_MAP.md`:** how to rebuild, the status legend, how to promote an area (TBD → in-progress → v1), and the ODbL note. Link it from `AREA_RECREATION.md` stage 0 and `docs\workflows\README.md`.

**v1 area**
- Game-frame bounds: x −205.87..382.48, z −681.16..180.42 (from `HR\greybox-map\scene.json` `bounds_xz`).
- Convert to lon/lat with the inverse of the game frame. Origin: lon 72.8260536, lat 19.0546940; a = 0.11401, b = 0.99347.
  ```
  e = a·x − b·z
  n = −b·x − a·z
  lon = 72.8260536 + e/105220
  lat = 19.0546940 + n/111320
  ```
- Use the four corners as a rotated box.

#### C. Replace the temporary area model with v1: user request 1, write instructions only

Write `docs\workflows\REPLACE_AREA_MODEL.md`. Facts gathered:

**Godot (`prototype/`, Godot 4.7.2)**
- `prototype/world/phase1_world.gd` builds the current temporary district procedurally in `_ready()`:
  - ground box and WorldBoundary collision;
  - roads from `ROAD_SOURCE` (4 OSM polylines) plus `ranwar_street_detail`, gully, recovery yard, St Peter's (`_build_st_peters`), Meena, arrival stop and Waroda cross;
  - `RanwarVisualChunks` backdrop;
  - `RanwarMappedBuildings` (facade kit, `building_entrances()`), `RoofProps`, frontages, vehicle bays, the boundary (`RanwarDistrictEdges`, `EXTENT` Rect2(−108, −584, 394, 678)) and markers.
- It uses the **same world frame** as v1: `ORIGIN` and `AXIS_FORWARD` (0.99347, 0.11401), with `_project()`. The GLB therefore drops in with **no transform**.

**Godot plan**
1. Gate first: lock signed, review without S1/S2, Godot frame-time p95 ≤ 33.3 ms at 720p Low and ≤ 2 GB on Iris Xe. The 4,100 draw-call proxy is the main risk. Merge L3 props per 100 m tile, use the L2 LOD1 (`lod_switch_m`=120 extras) and Godot visibility ranges.
2. Copy the GLB, split into per-tile scenes, to `prototype/world/areas/ranwar_v1/`. Mind the size: the GLB is 92 MB, so consider Git LFS or `builds/local`.
3. Add a loader `ranwar_v1_area.gd` behind a user argument `--area=v1`, keeping the old path as the default until acceptance. It should:
   - instance the tiles;
   - build collision: trimesh for buildings, walls and gates, keep the y=0 WorldBoundary, give kerbs boxes;
   - read glTF extras: scene `access_points` → `building_entrances()`; node extras `npc_role`, `spawn` and `heading_deg` → NPC spawns; `gate_kind` → gate interactables.
   - Headings use the Godot convention: 0 = −Z, 90 = −X.
4. Keep the gameplay systems that depend on `ROAD_SOURCE`: the lane graph, ambient traffic, spawn/vehicle bays, mission markers (`ST_PETERS_FRONT`, the arrival stop) and Pause→Map. Re-check them against the v1 road meshes.
5. Widen `RanwarDistrictEdges.EXTENT` to the v1 bounds.
6. Retire `RanwarMappedBuildings`, `RanwarVisualChunks`, the frontages and `RoofProps` only under the v1 flag.
7. Rerun the 22 tests in `prototype/tests`, especially `phase1_smoke`, `ranwar_building_smoke`, `ambient_traffic_smoke`, `visual_streaming_smoke`, `mission_progress_smoke` and `phase1_route_benchmark`.
8. Run the 9 rows of `GREYBOX_LOCK.md`.

**Unreal**
- Today's flow is in `unreal/ContentSource/RANWAR_STREET.md`: Godot exporters → `build_ranwar_exchange.py` → FBX sections → `unreal/Tools/create_ranwar_level.py` → `/Game/Ranwar/RanwarStreet`.
- For v1, Interchange-import the GLB into `/Game/Ranwar/V1` (proven by `ue_import_check.py`). Add a `create_ranwar_v1_level.py` that keeps the mission, bay and traffic registration but swaps the street FBX sections for v1. Don't overwrite the existing map; create `/Game/Ranwar/RanwarV1`.

**Both engines**
- Record the build in `docs/PHASE_PROGRESS.md`.
- Add credits: OSM ODbL and the CC0 textures in `docs/THIRD_PARTY.md`.
- Rollback = drop the flag.

### Open points (status at 09:51 IST)

| # | Item | State | Next action |
|---|---|---|---|
| 1 | Gate fixes D17-D21 | **Done at 09:50 IST**; the agent appended its report to `LAYER_REVIEW.md`. Audit: gates 30 to 36; walled-shut gates, sealed enclosures and blocked gate aprons all 0. L5 rebuilt on xeon32 in 227 s. Stats: 1,926,836 triangles, 72 materials, draw-call proxy 4,116. Still open: the St Stanislaus 73 m frontage (decision 5); 3 landmark doors facing a wall within 2 m at (-21.66,-484.91), (95.51,-352.25) and (100.16,-346.0); 13 blocked doors (D22); the MET gate facing a wall 2.8 m away across a lane. | Re-render L5_night, rerun the Unreal check, and update the counts in `LAYERS.md` (the 36 gates by kind are in `LAYER_REVIEW.md`). |
| 2 | City data fetch | **Partial.** Fetched (osm_base 2026-11-28): `districts` 2, `zones` 6, `coast` 86, `roads` 6,068. Failed after 6 retries (Overpass 502/504): `rail`, `water`, `parks`, `places`. `wards` returned **0 elements** from a stale mirror (base 2026-07-24), so the ward query itself may be wrong. | Run `python fetch_city.py rail water parks places` off-peak. For wards, first query BMC ward relations by name or tag (try `rel[boundary=administrative](area.a)` with no admin_level filter, and list `admin_level` and `name`). If OSM has no wards, use the 6 `Mumbai Zone` relations as the status units. |
| 3 | `city-map\areas.json`, `render_city_map.py`, `mumbai-development-map.png`, `CITY_MAP.md` | Not started. | Section B. |
| 4 | `REPLACE_AREA_MODEL.md` | Not started; the facts and plan are in section C. | Write it from section C. Only instructions; do not edit the game code. |
| 5 | Final stack refresh | `out\L5` and `ue-L5.json` predate the gate fixes. | After item 1: rebuild day and night on the nodes, rerun the Unreal check, update `LAYERS.md`. |
| 6 | Godot measurement | Not done. The 4,100 draw-call proxy (D24) is the top performance risk. | Load the GLB in a scratch scene or with the capture tool on the Iris Xe. The gate is p95 ≤ 33.3 ms at 720p Low and ≤ 2 GB. |
| 7 | Cleanup | Staging was clean at 08:45. | For a finished run, identify its exact temporary staging directory and check its location inside the approved scratch root before moving or deleting it. |
| 8 | User decisions | Open; 16 listed under *Decisions needed from the user*. | Ask the user. Don't change code for them until they answer, except the D18/D19/D20 defaults already applied. |

### Decisions needed from the user

Ask these in one form. Until the user answers, build with the **default**; record each answer in `LAYERS.md` and in the D-row it closes.

#### Area model (v1)

| # | Decision | Options | Default until answered | Closes |
|---|---|---|---|---|
| 1 | Side doors on 94 buildings (`SIDE_GAP` 5 m in `L2_facades.py`) | Keep all / only corner plots and T2/T4 shops / none (`SIDE_GAP=0`) | Keep all | D22 in part |
| 2 | St Peter's turf edge | 0.6 m plinth plus chain-link and green net / keep the 3 m solid wall | Plinth plus chain-link | D20 |
| 3 | St Andrew's church and cemetery | Own gate in the shared wall / merge them into one compound behind the arch | Own internal `church_gate` | D18 |
| 4 | Trees at entrances (16, including the peepal in the arch) | Move out of gate aprons (? 4 m) / keep them where OSM puts them | Move (? 4 m) | D19 |
| 5 | St Stanislaus Hill Road frontage (73 m, no wall) | Open in reality / walled with a gate | Leave open, flag in review | D21 |
| 6 | Far gates (up to 42 m from a road: Peace Heaven, `school_gate_13`, `playground_gate_18`) and 58 doors with no road or footway within 60 m | Accept / have L1 add footpaths / move doors to the nearest edge | Accept, list them | D23 |
| 7 | Open gardens (2 free-standing garden gates, Vaidya garden 28% walled) | Accept as open / wall them fully | Accept | ? |
| 8 | Night look at 19:00 | Light the St Peter's turf floodlights, add lane bracket lamps at the Ranwar core, add moon/sky fill (any mix) | Floodlights on, plus bracket lamps | D27 |
| 9 | Godot draw-call target (proxy 4,100) | Measure on the Iris Xe first / cap now (for example ? 1,500 through merging per tile) | Measure first | D24 |

#### Replacement into the game (section C)

| # | Decision | Options | Default until answered |
|---|---|---|---|
| 10 | How v1 enters Godot | Behind a `--area=v1` user argument, old district kept / replace `phase1_world.gd` building and visual chunks outright | Behind the flag |
| 11 | What v1 replaces in Godot | Only buildings, props and visual chunks (keep roads, lane graph, traffic, missions) / everything, including roads | Visual layers only |
| 12 | Play boundary | Widen `RanwarDistrictEdges.EXTENT` to the v1 bounds (x ?206..382, z ?681..180) / keep the current 394 ? 678 m | Widen |
| 13 | Unreal level | New `/Game/Ranwar/RanwarV1` next to `RanwarStreet` / overwrite `RanwarStreet` | New level |

#### City map (section B)

| # | Decision | Options | Default until answered |
|---|---|---|---|
| 14 | Status units for "TBD / locked" | BMC wards (if OSM has them) / the 6 Mumbai zones / a 1 km grid | Wards if found, else zones |
| 15 | Status wording | v1 (built) / TBD (planned next) / Locked (not planned) as three states, or only v1 and Locked | Three states |
| 16 | Next area after Ranwar/Hill Road | User picks (for example Bandstand, Chapel Road, Pali Hill) | Mark as TBD; ask |

### Final reply to the user should cover

The playbook, the entrance and gate counts (566 doors and 30 gates, then the after-fix numbers), the St Peter's playground, defect status, the decisions needed, plus the city map and the replacement instructions.

### Codex continuation, 28 November 2026

- The refreshed xeon32 day stack and epyc24 dusk stack each have 13 renders. The [layer record](evidence/hill-road/greybox-map/layers/LAYERS.md) includes current counts, timings and the selected day and dusk review. The [day audit](evidence/hill-road/greybox-map/layers/review/access-L5.json) verified 566 doors, 36 gates and zero blocked gate aprons, sealed walled enclosures or walled-shut gates. Thirteen blocked doors remain. The day identity check matched the transforms and mesh geometry of all 1,814 original greybox objects.
- The [Unreal 5.8.4 re-import](evidence/hill-road/greybox-map/layers/out/ue-L5.json) completed in a clean scratch project with zero errors and 33 warnings. The report has 915 Nanite-enabled meshes and 2,478 static-mesh actors. The replacement guide covers the facade LOD names flagged by Interchange.
- The [Godot scratch benchmark](evidence/hill-road/greybox-map/layers/review/godot-l5/GODOT_L5.md) loaded the preview at 720p Low and peaked at 706.2 MiB working set on Iris Xe. Three views missed 33.3 ms p95. The moving Hill Road camera measured 45.62 ms p95. D24 remains open at S2 and the area review remains **PASS WITH DEFECTS**.
- The [Mumbai development map](city-map/CITY_MAP.md) ships as [PNG](city-map/mumbai-development-map.png) and [SVG](city-map/mumbai-development-map.svg) alongside its [status registry](city-map/areas.json). It uses all 24 BMC ward polygons, with Ranwar / Hill Road the sole v1 footprint. The ward dataset comes from BMC via OpenCity and Bharatlas. The saved regional OSM extract supplies context layers that Overpass failed to complete. Stage 0 and the workflow index link to the map.
- The [replacement guide](REPLACE_AREA_MODEL.md) documents the opt-in Godot area, the sibling Unreal level, engine tests, credits and rollback. Both engine paths require the signed greybox lock and the remaining acceptance evidence.
- The 16 decisions above were sent to the user as one form. Their listed defaults remain provisional. St Stanislaus frontage, the blocked doors, the night-lighting choice and the next area remain open.
- The epyc24 and xeon32 render staging directories were removed. Windows blocked direct deletion of the local staging copy. It was moved out of MotionGraphics into the chat's temporary work directory. The checkout matched the exact 150-entry Git porcelain baseline.

### Playable replacement, 28 November 2026

- The user authorized the local game replacement and flagged missing building elements during integration. The installed shared pack at `prototype/world/areas/ranwar_v1/ranwar-v1.glb` has SHA-256 `2676b14e970b45e284790f2a7c1fdba16a82c686477ffa0e0e07163e8692a1c6`. The [runtime build receipt](evidence/hill-road/greybox-map/layers/GAME_AREA_BUILD.md) explains the visual clipping change, St Peter’s authored insets, exact gate placement and two exclusions within the existing practice yard.
- Godot normal Play selects v1. The repaired building and LOD checks passed 17 and 8 assertions. The full 21-waypoint 720p Low drive measured 17.49 ms p95 and 955 MiB peak working set on Iris Xe. The opening and ownership checks passed in v1 and legacy after the third BEST bay moved 0.65 m clear of the wall. Restore the old district for a session with `-- --area=legacy`.
- The local Godot Windows executable at `builds/local/Aamchi Mumbai Game.exe` passed packaged title startup. Its prior executable and receipt are archived at `builds/local/ranwar-v1-prior-godot/`.
- Unreal generated and set `/Game/Ranwar/RanwarV1` as the local project default. The corrected map passed the rendered DirectX 11 standalone parcel and ledger smoke. The engine retains the existing RanwarStreet asset for rollback. The earlier Windows payload is archived under `builds/local/unreal-ranwar-v1/prior-windows-development/`.
- Unreal’s 2,346-package full cook completed with zero errors. The staged Development executable loaded `RanwarV1` by default and passed `AamchiMumbai.Ranwar.Playable`. The verified package was promoted at `builds/local/unreal-windows/Windows/AamchiMumbaiUnreal.exe`. The promoted executable passed the same smoke rendered at 720p on DirectX 11 and Intel Iris Xe. It also passed the explicit `RanwarStreet` rollback smoke.
