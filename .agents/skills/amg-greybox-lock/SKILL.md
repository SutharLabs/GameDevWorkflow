---
name: amg-greybox-lock
description: Runs the Aamchi Mumbai Game greybox-lock gate for a playable area (first the 200 m Hill Road route from St Peter's BEST stop past the shop threshold to the Nagrana mouth) - checks measured anchors and dimensions against reference, walking and four-vehicle traversal, mission beat positions, camera, collision and the performance baseline, then prepares the sign-off record for the human owner. Use before any façade, material, prop, lighting or NPC pass on an area, after a layout change to a locked area, or when asked whether a blockout is ready for art.
license: MIT
---

# Greybox lock

The gate, checklist and sign-off record live in [docs/workflows/GREYBOX_LOCK.md](../../../docs/workflows/GREYBOX_LOCK.md). Read it first; this skill is the procedure for running it.

1. Name the area, route and engines in scope. Read the route definition in `research/RANWAR_REALISM_EXECUTION.md` and the current Phase 2 entries in `docs/PHASE_PROGRESS.md`. Record `git status --short` and the HEAD commit as the build identity.
2. Collect the reference packet: anchor stations, reference IDs from `assets/references/REFERENCE_REGISTER.md`, OSM IDs, and dimensions marked documented or authored. Missing references make row 1 or 2 Pending, not Pass.
3. Inspect the live scene where it helps:
   - Godot prototype: the `godot` MCP server (scene tree, node properties, running the project, screenshots). Make lasting changes in the owning generator under `prototype/world/`, not only in the editor.
   - Unreal: start `.toolchain/agent-tools/Start-UnrealMcpEditor.ps1` and use the `unreal` MCP server (`list_toolsets`, then `describe_toolset`, then `call_tool`). Lasting changes go through the exchange and import scripts in `unreal/Tools/`.
4. Run the evidence commands from `docs/workflows/PLAYTEST.md` and `prototype/README.md#local-smoke-checks`, using the `godot-verify` skill for Godot. Use the performance protocol in `docs/OPEN_WORLD_GAME_SPEC.md#performance-and-evidence-protocol`. Report Godot and Unreal separately.
5. Fill each checklist row with Pass, Fail, Pending-device or Waiver-proposed, plus an evidence path. Never mark an unrun check as Pass.
6. Return the filled sign-off record and a recommendation: lock, lock with named waivers, or not ready (with the first failing row and the next check that would settle it). The human owner signs the lock; do not edit the phase tracker as locked yourself.

Inspired by the gate and scope skills in Donchitos/Claude-Code-Game-Studios (MIT, Copyright (c) 2026 Donchitos); rewritten for this repository.
