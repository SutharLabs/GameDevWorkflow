# Native gameplay integration and review

Use this guide when a change must look, sound, or respond correctly through the regular game entry point. Start with the owning workflow. Use this guide to define the contracts and comparisons most likely to expose integration defects.

## Choose the owning workflow

| Mr. Mak skill | Aamchi owner | Practice added here |
| --- | --- | --- |
| `gameplay-visual-review` | [Playtest and acceptance](PLAYTEST.md) · [Demo capture](DEMO_CAPTURE.md) | Controlled native OFF/ON comparison and evidence labels |
| `blender-game-animation`, `game-animation-integration` | [Character pipeline](CHARACTER_ASSET_PIPELINE.md) · [Blender](BLENDER.md) · [Gameplay](GAMEPLAY.md) | Bind basis, interrupted turns, stride phase, event cancellation |
| `game-vfx-workflow` | [Gameplay](GAMEPLAY.md) · [Playtest and acceptance](PLAYTEST.md) | Event ownership, space, cleanup and fallback |
| `game-audio-workflow` | [Gameplay](GAMEPLAY.md) · [Build and performance owners](../OPEN_WORLD_GAME_SPEC.md#performance-and-evidence-protocol) | Event-to-take mapping, native mix and repetition checks |
| `game-ui-workflow` | [In-game UI design](UI_DESIGN.md) | Native state and input checks behind the visual proof |
| `game-level-design` | [Environment asset pipeline](ENVIRONMENT_ASSET_PIPELINE.md) · [Gameplay](GAMEPLAY.md) | Baseline versus proposed geometry and measured route validation |
| `feature-handoff`, `plan` | [Workflow handoff](README.md#handoff-between-chats) · [Project record](../PROJECT_RECORD.md) | A repeatable scenario, named owners and test state |

## Compare with the native game

1. Pick a short scenario where the change is observable. Use the affected engine, exact build, same profile and mission state, camera, input, time of day, resolution, preset and route. Record any uncontrolled traffic, pedestrians or timing. Use an existing flag only when it controls the real code path. Otherwise pair a baseline and candidate build and record both revisions.
2. With the change off and then on, perform the same input from the same start. Record the onset, the active moment and the exit in continuous normal-speed footage at the gameplay camera. A slow-motion crop or free camera can answer a secondary question about contact or clipping. Keep the normal take as the main proof. For visual-only review, omit unrelated narration or music from the capture. Keep audio on when it is a test subject.
3. Check behavior and appearance independently. For a cosmetic change, use current state or event evidence to confirm that the compared route, inputs and gameplay results agree. Label evidence as concept, standalone asset, editor test, native source build, or actual package and device. Use the [build workflow](../BUILD_WORKFLOW.md) and [performance protocol](../OPEN_WORLD_GAME_SPEC.md#performance-and-evidence-protocol) for engine and device claims.

## Animation and event handoff

- Record model and clip revisions, skeleton paths, bind basis, axes, units, loop flags, sample range and markers in seconds and source frames. In Blender, identify the rig, Action and slot explicitly. Verify ordinary playback after reopening. For separately exported clips, compare evaluated poses on the runtime model in a fresh import, including the first frame, support contacts and the loop seam.
- Name the system that owns world translation and yaw. Treat model-forward correction, controller heading and authored turn as separate values. On a left or right turn interrupted by a walk, run or reverse input, compare the outgoing foot and knee pose against candidate gait phases in body space. If the exit swaps the planted foot, choose a compatible phase and advance it normally. Cache measurements at import or setup where useful. Keep the game’s movement speed and response behavior as the comparison baseline.
- Check a full turn, partial left and right turns, a sudden reverse, stop/start, and the adjacent jump, impact, mounting or parcel action if affected. Inspect contact and pose continuity at normal speed. Bind footsteps and attachments to the actual contact or release event through the runtime owner. Exercise cancellation before the event and confirm that retries do not duplicate it. [Character pipeline](CHARACTER_ASSET_PIPELINE.md) · [Gameplay regression routes](GAMEPLAY.md)

## VFX lifecycle

For each layer, record its asset ID, gameplay event or state, recipient, attachment, begin/hold/end, visibility, cleanup and resource owner. A splash or dust hit is a one-shot at its world contact. An attached emitter follows its owner, and particles already left behind keep their world position when appropriate. Treat continuous status as one live instance per intended actor or area. Use the owning event before adding visual timing constants.

| Case | Native check |
| --- | --- |
| Trigger and cancellation | A confirmed contact produces one effect at the measured contact point. An interrupted approach produces no later contact effect. |
| Refresh and exit | Refresh updates the current effect. Pause, boundary exit, respawn or despawn stops emission and lets existing particles finish or release as specified. |
| Teleport, re-entry and reuse | Reset the trail history on discontinuous moves. Reenter the area or reuse an emitter without stale positions, tints or duplicate resources. |
| Readability and cost | Observe the effect against day and night backgrounds, through camera movement and among traffic or pedestrians. Check a busy instance count, frame cost and the target preset’s fallback when relevant. |

An example review is ordinary curb travel with a proposed wheel-contact effect. Compare OFF and ON on the same drive, then repeat while braking, leaving the route and entering it again. Check steering response, traversable curbs and collision results against the original drive. [Gameplay movement and traffic](GAMEPLAY.md#test-movement-world-access-traffic-and-consequences)

## Audio event matrix

Keep the editable source and runtime asset identifiable with a stable take ID, license/source, file path, edit settings and optional delivery hash. Link the actual event or state that plays it. Record the chosen bus, spatial origin, volume control, variations, repeat/concurrency behavior and released or cancelled state. Audition both the isolated file and the game mix on the intended route.

| Event | Anchor to confirm | Variation and failure case |
| --- | --- | --- |
| Footsteps | Planted foot or verified distance/phase on the traveled surface | Walk, run, stop and land. Keep a surface change audible and listen for double triggers during transitions. |
| Vehicle loop or contact | The owning vehicle state for the loop and actual contact for a one-shot | Enter, accelerate, brake, collide, exit or reset. Check no stuck loop across pause or vehicle reuse. |
| Dialogue and handoff | The active interaction and authoritative speech/progression event | Repeat, interrupt and return from pause. Check intelligibility, subtitle alignment and the dialogue volume setting. |
| Ambience and UI | The current area/state or confirmed UI action | Cross an area boundary and return. Check fade, loop seam, overlap with speech and mute/persistence as relevant. |

## UI states and level traversal

- **UI** Use a native capture with the normal game background. For the affected HUD or menu, list each displayed datum and its owner, each input and the resulting state. Exercise the relevant normal, focused, selected, disabled, empty and overflow states. On input-capable platforms, check keyboard or controller focus and touch as supported, and prove that consuming the Tap/Click or Back action through the UI cannot also activate a world action. Reopen to test persisted changes. [UI owners and examples](UI_DESIGN.md)
- **Level** Keep an engine scene snapshot with revision, origin, axes, units and stable marker IDs. Record changes as an editable layout or placement delta against that snapshot. Distinguish rendered surfaces, traversal rules, collision and route markers. Before applying edits, compare the saved scene revision and resolve changed placements. Test the main and alternate paths in both directions as appropriate, including spawn or checkpoint, path/door width, grade, camera occlusion, vehicle clearance and left-hand traffic when the route meets a road. A drawing supplies layout intent. Walk or drive the actual saved scene for verification. Use the existing [environment workflow](ENVIRONMENT_ASSET_PIPELINE.md) when building new modules.

## Leave a handoff that another chat can repeat

Use the [existing handoff record](README.md#handoff-between-chats). Attach the smallest scenario that demonstrates the result, its expected state, clip or event markers, and any evidence paths. Include the exact build and source revision, scope, affected platform, setting changes or test overrides, whom or what the data belongs to, and any current background work. State which decisions were approved, what was implemented, what agent checks ran, and which visual or device checks remain open. Return durable acceptance to the [phase tracker](../PHASE_PROGRESS.md) or asset ledger once confirmed.

## Provenance

Adapted for this workspace on 24 November 2026 from Mr. Mak Workspace commit `f096373fd0a7d02ce97d18ec5ce68c6bfcb98b54` and its original MIT-licensed workflow documentation, copyright 2026 Mr. Mak Workspace contributors. The source includes game-specific guides and companion resources. This adaptation uses the existing Aamchi tooling and owners. [Pinned skill index](https://github.com/witnesstodark/mr-mak-workspace/blob/f096373fd0a7d02ce97d18ec5ce68c6bfcb98b54/docs/skills.md) · [Pinned license](https://github.com/witnesstodark/mr-mak-workspace/blob/f096373fd0a7d02ce97d18ec5ce68c6bfcb98b54/LICENSE)
