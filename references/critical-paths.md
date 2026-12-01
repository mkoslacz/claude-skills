# Critical paths

The rules for a repository's critical-path record and for the work that touches its paths. Tools
copy these sections rather than a skill citing them: the `skeleton` command of
`<resolved-toolkit>/tools/critical_paths.py` prints `## Repository record` beside the skeleton it
renders, and that module's `context_block` includes each role section after it in the brief, packet
or payload of the role it names. No `SKILL.md` cites this file, so a rule changes here, never in a
skill. Each section stands alone, because a tool prints it alone.

## Repository record

`docs/plumbrule/critical-paths.md` describes a repository: which business paths it has, how its
application starts, and whether a running-app lane exists. It is a description, not lifecycle
state, and no review, guide or report owns it; re-running learn-project's critical-paths step
refreshes it. `<resolved-toolkit>/tools/critical_paths.py skeleton --root .` renders it with every
value a `{{FILL: …}}` marker that states its grammar and the CI files it found already named.

Three fields, each on its own line and each exactly once:

- `**Running application:**` — the one command that starts the application, or
  `none — {reason}` for a repository with no runnable application (a library, a toolkit of
  scripts, a document set). A bare `none` is refused.
- `**Running-app lane:**` — ``ci: `{file}` job `{job}` — entry `{command}` ``,
  ``local only: `{command}` — {why not in CI}``, `absent`, or `not applicable`. It is
  `not applicable` exactly when the application is `none`.
- `**CI:**` — ``{system}: `{file}` ``, naming every CI file that runs, comma-separated, or
  `none — {what was searched}`.

Under the heading `Critical business paths`, a table with the columns `Path`, `Entry points`,
`Callers` and `Flow` holds one row per path, named the way the team names it (`invoice`,
`voucher`, `accounting export`), never a code identifier. A running application has at least one
row, and no cell is empty.

- **Entry points**, comma-separated. A route or URL with placeholder parameters
  (`/invoice?id={id}`) or a menu path (`Admin > Invoices > Export`) is clickable. An entry point
  nobody clicks ends with exactly one mark: `(cron)`, `(cli)`, `(callback)` or `(partner)`. Any
  other mark is refused.
- **Callers**, comma-separated, every one with `path:line` evidence and its kind in parentheses:
  a template or script that links the path, a PDF that fetches it back, an e-mailed link, a cron,
  a partner's call. `app/invoice.py:12 (template), cron/export.php:3 (cron)` passes;
  `app/invoice.py (template)` is refused.
- **Flow**, one of `money`, `document`, `booking`, `access` or `other`.

For example, a PHP application started by Docker, with Bitbucket Pipelines as its CI, records
`docker compose up app db` as its application, `absent` as its lane while no job drives the running
application, ``Bitbucket Pipelines: `bitbucket-pipelines.yml` `` as its CI, and an `invoice` row
whose entry points are `/invoice?id={id}` and `php cron/export.php (cron)`.

When the application runs and its lane is not `ci:`, the root `CLAUDE.md` carries one line under
`## Known Issues & Tech Debt` naming `docs/plumbrule/critical-paths.md` with impact high: the
running application's paths are exercised by no CI job. A `none` record owes no such line.

`<resolved-toolkit>/tools/critical_paths.py check --root . --record docs/plumbrule/critical-paths.md`
runs `record_errors` and that `CLAUDE.md` rule, printing one refusal per line, and exits 0 only on a
complete record. learn-project reports nothing about the record until `check` exits 0. `check`
reads shape, never truth: whether the rows name the repository's real paths and callers is
learn-project's judgment.
