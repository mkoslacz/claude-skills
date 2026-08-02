# Lineage V4 — ingress: turning a finalized document into cases

On-demand companion to [`lineage-v4.md`](lineage-v4.md). Read it when you are
**admitting** something: a root review, a narrower source, a registered
document's findings rows, or an explicit merge. The operating contract owns
routing, vocabulary, the event envelope and the per-flow table; this file owns
what happens between "the bytes are finalized" and "the graph holds cases".

Nothing here grants authority the operating contract withholds. In particular:
ingress opens cases and closes none, and only the dedicated `impl-verify`
verification writer may close one.

## Storage and document bindings

Resolve storage before any ingress or replay. After cutover, the Git-ref
sidecar is authoritative and `.review-lineage/v4/events/` is read-only legacy
input. A clean clone or another checkout first fetches/imports the explicit
transaction namespace from its declared remote, validates the cutover marker
and imported immutable bytes, then runs `lint`:

```text
python3 references/lineage-v4.py sidecar-fetch --root . --remote <declared-remote>
python3 references/lineage-v4.py sidecar-status --root .
python3 references/lineage-v4.py lint --root .
```

The producing checkout publishes immutable transaction refs through the
approved sidecar transport — `sidecar-push` on the producing host, `sidecar-fetch`
on the consuming one; no caller copies events, writes refs, or substitutes
a normal branch fetch. Missing marker, partial import, unreadable transaction,
or competing store selection is unavailable. Before cutover, only the complete
readable legacy source may be replayed.

Every post-cutover document has two different bindings. Its semantic `ref_set`
or `source_ref_set` is the code context the report observed; its
`document_ref_set` is the committed revision that contains the final bytes named
by `document_ref`. They can be identical but are never interchangeable. The
document-finalization writer verifies the bytes at `document_ref_set`; it does
not infer a document revision from a semantic ref set, a worktree, or `HEAD`.
It prepares its owned intent with `prepare-pipeline-settlement` before the
source commit and publishes run, artifact, and settlement together only through
`finalize-pipeline-artifact`; no standalone settlement command exists.

## Root-review ingress

After the final review bytes exist on a clean checkout, run the shared receipt
instead of constructing individual root events:

```text
python3 references/lineage-v4.py ingest-review --root . --request review-ingress.json --artifact-file docs/audits/report.md
```

The request carries the project/repository identity, the `component`, immutable
run/artifact IDs, a portable `document_ref`, the expected graph frontier, and
stable local producer keys plus normalized fingerprints. The checkout derives
the semantic `source_ref_set`; a caller does not supply one. A normal request
must state `project_id`, `project_key`, `repo_id`, `repo_key`, `component`,
`review_run_id`, `artifact_id`, `document_ref`, `expected_graph_heads`,
`findings`, and `source_available` — including `source_available: true` when
the source is available. `bootstrap` is additionally required only for a
`GENESIS` root and `recorded_at` remains optional. Post-cutover receipt handling
separately binds the final bytes at `document_ref_set`; it must not collapse that
document revision into the semantic source ref set. The required-presence
boundary is pinned here and in the review recipe for the contract test:

<!-- lineage-cli-required-keys: ingest-review = expected_graph_heads findings source_available -->

`findings: []` is a valid explicit clean-review result. Omitting `findings`,
`expected_graph_heads`, or `source_available` is an unavailable request
(`MISSING_REF:<key>`) that appends nothing; no entry point invents a frontier.

The handler derives the checkout's Git ref set itself; there is no caller-stated
source ref set to compare. A dirty or unavailable checkout is refused by that
host derivation before a review can be recorded (`GIT_TREE_DIRTY:...` is
`stale`; other typed Git-head failures keep their own declared status). The
receipt returns the final artifact/run/semantic ref set, document ref set,
heads, created/related cases, mappings, and any
blocked ambiguity. `new`, `exact`, `related`, and `regression` are distinct
matching outcomes; ambiguity never silently deduplicates. A report with no
verifiable source identity remains useful to a human but is `SOURCE_UNAVAILABLE`,
appends nothing, and cannot plan implementation.

At `GENESIS` this same call initializes the ledger — the one legal genesis — and
appends the review ingest in one atomic batch. Nothing prepares the graph for it
first (`### Never prepare the graph for a review` in [`lineage-v4.md`](lineage-v4.md)).

`ingest-proposal` is the same mechanism for the operator's own dictated
artifact; its list is carried under `items` (see below).

## Partial start from what the invocation has

Every pipeline entry point can start the graph from the material it was already
given. The chain below is walked downward only until something real is found —
stop at the first step that exists on disk.

| Invoked with | What it already has | Partial start |
|---|---|---|
| `impl-guide <report>` | the report — a review, verification, implementation or delta report | Ingest it, plan on the cases it opens. |
| `start-impl <guide>` | a guide, whose metadata names its source report | Resolve that report. If it exists: ingest it, register the guide, then open the attempt. |
| `impl-verify <guide>` | a guide, and the current tree | Same walk as `start-impl`. Verification still needs an attempt — if none exists, say so rather than inventing one. |
| a review or `redo-code-review` | the tree, and for a redo its prior report | A review is its own root. A redo with no graph ingests the prior review report; failing that, its own delta report. |
| `session-wrap-up` | whatever this session finalized | Ingest the newest finalized report it produced. With none, admit the session note as `session_note`: it opens no case, and registers the identity and exact tree so the next skill has a base. |
| any of them, nothing admissible anywhere | only a guide, or nothing | Run a review **scoped to the area that guide touches**. Its ingest is the root. |

Four rules keep this from becoming a hole in the contract:

1. **The report is the author; the pipeline skill is only the trigger.** A
   pipeline skill performing an ingest may not write findings, invent an
   observation, or close anything. It admits an artifact somebody else
   finalized.
2. **Project with the producing skill's documented rule.** Producer keys and
   fingerprints come from that report type's own ingress section — never from a
   scheme improvised at admission time, or two runs of the same report would
   open two different cases.
3. **The artifact must be finalized and unmodified.** Ingest hashes the bytes; a
   report edited to make it admissible is a different artifact and must be
   registered as one.
4. **A guide is never case authority.** A guide with no report beneath it gets
   the scoped review — its cards are not observations, and minting cases from it
   would reconstruct lineage from an artifact nobody observed against code.

**"Report" here is not restricted to a review.** A verification report, an
implementation report, a delta review, or a session note is admissible through
the partial-bootstrap ingress, which fixes each one's producer scheme so rule 2
is satisfied rather than improvised, and marks the root so every later
invocation carries the recommendation to run a full review. Walk the last row —
a new review — only when **nothing** admissible exists. The scoped review in
that row is a real review with a narrowed area list, not a lighter kind of
evidence: narrow the *scope*, never the projection or the finalized-bytes
requirement.

## Partial-bootstrap ingress

Every graph-touching skill can start the graph from the material it already
holds, not only a review. Without this, the most common real state — a
repository whose only code-observing artifact is a verification or
implementation report — had no cheap admission, and the operating contract's own
warning came true: a skill that answers a missing base with "run a full review
first" gets routed around.

A partial bootstrap is an ordinary root in every mechanical respect: the same
atomic `ingest-review` receipt, the same verified checkout, the same finalized
bytes, the same case operations. What separates it is a **marker on the root**
and the warning that marker produces.

| Source kind | Produced by | Opens cases from | Producer |
|---|---|---|---|
| `verification_report` | `impl-verify` | its findings table | `impl-verify` |
| `implementation_report` | `start-impl` | its `## Findings` table | `start-impl` |
| `delta_review` | `redo-code-review` | its delta findings table | that review's own producer |
| `session_note` | `session-wrap-up` | nothing — it has no findings table | `session-wrap-up` |
| `proposal` | `impl-guide` (`## OPERATOR PROPOSAL — when the operator states the work instead of naming a report` in [`../impl-guide/SKILL.md`](../impl-guide/SKILL.md)) | its `items` list | `impl-guide-proposal` |

One vocabulary difference is load-bearing and this is where it is missed: a
proposal's list is carried under `items`, not `findings`, and may not be empty —
a proposal with no item is the operator's list having gone missing, not a
result. Every other ingress here uses `findings`, which is exactly why the wrong
key is the natural guess.

**`proposal` belongs to this table for the mechanism, not for the reason.** The
four rows above it observed *some* code and less than a full review would, so
their warning reads "this root sees only part of the tree." A proposal observed
**none** — it is the operator's own intent, finalized and hashed, never a
reading of the tree. It is admitted under the same marker and the same
`ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE:<source_kind>` warning shape rather than
a second warning code, because the `source_kind` value alone already makes the
two readable apart, and a second code would cost a linter branch for a
distinction the value already carries.

A review report — including a scoped one — is **not** in this table. Narrowing a
review's area list is a scope statement, not a lesser kind of evidence, so it
produces an ordinary full root with no marker and no warning. A guide is not in
it either: a plan states intent nobody observed against code.
`ROOT_BOOTSTRAP_SOURCE_KINDS` in `lineage/model.py` is the closed enumeration;
an unlisted kind is `UNKNOWN_ROOT_BOOTSTRAP_SOURCE_KIND` and appends nothing.

### Producer keys and fingerprints

Fixed here so they are never improvised at admission time — two ingests of the
same artifact must open the same case:

- **Producer key:** `<artifact_id>:finding-<n>`, where `n` is the row number in
  that document's findings table. A row number is stable only inside one
  immutable artifact, so the key is scoped by that artifact's ID — never by file
  name, date, or guide revision.
- **Normalized finding** passed to `review_case_fingerprint`: the object
  `{"type", "severity", "location", "problem"}` read from that row, each value
  trimmed and lowercased. The row number, the recommendation wording, and every
  measured number stay out of it. A case must survive a re-measurement that
  changes the number without changing the defect.
- **Admissible rows: the findings table only.** A dashboard, completion score,
  per-card verdict, or recommendation paragraph is not an observation. A card
  verdict is a statement about a plan, and minting a case from one would
  reconstruct lineage from an artifact nobody observed against code.
- **Carrying a finding forward means writing it as a row in the receiving
  artifact's own findings table**, under the columns pinned above. Nothing else
  carries it. A `Next step` paragraph, a recommendation, a bullet list or an
  appendix is prose this ingress never reads, so the finding reaches no case and
  the artifact that could have admitted it is already immutable. `PROC-1…15`
  were lost exactly there — carried in a verification report's closing
  paragraph, then permanently unadmissible once the head moved past that
  report's ref set.
- **Paraphrasing is not carrying.** The fingerprint covers the producer plus
  those four values, so a reworded location or problem opens a *new* case beside
  the one it meant to continue. Two producers are two cases by the same
  arithmetic: a defect first observed by `extended-code-review` and re-observed
  in an `impl-verify` report cannot fingerprint-match, so the carried row names
  the original in `related_case_ids` and admits as `related`. A row whose
  fingerprint already exists may not also declare a relation
  (`EXACT_MATCH_CANNOT_DECLARE_RELATED_CASE`) — it is that case, not a neighbour
  of it.
- **A source with no findings table opens no case.** That is legal and useful —
  it registers the project, repository, run, artifact and the exact tree
  examined — but it grants no planning authority, so `impl-guide` still has
  nothing to plan on until a real observation arrives.

### The marker and its warning

The ingress request carries `bootstrap: {"source_kind": …, "reason": …}`. Both
fields are required: the warning is read by a person deciding whether to
commission the review it recommends, and "partial" alone does not tell them what
was missing.

- It may be declared **only at `GENESIS`** (`BOOTSTRAP_FLAG_REQUIRES_GENESIS`).
  It describes how a graph started; a later re-review restating the root's
  provenance would make the warning worthless.
- It is never cleared. A full review performed later does not retroactively make
  the root a full one; it adds its own observations on top.
- `lint` then returns `ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE:<source_kind>` as a
  **warning, not an error**. Nothing is blocked: `complete` stays `complete`.
- **Every skill surfaces it to the operator in one line**, together with the
  recommendation to run a full review. It reaches them because all of them
  already run the shared linter — no skill implements its own check.

**State the cost where it is paid.** A partial source observes what its own run
touched, so long-standing debt nobody ever wrote into a findings table gets
**no case** from it. That debt needs a review — a re-review on the now-existing
graph, not a second root. Say this in the same line as the warning rather than
leaving the operator to discover the gap when a card has nowhere to attach.

### The same authority applies away from `GENESIS`

Case-opening belongs to the artifact that observed the code, not to the moment
the graph started, so a report registered on an existing graph admits its
findings through `ingest-findings` — one atomic `findings_observed` event naming
an artifact the graph already holds, with the identical producer scheme and the
same dedup, `match` verdict and related-case rules. `CASE_OPENING_ARTIFACT_TYPES`
in `lineage/schema.py`, re-exported from `lineage/model.py`, is the closed set —
**named here and deliberately not re-listed.** An earlier revision of this
sentence spelled out three members while the code held four, which is the same
code-versus-prose drift the derivation rule fixes everywhere else; read the
symbol, not a copy of it. The criterion behind the set is what does not drift: a
type belongs to it when an artifact of that type observed code. A `guide` is
refused by name (`ARTIFACT_TYPE_CANNOT_OPEN_CASES:guide`) — the boundary this
never erases is that a plan states intent nobody observed against code.
`merged_review` is refused too: it is presentation over observations whose cases
already exist.

A registered report admits its findings while the head chain carries its ref set
forward into `current_refs`, not only while the two are equal — the same
`expected_head_set → result_ref_set` traversal `impl-verify` uses, so `revert`,
`rollback` and `override` stop it and the ref is refused
`STALE_CODE_HEAD:artifact.ref_set`. Equality alone would have made this command
work at exactly one frontier while every pipeline step moves the head, which is
the opposite of what it is for. A carried-forward observation is refused
additionally when its case is already `verified_resolved`: there the head moved
*because* the defect was fixed, so a report written before the fix must not
reopen it. That one condition is the whole difference between "the head moved
for unrelated reasons, and this claim still holds" and "the head moved because
this claim stopped being true".

This is **recorded carry-forward only**. The reader follows an existing,
validated integration edge; it never creates one because the checkout happens
to be newer. An external difference first needs read-only proof and explicit
operator confirmation for an attemptless `manual_hotfix`; a producer's own
document commit is represented only by that producer's bounded
`pipeline_settlement`. `observed` auto-carry is forbidden in both cases.

**Planning uses the same window, and did not always.** A guide's
`source_ref_set` passes the same carry-forward test, so a report whose findings
this ingress admits can also be named as `/impl-guide`'s source. While that gate
demanded strict equality, admission and planning disagreed about what "current"
means and the graph would open cases from a report that no guide could ever name
— cases with no route to work. Only `source_ref_set` relaxes: it records where
an immutable artifact was written, which never stops being true.
`expected_head_set`, `verified_ref_set` and `audited_ref_set` stay strict,
because each asserts something about the head a caller is acting on *now*, where
a carried-forward answer is a wrong answer rather than an old document.
The separate `document_ref_set` stays a document-byte binding: it may locate an
older report revision but does not make a stale semantic source current.

For the same reason `/impl-guide` accepts an `implementation_report` as a
planning source. Every artifact type that may open a case must be plannable, or
the graph admits findings it can never act on; `merged_review` and `legacy` are
plannable without opening cases, so the containment runs one way and is asserted
that way rather than as equality.

The same rule governs a standalone `observation_recorded`, and deliberately so.
`_apply_observation` is one gate reached by three routes — `findings_observed`,
`review_ingested`, and the standalone event — and the claim it checks is
identical on all three: *this defect is present in code that still exists*. A
per-route flag would put two copies of one rule in the tree again.

Only the **marker** stays `GENESIS`-only, because it describes how a graph
started. Admission is idempotent: an observation is identified by
`(artifact_id, producer_key)`, so re-admitting a report appends nothing and
returns `FINDINGS_ALREADY_ADMITTED`, while a report that gained rows admits
exactly the new ones. The caller states the `artifact_digest` it believes it is
admitting; a superseded value is `stale` and opens nothing.

### Reading the rows out of the registered document

`ingest-findings` could always open cases from a report; until `--artifact-file`
existed it could not **read** one. Every producer key, every fingerprint and
every title had to be transcribed into the request by hand — and a fingerprint
is a sha256 over a canonical object, which no skill composes reliably by looking
at a table. So the command existed, the authority existed, and admission was a
step a person had to remember. It was not remembered: five findings written into
two registered verification reports on 2026-07-28 sat on the graph in no form
until they were admitted by hand a day later.

`ingest-findings --artifact-file <the registered document>` closes that. The
request then carries `producer` and **no** `findings` key, and the command reads
the rows itself through the one parser `lint`'s unadmitted-findings detector
already uses, so a row the detector reports and a row this admits are the same
row by construction rather than by two implementations agreeing. Stating both
`findings` and `--artifact-file` is refused: two answers to one question, and
picking either silently is how a transcription drifts from its document.

The two request forms are deliberately disjoint:

- Without `--artifact-file`, state `project_id`, `project_key`, `artifact_id`,
  `artifact_digest`, `run_id`, `expected_graph_heads`, and `findings`.
  `findings: []` is an explicit idempotent admission answer; omitting the key is
  `MISSING_REF:findings`, not that answer.
- With `--artifact-file`, state the same identity and frontier fields plus
  `producer`, and omit `findings`. The command derives rows from the final
  registered bytes; a simultaneous list is
  `FINDINGS_LIST_CONFLICTS_WITH_ARTIFACT_FILE:findings`.

`recorded_at` is optional in either form. The explicit-list required-presence
boundary is pinned for the same documentation contract test as the other
ingresses:

<!-- lineage-cli-required-keys: ingest-findings = findings -->

**This is what earns `findings_observed` its place among the dedicated
writers.** The file's digest is compared to the `artifact_digest` the request
states, so a request naming the right revision while the rows come out of an
edited file is `FINDINGS_ARTIFACT_FILE_DIGEST_MISMATCH` and appends nothing.
That is a fact about bytes outside the event log, which projection cannot see.

Four consequences:

- **The producing skill admits its own artifact's findings**, as the step after
  `register-artifact` in `### Artifact finalization order`
  ([`lineage-v4-artifacts.md`](lineage-v4-artifacts.md)). `impl-verify` and
  `start-impl` carry it in their `Allowed append` column for exactly that
  artifact. This opens a case; it closes none, and it is not a verification.
- **The artifact type gate is the detector's set**,
  `FINDINGS_TABLE_ARTIFACT_TYPES` in `lineage/linter.py`, imported and not
  restated, so the two cannot drift. A `guide` and a `proposal` are each refused
  by name. The `proposal` half is load-bearing: it *is* in
  `CASE_OPENING_ARTIFACT_TYPES`, so nothing further down would stop it, and its
  items carry producer keys of a different shape.
- **A case title is the row's `problem` cell whole.** Every title composed by
  hand was cut to ~110 characters, which is why `project-cases` needs
  `TITLE_TRUNCATED` at all and why such a case can be matched to a described
  subject only by opening its artifact. Nothing caps a title.
- **Derivation cannot declare a relation.** A document has no way to say which
  case a row continues, so every derived row admits as an independent
  observation. A run carrying a finding forward from another producer composes
  that `findings` list explicitly — the route this one sits beside, not one it
  replaces.

**The rejected route, and why.** The alternative was to admit the rows inside
`register-artifact`, so nothing would ever have to run a second command at all.
It is refused. A dedicated writer exists to run exactly *one* check the graph
cannot run for itself, and `register-artifact`'s is "these bytes are this digest,
at an admitted revision"; folding admission in would put a second
provenance-establishing event type behind that one command and make
`_apply_artifact` — which asserts nothing about cases today — a case-opening
handler for every artifact type there is, `guide`, `merged_review`,
`session_note` and `legacy` included. Registration is also the one step no flow
can skip, so admission would become unavoidable exactly where it is sometimes
wrong: `merge-reviews` registers a document over observations whose cases
already exist. The refusal is recorded beside `run_ingest_findings` in
`lineage/cli.py` as well, because that is where the next person meets the code
that invites it.

**Boundary — what a partial bootstrap never does.** It opens cases and closes
none. It is not `verification_recorded`; that event needs an attempt, has its
own dedicated writer, and remains the only route to `verified_resolved` or
`verified_delivered`. Every case starts `open`, including one whose defect the
same report describes as already fixed in the working tree — the fix has no
attempt, so the graph has no record of receiving it.

### The authority `## Required preflight and postflight` widened

**The findings admission in the `start-impl` and `impl-verify` rows is the one
authority that table widened, and the boundary it lands on is stated rather than
assumed.** Those two skills may now open a case, which on an existing graph only
`impl-guide` could do. It is safe because the authority was
never the skill's in the first place: `## Partial-bootstrap ingress` puts
case-opening with **the artifact that observed the code**, and both
`verification_report` and `implementation_report` have been in
`CASE_OPENING_ARTIFACT_TYPES` since that ingress existed. The type system already
said those documents may open cases; only that table withheld the append, so the
finding waited for whoever remembered. Three limits keep the widening narrow:

- **Only its own artifact**, at the digest just registered, and only after
  registration — never another run's document.
- **Opening is not closing.** A newly opened case has no attempt, and
  `verification_recorded` resolves only cases an attempt covers, so neither skill
  can open a case and then close it. That is what `impl-verify`'s forbidden
  transition is actually about, and it is untouched: the row still forbids
  inferring merge, deploy or live state, and still routes closure through
  `impl-verify-batch`.
- **Nothing new is trusted.** The rows come from bytes already digest-bound by
  `register-artifact`, read by the same parser `lint` uses. A skill that could
  write a findings table could always get a case opened from it; what changes is
  who runs the command, and when.

### Later admission: producer reproduction, expiry, and one source artifact

An operator may find registered findings that were not admitted when their
artifact was finalized. Admission still reads the artifact's immutable bytes; it
does not grant a later skill permission to compose a row, choose a producer, or
combine sources for convenience. Three constraints make that safe.

**Resolve a producer literally, then halt.** `review_case_fingerprint` digests
the producer together with the normalized finding, so a plausible but wrong
literal opens a different case. An admitting flow uses this four-rung ladder:

1. the relevant contract table's explicit producer;
2. the finalized document's own `**Producer:**` metadata line;
3. a reproduction of `review_case_fingerprint(candidate, normalized_row)`
   against a fingerprint already registered on that graph; then
4. halt — never a default, filename-derived value, producer key, or guess.

`findings_from_registered_document` is the implementation seam: with
`--artifact-file`, it parses the registered bytes and gives that normalized row
and supplied literal to `review_case_fingerprint`. The caller carries `producer`
and no explicit `findings` list; the conflicting dual reading is refused as
`FINDINGS_LIST_CONFLICTS_WITH_ARTIFACT_FILE:findings`.

The ladder's third rung is record-required. This repository reproduced the
literal `extended-code-review` for row 1 of the registered
`artifact_pipeline_review_20260727` document as follows:

```text
python3 -c 'from pathlib import Path; from lineage.findings_table import parse_findings_table; from lineage.ingress import review_case_fingerprint; table = parse_findings_table(Path("docs/audits/pipeline-review-20260727.md").read_text(encoding="utf-8")); print(review_case_fingerprint("extended-code-review", table.rows[0].normalized))'
sha256:1b7245d3e5722623ca9f1fe1d18493c4b22b67e450e2159f55c218ab6b72160a
```

That output equals the fingerprint in the artifact's registered
`review_ingested` receipt. It establishes this literal for that comparison; it
does not make every artifact of the same type use it. Where an artifact has no
admitted row, reproduce the candidate against a parsed row and registered
fingerprint from the nearest same-type artifact on the same graph; where none
exists, halt and report the unresolved producer.

**Expiry is a graph fact, not a report-date judgement.**
`ref_set_is_current_or_carried_forward` in `lineage.schema` is the one gate used
by findings ingress. It follows only the recorded carry-forward head moves from
an artifact's ref set to the current ref set. The first `revert`, `rollback`, or
`override` on that route ends the window permanently; an attempt to admit then
returns `STALE_CODE_HEAD:artifact.ref_set`. Do not retry the same rows against a
newer document or manually carry their wording across that boundary.

**A guide has one source artifact, except for the explicit merged-review
projection.** Every selected case is checked against an observation whose
artifact ID and ref set equal the guide's exact source. A mixed ordinary source
set is refused with `MISSING_REF:source_observation:{case_id}`. Group admitted
rows by their one source artifact and write one guide per group; only the
separately defined `merged_review` route may return its explicit raw source set
and projection.

## Explicit review merge ingress

`review_merged` is deliberately separate from `review_ingested`. A merged report
is a presentation layer, so reusing review ingress would incorrectly create
fresh observations or cases. First supply an explicit receipt for every chosen
source artifact (artifact ID/digest, review run ID, exact semantic ref set, and
document ref set), then map
every source observation exactly once into one or more presentation rows:

```text
python3 references/lineage-v4.py ingest-merged-review --root . \
  --request merge-request.json --artifact-file docs/audits/merged-review.md
```

The merge request must state `project_id`, `project_key`, `merge_run_id`,
`artifact_id`, `document_ref`, `source_ref_set`, `source_artifacts`,
`presentation_rows`, `expected_graph_heads`, and `source_available` — including
`source_available: true` when applicable. `recorded_at` is optional. Both lists
must be present: explicit `source_artifacts: []` is refused because a merge needs
at least two sources, while explicit `presentation_rows: []` is valid only when
those sources have no observations to present. Omitting either list or
`source_available` is `MISSING_REF:<key>` and appends nothing.

<!-- lineage-cli-required-keys: ingest-merged-review = presentation_rows source_artifacts source_available -->

The source list is canonicalized but never selected by filename, date, version,
branch, search result, or `latest`. All source receipts must have the same
project, current ref set, and one exact graph frontier. At least two sources are
required. An unavailable external-only review, missing receipt, wrong hash,
stale ref, incomplete graph, or parallel frontier appends nothing. A row may
contain several case IDs, but that is presentation grouping only: no
`case_related`, closure, or state transition follows from it.

Every source receipt also names `source_file`, the local path holding that
source report's finalized bytes. Merge re-reads and re-digests those bytes
immediately before ingest, because a digest recorded at ingest time is a claim
about bytes that may since have changed. A source report edited after
registration blocks the merge; a source file absent from this checkout is
`unavailable` and has no opt-out. The path is an invocation input exactly as it
is for `register-artifact`, and is never persisted in the graph.

For a guide based on `merged_review`, the full source set is the merged artifact
plus every raw review artifact, in order. The planning run's
`input_artifact_ids`, guide `based_on`, and guide `source_artifact_ids` must be
exactly that same set. Every planned case must appear in a merge projection and
in its underlying source observation. A presentation row with several cases
becomes several explicit guide obligations; it does not authorize a synthetic
case or a silent case relation.

## Active-planning set

`active-planning-set` is the separate, read-only answer to a different question:
how does a reviewer route **every currently active case** after one specific
full or delta code-review ingress? It is an opt-in companion of
`extended-code-review` or `redo-code-review`, not a replacement for either
skill's source-only report flow or its `## Open on the graph` display.

Run it only after that review's ingress receipt and postflight lint are
`complete`. Its JSON request has exactly these top-level facts:

```json
{
  "schema": "lineage-active-planning-set/v1",
  "producer": "extended-code-review | redo-code-review",
  "review": {"artifact_id": "art_...", "content_digest": "sha256:...", "run_id": "run_...", "artifact_type": "review", "document_ref": "repo:...", "ref_set": [], "ingress_event_id": "evt_...", "ingress_event_digest": "sha256:..."},
  "graph_heads": ["evt_..."],
  "current_ref_set": [{"repo_id": "repo_...", "component": "...", "head": "...", "tree": "...", "content_digest": "sha256:..."}],
  "rows": [{"case_id": "case_...", "source_observation_id": "obs_...", "target": {}, "disposition": "...", "receipt": {}}]
}
```

The producer literal is a declared entry point, not a new artifact type: both
skills register ordinary `review` artifacts. `review` must name the exact
completed `review_ingested` or `findings_observed` receipt and digest that bound
its artifact/run/ref; the graph does not cryptographically store a skill name.
The helper re-resolves that receipt, every case's chosen source observation →
artifact/run/ref, current case state, attempts and registered guides from the
graph; optional rendered copies of those facts must match exactly. The supplied
graph heads and current ref set must also still equal the resolved frontier. A
companion from a moved graph or code tree is `stale`, never carried forward by
prose.

`rows` is an exact canonical-ID census of cases whose outcome is not in
`INACTIVE_OUTCOMES`: no omission, duplicate, inactive extra row, unknown ID or
unmeasured target is permitted. Each target names one of `local`, `foreign` or
`external` and its measurement (`current`, `stale`, `unavailable` or
`external`). A local `current` or `stale` target supplies a
`measurement_ref_set`: it must include the named component, and `current` must
equal the graph's current component ref while `stale` must differ. A local
`unavailable` target has no fabricated measurement. A foreign target is only
`unavailable` here — its current tree is measured by the required target review,
not asserted from this checkout. Each row has exactly one disposition and its
mandatory receipt:

| Disposition | Target | Required receipt | Meaning |
|---|---|---|---|
| `new_local_guide` | current local source-root target | `guide_subject` | A new, source-bound guide may be planned. It cannot retry an implemented attempt. |
| `existing_guide` | current local source-root target | `guide_artifact_id` | That registered guide already names this case. |
| `verification_handoff` | current local source-root target | `attempt_id`, `missing_evidence` | An implemented or environmental attempt needs `/impl-verify` or named proof. |
| `scoped_target_review` | foreign target, or a stale/unavailable repository target | `review_scope`, `prerequisite` | A fresh target review is required. |
| `owner_carry` | external target | `owner`, `required_evidence`, `return_trigger` | An owner-controlled boundary stays visible without claiming a repository repair. |

Write a successful result as the detached companion
`docs/audits/active-planning-set-{review_artifact_id}.json`. It is neither a
registered artifact nor a guide source, attempt, verification record, lifecycle
writer, or case-closing evidence. The command appends no event and may run
beside a live ledger. `/impl-guide --active-backlog` revalidates the exact
companion before it makes a source-bound guide partition; it may not use the
companion itself as a source artifact or merge unrelated observation/ref groups
into one guide.

## Matching a described subject to a case

Every `project-cases` consumer arrives holding a case ID and asks what happened
to it. One arrives from the other end — a subject described in prose, no ID,
asking whether the graph already has a case for it. That is the check behind the
*Not graph cases* list, whose whole claim is that no case matches, and it is
answered against `title`.

`title` is the only subject text the graph stores. No event type carries a
`problem` or a `location` field, so an observation records where it was made —
artifact, run, ref set — and never what it was about. Nothing else can be
compared, so the check is stated against `title` or it cannot be run at all.

**The comparison is of wording, and the answer is reported as such.** A
fingerprint would settle it exactly, but a fingerprint is a digest of a finding
row, and a subject filed as unobserved has no finding row anywhere — that
absence is what makes it unobserved. Exactness is unavailable at this end of the
question, and claiming it would be false precision.

So the honest form of the check is: run the full-graph `project-cases --root .`,
read every `title`, and for each subject report **matched** with the case ID, or
**no title describes this subject** with the number of titles compared. The
count is what makes the negative checkable — a re-derivation naming no
denominator is indistinguishable from one that skipped.

**The bounded census cannot stand in here.** `--summary` drops `title`, which is
the only text there is to compare, so running it and concluding "no case exists"
is a negative derived from a document that never held the evidence. This is the
one consumer that keeps the full-graph read; every other one it replaced was
counting.

A title an ingesting skill cut short reports `TITLE_TRUNCATED` in that case's
`absent` list. Such a case is **inconclusive, never a miss**: the wording that
would have matched may be in the part that was dropped. Report it by ID
alongside the answer, and settle it by opening that case's
`earliest_observation` artifact. Concluding "no case exists" over an unread
`TITLE_TRUNCATED` case is the false negative this marker exists to prevent, and
it fails in the one direction that costs — planning work the graph already
tracks.
