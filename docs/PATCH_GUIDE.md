# GameDevWorkflow patch guide

Use a branch patch ZIP to hand off or recover changes to shared guides, templates, and tools. Each ZIP names one repository and an exact Git base. Use the base and snapshot in that ZIP's `PATCH_MANIFEST.json` for each handoff.

## Prepare a patch

1. Compare the working branch with the intended receiving commit. Record the full base SHA, branch, and local HEAD. Review committed changes and any staged, unstaged, or untracked edits that belong in the handoff.
2. Create the snapshot in a disposable checkout. Preserve the branch commits and capture the reviewed working edits in an additional snapshot commit when needed. Include the Git bundle from base to snapshot, the manifest, `SOURCE-CHANGES.tsv`, `LOCAL-WORKTREE-EDITS.tsv`, `PATCH-INSTRUCTIONS.md`, and the `apply_patch.py` installer. Git records tracked deletions in the snapshot.
3. Publish the ZIP's SHA-256 beside the ZIP. Verify the ZIP against a clean checkout at the recorded base, then run the relevant workflow check in a separate sample project. Keep game-specific build inputs and results with the owning game. [Git and recovery](workflows/GIT_AND_RELEASE.md#local-recovery-archive)

## Apply a patch

Read `PATCH-INSTRUCTIONS.md` in the ZIP. Use Git, Python, and an archive utility with a clean receiving checkout at the full base SHA in the manifest. Confirm `git status --porcelain` is empty and `git rev-parse HEAD` matches the base. Use a separate checkout to preserve any ongoing work.

From the folder containing the ZIP, set the filename and receiving path. Compare the displayed SHA-256 with the matching entry in `SHA256SUMS.txt` before extracting the helper. Run the application command after `--check` succeeds.

```powershell
$patchZip = 'GameDevWorkflow-<base>-patch.zip'
$receivingRepo = 'C:/path/to/clean/GameDevWorkflow'
Get-FileHash -Algorithm SHA256 -LiteralPath $patchZip
tar -xf $patchZip apply_patch.py
python apply_patch.py $patchZip --repo $receivingRepo --check
python apply_patch.py $patchZip --repo $receivingRepo
```

The installer fast-forwards to the snapshot and applies tracked deletions through Git. Confirm the resulting HEAD equals the full snapshot SHA, the checkout is clean, and the changes match `SOURCE-CHANGES.tsv`. The same ZIP can verify a clean checkout that already reached its snapshot.

## Verify the restored workflow

From the restored checkout, use a separate, existing empty sample project directory. Confirm the dry run lists the expected paths and creates no files. Run the second command and check that it creates `docs/areas/harbor-market/AREA.md` and the `references`, `layout`, and `playtests` directories. For a patch that changes another tool, also exercise that tool with appropriate sample inputs.

```powershell
$sampleProject = 'C:/path/to/empty/sample-project'
python docs/workflows/area-recreation/tools/new_area.py --project-root $sampleProject --area harbor-market --dry-run
python docs/workflows/area-recreation/tools/new_area.py --project-root $sampleProject --area harbor-market
```

Record the snapshot SHA and sample results before updating a game's workflow pin. [Development updates](DEVELOPMENT_UPDATES.md)
