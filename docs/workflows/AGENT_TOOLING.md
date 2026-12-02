# Agent and editor tooling

## Roles and skills

Define the files, output directory and verification owned by each role. For work across several agents, use [the task contract](../AGENT_WORKFLOW.md#bounded-task-contract).

- [Reference research](../../.github/agents/reference-scout.agent.md) and [world layout](../../.github/agents/world-layout.agent.md) prepare dated inputs and a measured blockout.
- [Environment art](../../.github/agents/environment-art.agent.md) and [lighting and performance](../../.github/agents/lighting-perf.agent.md) review individual layers at gameplay scale.
- [Gameplay](../../.github/agents/gameplay.agent.md) and [playtest review](../../.github/agents/qa-playtest.agent.md) verify behavior and integration from the normal entry point.
- Skills under `.agents/skills/` cover scope, area recreation, greybox review, playtest reporting, and Godot 4 development.

## Editor integrations

Use the consumer project's configured and approved editor integrations. Record tool and engine versions, connection scope, permissions, and prerequisites in that project. Treat editor inspection as session evidence. Save durable changes to the owning source files or generator. Each tool setup should identify the command that starts it, the path it is allowed to edit, and a safe command or read-only operation that verifies the connection.

Keep credentials, machine-specific paths, and generated editor files in the project’s local setup. Use a documented editor or command-line procedure when a bridge is unavailable.

## Provenance

The six existing Godot skills are retained with their original front matter. The source snapshot records [Zivash’s Godot skills](https://github.com/ziva-sh/godot-skills/tree/f3199da6413bc40bfb8733bd0189761c237c64cf) as MIT, copyright 2026 Zivash, Inc. The scope and review skill notes retain their original inspiration credit.
