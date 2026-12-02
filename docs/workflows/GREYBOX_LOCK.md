# Greybox lock

Use this gate between blockout and art passes for a playable area, starting with the [200 m Hill Road review route](../../research/RANWAR_REALISM_EXECUTION.md). A locked greybox fixes the paths, dimensions, collision and mission beats, so façades, materials, props and NPCs are added on a layout that no longer moves. The [phase tracker](../PHASE_PROGRESS.md) owns the result. The [environment asset pipeline](ENVIRONMENT_ASSET_PIPELINE.md) owns per-kit production after the lock.

The order is reference first, then the greybox, then locked layers. Real places fail when they are blocked out from memory, so every dimension starts from a recorded reference. Art layers are added in this order, each on a locked base: ground and road surfaces, façade kits, materials, props and clutter, lighting, NPCs and traffic, then audio. Each layer has its own before-and-after check on the same route.

## Inputs

| Input | Owner |
| --- | --- |
| Route anchors, stations and measured distances | [Realism execution brief](../../research/RANWAR_REALISM_EXECUTION.md), [Unreal Ranwar exchange](../../unreal/ContentSource/RANWAR_STREET.md) and [area registration procedure](AREA_RECREATION.md#stage-2-stitched-top-down-map-and-corrections) |
| Present-day reference with date, rights and station | [Reference checklist](../RANWAR_REFERENCE_CHECKLIST.md) and [reference register](../../assets/references/REFERENCE_REGISTER.md) |
| Map data and attribution | `prototype/world/layout.json` and the [OSM attribution](../../assets/maps/reference/bandra-ranwar-modern-osm-2026-11-20/ATTRIBUTION.md) |
| Budgets and devices | [Performance and evidence protocol](../OPEN_WORLD_GAME_SPEC.md#performance-and-evidence-protocol) and [roadmap budgets](../ROADMAP.md#provisional-performance-targets) |
| Smoke, route and package commands | [Playtest and acceptance](PLAYTEST.md), [Gameplay](GAMEPLAY.md) and [Unreal](UNREAL.md) |

## Build the greybox

1. Use flat, untextured, single-colour materials. Colour-code by role: walkable, drivable, blocking, mission and placeholder landmark. Use a scale reference (1.75 m figure, doorway and car) at each anchor.
2. Place the three anchors (BEST stop, occupied shop threshold, Nagrana mouth) from measured stations. Record each anchor's station along the projected Hill Road centerline and its source (OSM ID, photo or authored).
3. Block road, curb, footpath, plinths, steps, shutters and the lane mouth at real dimensions. Give every surface the collision type that will ship.
4. Place mission markers, spawn, parcel offsets, arrival conversation and paid-job handoff at their final positions.
5. Use the live editor bridges for inspection and quick iteration (`godot-mcp` for the Godot prototype, `unreal-mcp` for the editor). Write lasting geometry changes back to the owning generator or exchange source, not only into the open scene.

## Lock checklist

Mark each row Pass, Fail or Pending-device and link the evidence. The lock needs every row at Pass or an explicit, recorded waiver.

| # | Check | Evidence |
| --- | --- | --- |
| 1 | Anchor stations and the route length match the measured route within 1 m. Any authored setback records its source coordinate, runtime offset and retained footprint | Measurement table with reference IDs and matched plan and street views |
| 2 | Road, footpath, curb heights, doors, shutters, steps and forecourt dimensions match the reference packet or a recorded typology choice. The gate opening, leaf sweep, paved approach and remaining sidewalk width clear the intended users | Dimension table and clearance probes against reference IDs |
| 3 | Walking route from the BEST stop to the Nagrana mouth and back without snagging, falling through or unintended blocking. Recheck new public links, curb cuts and thresholds on a route extension | Movement log and a normal-speed capture through the affected route |
| 4 | All four vehicle families drive the connected road in both permitted directions, including entry, exit, curb contact and turning space. The Nagrana footway remains pedestrian-only | Per-family route log with uninterrupted travel through the junctions and tile seams |
| 5 | Mission beats trigger at their final places: arrival conversation, shop entry and exit, an existing paid job, and checkpoint reload | Mission progress smoke and a manual pass |
| 6 | Gameplay camera at walking and driving height keeps actors and the route readable, with no camera clipping in the lane or under awnings | Matched stills at each anchor |
| 7 | Collision follows the visible surfaces and access at walls, curb cuts, divider ends and seams. Replaced legacy walls and road overlaps have been checked in both imported tiles and inherited foundations | Collision overlay and measured crossing or support samples |
| 8 | Performance baseline for the greybox on the target class meets the protocol budget with headroom for art layers | Frame-time summary with build, preset and device |
| 9 | Godot and Unreal show the same layout where both are in scope. The playable outline and tested public route links agree with the district map and minimap | Side-by-side anchor stills and endpoint map projection checks |

## After the lock

- Record the lock in the phase tracker with the build identity, route, results and the reviewer. Freeze the anchor, boundary, route and collision files named in the record. Use the [playable integration checks](AREA_RECREATION.md#playable-integration-checks) to keep preview and packaged evidence separate.
- Any later change to a locked dimension, path or mission position reopens the affected rows. Rerun those rows before continuing art work on that section.
- Add art layers one at a time on the locked base. Compare the same route, camera and settings after each layer against the greybox baseline, and stop expanding at the first failed budget.
- Human sign-off owns feel, neighborhood identity and final acceptance. An agent can prepare evidence and a recommendation, not the lock itself. [Agent ownership](../AGENT_WORKFLOW.md#team-shape-and-ownership)

## Sign-off record

```text
Area and route:
Build, commit and local changes:
Engines and devices:
Rows passed / failed / pending-device / waived (with reason):
Evidence paths:
Frozen files:
Reviewer and date:
Next layer and owner:
```
