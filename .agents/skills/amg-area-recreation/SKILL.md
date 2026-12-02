---
name: amg-area-recreation
description: Recreates another part of the Bandra map the way Ranwar and Hill Road were made - references and OSM, a stitched study map with corrections, building typology, an L0 greybox with Street View-matched landmark kits, then layers L1 ground, L2 facades with consistent entrances and gates, L3 props, L4 life and L5 light, each owned by one agent, rendered on the VPN nodes, imported into Unreal and checked by a review agent. Use to start a new area, to run or take over one layer, to add doors and gates, or to review a recreated area against its references.
license: MIT
---

# Area recreation

The process, commands, budgets and gates live in [docs/workflows/AREA_RECREATION.md](../../../docs/workflows/AREA_RECREATION.md). The copy-paste prompts for each role live in [docs/workflows/area-recreation/PROMPTS.md](../../../docs/workflows/area-recreation/PROMPTS.md). Read both before acting. The worked example is `docs/workflows/evidence/hill-road/`.

1. Record `git status --porcelain | Measure-Object -Line` and the branch. All output stays under the ignored `docs/workflows/`, so the count must not change.
2. For a new area, run `python docs/workflows/area-recreation/tools/new_area.py --area <slug>`, then fill in the stage 0 brief in the new `AREA.md`.
3. Work through the stages in order. Each stage has one owning role (`.github/agents/amg-*.agent.md`); paste that contract into the role's prompt. Run one role per session, or several layer sessions in parallel, since layer files are disjoint.
4. Run heavy renders on the nodes with `greybox-map/layers/remote_layer.ps1`: start a job, then poll with `-Collect`. Never block on a render.
5. Only the review role decides whether a stage passes. Send defects back to the layer that owns them, re-run the stack and review again.
6. Never use cloud image, voice or 3D generators. Treat Google, Street View and user photos as study-only.
