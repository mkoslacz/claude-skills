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

## Card field

Every implementation-guide card carries one reader-visible `**Critical business path:**` line,
unless the target's record declares `**Running application:** none — {reason}`. With no record, the
line is owed. Its grammar is:

```text
**Critical business path:** {path[, path...]}; class: {A|B|C} — {reason}; risk: {high|medium|low}; callers: {path:line (kind)[, ...][, unknown: {what could not be traced}]}; narrowing: {yes — what changes|no}
```

Use the team's path names from the record. A card that reaches no path says
`**Critical business path:** none — {reason}`. Class each changed entry point A, B or C from the
effect on the complete business flow; the PR takes its highest class. Name the reason. When a cast
or escape decides the class, name the column type and where its type is defined; the consumer's PHP
examples illustrate that check, they do not limit it.

Risk follows the class and flow: a class C change or any narrowing is high; a shared helper on a
money, document or booking path is high; class B is medium; class A is low. A path name must occur
in the target record when it declares a running application. Callers come from tracing the code,
not from the finding text: routes, templates and scripts, PDF self-fetches, e-mailed links, crons,
partner calls and CLI entry points. Put any caller you could not trace after `unknown:`.

A narrowing is class C at high risk and carries `**Decision needed:**` as a product decision that
states the behaviour change. A path-bearing card carries either a Definition of Done bullet
`exercised in the running app: {lane case or named manual check}` or
`**Not E2E-verified:** {why}`. Verification, outcome review and the PR carry that proof or
limitation forward. The field reader checks its shape; the verifier checks its claims against the
code.

## Writer duties

A card that names a path is exercised in the running application. Its Definition of Done names the
lane case or manual check with `exercised in the running app: {case}`, or the writer reports
`**Not E2E-verified:** {why}`. A narrowing is never settled by editing the earlier test that
encoded the old behaviour as legitimate. Trace callers before changing a shared helper.

## Verification

When a guide has a path-bearing card, the verification report carries one row for that card in the
`## Critical path exercise` table, with columns `Card`, `Critical business path`, `Risk`,
`Exercised by` and `State`. `running app` names the lane cases, or a named manual check with its
command and exit. `unit level only — critical path not exercised` says what ran in `Exercised by`.

Whenever a row is unit-level only, `## Recommendation` uses
`⚠️ **Verified at unit level only — critical path not exercised**: {cards}` in place of
`✅ **Implementation complete**`. Card outcomes keep their Definition of Done meaning; this adds
no outcome word.

The verifier emits an `IV-nn` naming the card for a real caller the card does not list; a class or
risk below this rule (including class A claimed for a cast on a non-integer column); a test-local
stand-in for a production function the real route loads, such as a test's own `error()` stub; or a
narrowing settled by editing the earlier test without the product decision. A lane card is
`verified` only on an observed CI run of its job on a PR branch, read through the CI system's CLI
or API, or on a named manual observation.

## Outcome

When a measured finding's covering card names a path, the outcome report carries one row for that
path in `## Running-app coverage`, with columns `Critical business path`, `Cards`, `Measured in`
and `Evidence`. `achieved` requires a `running app` row for each named path. Otherwise the finding
is `not read`, with the reason `running app not exercised — measured on stubs only: {what ran}`.
Its `EFF-nn` recommendation names the running-app reading that would produce it: the lane case or
the CI job. This adds no class word.

## Running-app lane in CI

The lane deliverable is a CI job in the project's own CI system. It runs the lane on the base
branch and every PR branch, fails on an unexpected difference, prints its summary for the PR, and
uses an entry command that also runs locally. A lane card writes
``**Running-app lane:** `{CI file}` job `{job}```, lists that CI file under `#### Scope` in `Files:`
or `New files:`, and includes the Definition of Done bullet `the lane runs in CI on the base branch
and on every PR branch`.

When `**CI:** none — …` or no record is available, `**Decision needed:**` names each owner act:
enabling the CI service, its minutes or billing, a PR-comment token, the first run, an optional
merge check, and a self-hosted runner as fallback. A local run alone never verifies the lane.
When the record says an application runs and its lane is not `ci:`, the planner adds a first-wave
lane card if any guide card is high risk. A record declaring no running application owes no lane.

Keep the lane stack-neutral: one case per critical path in the record; a base-against-branch
comparison per step; and an intended-difference list with one line per case and its reason. Use a
synthetic or dumped schema. Bound parallelism with `xargs -P N`, never shell job control in a
non-interactive shell, and set a memory limit per container or VM. Local sweeps run under
`python3 <resolved-toolkit>/tools/host_gate_lock.py run --lock-class heavy --` so they never overlap a verifier's
container tests. The consumer's PHP, Docker and Bitbucket lane is a worked example, not the rule.
