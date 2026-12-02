---
name: amg-scope-check
description: Checks a proposed Aamchi Mumbai Game task, plan or diff against the agreed scope and budgets - the current phase gate, the first-release envelope, the 200 m Ranwar work order, the asset production plan, performance budgets and the greybox lock - and returns PASS, CONCERNS, FAIL or NOT ASSESSED per baseline with the smallest change that brings it back in scope. Use before starting a feature, art pass or new system, when a task grows mid-way, or when asked whether something belongs in the current phase.
license: MIT
---

# Scope check

Compare the proposal against each baseline. Quote the line that decides each verdict.

| Baseline | Source |
| --- | --- |
| Current phase and its open gates | `docs/PHASE_PROGRESS.md` (Current snapshot, Next work in dependency order) |
| First-release envelope and phase order | `docs/ROADMAP.md` and `docs/OPEN_WORLD_GAME_SPEC.md` |
| Active work order and route | `research/RANWAR_REALISM_EXECUTION.md` (first work order; later orders are planning only) |
| Asset scope and rights | `docs/ASSET_PRODUCTION_PLAN.md`, `docs/THIRD_PARTY.md` |
| Performance budget | `docs/OPEN_WORLD_GAME_SPEC.md#performance-and-evidence-protocol`, `docs/ROADMAP.md#provisional-performance-targets` |
| Layout freeze | `docs/workflows/GREYBOX_LOCK.md` (locked areas reopen rows when changed) |
| Ownership and task contract | `docs/AGENT_WORKFLOW.md` (bounded task contract; the human owns scope, feel, identity and acceptance) |

## Verdicts

- PASS: inside the baseline as written.
- CONCERNS: allowed, but adds risk, cost or later work. Name it.
- FAIL: contradicts a baseline (wrong phase, unbudgeted cost, art on an unlocked layout, unlicensed source, expands a later work order).
- NOT ASSESSED: the baseline is missing or silent. Say what would decide it.

## Output

```text
Scope check - <proposal>
<baseline>: <verdict> - <quoted rule> - <reason>
...
Overall: <worst verdict>
Smallest in-scope version: ...
Deferred to: <phase or work order>
Decision needed from the human: <only if a baseline must change>
```

Do not change a baseline document to make a proposal pass. Scope changes are the human owner's call.

Inspired by the scope-check skill in Donchitos/Claude-Code-Game-Studios (MIT, Copyright (c) 2026 Donchitos); rewritten for this repository.
