# Blender-to-Unreal asset creation and independent review

Use this workflow for an Aamchi Mumbai Game asset that another person can open, inspect, and review before it enters Ranwar. Blender owns editable geometry, rigging, UVs, and source material authoring. The exchange carries approved geometry, clips, and maps. Each runtime owns its own shaders, settings, animation logic, and collision behavior. Use present-day Mumbai references and retain the game's modest Windows and Android targets. [Game asset direction](../ASSET_PRODUCTION_PLAN.md#visual-direction-and-review) · [Project specification](../OPEN_WORLD_GAME_SPEC.md)

## Choose the asset and its first proof

| Asset | Start with | First review outside the game |
| --- | --- | --- |
| Omkar, Ira, or another character | Aligned front, profile, and rear style sheets, clothing and hair references, scale, skeleton contract, hardest pose | Watch one bound character complete the hardest movement in a neutral Blender scene. Import the same actor and clip into the Skeletal Mesh/Animation editors of a clean Unreal project. |
| Wardrobe, carried item, and rider equipment | Character fit version, story stage, slot or socket, grip/pivot, coverage, and a fallback | Equip and remove two combinations, compare idle and action poses, watch the hand or seat contact through motion, and record the item-to-skeleton pairing. |
| Vehicle or interactive prop | Measured body, real shape references, contact planes, moving parts and gameplay pivot | Show wheel, steering, door, hinge, or grip motion at real scale and inspect collision separately. For a vehicle, use a rigged character or seat reference and a steering pose. |
| Environment module or street kit | Dated site packet, road and approach, repeatable dimensions, materials, collision and cadence | Assemble a corner plus repeated bays, place a human-scale reference, and compare assembly, seams, lighting and collision in a clean Unreal map. |
| Surface, trim sheet, or decal | Real samples and intended scale, material states, UV and channel contract | Apply the same source maps to a flat swatch and the intended model under fixed lighting, then compare near and gameplay-distance views in Blender and Unreal. |

Load the matching specialty guide for the complete steps. [Characters and equipment](CHARACTER_ASSET_PIPELINE.md) · [Realistic environments](ENVIRONMENT_ASSET_PIPELINE.md) · [Texture workshop](TEXTURE_WORKSHOP.md) · [Modeling baseline](BLENDER.md) · [Video tutorial study](ASSET_TUTORIAL_STUDY.md)

## One asset, one version, one evidence folder

1. **Write a small brief.** Give the asset a stable ID, revision and category. Name its intended appearance, current-day reference location or character, viewing distance, interactions, compatible rig or module version, target runtimes, and initial technical allowances. Link the relevant existing owner. Start with one risky part such as a closed hand on a parcel, a kurta shoulder through a turn, a repeat façade seam, or a glossy normal-map bevel under raking light.
2. **Record the sources.** Log the artist or publisher, source link, acquisition date, exact files and hashes, permission for commercial runtime use, standalone redistribution terms, credit text and edits. File-level restrictions can differ between model, textures, maps, fonts, scan subjects, software, and AI-generated outputs. Keep reference-only imagery in its study location. Use own photography or correctly licensed material when a photo will supply texture pixels or reconstruction geometry. A tutorial or model viewer is a reference for method and inspection. [Reference register](../../assets/references/REFERENCE_REGISTER.md) · [Third-party ledger](../THIRD_PARTY.md) · [MotionGraphics commercial-use guidance](../../../MotionGraphics/docs/COMMERCIAL-USE.md)
3. **Prove the interaction at real scale.** Use a metre calibration object or known matched dimensions, identify the contact origin and front axis, and test the feature in an empty Blender scene with minimal geometry. Measure against a paired object such as a grip, wheel, curb, or doorway. Capture the same beginning, contact, and ending views after each material or rig change. [MotionGraphics production evidence](../../../MotionGraphics/.github/skills/video-launcher/references/production-quality.md)
4. **Author the asset.** Keep a clean export collection separate from lights, cameras, photo references, sculpt sources and fixtures. For a complex mesh, retain the source and high/low versions or the editable modifiers, prepare stable topology and triangulation for normal bakes, set UV and material assignments, then define intended LODs or a simpler fallback. Keep collision and animation fixtures clearly named. Apply and inspect transforms according to the asset contract, especially before skinning. Auto-generated meshes need explicit dimensional, topology, rights and cleanup review before they enter this same process.
5. **Build materials from source maps.** Record the UV set, scale, map dimensions, color space, metallic/roughness/AO channel assignments, normal orientation, and any per-platform texture changes. Save source maps and recipe alongside the edit files. Compare both the material swatch and the real surface. Review microdetail, wear and wetness in neutral, grazing and street-like light. [Texture recipes and troubleshooting](TEXTURE_WORKSHOP.md)
6. **Export and inspect the exchange.** For a portable PBR review use a self-contained GLB where the features transfer. For Unreal skinned assets use an explicitly checked FBX import route when the skeleton, animations, sockets or morphs require it. Save animation-only FBXs separately if using that path. For static collision or explicit LOD transfer, use the owning FBX procedure and verify the result in the Static Mesh Editor. Keep external source maps as well, since complex Blender shader networks and engine-specific settings need reconstruction. Record tool versions, evaluated dimensions, axes, pivot, material slot order, export options and exact hashes. [Epic FBX pipeline](https://dev.epicgames.com/documentation/unreal-engine/fbx-content-pipeline-in-unreal-engine?application_version=5.8) · [Epic Interchange import options](https://dev.epicgames.com/documentation/unreal-engine/interchange-import-reference-in-unreal-engine?application_version=5.8) · [Blender glTF exporter](https://docs.blender.org/manual/en/5.3/addons/scene_gltf2.html)

Keep exported drafts and independent proof in an ignored directory such as `builds/local/asset-lab/<asset-id>/<revision>/`. Version the evidence with the exchange it tests. Retain the game's normal source locations for assets ready to integrate. The private review package can be as small as a single exchange file plus its receipt.

```text
<asset-id>/<revision>/
  brief.md
  sources.md
  source/                  .blend, source maps or editable authoring recipe
  exchange/                .glb and/or .fbx, approved maps and clips
  UnrealReview/            optional isolated .uproject and its Content
  evidence/                Blender and Unreal checks, stills, motion, issues
  manifest.json            asset identity, settings, file hashes, review states
```

Record whether a package is private review, in-game delivery, or transferable source. Include only files eligible for the intended audience and use. With restricted source rights, use a private dependency reference or a suitable replacement for the transferable review package.

## Review without the game

### Clean Blender check

1. Open a factory-empty scene and import only the exact GLB or FBX the reviewer receives. Use safe loading for the supplied file and a trusted local verification script if automation helps. Check the outliner for unexpected meshes, material slots and imported animations. Compare object and armature axes to the declared front and up axes.
2. Measure the bounding dimensions and important contact points. Confirm the origin using the paired fixture. Inspect face orientation, hard edges, UV seams, deformed topology, and attachment motion where applicable. For a modular kit, snap repeated parts together and inspect both end conditions.
3. Inspect resolved texture paths and colorspaces. Render a neutral front or three-quarter view and a detail view with side light. Use a fixed lens or orthographic view, exposure and white balance for comparison. For a rig, outfit, door or wheel, save an uncut clip or scrub the complete action at normal speed and frame-by-frame through the worst pose. Store the `.blend` or the exact scene/setup recipe and screenshots with the receipt.
4. Reopen the review file from another folder or another clean session. Check that its active dependencies are packed or resolve within the package. If using a simple GLB viewer for a second opinion, compare only capabilities it supports, such as PBR texture display, bounds and embedded animation playback. [MotionGraphics measured asset review](../../../MotionGraphics/.github/skills/video-launcher/references/production-quality.md#measure-assets-contact-and-assemblies)

### Isolated Unreal check

1. Use the game-pinned Unreal version through the [build workflow](../BUILD_WORKFLOW.md). Create a blank local project under the review folder without the game's modules, generated maps or player data. Start with a separate Content folder under `/Game/AssetReview/<AssetId>/`, with a neutral map only when the asset needs a scale reference, placement, collision or moving interaction. Record the importer route, enabled plugins and actual settings. If reviewing existing `.uasset` content, use Unreal's **Migrate** command and inspect its dependency list. [Epic asset migration](https://dev.epicgames.com/documentation/unreal-engine/migrating-assets-in-unreal-engine?application_version=5.8)
2. Import the candidate, save its packages, and reopen after restart. Inspect bounds in centimetres against Blender metres, pivot orientation, triangles/sections, UVs, source map dimensions, sRGB, normal orientation and actual material assignments. Confirm importer warnings and whether it created a duplicate skeleton or material. Check dependencies in Reference Viewer or equivalent when asset packs use shared fragments.
3. For static items open the **Static Mesh Editor** and inspect intended simple or complex collision, materials, LODs and UV channels. In a neutral level place a real-scale marker and exercise openings, slopes, moving parts and adjacency where relevant. For skinned assets open the **Skeletal Mesh Editor** and animation preview, scrub the required clips, preview sockets with their attached objects, and inspect bone hierarchy, root direction, weights and any Physics Asset used by the feature. Test the same fixtures and view used in Blender. [Epic Static Mesh pipeline](https://dev.epicgames.com/documentation/unreal-engine/fbx-static-mesh-pipeline-in-unreal-engine?application_version=5.8) · [Epic Skeletal Mesh pipeline](https://dev.epicgames.com/documentation/unreal-engine/fbx-skeletal-mesh-pipeline-in-unreal-engine?application_version=5.8) · [Epic Unreal Skeleton Editor](https://dev.epicgames.com/documentation/unreal-engine/skeleton-editor-in-unreal-engine?application_version=5.8)
4. For look review use fixed cameras and neutral/directional light in the preview scene or neutral map. Include a similar surface with known appearance. Compare shape, texture direction, roughness transitions and reduced-distance readability. If import is automated, keep the commandlet receipt and visual result as separate observations. A null-renderer run checks imported data. A rendered review checks material and motion appearance.
5. **Hand the candidate off for integration** once its standalone scope passes. Restore the actual game camera, streaming/collision, traffic, runtime input, gameplay animation and device settings in the relevant game test. Log standalone acceptance and integration acceptance independently. The current Android route uses Godot and needs its own runtime material, memory and device evidence. [Unreal game integration](UNREAL.md) · [Playtest and device acceptance](PLAYTEST.md)

## Diagnose before re-exporting

| Finding | First isolation step |
| --- | --- |
| Approximate 100× scale difference or rotated rig | Check which tool applied metres/centimetres and axis conversion. Compare the same calibration object before editing vertices, socket offsets or animation. |
| Correct source color with strange gloss or engraved bumps | Put the mesh beside its swatch. Inspect data-map sRGB, channels, normal Y orientation, sampler/compression and imported multipliers. Correct one variable, then compare under the same grazing light. |
| Missing material after reopen | Move the portable review package to a different local folder and reopen. Identify unresolved Blender external paths or Unreal dependencies. Repair the exchange and reimport. |
| Outfit slides, duplicates, or clips | Verify the base rig and compatible skin weights, socket owner and prop pivot. Test the earliest bad frame and fix the source before adjusting cosmetic offsets in game. |
| Unreal shows fewer triangles than Blender | Compare the imported source mesh description, actual render LOD and Nanite fallback separately. Compare target silhouette under the same light before treating a count difference as geometry loss. [Epic Nanite fallback settings](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FMeshNaniteSettings) |
| Large environment looks good alone and performs poorly repeated | Measure assembled renders with fixed lighting and camera. Compare visible material sections, texture residency, repeated geometry strategy, collision shapes and LOD thresholds on the intended device. |

## Reusable acceptance receipt

```text
Asset ID / revision / intended stage / intended audience
Reference and rights record / files modified / approval or pending issue
Blender + UE versions / importer and export settings / exact SHA-256s
Reference dimensions and axes / pivot / intended contact / measured result by tool
Topology / UV / material slots / texture channels / rig and animation / collision / LOD
Blender close-up and normal-sized proof / UE asset editor and preview proof
Fixture or clip range / observed result / evidence links / reviewer and date
Standalone technical, standalone visual, in-game, and target device results
Known defects / next narrow change
```

The first rollout pairs a wardrobe fit and parcel handoff for both protagonists with one independently inspectable Hill Road frontage and material swatch. Finish one representative package before expanding to every loadout or street. Each specialty guide owns the exact proposed contents and acceptance tests.

## Worked check · Hill Road shutter

The existing shutter has a [completed standalone import receipt](../../builds/local/asset-lab/hill-road-shutter-pilot/README.md). Blender rendered the three-map GLB, then reopened the packed review scene from a different directory. A separate Unreal Editor 5.8.4 project measured the same dimensions and 552 source triangles and resolved all three saved texture dependencies. It recorded 252 triangles in the default Nanite fallback. The receipt links the portable GLB, both editable review projects, the render and the commands used. Unreal visual review and game acceptance are recorded separately.
