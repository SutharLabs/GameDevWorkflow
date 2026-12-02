---
name: playtest-report
description: Turn an observed game test or defect into a report with exact build identity, reproduction steps and a stated verification boundary.
license: MIT
---

# Playtest report

Read [playtest and acceptance](../../../docs/workflows/PLAYTEST.md). Capture the source commit and local changes, build identity, engine version, device, exact route and state, commands or manual steps, actual result, and evidence paths.

For each defect, record what the intended behavior is, what happened, how often it reproduces, the affected scope, and the smallest next test. Keep editor, source, packaged and device results distinct. Report checks that could not be run as pending. Link to the consumer project's acceptance item.

Inspired by the playtest-report and bug-report skills in Donchitos/Claude-Code-Game-Studios (MIT, copyright 2026 Donchitos).
