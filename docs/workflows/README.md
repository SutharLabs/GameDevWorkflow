# Workflow index

Start with the consumer game's instructions, current worktree, and agreed outcome. Read the narrowest useful guide and record the workflow revision used.

| Task | Guide |
| --- | --- |
| Add or extend an open-world district | [Open-world starting sequence](#open-world-starting-sequence) |
| Plan, measure, recreate, and review a playable area | [Area recreation](AREA_RECREATION.md) · [Greybox lock](GREYBOX_LOCK.md) |
| Design and deliver playable characters, vehicles, props, or environment kits | [Asset design](ASSET_DESIGN.md) · [Asset creation](ASSET_CREATION.md) · [Environment pipeline](ENVIRONMENT_ASSET_PIPELINE.md) · [Characters and equipment](CHARACTER_ASSET_PIPELINE.md) |
| Acquire, download, or promote third-party game assets | [Asset intake and promotion](ASSET_INTAKE.md) |
| Model, texture, or import an asset | [Blender](BLENDER.md) · [Piece-by-Piece 3D & CC0 Intake](PIECE_BY_PIECE_3D_WORKFLOW.md) · [Texture workshop](TEXTURE_WORKSHOP.md) · [Unreal](UNREAL.md) |
| Recreate a vehicle or real-world hard-surface asset and verify its moving parts | [Reference-led hard-surface assets](REFERENCE_LED_3D_ASSETS.md) |
| Change gameplay, animation, audio, VFX, UI, or input | [Gameplay](GAMEPLAY.md) · [Native gameplay review](NATIVE_GAMEPLAY_REVIEW.md) · [UI design](UI_DESIGN.md) |
| Author or review localized UI, map labels, façade signs, or decals | [Hindi and Marathi text](LOCALIZED_TEXT.md) |
| Test or capture a feature | [Playtest](PLAYTEST.md) · [Demo capture](DEMO_CAPTURE.md) |
| Coordinate agents or use editor tools | [Agent ownership](../AGENT_WORKFLOW.md) · [Agent tooling](AGENT_TOOLING.md) |
| Verify a build, archive a patch, or prepare a release | [Build workflow](../BUILD_WORKFLOW.md) · [Git and release](GIT_AND_RELEASE.md) |

## Open-world starting sequence

1. Define the world frame, access classes, and area boundaries. Register a short route from an existing approach through the new area to a usable exit or turnaround. [Area recreation](AREA_RECREATION.md#world-frame-and-route-data)
2. Prove the route in greybox with the intended player and any vehicles. Then integrate collision, visuals, streaming and map displays against the same route record. [Greybox lock](GREYBOX_LOCK.md) · [Gameplay](GAMEPLAY.md#open-world-routes-and-residency) · [Maps and controls](UI_DESIGN.md#open-world-map-views)
3. Walk or drive the completed route with the intended inputs. Match reference views, test busy and re-entry conditions, and save evidence tied to the exact packaged build. [Playtest](PLAYTEST.md#open-world-route-coverage)

## Handoff between sessions

Record the request and decisions, game and workflow revisions, local changes, owned files, exact commands and settings, actual test outcomes, artifact identities, and remaining checks. Keep results with their original build and device context. If a revision changes a workflow, review its links and test its commands in a separate sample project.
