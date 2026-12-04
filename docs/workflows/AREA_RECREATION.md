# Recreate a playable area

[Scaffold the area brief](../../README.md#scaffold-a-playable-area). Keep an existing game's world frame and units. For a new world, record the origin, axes, scale, elevation datum, and engine conversion before placing survey anchors.

## 1. Brief and source registration

- Write down the intended bounds, playable and backdrop areas, public walk and drive links, restricted access, key landmarks, and the first route that proves the layout. Keep planned district status separate from the player's available paths and HUD.
- Record dated map data, photos, aerial views, and terms of use in the reference ledger. Record which sources may supply asset content. Preserve map attribution and source dates.
- Register aerial and street views to the same stable controls, such as a junction, roof corner, curb tangent, or pier. Use plan views for road and footprint relationships and street views from at least two bearings for façade depth, thresholds, and roof form. Save each source anchor, modeled offset, and estimated dimension. Preserve the original survey point when authoring a gameplay setback.
- Capture a top-down view, front-on view, and view from the approach. Save camera position, heading, pitch, horizontal or vertical field of view, and aspect ratio. Match both the target feature and a neighboring anchor when comparing renders.

### World frame and route data

Verify the source-to-game conversion and its inverse at two or more separated anchors. Record units, origin, axis order, elevation, and any deliberate compression. Keep one versioned set of route and access records for the world generator, traffic, mission anchors, map UI, and playtest waypoints.

Give each carriageway, footway, closure, and entrance a stable ID. Record its centerline or footprint, allowed direction, travel modes, and how it connects to neighboring links. For a usable entrance, keep the outside approach, threshold, and inside point together. Attach authored offsets to the corresponding source coordinates. Mark public, restricted, and future links, plus the playable boundary and visible backdrop.

## 2. Blockout and access

Build roads, footways, boundaries, gates, room thresholds, landmark masses, and mission anchors in simple materials. Register each access point with position, facing, width, owner, access class, and intended state. Measure gate openings and swept leaves, paved forecourt depth, side clearance, curb cuts, and remaining sidewalk width. Record any upper-floor overhang or lower-wall recess separately. Walk a continuous route through each critical access and drive the public road in its permitted directions.

Assign each surface and collider an owner. Inspect imported layers and inherited foundations for overlapping asphalt, raised paving, obsolete wall caps, hidden blockers, and duplicate shelters. Clip only the overlap and preserve neighboring returns and facade detail. Sample support at road seams, divider ends, curb cuts, driveways, and thresholds with the actual player and vehicle clearance needs. Complete the [greybox lock](GREYBOX_LOCK.md).

Where roads meet at grade, join their surfaces before deriving sidewalk edges. Preserve the separate vertical layout of bridges or ramps. Check divider ends, intentional curb openings, and support through the junction at gameplay height. Probe ground support and raised obstacles separately. Inspect the rendered seam and the actual collider at the same route point.

## 3. Layer and integrate

1. Ground, markings, raised edges, and open-space surfaces.
2. Building shells, roofs, doors, gates, and clear approaches.
3. Material and façade detail, structural trim, signs and supported awnings.
4. Props and planting, then people and vehicles allowed by the route and scene budget.
5. Lighting, sound and the intended gameplay presentation.

Give each layer an owner and named source. Reuse original structural and material cues from dated references. Author window, façade, and shop variants according to their visible shape, reveal depth, signage and materials. Label inferred or obscured features and review the main views in the target renderer by day and dusk as appropriate. Keep visual detail tiers independent of the tested collision. [Hindi and Marathi text](LOCALIZED_TEXT.md)

## 4. Review the playable candidate

Verify imported scale, axes, visibility, material assignment, and collisions. Record walking and driving routes in continuous normal-speed runs, with travel distance, any resets, and start, middle, and finish evidence. Test access limits, route connections and missions. Verify map bounds and player, road and objective projection from the new area. Capture isolated test, editor, source build and packaged results with their own identities. [Playtest guide](PLAYTEST.md) · [Area role prompts](area-recreation/PROMPTS.md)
