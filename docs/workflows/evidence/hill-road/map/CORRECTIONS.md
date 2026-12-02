# Ranwar map: stitched imagery vs the game's reference — corrections

Status: **evidence + proposal only**. Nothing here edits tracked game files. Promoting any row into `prototype/world/` needs the signed greybox lock (`docs/workflows/GREYBOX_LOCK.md`) and a human decision.

## 1. What was compared

| Layer | Source | Date | Licence / use |
|---|---|---|---|
| **Game reference** | `assets/maps/reference/bandra-ranwar-modern-osm-2026-11-20/` (OSM snapshot, `candidate-layout.json`) + the geometry actually built in `prototype/world/` (`phase1_world.gd` roads/gully, `ranwar_building_footprints.gd` SITES/SETBACKS, `meena_hill_road.gd`, `bandra_landmarks.gd`, `bandra_facilities.gd`, `ranwar_district_edges.gd`, `layout.json`) | snapshot 2026-11-20 | ODbL |
| **Stitched imagery** | 6 Google Maps screenshots (g1–g6) georeferenced and mosaicked: [google-mosaic.jpg](../reference/study-maps/google-mosaic.jpg), [overlay](../reference/study-maps/google-mosaic-osm-overlay.jpg) | screenshots supplied 2026 | **Study only.** Used to *check* alignment; never traced. No geometry below comes from it |
| **Wider OSM** | `osm/bandra-wide.osm` (Overpass mirror) | `osm_base` 2026-07-15 (older than the snapshot) | ODbL. Differences vs the snapshot are churn, not corrections |
| **Illustrated map** | MapaPlan Bandra map (`reference/study-maps/mapaplan-05-bandra.jpg`) | — | No licence; not to scale; orientation only |

Licence-clean detailed renders (ODbL): [bandra-ranwar-osm-detailed.png](bandra-ranwar-osm-detailed.png), [ranwar-core-osm-detailed.png](ranwar-core-osm-detailed.png).

### Georeferencing fit (`georef.json`)

| Image | Method | m/px | Fit |
|---|---|---|---|
| g3 St Roque | road-mask template match vs OSM raster | 0.409 | score 0.397 |
| g4 Hill Rd / Waroda | template match | 0.4253 (scale bar says 0.424) | score 0.525 |
| g5 Bazar / Boran | template match | 0.5357 | score 0.411 |
| g6 KC Marg | template match | 0.528 | score 0.477 |
| g1 overview | SIFT + RANSAC chain to g3–g6 | 0.9061 | 1,518 inliers, RMS 1.04 m |
| g2 BJ Road | SIFT chain to g1, g3 | 0.4404 | 704 inliers, RMS 0.91 m |

Mosaic: 2900×1240 px at 0.5 m/px, east −600…850 m, north −470…150 m around the game ORIGIN. It holds the whole snapshot bbox except about 10 m at its north edge, and most of the district EXTENT. The EXTENT's north-east corner falls outside the mosaic.

Visual evidence: [game-vs-imagery-district.jpg](compare/game-vs-imagery-district.jpg) · [side-by-side](compare/game-vs-imagery-side-by-side.jpg) · [coverage](compare/coverage.jpg) · crops [Hill Rd](compare/crop-hill-road.jpg), [Waroda E–D](compare/crop-waroda-E-D.jpg), [Chapel / C](compare/crop-chapel-C.jpg) · [survey candidates](compare/survey-candidates.jpg). All numbers: [compare.json](compare/compare.json).

## 2. Verdict in one paragraph

The game's reference is accurate where it copies OSM: anchors A–F, Meena, 23 of 38 building footprints and the Nagrana gully are within 0–1 m of OSM, and the cyan game roads sit on the imagery roads. The corrections come from places where the game **departs from OSM on purpose** (wider roads, then pushing 15 buildings back to make room) or **simplifies** it (one carriageway for a dual Hill Road, polylines up to 2.9 m off). The imagery agrees with OSM, not with those departures.

## 3. Corrections table

D = deliberate design choice, E = error or simplification. "Source allowed" is where the fix may legally come from.

| # | Item | Game reference today | OSM + stitched imagery | Delta | D/E | Recommended correction | Source allowed |
|---|---|---|---|---|---|---|---|
| C1 | **Hill Road carriageways** | One 14 m road on the southern one-way carriageway (way 1053511374) | Two one-way secondary carriageways (1053511374 + 31152564, plus 552505788/789) with centrelines **7.5 m apart** (median). Building faces are 27.3 m apart (median) | Road centre is **~3.75 m south** of the true midline. South faces are 8.4 m from the game centre (p10 4.2 m), so the 14 m road + 2.3 m footway hits buildings. From the true midline the faces are symmetric (13.4 / 12.4 m) | E (review D1) | Keep about 14 m of asphalt but **recentre it on the midline**: two 6.5 m carriageways with a ~1 m median, both one-way, footways outside. Re-check the arrival stop and the r02/s-camera positions after the shift | OSM |
| C2 | **Road widths** | Hill 14, St Peter's 10, Waroda E 8, Waroda W 8 m (+2.3 m footways) | OSM has no width tags. Narrowest wall-to-wall corridor (p10): Waroda E **5.5 m**, Waroda W **5.9 m**, St Peter's 15.7 m. Google's cartographic road band is ~5 m on Waroda/St Peter's, 7.5 m per Hill Rd carriageway (indicative only) | Waroda: an 8 m road + footways needs 12.6 m, so it cannot fit the real lane without moving buildings | D | Decide (open question): **A** keep the gameplay width and the setbacks (C4), documented as a deliberate deviation; or **B** authentic Ranwar: Waroda 5.5–6 m shared-surface lane with no separate footway, St Peter's 7 m, and the setbacks removed. Widths in `street-network.json` follow B as proposed values, flagged "verify by survey" | Field survey / OSM `width` once tagged |
| C3 | **Polyline simplification** | Roads are simplified OSM nodes (Hill uses 14 of 32 nodes in its section) | Full OSM node chains | Max off-line: Waroda E **2.92 m**, Waroda W 1.29, Hill 1.23, St Peter's 0.35 m. Imagery centre offset: median ≤1.25 m, p90 2.3–9.5 m (p90 on Hill/St Peter's is the other carriageway or junction mouths) | E | Re-export with all OSM nodes (≤0.5 m tolerance); Waroda E first | OSM |
| C4 | **15 building setbacks** | `SETBACKS` move 10 Waroda south-side buildings 3.7–6.5 m south (Tony Stores 6.5, 545339675 6.2, Bharmal House 5.1, 792086691 5.1 SE, 1421889469 4.6, four at 4.2, 1421889467 3.7) and 5 north-side 3.0–4.6 m north (DS Building 4.6, Vasudev 4.2, 792086728 4.2, 792086727 3.5, 792086726 3.0) | Imagery roofs and OSM polygons agree (raw SITES polygons match the snapshot within 0.01 m). On Waroda, OSM puts building faces only 1.7–2.8 m from the centreline | IoU vs OSM 0.02–0.62 for these 15; the other 23 are 0.99–1.0 | D (follows from C2) | Option A: keep, and list each in a "deliberate deviation" table in the greybox lock. Option B: drop all 15 once Waroda is narrowed | — |
| C5 | **Building heights** | Default 6.1 m (2 floors) unless authored | OSM `building:levels` where tagged (e.g. Everest 20 → ~61 m, Manek Manor 10 → ~30.5 m) | Tall towers render as 2-storey blocks | E | Height = levels × 3.05 m where tagged; keep the authored 6.1 m only where untagged; check silhouettes against ref photos | OSM |
| C6 | **Nagrana gully** | 70.5 m footway | OSM 31217220 (paving_stones, no width) | Max 1.01 m | OK | None (optionally densify) | OSM |
| C7 | **Anchors A–F** | `candidate-layout.json` / `layout.json` | Same OSM nodes in snapshot and mirror | 0.00–0.01 m | OK | None | — |
| C8 | **Meena** | `meena_hill_road.gd` polygon | OSM 255362104 | IoU 1.0 | OK | None | — |
| C9 | **Landmark points** | St Peter's on the OSM centroid. Holy Family Hospital point inside OSM 31213763 but 20.6 m from its centroid. `WARODA_CROSS` 1.33 m from the Waroda way, 26.1 m from E | Same | — | OK | Fine as entrance-style points. Optional: snap HFH to its gate | OSM |
| C10 | **Arrival bus stop** | `bandra_facilities.gd` ARRIVAL (St Peter's Church stop) is 2.5 m from the game carriageway centre (inside the 14 m road surface) and 8.3 m from the other carriageway | **No `bus_stop` node** in the snapshot or the wider OSM. Google shows stop icons along Hill Rd (study only; cannot be copied) | Unverifiable from licensed data | E (placement) | Field-survey the stop (or add it to OSM yourself from a visit), then place it on the kerb after C1 | Field survey |
| C11 | **Unmodelled named streets** in the district EXTENT | Only Hill, St Peter's, Waroda E/W and the gully are built; Chapel Rd and Bazar Rd are stubs | Length inside the EXTENT: Hill Rd 2nd carriageway 708 m (all Hill ways), **Chapel Rd 329 m** (oneway), **St Roque Rd 262 m**, **Veronica Rd 257 m** (oneway), **Veronica Street 195 m** (oneway), Manuel Gonsalves Rd 193 m, **Somnath Lane 128 m**, St. Paul Rd 120 m, St. Andrews Rd 107 m, Bazar Rd 82 m, Gen. A. K. Vaidya Marg 73 m, **Church Street 72 m** (living street), Chimbai Rd 62 m | 73 OSM highways with ≥15 m inside the EXTENT are missing (named ones plus residential, service roads and footways) | E (scope) | Add in priority order: Chapel Rd → Church Street → Veronica Rd → Veronica Street → Somnath Lane → St Roque Rd → Bazar Rd. Minor service lanes go in as blocked or decorative mouths | OSM |
| C12 | **Imagery-only lanes** | — | 6 grey-band candidates more than 8 m from any OSM way (S01–S06 in [survey-candidates.jpg](compare/survey-candidates.jpg)): S01 north of Hill Rd near Somnath Lane (35×11 m, likely a forecourt), S02/S03 compound driveways north of Hill Rd, S04 east of St Peter's Rd, S05 between St Roque Rd and Waroda, S06 at the south-west edge | Not in OSM | — | **Field-survey list only.** Never add from imagery. If confirmed on site, map them in OSM first, then re-export | Field survey → OSM |
| C13 | **Coverage gaps** | District EXTENT `Rect2(-108,-584,394,678)` | Mosaic cuts ~10 m at the snapshot's north edge; the EXTENT's NE corner is outside the mosaic | — | — | Capture one more screenshot north-east of St Peter's / Hill Rd if imagery checks are needed there | — |
| C14 | **Snapshot vs mirror churn** | Snapshot 2026-11-20 | Mirror 2026-07-15 (older): highways 221 vs 212 (11 only in the snapshot, 2 only in the mirror, 10 geometry and 44 tag changes; splits on Chapel Rd, KC Marg, Rebello); buildings 539 vs 538, 8 tag changes | — | — | **Keep the snapshot** as the source of truth. Refresh only by deliberately re-fetching a newer snapshot | OSM |

## 4. Recreated street network (proposal)

`street_network.py` → [street-network.json](street-network.json) + [street-network-preview.png](street-network-preview.png).

- 109 OSM ways inside the district EXTENT + 25 m, in engine XZ (and lon/lat), from the **game's snapshot**:
  - 5 modelled (geometry to densify, C3);
  - 3 second-carriageway (C1);
  - 19 named streets (C11);
  - 67 minor streets;
  - 15 footpaths.
- Each way has `status`, `oneway`, `surface`, `proposed_width_m` and `width_source` ("class default (verify by survey)" unless OSM has `width`/`lanes`), plus the current `game_width_m`.
- Class defaults (m): secondary 6.5 per carriageway, tertiary 6.0, residential 5.0, living street 4.0, service 3.5, footway 1.8, steps 1.5. Waroda E/W are set to 6.0 and St Peter's Rd to 7.0. These widths are option B of C2 and need a human decision.

## 5. Open decisions for you

1. C1: recentre Hill Road on the true midline as two carriageways? (Recommended; it also resolves review defect D1 and the D3 footway pinch on the south side.)
2. C2/C4: gameplay-wide Waroda with setbacks (A), or authentic 5.5–6 m lanes without setbacks (B)?
3. C5: take OSM levels for tagged towers (Everest, Manek Manor …)?
4. C10/C12: will a field visit confirm the bus stop and the S01–S06 lanes?
5. C11: which missing streets belong to the playable slice, and which are only dressing or blocked mouths?

## 6. Reproduce

```powershell
$ev = "docs\workflows\evidence\hill-road"
uv run --no-project --with opencv-python-headless --with numpy python -X utf8 "$ev\map\georef.py"
uv run --no-project --with opencv-python-headless --with numpy python -X utf8 "$ev\map\georef_chain.py"
uv run --no-project --with opencv-python-headless --with numpy python -X utf8 "$ev\map\stitch_mosaic.py"
uv run --no-project --with matplotlib --with numpy python -X utf8 "$ev\map\osm_detailed_map.py"
uv run --no-project --with opencv-python-headless --with numpy python -X utf8 "$ev\map\compare_reference.py"
uv run --no-project --with opencv-python-headless --with numpy python -X utf8 "$ev\map\compare_corridors.py"
uv run --no-project --with opencv-python-headless --with numpy python -X utf8 "$ev\map\survey_candidates.py"
uv run --no-project --with opencv-python-headless --with numpy --with matplotlib python -X utf8 "$ev\map\street_network.py"
```

Attribution: map data © OpenStreetMap contributors, ODbL 1.0. Google screenshots and the MapaPlan map are third-party, study-only, never distributed and never traced.
