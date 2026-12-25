# GitHub Actions: public and developer modes

The **GitHub Actions** button opens the public mode by default.
No token or account is required to fetch publicly published files
through the existing downloader or to check the latest public workflow
status. The public client makes GET requests only and does not transmit
Authorization headers, even if a token is present in the environment.
It cannot start remote workflows.

The **Developer mode (own token)** button opens the existing authenticated
launcher. Use a repository you own or are authorized to manage, a branch,
and your own token with Actions read/write permission. The dialog never silently reuses the legacy upload token. Starting with 2.8.0, token storage is explicitly optional and uses Windows Credential Manager only. A dedicated
local `GITHUB_ACTIONS_TOKEN` environment variable is optional. No token is
bundled with the source archive.

Use **Remember settings** to save repository, ref and selected workflow ID locally. JSON inputs and tokens are never written to that preferences file. **Save token securely**, **Load saved token** and **Remove saved token** act only on the current repository. Editing the repository clears the current token. Linux retains manual token entry.

Local builds, the existing downloader and legacy upload functions are
unchanged. No remote workflow or repository is modified. Closing a dialog
does not cancel a running workflow.

27 offline tests passed; run them with
`python -m unittest discover -s tests -v`.
All 109 Python sources pass syntax checks. The new GUI and actual remote
workflow were not tested live here.

See [German setup and change notes](GITHUB_ACTIONS.de.md).
