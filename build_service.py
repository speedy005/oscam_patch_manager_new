"""Shared, Qt-free OSCam disposable-build service.

Only builds a verified patch candidate into a temporary directory through
oscam_patch_qa.trial. It never activates or runs the resulting binary.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
from pathlib import Path

from application_services import ServiceError
from platform_services import PlatformServiceError, read_regular_file_nofollow

MAX_PATCH_BYTES = 64 * 1024 * 1024


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


class OSCamBuildService:
    """Use-case service shared by the GUI's confirmed workflow and CLI."""
    def __init__(self, *, trial=None):
        self._trial = trial

    @staticmethod
    def _validate(repo, git, base, expected, patch, version, css=None, mirror_source=None):
        repo = Path(repo).expanduser().absolute()
        if repo.is_symlink() or not repo.is_dir() or repo.resolve() != repo:
            raise ServiceError("integrity", "Build repository must be a real, canonical directory.")
        git = os.fspath(git)
        if not git or "\0" in git:
            raise ServiceError("integrity", "Invalid Git executable path.")
        if not re.fullmatch(r"[0-9a-f]{40}", str(base)) or not re.fullmatch(r"[0-9a-f]{40}", str(expected)):
            raise ServiceError("integrity", "Build requires full immutable Git object IDs.")
        if type(version) is not int or version not in (802, 803):
            raise ServiceError("prerequisite", "Unsupported EMU build version.")
        if not isinstance(patch, bytes) or not patch or len(patch) > MAX_PATCH_BYTES:
            raise ServiceError("integrity", "Patch input is empty or exceeds the size limit.")
        if css is not None and not isinstance(css, bytes):
            raise ServiceError("integrity", "CSS input must be verified bytes.")
        if mirror_source is not None and not isinstance(mirror_source, str):
            raise ServiceError("integrity", "Invalid mirror source identity.")
        return repo, git

    @staticmethod
    def read_patch(path):
        try:
            return read_regular_file_nofollow(Path(path), max_size=MAX_PATCH_BYTES)
        except (OSError, ValueError, PlatformServiceError) as exc:
            raise ServiceError("integrity", f"Patch input failed no-follow file validation: {exc}") from exc

    def preview(self, repo, git, base, expected, patch, version, css=None, mirror_source=None):
        repo, git = self._validate(repo, git, base, expected, patch, version, css, mirror_source)
        plan = {
            "operation": "build.disposable-test",
            "repository": str(repo),
            "git_executable": git,
            "base_commit": base,
            "target_tree": expected,
            "patch_sha256": hashlib.sha256(patch).hexdigest(),
            "version": version,
            "css_sha256": hashlib.sha256(css).hexdigest() if css is not None else None,
            "mirror_source": mirror_source,
            "output_policy": "temporary-never-activated",
        }
        token = hashlib.sha256(_canonical(plan)).hexdigest()
        return {**plan, "confirmation_token": token, "confirmation_required": True}

    def run(self, repo, git, base, expected, patch, version, confirmation_token,
            css=None, mirror_source=None):
        preview = self.preview(repo, git, base, expected, patch, version, css, mirror_source)
        token = preview["confirmation_token"]
        if not isinstance(confirmation_token, str) or not hmac.compare_digest(token, confirmation_token):
            raise ServiceError("conflict", "Build preview is stale or confirmation token is invalid.")
        return self._run_trial(Path(preview["repository"]), git, base, expected, patch,
                               version, css, mirror_source)

    def run_gui_confirmed(self, repo, git, base, expected, patch, version, css=None,
                          mirror_source=None, *, approved=False):
        if approved is not True:
            raise ServiceError("conflict", "GUI build requires its existing explicit approval.")
        repo, git = self._validate(repo, git, base, expected, patch, version, css, mirror_source)
        return self._run_trial(repo, git, base, expected, patch, version, css, mirror_source)

    def _run_trial(self, repo, git, base, expected, patch, version, css, mirror_source):
        try:
            if self._trial is None:
                from oscam_patch_qa import trial
                run_trial = trial
            else:
                run_trial = self._trial
            digest = run_trial(repo, git, base, expected, patch, version, css,
                               **({"mirror_source": mirror_source} if mirror_source is not None else {}))
        except ServiceError:
            raise
        except Exception as exc:
            from oscam_feature_guard import InventoryError
            if isinstance(exc, InventoryError):
                raise
            raise ServiceError("system", f"Disposable OSCam build failed: {exc}") from exc
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ServiceError("integrity", "Build postcheck returned an invalid binary SHA256.")
        return {"status": "ok", "operation": "build.disposable-test",
                "binary_sha256": digest, "activated": False}
