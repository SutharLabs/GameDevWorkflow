# Playtest and acceptance

Use the relevant engine, supported input, versioned build, clean test profile, and a reproducible route or scene. Define expected behavior and the test boundary before starting. Combine a fast source check with a rendered or actual package check when the affected system needs it.

## Record what the check proves

- Exact source and package identity, engine and version, device and OS.
- Scene, route, profile state, input, resolution, preset and repeat conditions.
- Command or manual steps, expected and actual behavior, logs, frames, and observed distance or timing.
- Pass, Fail or Pending for each named check. Identify which devices or platforms still need a run.
- Blocker stops the intended launch, route, or progression. Major breaks a significant requirement. Minor affects a playable case. Cosmetic describes a visual-only issue.

## Diagnose a failed or ambiguous check

Reproduce once from a known state, identify the first divergence, and reduce to a small representative input. Record failures before retrying. Retain the candidate and comparison evidence long enough to confirm the fix. Add a focused regression when existing checks could miss the issue. [Demo capture](DEMO_CAPTURE.md) · [Native review](NATIVE_GAMEPLAY_REVIEW.md)
