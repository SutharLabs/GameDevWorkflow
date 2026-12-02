# Git commit, sync and release

Use this workflow when preparing a source commit, synchronizing the repository or delivering a release. [AGENTS.md](../../AGENTS.md#mandatory-git-commit-and-push-workflow) owns the repository rules. The [Git publishing procedure](../AGENT_WORKFLOW.md#git-commit-synchronization-and-publishing) owns transport and the authorized push command.

## Choose the endpoint

| Requested action | Finish when |
| --- | --- |
| Edit or review files | The requested change is local and its checks and affected paths are recorded |
| Create or refresh a local patch archive | The named ZIPs apply at the full base commit and the game payload builds independently |
| Commit | The intended diff is committed, with its full ID and evidence |
| Sync the mirrors | The two remote checkouts are clean at the reviewed commit and their tracked-file checksums agree |
| Push source | Oracle has pushed the intended ref and the live GitHub ref matches |
| Release a version | The tag and public release point to the tested revision, and the published files match the approved artifacts |

The source revision and each tested package have separate identities. Record both before handing off. This follows the MotionGraphics practice of binding outputs to an exact input snapshot and checking the delivered artifact separately from the source. [Production evidence and revision checks](../../../MotionGraphics/.github/skills/video-launcher/references/production-quality.md#separate-technical-completion-from-visual-acceptance)

## Prepare a commit

From the game repository, check the baseline and inspect the working tree and staging area.

```powershell
git status --short --branch
git rev-parse HEAD
git diff --name-status
git diff --cached --name-status
git check-ignore -v -- docs/workflows/README.md
```

1. Identify the files and hunks owned by the task. Leave unrelated work intact. Use an isolated branch or worktree if pre-existing staged changes, parallel edits or package generation would mix with the task.
2. Inspect the intended diff and use the relevant [playtest or acceptance check](PLAYTEST.md). For docs, check command paths, links and assumptions against the owners. For source assets, confirm which editable inputs and notices belong in the repository and which files are generated.
3. Stage explicit paths with `git add -- <paths>`. Use `git add -p -- <path>` for a tracked file with mixed changes. Keep these workflow guides and the local routing changes in `AGENTS.md`, `README.md` and `docs/AGENT_WORKFLOW.md` out of shared commits. Git's local exclude rule covers `docs/workflows/`. Review the staged hunks separately for those three tracked files.
4. Inspect `git diff --cached --stat` and the staged diff. Run `git diff --cached --check`. Check the file list for credentials, signing files, generated Unreal configuration, engine caches, user profiles, capture files and build outputs. Record any third-party asset receipts required by the changed files. Keep staging and build logs free of secret values.
5. Commit the reviewed changes on the task branch when that is the endpoint. Record the full commit ID, the affected paths and the checks actually run. Verify remaining local or staged changes after committing.

For example, a gameplay fix may stage the changed handler and its regression check. A generated screenshot, unrelated character art and local routing edits can stay in the same checkout for their own tasks. Review the actual staged paths before running a commit on a shared worktree.

## Create a local patch archive

Use this route when the requested deliverable is a patch to the workspace. Pin the full local `HEAD` and inventory the combined tracked changes, the staged changes, the untracked files and the ignored inputs to the requested build.

```powershell
git rev-parse HEAD
git diff HEAD --name-status --no-renames
git diff --cached --name-status
git ls-files --others --exclude-standard
```

1. Partition the actual files by their use. The game ZIP contains a binary-capable Git patch for game changes and the repo-relative overlay for new files and the build's input closure. Supporting assets hold editable source, intermediate reference assets and optional studies. The workflow ZIP holds local guides, authoring scripts, agent routing and workflow-only tracked changes. A provenance notice belongs with the game when packaging copies it. The Ranwar v1 OpenStreetMap `ATTRIBUTION.md` is one example.
2. Start with the receiving commit plus the proposed game payload. Check required native maps and transitive package references, compiled source and config, sounds and package notices, and source exchanges consumed by the chosen build mode. The normal Windows test can package the included maps. A forced map refresh also reads the matching legacy and v1 exchange inputs.
3. Use `git diff HEAD --full-index --binary --no-ext-diff --no-textconv --no-renames` over the explicit tracked paths for each archive. Record new and ignored overlays with original paths, byte counts and SHA-256 hashes. Record ignored inputs as current snapshots unless a digest manifest identifies the same base. Screen tracked hunks and overlay paths for credentials, generated Android File Server settings, caches, logs, saved profiles and external links.
4. Add the base commit, apply instructions, ZIP checksums and the file-by-file inventory. Apply with the versioned package helper or a standard Git patch and a manifest-verified overlay. Preflight a clean checkout of the listed base and stop on a conflicting destination file. Use the included `--check` path before applying a recovery archive.
5. Apply the game ZIP alone in an isolated checkout. Run the [Windows package test](UNREAL.md#package-from-the-game-zip) and verify the staged notices and smoke receipt. Apply and inspect the optional archives separately to establish their boundaries. Record exactly which tests passed for each file. Follow the normal publication route for any external release.

When refreshing only the workflow ZIP, start from the existing archive set and retain the game and support ZIP bytes. Rebuild the workflow patch and overlay from current files, apply it to a clean copy of the same base commit, and update its inventory rows and checksum entry. Verify that the unchanged archives still match their recorded hashes.

## Synchronize and push

**Use epyc24 → Oracle → GitHub.** Windows may develop, test, commit, fetch and stage inputs to epyc24. Use the reviewed checkout at `/tmp/Aamchi-Mumbai-Game` on epyc24 as the source for Oracle. Only Oracle may push to GitHub, from `/home/ubuntu/workspace/Aamchi-Mumbai-Game`. Keep the GitHub write credential on Oracle.

Follow the [Git publishing procedure](../AGENT_WORKFLOW.md#git-commit-synchronization-and-publishing) to verify the receiving worktrees, transfer source and any approved payloads from epyc24 to Oracle, and fast-forward both remote `main` branches. Preserve dirty or diverged work and report the exact mismatch. Use the guarded Oracle push after both mirrors agree and Oracle has verified any requested payloads.

After the push, compare the live GitHub ref with both remote `main` branches, verify clean remote worktrees and compare the tracked-file checksum summaries. Refresh local tracking refs and report what was actually synchronized.

The following checks identify the current ref and, on each Linux mirror, summarize the bytes of its tracked files. Run them in the relevant verified checkout.

```bash
set -o pipefail
git status --short --branch
git rev-parse HEAD refs/remotes/origin/main
git ls-remote --exit-code origin refs/heads/main
git ls-files -z | xargs -0 -r sha256sum -- | sha256sum
```

Keep `.gitattributes` in the compared revision. A cached tracking ref can lag the live GitHub ref. An identical commit ID and matching clean Linux tracked-file checksums serve different checks. Record host, branch, full ID, cleanliness and checksum separately for each mirror.

## Publish a requested release

The user’s explicit release request controls version bumps, release packages, tags and asset publication. Use the [distribution build procedure](../BUILD_WORKFLOW.md#distribution-builds) to freeze a reviewed source commit and build the requested platforms. Keep local test exports under `builds/local/` and versioned packages under `builds/release/<version>/`.

1. Freeze the reviewed commit before generating release inputs. Use a clean isolated checkout if authoring or editing continues in the development worktree. Identify the asset exchange that was used, and compare it with the frozen source if the release includes changed art or maps. [Unreal exchange and packaging](UNREAL.md)
2. Build each requested deliverable using its owning workflow. For a Windows Shipping ZIP, verify the complete runnable Windows payload and its build receipt. Extract and launch the actual package, then exercise the relevant play entry. For an Android update, confirm the package ID, ABI, version name and code, signature and previous signing-certificate continuity. Record handset results separately from signer, manifest or touch-preview checks. [Package tests](PLAYTEST.md)
3. Assemble the exact tested files with applicable licenses, third-party notices, install instructions and a SHA-256 manifest. For each artifact, record the source commit, engine, configuration, platform, version, filename, byte length, digest and the check performed. Keep an identifiable tested copy. Stage the release files on epyc24, transfer them from epyc24 to Oracle, and verify the same digest on Oracle before publication.
4. From Oracle, publish the requested tag on the reviewed revision and attach the tested files to the corresponding GitHub Release. Recheck the tag, public release state, filenames, sizes and any available server-provided digests. Report the commit, release URL and package links. The [0.1.0 development playtest](https://github.com/SutharLabs/Aamchi-Mumbai-Game/releases/tag/v0.1.0) is the published example for Unreal Windows and signed Godot Android.

## Recover without losing reviewed work

| Observation | Next check and action |
| --- | --- |
| Staged files include a change from another task | Preserve the existing index. Isolate the current task or adjust only the staging entries you own, then recheck the staged diff. |
| A receiving branch is dirty or diverges | Identify the local changes or common ancestor and preserve both histories. Follow the guarded publishing procedure when the receiving branch can fast-forward. |
| Direct SSH or a bundle transfer fails | Check the epyc24-to-Oracle route. Use an authenticated tunnel with those hosts as endpoints when available. Stop before publication if no verified route is available. |
| Windows packaging fails before promotion | Use the [Unreal logs and recovery workflow](UNREAL.md). If another build owns the automation lock, establish its state before retrying. Retain the known-good package and valid generated inputs. |
| An asset transfer or release upload stops partway | Check the exact tag and draft or release state. Compare the local, uploaded and expected file identities. Resume with the same reviewed artifacts and verify every public download. |
| Package bytes differ from the accepted artifact | Identify the changed generated input or package and repeat verification. Preserve the published files if the version is already public. Follow the [distribution procedure](../BUILD_WORKFLOW.md#distribution-builds) for a requested successor. |
