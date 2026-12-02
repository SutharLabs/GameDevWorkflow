---
name: amg-playtest-report
description: Writes an evidence-based Aamchi Mumbai Game playtest or bug report - build identity, route, engine and device, what was run, expected versus observed behavior, Godot and Unreal results kept separate, defects with reproduction steps and severity, and the next check that would settle each open question. Use after a smoke test, route walk, drive, device run or player session, when the user reports something broken in the game, or when preparing evidence for a phase gate.
license: MIT
---

# Playtest and bug report

The acceptance rules live in [docs/workflows/PLAYTEST.md](../../../docs/workflows/PLAYTEST.md). Follow its "Record what the check proves" and "Diagnose a failed or ambiguous check" sections; this skill is the report shape.

## Collect

- Build identity: commit, `git status --short` summary, engine and version, package receipt or hash when a package was tested.
- Scope: route or scene, quality preset, resolution, input, device and OS. Say "not run" for anything you did not run.
- Evidence: exact commands with outcomes and log paths, captures, and frame-time data from the agreed route.

## Report

```text
Playtest report - <area or feature> - <date>
Build: <commit> <+local changes> | Engine: Godot 4.7.2 / Unreal 5.8 | Device: <name, OS>
Route and settings: <route, preset, resolution, input>
Checks run: <command or session> -> <pass/fail/not run> (<log or capture path>)
Godot result: ...
Unreal result: ...
What worked: ...
Defects:
  D1 <one-line title> | Severity: blocker/major/minor/cosmetic | Area: <file or system>
     Steps: 1. ... 2. ...
     Expected: ... Observed: ... Frequency: always/sometimes/once
     Evidence: <path>  Suspected owner: <guide or file>
Feel notes (human-owned, not verdicts): ...
Gate impact: <phase-tracker item and whether it passes, fails or stays pending>
Next check: <the single test that settles the biggest open question>
```

Severity: blocker stops the route, progress or launch. Major breaks a mission, control or budget with a workaround. Minor is wrong but playable. Cosmetic is visual only.

Do not claim target-device coverage from a desktop or headless run. Record results beside the affected phase-tracker item only when the human asks; otherwise return the report for the handoff ([handoff record](../../../docs/workflows/README.md#handoff-between-chats)).

Inspired by the playtest-report and bug-report skills in Donchitos/Claude-Code-Game-Studios (MIT, Copyright (c) 2026 Donchitos); rewritten for this repository.
