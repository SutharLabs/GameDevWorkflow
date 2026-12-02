# Git, recovery, and release

Use the consumer project's ownership and publication policy. Inspect the current branch, source revision, pending changes, generated files and existing staged hunks. Review exact intended files and verification before creating a commit or release.

## Local recovery archive

1. Pin the exact base Git commit, classify tracked changes and overlay files, and identify generated or private inputs needed for the selected build path.
2. Keep the required game payload independently usable. Separate optional authoring and workflow files. Verify actual referenced packages, map files, large-file objects, notices and source exchanges. Exclude toolchains, editor caches, save profiles, credentials and machine-generated secrets.
3. Record original relative paths, sizes, hashes, and applicable redistribution boundaries. Use a binary-capable patch and manifest-verified overlays. Verify the archive and test application in a clean base checkout.
4. Use that recovered checkout to run the documented build and test the package through its normal entry point. Record compile, cook, launch, and gameplay evidence separately.

## Release

Record the reviewed source, input assets, platform tool versions, package hashes, version, signing requirements and applicable notices. Verify the actual extracted or installed artifact and its data dependencies. Publish through the project's approved route when authorized. [Build and package verification](../BUILD_WORKFLOW.md) · [Playtest](PLAYTEST.md)
