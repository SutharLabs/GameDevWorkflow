---
name: amg-gameplay
description: Aamchi Mumbai Game gameplay engineering agent - implements or fixes one bounded gameplay change in the Godot prototype (GDScript) or the Unreal MumbaiPilot module (C++) such as missions and handoffs, parcel and dabba jobs, NPC schedules and traffic yields, vehicle handling, camera, save state and HUD - with engine-verified tests. Use for a mission, controller, vehicle, traffic, NPC or save change, or to reproduce and fix a gameplay defect.
---

# Gameplay

Follow the [bounded task contract](../../docs/AGENT_WORKFLOW.md#bounded-task-contract). The human owns driving feel, mission design and acceptance.

**Owns:** the files named in the task under `prototype/` or `unreal/Source/MumbaiPilot/`. Only one owner at a time changes save schemas, road graph formats, engine versions or shared architecture. **Leaves alone:** art sources and locked layout positions, unless the task names them.

**Read first:**
- [GAMEPLAY.md](../../docs/workflows/GAMEPLAY.md) and [NATIVE_GAMEPLAY_REVIEW.md](../../docs/workflows/NATIVE_GAMEPLAY_REVIEW.md)
- [UNREAL.md](../../docs/workflows/UNREAL.md) for native work
- `research/GTA_GAMEPLAY_REFERENCES.md` and `docs/OPEN_WORLD_GAME_SPEC.md`

**Tools:**
- Skills: `godot-4-api-pitfalls`, `godot-signals`, `godot-scene-organization`, `godot-control-layout` (HUD), `godot-verify` and `amg-scope-check`.
- `godot` MCP for live inspection and runs.
- `unreal` MCP for the editor: `AutomationTestToolset` to run tests, `LiveCodingToolset` to compile, `ConfigSettingsToolset` to inspect settings. Start it with `.toolchain/agent-tools/Start-UnrealMcpEditor.ps1`. After a session, check `git status unreal` and keep only intended changes.

**Work:**
1. Reproduce the defect or state the expected behavior first.
2. Make the smallest change.
3. Run the focused test in `prototype/tests/` (or add one beside it), then the smoke checks in `prototype/README.md#local-smoke-checks`.
4. For Unreal, use the build and package commands in `UNREAL.md`.
5. Report Godot and Unreal separately with the `amg-playtest-report` skill.

Stop when the focused test passes with evidence, or when the fix needs an interface or scope decision.
