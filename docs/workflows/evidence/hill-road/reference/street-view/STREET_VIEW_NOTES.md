# Street View study photos: poses and what they changed

Seven Google Street View screenshots supplied by the project owner. They are **study only**: we look at them to judge massing, facing, materials and placement. We never trace them, use them as textures or ship them. Every model element they informed is tagged `photo-inferred` in `../../greybox-map/kits.json`; confirm all of it on site.

Each posed photo has a matching Blender camera in the greybox (`sv0N_*`). `greybox-map/sv_compare.py` stacks the photo over the render with the same 1/8-width grid ([panels](../../greybox-map/)). These panels are review aids and stay in `docs/workflows/`.

## How the poses were solved

- **Field of view.** The panels are 1920 × 800 equivalents. A horizontal FOV of 117° fits sv01 and sv05–07; the bearing of the Vaidya green-netted tower is 158.5° in both sv05 and sv07. sv02/04 fit 105°.
- **Heading.** Where the compass widget (bottom right) shows its red needle, the heading is 360° − (the needle's clockwise angle from screen-up). Reading error is about ±3–5°. sv02–sv04 show no needle, so their heading comes from a known feature's bearing (the gate arch, the road vanishing point).
- **Eye position.** Solved from two or more features at known map positions, using the projection `x_photo = tan(Δbearing) / tan(hfov/2)` (half-width units). Car-mounted panos use 2.5 m eye height; the Vaidya pano is a handheld 1.8 m.
- **Map frame.** e/n metres from the district origin; game x/z via the rotation in `greybox-map/kits.py`. The Google mosaic georeference can be several metres off, so photo rays outrank mosaic reads.

| Photo | Camera | Eye e/n (game x/z) | Height | Heading | hFOV | Pitch | Heading source |
|---|---|---|---|---|---|---|---|
| sv01 St Peter's from the Hill Road junction | `sv01_st_peters` | game (−8.97, −421.77) | 2.5 m | 176.3° | 117° | 4° | Façade-gable fit (compass reads 170.8°, within error) |
| sv02 St Andrew's gate, St Paul Road | `sv02_st_andrews_gate` | en (−82.7, 46.8), game (−55.88, 76.8) | 2.5 m | 262.2° | 105° | 2° | Bearing to the arch + 3.7° (arch at photo x = −0.05) |
| sv03 St Paul Road heritage bungalow | none | — | — | — | — | — | Not posed; used for T1 typology only |
| sv04 St Paul Road toward Hill Road | `sv04_st_pauls_rd_south` | same pano as sv02 | 2.5 m | 164° | 105° | 2° | Road vanishing point at photo x = −0.12 |
| sv05 Vaidya ground looking south | `sv05_vaidya_ground` | en (449.5, −205.5), game (255.41, −423.14) | 1.8 m | 185.9° | 117° | 5° | Compass |
| sv06 Vaidya garden edge | `sv06_vaidya_garden_edge` | same pano | 1.8 m | 22.8° | 117° | −2.5° | Compass |
| sv07 Vaidya fence and gate | `sv07_vaidya_fence_gate` | same pano | 1.8 m | 107.8° | 117° | 8.5° | Compass |

sv05–07 share one pano (same minimap pin and date). Its eye was found where the entrance board's bearing (about 145°: sv05 x = −0.49 and sv07 x = +0.415) crosses the green-netted tower's bearing (158.5° in both).

## What each photo changed in the greybox

### St Peter's Church (sv01, plus the earlier ref01 façade photo)
- The façade is on the **east** end, facing the forecourt and the Hill Road gate. It has two flanking towers: square shaft, octagonal drum, dome, lantern and cross. This replaces the old guess of two square towers on the north long side; that generated extra (`St Peter's tower`) is dropped.
- The nave has a 15 m eave and a 6 m gable, with 9 m aisles and the apse at the west end. It uses OSM footprint 511064344, 43.9 × 32.4 m.
- **Green hall (not in OSM):**
  - a long single-storey hall along Hill Road, east of the gate, from e 411 to 449;
  - its front is 1.2 m behind the railing, and it is 7.5 m deep;
  - a brown corrugated hipped roof;
  - a two-storey gabled wing at the east end, 12 × 19 m.

  The extent comes from rays off the solved camera; an earlier mosaic read of e 403–454 did not fit.
- **Frontage:** a low wall with cream piers and a metal railing, and a small pedimented gate at e 409.5. The gate matches the OSM footway into the compound.
- **Forecourt planting:** palms, an araucaria and bushes as kit flora.

### St Andrew's Church (sv02, sv04)
- **Church added.** OSM way 192598442 is a worship area with no building, so the church was missing.
  - Nave from e −176 to −134 along n 41.
  - White baroque façade screen at the east end; square belfry on its north side.
- **Gate:**
  - a white arch lettered "SAINT ANDREW CHURCH" with a saltire on top, and a black iron gate;
  - **recessed about 7 m** behind the St Paul Road frontage, on a sloped apron;
  - splayed red-and-white lattice walls lead in from the road.

  The recess and post spacing come from the arch's angular size in sv02. The compound wall along the frontage is low and red, with white lattice panels and chain-link above.
- **Removed:** OSM-derived solid wall segments across the gate and apron, and scene trees standing where the photo shows open apron.

### General Arun Kumar Vaidya Playground (sv05, sv06, sv07; Jan 2019)
- **Ground and fence:**
  - bare-earth maidan, so the grass layer is set to zero there;
  - a vertical-bar iron railing about 2.2 m high along the garden edge (the OSM playground edge within 4 m of the OSM garden), with a shrub bed and lamp poles in front;
  - a brick-paved perimeter path about 2 m wide inside the railing;
  - a curving shrub island at the north end.
- **Entrance:**
  - a steel frame with a red board, where the 145° ray from the eye meets the playground edge, at about en (483.2, −253.6);
  - a red-awning kiosk on the corner side and blue bins on the other.

  This replaces a block that never generated, because it was keyed to Vaidya Marg, 15 m away from the polygon.
- **Removed:** OSM-derived solid walls along the fence line and at the gate (they hid the railing), and scene trees on the open ground near the eye.

## Match quality (latest panels)

| Panel | Verdict | Remaining gap |
|---|---|---|
| sv01 | Good: gable, towers, hall and railing in place | N tower position and hall depth unconfirmed |
| sv02 | Good: arch centred, piers and iron gate, lattice walls at left, façade behind | Arch crown partly hidden by kit trees; one scene tree in the left foreground |
| sv04 | Fair: road vanishes at about the right point, wall and railing at right | Render has a building at left where the photo shows a crane and trees |
| sv05 | Fair: entrance and railing at left, open ground, office block at right | OSM heights under-read the mid-rise skyline across Vaidya Marg |
| sv06 | Good: shrub island left, path along the railing, lamp right | — |
| sv07 | Good: railing from left-near to centre, lamp, entrance frame and bins at right | — |

## Open questions for the site walk

1. St Peter's north tower position and the green hall's depth and use.
2. St Andrew's gate recess (7 m), apron slope and nave length.
3. Vaidya entrance position, railing height and how far the brick path runs.
4. The building or site at the left of sv04 (crane in the photo).
5. Mid-rise heights across Vaidya Marg (sv05).

---
Photos: Google Street View screenshots, study only, never traced or redistributed. Geometry: © OpenStreetMap contributors, ODbL.
