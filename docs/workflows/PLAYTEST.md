# Playtest and acceptance

Use the relevant engine, supported input, versioned build, clean test profile, and a reproducible route or scene. Define expected behavior and the test boundary before starting. Combine a fast source check with a rendered or actual package check when the affected system needs it.

## Record what the check proves

- Exact source and package identity, engine and version, device and OS.
- Scene, route, profile state, input, resolution, preset and repeat conditions.
- Command or manual steps, expected and actual behavior, logs, frames, and observed distance or timing.
- Pass, Fail or Pending for each named check. Identify which devices or platforms still need a run.
- Blocker stops the intended launch, route, or progression. Major breaks a significant requirement. Minor affects a playable case. Cosmetic describes a visual-only issue.

## Open-world route coverage

- Give each leg an ID, start, finish or turnaround, permitted direction, movement mode, and ordered waypoints. Include the original defect point and the adjacent approaches that should stay usable.
- Traverse each leg continuously. Record the reached waypoints, distance or elapsed time, and any blocker with its position and actor or collider if known. Actor repositioning starts a new evidence leg.
- Compare matched views with the same position, orientation, field of view, time, and quality settings. Record separate checkpoints for scripted movement and normal play with the intended controls and population.

## Match evidence to the claim

| Evidence | What it establishes |
| --- | --- |
| Static geometry or manifest audit | Placement, dimensions, registration, file integrity, and ownership under the audited data |
| Headless gameplay test | State changes, progression and recovery under the tested fixture |
| Fixed camera capture | Visual alignment and appearance at the recorded pose |
| Continuous scripted route | Traversal under the recorded movement input and conditions |
| Manual play on the target device | Ordinary controls, visibility, discoverability, and player-facing behavior in the tested build |

Bind evidence to source revision and relevant local edits, map and exchange hashes, the imported native map, and the exact executable or package tested. Report a separate result for each engine, renderer, or device selected by the project.

For performance work, compare cold launch, repeated warm laps, and a busy representative view. Record p50, p95 and p99 frame times, max or recurring stalls, and peak memory. Use an uncaptured run as the baseline when recording itself changes timing.

## Diagnose a failed or ambiguous check

Reproduce once from a known state, identify the first divergence, and reduce to a small representative input. Record failures before retrying. Retain the candidate and comparison evidence long enough to confirm the fix. Add a focused regression when existing checks could miss the issue. [Demo capture](DEMO_CAPTURE.md) · [Native review](NATIVE_GAMEPLAY_REVIEW.md)
