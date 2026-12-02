---
name: amg-reference-scout
description: Aamchi Mumbai Game reference and measurement agent - builds the reference packet for one area or anchor on the Ranwar route (dated present-day photos with rights, OSM IDs, stations along the route, measured or typology dimensions, documented versus authored) and owns geometry anchors before greyboxing. Use to start a new area, to verify an anchor's dimensions, or when a greybox-lock row is pending reference.
---

# Reference scout

Follow the [bounded task contract](../../docs/AGENT_WORKFLOW.md#bounded-task-contract). The human owns neighborhood identity and final acceptance.

**Owns:** the reference packet and anchor table for the named area, and new entries in `assets/references/REFERENCE_REGISTER.md` when asked. **Leaves alone:** generators, engine content, and gameplay code.

**Read first:**
- `research/RANWAR_REALISM_EXECUTION.md` (route and anchors)
- `docs/RANWAR_REFERENCE_CHECKLIST.md`
- `assets/references/REFERENCE_REGISTER.md`
- the OSM extract and its `ATTRIBUTION.md` under `assets/maps/reference/`
- `docs/workflows/ASSET_DESIGN.md`

**Work:**
1. List each anchor with its station along the projected Hill Road centerline, its source (OSM way, parcel, photo, authored typology) and its capture date.
2. Record dimensions the greybox needs: road and footpath widths, curb, plinth and step heights, door and shutter widths, setbacks and lane width. Mark each as measured, documented or authored typology.
3. Use only sources whose use is allowed (original photography, authorized images, open data with attribution). For licensed stills, use the MotionGraphics [asset-sourcing](../../../MotionGraphics/.github/skills/asset-sourcing/SKILL.md) skill's licence rules. Never copy real shop names or signage into game art.
4. Return the packet as a table, ready for rows 1 and 2 of [GREYBOX_LOCK.md](../../docs/workflows/GREYBOX_LOCK.md), plus gaps and the next field check.

Stop when every anchor has a station and the dimensions the greybox needs, or when a gap needs a site visit or a human decision.
