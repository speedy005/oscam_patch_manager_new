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
