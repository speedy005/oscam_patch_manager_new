# GitHub Actions: public and developer modes

The **GitHub Actions** button opens the public mode by default.
No token or account is required to fetch publicly published files
through the existing downloader or to check the latest public workflow
status. The public client makes GET requests only and does not transmit
Authorization headers, even if a token is present in the environment.
It cannot start remote workflows.

The **Developer mode (own token)** button opens the existing authenticated
launcher. Use a repository you own or are authorized to manage, a branch,
and your own token with Actions read/write permission. The dialog does not
store the token or silently reuse the legacy upload token. A dedicated
local `GITHUB_ACTIONS_TOKEN` environment variable is optional. No token is
bundled with the source archive.

Local builds, the existing downloader and legacy upload functions are
unchanged. No remote workflow or repository is modified. Closing a dialog
does not cancel a running workflow.

27 offline tests passed; run them with
`python -m unittest discover -s tests -v`.
All 109 Python sources pass syntax checks. The new GUI and actual remote
workflow were not tested live here.

See [German setup and change notes](GITHUB_ACTIONS.de.md).
