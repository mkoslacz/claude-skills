# Review Lineage V4 — immutable case graph

This is the single source of truth for the anti-loop contract used by
`impl-guide`, `start-impl`, `impl-verify`, and `redo-code-review`.

Its purpose is to stop a pipeline from treating a renamed report, a fresh
worktree, or a passing local test as proof that an earlier logical problem is
gone. It is deliberately a **repo-local, append-only graph**, not a report
chain, semantic-search result, or mutable registry.

## Authority and storage

Each target project keeps the graph with its code:

```text
.review-lineage/v4/
  events/
    <event-digest-hex>.json       # one immutable event per file; digest stays in JSON
  .append.lock                    # local CAS coordination only
```

An event file is content-addressed and created with exclusive-create semantics.
The filename omits the `sha256:` prefix so it is valid on Windows as well as
Unix; the event body remains the canonical full digest. Local CAS uses the
native standard-library lock for the host and fails closed if no safe lock is
available.
Events are never rewritten, deleted, or compacted into `registry.json`.
The resolver materializes the current projection from all event files every
time. A normal append compares its expected event frontier with the current
frontier; concurrent worktrees that produce independent valid events remain as
two graph heads until an explicit reconciliation joins them.

### Bootstrap, snapshots, and finalized bytes

The first legal root review is not reconstructed from a conversation, a prior
Markdown report, a graphless bootstrap guide, or a directory listing. Generate
a canonical snapshot first:

```text
python3 references/lineage-v4.py snapshot --root . --repo-id repo_catalog --repo-key github.com/acme/catalog --component services/search --output snapshot.json
python3 references/lineage-v4.py verify-snapshot --root . --manifest snapshot.json
```

The manifest is host-agnostic: it records normalized relative paths, file
bytes, relevant modes, symlink targets, explicit exclusions, repository
identity, and an exact `ref_set`/`ref_set_digest`. It rejects a changed,
missing, added, differently typed, or mode/target-mutated in-scope entry. An
absolute workspace path, branch name, hostname, or `.` component is never part
of the authority.

`init` writes a checked two-event bootstrap batch through a durable recovery
journal. If an interruption leaves that journal, `load`, `lint`, and append
fail closed with an unavailable result; run only
`python3 references/lineage-v4.py recover-init --root .` and inspect its
result. Do not delete a journal, synthesize a second genesis, or manually edit
event files.

### Incompatible pre-hardening V4 ledgers

An old V4 ledger can be structurally intact yet invalid under a later contract
(for example, a historical `integration_recorded` without the now-required
integration run, receipt artifact, and receipt digest). A descendant event
cannot make that malformed ancestor true. Do **not** edit old event files,
append a retroactive proof, manufacture a run/receipt, mark a case resolved,
or pass its guide or attempt to a normal continuation.

For the narrowly recognized `v4-pre-hardening-2026-07` profile, use the
separate, explicit cutover protocol. The normal `lint` and `resolve` results
intentionally remain `invalid`; the read-only preflight returns `unavailable`
with `LEGACY_LEDGER_BOOTSTRAP_REQUIRED` so a continuation cannot mistake
archival eligibility for authority. Any other invalid ledger remains blocked.

1. Create and verify a **current** canonical snapshot of the repository.
2. Run `legacy-bootstrap-preflight` with `mode: fresh_root`, the project/repo
   identity, and `legacy_profile: v4-pre-hardening-2026-07`. It returns the
   exact raw-byte event inventory and legacy ledger digest; it creates no files
   and does not acquire the graph writer lock.
3. Copy that complete inventory and digest **and** the returned current
   `source_snapshot_digest` / full `source_ref_set` unchanged into a new action
   request, then run `bootstrap-legacy-ledger --confirm-fresh-root`. The
   confirmation is an intentional authority cutover, not a repair approval.
   Keep those source bytes unchanged through completion: recovery re-verifies
   the journaled snapshot and returns `stale` rather than activating a root for
   drifted code.
4. Verify the archive. The old `.review-lineage/v4` is moved byte-for-byte to
   `.review-lineage/legacy/<archive-id>/v4`; its sidecar receipt is
   `archive-only`, never a V4 event. The fresh active graph contains only the
   current project/repository initialization events and imports no old run,
   artifact, case, attempt, proof, verification, release, or
   `verified_resolved` state.
5. Start again from a real current root review:
   `snapshot -> ingest-review -> impl-guide -> start-impl -> impl-verify`.
   The archived guide and attempt cannot continue or receive a V4 verification.
   If a cutover journal remains after interruption, all normal graph operations
   fail closed; run only `recover-legacy-bootstrap` and inspect/verify its
   result.

#### Detached historical implementation assessment

There is one intentionally non-authoritative exception for an **explicitly
selected** archived guide: an operator may ask whether its cards match current
code and tests. This is a report-only assessment, not a continuation. It never
imports historical cases/attempts, repairs an old integration, creates a V4
run/artifact/observation, sets `verified_resolved`, or turns its report into
input for `impl-guide` or `start-impl`.

First create and verify a current snapshot, then use the read-only command:

```text
python3 references/lineage-v4.py legacy-detached-verify-preflight --root . --snapshot current-snapshot.json --guide-file docs/impl-guides/exact-old-guide.md [--archive-id legacy_v4_<inventory-digest-prefix>]
```

The snapshot must use the active fresh root's exact repository/component scope
and only the canonical default exclusions (`.git`, `.review-lineage`); a
hand-picked component or `--exclude` set is rejected.

Without `--archive-id`, the command may select only one candidate whose sealed
archive record has the same canonical document path, raw-byte digest, and Git
blob as that exact file. It also verifies the archive receipt, the
`archive-only`/`not_reconstructed` boundary, active fresh-root event digests,
project/repository identity, and current snapshot. A missing blob, altered
guide, archive tampering, identity mismatch, stale snapshot, or ambiguity
returns a non-zero status and appends nothing.

Only a result with `lineage_mode: detached-legacy-verification`,
`v4_authority: none`, `allowed_v4_writes: []`, and
`may_set_verified_resolved: false` permits reading the guide and performing a
Markdown-only DoD/code/test assessment. Its delivery state is
`verified-detached`, `partial-detached`, or `blocked-detached`, never V4
`verified`. The result must record the current snapshot and the separate
not-deployed/not-live boundary; rerun `verify-snapshot` and active `lint`
before finalizing that report, or label it `blocked-detached`. A fresh root
review is still required before the normal V4 pipeline resumes.

Finalize a report or guide before registration. `register-artifact` computes
the raw-byte digest of a local finalized file and rejects a mismatch; later
`verify-artifact` detects mutation. A digest embedded in its own document is
not an artifact proof.

The graph's identity is portable:

- `project_id` and `project_key` identify the logical project or initiative.
- `repo_id`, `repo_key`, and `component` identify a repository and its
  monorepo component.
- Artifact, run, case, observation, hypothesis, attempt, and event IDs are
  opaque stable IDs (`art_*`, `run_*`, `case_*`, `obs_*`, `hyp_*`,
  `attempt_*`, `evt_*`). They are not paths.
- A path, branch, PR URL, tag, worktree path, or the word `latest` is a locator
  at most — never authority.

`artifact://docs/...` is an opaque MCP retrieval handle for one allowed corpus.
It is neither a graph ID nor a global artifact ID, and it must not be used as
`artifact_id`, `run_id`, or a canonical ref.

The Obsidian vault receives only a V3 receipt/pointer after durable work. It
never gets an event mirror, mutable registry, or copied report body. This
contract does not change MCP corpora, `extraPaths`, SSH, or permissions.

## Graph vocabulary

| Node / edge | Meaning | Cardinality rule |
|---|---|---|
| `artifact_registered` | An immutable review, guide, implementation report, integration receipt, verification report, release receipt, or legacy document revision. | Every rerun/revision gets a new `artifact_id` and content digest; use `based_on` / `supersedes`, never overwrite. |
| `run_recorded` | One immutable execution: review, planning, implementation, verification, integration, or release. | A run has exact input artifacts and an immutable `ref_set`; output artifacts may link back with `run_id`. |
| `review_ingested` | Atomic root-review/re-review receipt that materializes its review run, finalized artifact, case mapping, and observations. | It is the only common producer ingress; an ambiguous matcher or unavailable source appends nothing. |
| `review_merged` | Atomic, presentation-only receipt for explicit finalized review artifacts. | It materializes a merge run/artifact and row-to-source-observation projections; it never changes cases, observations, attempts, integrations, or verification state. |
| `case_opened` | A stable logical finding/problem, independent of report number or location. | A case can have many observations and attempts. |
| `observation_recorded` | The occurrence (or non-occurrence) of one case in one artifact/run at an exact code revision. | One artifact/run may observe many cases; one case may appear in many artifacts/runs. |
| `attempt_started` | One repair strategy, hypothesis/RCA, and exact code head for one or more cases. | One attempt may address many cases; never synthesize one attempt per card when the strategy is shared. |
| `case_related` | `split`, `merged_into`, or `duplicate_of` relationship between cases. | Preserve the old case and reason; never delete or retitle it into its successor. |
| `integration_recorded` / `reconciliation_recorded` | A change to code lineage or a deliberate merge of competing heads. | `merge`, `cherry_pick`, `rebase`, `manual_hotfix`, `revert`, `rollback`, and `override` are named events. |
| `repository_component_registered` | Adds an explicitly scoped component to an already registered monorepo. | It is an append-only component expansion with its own immutable initial ref; never rewrite the repository root. |

There is intentionally no report-level `lineage_root_id`. A review may contain
many cases; an attempt may repair many cases; a case may reappear in a new
review without becoming a new logical problem.

## Immutable references

Every continued flow supplies exact IDs plus a `ref_set`:

```json
[
  {
    "repo_id": "repo_catalog",
    "component": "services/search",
    "head": "git:0123456789abcdef0123456789abcdef01234567",
    "tree": "tree:sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
    "content_digest": "sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
  }
]
```

`head` is a full immutable commit or a content-addressed worktree digest;
`tree` and `content_digest` bind the exact content. An attempt carries both
`base_ref_set` and `head_ref_set`; an integration carries `expected_head_set`
and `result_ref_set`; verification carries `verified_ref_set`.

For a monorepo, include every affected component. For an initiative spanning
repositories, keep one governance ledger in the designated project repository
and include a ref for each affected `repo_id` / component. The resolver rejects
a partial or mismatching set instead of silently treating another repository as
unchanged.

An artifact uses a portable canonical document locator such as
`repo:github.com/acme/catalog@git:<full-sha>:docs/audits/report.md`; absolute
host paths, `file:` URLs, `..` traversal, symbolic refs, and every spelling of
`artifact://` are invalid. A continuation supplies the artifact's ID **and**
content digest plus the producing `run_id`; an ID alone is not enough to bind a
human-selected document to its exact revision.

### Root-review ingress

After the final review bytes and a verified source snapshot exist, run the
shared receipt instead of constructing individual root events:

```text
python3 references/lineage-v4.py ingest-review --root . --snapshot snapshot.json --request review-ingress.json --artifact-file docs/audits/report.md
```

The request carries the project/repository identity, immutable run/artifact
IDs, a portable `document_ref`, the expected graph frontier, and stable local
producer keys plus normalized fingerprints. The receipt returns the final
artifact/run/ref set, heads, created/related cases, mappings, and any blocked
ambiguity. `new`, `exact`, `related`, and `regression` are distinct matching
outcomes; ambiguity never silently deduplicates. A report with no trustworthy
snapshot or verified external build identity remains useful to a human but is
`SOURCE_UNAVAILABLE`, appends nothing, and cannot plan implementation.

### Explicit review merge ingress

`review_merged` is deliberately separate from `review_ingested`. A merged
report is a presentation layer, so reusing review ingress would incorrectly
create fresh observations or cases. First supply an explicit receipt for every
chosen source artifact (artifact ID/digest, review run ID, and exact ref set),
then map every source observation exactly once into one or more presentation
rows:

```text
python3 references/lineage-v4.py resolve --root . --request merge-preflight.json
python3 references/lineage-v4.py ingest-merged-review --root . \
  --request merge-request.json --artifact-file docs/audits/merged-review.md
```

The source list is canonicalized but never selected by filename, date, version,
branch, search result, or `latest`. All source receipts must have the same
project, current ref set, and one exact graph frontier. At least two sources
are required. An unavailable external-only review, missing receipt, wrong hash,
stale ref, incomplete graph, or parallel frontier appends nothing. A row may
contain several case IDs, but that is presentation grouping only: no
`case_related`, closure, or state transition follows from it.

## Event envelope

Every file validates to this shape. `event_digest` is calculated over all other
fields in canonical JSON and is also its filename.

```json
{
  "schema": "review-lineage/v4",
  "event_id": "evt_20260726_plan_01",
  "event_type": "artifact_registered",
  "recorded_at": "2026-07-26T14:00:00Z",
  "parents": ["evt_20260726_previous_01"],
  "expected_graph_heads": ["evt_20260726_previous_01"],
  "project": {
    "project_id": "prj_catalog",
    "project_key": "example/catalog",
    "initiative_id": "init_search_reliability"
  },
  "scope": [{"repo_id": "repo_catalog", "component": "services/search"}],
  "payload": {},
  "event_digest": "sha256:..."
}
```

The shared launcher is `references/lineage-v4.py` relative to an installed
skill. It exposes only deterministic local operations:

```text
python3 references/lineage-v4.py init    --root . --project-id ... --project-key ... --repo-id ... --repo-key ... --initial-ref-set refs.json
python3 references/lineage-v4.py recover-init --root .
python3 references/lineage-v4.py snapshot --root . --repo-id ... --repo-key ... --component ... --output snapshot.json
python3 references/lineage-v4.py verify-snapshot --root . --manifest snapshot.json
python3 references/lineage-v4.py append  --root . --event event.json --expect evt_exact_frontier  # every event except verification_recorded
python3 references/lineage-v4.py register-artifact --root . --event artifact-event.json --artifact-file finalized.md --expect evt_exact_frontier
python3 references/lineage-v4.py verify-artifact --root . --artifact-id art_exact --artifact-file finalized.md
python3 references/lineage-v4.py ingest-review --root . --snapshot snapshot.json --request ingress.json --artifact-file finalized-review.md
python3 references/lineage-v4.py ingest-merged-review --root . --request merge.json --artifact-file finalized-merged-review.md
python3 references/lineage-v4.py legacy-bootstrap-preflight --root . --snapshot current-snapshot.json --request legacy-bootstrap-preflight.json
python3 references/lineage-v4.py bootstrap-legacy-ledger --root . --snapshot current-snapshot.json --request legacy-bootstrap-action.json --confirm-fresh-root
python3 references/lineage-v4.py recover-legacy-bootstrap --root .
python3 references/lineage-v4.py verify-legacy-archive --root . --archive-id legacy_v4_<inventory-digest-prefix>
python3 references/lineage-v4.py legacy-detached-verify-preflight --root . --snapshot current-snapshot.json --guide-file docs/impl-guides/exact-old-guide.md [--archive-id legacy_v4_<inventory-digest-prefix>]
python3 references/lineage-v4.py impl-verify-record --root . --event verification-event.json --expect evt_exact_frontier
python3 references/lineage-v4.py resolve --root . --request preflight.json
python3 references/lineage-v4.py lint    --root .
```

For `bootstrap-legacy-ledger`, the action request repeats the identity/profile
from the read-only request plus `migration_id`, the complete
`expected_legacy_event_inventory`, `expected_legacy_ledger_digest`,
`expected_source_snapshot_digest`, and `expected_source_ref_set` returned by
that exact preflight. Omitting or changing any of those values is rejected; do
not hand-curate a smaller inventory or substitute a later snapshot.

Resolver exit codes are deterministic: `0 complete`, `10 ambiguous`, `11
stale`, `12 unavailable`, and `13 invalid`. Never replace a non-zero status by
guessing a newer file or search hit.

## Independent state axes

Do not collapse these words into a generic “done” state:

| Axis | Canonical values | What it proves |
|---|---|---|
| Attempt work | `planned`, `in_progress`, `implemented`, `blocked`, `abandoned` | What was worked on. `implemented` proves neither integration nor correctness. |
| Integration | `candidate`, `merged`, `cherry-picked`, `rebased`, `manual-hotfix`, `reverted`, `rolled-back`, `overridden` | How code moved between heads. `merged` proves neither deployment nor verification. |
| Evidence | `unverified`, `verified`, `failed`, `flaky`, `environmental`, `inconclusive` | What exact test/review evidence established. |
| Release | `not-deployed`, `deployed`, `live-verified` | Deployment and independently observed live behavior. |
| Case outcome | `open`, `verified_resolved`, `accepted-risk`, `deferred`, `reverted`, `regressed`, `duplicate`, `merged`, `split` | The current logical problem outcome. |

Only the dedicated `impl-verify-record` writer may append a
`verification_recorded` event; it stamps `emitted_by: impl-verify`. The generic
`append` writer rejects that event type. After a `complete` preflight for one
exact guide + attempt set + verified ref set, that event may move a case to
`verified_resolved`. `start-impl` may record an implemented attempt; it can
never close a case.

This is a deterministic workflow-authority boundary for the supported local
API, not a claim that a hostile actor with unrestricted write access to the
repository can be cryptographically identified. Such a threat model requires a
separately provisioned signing/capability authority and is intentionally not
silently implied by a field in a local JSON file.

Before that event, the same immutable verification artifact/run/ref set must
already contain exactly one `observation_recorded` for every covered case:
`not_observed` for a resolved case, `persists` for an unresolved case, or the
matching `flaky`, `environmental`, or `inconclusive` evidence state. A result
without that observation coverage is invalid rather than implicit proof.

`flaky`, `environmental`, and `inconclusive` verification retain an open case.
An additional attempt after a failed/inconclusive one must carry a different
`hypothesis_id`, `hypothesis_digest`, or `root_cause_digest`; a narrowed retry
does not bypass this rule by changing case scope or code head.

## Case-scoped attempts, integration proof, and partial verification

The guide scope, selected attempt scope, card scope, and retry scope are
separate. An `attempt_started.case_ids` value must be a non-empty, duplicate-free
subset of its guide cases. The guide retains every non-selected case and the
resolver returns `guide_case_ids`, `outstanding_case_ids`, and a warning when
selected work leaves obligations behind. A later retry can start at the current
exact code head (`base_ref_set == head_ref_set == expected_head_set`) while the
immutable guide ref remains its planning provenance.

Every `attempt_progressed` event must repeat exactly that attempt's `case_ids`,
give an exact `result_ref_set`, use a canonical `evidence_state`, and provide an
`evidence_digest`. `work_state` is its declared implementation outcome.
`start-impl` may use `unverified` evidence for in-progress/implemented work and
may record failure-class evidence only for blocked/abandoned work; it cannot set
`verified`.

Every `integration_recorded` event contains all affected `case_ids`, each
source attempt's exact `result_ref_set` plus its latest
`progress_evidence_digest`, and a finalized integration proof:
`integration_proof_run_id` (an `integration` run),
`integration_proof_artifact_id` (an `integration_receipt`), and its matching
`integration_proof_digest`. The receipt's run/artifact refs must equal the
integration result refs. Missing source, proof, scope, or incompatible head is
invalid; an integration is never inferred from a commit message.

`verification_recorded` names both `verification_run_id` and
`verify_artifact_id`, its exact guide/attempt/ref set, and one result per
covered case. The aggregate outcome is canonical: all resolved → `passed`, a
mix of resolved and non-resolved → `partial`, all unresolved → `failed`, a
uniform transient result → that result, and a mixed transient result →
`inconclusive`. A `partial` verification may close only the individual cases
marked `resolved`; `unresolved` maps to evidence state `failed`, never a
non-canonical evidence value. Postflight reports remaining guide cases rather
than declaring overall guide success.

## Required preflight and postflight

Each skill invokes the **same** resolver and linter. Preflight is read-only;
postflight validates the graph after appended events. `complete` is the only
authorization to continue.

| Flow | Exact preflight input | Allowed append | Forbidden transition |
|---|---|---|---|
| `merge-reviews` | explicit >=2 review artifact receipts (ID/digest/run/ref), complete source-observation coverage, project identity, exact current refs and graph head | one `review_merged` run/artifact/projection receipt | Selecting `latest`, a filename, or mutating case/observation/attempt state. |
| `impl-guide` | source artifact ID + digest + producing run ID/ref, active case IDs, project identity, expected graph head; a `merged_review` also supplies every raw source receipt | planning run + new guide artifact only | Creating an attempt or resolving a case. |
| `start-impl` | guide ID + digest + producing run ID, selected case subset, new/resumed attempt ID, expected code and graph heads | attempt, explicit work progress, integration proof/receipt, reconciliation events | `verified_resolved`, deployment, or live verification. |
| `impl-verify` | exact guide ID/digest/run, attempt IDs, selected covered cases, `verification_run_id`, `verify_artifact_id`, verified ref set, expected graph head | verify run/artifact, one matching observation per covered case, `verification_recorded` | Inferring merge/deploy/live state from tests. |
| `impl-verify` detached legacy assessment | explicit local guide bytes + current snapshot + one verified archive/fresh-root binding; it is not a resolver flow | none | All V4 events, case/attempt import, `verified_resolved`, planning or implementation authority. |
| `redo-code-review` | explicit prior review artifact ID + digest + run (not highest version), exact audited refs, selected cases | review run/artifact and observations/relations | Calling a case fixed merely because it was not observed; it may record `regressed`. |

For every flow, run:

```text
resolve → append exact immutable event(s) with --expect <frontier> → lint → resolve postflight
```

The request contains `project_id`, `project_key`, `expected_graph_heads`, exact
case/guide/attempt/artifact IDs, artifact digests, run IDs, and the relevant
immutable ref set. `impl-verify` uses `verification_phase: prepare` before
creating its fresh output IDs and `verification_phase: recorded` to validate
the exact emitted verification artifact/run during postflight. The CLI
returns `complete`, `ambiguous`, `stale`, `unavailable`, or `invalid` with
machine-readable reasons.

`legacy-detached-verify-preflight` is deliberately outside this resolver table:
its `complete` means only that a historical Markdown assessment may start. It
never authorizes a V4 write or changes the meaning of a non-complete normal
`impl-verify` resolver result.

For a guide based on `merged_review`, the resolver returns an ordered full
source set: the merged artifact plus every raw review artifact. The planning
run's `input_artifact_ids`, guide `based_on`, and guide
`source_artifact_ids` must be exactly that same set. Every planned case must
appear in a merge projection and in its underlying source observation. A
presentation row with several cases becomes several explicit guide obligations;
it does not authorize a synthetic case or a silent case relation.

### Artifact finalization order

A flow that produces a document — a guide, an implementation report, an
integration receipt, a verification report — appends several events, and their
order is fixed:

```text
preflight complete → finalize the bytes → record the run → register those exact bytes on the frontier the run left → append the events that resolve the artifact → lint → postflight resolve
```

`artifact_registered` carries a `run_id` that must already resolve, so the run
event is appended first and the artifact is registered afterwards with
`--expect` set to the frontier that run left. `register-artifact` digests the
file on disk, so the document must be complete before that step: a summary,
digest, frontier, or case ID written in afterwards breaks the binding it was
supposed to create. `register-artifact` is itself the append of the
`artifact_registered` event — do not append that event a second time. Anything
that names the artifact, such as an integration, a closure, or an observation,
comes after the registration and on the frontier it left.

Today those steps are `resolve`, `append` for the run event,
`register-artifact --artifact-file <finalized> --expect <frontier-after-run>`,
`append` or `impl-verify-record` for the dependent events, then `lint` and
`resolve`. The sequence is the contract, not the command spelling: if a step
later moves to a different writer, the order above still holds.

**This does not apply to `ingest-review` or `ingest-merged-review`.** Those are
atomic — one call takes the finalized bytes and materializes the run, the
artifact, and every observation or projection together, so their caller has no
order to get right and nothing to append by hand around them. Do not change
either ingress to match the sequence above.

## CAS, worktrees, and manual changes

Before an integration, `expected_head_set` must equal the graph's exact current
refs. If another worktree advances that head first, the append/resolver returns
`stale`; do not cherry-pick over it silently. Record the actual competing heads
and append `reconciliation_recorded` with both parent event heads and one exact
`result_ref_set`. A post-reconciliation attempt is new and points at that
resulting head.

If parallel branches also disagree about a case or attempt state, the graph
stays `ambiguous` after code-head reconciliation until that same event carries
an explicit `case_resolutions` or `attempt_resolutions` choice for every
conflicting axis. Each choice must exactly equal a state asserted by one of the
reconciled parents; it cannot manufacture `implemented`, `verified_resolved`,
`accepted-risk`, `deferred`, `verified`, `deployed`, or `live-verified`. Those
facts still require their own work, verification, policy, or release events and
evidence.

Record all of these explicitly with source/target ref sets, affected case and
attempt IDs, and a reason: `manual_hotfix`, `cherry_pick`, `rebase`, `revert`,
`rollback`, `override`. When an attempt is attached, the event also lists its
exact `attempt_source_ref_sets`, each progress evidence digest, and its
finalized integration run/receipt/digest; the target ref cannot be silently
attributed to an unrelated fix. A revert does not erase previous verification; it sets
the integration/case result to `reverted`. A later observation can then mark it
`regressed`.

Normal reconciliation uses every current parallel parent. If a recovery has
already left one observable head, append a `reconciliation_recorded` event with
`mode: single_head_recovery`, the unchanged surviving `result_ref_set`, and a
`recovery_provenance` list containing the surviving event ID/digest/ref set and
each unavailable competing head ID/digest/ref set, plus
`recovery_proof_digest`. It is a CAS-recorded recovery receipt, not permission
to recreate a lost event, change code, or close a case. If this evidence is not
available, stop with the precise unavailable/conflict result; never repair the
ledger by editing event files.

## Legacy, split, merge, and duplicate

`history_incomplete: true` is a small, explicit bridge for one manually
admitted historical case **inside a valid current graph**. It is not the remedy
for an incompatible V4 ledger: never mass-import cases from such a graph. Use
the recognized archive-and-fresh-root cutover above instead.

Use `case_opened` with `history_incomplete: true` and a `legacy_root` locator
for historical reports. This is a small explicit bridge, not a mass migration.
It may retain history and be planned, but it cannot become `verified_resolved`
until a verification event includes `legacy_reconciled: true`.

Use `case_related` rather than deleting or editing an old case:

- `split`: one broad problem becomes two or more child cases;
- `merged_into`: several cases are recognized as one canonical problem;
- `duplicate_of`: a newly reported symptom maps to an existing case.

The resolver returns `ambiguous` if a continuation names a non-canonical
duplicate/merged/split case without resolving its intended target.

## V3 vault receipt boundary

At session end, use the session-contract V3 note only as a compact pointer:

```text
project: prj_catalog / example/catalog
graph frontier: evt_... (digest sha256:...)
artifacts/runs: art_..., run_...
cases/attempts: case_..., attempt_...
immutable proof: repo:repo_catalog@git:<sha>:<path>; verify:<command/result>
delivery boundary: implemented/verified as applicable; not merged; not deployed; not live-verified
```

It must state the decision/reason, exact evidence, and merge/deploy boundary
that are not obvious from the graph itself. Do not copy a report, graph event
body, `artifact://` handle, or full ledger into `AI/`.
