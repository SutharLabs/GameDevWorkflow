# Playtest and acceptance

Use this workflow to reproduce defects, accept a change, verify a packaged build or report phase progress. The [phase tracker](../PHASE_PROGRESS.md) owns acceptance status and the [development specification](../OPEN_WORLD_GAME_SPEC.md#performance-and-evidence-protocol) owns measured playtest requirements.

## Define the proof

State the player action and the visible or persistent outcome. Name the entry point, quest stage, location, input and build where the change can be observed. If reproducing a defect, note how often it happens and what makes it stop. Save a screenshot or short clip when position, motion or UI matters.

| Example question | Small first proof | Neighboring behavior to check |
| --- | --- | --- |
| Did a model stop floating? | Compare feet or wheels against the known surface at the actual camera height | Walk or drive through the slope or curb, then observe the same contact in motion |
| Does a parcel interaction save? | Start from the same prior quest stage, interact once and reload | Repeat the action, retry after a reload and inspect the objective and balance together |
| Is a late-night street readable? | Hold the route, time, camera and preset fixed and inspect the character, path and sign | Move through the light pool and doorway in normal play, then compare daylight on the affected route |
| Does a phone menu remain usable? | Open the longest relevant page at compact landscape size | Use back, apply or cancel as appropriate and reopen from the same profile |
| Can someone launch the release? | Extract the final ZIP or install the actual APK, and verify the menu in the normal launch path | Start or continue, enter the game world, then exercise the feature or route advertised |

MotionGraphics uses a small, representative set that includes the hardest scene and a repeatable comparison. Apply that here by testing the point where the player notices the change and the next state it affects. Add scope only when the change reaches adjacent routes, input modes or engines. [MotionGraphics early proof and comparisons](../../../MotionGraphics/.github/skills/video-launcher/references/production-quality.md#prove-the-risky-scenes-before-scaling-production)

## Select the check

1. Identify the engine, source commit, working-tree changes, exact package or scene, rendering preset, device and input method. When checking a local export, consult the build receipt or hash in the [build workflow](../BUILD_WORKFLOW.md).
2. Use a focused route that exposes the change and a neighboring behavior that could regress. Start with an isolated test profile when testing startup, saves, mission progression or migration. Record whether the profile is fresh, carried forward or prepared for a specific stage.
3. Use the existing [Godot smoke and touch-preview commands](../../prototype/README.md#local-smoke-checks), [Unreal packaged checks](../BUILD_WORKFLOW.md#unreal-windows-playtest), or a manual route as appropriate. Check logs for script or import errors alongside the exit code. For before-and-after comparisons, identify both builds and keep the settings, route and camera comparable. A docs-only change needs a link and instruction check.
4. For a distributed package, launch the actual staged artifact and check the relevant gameplay entry point through the normal UI. Verify package identity, accompanying files and the release checksum. The [release workflow](GIT_AND_RELEASE.md#publish-a-requested-release) covers publication.

## Use the existing tests and routes

| Affected area | Start here | Inspect in the actual game when relevant |
| --- | --- | --- |
| Start, Continue, profile, appearance or settings | Godot startup and avatar creator checks | Launch through the title, change and apply one setting, restart, and verify branching or restored values |
| Walking, camera, animation, collisions or driving | Godot Phase 1 checks and the selected mocap, vehicle damage or pedestrian impact checks | Walk at least one uneven surface or drive the affected family through entry, steering, contact and exit. Check the player view at normal speed |
| Story, dialogue, checkpoint or money | Godot Ranwar Parcel Run and Hill Road Ledger checks | Trigger a real interaction, confirm the objective and expected speaker, observe the subtitles and audio, and reload at the relevant checkpoint |
| Unreal changes to native gameplay or import | Packaged Development smoke for logic and startup, followed by the scoped rendered route | Launch with the full Windows payload and confirm the behavior in the standalone game. Use Development flags for controlled evidence where documented |
| Android touch, package or performance | Godot touch preview during iteration, then a named physical phone for native tests | Install the intended package, exercise simultaneous movement and camera input, open menus, complete the affected route, and check suspend or return when relevant |

Use the exact current [Godot local smoke commands](../../prototype/README.md#local-smoke-checks), [Unreal build inputs and test flags](UNREAL.md) and [gameplay regression routes](GAMEPLAY.md). Preserve representative save fixtures and keep test overrides with the test record. The real player profile should remain available for ordinary play.

## Compare the same route

1. Record baseline and candidate separately. Keep engine, renderer, resolution, preset, frame cap, camera, game time and route comparable. Use the same mission and vehicle state at each capture point. Note an intentional change to one of those variables when it is the subject of the test.
2. Capture comparable views just before, during and after the action. Watch continuous motion for contact, foot placement, wheel travel, camera obstruction and transitions. A short native-resolution sample answers whether a screenshot defect is visible in play. [MotionGraphics motion and contact checks](../../../MotionGraphics/.github/skills/video-launcher/references/production-quality.md#measure-assets-contact-and-assemblies)
3. Diagnose one factor at a time when the cause is unclear. For lighting, compare geometry, shadow, direct light and exposure under the same camera before changing multiple settings. For HUD or text, compare the actual in-game font and state at playback size. Use [demo capture](DEMO_CAPTURE.md) to record reproducible images and clips.
4. Keep the resolution, preset and build role on the evidence. Label editor views, touch simulation, forced clock settings and scripted routes in the test record. Use a fresh manual run to verify ordinary controls and progression where they matter.

### Match a real street location

1. Mark the location on the map with a stable waypoint ID, the street or landmark name, and known approach direction. Record game X/Z in metres and the real-world point or Street View capture ID and date where available. Choose two visible anchors such as a junction and a door, tower or curb corner. Use dated map geometry or measured anchors to check scale and setbacks. [Area reconstruction and reference provenance](AREA_RECREATION.md) · [Ranwar reference checklist](../RANWAR_REFERENCE_CHECKLIST.md)
2. Match camera position, heading, pitch, height, field of view and aspect ratio as closely as the references allow. Capture the street approach at normal player height, an oblique view that exposes depth and adjacent structures, and the reverse approach when it clarifies access or alignment. Keep the matched baseline and candidate views at the same camera poses. Mark approximated positions, unmatched focal lengths and differences in date or occlusion.
3. Compare layout and scale before appearance. Check where the mapped footprint, setback, street edge, entrances, roofline and storeys land, then compare materials, signage, lighting and dressing. Record the visible discrepancy, its likely owner and whether a measured plan, the matched view or a traversal test supports the conclusion. Keep Street View images and crops as study evidence under the existing reference rules. [Demo capture](DEMO_CAPTURE.md) · [Area reconstruction](AREA_RECREATION.md)

### Walk and drive the complete affected routes

1. Name every route leg and write its start, end, expected direction, input mode and required waypoints. Use ordered labels such as `03-Nagrana-Waroda-mouth-on-foot` or `06-Hill-Road-westbound-old-closure-drive`. Include the original defect point, adjoining junctions, legitimate turnarounds and new boundary. Record the last reached waypoint and position if progress stops.
2. Walk the connected sidewalks, lanes, gates and thresholds at normal speed. Check the mouth of each passage from both approaches where practical, approach the actual contact or entrance and interact when the route depends on it. Watch foot planting, changes in grade, paths cut by scenery, camera obstruction and the response at any intentional barrier.
3. Drive the affected road from its approach through every changed junction to the intended exit or turnaround. Follow the mapped traffic direction and lane, including separate carriageways where present. Check complete traversal through the former defect point. Record speed or progress, the blocking position and the hit actor or collision geometry if available. Compare the rendered road, lane registration, collider, parked traffic, crossing and closure position before deciding what to move. Test the surrounding legal lanes after a change.
4. Start a new evidence leg if a test repositions the player. A still at a waypoint shows the scene at that position. A scripted test that moves the actor continuously through the checkpoints establishes traversal with that input and setup. Use an ordinary manual run for control, discoverability and player-facing access. The native `AamchiMumbai.Ranwar.StreetWalk` and `AamchiMumbai.Ranwar.StreetDrive` tests are available for the scripted check. [Native playtest cases](../../unreal/Source/MumbaiPilot/RanwarPlayableTest.cpp) · [Gameplay regression routes](GAMEPLAY.md#test-movement-world-access-traffic-and-consequences)

### Check vehicles from the street and inside

- Approach each affected vehicle through the normal prompt and the intended door, seat or boarding opening. Verify access conditions, pose alignment, camera clearance, exit onto a safe surface and the blocked-exit behavior. For a walkable coach, board from the curb, traverse the aisle and stairs to any upper deck, turn at the rear, and return through the normal exit. Capture the exterior approach and actual interior movement or seat view. [Vehicle access and driving](GAMEPLAY.md#test-movement-world-access-traffic-and-consequences)
- Drive through a representative straight, turn and curb approach, then brake and reverse where supported. Look at wheel and ground contact, driver placement through the windows, wipers and interior controls from the gameplay camera when those features are changed.
- For a taxi or auto-rickshaw fare meter, record the approved tariff, reference date, units and rounding rules. Use a known start, measured trip distance and controlled stops. Check the starting fare, a distance increment, waiting only where the tariff includes it, reset or trip end, and agreement between the visible meter and any gameplay charge. A claim about current local fares needs a dated authoritative tariff. Automated tariff math and a rendered meter drive cover separate parts of the check. [Native tariff tests](../../unreal/Source/MumbaiPilot/RanwarFareMeter.cpp) · [Native rendered driving tests](../../unreal/Source/MumbaiPilot/RanwarPlayableTest.cpp)

## Measure performance on the appropriate device

Use the [performance and evidence protocol](../OPEN_WORLD_GAME_SPEC.md#performance-and-evidence-protocol) for budgets and the full route. Its Windows starting point is 1280 × 720 Low on the named 8 GB integrated-GPU Windows 10 class. Its Android starting point is a repeated route at Low on the named Redmi variant with native touch. Match the build and settings and record actual OS, driver or renderer, hardware, input, thermal or interruption conditions and the frame cap. Record the 30 FPS target separately from recorder frame rate.

Use the spec's cold launch and warm laps, busy junction, shop handoff, pause/resume and checkpoint checks as relevant. Report p50, p95 and p99 frame times, maximum and repeating stalls, and measurable memory. When a capture slows the game, record an uncaptured baseline with the same settings. Where only source, a stronger PC or touch simulation is available, record that scope and leave the corresponding physical-device result open.

## Record what the check proves

| Evidence | Record |
| --- | --- |
| Source, import or editor | Exact command or scene, outcome, and any compiler, import or runtime errors |
| Automated smoke | Build or source revision, test selection, pass or fail result, and log |
| Matched camera views | Build and waypoint, camera poses and settings, reference date or ID, and visible comparison. Record any camera-only placement or actor repositioning |
| Rendered scripted traversal | Build, start condition, commands and overrides, ordered waypoints actually reached, movement mode, result and evidence |
| Manual gameplay | Build, normal entry and input, route actually taken, tested interactions, visible result and any limits |
| Physical device | Actual device and OS, input, configuration, duration and measurements from the agreed route |
| Package | Engine, version, commit, receipt or hash, launch result, and device coverage |

Keep the receipt chain with the evidence. Record the source commit and local changes, the asset or area manifest and its source and runtime hashes, the importer or build command, the staged map and package identity, and the log or capture produced by launching that exact package. For a vehicle with split meshes or pivots, keep the model and part manifest used by import. If an asset or package changes after capture, bind the next proof to the new receipt and identify which earlier checks still apply. [Build workflow and receipts](../BUILD_WORKFLOW.md) · [Release verification](GIT_AND_RELEASE.md)

Report Godot and Unreal results separately. A headless smoke can establish gameplay state, while a rendered check can establish visibility and an actual handset run can establish native touch. Use the Windows 10 minimum-hardware and Android 12 acceptance entries in the [phase tracker](../PHASE_PROGRESS.md) when claiming target-device coverage. Record evidence beside the affected progress item and name any checks still pending.

## Diagnose a failed or ambiguous check

| Observation | Verify next |
| --- | --- |
| A headless import exited successfully but a script failed | Read the actual import and script diagnostics, then run the closest focused check on the frozen source |
| The game launches to a blank or faint scene | Compare the package receipt, title and world at the same build. Use the step where the issue begins to separate startup, map loading, exposure and HUD |
| A staged or published executable differs from the one tested | Identify the full package and expected hashes, then check the exact delivered files before attaching earlier evidence to them |
| A model looks washed out or fails on Low | Keep camera and time fixed. Compare materials and lighting in the actual affected build, then retest at the chosen preset |
| A capture encodes but gameplay feels uneven | Inspect the clip and measure the game on the target route. Compare frame-time data with and without recording |

For a handoff, use the [shared handoff record](README.md#handoff-between-chats). Include expected and observed behavior, commands or input, build identity, route and profile, outcomes and evidence paths. Name the next test that would settle a remaining question. [MotionGraphics technical and visual evidence separation](../../../MotionGraphics/.github/skills/video-launcher/references/production-quality.md#separate-technical-completion-from-visual-acceptance)
