# Texture workshop

Start with the material's physical cues, scale and normal gameplay distance. Record source maps, rights, UV channel, texel density, map sizes, color spaces, normal convention and packed channels.

- Use color-space maps for base color and intended color emission. Verify that masks, roughness, metallic and normal data use their expected import settings.
- Inspect baked normals at hard edges and mirrored UVs. Match the export and runtime tangent settings.
- Review a neutral swatch and the actual geometry under fixed front, grazing and ordinary gameplay lighting. Verify glazing and emissive treatment through the renderer used by the packaged game.
- Match texture resolution and channel use to the project budget. Record compression and fallback for target platforms.
- Keep source layers and the authored recipe so a different runtime can reproduce the finish. [Asset creation](ASSET_CREATION.md) · [Unreal import](UNREAL.md)
