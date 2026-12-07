# Third-party asset intake and promotion

Use this workflow for a model, material, decal, animation, audio file, or native engine package from Fab or another asset provider. Start with the project's target renderer, content budget and the specific scene or interaction the asset needs to improve. [Asset design](ASSET_DESIGN.md) · [Environment pipeline](ENVIRONMENT_ASSET_PIPELINE.md)

## Acquire and record

1. Check the exact listing, creator, asset version or acquisition date, file formats, engine compatibility, and included dependencies. Record the license and any attribution, use, modification and redistribution terms for the files you intend to use. A bundle can contain items under different terms. Keep supporting photos or annotations subject to their own rights.
2. In Fab, sign in to the account that holds the entitlement. Open **My Library** and use the download option if it is available for the required format. In the Epic Games Launcher, use **Unreal Engine → Library → Fab Library** for the applicable native product. Choose the action offered for that product and direct it to a compatible intake project or a separate sample project. The Unreal Fab integration can also import into the open intake project. Verify that the entitlement provides the files needed for editing, especially with Reference-Only access and older acquisitions. [Epic download instructions](https://dev.epicgames.com/documentation/fab/purchasing-and-downloading-assets-in-fab) · [Fab license and access tiers](https://dev.epicgames.com/documentation/fab/licenses-and-pricing-in-fab)
3. Keep a versioned intake folder in an approved workspace outside the consuming game's cook tree. Keep the received files in `<intake-root>/<asset-id>/<version>/original/`, the editable project and its linked source maps in `working/`, and the reviewed engine exchange or selected native packages in `exchange/`. Record the exact **working source path** and the relative paths from it to every delivered mesh, texture, material and dependency. Engine packages can require their original content mount path during import.
4. Keep the source URL, author, license or entitlement receipt, acquisition date, bytes and SHA-256 of the original archive and selected files. Record changes to geometry, textures, units, channels or plugins. Keep a second hash for each approved exchange or staged file. For a downloaded archive on Windows, set the variable to the actual file before running this command.

```powershell
$assetFile = 'C:\work\asset-intake\stone-paving\1.0\original\stone-paving.zip'
Get-FileHash -Algorithm SHA256 -LiteralPath $assetFile
```

## Promote the approved files

| Verified permission and scope | Destination |
| --- | --- |
| Reusable asset with standalone redistribution rights for every included file | Versioned GameDevAssets pack with manifest, license, source and change notices, and checksums. |
| Game integration is permitted, with restrictions on standalone source redistribution | Approved private intake storage and the consuming game's licensed build inputs. Include only the files or cooked content permitted for the intended handoff. |
| Game-specific scene, material instance, placement, collision or gameplay integration | The consuming game, with its source or pack pin, engine references and acceptance evidence. |
| Unclear entitlement or uncertain provenance | Resolve the rights for the exact files before staging them for integration. |

Fab Standard permits incorporation and commercial distribution in a project subject to its terms. It restricts standalone redistribution of the asset. For CC BY or other terms, keep the required attribution, license links and identification of changes with the delivered files and notices as applicable. Check the exact acquisition terms when moving source between collaborators, repositories or patch archives. [Fab EULA](https://www.fab.com/eula) · [Development updates](../DEVELOPMENT_UPDATES.md) · [GameDevAssets](https://github.com/SutharLabs/GameDevAssets)

The game records the provider and asset ID, pack version if used, exact verified file or pack hash, source revision and destination paths. Stage the selected inputs before import. A regular game build should resolve those pinned inputs from the documented workspace or approved storage without depending on a signed-in editor, a launcher cache, or an unversioned download.

## Verify in the packaged game

1. Import in an isolated project or worktree first. Check metres or engine units, pivots, mesh and material slots, texture color space and channels, dependencies, collisions and viewing distance. For a material swap, retain the authored palette and contact scale and test any existing state changes such as wetness, lighting or damage.
2. On a Windows project that supports DX11, confirm the packaged run actually selects D3D11 and the intended feature level in the startup log. Check conventional mesh LODs or fallback geometry and sample the material with the target quality settings. Review any dependencies on Nanite, Substrate, virtual textures, plugins or shader features against the target renderer. Provide and verify a compatible fallback where the project needs one.
3. Cook the changed assets with the game's documented build command. Use an incremental cook when the changed packages load correctly. If the rendered result still matches the old asset, confirm package identity and affected dependencies before refreshing the import or cook. Retain the accepted build until validation.
4. Launch the candidate through its ordinary Windows entry point. Capture matched before-and-after views at gameplay distance and at the relevant close or moving camera angle. Check collision, support contact and frame time as applicable. Record game and asset revisions, packaged output path and hash, renderer, device, settings and actual test results. [Unreal import and packaging](UNREAL.md) · [Build verification](../BUILD_WORKFLOW.md) · [Playtest evidence](PLAYTEST.md)
