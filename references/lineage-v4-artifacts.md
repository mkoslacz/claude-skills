# Lineage V4 — producing artifacts and appending events

On-demand companion to [`lineage-v4.md`](lineage-v4.md). Read it when your flow
**writes**: an event by hand, an attempt, an integration, a verification, or a
document the graph will register. A flow that only reads the graph, or admits a
finished document through an atomic ingress command, does not need this file.

## Graph vocabulary

| Node / edge | Meaning | Cardinality rule |
|---|---|---|
| `artifact_registered` | An immutable review, proposal, guide, implementation report, verification report, release receipt, or legacy document revision. | Every rerun/revision gets a new `artifact_id` and content digest; use `based_on` / `supersedes`, never overwrite. |
| `run_recorded` | One immutable execution: review, proposal, planning, implementation, verification, integration, or release. | A run has exact input artifacts and an immutable `ref_set`; output artifacts may link back with `run_id`. |
| `review_ingested` | Atomic receipt that materializes a source run, finalized artifact, case mapping, and observations. Carries both source kinds: a `review`/`review` pair for an audit, a `proposal`/`proposal` pair for what the operator asked for. | It is the only common producer ingress; an ambiguous matcher or unavailable source appends nothing. The two kinds are paired in `lineage/ingress.py` `INGRESS_SOURCE_KINDS`, so dictated bytes can never be registered under a review run. |
| `findings_observed` | Atomic admission of an already-registered artifact's `## Findings` rows onto an existing graph. | An observation is identified by `(artifact_id, producer_key)`; re-admitting appends nothing. |
| `review_merged` | Atomic, presentation-only receipt for explicit finalized review artifacts. | It materializes a merge run/artifact and row-to-source-observation projections; it never changes cases, observations, attempts, integrations, or verification state. |
| `case_opened` | A stable logical finding/problem, independent of report number or location. | A case can have many observations and attempts. |
| `observation_recorded` | The occurrence (or non-occurrence) of one case in one artifact/run at an exact code revision. | One artifact/run may observe many cases; one case may appear in many artifacts/runs. |
| `attempt_started` | One repair strategy, hypothesis plus root cause or approach, and exact code head for one or more cases. | One attempt may address many cases; never synthesize one attempt per card when the strategy is shared. |
| `case_related` | `split`, `merged_into`, or `duplicate_of` relationship between cases. | Preserve the old case and reason; never delete or retitle it into its successor. |
| `integration_recorded` / `reconciliation_recorded` | A change to code lineage or a deliberate merge of competing heads. | `merge`, `cherry_pick`, `rebase`, `manual_hotfix`, `pipeline_settlement`, `revert`, `rollback`, and `override` are named operations. `manual_hotfix` is an explicitly confirmed external movement only; `pipeline_settlement` carries semantic source reachability for its finalized document, never repair evidence. |
| `repository_component_registered` | Adds an explicitly scoped component to an already registered monorepo. | It is an append-only component expansion with its own immutable initial ref; never rewrite the repository root. |

There is intentionally no report-level `lineage_root_id`. A review may contain
many cases; an attempt may repair many cases; a case may reappear in a new
review without becoming a new logical problem.

### A case does not have to come from an audit

Four artifact types open cases: `review`, `verification_report`,
`implementation_report`, and `proposal`. The first three are documents whose
author looked at code that exists. The fourth is the operator naming capability
the code does not have yet, and it exists because a graph that can only open a
case by auditing something can only ever record repair — while the code it
describes also has to be *developed*.

The requirement that does **not** relax is the one every case has always had. A
case traces to immutable bytes, bound to an exact commit, under a stated
frontier. A proposal meets it the same way a report does — `/impl-guide` writes
down what the operator said, and `ingest-proposal` hashes those finalized bytes
against the verified checkout before opening anything. Without it there is
nothing for `/impl-verify` to check the delivered thing against.

Two consequences follow, and both are deliberate:

- **`guide` is still not a case-opening type, and `planning` is still not an
  observing run type.** A proposal is authored *before* a plan and is a separate
  artifact from it. A guide minting cases from its own cards would still be a
  plan serving as its own evidence — the one substitution this contract cannot
  afford, and the reason the boundary is drawn at authorship rather than at
  audit.
- **A proposal case has no root cause and is not "resolved".** Every case
  carries a `kind` — `defect` or `capability` — taken from the artifact type
  that opened it. A successful verification closes a defect as
  `verified_resolved` and a capability as **`verified_delivered`**, because a
  delivered feature filed as a repaired fault makes the ledger unreadable. An
  all-capability attempt names `approach_digest` rather than `root_cause_digest`
  — same strategy slot, same job, honest name; an all-defect attempt names
  `root_cause_digest`. Supplying the wrong one is refused
  (`CAPABILITY_ATTEMPT_HAS_NO_ROOT_CAUSE`,
  `DEFECT_ATTEMPT_REQUIRES_ROOT_CAUSE`). A case written before `kind` existed
  replays as `defect`, so no history changes meaning.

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

**`recorded_at` is an instant, and its offset must be true.** `Z` means UTC and
nothing else; a writer that records its own wall clock carries the real offset
instead — `2026-07-28T13:20:01+02:00` is admitted and compares as the same
moment as `2026-07-28T11:20:01Z`. Wall-clock time *labelled* `Z` is never legal.
An event may inherit a future stamp from its parents but may never add to one.
`utc_now()` always produces a correct instant, so omitting the field is the
safe default; the two refusals and their repair are in
[`lineage-v4-recovery.md`](lineage-v4-recovery.md).

After storage cutover, this envelope is stored as immutable bytes inside a
sidecar transaction, not as a working-tree event file. A transaction may carry
the exact atomic batch a writer needs, but does not change any event's digest,
parents, or meaning. The transaction ref and cutover marker are storage
provenance, not graph events and not a place to hide lifecycle state.

### Which events the generic writer may emit

`append` emits ordinary lifecycle records only. An event type is
**provenance-establishing** when both of these hold: it makes something outside
the event log authoritative inside it — finalized bytes, a repository identity,
a working tree's state, or a verification outcome — **and** there is a check on
that outside thing the graph provably cannot run, because projection sees only
events. Each such type has a dedicated writer whose whole job is to run exactly
that missing check immediately before the CAS append, and `append` refuses it by
name with `PROVENANCE_EVENT_REQUIRES_DEDICATED_WRITER:<type>:<command>`.

| Event type | Dedicated writer | The check the graph cannot run |
|---|---|---|
| `project_registered`, `repository_registered` | `ingest-review` | the root identity and its first refs describe this clean checkout |
| `artifact_registered` | `register-artifact` | the declared digest is the file's actual bytes, and the locator names an admitted revision |
| `review_ingested` | `ingest-review` | the checkout's git head plus finalized review bytes |
| `findings_observed` | `ingest-findings` | the rows admitted are the rows the finalized document holds |
| `review_merged` | `ingest-merged-review` | finalized merged bytes |
| `verification_recorded` | `finalize-pipeline-verification-batch` after cutover; `impl-verify-batch` for complete legacy storage | the `impl-verify` producer, stamped rather than claimed |
| `artifact_bindings_corrected` | `correct-artifact-binding` | the effective locator's raw bytes at its declared `document_ref_set` still match the artifact's immutable digest |

Every other type is an ordinary lifecycle record: it asserts a relation between
things the graph already holds, so projection decides it in full. `run_recorded`
is the load-bearing example, which is why the out-of-pipeline movement route
records its integration run through `append`. `attempt_started` and
`integration_recorded` are ordinary too — an attempt's digests are computed from
a sentence the guide already prints, and an integration's `result_ref_set` is a
git commit on a clean tree, itself the revision anyone can check out, so neither
imports a fact projection cannot see. `reconciliation_recorded` moves
`current_refs` and is still ordinary: it selects between ref sets its own parent
heads already recorded.

Two types satisfy the first half of the criterion and not the second, and are
deliberately left on `append` rather than handed a writer that could only
re-assert their own payload: `repository_component_registered`, which widens the
ref set of an already-admitted repository with no artifact or digest bound to
it, and `release_recorded`, whose `live_evidence` is free text. Both are
unguarded imports on the record.

This is a workflow authority boundary at the surface skills and operators reach.
It is not a claim that an actor with arbitrary repository write access cannot
alter local files.

`pipeline_settlement` is owned by the document-finalization writer rather than
by an ad-hoc generic append. It must publish the final document's run and
artifact binding in the same sidecar invocation, after the document source
commit exists. It is a carry-forward operation only because that committed
source revision remains semantically reachable from the producing ref. The
record establishes no attempt progress, case outcome, evidence, repair,
verification, deployment, release, or external movement. A caller must not
emulate it by writing a transaction ref or by appending a `manual_hotfix` for
its own document commit.

## Attempts, integration, and verification

The guide scope, selected attempt scope, card scope, and retry scope are
separate. An `attempt_started.case_ids` value must be a non-empty,
duplicate-free subset of its guide cases. The guide retains every non-selected
case, and outstanding obligations are reported rather than dropped. A later
retry can start at the current exact code head
(`base_ref_set == head_ref_set == expected_head_set`) while the immutable guide
ref remains its planning provenance.

Every `attempt_progressed` event must repeat exactly that attempt's `case_ids`,
give an exact `result_ref_set`, use a canonical `evidence_state`, and provide an
`evidence_digest`. `work_state` is its declared implementation outcome.
`start-impl` may use `unverified` evidence for in-progress/implemented work and
may record failure-class evidence only for blocked/abandoned work; it cannot set
`verified`.

### What the attempt digests cover

Every attempt has immutable `hypothesis_digest` and `evidence_digest`, plus
exactly one immutable strategy digest: `root_cause_digest` for an all-defect
attempt or `approach_digest` for an all-capability attempt. A guard that
compares digests is worthless when two runs digest different bytes for the same
claim. Each named field is `lineage.model.sha256` applied to exactly this object
and nothing else:

```text
hypothesis_digest = sha256({"hypothesis": <the attempt's hypothesis statement>})
root_cause_digest = sha256({"root_cause": <the attempt's root-cause statement>})
approach_digest   = sha256({"approach": <the attempt's Approach statement>})
evidence_digest   = sha256({"attempt_id": <this attempt's ID>,
                            "work_state": <the work state this event records>,
                            "evidence":   <what was run and what it showed>})
hypothesis_id     = "hyp_" + hypothesis_digest.removeprefix("sha256:")[:16]
```

A statement is the sentence as the guide or report prints it with its label and
markers removed — `**Hypothesis:** `, `**Root cause:** `, `**Approach:** ` and
the surrounding `**` are not part of the digested string — and nothing else
changed: no trimming, no case folding, no re-wrapping. **`sha256` already
applies `canonical_json` to its argument**, so passing `canonical_json(…)` into
it digests the JSON text a second time and yields a value nobody else
reproduces. That single extra call is how three mutually incompatible
conventions came to be written in this repository. Worked examples, reproducible
with `lineage.model.sha256` alone:

```text
sha256({"hypothesis": "An attempt is one coherent repair strategy."})
  = sha256:0852b470842e29a69b7c6f277895008374c63ad42ed0b2a52bf8d4ecd980b7fa
  → hypothesis_id hyp_0852b470842e29a6

sha256({"approach": "Generate CSV from the filtered report rows."})
  = sha256:89c55193755c7ca7dc182dacbd76c54568583845b2a1128dff2cdbe527c823d4
```

For a new all-capability `attempt_started` event, send `approach_digest` and
never `root_cause_digest`. The model keeps the accepted value in its original
`root_cause_digest` storage slot and `project-cases` continues to return that
historical key; this preserves old events and readers, but does not authorize
the old name in a new capability payload.

Deriving `hypothesis_id` from the digest is deliberate: the guard compares
digests and never the ID, so a derived ID makes a fresh label over an unchanged
hypothesis visibly identical instead of deceptively new. A named artifact type
was considered for these inputs and rejected — the digest must be computable
from a sentence the guide already prints, and an artifact would make every
attempt wait on a registered file before it could start.

**The unit is the attempt, not the card.** `hypothesis_digest` and its
kind-specific strategy digest describe one coherent repair strategy, which is
what an attempt is; a guide emitting one per card emits values no attempt can
use. `evidence_digest` is narrower — one `attempt_progressed` event — because an
attempt progresses more than once and an integration binds the latest one.

**`case_ids` is deliberately not digested.** The guard fires when two attempts
on one guide share any case and repeat their hypothesis and strategy digests, so
folding the case set into the digested object would hand a narrowed retry a
fresh digest for an unchanged strategy — exactly the bypass
`## Independent state axes` ([`lineage-v4.md`](lineage-v4.md)) forbids.

### Bound v1 progress evidence and legacy replay

Every new `attempt_started` carries
`evidence_digest_contract: "attempt-progress/v1"`; the dispatcher, not a caller
request or guide text, owns that value. A historical event without the field
remains `legacy` during replay so immutable earlier ledgers stay readable; an
explicit value other than `attempt-progress/v1` is invalid.

For every v1 attempt, each `attempt_progressed` payload must contain a non-empty
literal `evidence` string and its digest must exactly equal the
`evidence_digest` formula above. The projection recomputes that object before it
changes any state, then stores the literal evidence beside the progress record.
A changed attempt ID, work state, evidence byte, or digest is
`ATTEMPT_PROGRESS_EVIDENCE_DIGEST_MISMATCH`; missing evidence is
`MISSING_REF:attempt_progress.evidence`. Do not pass `canonical_json(...)` into
`sha256(...)`: the helper canonicalizes the object once.

**The hypothesis is what was tried, not necessarily what shipped**, and a route
change never mints a second attempt. Both rules, and the schema field this
repository rejected for the job, are in
[`lineage-v4-recovery.md`](lineage-v4-recovery.md).

### Integration

Every `integration_recorded` event contains its `case_ids` and each source
attempt's exact `result_ref_set` plus its latest `progress_evidence_digest`.
Missing source, scope, or incompatible head is invalid; an integration is never
inferred from a commit message.

**`case_ids` is the exact union of the attached attempts' case scopes** — not a
subset, not a superset, and not a hand-written summary of what the round felt
like it covered (`INTEGRATION_CASE_SCOPE_MISMATCH`, raised by
`_apply_integration`). With `attempt_ids` empty there is no union to match and
the check does not run; that is the attemptless movement record
`### Out-of-pipeline code movement` ([`lineage-v4.md`](lineage-v4.md))
describes, and it leaves `case_ids` empty.

`pipeline_settlement` is not an attemptless integration shortcut. It has a
single job: make the committed source revision of a finalized graph document
the recorded continuation point in the same invocation that publishes that
document's run and artifact. It carries neither `attempt_ids` nor `case_ids`,
does not assert a repair, and is invalid for a stale or externally advanced
checkout. An external code movement uses the explicitly confirmed
`manual_hotfix` route in [`lineage-v4.md`](lineage-v4.md) instead; neither
record can resolve a case.

**An attempt stays verifiable after a later round moves the head.** A
round-level integration binds its attempts to the head *it* produced, and
`/start-impl` integrates per round, naming only that round's attempts — so
requiring the verified ref to equal an attempt's own integration result made
every earlier round permanently unverifiable the moment the next one landed. It
is a shape the procedure produces by construction, not an operator mistake. The
graph already records each move as `expected_head_set → result_ref_set`, so
`impl-verify` walks those edges backwards from the verified ref and accepts an
attempt whose integration result is any head reached that way. This reads
recorded evidence; it never assumes code survived a move nobody witnessed. Only
`merge`, `cherry_pick`, `rebase` and `manual_hotfix` carry work forward —
`revert` and `rollback` exist to remove it, and `override` says only that a rule
was set aside, so the traversal stops at all three and the caller gets
`VERIFY_REF_ATTEMPT_MISMATCH`. Findings admission walks the same edges for the
same reason.

### Verification

`verification_recorded` names both `verification_run_id` and
`verify_artifact_id`, its exact guide/attempt/ref set, and one result per
covered case. The aggregate outcome is canonical: all resolved → `passed`, a mix
of resolved and non-resolved → `partial`, all unresolved → `failed`, a uniform
transient result → that result, and a mixed transient result → `inconclusive`. A
`partial` verification may close only the individual cases marked `resolved`;
`unresolved` maps to evidence state `failed`, never a non-canonical evidence
value. Postflight reports remaining guide cases rather than declaring overall
guide success.

Before that event, the same immutable verification artifact/run/ref set must
already contain exactly one `observation_recorded` for every covered case:
`not_observed` for a resolved case, `persists` for an unresolved case, or the
matching `flaky`, `environmental`, or `inconclusive` evidence state. A result
without that observation coverage is invalid rather than implicit proof.

`impl-verify-batch` journals the run, the artifact, the observations and the
closure together, so the caller has no order to get right around it.

## Documents

Two rules bind every document a flow produces: what it is called, and the order
in which it is bound to the graph.

Every post-cutover document also has two distinct immutable reference bindings:

- `ref_set` is the semantic code state the producing run observed, planned,
  implemented, or verified.
- `document_ref_set` is the committed source revision containing the final bytes
  named by `document_ref`.

They may point at the same commit, but are not interchangeable. The
document-finalization writer verifies the raw bytes at `document_ref_set`; it
must not register a file still present only in a worktree, retarget the locator
to `HEAD`, or infer the document commit from the semantic ref set.

### Correcting a historical artifact binding

An invalid historical locator is not repaired by rewriting its
`artifact_registered` event. The bounded
`artifact_bindings_corrected` relation preserves the artifact ID, producing
run, semantic `ref_set` and `content_digest`; it names the prior effective
binding and a replacement `document_ref` / `document_ref_set`. Projection and
lint retain both the original registration binding and the latest effective
binding. The dedicated primary-checkout API,
`lineage.artifact_binding.append_artifact_binding_correction_batch(root, event, expected_heads)`,
reads the replacement raw Git blob and refuses the append unless its digest
equals the artifact's existing `content_digest`. It never reads a mutable
working-tree path as correction proof.

### Correcting an immutable claim

A registered artifact's claim is corrected only by a **new** artifact that
names the corrected artifact exactly — by artifact ID, and registered with
`supersedes` pointing at it — never by editing the sealed document. A
prose-only erratum is discoverable only forward: a reader resolving the
superseded artifact finds nothing pointing at the correction unless the
`supersedes` edge carries it.

### Artifact document names

Every pipeline artifact is written as **`{subject-slug}-{artifact_id}.md`**, and
`{subject-slug}` is at most three hyphenated words naming *what the document is
about*. Derive it from the subject, never from the source document's filename.

Composing a name out of the source's name is the defect this rule exists to
prevent: each generation of planning, implementing or verifying off a previous
output embeds the whole previous name, so a chained artifact carries all of its
ancestors. Measured here — planning off a verification report of a guide
produced a 131-character name containing `impl-guide` twice and two artifact
IDs; the same case under this rule is 50 characters.

Three consequences, each of which was got wrong at least once:

- **The artifact ID is the authority; the slug is a label.** The ID already
  carries date and identity, and the source is stated exactly in the document's
  own Lineage block — by artifact ID and digest, rather than approximately and
  by filename. The slug's only job is to make two documents in one directory
  tellable apart at a glance.
- **Never resolve a document by its name.** A path is a locator at most
  (`## Authority and storage`, [`lineage-v4.md`](lineage-v4.md)), so a skill
  that needs a specific report resolves
  it through the artifact ID and `document_ref` the graph holds — never by a
  filename pattern and never by a glob. This is why the rule can change without
  breaking any flow.
- **Documents already on disk keep the names they have.** They are registered at
  their existing paths, and renaming a registered artifact breaks the
  `document_ref` binding.

`impl-guide`, `start-impl` and `impl-verify` all follow this one rule. It is
stated here rather than in each of them because it was fixed in one skill and
left standing in the other two, where the instruction then went both stale and
unfollowed: `start-impl`'s own naming line would have produced a 115-character
report name, and the run that wrote that line quietly wrote a 52-character one
instead.

### Artifact finalization order

A flow that produces a document — a guide, an implementation report, a
verification report — appends several events, and their order is fixed:

```text
lint complete → finalize the bytes → commit the document source revision → verify document_ref_set and bytes at that commit → publish the same-invocation sidecar run + artifact binding + pipeline_settlement → append dependent lifecycle events only where the flow requires them → lint
```

The source commit is not a cosmetic convenience. `artifact_registered` must bind
the exact final bytes at a portable `document_ref`, while the flow's semantic
`ref_set` may describe the code state from which those bytes were produced.
Finalizing the text after the source commit, or registering it from a dirty
worktree, would leave no revision another checkout can prove.

The document-finalization writer therefore creates one immutable sidecar
transaction containing the run, artifact registration, and
`pipeline_settlement` for that source commit. The settlement accepts only the
one direct, non-merge child of its prepared base, so an unrelated empty or
allow-listed commit cannot be smuggled into the producer's source move. It
prevents the writer's own committed document from becoming a false external
stale movement; it is not `manual_hotfix`, not a second attempt, and not
evidence of repair.
Anything that names the artifact, such as an implementation integration or
findings admission, follows the binding on the frontier it leaves. Verification
uses its dedicated `finalize-pipeline-verification-batch`: post-cutover it puts
the report run, artifact, observations, closure, and settlement in that one
transaction. Atomic ingress and complete-legacy verification writers retain
their own all-in-one semantics, but still bind final bytes to a committed
`document_ref_set` after cutover.

The sequence is the contract, not the command spelling. The storage and
document-finalization interfaces own their flags and transaction mechanics; a
flow must not reconstruct them with generic appends, local paths, or direct
Git-ref writes.

**The closing `lint` runs after the bytes are bound, so nothing it surfaces can
enter the artifact that surfaced it.** `## Findings` is the only part of a
document a later `ingest-findings` reads, and the digest is fixed before that
step runs. A producing skill therefore names a collection deadline that is
earlier than this order's last step, and the two texts are not in conflict —
they govern different things. Stated in one direction so neither can be read
alone:

- **The closing `lint` stays where the order puts it.** It confirms the append
  that has just happened. Run earlier, against events that do not yet exist, it
  would confirm nothing.
- **A finding it surfaces belongs to the next artifact this loop produces that
  has a `## Findings` table** — the verification report, the next round's
  implementation report, or, where the loop would otherwise close first, a
  scoped review commissioned to observe it. It gets there the same way any
  finding travels: as a row in the receiving artifact's own findings table with
  the run and frontier that observed it, never as prose.
- **It is read-only, so a flow that can run it earlier should.** A flow whose
  intended frontier already exists may lint against that frontier **before** its
  document's bytes are finalized — and then its result does reach the
  `## Findings` table of the artifact being written. `start-impl` is that flow.

The deadline governs what a run observed **while executing**; this order governs
what the graph **confirms after the append**. The second is not a source of
findings about the document it confirms.

**This does not apply to `ingest-review`, `ingest-proposal`,
`ingest-merged-review` or `impl-verify-batch`.** Those are atomic — one call
takes the finalized bytes and materializes the run, the artifact, and every
observation, projection or closure together, so their caller has no order to get
right and nothing to append by hand around them. Do not change
either ingress to match the sequence above.
