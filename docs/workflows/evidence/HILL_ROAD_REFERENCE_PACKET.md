# Hill Road route: reference packet

Prepared by the `amg-reference-scout` pass on 2026-11-24 against commit `339b1b2` plus the existing local changes. This is local evidence for [greybox lock](../GREYBOX_LOCK.md) rows 1 and 2. It does not lock anything. The [phase tracker](../../PHASE_PROGRESS.md) owns the result, and a human signs the lock.

Route: the [realism brief's](../../../research/RANWAR_REALISM_EXECUTION.md) 200 m review walk. It runs from the BEST arrival past the occupied shop to the Hill Road mouth of Nagrana Lane (F), then about 38 m down the lane toward E.

## Method

- **Engine stations.** A headless probe, `.toolchain/agent-tools/hill_road_station_probe.gd`, builds `phase1_world.gd` and projects each anchor onto the Hill Road centerline the game itself uses (`_roads[0]`, six vertices, 507.38 m from A to B). It reports the station `s` from A and the signed offset (positive = east, the church side). Rerun from the repository root:
  `& .\.toolchain\godot-4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe --headless --path prototype --script (Resolve-Path .toolchain\agent-tools\hill_road_station_probe.gd).Path` (Godot resolves a relative `--script` path inside `res://`, so the path must be absolute)
- **Map cross-check.** The bundled [OSM snapshot of 20 November 2026](../../../assets/maps/reference/bandra-ranwar-modern-osm-2026-11-20/ATTRIBUTION.md) (ODbL) is reprojected with the same constants (`ORIGIN`, `EAST_METERS`, `NORTH_METERS`, `AXIS_FORWARD`).
- **Not used.** Street View and other Google data, per the [reference checklist](../../RANWAR_REFERENCE_CHECKLIST.md). No current ground-level photo set exists yet.

Provenance values: **measured** (field tape or laser, none yet), **map** (OSM or ChaloBEST geometry), **authored** (a typology choice in code).

## Anchors and stations

| Anchor | Engine XZ (m) | Hill Road station `s` / offset | Source and ID | Provenance |
| --- | --- | --- | --- | --- |
| A, Hill Rd × Waroda | (0.00, 0.00) | 0.00 / 0.00 | `layout.json` anchor A; projection origin | map |
| F, Nagrana mouth on Hill Rd | (17.25, −183.87) | 184.67 / 0.00 | OSM node 10242737039, way 31217220 (`highway=footway`, `paving_stones`) | map; layout anchor (17.28, −183.70) differs by 0.17 m |
| E, Nagrana mouth on Waroda | (79.96, −154.85) | lane start | OSM node 347181270 | map; layout anchor (79.92, −154.18) differs by 0.67 m |
| Nagrana Lane length | — | game 70.16 m, OSM 70.53 m | 5-vertex `GULLY_SOURCE` vs 7-node OSM way | map; game is 0.37 m short |
| Meena, 82 Hill Rd facade band | x −5.81, z −192.31 to −206.79 | ≈193 to 208 / ≈ −23.5 (west) | OSM way 255362104, 15 levels | map footprint; 45.75 m height authored at 3.05 m per level |
| Occupied shop threshold (Hill Road Tea Room) | (−0.69, −334.54) | 336.36 / −14.24 (west) | OSM way 360291657 (commercial building), edge 3 midpoint; shop name fictional | map footprint; door position authored |
| Shelter deck centre | (23.39, −343.92) | 344.31 / +10.35 | `StPetersStopPlatform` | authored |
| Arrival spawn | (21.03, −346.58), y 0.47 | 347.11 / +8.15 | `arrival_position()`: curb edge 7.0 m + half sidewalk | authored from the pin |
| BEST stop pin | (15.07, −347.34) | 348.21 / +2.25 | ChaloBEST stop 922, 19.05491 N 72.82935 E, [facilities](../../BANDRA_FACILITIES.md) | map; the pin falls in the carriageway, so the curb geometry is authored |
| St Peter's facade anchor | (27.50, −362.60) | ≈364 / ≈ +16 | OSM way 511064344; road-facing edge midpoint (21.9, −363.21) | map edge; 5.6 m setback authored |

**Route length.** Arrival to F along Hill Road is **162.44 m**, the brief's figure exactly. Adding 38 m of Nagrana gives the 200.4 m review route. The shop threshold is 10.75 m before the arrival, across the carriageway.

**Off-route.** The second walk-in shop (Chapel Corner Grocer, OSM way 357472313) sits at (161.73, −449.46) near anchor C. It is not part of this route.

## Dimensions

All values are authored. The OSM snapshot has no `width`, `sidewalk`, `kerb` or bus-stop tags on this stretch. Hill Road is `secondary`, one-way, lit and `maxspeed=30`, with a concrete or asphalt surface depending on the segment.

| Element | Value in game | Owner | Provenance | Notes |
| --- | --- | --- | --- | --- |
| Hill Road carriageway | 14.0 m | `phase1_world.gd` `ROAD_WIDTHS[0]` | authored | needs a field width at the stop and at F |
| Hill Road sidewalk width | 2.3 m | `SIDEWALK_WIDTH` | authored | `layout.json` `footway_width_m` is 2.4; decide which one owns the Hill Road footway |
| Sidewalk top (walkable) | 0.12 m | `SIDEWALK_HEIGHT` | authored | collision surface |
| Curb joint decals at the stop | 0.14 m | `ranwar_hill_road_ground.gd` `CURB_HEIGHT` | authored | 2 cm above the 0.12 m walkable top; check visually (rows 2 and 7) |
| Gutter | 0.027 m | `GUTTER_HEIGHT` | authored | |
| Nagrana paving height | 0.047 m | `ranwar_lane_finish.gd` | authored | |
| Nagrana footway strip | 2.4 m | `_build_gully()` | authored | the clear wall-to-wall width needs a field check |
| Bollard gap | 1.1 m | `layout.json` `footway_bollard_gap_m` | authored | bollards at F are unconfirmed |
| Shop door | 2.14 × 2.62 m | `ranwar_mapped_buildings.gd` | authored | |
| Shop room | 6.50 × 5.50 × 3.18 m | same | authored | |
| Tea Room threshold ramp | 0.13 → 0.0275 m over 5.12 m, 2.52 m wide | `_add_threshold_ramp` | authored | the plinth or step height needs a field check |
| Shutter frame / panel | 3.36 × 2.56 m / 3.09 m wide | `ranwar_hill_road_frontage.gd` | authored | compare with three real bays |
| Shelter deck | 5.0 × 2.30 × 0.12 m | `_build_arrival_stop()` | authored | |
| Shelter posts, bench, back | posts 2.5 m at ±2.08 m; seat 2.97 × 0.50 at 0.57 m; back 4.18 × 1.65 m | same | authored | |
| Arrival clear corridor | 1.80 × 8 m | `bandra_arrival_smoke.gd` | authored (tested) | |

## Gaps and the next field check

Collect these on one dated walk with a laser measure, a 1 m scale reference in frame, and rights-cleared photos logged in the [reference register](../../../assets/references/REFERENCE_REGISTER.md):

1. At the stop (s ≈ 344 to 348): kerb height on both sides, clear footway width, the shelter footprint and its offset from the real pin.
2. At the Tea Room frontage (s ≈ 336, west): step or plinth height, door width, and the shutter widths of three neighbouring bays.
3. At F (s ≈ 185): Hill Road width, kerb height, whether bollards exist and their gap, and Nagrana's clear width at the mouth.
4. 38 m into Nagrana: clear width, drain and edge detail, and wall height to the first opening.
5. At Meena (s ≈ 193 to 208, west): one horizontal span on the frontage and the compound gate line. OSM shows gates between x −5 and +4 and z −190 and −238.
6. St Peter's approach: the setback from the sidewalk and one surveyed span.

Real business names in the snapshot serve only as a guide to frontage rhythm and are not reproduced in the game.

Map comparison: [hill-road/map/CORRECTIONS.md](hill-road/map/CORRECTIONS.md) compares the game's reference geometry with a stitched, study-only imagery mosaic and with OSM. It lists the corrections (C1–C14), the open decisions, and the OSM-only street network proposal ([street-network.json](hill-road/map/street-network.json)). The arrival bus stop (C10) and the imagery-only lanes S01–S06 (C12) belong on this walk's list.

Building typology: [hill-road/typology/TYPOLOGY.md](hill-road/typology/TYPOLOGY.md) classifies every footprint into ten buildable types (tile cottage, gaothan house, villa, CHS block, tower, shop-house, informal, shed, landmark, construction), with facing, setting, landmarks, play grounds and study-only tree guidance. Its open questions (Libra Tower height, mosque façade, the T7 zone, hero-street cottages) belong on this walk's list too.

Greyscale district map: [hill-road/greybox-map/GREYBOX_MAP.md](hill-road/greybox-map/GREYBOX_MAP.md) builds all 450 footprints, streets, open spaces, walls, landmarks, study-only trees and a rule-based street-light proposal into a grey 3D model (`ranwar-greybox.glb`, in game x/z), with annotated top-down and street-level renders. On the walk, check the proposed lamp sides and spacing and the street-edge trees.

## Provisional verdicts

| Lock row | Verdict | Reason |
| --- | --- | --- |
| 1, anchor stations and route length | **Pass against the map; field confirmation pending** | Every route anchor is within 0.7 m of its OSM or layout source, and the arrival-to-F length matches the brief at 162.44 m. Setbacks for the spawn, the shelter and St Peter's are recorded above. No field measurement exists yet. |
| 2, dimensions | **Pending** | Every dimension is authored. Either measure the six items above or record each value as a typology choice with a waiver. Settle the 2.3 m vs 2.4 m footway and the curb decal height first. |

## Baseline smoke evidence (rows 3 to 5)

Run 2026-11-27 17:40 local, commit `339b1b2` plus existing local changes, Godot 4.7.2 headless at fixed 60 FPS, Windows dev machine. The tracked tree was unchanged after the run. Raw log: the session file `greybox_baseline.log`.

| Smoke | Result | Rows it supports |
| --- | --- | --- |
| `bandra_arrival_smoke` | 9 checks, 0 failures | 3: spawn on solid pavement, 1.80 × 8 m clear corridor, shelter collision |
| `phase1_smoke` | 102 checks, 0 failures | 3, 4: locomotion, curbs, ramps, all four vehicle families, exit clearance |
| `ranwar_parcel_playtest` | 65 checks, 0 failures | 3, 5: title-to-delivery loop, checkpoint reload, shortcut both directions |
| `hill_road_ledger_playtest` | 30 checks, 0 failures | 5: walk-up handoffs at the mapped shop thresholds |
| `mission_progress_smoke` | 39 checks, 0 failures | 5: checkpoint and receipt integrity (stderr lines are its deliberate failure injections) |

Still needed before rows 3 to 9 can pass: a normal-speed walk capture from the stop to F and 38 m into Nagrana (3), per-family drive captures in both directions (4), a manual mission pass (5), matched camera stills at each anchor (6), a collision overlay capture (7), a greybox frame-time summary on the target device class (8), and Godot and Unreal side-by-side anchor stills (9).
