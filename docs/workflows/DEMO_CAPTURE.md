# Gameplay demo capture

Use this workflow for gameplay clips, matched screenshots, feature walkthroughs and behind-the-scenes footage. State who will watch, what action or change they need to see, which build can show it and how the clip will be used. A short bug reproduction can use one continuous take. A public montage or comparative devlog benefits from a shot list, an early capture test and an edit record. [MotionGraphics video launcher](../../../MotionGraphics/.github/skills/video-launcher/SKILL.md) · [MotionGraphics production quality](../../../MotionGraphics/.github/skills/video-launcher/references/production-quality.md)

## Choose the capture surface

| Needed evidence | Capture from | Identify in the handoff |
| --- | --- | --- |
| Normal Windows gameplay | The complete Unreal Development package or the stable Godot Windows executable for private iteration. Use the named, authorized package if demonstrating an existing release. | Engine, package configuration, hardware, input, quality, and live play. |
| Native Android gameplay | The actual installed Godot APK on the named phone, using native touch when touch is the subject. | APK identity, exact phone variant, OS, renderer, display, in-game render resolution if known, preset and recorder. |
| Touch layout preview | Godot with `--touch-preview` on desktop. | Simulated touch on desktop. Reserve physical touch, ergonomics and device performance conclusions for native Android. |
| Matched visual or scripted test | A packaged build with repeatable start conditions and recorded time, camera or test overrides. Use real rendered output for lighting, animation or readability. | The comparison variable, what was held stable, every override and any unmatched state. |
| Behind the scenes | Runtime play, editor view, Blender preview, authoring references or an edited combination. | Label the source of each visual that could be mistaken for current player-facing gameplay. Mark concept imagery and authored geographic details when relevant. |

The stable Windows launch points are `builds/local/unreal-windows/Windows/AamchiMumbaiUnreal.exe` with its complete folder and `builds/local/Aamchi Mumbai Game.exe` for Godot. The Unreal Development playtest currently defaults to DirectX 11 / SM5. For a modest-device comparison, use the spec's **1280 × 720 Low with a 30 FPS game target** on the named PC and its separate Low-profile Android route. Record higher settings, desktop simulation and any difference between output and native render resolution. [Build and receipt paths](../BUILD_WORKFLOW.md) · [Unreal Windows development build](../../unreal/README.md#unreal-windows-development-build) · [Godot local debug exports](../../prototype/README.md#local-debug-exports) · [Performance and evidence protocol](../OPEN_WORLD_GAME_SPEC.md#performance-and-evidence-protocol)

## Plan the take around visible actions

1. Record the capture purpose and intended output. Choose landscape walkthrough, aspect-matched QA stills or a separately composed portrait cut. Decide whether to capture game audio, a microphone track or both. For visual QA, keep an original take with the settings and HUD state under review.
2. Identify the build before recording. Save the source revision, local edits included, engine and configuration and package receipt or digest. Copy the Unreal `Windows/BuildReceipt.json` or record the Godot `builds/local/windows-build.json` details as applicable. For an APK, keep the file digest and the app version shown on the actual device. A dirty source revision needs enough file or asset context to distinguish its changes from the baseline.
3. Choose a clean entry, named checkpoint or specific free-roam state. Use a dedicated capture profile through the normal UI. Use the isolated scratch profile required by any Unreal automation fixture used for evidence. Preserve the player's everyday profile. Record prior mission completion, avatar and appearance, time, vehicle family and any active objective or alert that can change the take. [Unreal profile and smoke handling](../BUILD_WORKFLOW.md#unreal-windows-playtest) · [Unreal playable test](../../unreal/Source/MumbaiPilot/RanwarPlayableTest.cpp)
4. Give each shot a start condition, subject, action and visible result. Note a landmark or camera view, what needs to be legible and what sound belongs to the action. For a narrated clip, match the claim to the actual change on screen and check the recorded line length before locking the cut. [MotionGraphics shot list template](../../../MotionGraphics/.github/skills/video-launcher/templates/shotlist.md)
5. Rehearse the hardest moment first. Examples include a caption over a bright doorway, leaving a vehicle at a curb, a moving driver through reflective glass and an interaction where a prompt, caption and map compete for space. Capture 5–15 seconds at the intended recording settings, check the actual file and fix focus, input or audio issues before committing to a long take. [MotionGraphics representative proofs](../../../MotionGraphics/.github/skills/video-launcher/references/production-quality.md#prove-the-risky-scenes-before-scaling-production)

| Field | Example for a parcel pickup shot |
| --- | --- |
| Start | Parcel Run active, on foot on Hill Road, Ravi ahead at Nagrana Lane. |
| Subject → action → visible result | Player approaches Ravi → presses Interact once → conversation and parcel receipt occur → HUD points toward Kavita. |
| Framing | Ordinary third-person view with feet, Ravi and the lane entrance visible. Leave space for the prompt and bottom subtitle lane. |
| Audio | Original dialogue and street sound. Check the character line, pickup audio and objective timing together. |
| Proof | Show approach, prompt, contact, updated objective and departure. Keep the take continuous across the handoff. |
| Alternate take | Smaller landscape view or native touch to check the same cue with the touch controls visible. |

## Record gameplay in the intended conditions

- Use a configured local recorder available on the actual machine or the phone's screen recorder. Use game/window capture on Windows if the installed recorder supports it. Record the chosen capture source, canvas and output dimensions, recorder frame rate, codec, audio tracks and any encoder drops. On a phone, lock the intended orientation where possible, check that internal game audio was recorded and record whether the device exposed those controls. Verify audio by playing back a sample.
- Confirm the title, build and profile in the test take. Use the game window's regular camera and controls during a normal-play take. Keep the live clock and existing audio and HUD behavior. Use fictional profile names, keep notifications and unrelated desktop UI out of frame, and check that starting or stopping the recorder does not send unintended game input.
- Use the same start, route, landmarks, camera heading, distance, field of view where controllable, aspect, preset, HUD and clock for matched takes. Record deliberate changes in one row. Flag incidental changes such as a different parked fleet, NPC positions or animation phase. Where exact matching is impractical, compare the closest route segments and state the difference.
- Keep the recording rate and measured game rate as separate values. Log both if relevant, including the game frame cap, VSync and observable dropped or duplicate recording frames. Record an uncaptured run under the same settings when the recorder changes pacing or thermals. Use the performance/evidence workflow to support any minimum-device claim. [Playtest performance procedure](PLAYTEST.md#measure-performance-on-the-appropriate-device)
- Save the unedited take after a useful pass, including the lead-in and the resolved action. If a take shows a bug, record the timestamp, expected result, actual result and reproducibility before repeating. Keep it with the review evidence even if a later take succeeds.

## Example route · First arrival to parcel handoff

1. Begin at the title with a dedicated fresh profile. Record **New Game** and the St Peter's BEST arrival. Use a take with regular audio and HUD if the goal is showing what a new player sees and hears. Hold a moment after the playable view is established so the viewer can recognize the stop and the first objective.
2. In Unreal, approach Anjali and follow the job-board route described in its playtest. In Godot, follow the active route in the current build to the **Ranwar Deliveries** notice board, recording any arrival dialogue that plays. Keep the prompt, interact input, player's movement and new objective in view. [Unreal arrival and Parcel Run](../../unreal/README.md) · [Godot Parcel Run](../../prototype/README.md#ranwar-parcel-run)
3. Walk to Ravi on the Hill Road end of Nagrana Lane and press **Interact** when offered. Show the route heading, pickup and new objective. If the edit includes driving, keep a distinct vehicle segment with normal entry, steering and exit. Use the legitimate walking shortcut on foot and a driveable street route when in a vehicle.
4. Meet Kavita on foot at the Waroda Road end. Record the handoff, sound or subtitle if present and the **₹500** result on a profile with no prior completion. Include enough of the aftermath to show the next objective or story lead. For a reward acceptance check, use a separate repeat/relaunch proof. [Mission and reward checks](GAMEPLAY.md) · [Playable route evidence](PLAYTEST.md)
5. Mark any condensed travel or time jump in the edit log. Keep receipt, transition and reward timing at normal speed for any cut used to demonstrate those behaviors.

## Example route · Match daytime, dusk and night in Unreal

1. Pick an ordinary gameplay viewpoint that shows the BEST shelter, road and a practical lamp. A second position at a shop threshold helps check interior fill. Save a reference view and note the position, facing, resolution, preset and UI state so the positions are reproducible.
2. For a Development comparison, relaunch the same complete package once per clock value. Use `-RanwarTime=630` for 10:30, `-RanwarTime=1050` for 17:30 and `-RanwarTime=1290` for 21:30. Each flag freezes the clock for that run. Keep the rest of the setup stable and allow automatic exposure to settle consistently at each view. Record if exposure is the behavior under review. [Unreal daylight and practical lights](../../unreal/ContentSource/RANWAR_STREET.md#native-daylight-and-practical-lights)
3. Capture matched stills to compare the horizon, sky, shelter, lamp surfaces and sidewalk contrast. Record a short clip at the intended recording rate if motion or temporal behavior is in scope. Review curb and door visibility, light pools, blown highlights and subtitle/map contrast. A separate live-clock run demonstrates the transition itself. Identify fixed-clock, menu preview and editor takes by their capture method. [Development menu preview flags](../../unreal/Source/MumbaiPilot/RanwarPlayerController.cpp)
4. For a regression, compare the baseline and candidate at one clock position first. Change the system under test while holding camera, route and the other image settings stable. Trace whether geometry, surface color, light, shadow or exposure accounts for a difference before applying an edit grade. [MotionGraphics render-quality diagnostics](../../../MotionGraphics/.github/skills/video-launcher/references/render-quality.md)

## Organize raw takes, edits and delivery copies

Use one private subfolder under ignored `builds/local/` per capture set. For example, `builds/local/captures/<date>-<feature>-<platform>/` can contain `raw/` for original recordings, `review/` for stills and notes, `edit/` for project files and cut decisions, and `out/` for reviewed exports. A take name such as `03-parcel-pickup-unreal-win-t02.mkv` identifies order, subject, runtime and repeat. Reflect the recorder's actual container and keep its original file when creating an export. [MotionGraphics output locations](../../../MotionGraphics/.github/skills/video-launcher/references/outputs.md) · [MotionGraphics raw and edit separation](../../../MotionGraphics/.github/skills/footage-editor/SKILL.md)

- Keep an edit decision list for relevant cuts and a mapping from output time back to the source take and source time. Note speed changes, crop or fit, audio gain, music and overlays. Keep native game captions visible when their behavior matters. Check separate narration captions manually for local names and timing, especially when using transcription.
- Keep vehicle and street audio representative in gameplay clips. Record game audio separately from narration when possible. Compare the relative loudness of idle, throttle, walking, dialogue and ambience in the original when evaluating audio. Save the mixed devlog separately so narration ducking, gain correction or music remains easy to identify.
- For 9:16 delivery, compose the important action and necessary text for the visible destination player. Verify the current destination overlay and preview. Fit and pad original landscape gameplay when cropping would remove the objective, map, steering action or caption. Use a dedicated shot when the fitted view is too small. Review real output at common phone display widths and throughout the action. Treat the YouTube banner's TV/mobile crop as branding guidance for that banner. [MotionGraphics Shorts layout](../../../MotionGraphics/.github/skills/video-launcher/references/shorts-layout.md) · [Game YouTube assets](../../assets/yt/README.md)
- If the task includes editing the team's recordings into a MotionGraphics production, start that film in the MotionGraphics workspace and follow its launcher, brand choice, local media and output rules. Use the footage-editor procedure where it fits. Keep the Aamchi Mumbai Game raw evidence linked to its game build. [MotionGraphics workspace](../../../MotionGraphics/AGENTS.md) · [MotionGraphics always-on production rules](../../../MotionGraphics/.github/copilot-instructions.md) · [Game brand](../BRAND.md) · [Third-party credits](../THIRD_PARTY.md)

## Verify what the delivery shows

| Check | Evidence |
| --- | --- |
| Technical | Play the exported file and verify aspect, resolution, rate, duration, audio tracks and decode. If FFmpeg is available, the commands below can inspect metadata and decode the media. |
| Continuous action | Watch the whole export. Inspect frame zero, approach, interaction, payoff, transitions and the ending. Check contact, camera motion and visible cues in motion as well as in stills. |
| Readability and audio | Check normal playback size, then inspect native frames and the target phone-size view where relevant. Listen for clipped speech, door or collision transients, contact timing, repeated footsteps and camera or audio sync. Compare subtitle/speaker text to the actual line. |
| Claim and scope | Link the relevant timestamp to observed behavior. For scripted, editor or graded footage, identify the source or change affecting interpretation. Link timed route metrics separately from video when describing performance. |
| Delivery | Hand off the exact media paths, capture note, source take or cut map where useful, and open limits. Keep evidence private unless requested. Upload to YouTube only with the user's explicit authorization. |

Optional commands from PowerShell with FFmpeg on the path. Set the file path to the actual export.

```powershell
$takeFile = 'builds/local/captures/<capture-id>/out/<export>.mp4'
ffprobe -v error -show_format -show_streams $takeFile
ffmpeg -v error -xerror -i $takeFile -map '0:v:0' -map '0:a?' -f null -
```

## Capture note template

```text
Intent / intended viewer / output and aspect
Build source / dirty scope / engine / configuration / receipt or hash
Device and OS / renderer / preset / dimensions / game frame cap and VSync
Recorder / input source / output dimensions and rate / codec / audio tracks
Profile and avatar / entry state / route / clock, flags and camera overrides
Shot or take ID / raw path / relevant time range / action and visible result
Export path / cut or crop note / credits / technical check / viewed intervals
Affected test or feature / findings / known differences / pending coverage
```
