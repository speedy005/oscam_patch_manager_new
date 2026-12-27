# GitHub-compatible local comparison (2.8.5)

Choose **Create patch → GitHub-compatible (local)** to compare the two fixed,
public master branches from the project's workflow. The existing method
remains the default option.

The local mode uses the scope of the supplied workflow and the application's
existing header format. The header records the exact source and target commits,
the source commit date, configured author, and the verified result tree for
the comparison scope. It does not execute config.sh or other repository scripts.
Consequently its header is deliberately not byte-identical to the workflow
header. The result is checked in a separate temporary index.

The comparison is local-only: no upload, no automatic application, no remote
workflow dispatch, and no existing source checkout changes. All patch generators use
`portable/output/oscam-emu.patch` under the program directory on Windows and Linux.
Identical content is left alone. Before replacing a changed patch the exporter
saves its predecessor as `oscam-emu.patch.auto.<sha256>.bak`. Older automatic
backups are removed only after verifying the backup and reading back the new patch.
Use separate names for manual copies.
If the scoped comparison is empty, nothing is saved.

The GitHub workflow itself is unchanged. The new comparison does not retrieve
the Actions variable dynamically; it uses the public upstream URL confirmed
by the maintainer. A future change to that variable would need a matching
configuration/code change here. Other languages currently use English fallback
for this new dialog, except German.

Test status: offline synthetic Git fixtures verify binary changes, exclusions,
rename handling, empty comparisons, exact metadata and tree reconstruction.
The maintainer confirmed the 2.8.3 Windows comparison works and reported a
path mismatch in 2.8.4. The corrected shared output location has passed a
local path fixture; live Windows verification remains pending.
