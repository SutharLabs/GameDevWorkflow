# Development updates

Use this procedure when a game session establishes a method that another project can repeat. Record the original result and unresolved checks with that game. The shared update should explain the conditions, the method, and the smallest check that proves it.

## Route the change

| Change | Owner |
| --- | --- |
| Repeatable development method, review checklist, skill, or portable tool | GameDevWorkflow. Update the guide that owns the method. Keep paths, engine versions, route data, budgets, and other inputs supplied by the game. |
| Standalone asset that another game can use | [GameDevAssets](https://github.com/SutharLabs/GameDevAssets). Verify the rights to redistribute the proposed files, then use the library's pack workflow to record sources, licenses, versions, checksums, and import conventions. |
| Named location or character, branding, scene, gameplay contract, engine-specific import, or release evidence | The game that owns it. Record project-specific dependencies, commands, results, and source assets according to that game's policy. |

An asset update may also teach a reusable method. Record pack production and provenance with the asset library and the general method in the owning workflow guide. The consuming game pins the pack ID, version and verified artifact. It stages the selected files at its runtime resource paths and verifies its own import, collision, and gameplay. Its regular build uses those staged inputs. Use the [third-party asset intake and promotion workflow](workflows/ASSET_INTAKE.md) to check acquisition terms and record the exact downloadable, editable and game-ready files before changing the pin.

## Turn evidence into a shared guide

1. **Start with the game's evidence.** Record the game revision, relevant input versions and settings, observed failure or improvement, and the check that confirmed it. Link permitted evidence. Describe where the result applies and which checks remain pending. [Playtest evidence](workflows/PLAYTEST.md#match-evidence-to-the-claim)
2. **Update the owning guide.** Put the reusable steps in one place. Describe the required inputs and expected result using neutral names. Let the game supply its actual world frame, paths, sources, acceptance limits, and build entry points. For open-world work, begin with the world and route contract, then check blockout, collision, map display, and continuous traversal. [Workflow index](workflows/README.md) · [Open-world starting sequence](workflows/README.md#open-world-starting-sequence)
3. **Try a small neutral example.** Read the changed instructions from a separate sample checkout or folder and run the actual command with that sample's inputs. Verify relevant Markdown links and anchors, and record the command, expected result, observed result, and any test limits. For a tool that writes files, check the dry run and inspect the resulting files after a write to the sample. [Area recreation](workflows/AREA_RECREATION.md) · [Agent handoff](AGENT_WORKFLOW.md#handoff)
4. **Review and identify the revision.** Include the guide or tool change, the game evidence that motivated it, and the neutral check in review. Record the full commit SHA that contains the reviewed changes. Use that exact revision when sharing the update with participating games. [Git and release](workflows/GIT_AND_RELEASE.md) · [Patch guide](PATCH_GUIDE.md)

For example, run the area scaffold from the workflow checkout with a separate, existing sample project directory. The dry run lists the brief and three evidence folders and leaves the sample untouched. The second command creates the files.

```text
python docs/workflows/area-recreation/tools/new_area.py --project-root "<sample project directory>" --area harbor-market --dry-run
python docs/workflows/area-recreation/tools/new_area.py --project-root "<sample project directory>" --area harbor-market
```

## Adopt or roll back in a game

Keep each game's workflow pin deliberate. Review the difference from that game's current pin, check out the reviewed commit in its separate workflow checkout, and confirm the full SHA with `git rev-parse HEAD` there. Try the changed instructions or tool against the game's own inputs. Record the previous and new revisions and the result before updating the game's pin.

If adoption fails, restore the previous pin and any affected game-owned configuration or staged inputs, then repeat the same check with the earlier revision. Keep the failure evidence with the adoption record. Game builds and releases use the game's own [build entry points and acceptance checks](BUILD_WORKFLOW.md).
