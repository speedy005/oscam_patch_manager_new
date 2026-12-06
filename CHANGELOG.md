# OSCam Patch-Manager 2.3.8

## OSCam r12034 and EMU 803

- Automatic patch generation integrates TVCAS/Conax support and CCcam.cfg import into the selected source revision using Git's three-way merge.
- The EMU version increases after both add-ons apply successfully. The generator detects changes already present in the source. Conflicts preserve the last validated patch.
- CCcam.cfg import can be enabled in the global configuration. Reload readers to apply the configured reconnect limits to imported C readers.
- The generator compares the applied patch against the expected Git tree and backs up the previous patch when the replacement succeeds.

## Update

- The desktop updater validates the signed SHA256 manifest and each ZIP signature with the pinned Ed25519 release key before any file is replaced. It selects a delta for the installed version and uses the signed full ZIP if no compatible delta is available.
- The application, splash screen, and update check report 2.3.8. The full ZIP uses the `oscam_patch_manager_new-master/` root. The delta contains the changes for 2.3.7.

---

# OSCam Patch-Manager 2.3.7

## OSCam r12033 – source integration and GitHub upload

- Automatic three-way merging preserves upstream source changes and EMU customizations. Verified references support the tested case of unrelated Git histories; merge conflicts safely abort integration.
- Patch application and upload verify the exact source tree and base commit. GitHub uploads preserve OSCam ancestry, README, banner and workflows; identical trees skip redundant uploads or restore missing ancestry.
- Fixed Git line endings and WebIF TLS handshake/request handling with bounded waits; EMU request limit: 204800 bytes.
- Verified on Windows GUI, with standard and CacheEX-AIO builds, five uploader security tests and an independently verified production upload. Revision `2.26.12-12033-802`; patch size reduced from approximately 456 KB to 364.76 KB.

## Update dialog

- The scrollable update dialog loads the release notes from GitHub in the selected application language. English is used when the translation is unavailable. Updates remain available without a changelog.

## Patch creation, import and application

- OSCam source patches handle mode 160000 Gitlink blocks regardless of the path. The `wiki` submodule and other existing submodules retain their revisions.
- Source code, file mode and binary changes are preserved. Patches consisting only of Gitlinks and detected file type changes are rejected.
- If switching to the patched repository fails, rollback restores the previous working copy.

## SpeedyNitro 0.1.3

- The Windows button supports signed updates from 0.1.1 and 0.1.2, reports progress and errors, and opens the browser after the HTTP check succeeds.
- Target verification binds the signature, commit, archive, manifest and startup process. The update transaction backs up the program and data and supports recovery and rollback.
- Signed release 0.1.3 fixes dashboard resource paths, navigation and language switching. SHA256-verified Vu+ ARM toolchains automatically receive the required OpenSSL and libatomic dependencies.

## Update compatibility

- The ZIP retains the `oscam_patch_manager_new-master/` root. GitHub's update check reads version `2.3.7` from the version file.
- The desktop updater protects existing Speedy directories and settings. The new button loads its SHA256-pinned PYZ from `oscam_build_station/release_bootstrap/`.
