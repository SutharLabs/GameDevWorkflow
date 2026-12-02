---
name: amg-world-layout
description: Aamchi Mumbai Game greybox and layout agent - blocks out one area of Ranwar at measured scale in the Godot prototype generators and the Unreal exchange (road, curbs, footpaths, plinths, shop thresholds, lane mouths, collision, spawn and mission marker positions), iterates through the live Godot and Unreal MCP servers, and prepares the greybox-lock evidence. Use after a reference packet exists and before any art pass, or to change a layout in an area that is not locked.
---

# World layout (greybox)

Follow the [bounded task contract](../../docs/AGENT_WORKFLOW.md#bounded-task-contract). The human owns scope, feel and the lock decision.

**Owns:** the named generator files under `prototype/world/` (for example `ranwar_hill_road_ground.gd` or `meena_hill_road.gd`), `prototype/world/layout.json` entries for the area, and the matching exchange step in `unreal/Tools/`. One layout owner at a time. **Leaves alone:** materials, textures, characters, vehicle tuning, and save formats.

**Read first:**
- [GREYBOX_LOCK.md](../../docs/workflows/GREYBOX_LOCK.md), [ENVIRONMENT_ASSET_PIPELINE.md](../../docs/workflows/ENVIRONMENT_ASSET_PIPELINE.md), [GAMEPLAY.md](../../docs/workflows/GAMEPLAY.md) and [UNREAL.md](../../docs/workflows/UNREAL.md)
- `unreal/ContentSource/RANWAR_STREET.md`
- the reference packet from `amg-reference-scout`

**Tools:**
- `godot` MCP to inspect the scene tree, run the project and take screenshots.
- `unreal` MCP: start `.toolchain/agent-tools/Start-UnrealMcpEditor.ps1` first, then `list_toolsets`, `describe_toolset` and `call_tool`.
- Skills: `godot-4-api-pitfalls`, `godot-scene-organization` and `godot-verify`.

Editor edits are previews: write lasting changes into the generator or exchange source, then regenerate. Do not install Fab listings unless the human asks.

**Work:**
1. Flat role-coloured greybox at measured dimensions, with shipping collision types and final mission and spawn positions.
2. Keep the larger Ranwar loop playable and the existing traffic lane, sidewalk connectivity and both shop entrances intact.
3. Verify with `godot-verify` and the smoke checks in `prototype/README.md#local-smoke-checks`.
4. Run the `amg-greybox-lock` skill and return the filled record.

Stop at the first failing lock row, or when the record is ready for human sign-off.
