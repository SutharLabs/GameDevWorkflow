# Blender authoring and exchange

Set unit scale, usable origin, forward axis, and material slot order before export. Keep reference objects, unfinished meshes, lighting, and cameras outside the named export collection. Make changes in the editable source or generator and record the Blender version.

- For static modular sets, check snap dimensions, exposed caps, winding, overlap and UVs across a repeated seam. Keep the collision representation explicit.
- For articulated assets, verify parent basis, handle or hinge pivot, transforms, bind pose, moving bounds, and contacts at their endpoints.
- For skinned clips, record the skeleton, Action and slot, sampled frame range, loop setting, and bake options.
- For textures, record UV channels, texel density, maps, color spaces, and tangent convention. Archive the source maps used for each bake.

Export a candidate to its own directory. Re-import it into a clean scene and verify bounds, textures, movement, and orientation. Record source and exchange hashes so the runtime reviewer can identify the same copy. For hero props, street furniture, architectural kits, and CC0 library vetting, follow the [Piece-by-Piece 3D & CC0 Intake Workflow](PIECE_BY_PIECE_3D_WORKFLOW.md) (watertight manifold check + 4-view Cycles studio proof card + dual visual review prior to world placement). [Asset creation](ASSET_CREATION.md) · [Native gameplay review](NATIVE_GAMEPLAY_REVIEW.md)

For a vehicle or other real-world hard-surface asset, use the [reference-led assembly and motion workflow](REFERENCE_LED_3D_ASSETS.md) to register the references, compare matched camera views, sample interface clearances, and promote the verified exchanges.
