---
name: piece-by-piece-3d
description: Author photorealistic, watertight piece-by-piece 3D Blender assets and vet readymade CC0 models via 4-view Cycles studio proof sheets and dual independent visual reviews before world placement.
---

# Piece-by-Piece 3D Asset & CC0 Intake Skill

Use this skill whenever creating a reusable 3D prop, street furniture piece, architectural kit, or evaluating free CC0 3D models for a realistic game environment.

## Mandatory Loop

1. **Reference First:** Gather real-life photos or Street View frames of the target object and measure real dimensions in metres (`W × D × H`, kerb height, column diameter, overhang depth).
2. **Build Piece-by-Piece in Python (`bmesh`):**
   - Decompose into physical sub-parts (`stack` chamfered rings, `lathe` turned shafts/vessels, `tube` curved ribs/pipes, `carved_panel_box` true inward recesses for glass/signage).
   - **Hard masonry/concrete rule:** Keep `smooth=False` with 5–15 mm architectural bevels; put surface roughness/unevenness in PBR normal maps, never smooth-shaded or displaced masonry blobs.
   - Author weathered PBR textures (chipped edges, base silt/grime, rain streaks) using sRGB-to-linear conversion so colors hold under AgX/Lumen sunlight.
   - Author an explicit watertight collision mesh (including walkable raised plinths/ramps).
3. **Validate Topology:** Confirm `open=0`, `non_manifold=0`, `extra=0` (avoid cross-piece `remove_doubles` welding).
4. **Render 2×2 Cycles Studio Proof Card:** 72–85 mm lens showing Front, 3/4 Hero, Side (catches floating gaps!), and Close-up.
5. **Dual High-Effort Visual Review:** Submit the studio proof card alongside real-life references to two separate high-effort reviewer agents. Iterate until both issue `APPROVE` (blocking defects resolved).
6. **CC0 Library Screening:** Before incorporating any third-party CC0 model (e.g., Poly Haven API), render a standalone studio contact sheet with triangle counts and metric bounds (`audit.json`), reject regionally/geometrically wrong models, unparent glTF hierarchies before decimation/joining, and route >50K-tri models to UE5 Nanite.
7. **Export & Reuse:** Export verified `.glb` + `report.json` + `preview_4view.png` and invoke the same generator function inside world assembly kits instead of one-off edits.

See `docs/workflows/PIECE_BY_PIECE_3D_WORKFLOW.md` for full standards.
