# Review ingress — finalized report → detached receipt

The one recipe every producing review skill runs to turn its finalized bytes
into cases. `extended-code-review`, `redo-code-review`, `product-review`,
`ux-review` and `conversion-review` cite this file and add only what is
genuinely theirs: the producer literal, the producer-key shape, the normalized
projection, the report path, and their own evidence boundary.

Authority lives elsewhere and is not restated here. The routing decision is
`## Routing preflight` in [`lineage-v4.md`](lineage-v4.md); the admission rules —
producer keys, fingerprints, matching, partial bootstrap — are
[`lineage-v4-ingress.md`](lineage-v4-ingress.md). This file is the executable
order of operations between them.

## Before the ingress

Run the **routing preflight** first. A root review usually returns *proceed*:
the ingress below initializes the graph atomically, so never run any graph write
to prepare for it. Two states do not proceed — an incompatible pre-hardening
ledger routes to archive → fresh root, and a repository with nothing worth
reviewing yet answers "nothing to do yet".

Resolve storage before graph state. On a post-cutover repository, the canonical
ledger is the Git-ref sidecar: fetch/import its transaction namespace from the
declared remote, validate the cutover marker and immutable bytes, then lint.
For a clean clone or another checkout use the storage interface, not a normal
branch fetch:

```text
python3 references/lineage-v4.py sidecar-fetch --root . --remote <declared-remote>
python3 references/lineage-v4.py sidecar-status --root .
python3 references/lineage-v4.py lint --root .
```

The producing checkout publishes its transaction refs through the approved
sidecar transport before another checkout consumes the receipt. Never copy
event files or write refs directly. `.review-lineage/v4/events/` is read-only
legacy input after cutover; before cutover it is usable only as the complete,
readable legacy ledger. A missing marker, partial import, unreadable
transaction, or competing storage source is unavailable, not a fallback to a
local directory.

The Markdown report and its source evidence in the lineage graph are
deliberately separate. A filename, report version, branch, path, header, live
URL, screenshot, signed-in session, release-note claim, or report-local key is
never planning authority. The authority after a successful ingress is the
immutable `review_ingested` graph event and its detached CLI receipt.

## 1. Confirm the source head

Commit or stash everything first: the ingress derives the ref set from the
checkout itself and refuses a dirty tree with
`GIT_TREE_DIRTY:<n>:<first-five-relative-paths>`.

```text
git status --porcelain   # must be empty before ingress
```

Redirect tool caches and coverage data outside the working tree rather than
deleting them afterwards. A tree that moves after the findings are written makes
this report non-plannable — do not re-point it at a different commit instead.

For a post-cutover document kept in the repository, finalize and commit its
bytes before ingress. The artifact carries two non-interchangeable bindings:
semantic `source_ref_set` describes the code audited, while `document_ref_set`
identifies the committed revision holding the bytes named by `document_ref`.
They often coincide for a root review, but neither is inferred from a dirty
worktree, `HEAD`, or the other binding.

Capture the frontier the same way, with `lint --root .`, and keep its exact
single `graph_heads` value (`GENESIS` only when the graph is genuinely empty).

**A running external environment needs one more thing.** A review of a deployed
product is sourceable only with a trustworthy build or release identity *and* an
explicit mapping from that build to the exact commit. A URL, wall-clock
observation, screenshot, or bundle filename alone is not that mapping.

## 2. Write one canonical row per finding

Every actionable finding gets exactly one row in the report's `## Findings`
table, under the explicit `Type`, `Severity`, `Location` and `Problem` columns
that `lineage/findings_table.py` reads. `Area` is display context: never a
substitute for `Type`, never mapped to it, never fingerprint input. Use
repository-relative locations without volatile host paths.

The rendered `#` column, its sort order, report version, timestamp, branch,
recommendation, and a line number alone are not stable identities. The same
finding described in Details, Quick Wins, or Technical Debt keeps one
Findings-table row; do not create extra cases for repeated prose. Merge
duplicates before rendering.

A report-local key (`CR-nn`, `PR-...`, `UX-nn`, `CONV-nn`, `LEG-nn`) is stable
within its producer and across delta reports, but is never a canonical case ID.
If a relationship to an existing but differently fingerprinted case is genuinely
intended, name the exact prior case only through an explicit guided or human
choice. Never guess, silently deduplicate, or collapse an ambiguous match — an
ambiguity stays blocked rather than being resolved by the producing skill.

## 3. Finalize once

Render a complete report with the static source-lineage header and atomically
write its final bytes. Do not edit it again to insert a digest, frontier, or
case IDs; that is what makes the digest self-referential.

- **Immutability rule:** never amend this Markdown after hashing to copy those
  values into it.

For a post-cutover repository, the document-finalization path binds the source
run and artifact at the committed `document_ref_set` and records the producer's
own `pipeline_settlement` in the same sidecar invocation. That settlement only
accounts for this document commit: it is not an attempt, repair, verification,
or external `manual_hotfix`.
Prepare that bounded intent before committing with
`prepare-pipeline-settlement`, then use the atomic
`finalize-pipeline-artifact` writer after the exact commit. There is no
standalone settlement command to call or reproduce.

## 4. Call the common ingress, not hand-authored events

After the final bytes are written, parse that exact table once and derive every
`{producer_key, fingerprint, title}` item from it. Do not transcribe a second
normalized object or map `Area` to `Type` heuristically:

```python
from pathlib import Path
from lineage.findings_table import (
    NO_FINDINGS_TABLE,
    PARSED,
    finding_producer_key,
    parse_findings_table,
)
from lineage.ingress import review_case_fingerprint

table = parse_findings_table(Path("<the finalized report>").read_text(encoding="utf-8"))
if table.state not in {PARSED, NO_FINDINGS_TABLE}:
    raise ValueError(f"unreadable Findings columns: {table.state}")
findings = [
    {
        "producer_key": finding_producer_key(artifact_id, row.row_number),
        "fingerprint": review_case_fingerprint("<producer>", row.normalized),
        "title": row.cells["Problem"],
    }
    for row in table.rows
]
```

Write the request JSON under `.review-lineage/pending/`. Before writing anything
under `.review-lineage/pending/`, apply the [shared graph-hosting staging
rule](lineage-v4.md#consumer-staging) to the repository's `.gitignore`; it
prevents the staging file from causing `GIT_TREE_DIRTY`. The handler reads
**exactly** these keys and refuses any other with
`UNKNOWN_REVIEW_REQUEST_KEY` — a stray key is not ignored, and a value under a
sibling command's spelling is `REVIEW_VALUE_UNDER_WRONG_KEY`:

```text
project_id  project_key  repo_id  repo_key  component
review_run_id  artifact_id  document_ref  findings
expected_graph_heads  source_available  bootstrap  recorded_at
```

The ordinary request must state `project_id`, `project_key`, `repo_id`,
`repo_key`, `component`, `review_run_id`, `artifact_id`, `document_ref`,
`expected_graph_heads`, `findings`, and `source_available`. State
`source_available` even when it is `true`: omission is not permission to infer
that the source is available. `bootstrap` is additionally required only when a
new `GENESIS` root is claimed; `recorded_at` is the optional clock-skew escape
hatch. The handler's required-presence boundary is pinned below for the
documentation contract test; its members are the fields whose absence the CLI
refuses before it can select a default.

<!-- lineage-cli-required-keys: ingest-review = expected_graph_heads findings source_available -->

`findings: []` is an explicit clean-review result and remains valid. Omitting
`findings`, `expected_graph_heads`, or `source_available` is instead an
unavailable request (`MISSING_REF:<key>`) that appends nothing. The frontier is
never inferred.

`component` and `repo_id` are what let the handler read the checkout's identity;
the semantic commit itself comes from the host, never from the request, so there
is no caller-controlled `source_ref_set` key here. `document_ref` is the
portable locator bound to the document revision —
`repo:<repo_key>@git:<full-sha>:<report-path>` — while its separately verified
`document_ref_set` binds the final bytes. Neither binding may be supplied by
retargeting the other. A revision the ingress did not admit is
`DOCUMENT_REF_REVISION_NOT_ADMITTED`. An omitted `expected_graph_heads` is
`MISSING_REF:expected_graph_heads` and writes nothing.

```text
python3 references/lineage-v4.py ingest-review --root . \
  --request .review-lineage/pending/<artifact_id>.review-ingress.json \
  --artifact-file <the finalized report>
python3 references/lineage-v4.py lint --root .
```

This invokes `lineage.ingress.ingest_review(...)`, which binds the raw final
report bytes, source ref set, review run, artifact, cases, relations, and
observations in one ingress event. Do not initialize a graph or append a partial
event by hand.

## 5. Keep the receipt detached and authoritative

On `complete`, retain the CLI JSON result: `review_run_id`, `artifact_id`,
`artifact_digest`, semantic `source_ref_set`, document binding
`document_ref` / `document_ref_set`, `event_id`, `event_digest`, `graph_heads`,
and `case_mapping`. Its mapping is the required retrieval table:

| Producer key | Canonical case | Observation | Match |
|---|---|---|---|
| `<producer key>` | `case_...` | `obs_...` | new / exact / related / regression |

The operator may persist that CLI JSON under the already-excluded
`.review-lineage/receipts/` directory for convenience, but the immutable
graph event ID/digest — not the sidecar copy — is authority.
Announce this report as a planning source only when ingress and postflight lint
are both `complete`.

Those same four `match` values are what a findings table's `Match` column shows:
join this mapping on `producer_key` and copy the value verbatim. Nothing else may
fill that column — not a filename, not a report version, not a comparison of two
reports, not your own recount of the case set. Step 3 freezes the report bytes
before this receipt exists, so a report finalized ahead of its own ingress ships
the column empty and says why under the table; never let an empty cell stand for
`new`. Display the joined table with the receipt instead. The verdict is display,
not lifecycle — rendering `regression` creates, closes or reopens no case.

Never add the result, digest, frontier, or mapping back into the report whose
bytes were hashed.

## 6. Fail closed, but keep the human report useful

If source identity, the exact frontier, or external evidence is unavailable,
treat the result as `source-unavailable` / **non-plannable**. Conceptually this
is `source_available=false`: it appends no event, run, artifact, case, or
observation. Do not force the CLI, invent a repository ref, use `HEAD`/`latest`,
or treat an `artifact://` retrieval handle as identity. A screenshot-only or
live-only audit therefore has no planning authority on the graph.

If ingress or lint returns `ambiguous`, `stale`, `unavailable`, or `invalid`,
preserve the final report and the detached failure result, label it
non-plannable, and resolve the stated condition before a new review; do not retry
against a different head under the old findings.

`STALE_CODE_HEAD:source_ref_set` with exactly one graph head is the one such
condition with a defined remedy rather than a stop: the code moved outside the
pipeline since the last recorded head. The remedy proceeds only when read-only
preflight proves the move was external. Obtain explicit operator confirmation,
then record the attemptless external `manual_hotfix` via
`### Out-of-pipeline code movement` in `references/lineage-v4.md`; never
auto-carry an observed checkout head. A same-invocation document commit uses its
owned `pipeline_settlement`, not this route. Then repeat ingress on the new
frontier with the same finalized bytes.

If the resolver or linter returns `ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE`,
surface it in one line with its source kind and recommend a full review: the root
was admitted from material narrower than a review of the code, so debt nobody
wrote into a findings table has no case on this graph.

## 7. Re-reviews add evidence; they never close it

A rerun creates a new report, run, artifact, and observations while retaining
prior evidence. If an earlier issue is absent, say only `not_observed_at_ref` —
"not observed at this precise source ref". Do not call it fixed or resolved,
delete its history, or emit `verified_resolved`. Only a valid `/impl-verify` flow
may make that case transition.

## 8. Keep the state axes separate

The report may describe code state and observation evidence. It states
integration, deployment, and live or release proof independently as
`not evidenced` unless exact evidence was supplied. Test results, a release note,
a build label, or an observed UI change are not deployment or live-proof events.

The ingress and an optional detached receipt are local, reversible metadata only.
They relax no stop-line, authentication, destructive-action, payment, consent, or
no-production-write rule the calling skill's safety protocol states.
