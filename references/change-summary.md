# Change summary

Use this procedure for every PR or Jira task for a foreign repository. It prepares a short,
reviewable account of what changed and what a person should check. The toolkit does not decide
whether the filled summary is factually right; the operator checks each value.

## Change class

Assign one class to each changed entry point by its effect on the complete business flow:

- **A** keeps the same behavior and changes only presentation or nonfunctional detail. A label
  or log message is an example.
- **B** changes a step while preserving the flow's result, such as adding validation for an
  optional value. Check the ordinary path and the affected edge cases.
- **C** changes, removes, or narrows a required business result. A new required parameter or a
  cast that changes how a stored amount is interpreted can make a change C. A shared helper on a
  money, document, or booking path is high risk.

Use the column type and its schema location when a cast or escape affects classification. A
caller listed by the code can reveal a route the changed file alone does not show. The highest
class among the changed entry points sets the summary class.

## Usage and depth

Trace callers from code. Production usage is supplied only by the operator's read-only query for
the previous 90 days; the toolkit never queries production or staging. Mark usage **dormant** only
when there was no use in those 90 days or the route is unreachable. If evidence is unavailable,
usage is **unknown** and is treated as active.

| Class | Usage | QA depth |
|---|---|---|
| A | Not needed | smoke |
| B | active, dormant, or unknown | smoke + edges |
| C | dormant | smoke + changed rule |
| C | active or unknown | full |

The operator fills `class`, `why`, `usage`, `usage_source`, and `depth`. A class A summary may
leave usage blank; its rendered usage line says `not needed for A`.

## What to write

`python3 <resolved-toolkit>/tools/pr_export.py summary --root <repository> --base <base> --head <head> --guide <guide>`
prints a JSON skeleton followed by this reference. Repeat `--guide` for every relevant guide. The
skeleton lists each changed file's changed lines and, when available, the declared SQL column
types for names those lines mention.

Fill each Required row with a role, a real entry point, an action, and the expected result. The
request must be paste-ready: state what the person should ask or do, the response they should
expect, where to check it in the UI, and what the action changes. Required rows are the manual
acceptance checklist. Optional rows are useful extra checks and are not part of Jira's test scope.

For a non-clickable entry point such as a cron, CLI, callback, or partner call, supply both a
`{{STAGING: …}}` test value and a `{{VAULT: …}}` location for the test account or secret. Each row
with either slot also needs one read-only `SELECT` that retrieves the staging value or confirms the
test identity. The rendered Developer prep count names how many rows still need those values and
the vault entry. Do not put an attack, injection, or crafted-payload row in a staging or production
checklist; those are not accepted summary row kinds.

The skeleton's `placeholders` list records every token it wrote, verbatim and in writing order:
each `{{FILL: …}}` marker and each default `{{STAGING: …}}` and `{{VAULT: …}}` slot text. Keep the
list as written; the rendered body never shows it. A recorded token still present in any Required
or Optional row cell (`role`, `where`, `action`, `expected`, `staging`, `vault`, `select`), in any
letter case, is refused, naming the row, the cell and the token. Any value you write yourself is a
real value the operator checks, whatever its brackets: `<booking><id>42</id></booking>` passes in a
summary that keeps the skeleton's list. A summary without the list is checked against one fixed
list instead: the two default slot texts and `<id>`.

`summary_refusals` rejects any remaining `{{FILL: …}}` marker, an invalid class or depth, missing
Required rows, a recorded placeholder left in a row cell, unsafe SQL, and unsupported row kinds.
Once its refusal list is empty, render the body with:

`python3 <resolved-toolkit>/tools/pr_export.py summary --filled <summary.json> --body-file <body.md>`

The output contains `## What this touches`, `## QA depth`, `### Required`, and `### Optional`. Its
last section, `## For the Jira task`, is labelled **Scope of tests** and repeats only Required
rows.

## Jira handoff

The toolkit writes no Jira issue. The operator, or a connector the host provides and the operator
directs, pastes `## For the Jira task` into the task. The body file is also the PR description
input; the operator reviews it before publishing.
