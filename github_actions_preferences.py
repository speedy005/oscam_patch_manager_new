"""Private, explicitly saved developer preferences and repository-bound credentials."""
from __future__ import annotations

import sys
from github_actions_service import ActionsError, normalize_repository, validate_ref

SERVICE = "OSCamPatchManager.GitHubActions.v1"

class ActionsPreferences:
    """Preferences contain only repository, ref and workflow ID; never inputs or tokens."""
    def __init__(self, store=None):
        if store is None:
            try:
                from paths import APP_PATHS
                from application_services import ConfigStore
                store = ConfigStore(APP_PATHS.ensure_config_dir() / "github_actions_preferences.json")
            except Exception:
                raise ActionsError("Actions settings store is unavailable.") from None
        self.store = store

    def load(self):
        try:
            data = self.store.read()
            if not data:
                return {}
            return self.validate(data["repository"], data["ref"], data.get("workflow_id"))
        except Exception:
            raise ActionsError("Saved Actions settings could not be read.") from None

    @staticmethod
    def validate(repository, ref, workflow_id):
        if workflow_id is not None and (type(workflow_id) is not int or workflow_id <= 0):
            raise ActionsError("Invalid workflow ID.")
        return {"repository": normalize_repository(repository), "ref": validate_ref(ref),
                "workflow_id": workflow_id}

    def save(self, repository, ref, workflow_id):
        settings = self.validate(repository, ref, workflow_id)
        try:
            self.store.write(settings, preserve_keys=())
        except Exception:
            raise ActionsError("Actions settings could not be saved.") from None
        return settings

    def clear(self):
        try:
            self.store.write({}, preserve_keys=())
        except Exception:
            raise ActionsError("Actions settings could not be cleared.") from None


class ActionsVault:
    """Windows native Credential Manager only; no plaintext or generic fallback."""
    def __init__(self):
        if sys.platform != "win32":
            raise ActionsError("Secure Actions token storage is currently Windows-only.")
        try:
            from keyring.backends.Windows import WinVaultKeyring
            self.backend = WinVaultKeyring()
        except Exception:
            raise ActionsError("Windows Credential Manager is unavailable.") from None

    @staticmethod
    def account(repository):
        return normalize_repository(repository).casefold()

    def get(self, repository):
        name = self.account(repository)
        try:
            return self.backend.get_password(SERVICE, name)
        except Exception:
            raise ActionsError("Saved Actions token could not be read.") from None

    def put(self, repository, token):
        name = self.account(repository)
        token = token.strip()
        if not token or len(token) > 1024 or not token.isascii() or any(
            ord(ch) < 33 or ord(ch) > 126 for ch in token
        ):
            raise ActionsError("Provide a valid GitHub access token.")
        try:
            self.backend.set_password(SERVICE, name, token)
        except Exception:
            raise ActionsError("Actions token could not be stored securely.") from None

    def delete(self, repository):
        name = self.account(repository)
        if self.get(repository) is not None:
            try:
                self.backend.delete_password(SERVICE, name)
            except Exception:
                raise ActionsError("Saved Actions token could not be removed.") from None
