# Agents, skills and editor MCP

Local-only tooling that lets coding agents (Copilot in VS Code or the CLI, Codex, Cursor) inspect and drive the editors, follow the [greybox lock](GREYBOX_LOCK.md), and work in the streams of the [agent workflow](../AGENT_WORKFLOW.md). Nothing here is committed or shipped: `.agents/`, `.github/agents/`, `.vscode/` and `prototype/addons/godot_mcp/` are in `.git/info/exclude`, and the Godot plugin entries are hidden from Git by a local filter.

## What is installed

| Piece | Location | Purpose |
| --- | --- | --- |
| Godot MCP server and editor plugin (61 tools) | `.toolchain/godot-mcp/` (server build) and the junction `prototype/addons/godot_mcp` | Scene tree, nodes, scripts, running the project, screenshots and input in the Godot 4.7.2 prototype |
| Unreal MCP (Epic's experimental plugin, UE 5.8) | Enabled per session by `.toolchain/agent-tools/Start-UnrealMcpEditor.ps1`; nothing in the `.uproject` | Editor, PCG, automation tests, config settings, physics assets and Live Coding toolsets over `http://127.0.0.1:8000/mcp` |
| Blender MCP | `uvx mcp-for-blender` (same as MotionGraphics) | Local modeling and scene inspection in Blender |
| MCP client config | `.vscode/mcp.json` (`godot`, `unreal`, `blender`) | VS Code and Copilot server list |
| Godot skills | `.agents/skills/godot-*` (6) | API pitfalls, control layout, scene organization, signals, TileMapLayer and command-line verification |
| Game skills | `.agents/skills/amg-*` (4) | `amg-greybox-lock`, `amg-playtest-report` (also bug reports), `amg-scope-check`, `amg-area-recreation` (the [area recreation process](AREA_RECREATION.md)) |
| Agents | `.github/agents/amg-*.agent.md` (6) | `amg-reference-scout`, `amg-world-layout`, `amg-environment-art`, `amg-gameplay`, `amg-lighting-perf`, `amg-qa-playtest` |

## Area pipeline

Use the agents in this order for an area. Each one hands its result to the next, and the human signs each gate.

| Step | Agent | Gate |
| --- | --- | --- |
| 1. Reference packet and anchors | `amg-reference-scout` | Every anchor has a station and the dimensions it needs |
| 2. Greybox | `amg-world-layout` | [Greybox lock](GREYBOX_LOCK.md) signed by the human |
| 3. Art layers, one at a time (ground, façades, materials, props) | `amg-environment-art` | Matched frames and budget after each layer |
| 4. Gameplay, NPCs and traffic on the locked area | `amg-gameplay` | Focused test and route evidence |
| 5. Lighting and budget | `amg-lighting-perf` | Protocol budget on the target class |
| Throughout | `amg-qa-playtest` | Separate Godot, Unreal, package and device evidence |

Run `amg-scope-check` before starting any step that adds content.

Step 1 for the Hill Road route is in [evidence/HILL_ROAD_REFERENCE_PACKET.md](evidence/HILL_ROAD_REFERENCE_PACKET.md). Its anchor stations come from `.toolchain/agent-tools/hill_road_station_probe.gd`, a headless probe that measures stations on the game's own Hill Road centerline. Rerun it after any change to the layout.

The map check for step 1 is in [evidence/hill-road/map/CORRECTIONS.md](evidence/hill-road/map/CORRECTIONS.md). Its scripts georeference screenshots (study only, never traced), compare the built geometry with OSM, and export an OSM-only street network for `amg-world-layout` to use at step 2. The building kit brief for `amg-environment-art` (façade and prop layers) is [evidence/hill-road/typology/TYPOLOGY.md](evidence/hill-road/typology/TYPOLOGY.md): ten types with recipes, per-building facing and setting in `buildings.json`, landmarks, open spaces and tree density. The whole district in grey (buildings, streets, landmarks, trees, proposed street lights) is [evidence/hill-road/greybox-map/GREYBOX_MAP.md](evidence/hill-road/greybox-map/GREYBOX_MAP.md); its `.glb` is a reference blockout for `amg-world-layout` and `amg-review`, not a replacement for the locked greybox.
## Use

**Godot.** Start the `godot` server from VS Code (MCP: List Servers, or the Copilot tools picker). It launches a headless Godot editor on `prototype/` and connects in about 25 s. To work alongside the visible editor instead, open the project in Godot 4.7.2; the plugin connects to the server on port 6505. Keep `GODOT_MCP_PORT=6505` in `mcp.json`: in stdio mode the server otherwise listens on a hashed port that the plugin cannot find.

**Unreal.** Run the launcher first, then start the `unreal` server in VS Code:

```powershell
.\.toolchain\agent-tools\Start-UnrealMcpEditor.ps1            # editor window
.\.toolchain\agent-tools\Start-UnrealMcpEditor.ps1 -Headless  # no window, for agent checks
```

The server exposes three meta-tools: `list_toolsets`, `describe_toolset` and `call_tool`. The launcher turns MCP analytics off. It also sets the Enhanced Input classes in memory, so the editor does not rewrite the tracked `unreal/Config/DefaultInput.ini` at startup. After any session, run `git status unreal` and keep only the changes you meant. Epic's Fab toolset is also listed: agents install Fab content only when the human asks.

**Blender.** Open Blender, start the MCP server in its add-on panel, then start `blender` in VS Code. Use local modeling only. Do not call `generate_3d` or `generate_gaussian_world`, which send data to cloud generators.

## Restore on a fresh clone

1. Clone `elfensky/godot-mcp` into `.toolchain/godot-mcp` at the commit below. In `server`, run `npm ci` and `npm run build`.
2. Create the junction: `New-Item -ItemType Junction prototype\addons\godot_mcp -Target .toolchain\godot-mcp\addons\godot_mcp`.
3. Copy `.git/amg-local/godot_mcp_filter.py` back into place, then restore the filter:
   ```powershell
   git config filter.amg-godot-mcp.clean  "python .git/amg-local/godot_mcp_filter.py clean %f"
   git config filter.amg-godot-mcp.smudge "python .git/amg-local/godot_mcp_filter.py smudge %f"
   ```
   Then add `prototype/project.godot filter=amg-godot-mcp` and `prototype/export_presets.cfg filter=amg-godot-mcp` to `.git/info/attributes`, and run `git checkout -- prototype/project.godot prototype/export_presets.cfg`. The smudge step enables the plugin and adds `addons/godot_mcp/*` to both export exclude filters. The clean step removes both from what Git stores.
4. Copy `.agents/`, `.github/agents/`, `.vscode/mcp.json` and `.toolchain/agent-tools/` from a backup of this checkout, then add their paths to `.git/info/exclude`.

## Provenance

These are development tools. They are not shipped: the export presets exclude the addon. They are recorded here instead of in [the third-party ledger](../THIRD_PARTY.md), which covers game content. Add them there too if the tooling is ever committed.

| Source | Commit or version | Licence | Use |
| --- | --- | --- | --- |
| [elfensky/godot-mcp](https://github.com/elfensky/godot-mcp) | `71f444f3c02a9cab0e22dcfcb625fbeeebe95c4a` (v0.4.0) | MIT, declared in README and `package.json`; the repository has no LICENSE file | Server and editor plugin, unmodified |
| [ziva-sh/godot-skills](https://github.com/ziva-sh/godot-skills) | `f3199da6413bc40bfb8733bd0189761c237c64cf` | MIT, Copyright (c) 2026 Zivash, Inc. | Six skills copied unmodified |
| [Donchitos/Claude-Code-Game-Studios](https://github.com/Donchitos/Claude-Code-Game-Studios) | `abc0de79d6ceb0b5d7aa693945849b3937afbe6a` | MIT, Copyright (c) 2026 Donchitos | Ideas only; `amg-*` skills rewritten, with credit in each |
| Epic Model Context Protocol plugin and toolsets | UE 5.8 engine plugins (Experimental) | Unreal Engine EULA; tool output sent to an LLM is Licensed Technology | Enabled per session by the launcher |
| Blender MCP (`mcp-for-blender`) | Resolved by `uvx` | As used in MotionGraphics | Local modeling only |
