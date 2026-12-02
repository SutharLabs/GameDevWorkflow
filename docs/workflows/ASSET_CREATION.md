# Asset creation and independent review

1. Give the asset a stable ID, revision, intended runtime, viewing distance, axes and units, contact or pivot requirements, and initial cost limit.
2. Record each input's author, source, date, license, modifications, and exact files. Track permitted source redistribution and runtime use separately.
3. Keep editable geometry, rigging, UVs and source textures together. Put the intended export meshes, collision and clips in named collections or equivalent groups. Test a representative interaction before detailing the full asset.
4. Choose an exchange format that transfers the required features. Embed maps for portable glTF review where supported. When using FBX for skeletons, slots, morphs, or collision, verify the target importer against the chosen format and version.
5. Open the exact delivered exchange in a clean project or empty scene. Check scale, pivots, material slots, closest contacts, animation seams and portable texture paths. Record edit and exchange identities, settings, known limitations and evidence.
6. Verify it again through the normal game entry point. Review actual material, LOD, collision, animation, and performance on the intended target.

The smallest review package contains the editable source or recipe, exact exchange, provenance, and a receipt with hashes and tests. [Blender](BLENDER.md) · [Unreal](UNREAL.md) · [Texture workshop](TEXTURE_WORKSHOP.md)
