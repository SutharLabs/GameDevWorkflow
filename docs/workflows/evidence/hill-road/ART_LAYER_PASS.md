# Hill Road art-layer pass (non-destructive preview)

## Build identity
- Godot 4.7.2-stable. The adapter reports **Intel(R) Iris(R) Xe Graphics** with API "3.3.0 - Build 32.0.101.7085" (from `capture/L*-timing.json`). Jolt physics.
- Capture: `.toolchain/agent-tools/hill_road_capture.gd`, 1600x900, rendered (not headless), vsync off, world frozen at 10:30 daylight, one render at a time.
- Date: 2026-11-27. Desktop numbers only; no Android device result is claimed.

## Waiver
- The Hill Road greybox lock (`docs/workflows/GREYBOX_LOCK.md`) is **unsigned** (rows pending field confirmation). The user instructed this pass anyway, so it is a **non-destructive preview**.
- No git-tracked file was changed. Locked dimensions, collision, mission positions and gameplay code are unchanged. Everything was written to git-ignored paths: `.toolchain/agent-tools/` and `docs/workflows/evidence/hill-road/`.
- `git status --porcelain | Measure-Object` reported **150** entries before and after the pass (the pre-existing baseline). Nothing was staged, committed or pushed.

## Per-layer results
Each timing cell is median ms / p95 ms / draw calls. The budget fails at a median above 16.7 ms or a p95 above 33 ms on any view. **No layer failed the budget.**

| View | L0 greybox | L1 | L2 | L3 | L4 | L5 |
|---|---|---|---|---|---|---|
| plan | 4.93/17.50/543 | 5.84/16.05/543 | 5.15/18.11/543 | 5.98/15.27/546 | 7.50/15.12/546 | 5.46/23.52/555 |
| aerial | 5.33/14.64/368 | 5.67/12.67/368 | 5.13/8.49/368 | 6.13/9.42/384 | 10.05/25.49/384 | 5.61/22.80/396 |
| s1-arrival | 6.96/9.27/413 | 6.43/10.68/413 | 6.65/9.67/413 | 6.70/12.34/428 | 8.78/15.85/428 | 8.19/17.72/440 |
| s2-tea-room | 3.32/13.07/52 | 3.73/14.38/52 | 3.17/11.30/52 | 4.73/15.74/53 | 4.46/19.14/53 | 5.68/21.15/65 |
| s3-st-peters | 6.53/14.33/199 | 4.12/9.76/199 | 3.57/13.27/199 | 4.96/16.46/203 | 6.17/16.86/203 | 5.05/20.71/215 |
| s4-nagrana-mouth | 6.63/14.79/260 | 3.39/10.88/260 | 3.48/9.47/260 | 4.68/9.62/262 | 5.85/21.80/262 | 4.73/18.83/274 |
| s5-nagrana-38m | 8.16/12.78/271 | 4.60/9.18/271 | 4.34/13.92/271 | 5.66/10.74/273 | 7.51/10.49/273 | 6.47/12.42/285 |
| s6-meena | 3.94/16.31/51 | 3.42/12.51/51 | 3.91/14.82/51 | 3.33/10.48/51 | 4.33/11.23/51 | 5.46/21.89/63 |
| r01-st-peters-photo | 4.16/15.15/10 | 3.40/13.22/10 | 4.16/14.07/10 | 2.96/9.94/10 | 4.58/19.68/10 | 3.94/15.52/21 |
| r02-hfh-rooftop | 6.96/12.37/447 | 5.51/13.08/447 | 6.58/10.69/447 | 7.17/10.01/454 | 9.58/17.36/454 | 6.57/23.20/466 |
| setup ms | 778 | 817 | 776 | 821 | 1388 | 844 (dressing apply 721) |

The p95 values are noisy run to run, by about ±10 ms on an integrated GPU. Medians are the stable signal.

| Layer | What it adds | Defects seen |
|---|---|---|
| L1 ground and road | Asphalt with cracks, centre dashes, gully grates, a brick-paver footway and a kerb | The big `GroundSurface` slab (1 m thick) is classified as a prop by the capture tool's AABB rule, so ground art only appears at L3. The BEST-shelter forecourt and the Nagrana gully walls are also classified as props. These are tool classification defects, not world defects. |
| L2 façades and materials | Pastel rendered walls, windows, balconies and awnings, clay-tile roofs on bungalows, textured towers. Façade kits and materials are baked together by the generators. | One building next to St Peter's stays grey until L3 because it is classified as a prop. Tower roofs read very dark in the plan view. Draw calls are identical to L0, because material overrides do not change batching. |
| L3 props and labels | Sandy ground, bilingual stop fascia (Hindi/English), labels, plants by the stop, and existing glb roof props on 6 OSM sites | The ground is a uniform sandy beige, unlike the references. Adds 3–16 draw calls. |
| L4 lighting | Fog and omni shop lamps | Fog washes out the ortho plan (camera at 300 m), which is a capture artifact. Shop lamps are not visible at 10:30. Costs +1.5 to +4.7 ms median. The aerial p95 of 25.5 ms is the highest pre-L5 value. |
| L5 reference dressing | Street trees, rooftop water tanks and monsoon tarps (see below) | One tank sits on a tile-textured flat roof (aerial view). Some crowns overhang the carriageway by design, matching ref02. Trunk bases sit at the back of the footway, so in s3 they read as standing on the verge. |

No z-fighting or floating props were seen in the viewed frames: plan, aerial, s1, s3, s4 and r02 at L5, plus plan, s1 and r02 at every layer.

## L5 reference dressing
- **Files:**
  - `.toolchain/agent-tools/hill_road_reference_dressing.gd` provides `static func apply(world) -> Dictionary` and an independent `verify(world)`.
  - `hill_road_capture.gd` clamps `--layer` to 0..5. Layer 5 is L4 plus `apply`, followed by `verify`. L0–L4 code paths are unchanged.
- **Determinism:** one `RandomNumberGenerator`, seed **20261127**. No time or unseeded randomness. Two L5 runs gave identical tree counts.
- **Materials:** 4 materials, each created once and shared. There are no per-instance materials.
  - Trunk brown.
  - Vertex-colour white, used for canopy, tanks and tarps.
  - Double-sided tarp material.
- **Nodes:** 4 `MultiMeshInstance3D` nodes under `HillRoadReferenceDressing`:
  - `StreetTreeTrunks`
  - `StreetTreeCanopy`, with per-instance greens
  - `RooftopWaterTanks`, with black and dark-blue instance colours
  - `MonsoonTarpaulins`
  - None of them has a collision shape.
- **Street trees: 72**, from 82 candidates.
  - Rejected candidates: 2 on the carriageway, 5 on drivable mesh, 1 at an entrance, 2 in keep-out zones.
  - 187 canopy blobs; trunks are 8–14 m tall with 6–10 m crowns.
  - Spacing is 12 ± 2 m along `world._roads[0]`. The trunk sits at half the road width plus 1.55 m (± 0.2 m), on the 2.3 m footway (`ROAD_WIDTHS[0]`, `SIDEWALK_WIDTH`).
  - Crowns lean toward the road and shrink to clear façades.
  - Keep-out zones: the BEST stop and shelter, the St Peter's door axis, the Tea Room threshold ±4 m, and Nagrana mouth F ±4 m.
  - Trunks are also rejected near building and landmark faces, walls, prop AABBs, `building_entrances()`, and the gully path.
- **Water tanks: 69**, on 49 of 93 flat roofs.
  - Each tank sits on the detected roof deck triangles, inset 1 m.
  - Each tank also avoids higher faces, existing roof props and tarps.
- **Tarps: 17**, on 84 low flat roofs (AABB top below 12 m), about 20%.
  - Each tarp is a sagging, tilted 6×6 blue grid aligned to the roof's tightest bounding axis.
  - Debugging fixes:
    - The roof-winding sign was wrong, which first gave 0 tanks.
    - The tarp axis came from the longest edge, which is a diagonal, which gave 0 tarps.
- **Verify: 0 violations** across all 72 trunks. Per check:
  - Analytic carriageway distance on all 4 roads: 0.
  - Drivable-strip box test: 0.
  - Physics cylinder overlap against solids: 0.
  - Keep-out zones: 0.
- **Cost versus L4:**
  - +12 draw calls per view: 4 MultiMeshes across the colour and shadow passes.
  - About +88k primitives in every view. Each MultiMesh is culled as one AABB, so even r01 pays the cost.
  - Medians are within ±2 ms of L4.
  - Worst L5 values: median 8.19 ms (s1), p95 23.5 ms (plan). Both are within budget.

## Sheets
- Per-view strips L0 | L2 | L4 | L5:
  - [plan](sheets/layers-plan.png)
  - [aerial](sheets/layers-aerial.png)
  - [s1-arrival](sheets/layers-s1-arrival.png)
  - [s2-tea-room](sheets/layers-s2-tea-room.png)
  - [s3-st-peters](sheets/layers-s3-st-peters.png)
  - [s4-nagrana-mouth](sheets/layers-s4-nagrana-mouth.png)
  - [s5-nagrana-38m](sheets/layers-s5-nagrana-38m.png)
  - [s6-meena](sheets/layers-s6-meena.png)
  - [r01](sheets/layers-r01-st-peters-photo.png)
  - [r02](sheets/layers-r02-hfh-rooftop.png)
- Reference comparisons:
  - [plan-vs-osm](sheets/plan-vs-osm.png)
  - [r02-vs-ref02](sheets/r02-vs-ref02.png)
  - [r01-vs-ref01](sheets/r01-vs-ref01.png)
- Raw frames: `capture/L{0..5}-{view}.png` and `capture/L{n}-timing.json`. Sheet builder: `.toolchain/agent-tools/hill_road_sheets.py`.

## Licence and provenance
- No external asset was shipped, traced or sampled. All L5 geometry and colour is procedural (Godot primitives and hand-set colours).
- ref01–05 (Wikimedia Commons, CC BY-SA 4.0) were used for **study only**. They are labelled on the sheets "study reference — CC BY-SA 4.0, not for shipping".
- ref06–10 (CC BY 2.0, CC0 and CC BY 4.0) were looked at for observations only. Nothing was adapted from them.
- `reference/osm-plan.png` and the plan sheet use map data © OpenStreetMap contributors, ODbL 1.0. They are used only for layout comparison and are not shipped.

## Fidelity questions for the human
1. **Dual carriageway:** OSM maps Hill Road through this stretch as two one-way carriageways. The greybox has one 14 m road. No median or road change was made, because that would alter locked dimensions. Which is correct for the lock?
2. **Trees:** what species and density should they be? L5 uses one generic broadleaf at 12 m spacing on both sides. ref02–05 suggest denser, mixed gulmohar and rain-tree canopy, plus coconut palms (ref10). Should trees also go between buildings, off the road edge?
3. **Tarps:**
   - Is ~20% of low flat roofs right?
   - The references also show tarps over pitched and tile roofs, which are not covered here.
   - Should tarps be seasonal (monsoon only)?
4. **Ground:** the L3 ground is uniform sandy beige. The references show compound walls, paved yards and greenery between plots. Which ground treatment is wanted?
5. **Footprints:** the placeholder frontages do not match the OSM building footprints (see the 50% blend). Should frontages be fitted to OSM before façade art is finalised?
6. **Capture-tool role misclassification:** the ground slab, the BEST forecourt and the building next to St Peter's are classified as props. Should the classifier be fixed (tool-only), or should the world tag its nodes?

## Top visual gaps versus the references (after L5)
1. Uniform sandy ground. There are no compound walls, yards or greenery between buildings.
2. No cars, rickshaws, people, handcarts or street clutter (ref02, ref08).
3. Roofscape is too clean: no parapets, stair rooms, antennas, overhead wires or mismatched extensions.
4. The tree forms are generic and evenly spaced. There are no coconut palms or irregular gulmohar and rain-tree canopy.
5. Building footprints, the skyline mix and shopfront signage density do not yet match OSM, ref02 or ref08–10. The dual carriageway is also missing.
