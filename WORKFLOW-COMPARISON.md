# GitHub-compatible local comparison (2.8.3)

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
workflow dispatch, and no existing source checkout changes. The output path is
shown in the log and tooltip, using the existing unique filename mechanism in
the program directory. Select the file explicitly for the existing tools.
Identical content uses the same filename; date or author changes can change it.
If the scoped comparison is empty, nothing is saved.

The GitHub workflow itself is unchanged. The new comparison does not retrieve
the Actions variable dynamically; it uses the public upstream URL confirmed
by the maintainer. A future change to that variable would need a matching
configuration/code change here. Other languages currently use English fallback
for this new dialog, except German.

Test status: offline synthetic Git fixtures verify binary changes, exclusions,
rename handling, empty comparisons, exact metadata and tree reconstruction.
The Windows dialog and comparison against the live public repositories have
not yet been verified.
