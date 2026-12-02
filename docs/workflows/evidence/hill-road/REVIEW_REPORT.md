# Hill Road review: recreated model vs the layout images (QA)

Reviewer: amg-qa-playtest. This review verifies and reports only. No source, asset, tool or tracker file was changed. Everything it wrote is under `review/` plus this file, all git-ignored.

## Build identity and evidence type
- **Engine:** Godot 4.7.2-stable (`.toolchain/godot-4.7.2-stable`), world `prototype/world/phase1_world.gd`. Layer 5 is L4 plus `hill_road_reference_dressing.gd` (seed 20261127).
- **Adapter:** Intel(R) Iris(R) Xe Graphics, OpenGL "3.3.0 - Build 32.0.101.7085", Compatibility renderer (from `capture/L*-timing.json`, confirmed by the rendered probe run).
- **Date:** 2026-11-27.
- **Evidence kinds**, kept apart:
  - *Headless:* the `review/dump_model.gd` L4 geometry dump, in `model_dump.json`.
  - *Rendered desktop:* the L5 dressing dump (`model_dump_l5.json`, 320x180 window) and the existing 1600x900 captures and timings.
  - *Data:* the OSM snapshot `bandra-ranwar-modern-osm-2026-11-20`.
- **No package or Android device result is claimed.**
- **Reproduce:**
  - `godot --headless --path prototype --script <abs>/review/dump_model.gd` gives the L4 dump.
  - The same command without `--headless`, plus `-- --l5`, gives the L5 dump.
  - Then, in `review/`, run `uv run --no-project --with pillow --with numpy python measure.py` (writes [metrics.json](review/metrics.json) and [plan-overlay.png](review/plan-overlay.png)) and `uv run --no-project --with pillow python sheets.py` (writes the side-by-side sheets).

## Verdict
**The recreated model maps to the layout images along the route spine, but not off it.**

On the spine (Hill Road, the BEST stop, Tea Room, the Nagrana footway and the Meena tower):
- Route anchors sit within 0.7 m of OSM.
- The arrival-to-F length is 162.43 m, matching the brief's 162.44 m.
- The model road follows the OSM *east* carriageway to within 0.23 m mean.
- Mapped OSM buildings match at a median IoU of 0.90.

Off the spine it does not match:
- OSM maps Hill Road as a **dual carriageway**. The model collapses it to one 14 m road on the east line.
- 23 placeholder frontage groups barely overlap OSM (median IoU 0.01).
- 18 OSM buildings and most side lanes are missing.
- The frame-wide footprint IoU is **0.34**.

Visually, L5 reads as a clean, sparse pastel suburb. The references show a dense, tree-covered, cluttered street, so fidelity scores 2–3 out of 5.

| Lock row ([GREYBOX_LOCK](../../GREYBOX_LOCK.md)) | QA verdict from this evidence |
|---|---|
| 1 Anchors and route length | **Pass against the map** (re-measured independently). The St Peter's front anchor is 5.6 m inside the OSM road edge and needs a recorded setback (D12). Field confirmation is still pending. |
| 2 Dimensions | **Pending.** OSM has no width tags. The 14 m single carriageway conflicts with the OSM dual carriageway (D1). The 2.3 m vs 2.4 m footway question is still open. L5 trunks cut the clear footway to 1.10–1.50 m (D3). |
| 3 Walk without snag or block | Not tested here (no walk capture). L5 trunks have **no collision**, so the walk passes through visible trunks (D3). |
| 6 Camera readability | L5 regresses s6 (a trunk 1.13 m from the station fills the frame) and places a trunk in the s1 walk line (D3, D4). |
| 7 Collision matches visuals | L5 dressing is visual-only (D3). Roof colliders sit 0.26 m below the visual roof caps (D13). |
| 8 Performance | **Desktop only.** L0–L5 are within budget on Iris Xe. The target class (Android) is unmeasured, so the row cannot pass on this evidence. |
| 4, 5, 9 | Out of scope for this review. |

## Quantitative match ([plan-overlay.png](review/plan-overlay.png), [metrics.json](review/metrics.json))
Footprints are compared on a 0.5 m raster in the capture `plan` frame (x −50..100, z −383.3..−116.7, 150 m tall). Model footprints are the up-facing top triangles of building and landmark nodes taller than 2.4 m. Two misrouted nodes are excluded: the St Peter's shade trees and the stop detail (D9).

| Metric | Value |
|---|---|
| Footprint IoU (model ∪ vs OSM ∪) | **0.34**. Precision 0.62 (model area on OSM), recall 0.43 (OSM area covered). Model area 6,842 m², OSM 9,725 m² |
| OSM buildings in frame: match ≥ 0.5 / partial / missing < 0.1 | 13 / 9 / 18 |
| Model groups: match / partial / extra | 13 / 10 / 17 |
| By model kind: median best IoU | Mapped OSM 0.90 (15 groups, 10 ≥ 0.5). Landmarks 0.67 (Meena 0.83, St Peter's 0.52). Placeholders **0.01** (23 groups, 15 with no counterpart) |
| Largest missing OSM buildings | Deja Vu 356 m², Joseph House 107 m², Raja House 100 m², June Blossoms (282 m², 46% in frame), St Stanislaus school (IoU 0.09), Milagres House |
| Mapped buildings with setback offsets | DS Building 4.51 m, 792086728 4.19 m, 792086727 3.37 m, 792086726 2.95 m (IoU 0.45–0.60) |
| Hill Road model centreline vs OSM midline (z −360..−150, 42 samples every 5 m) | **Mean 3.58 m, max 4.73 m.** All samples fall on the east side |
| vs OSM east carriageway (way 1053511374) | Mean 0.23 m, max 1.19 m (at z −199) |
| vs OSM west carriageway (way 31152564) | Mean 7.33 m. Its centre falls **outside** the model's 14 m asphalt at 27 of 42 samples |
| Carriageway width | Model: one 14.0 m road plus 2.3 m footways. OSM: two one-way carriageways (no width tags) with centreline separation 5.8–9.2 m (mean 7.5 m) |
| Nagrana footway, model vs OSM way 31217220 | Length 70.16 m vs 70.53 m. Offset mean 0.39 m, max 1.08 m. **F 0.17 m, E 0.67 m** |
| Waroda Road (west) | Mean 0.16 m, max 0.82 m |
| Other OSM ways in frame | 6 present. **18 missing**, including Somnath Lane, the residential/service compound lanes and 4 footways |
| Route length (arrival → F along the model centreline) | 162.43 m. Arrival lies 8.15 m from the centreline |

| Anchor | Model (x, z) | Reference | Distance |
|---|---|---|---|
| Arrival spawn | (21.02, −346.58) | OSM east carriageway | 8.2 m lateral, on the east footway |
| BEST stop pin | (15.07, −347.34) | ChaloBEST stop 922 | **0.59 m** |
| St Peter's front | (27.5, −362.6) | OSM church road-facing edge (21.9, −363.2) | **5.6 m** (church IoU 0.52, centroid 1.67 m) |
| Shelter deck | (23.39, −343.92) | | Lies inside the OSM church polygon 511064344 |
| Tea Room threshold | (−0.69, −334.54) | OSM way 360291657 edge | 0.00 m |
| F, Nagrana mouth | (17.25, −183.87) | OSM node 10242737039 | 0.17 m |
| E, Nagrana end | (79.96, −154.85) | OSM node 347181270 | 0.67 m |
| Meena footprint | centroid (−16.85, −199.43) | OSM way 255362104 | 0.22 m, IoU 0.83 |
| HFH roof camera (r02) | (47.28, −125.94) | HFH area 31213763 | **56.4 m** away. It is east of Hill Road, while HFH is west. No OSM or model building is under it |

## Visual matched-frame review
Sheets:
- [side-by-side-roofscape](review/side-by-side-roofscape.png): ref02–05 vs L5 r02/aerial/plan and L4 r02.
- [side-by-side-street](review/side-by-side-street.png): ref08–10 vs L5 s1/s2/s4.
- [side-by-side-church](review/side-by-side-church.png): ref01/06/07 vs L5 r01/s3/s6.
- The layer strips are in `sheets/layers-*.png`.

**L0 → L5:** the layout is identical at every view. L5 only adds trees, tanks and tarps, which confirms the pass was non-destructive.

Scores are 1 (no match) to 5 (matches), in the order **massing / street section / materials and colour / vegetation / clutter and life / lighting**.

| View (reference) | Scores | One-line justification |
|---|---|---|
| plan (osm-plan, ref03–05) | 2/2/3/2/1/3 | IoU 0.34; single road with no median; uniform sand between plots; two even tree rows vs a continuous canopy |
| aerial (ref03–05) | 2/2/3/2/2/3 | Sparse boxes on empty sand vs a dense continuous roofscape; tile roofs and pastels are right; tanks and tarps help, but no parapets, stair rooms or wires |
| r02 (ref02) | 2/2/3/2/1/3 | The camera sits on the wrong side, so Hill Road runs at the frame edge over empty ground; ref02 has a centred road under a dense canopy, cars and 4–7 storey blocks |
| r01 (ref01) | 3/–/3/3/2/3 | The arch and flanking towers read. The façade is one big flat blue arch, where ref01 has an entablature, rose window and square towers. Palms are present |
| s3 (ref01) | 3/2/3/3/1/3 | The church set-back reads; it stands in a sandy void with no compound wall; L5 adds a trunk 2.1 m from the station |
| s1 (ref08) | 3/3/3/3/1/3 | Paver footway, kerb and shelter are good; no stalls, people or signage spill; an L5 trunk stands in the walk line 6.2 m ahead |
| s2 (ref08, ref09) | 3/3/3/2/1/3 | The plaster and stone frontage and sign are fine; no tarps, bikes, posters or awnings at street level |
| s4 (ref10) | 2/2/3/3/1/3 | Sandy gaps around F where OSM has Wahedna and Deja Vu; generic broadleaf, no coconut palm |
| s5 (no direct ref; ref06/07 typology) | 3/3/3/2/1/3 | Lane walls and drain read; no balconies, wires or doors on the lane |
| s6 (Meena) | 3/2/3/1/1/3 | The tower massing matches (IoU 0.83, h 45.8 m), but at L5 a trunk and crown fill about 40% of the frame |

## Defects
Severity: S1 blocker, S2 major, S3 minor, S4 cosmetic.

| ID | Sev | Defect | Evidence | Owner | Next settling check |
|---|---|---|---|---|---|
| D1 | S2 | Hill Road is one 14 m carriageway on the OSM east line. OSM is a dual carriageway (separation 5.8–9.2 m). Midline offset is 3.58 / 4.73 m, and the west carriageway centre is outside the model asphalt at 27/42 samples | [plan-overlay](review/plan-overlay.png), `metrics.json` `hill_road` | amg-world-layout | Human decision (Q1), then re-run `measure.py`. Target: ≤ 1 m to the chosen reference, with any median recorded in lock row 2 |
| D2 | S2 | Placeholder frontages do not follow OSM: 23 groups at median IoU 0.01, 17 model extras, 18 OSM buildings missing. Frame IoU is 0.34 | [plan-overlay](review/plan-overlay.png) (orange = missing, filled cyan = extra) | amg-world-layout | Fit frontages to OSM ways or record a typology waiver, then re-run `measure.py`. Agree an IoU target (Q2) |
| D3 | S2 | L5 trunks are on the footway with **no collision**. All 72 leave < 1.8 m clear and 22 leave < 1.2 m (minimum 1.10 m, median 1.25 m; back side 0.25–0.69 m). One trunk stands in the s1 walk line 6.2 m from the arrival | [street sheet](review/side-by-side-street.png), `dressing.trunk_rows` | amg-environment-art | Set a clear-width rule (Q3). Move trunks to ≥ 1.8 m clear or into tree pits at the kerb. Add collision or keep them off the walk line. Re-run `measure.py` and a walk capture (lock row 3) |
| D4 | S3 | A trunk 1.13 m from the s6-meena station blocks the matched still (about 40% of the frame). A trunk sits 2.1 m from s3. Keep-outs omit the camera and viewpoint stations | `sheets/layers-s6-meena.png`, `dressing.trunks_near_capture_stations` | amg-environment-art | Add station keep-outs (≥ 4 m), then re-capture L5 s3/s6 |
| D5 | S3 | Crowns dip into the bus envelope. 7 route blobs are below 4.75 m over the carriageway (lowest 2.46 m at the kerb, z ≈ −212; they reach up to 3.4 m in). There is no collision, so buses pass through foliage | `metrics.json` `dressing` | amg-environment-art | Clamp crown bottoms to ≥ 4.75 m inside the carriageway plus 0.5 m, then re-run `measure.py` |
| D6 | S3 | The r02 camera from the ref02 EXIF falls east of Hill Road, 56.4 m from HFH (which is west), with no building under it. It looks toward −Z (B) while the code comment says "toward A". The matched frame cannot match ref02 | [roofscape sheet](review/side-by-side-roofscape.png), `anchors` | tooling (capture) + reference | Confirm the HFH 6th-floor position and heading (Q4), update the view, re-capture r02 |
| D7 | S3 | L5 adds about 88k primitives to every view: r01 goes from 14.7k to 99.9k primitives and from 10 to 21 draw calls. Each MultiMesh is one AABB, so there is no culling. The desktop budget passes; mobile is unmeasured | `capture/L4-timing.json`, `L5-timing.json` | amg-environment-art | Chunk the MultiMeshes per tile and LOD the crowns. Run on an Android device before any art lock (lock row 8) |
| D8 | S4 | The dressing `verify()` under `--headless` reports 72/72 false violations, because the dummy renderer stores identity MultiMesh transforms. The rendered run reports 0 | [model_dump_l5_headless.json](review/model_dump_l5_headless.json) vs [model_dump_l5.json](review/model_dump_l5.json) | tooling | Make `verify()` read the placement arrays, or refuse to run headless |
| D9 | S4 | The capture role classifier tags the St Peter's shade trees and stop detail as "building". ART_LAYER_PASS also reports the ground slab, forecourt and a building next to St Peter's as "prop" | `metrics.json` `footprint.excluded_role_building_not_building` | tooling | Use explicit node groups or metadata for roles, then re-run the captures |
| D10 | S4 | A tarp at (36.0, −306.3) is pierced by an existing roof prop, which shows through the tarp. No tarp sample is off its roof | [L5 crop](review/crop-L5-plan-tarp-z306.png) vs [L4 crop](review/crop-L4-plan-tarp-z306.png) | amg-environment-art | Add roof-prop AABBs to the tarp blockers, then re-capture the plan view |
| D11 | S3 | Large fidelity gaps against every reference: uniform sand ground, no compound walls or yards, no vehicles, people, stalls or wires, and one generic tree species | All sheets | amg-environment-art | Human priorities (Q5). Re-score the views after the next pass |
| D12 | S3 | The St Peter's model footprint is 750 m² vs 1,234 m² in OSM (IoU 0.52). The front anchor is 5.6 m from the OSM road edge, and the shelter deck lies inside the OSM church polygon | [plan-overlay](review/plan-overlay.png) | amg-world-layout | Check whether the OSM outline includes the forecourt. Record the setback in lock row 1 |
| D13 | S4 | Roof colliders sit 0.26 m (sometimes 0.4 m) below the visual roof caps. Tanks rest on the visual cap (0 floating among the 28 checkable against visual faces), but the raycast shows 37 "above collider" | `dressing.tank_rows` (`visual_gap` vs `gap_center`) | amg-world-layout | Decide whether roofs need matching colliders (only if roofs become reachable) |

**ART_LAYER_PASS claims, checked:**

| Claim | Result |
|---|---|
| Counts: 72 trees, 69 tanks, 17 tarps | Confirmed |
| Verify: 0 violations | Confirmed **rendered only** |
| 0 trunks on carriageway or in buildings | Confirmed independently: 0 / 0 |
| "No floating props" | Confirmed against visual faces |
| Budgets pass | Confirmed: L5 worst median 8.19 ms (s1), worst p95 23.52 ms (plan); L4 worst p95 25.49 ms (aerial) |
| "Trunk bases sit at the back of the footway" | **Inaccurate.** Bases sit 8.37–8.75 m from the centreline in the 7.0–9.3 m band, which leaves the walk side at 1.10–1.50 m |
| Tank on a tile-textured roof | Not independently re-located |

## Questions for the human
1. **Hill Road section:** model the OSM dual carriageway (two one-way roads and a median), or keep one 14 m road on the east line as a recorded authored choice? Whichever you choose, the west tree row must move: 16 route trunks sit within 0.3–2.8 m of the OSM west carriageway centre.
2. **Footprints:** should placeholders be fitted to OSM before façade art, and what IoU is the target, for example ≥ 0.7 per building on route frontages?
3. **Footway:** which clear width should be the rule (1.2 m or 1.8 m), and which footway width, 2.3 m or 2.4 m? Should street trees sit in kerb-side pits?
4. **r02 camera:** use the EXIF GPS, which is east of the road and not on HFH, or put the camera on the HFH 6th floor (west)? Should it face A or B?
5. **Priority of the gaps:** ground and compound walls, traffic and people, tree species (palms and gulmohar), or roof clutter?

## Licence note
- ref01–05 are Wikimedia Commons, CC BY-SA 4.0. They are **study references only, not for shipping**, and the sheets label them so.
- ref06–07 are CC BY 2.0, ref08 is CC0, and ref09–10 are CC BY 4.0. Credits are on each sheet.
- OSM data is © OpenStreetMap contributors, ODbL 1.0.
- Nothing was traced, sampled or shipped. All review outputs are QA evidence in git-ignored paths.
