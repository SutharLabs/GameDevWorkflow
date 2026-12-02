# Unreal development, import and packaging

Use the game’s documented engine version, compiler and SDK. Load the exact project and expected startup map. Resolve approved asset dependencies and their revisions before comparing imports or cooking.

## Import

Record source hashes, exporter and importer versions, basis, units, pivots, slots, skeletons, texture assignments, and collision choices. For a level, confirm at least two world registration anchors, then inspect inherited shells and blockers. Inspect material and mesh fallback on the project's actual renderer and quality settings.

## Package

Run the consumer game's build entry point. An existing verified native map can be reused for standard packaging. Regeneration also requires the corresponding source exchange and project import scripts. Treat compile, cook, staging, launch and gameplay results as separate checks. Verify the staged startup map, notices, executables and data containers before promotion.

Retain the previous accepted native map and runnable package during staged verification. Launch the candidate through its default entry. When introducing a new area or replacing the active map, also exercise the recorded rollback entry with a suitable save. Confirm which layout, collision, and routes actually loaded. [Evidence types](PLAYTEST.md#match-evidence-to-the-claim)

When an iterative cook reuses stale geometry or materials, first check asset and package hashes. Rebuild the affected import in isolation or use the project's full-cook path after establishing the mismatch. Save the failing stage and log before retrying. [Build workflow](../BUILD_WORKFLOW.md) · [Playtest](PLAYTEST.md)
