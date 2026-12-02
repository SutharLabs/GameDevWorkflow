# Build and package verification

Start with the consumer game's documented entry point and installed engine, compiler, and SDK versions. Record the source commit, local changes, and any generated exchanges or private asset revisions with the package. Use an isolated profile and exact stage or package path for smoke tests.

| Build path | Evidence |
| --- | --- |
| Source or editor test | Scene, settings, commands, and actual behavior |
| Development package | Package and data file identities, default entry point, clean profile, gameplay smoke and rendered checks where relevant |
| Release package | Reviewed source and asset revision, platform version, complete tested distribution, relevant signing and notices, and verified artifact hashes |

Before packaging from a clean checkout, compare the required maps, native dependencies, audio, notices, and build inputs against the source and approved asset manifests. Verify that large-file dependencies contain the expected object bytes. A package can reuse a verified native map. A forced map refresh also needs the source exchange and importer. Stage and test a candidate before replacing a known-good package.

Use the project's own engine wrappers and publishing policy. [Unreal import and packaging](workflows/UNREAL.md) · [Release procedure](workflows/GIT_AND_RELEASE.md) · [Playtest evidence](workflows/PLAYTEST.md)
