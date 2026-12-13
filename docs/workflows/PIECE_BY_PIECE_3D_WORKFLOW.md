# Piece-by-Piece 3D Asset Modeling & Standalone CC0 Intake Workflow

A repeatable, reference-grounded 3D production workflow for eliminating flat "2D painted box" assets and accelerating photorealistic open-world environment building with vetted CC0 libraries.

> **Attribution & Provenance:** Adapted from the open-source MIT piece-by-piece Blender workshop methodology of Arthur P L S Santos ([`arthur-pedro/blender-object-bundle`](https://github.com/arthur-pedro/blender-object-bundle), YouTube Devlogs #4–#7), extended for photorealistic PBR open-world environments (Cycles + Unreal Engine 5.8 / glTF 2.0) and paired with programmatic CC0-1.0 library vetting (*Powered by Poly Haven*).

---

## 1. Core Principles (Why Assets Stop Looking 2D)

1. **Piece-by-Piece Structural Decomposition, Never Single-Box Painting**
   - Break every real-world prop or architectural unit into its physical structural pieces (plinth, chamfered kerb, bolted baseplates, cylindrical columns, curved ribs, solid canopy sheet, carved-recess frames, brackets, hardware, signage).
   - Model recesses as **true inward carved pockets** (`carved_panel_box`) with outer bezel rails, miter corners, and recessed glass/graphic slabs — never flat stickers glued to the face of a box.
   - Use **stacked chamfered rings (`stack`)**, **revolved profiles (`lathe`)**, and **swept cylindrical pipes/arches (`tube`)** so every silhouette catches specular edge highlights from all 360°.

2. **Hard Masonry & Concrete Rule (Verified from Production Review)**
   - **NEVER apply `smooth=True`, subdivision, or noise mesh displacement across wide flat masonry, plaster, or concrete faces** — it produces blobby "melted fondant" shading.
   - Always build hard masonry/concrete as crisp multi-tiered profiles with **5–15 mm architectural bevels (`smooth=False`)** and express surface unevenness purely through **PBR normal maps + chipped-edge/weathering albedo maps**.

3. **Real-World Weathering Before Acceptance**
   - Clean solid colors read as toy miniatures under AgX/Lumen lighting.
   - Blend real CC0 photographic substrate maps (chipped concrete, lime plaster, brushed metal) with directional weathering: **exposed edge aggregate, lower monsoon road-silt/tyre-scuff bands, vertical rain drip streaks, sea-salt efflorescence, rust at bolt heads, and localized grime**.
   - Always convert authored sRGB hex values (`#A4161A`, `#F2C200`) to linear space inside Blender materials so daylight renders never wash out to pastel pink or muddy ochre.

4. **Watertight Manifold Gate + Buried-Face Culling**
   - Every piece must pass automated topology validation BEFORE studio rendering:
     - `open == 0` (zero boundary/open edges)
     - `non_manifold == 0` (zero >2-face interior welded seams — avoid blind cross-piece `remove_doubles`)
     - `extra == 0` (zero stray unlinked vertices)
   - Run buried-face removal only on closed convex sub-parts with outward-wound normals (or disable when dense organic rosettes are present), and always generate an **explicit solid collision mesh** alongside visual meshes (including walkable plinths/ramps with `ECB_Yes`).

---

## 2. Standalone 4-View Studio Verification & Dual-Reviewer Gate

**Never place a newly authored or downloaded 3D asset directly into a world map.** Every asset must pass standalone verification first:

1. **Render a 2×2 Cycles PBR Studio Proof Card (`preview_4view.png`):**
   - Views: **Front (-Y)**, **3/4 Hero**, **Side (+X)** (exposes floating headers/gaps!), and **3/4 Close-up**.
   - Lens: **72–85 mm** distortion-free telephoto, physical daylight sky, AgX view transform, neutral matte ground plane.
2. **Dual Independent High-Effort Visual Review:**
   - Submit `preview_4view.png` side-by-side with **real-life reference photographs** to **two separate high-effort reviewer agents** (e.g., `claude-opus-5.5` + `gpt-6-astra` at `xhigh`).
   - Require explicit `APPROVE` (target **≥ 8–10 / 12** authenticity & 3D depth) before world placement.
   - If either reviewer flags a blocking defect (`REVISE`), fix the parametric generator script, re-render the 4-view sheet, and re-verify until unanimous `APPROVE`.

---

## 3. Readymade CC0 Library Intake (Speed Without Losing Regional Realism)

To accelerate environment dressing while keeping regional authenticity intact:

1. **Approved Commercial-Safe Sources:**
   - **Poly Haven Public API (`https://api.polyhaven.com`)** — CC0-1.0 3D models (glTF/GLB), 2K/4K PBR textures, and HDRIs (no credit required on shipped assets; credit *"Powered by Poly Haven"* when using the live API).
   - **ambientCG (`ambientcg.com`)** — CC0-1.0 seamless PBR materials & decals.
   - **Native Engine Systems** — e.g., UE 5.8 built-in `SkyAtmosphere`, `VolumetricCloud`, `SunPosition`, `PCG`, `Water`, and `Nanite`.
2. **Mandatory Standalone CC0 Audit Gate:**
   - Download candidate CC0 glTF assets into `assets/thirdparty_cc0/<source>/`.
   - Run an automated Blender studio sheet generator that logs `(triangles, W×D×H metres)` to `audit.json` and renders a labeled grid (`cc0_standalone_review_sheet.png`).
   - Have both reviewers classify every standalone model as:
     - **`APPROVE_DIRECT`** — realistic regional match & clean poly budget; adapt local decals/labels as needed (e.g., Indian `धोका / DANGER 440 V` stencil on utility cabinets, dark basalt re-tint on boulders).
     - **`APPROVE_UE5_NANITE`** — authentic shape/material, high triangle count (>30K–3M); import as native UE5 Nanite StaticMesh or cleanly decimate (unparent glTF hierarchies first!) before merging into custom heroes.
     - **`REJECT`** — wrong climate, architecture, or era (e.g., European Victorian lamps, Mediterranean olive trees, flat sandy terrain shelves). Rejected models are blocked from game integration.
3. **Reusable Pack Promotion:**
   - Approved models and generators are exported as standalone reusable `.glb` modules (with `report.json` + SHA-256 + `preview_4view.png`) and promoted into `GameDevAssets` packs for cross-project reuse.

---

## 4. Reference Implementations

- Reusable Blender Workshop library: `Aamchi-Mumbai-Game/tools/modeling/mumbai_3d_workshop.py`
- Weathered PBR texture builder: `Aamchi-Mumbai-Game/tools/modeling/generate_hero_weathered_textures.py`
- Curated CC0 fetcher & studio sheet auditor: `Aamchi-Mumbai-Game/tools/modeling/fetch_cc0_mumbai_library.py` & `review_cc0_library.py`
- Approved hero generators:
  - `build_mumbai_road_divider.py` (Precast BMC median + Coastal kerb)
  - `build_best_bus_stop_v2.py` (Configurable 3D BEST shelter + walkable plinth collision)
  - `build_bandra_wayside_cross_v3.py` (Hybrid piece-by-piece + decimated CC0 Syngonium planters)

Related: [Blender authoring and exchange](BLENDER.md) · [Asset creation](ASSET_CREATION.md) · [Asset intake](ASSET_INTAKE.md) · [Native gameplay review](NATIVE_GAMEPLAY_REVIEW.md)
