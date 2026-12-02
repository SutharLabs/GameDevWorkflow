# Asset production tutorials and their Aamchi Mumbai adaptations

The six videos inform the production method. Geometry, clothing, props, textures, signs, characters and neighborhoods in the game have their own source and rights records. The study uses creator descriptions or chapters and selected timestamped frames reviewed on 24 November 2026. The timestamps below open the publisher's videos. Private working notes and extracted frames belong in the sibling MotionGraphics reference area. [MotionGraphics video-reference workflow](../../../MotionGraphics/.github/skills/video-reference/SKILL.md) · [Game asset creation](ASSET_CREATION.md)

## Character from a style sheet

Hafez Yadollahi shows the progression from garment blockout and high-poly shape to low-poly retopology, UV layout, baked maps, first texture pass and an Unreal pose/light review. The closeups make the production stages distinguishable. The final posing and presentation also show how lighting can change the impression of the same mesh. [Blocking at 0:46](https://www.youtube.com/watch?v=LjMiGuhoaK0&t=46s) · [Retopology and UVs at 1:17–1:29](https://www.youtube.com/watch?v=LjMiGuhoaK0&t=77s) · [First texture pass at 2:01](https://www.youtube.com/watch?v=LjMiGuhoaK0&t=121s) · [Lighting at 3:09](https://www.youtube.com/watch?v=LjMiGuhoaK0&t=189s)

**Use here.** Align Omkar and Ira's front/profile/rear images to the same landmarks, resolve inconsistent folds as a design decision, then make the first full-body silhouette. Split the rig, wardrobe and findings into review stages. Recreate the high-to-low strategy in Blender, keeping tooling optional. Before authoring a set of outfits, bind one body and the highest-risk clothes, run walk, seated, and parcel-contact clips, then check the neutral light and street light passes from matched views. [Character production](CHARACTER_ASSET_PIPELINE.md) · [Baking and cloth practice](TEXTURE_WORKSHOP.md#2-bake-a-small-high-to-low-test-in-blender)

## One owned task and one test

Can It Code? shows a small shared color reference and a comparison between carrying several jobs in one chat and assigning a narrow job to a fresh chat. The house example pairs Blender script changes with renders during assembly. Its separate character and low-poly tests are useful examples of reviewing a bounded output. [Palette at 1:09](https://www.youtube.com/watch?v=mjg_JUMar04&t=69s) · [Task boundaries at 1:36](https://www.youtube.com/watch?v=mjg_JUMar04&t=96s) · [Incremental Blender render at 3:12](https://www.youtube.com/watch?v=mjg_JUMar04&t=192s) · [Mesh comparison at 5:55](https://www.youtube.com/watch?v=mjg_JUMar04&t=355s)

**Use here.** Give each asset pass one ID, editable source location, current input revision and acceptance image or clip. A mesh agent owns fit and geometry, a surface agent owns mapped inputs and color-space evidence, and a review agent consumes the frozen exchange and reports what it imports. For a solo pass, use the same handoffs in sequence. Final reference and gameplay acceptance stay with the project reviewer. [Handoff between chats](README.md#handoff-between-chats)

## AI-assisted drafts and separation of parts

Stefan 3D AI shows separate parts for greater editing control, a topology inspection in Blender, image-derived material maps, and movement/rigging examples. The examples include generated assets, tool promotion and demos in more than one engine. Their direct production value here is the sequence of candidate generation, component inspection and cleanup. [Separated parts at 4:20](https://www.youtube.com/watch?v=mmpLXA-xzrQ&t=260s) · [Blender inspection at 5:23](https://www.youtube.com/watch?v=mmpLXA-xzrQ&t=323s) · [Map generation at 7:25](https://www.youtube.com/watch?v=mmpLXA-xzrQ&t=445s) · [Animation chapter at 11:58](https://www.youtube.com/watch?v=mmpLXA-xzrQ&t=718s)

**Use here.** Compare an authorized image-to-3D draft, a hand-authored blockout and a rights-cleared reusable model against the same fixture. Log reconstruction rights, cleanup time, dimensions, part separation, usable UVs, and output rights. For a character, score head, hands, joints and footwear separately and require the deformation test. Source rig weights, face likeness, or a portable PBR material may need independent authoring. [Asset sourcing decision](ASSET_DESIGN.md#choose-a-production-route-using-one-comparable-proof) · [Environment production](ENVIRONMENT_ASSET_PIPELINE.md)

## Build the world in layers

Nitrex Boy moves from geographic reference and terrain shaping through a checkerboard-scale view to terrain material and vegetation passes. The opening driving view and later wide views establish how a map is judged in motion and at several distances. The creator's terrain size claim and promoted tool are specific to that example. [Map reference at 2:07](https://www.youtube.com/watch?v=z0KU9Ha-jiw&t=127s) · [Terrain at 3:25](https://www.youtube.com/watch?v=z0KU9Ha-jiw&t=205s) · [Unreal checkerboard at 5:44](https://www.youtube.com/watch?v=z0KU9Ha-jiw&t=344s) · [Surface and vegetation passes at 8:49](https://www.youtube.com/watch?v=z0KU9Ha-jiw&t=529s)

**Use here.** Carry the order into one present-day Ranwar block. Confirm street geometry, slope, landmarks and access first. Follow with continuous frontage, measured door and curb clearances, then drains, canopies, street furniture, planted assets and material variation. Verify the dense part on foot and while approaching by vehicle before expanding layout. Retain the game's map and streaming ownership and use authorized source data for anything that becomes mesh or texture. [Ranwar environment kit](ENVIRONMENT_ASSET_PIPELINE.md)

## Keep assembly preview and runtime import distinct

rileyb3d dresses a station in Blender, opens it as a USD stage in Unreal, and uses matching exposure for review. A later import and collision pass makes the native assets and walkable scene. The texturing chapters distinguish a baked prop atlas from repetitive tiled surfaces and add local floor decals after the imported setup. [Blender to USD at 0:49](https://www.youtube.com/watch?v=Q9HNRzgRT5E&t=49s) · [Exposure sync at 2:21](https://www.youtube.com/watch?v=Q9HNRzgRT5E&t=141s) · [Import at 3:53](https://www.youtube.com/watch?v=Q9HNRzgRT5E&t=233s) · [Collision at 5:13](https://www.youtube.com/watch?v=Q9HNRzgRT5E&t=313s) · [Baked and tiled maps at 6:28](https://www.youtube.com/watch?v=Q9HNRzgRT5E&t=388s) · [Decals at 8:10](https://www.youtube.com/watch?v=Q9HNRzgRT5E&t=490s)

**Use here.** Keep Blender the layout source of an art test, compare the same camera and exposure against an isolated UE level, then import and verify each deployable mesh and its collision independently. A batch arrangement can optionally use USD for placement review. Check the UE USD Importer in the clean project, resolve texture paths, match orientation, light/exposure and box scale, and import the agreed pieces into native assets before testing. Keep the current Ranwar FBX/GLB exchange and runtime ownership as documented. [Epic USD Stage quick start](https://dev.epicgames.com/documentation/unreal-engine/usd-stage-editor-quick-start-in-unreal-engine?application_version=5.8) · [Unreal game workflow](UNREAL.md)

## Trim sheets, repeat variation and texel density

Class Creatives presents large-surface texturing, then shows facade pieces using different bands of a shared texture, alongside consistent UV scale and ways to break regular repetition. A curved fountain exercise shows trim UV positioning and the resulting material in Unreal. The commercial game examples inform technique for our own geometry, UVs and source images. [Large-scale texturing at 0:45](https://www.youtube.com/watch?v=Jn9Zl5SO4EU&t=45s) · [Facade strips at 3:40](https://www.youtube.com/watch?v=Jn9Zl5SO4EU&t=220s) · [Curved trim UVs at 14:45](https://www.youtube.com/watch?v=Jn9Zl5SO4EU&t=885s) · [Unreal result at 17:02](https://www.youtube.com/watch?v=Jn9Zl5SO4EU&t=1022s)

**Use here.** Build an original trim atlas for repeated lintels, sill edges, door jambs and painted steel strips. Tile plaster and concrete at measured physical scale. Use unique bakes for visible subjects such as faces and important handheld props. Add sparse, grounded runoff, repair patches and sign decals for local variation, with mip padding, color-space and repeat-bay checks in both tools. Match a photographed material's behavior without carrying its photographed storefront or signage into the production pack. [Ranwar trim and decal exercise](TEXTURE_WORKSHOP.md#environment-exercise--plaster-ledge-and-runoff-on-a-ranwar-frontage)

## How the techniques fit together

| Order | Original game exercise | Evidence to retain |
| --- | --- | --- |
| 1 | Convert the Omkar and Ira sheets into one recognizable gray body and arrival fit per actor | Matched front, profile and rear renders, measured landmarks and one hard movement |
| 2 | Deliver the same parcel from two different rigs or fit profiles | Socket or hand-pivot report, edge profile under side light, and continuous pickup and transfer |
| 3 | Author and place one measured frontage and curb section with reusable trims | One ungraded graybox view and a repeated-bay view at street-camera distance |
| 4 | Compare the shutter, textile swatch and wall trim under a fixed key and grazing light | Portable engine exchange, texture/UV receipt and matched Blender and Unreal evidence |
| 5 | Integrate the accepted asset into the existing game path | Exact integrated build, device and runtime test results. Keep these separate from the outside-the-game package. |
