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

## 2.8.1: Owner-only fork sync shortcut

In Developer mode select `speedy005/oscam-emu-new`, branch `master`,
enter or load your own Actions token, and select **Load workflows**.
The buttons **Review upstream changes** and **Open Sync fork on GitHub**
appear only when GitHub's authenticated user endpoint confirms
`speedy005`. Identity is checked again before opening either page.
Changing the repository, token or branch hides the buttons until workflows
are loaded again.

In GitHub's compare view select the fork's master as base and
`MOHAMED19OS/oscam-emu:master` as compare. Inspect workflow changes first.
Then open the fork, sign in with the authorized browser account and manually
confirm Sync fork. Stop on conflicts; never discard your own commits.
A regular merge can modify workflow files despite force-push protection.

The app never performs the merge, requests additional write permissions,
or passes the token to the browser. The public mode and local builds are
unchanged. UI visibility is not a substitute for GitHub access control.

## 2.8.2: In-dialog upstream status

After **Load workflows** confirms the owner, three concise buttons appear:
**Check upstream** reads and displays upstream-only and fork-only commit
counts without opening the browser. **Open comparison** opens the
explicit fork-base/upstream-head comparison after confirmation.
**Sync Fork** opens the fork for manual synchronization on GitHub.

Identity is checked again for every action. Public fork status requests
do not include an Authorization header and require no new token access.
An unexpected parent, rate limit or unavailable comparison is not shown
as zero commits. The status is a snapshot, cleared when credentials,
repository or branch change, or the sync page is opened.
Review workflow changes before merging; stop on conflicts. No automatic
merge or new remote write API is added.
