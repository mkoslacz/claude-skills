# The review lineage graph — an immutable case graph (on-disk format version V4)

This is the single source of truth for the anti-loop contract used by every
graph-touching skill.

Its purpose is to stop a pipeline from treating a renamed report, a fresh
worktree, or a passing local test as proof that an earlier logical problem is
gone. It is deliberately a **repo-local, append-only graph**, not a report
chain, semantic-search result, or mutable registry.

## Section index

Read only the section named below — an agent told to check one rule does not
need to load the other twenty-seven first.

- **What "V4" versions** — is "V4" the toolkit version, a report version, or
  something else, and what does it not version?
- **Authority and storage** — where does the graph live on disk, and how is a
  concurrent write serialized?
  - **Bootstrap, snapshots, and finalized bytes** — how does the first review
    turn into a graph, and what makes a snapshot canonical?
  - **Incompatible pre-hardening V4 ledgers** — an old ledger is digest-valid
    but written to a schema the current contract rejects; what is the one
    allowed route off it?
- **Routing preflight** — given the graph and code state right now, is this
  invocation standing on the base its flow needs, and if not, what is the one
  action that creates it?
  - **Partial start from what the invocation has** — which already-finalized
    artifact can seed the graph instead of commissioning a new review?
  - **Out-of-pipeline code movement** — the graph's recorded head is behind the
    working tree; did the code actually move, or is the request just stale?
  - **Never prepare the graph for a review** — why can't a skill snapshot or
    initialize the graph ahead of a review it is not itself running?
  - **Prerequisite chains** — which missing link, nearest first, has to be
    produced before the invoked skill can run?
  - **Graphless mode — a declined route, not a parallel track** — when is
    working without a graph legitimate, and what does choosing it cost?
  - **The one state that cannot be routed** — when is proceeding with no base at
    all the correct answer?
  - **Who runs this** — which skills invoke this procedure by name, and which
    are deliberately left outside it?
- **Graph vocabulary** — for each event type, what does it assert, and what is
  its cardinality rule?
  - **A case does not have to come from an audit** — can a capability the code
    does not have yet open a case, with no repair to observe?
- **Immutable references** — what exact IDs and ref-set fields does a continued
  flow have to supply to prove which code it means?
  - **Root-review ingress** — what single command turns a finalized review plus
    a verified snapshot into the graph's root?
  - **Partial-bootstrap ingress** — can a verification, implementation, or
    session-note report start the graph in place of a review, and what warning
    follows?
  - **Explicit review merge ingress** — how do several finalized reviews become
    one presentation-only merged report without minting new cases?
- **Event envelope** — what does one event look like on disk, and what is the
  full CLI command surface?
  - **Which events the generic writer may emit** — which event types need their
    own dedicated writer instead of the generic `append`, and what check
    justifies each one?
- **Independent state axes** — which separate words track attempt work,
  integration, evidence, release, and case outcome, and why must none of them
  collapse into a generic "done"?
- **Case-scoped attempts, integration proof, and partial verification** — what
  must an attempt, its progress updates, and its integration each record, and
  how are its hypothesis, strategy, and evidence digests computed?
- **Required preflight and postflight** — for each flow, what does its resolver
  call require, what may it append, and what transition is forbidden?
  - **Artifact document names** — what filename does a generated pipeline
    document get, and why is the artifact ID the authority rather than the name?
  - **Artifact finalization order** — in what fixed order must a
    document-producing flow append its run, register its bytes, and append the
    events that depend on them?
- **CAS, worktrees, and manual changes** — two worktrees advanced the graph to
  different heads; how does reconciliation resolve that, and what may it never
  manufacture?
- **Legacy, split, merge, and duplicate** — how does one case from before this
  graph existed get admitted, and how do cases split, merge, or turn out to be
  duplicates?
- **V3 vault receipt boundary (brain-memory session contract)** — what, if
  anything, may a session write to the Obsidian vault, and what must it never
  copy in?

## What "V4" versions

The mechanism this document specifies is the **review lineage graph** (short
forms: *the lineage graph*, *the graph*). Prose calls it that — including its
authority and any flow it governs. `V4` is a version number on it, not another
name for it.

`V4` versions this continuity contract and its on-disk event format
(`.review-lineage/v4/`). It versions nothing else in this repository.

- It is not the toolkit version. That is the semver in `version.txt`, released
  through `CHANGELOG.md`; a toolkit release never renumbers this contract.
- It is not a report version. A rerun's `v{N}` filename suffix is a locator,
  never identity: `## Graph vocabulary` keeps a case stable across report
  numbers and locations, and there is deliberately no report-level lineage root.
- There was **no lineage V1, V2 or V3** in this repository. The `4` names an
  internal design generation, not a migration ladder, so there is nothing to
  migrate from.
- The only sub-generation is the dated `v4-pre-hardening-2026-07` profile, an
  earlier writer shape of this same contract. It is handled by archive and
  fresh root under `### Incompatible pre-hardening V4 ledgers`, never patched
  in place.
- Where this document says `V3` it means the brain-memory session-note contract
  (`session_contract: 3`, declared in the vault's `AI/Sessions/__manifest.md`
  outside this repository), never a predecessor of V4. Both places that use it,
  the vault pointer rule and `## V3 vault receipt boundary (brain-memory
  session contract)`, say so.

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

#### The manifest is persisted, not scratch

**Write it to `.review-lineage/pending/<run_id>.snapshot.json` and leave it
there.** A `ref_set` on the graph records the digest of a tree, never the tree:
which paths, which exclusion set and which component that digest covered exist
nowhere else. A head whose manifest was never written therefore cannot be
re-derived by anyone, including the run that recorded it — the digest stops
being evidence and becomes a number. The run that produced the head names the
file, so the manifest sits beside its own run rather than in a shared pile.

`.review-lineage` is a `DEFAULT_EXCLUSIONS` member, so writing the manifest
inside it cannot move the head the manifest describes.

**Which flows this binds, derived rather than listed:** every command that takes
a manifest already reads one off disk. `snapshot --output` writes that file, and
`ingest-review`, `ingest-proposal`, `legacy-bootstrap-preflight`,
`bootstrap-legacy-ledger` and `legacy-detached-verify-preflight` all take
`--snapshot <that same path>`. None of them builds a manifest of its own, so
there is nothing extra to persist anywhere: the rule is that `--output` is the
canonical path rather than a temporary one, and that the file is not deleted
afterwards.

Two limits, so the rule is not read as more than it is:

- **A manifest for a head no event ever recorded is clutter, not evidence.**
  Delete it when the flow that took it ends without an append; a stray manifest
  invites a later reader to treat an abandoned digest as a recorded one.
- **The rule is forward-looking only.** A run whose manifest was never written
  cannot acquire one. Reconstructing a plausible manifest for an old head is
  forbidden — a manifest that was not the input to that digest is a fabricated
  provenance record, and the back-catalogue is not recoverable by trying
  candidate exclusion sets until one matches.

#### The exclusion set is recorded once per repository, not chosen per run

Which paths a project treats as generated output or machine-local state is a
property of that project. It is **not** a decision for whichever skill happens
to take the snapshot, and a skill that decides it per run makes two heads of one
unchanged tree disagree with nothing on the graph saying why. The set is
recorded in `.review-lineage/snapshot-exclusions.json` and `create_snapshot`
unions it in by itself:

```text
effective exclusions = DEFAULT_EXCLUSIONS ∪ what the repository recorded ∪ what this call adds
```

Three additive layers, and no layer can narrow another. `DEFAULT_EXCLUSIONS` is
mandatory for every project and has no override at all. Each recorded entry
carries a `path` **and** a `reason`, and the reader refuses an entry without
one: the argument for an exclusion belongs where the next person meets the
exclusion, not in the guide that added it.

- **A repository that has recorded nothing gets `DEFAULT_EXCLUSIONS` and nothing
  else.** That is the entire fallback — not the last set someone passed, and not
  whatever the caller supplies. The file is absent in most projects and in every
  project registered before it existed; absence is the normal case, not an error.
- **A component that needs more still passes `--exclude`, additively.** The
  recorded set is repository-wide and is not per component, because it names
  generated output and machine-local state — properties of the working tree, not
  of a component's scope. A component needing an extra path adds it at the call
  and the recorded set still applies underneath.
- **The set is not a route to admit `.review-lineage`.** It goes through
  `_normalise_exclusions` like everything else, and that function has no
  include side by design.

**Recording a set cannot change a ref set already on the graph.** A manifest
records the complete effective set it was built with, and `verify_snapshot`
rebuilds it with *that* list — it suppresses both today's recorded convention
and today's defaults for this exact reason — so an old head is still re-derived
from its own inputs. A new default applies only to fresh snapshots;
`verify_snapshot` rebuilds an existing manifest from the complete exclusion list
stored in that manifest. This permits a global host-metadata exclusion such as
`.DS_Store` without silently changing what a historical manifest means.

`.claude/settings.local.json` is the first entry this repository recorded, and
it shows what the mechanism is for. It sits inside the audited tree, is
machine-local, and the agent harness rewrites it whenever a permission changes —
so without the exclusion, granting a permission mid-run moves the recorded code
head and the run's own snapshot stops describing the tree it reviewed. It was
one of exactly three entries separating one implementation run's tree from
committed `HEAD`. `.claude/settings.json` is committed project state, is
reviewable, and stays in scope; `.claude/worktrees` is already a default and is
not repeated.

There is exactly one legal genesis — `Graph._require_project`
(`lineage/model.py`) raises `PROJECT_REGISTERED_FIRST` on any first
event other than `project_registered` — and the normal project never invokes it
directly. The root-review ingest performs it, calling `init_ledger` itself when
the current heads are `GENESIS` (`lineage/ingress.py:304-313`). The standalone
`init` command is for the fresh-root cutover and the recovery paths only: no
skill runs it, and running it before a root review makes the graph stale for
that review (`## Routing preflight`).

`init` writes a checked two-event bootstrap batch through a durable recovery
journal. `ingest-review` on a graphless root writes a three-event batch — the
genesis and its review receipt — through the same journal, so `recover-init`
may find either shape. If an interruption leaves that journal, `load`, `lint`,
and append fail closed with an unavailable result; run only
`python3 references/lineage-v4.py recover-init --root .` and inspect its
result. Do not delete a journal, synthesize a second genesis, or manually edit
event files.

### Incompatible pre-hardening V4 ledgers

An old ledger in on-disk format version V4 can be structurally intact yet
invalid under a later contract (for example, a historical
`integration_recorded` without the now-required integration run, receipt
artifact, and receipt digest). A descendant event cannot make that malformed
ancestor true. Do **not** edit old event files,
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
   `archive-only`, never a graph event. The fresh active graph contains only
   the current project/repository initialization events and imports no old run,
   artifact, case, attempt, proof, verification, release, or
   `verified_resolved` state.
5. Start again from a real current root review:
   `snapshot -> ingest-review -> impl-guide -> start-impl -> impl-verify`.
   The archived guide and attempt cannot continue or receive a verification on
   the graph. If a cutover journal remains after interruption, all normal graph
   operations fail closed; run only `recover-legacy-bootstrap` and
   inspect/verify its result.

#### Detached historical implementation assessment

There is one intentionally non-authoritative exception for an **explicitly
selected** archived guide: an operator may ask whether its cards match current
code and tests. This is a report-only assessment, not a continuation. It never
imports historical cases/attempts, repairs an old integration, creates a graph
run/artifact/observation, sets `verified_resolved`, or turns its report into
input for `impl-guide` or `start-impl`.

First create and verify a current snapshot, then use the read-only command:

```text
python3 references/lineage-v4.py legacy-detached-verify-preflight --root . --snapshot current-snapshot.json --guide-file docs/impl-guides/exact-old-guide.md [--archive-id legacy_v4_<inventory-digest-prefix>]
```

The snapshot must use the active fresh root's exact repository/component scope
and only the canonical exclusion set — `canonical_exclusions` in
`lineage/snapshot.py` is the source of truth, and it is `DEFAULT_EXCLUSIONS`
unioned with whatever this repository recorded; a hand-picked component or an
extra `--exclude` on top is rejected. Read the set from that function rather
than from a list written here: a list written here is a copy that stops being
true the moment the tuple or the recorded file changes. An entry without a
separator is a directory *name* and is excluded at any depth; one with a
separator names a single location.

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
review is still required before the normal graph flow resumes.

Finalize a report or guide before registration. `register-artifact` computes
the raw-byte digest of a local finalized file and rejects a mismatch, and binds
the document locator: its repository key must be a registered `repo_key` and its
revision the `head` of one of the artifact's own admitted refs; later
`verify-artifact` detects mutation on one named path, and every `lint` detects
it across the whole ledger. A digest embedded in its own document is
not an artifact proof.

`lint` re-reads every registered artifact whose `document_ref` resolves under
`--root` and compares its bytes to the bound digest, reporting
`ARTIFACT_BYTES_MUTATED:<ids>` as a **warning, not an error** — `complete` stays
`complete`, because the graph is internally consistent and it is the local file
that moved away from its digest. A document that is absent, moved or archived is
neither an error nor a warning: it is counted `unavailable`, so an ordinary
checkout without `docs/` is never fatal. Every result carries a
`document_integrity` census — `verified`, `mutated`, `unavailable`,
`other_repository` — summing to the number of registered artifacts, so a clean
check is told apart from one that resolved nothing. A root whose graph registers
more than one repository resolves nothing: the graph records which repositories
exist, never which one the ledger's own directory is a checkout of. The check
costs one read per artifact — measured at 2.2 ms over 62 artifacts, 0.1% of a
lint — and has no opt-out.

On the same walk, `lint` compares each registered case-opening artifact's
`## Findings` table against the producer keys already admitted against it,
reporting `ARTIFACT_FINDINGS_UNADMITTED:<ids>` as a **warning, not an
error** — an unadmitted finding is a fact about work in progress, not a
defect in the ledger, so `complete` stays `complete`. Every result carries
an `unadmitted_findings` census — `all_rows_admitted`, `rows_unadmitted`,
`no_findings_table`, `columns_unreadable`, `not_case_opening`,
`unavailable`, `other_repository` — summing to the number of registered
artifacts, and `unadmitted_findings_rows`, each carrying the artifact ID,
its `document_ref` and the row number so the row can be opened without
searching. A `proposal` is not scanned: its list is carried under `items`
under a different producer scheme. The scan adds 5.2 ms over 38 scanned
documents against a 148 ms graph load — 3.5% of a lint.

`project-cases` is the graph's only read path for per-case history. It returns,
per case, the case `title`, the current `outcome`, `attempt_count` and the
`attempts` list with each attempt's `hypothesis_id`, `hypothesis_digest`,
`root_cause_digest` and `evidence_state`; `earliest_observation` (artifact, run
and ref set of the review that first recorded the case); and
`last_ingress_match`, the most recent ingress verdict. It appends nothing and
takes no writer lock, so it is safe against a live ledger. Restrict it with
`--case-id` (repeatable); an unknown ID answers `unavailable` rather than being
silently absent from a longer list. Like `lint`, a divergent frontier answers
`ambiguous` and returns no case rows — after a split the materialized state
belongs to one branch only. Asking the reverse question — does a case already
exist for this described subject — is `#### Matching a described subject to a
case` below.

The default is the complete canonical JSON on stdout and remains byte-compatible
for callers that do not opt in. Where that projection is too large to carry in
a bounded transport, pass `--compact-output /absolute/path/project-cases.json`.
The CLI resolves and rejects a target inside `--root` before it writes any
evidence. The target must be an absolute, new path: an existing file or symlink
is an `ALREADY_EXISTS` refusal, never followed or replaced. It then atomically
publishes the same full canonical projection outside the checkout. Its stdout is
instead the bounded
`lineage-project-cases-compact-receipt/v1`: status, selection counts, and the
external file's path, raw-byte `content_digest`, and `byte_count`; it never
copies case rows, graph heads, warnings, or reasons. Read those facts from the
external file only after comparing its bytes to that receipt. This external
transport never appends a graph event or takes the writer lock.

After the root-exclusion preflight, the publisher canonicalizes only a
system-owned first-level filesystem alias such as macOS `/tmp`, then opens every
remaining parent component with a no-follow directory descriptor. It creates a
missing external parent only through that retained descriptor. The temporary
file, final hard link, cleanup, and directory `fsync` are all relative to the
same final parent descriptor; the absolute path is receipt text, never a second
write route. An existing non-system parent symlink, a changed parent entry, a
directory target, or a final-name collision is refused without following or
replacing it. This makes a parent swap fail closed rather than redirecting a
read-only graph command into the checkout.

`root_cause_digest` is the projection's historical strategy-slot name. For an
all-capability attempt its value is the accepted `approach_digest`, not an
invented root cause; the projection keeps that output key so historical
consumers and stored attempts remain compatible. New capability
`attempt_started` payloads still use the honest wire name, `approach_digest`.

Absence is stated, never omitted: a case with no attempts reports
`attempt_count: 0` with an empty list, and `absent` carries
`NO_ATTEMPT_RECORDED`, `NO_OBSERVATION_RECORDED` or `NO_INGRESS_MATCH_RECORDED`
for each value the graph does not hold, and `TITLE_TRUNCATED` where it holds
only the head of one. A consumer prints an empty cell with that reason. Because
a review ingest is atomic, a non-`complete` ingress appended nothing, so a
missing verdict is never `new`. Filling any of these values from a previous
report instead is the banned carry-forward.

#### The bounded census

`--summary` answers the one question that never wanted the rows: how many cases
exist, how they came out, and which are still active. It returns `schema`,
`status`, `graph_heads`, `case_count`, `outcome_counts`, `active_case_count`,
`active_case_counts` and `active_cases` — every case whose outcome is **not** in
the graph's inactive set, grouped by `outcome/work_state/evidence_state` and
listed by ID. Active is that set complement, not `outcome == "open"`: a
`regressed` case is live work, and a census that dropped it would silently
truncate the list it is read for.

It carries no titles, attempts, observations or ingress verdicts, and names
every per-case field it drops in `omitted_case_fields`. Its `schema`,
`lineage-project-cases-summary/v1`, is what tells a consumer it is holding a
census rather than a projection with the rows left out. Measured on this
toolkit's own ledger on 2026-07-31: 4,629 bytes against the full projection's
479,563 for the same 248 cases.

The census is derived from the same projection, so it cannot disagree with it,
and every refusal arrives unchanged — a divergent frontier is `ambiguous` with
no counts attached, a missing ledger `unavailable`. `--summary` refuses
`--case-id` (`PROJECT_CASES_SUMMARY_REJECTS_CASE_ID`) and `--compact-output`
(`PROJECT_CASES_SUMMARY_REJECTS_COMPACT_OUTPUT`): the census is whole-graph by
definition and already bounded, so either combination would hand back a document
that reads like something it is not.

Use the census wherever counts and active IDs are the whole answer — a Known
Issues re-derivation is the case it was built for. Use the full projection
whenever titles or per-case history *are* the answer, and never substitute the
census for the subject match below.

#### Active-planning set

`active-planning-set` is the separate, read-only answer to a different
question: how does a reviewer route **every currently active case** after one
specific full or delta code-review ingress? It is an opt-in companion of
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

The Obsidian vault receives only a brain-memory session-contract V3
receipt/pointer after durable work. It never gets an event mirror, mutable
registry, or copied report body. This contract does not change MCP corpora,
`extraPaths`, SSH, or permissions.

#### Matching a described subject to a case

Every `project-cases` consumer named above arrives holding a case ID and asks
what happened to it. One arrives from the other end — a subject described in
prose, no ID, asking whether the graph already has a case for it. That is the
check behind the *Not graph cases* list, whose whole claim is that no case
matches, and it is answered against `title`.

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

## Routing preflight

Read-only, and run before the flow's own preflight in
`## Required preflight and postflight`. It answers one question: **is this
invocation standing on the base its flow requires, and if not, what is the one
action that creates it?**

### Terminal continuation is not lineage authority

A completed top-level skill may render and locally persist the advisory handoff
defined by [`terminal-continuation.md`](terminal-continuation.md), but that
renderer and writer append no graph event, run no resolver, and close no case.
For a stale or advanced graph, first collect this section's read-only evidence:
exact graph heads, verified snapshot, and expected/current full ref sets. The
terminal handoff may then ask for explicit recovery confirmation or name
reconciliation/fresh-source refusal. It never treats rendering, a memory record,
or a user-visible question as consent to append a movement or retarget a source.

**The default on a missing base is to bootstrap from the entry point and build
up, out of what the invocation already has.** Whatever the operator invoked is
where the route starts, not a reason to proceed without a base: walk this
skill's prerequisite chain to the highest missing link, produce that one thing,
and return to the original request — now on a real base.

**Admission is not analysis, and this ordering is the whole point.** The graph
needs a verified snapshot, a finalized artifact, and that artifact's findings
projected to fingerprints. It does not need a freshly commissioned audit. A
report already sitting in `docs/audits/` satisfies every one of those, so
**ingest what exists before commissioning anything new.** A skill that answers
a missing base with "run a full review first" has turned a cheap admission into
an expensive one and will simply be routed around.

| Detected state | Correct action |
|---|---|
| No graph (`GENESIS`), the invoked skill **is** a root review | Proceed. Its ingest initializes the graph atomically. |
| No graph or no matching case, and a **finalized report exists** for this scope — review, verification, implementation, delta, or a session note | Ingest that report (`### Partial start from what the invocation has`, `### Partial-bootstrap ingress`). It is the same atomic ingest a review performs, so it also initializes the graph, marking the root when the source is narrower than a review. Then continue the original request. |
| No graph or no matching case, and **no report exists** | Run a review **scoped to what this invocation touches**, not a full audit, and let its ingest be the root. Then continue. |
| Graph and cases exist | Continue into the flow's own preflight. |
| Graph and cases exist, but the flow's preflight returns `STALE_CODE_HEAD` on a ref-set field and the graph has exactly one head | The code moved outside the pipeline. An ingress carries the head itself and needs nothing; every other flow records the movement (`### Out-of-pipeline code movement`), then continues on the new frontier. |
| Incompatible pre-hardening ledger | Archive → fresh root (`### Incompatible pre-hardening V4 ledgers`). |
| Nothing to review yet — empty greenfield repo | The one irreducible exception (`### The one state that cannot be routed`). |

Three states resemble a row above without being it:

- A graph plus pre-graph reports and guides in `docs/`: where the graph already
  carries a case for the request, the graph is authority and those files are
  history — routing never substitutes them for it. That is a rule about
  *authority*, not about *admission*: an un-ingested report is not a source you
  may plan from, and is exactly the material the partial start below admits so
  that it becomes one.
- A monorepo where one component has a graph and another does not: the
  request's `repo_id` / `component` pair decides which base is missing, never
  the repository root.
- A review skill invoked where there is nothing worth reviewing yet: answer
  "nothing to do yet". A ceremonial audit is not a base.

### Partial start from what the invocation has

Every pipeline entry point can start the graph from the material it was already
given. The chain below is walked downward only until something real is found —
stop at the first step that exists on disk.

| Invoked with | What it already has | Partial start |
|---|---|---|
| `impl-guide <report>` | the report — a review, verification, implementation or delta report | Snapshot, ingest it, plan on the cases it opens. |
| `start-impl <guide>` | a guide, whose metadata names its source report | Resolve that report. If it exists: snapshot, ingest it, register the guide, then open the attempt. |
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
3. **The artifact must be finalized and unmodified.** Ingest hashes the bytes;
   a report edited to make it admissible is a different artifact and must be
   registered as one.
4. **A guide is never case authority.** A guide with no report beneath it gets
   the scoped review — its cards are not observations, and minting cases from
   it would reconstruct lineage from an artifact nobody observed against code
   (`### Bootstrap, snapshots, and finalized bytes`).

**"Report" here is not restricted to a review.** A verification report, an
implementation report, a delta review, or a session note is admissible through
`### Partial-bootstrap ingress`, which fixes each one's producer scheme so rule 2
is satisfied rather than improvised, and marks the root so every later
invocation carries the recommendation to run a full review. That is the cheap
admission this table means: a repository whose only code-observing artifact is a
verify report already has a base, and commissioning an audit to re-derive
findings that were measured by execution is exactly the expensive route this
preflight exists to prevent. Walk the last row — a new review — only when
**nothing** admissible exists.

The scoped review in the last row is a real review with a narrowed area list,
not a lighter kind of evidence. Narrow the *scope*; never narrow the snapshot,
the projection, or the finalized-bytes requirement.

### Out-of-pipeline code movement

`current_refs` is the last code head the graph actually recorded, and only four
events move it, one handler each in `lineage/projection_handlers.py`:
`repository_registered` (`_apply_repository`), `repository_component_registered`
(`_apply_repository_component`), `integration_recorded` (`_apply_integration`),
and `reconciliation_recorded` (`_apply_reconciliation`). A review **pins** the head it audited;
it never advances it. So any work done outside `start-impl` — a hand edit, a
guide executed directly, a hotfix, a branch merged in — leaves the graph's head
behind the working tree.

Every flow then fails closed, because they all require
`ref_set_matches_current`: `redo-code-review` and re-review ingress on their ref
set, `attempt_started` in `_apply_attempt_started`, and `observation_recorded`
in `_apply_observation`. That
looks like a deadlock — review needs a current head, advancing the head needs an
integration, an integration needs an attempt, and an attempt needs the head that
is already gone. **It is not a deadlock, and the state is ordinary.** The graph
is correctly refusing to describe code it has no record of receiving. What is
missing is the record, not the permission.

Distinguish it from the three states that share its error, because the remedy
differs:

- **Exactly one graph head, and a verified snapshot of the working tree differs
  from `current_refs`** → out-of-pipeline movement. Record it, below.
- **The caller's stated ref set differs from `current_refs`, but a verified
  snapshot of the tree equals it** → nothing moved; the *request* is stale,
  typically because it was written before an earlier movement or integration.
  Correct the request and append nothing. The resolver returns both
  `expected_ref_set` and `actual_ref_set` on every `STALE_CODE_HEAD` precisely
  so this is answerable without guessing: compare a fresh snapshot against
  `actual_ref_set` before concluding the code moved. Skipping that check
  appends an identity movement — `expected_head_set` equal to `result_ref_set`
  — which the model accepts and the ledger then keeps forever, recording that
  code moved when it did not.
- **More than one graph head** → competing worktrees. That is reconciliation
  (`## CAS, worktrees, and manual changes`), not movement, and this route does
  not apply.
- **`stale` for any other reason** — a wrong `expected_graph_heads`, a
  superseded artifact, an identity mismatch — stays BLOCKED. Only
  `STALE_CODE_HEAD` on a ref-set field qualifies.

**First: an ingress does not need this procedure at all.** `ingest-review` and
`ingest-proposal` rebuild a canonical snapshot and compare it to the tree, so
when they find the head behind that tree they carry it in their own atomic
event, recorded as a `observed` head move, and return the warning
`CODE_HEAD_CARRIED_BY_OBSERVATION`. One event instead of four, and no separate
record to forget.

That is not a shortcut around the evidence rule — it is more evidence, not less.
A movement record's entire warrant is a reason string somebody typed; a verified
snapshot is a file-by-file comparison against the tree. Three conditions keep it
narrow: exactly one graph head (more is reconciliation), the caller's stated
`expected_head_set` equal to `current_refs` (so a request written before an
earlier move is refused rather than silently retargeted), and the new head equal
to the snapshot this ingress actually verified (so no other revision can be
named). An identity move is refused outright.

The procedure below therefore applies to the flows that have no verified
snapshot of their own to offer — and to any skill that needs the head moved
without ingesting anything.

The procedure, run by whichever skill is already executing this routing
preflight:

1. Take a canonical snapshot of the current tree in the active root's exact
   repository/component scope and `verify-snapshot` it.
2. Record the `integration` run with `append`, then register an
   `integration_receipt` artifact from real finalized bytes with
   `register-artifact`, both at the snapshot's ref set.
3. Append `integration_recorded` with `record-integration`, passing that same
   receipt file — the writer re-reads its raw bytes immediately before the head
   moves, which is the one check the graph cannot run for itself. Use
   `operation: manual_hotfix`, `expected_head_set` equal to the graph's current
   refs, `result_ref_set` equal to the verified snapshot refs, an empty
   `attempt_ids`, and a `reason` naming what moved the code.
4. Leave `case_ids` empty. A movement record claims no repair, so it names no
   case: the model accepts an empty `case_ids` exactly when `attempt_ids` is
   empty (`_apply_integration` in `lineage/projection_handlers.py`). Where the movement did touch files a case
   covers, naming it is optional and still asserts nothing about that case. The
   event records that code arrived. Only `impl-verify` may resolve one.
5. `lint`, then re-run the flow's own preflight on the new frontier. Continue
   only on `complete`.

This costs an append to an append-only ledger, so it falls under **confirm only
what costs something**: propose it in one line, take one yes, then proceed. It
is an admission step in exactly the sense the partial start is — it makes the
graph able to describe reality, and grants no new authority.

It must never stand in for work. It claims no implementation, closes no case,
and is not an attempt. Where the movement *was* somebody's hand-made repair, the
honest record is still this event plus a real attempt and verification
afterwards — never an attempt backdated to a head the graph never held.

### Never prepare the graph for a review

A skill may **admit** an artifact; it never **prepares** the graph for a review
somebody else will run. Concretely: no skill runs standalone `init`, and none
snapshots or appends ahead of a review it is not itself performing.

The partial start above is not an exception to this. There the skill performs
the entire atomic ingest itself — the one legal genesis — rather than laying
ground for a later one. The snapshot a review captures inside its own ingress
(`### Root-review ingress`) is part of that review in the same way. What is
banned is the half-step: moving the graph, then handing it to a review that
expected to find it untouched.

This is counter-intuitive and is the rule an eager agent breaks by default, so
it is stated with its evidence. A root review initializes the graph itself, in
the same operation as its ingest: `lineage/ingress.py:304-313` — when the
current heads are `GENESIS`, `ingest_review` calls `init_ledger` and then
appends the review ingest. `init` moves the graph off `GENESIS`, so the review
that expected an empty graph no longer matches what it finds: admission falls
through to the identity and frontier checks and returns `stale` with
`STALE_GRAPH_HEAD` (`lineage/ingress.py:221-222`), or `PROJECT_MISMATCH`
(`:215-220`) when the pre-registered identity differs. Pre-initializing
therefore breaks the exact review it was meant to prepare for.

The gate at `lineage/ingress.py:188-190` is the mirror case, not this one: it
returns `ROOT_REVIEW_EXPECTS_EXISTING_GRAPH` when a caller expected an existing
graph and found `GENESIS`. Treat neither check as a safety net. A review that
recomputes `expected_graph_heads` from whatever it happens to find will ingest
onto a graph it did not create and raise nothing at all — the rule above is the
protection, and these error codes are only what it looks like once it is
already broken.

`init` belongs to the fresh-root cutover and the recovery paths
(`bootstrap-legacy-ledger`, `recover-init`, `recover-legacy-bootstrap`) and
nowhere else.

### Prerequisite chains

Bootstrapping is mechanical, not improvised. Each skill walks its own chain to
the highest missing link:

| Invoked skill | Chain, nearest prerequisite first |
|---|---|
| `impl-verify` | an attempt ← `start-impl` ← a guide ← `impl-guide` ← cases ← **an ingested report** ← a verified snapshot |
| `start-impl` | a guide ← `impl-guide` ← cases ← **an ingested report** ← a verified snapshot |
| `impl-guide` | cases ← **an ingested report** ← a verified snapshot |
| `merge-reviews` | >=2 finalized review receipts ← the reviews that produce them ← a root review ← a verified snapshot |
| `redo-code-review` | the prior review artifact ← a root review ← a verified snapshot |
| a root review — `extended-code-review`, `product-review`, `ux-review`, `conversion-review` | a verified snapshot |

The chains end at a snapshot to show where authority comes from, not to hand an
agent a step to run: an ingest captures and verifies its own snapshot. Walk the
chain only to the **highest link that is actually missing** — when a finalized
report already exists, the missing link is its ingest, not a new review, and
the walk stops there.

Name the **specific command**: which report or review, with which arguments,
against which repository and component. "Run a review first" is a category, not
a route.

**Confirm only what costs something.** Ingesting a report the operator already
has is part of doing what they asked — do it and say so in one line, do not
open a decision about it. Commissioning a **new** review is a real cost they
did not ask for: propose it with a one-line reason and wait for a single yes
covering the whole bootstrap. Never turn a chain into a questionnaire. Where a
prerequisite deserves its own session, the route is a handoff naming the exact
command.

### Graphless mode — a declined route, not a parallel track

Graphless work is defined so the state has an answer, never so it has an
attraction. It is reachable only after the bootstrap route has been shown to
the operator and declined, and the skill states its cost in one line where it
is entered: **no cases, no closure, not an input to planning.**

| Skill | Its graphless destination |
|---|---|
| `impl-guide` | a graphless root plan; its flow preflight governs continuations only |
| `start-impl` | a graphless root run (`start-impl/SKILL.md`, `### Graphless root run`) |
| `impl-verify` | none — it stays BLOCKED (see below) |

`impl-verify` deliberately has no graphless destination: it is the only closure
gate, so a run with no attempt to verify has nothing to gate. The detached
read-only assessment (`#### Detached historical implementation assessment`) is
a different state, not that destination — it requires a completed archive →
fresh root and a byte-verified archive, and answers
`LEGACY_GUIDE_NOT_IN_VERIFIED_ARCHIVE` in an ordinary graphless repository.

No skill drifts into this mode. Arriving there is always a recorded choice.

### The one state that cannot be routed

A greenfield repository with nothing to review yet has no chain that reaches a
root: no review can observe code that does not exist. Say so, point at
`/kickstart`, and proceed. This is the only state where proceeding without a
base is the normal answer rather than a declined route.

### Who runs this

**The criterion comes first, so neither list below has to be remembered.** A
skill is **graph-touching** when it invokes this routing preflight by name *and*
appends or admits at least one graph event of its own — an ingress, a run, an
artifact, an attempt, an integration, a verification. A skill is **outside**
when it writes no artifact the graph holds, however much else it produces:
reading the graph, citing a document the graph already holds, or writing a
pointer receipt somewhere else does not put a skill on the inside.

Eleven skills touch the graph, and each invokes this procedure by name rather
than restating it: `impl-guide`, `start-impl`, `impl-verify`,
`extended-code-review`, `product-review`, `ux-review`, `conversion-review`,
`redo-code-review`, `merge-reviews`, `session-wrap-up`, and `open-threads`.

`session-wrap-up` is the narrowest of them and is here for one reason: it is
often the last skill to run in a repository that never got a base, and a session
whose durable output is a finalized report should not end by leaving that report
un-admitted. It admits, it never plans, and it opens a case only when the
document it admits has a findings table (`### Partial-bootstrap ingress`).

Outside it by design: `latest-changes-review` writes no artifact and is not a
node; `legal-review` and `vault-review` emit no graph events today;
`design-prototype` builds a design artifact, records no event and opens no
case; `kickstart`, `learn-project`, and `brain-memory` are neither
review nor pipeline nodes — `brain-memory` handles only the vault pointer
receipt (`## V3 vault receipt boundary (brain-memory session contract)`).

**The two lists partition the skills: every directory holding a `SKILL.md` sits
on exactly one side, and neither list may quietly shrink to the skills whoever
edited last remembered.** The enumerations stay, because naming a skill and its
reason is worth more to a reader than re-deriving the criterion each time — but
prose cannot notice a skill that is on neither list, so a test carries that
half. `tests/test_lineage_v4_routing_contract.py` derives the skill set from the
filesystem and fails when the union of the two lists is not equal to it, or
their intersection is not empty. A skill added tomorrow fails there until
someone places it.

**Operator guarantee:** An unmanaged or outdated repository is onboarded by
whichever skill is invoked; a skill that does not do so says why where it is
invoked.

## Graph vocabulary

| Node / edge | Meaning | Cardinality rule |
|---|---|---|
| `artifact_registered` | An immutable review, proposal, guide, implementation report, integration receipt, verification report, release receipt, or legacy document revision. | Every rerun/revision gets a new `artifact_id` and content digest; use `based_on` / `supersedes`, never overwrite. |
| `run_recorded` | One immutable execution: review, proposal, planning, implementation, verification, integration, or release. | A run has exact input artifacts and an immutable `ref_set`; output artifacts may link back with `run_id`. |
| `review_ingested` | Atomic receipt that materializes a source run, finalized artifact, case mapping, and observations. Carries both source kinds: a `review`/`review` pair for an audit, a `proposal`/`proposal` pair for what the operator asked for. | It is the only common producer ingress; an ambiguous matcher or unavailable source appends nothing. The two kinds are paired in `lineage/ingress.py` `INGRESS_SOURCE_KINDS`, so dictated bytes can never be registered under a review run. |
| `review_merged` | Atomic, presentation-only receipt for explicit finalized review artifacts. | It materializes a merge run/artifact and row-to-source-observation projections; it never changes cases, observations, attempts, integrations, or verification state. |
| `case_opened` | A stable logical finding/problem, independent of report number or location. | A case can have many observations and attempts. |
| `observation_recorded` | The occurrence (or non-occurrence) of one case in one artifact/run at an exact code revision. | One artifact/run may observe many cases; one case may appear in many artifacts/runs. |
| `attempt_started` | One repair strategy, hypothesis plus root cause or approach, and exact code head for one or more cases. | One attempt may address many cases; never synthesize one attempt per card when the strategy is shared. |
| `case_related` | `split`, `merged_into`, or `duplicate_of` relationship between cases. | Preserve the old case and reason; never delete or retitle it into its successor. |
| `integration_recorded` / `reconciliation_recorded` | A change to code lineage or a deliberate merge of competing heads. | `merge`, `cherry_pick`, `rebase`, `manual_hotfix`, `revert`, `rollback`, and `override` are named events. |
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
describes also has to be *developed*. Requiring a review before a feature can be
planned taxes the cheapest and most common thing anyone does with a codebase:
decide what it should do next.

The requirement that does **not** relax is the one every case has always had. A
case traces to immutable bytes, bound to an exact tree, under a stated frontier.
A proposal meets it the same way a report does — `/impl-guide` writes down what
the operator said, and `ingest-proposal` hashes those finalized bytes against a
verified snapshot before opening anything. Dictating an artifact is not a way
around that rule; it is the rule being satisfied by a different author. Without
it there is nothing for `/impl-verify` to check the delivered thing against, and
the case does not outlive the conversation that produced it.

Two consequences follow, and both are deliberate:

- **`guide` is still not a case-opening type, and `planning` is still not an
  observing run type.** A proposal is authored *before* a plan and is a separate
  artifact from it. A guide minting cases from its own cards would still be a
  plan serving as its own evidence — the one substitution this contract cannot
  afford, and the reason the boundary is drawn at authorship rather than at
  audit.
- **A proposal case has no root cause and is not "resolved".** This is enforced,
  not advisory. Every case carries a `kind` — `defect` or `capability` — taken
  from the artifact type that opened it, and it decides two things. A successful
  verification closes a defect as `verified_resolved` and a capability as
  **`verified_delivered`**, because a delivered feature filed as a repaired
  fault makes the ledger unreadable: nobody can tell what was fixed from what
  was built. An all-capability attempt names `approach_digest`, rather than
  `root_cause_digest` — same strategy slot, same job (it is what
  `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` compares), honest name. An all-defect
  attempt names `root_cause_digest`. Guides keep the kinds in separate attempt
  groups so one header never claims a root cause for a capability or an approach
  for a defect. Supplying `root_cause_digest` for an all-capability scope is
  refused (`CAPABILITY_ATTEMPT_HAS_NO_ROOT_CAUSE`), as is supplying
  `approach_digest` for an all-defect scope
  (`DEFECT_ATTEMPT_REQUIRES_ROOT_CAUSE`). The model stores an accepted
  capability approach in the existing `root_cause_digest` projection slot; it
  does not rewrite historical events or projections to make the honest input
  name true. A case written before `kind` existed replays as `defect`, so no
  history changes meaning.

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

Syntax is not enough either. At ingress the locator is *bound* to the ref set
being admitted: its repository key must be the registered `repo_key` of a
repository in that set, and its revision must equal the `head` of one of that
repository's admitted refs. Otherwise an artifact could be recorded at a
revision it does not live at. The locator grammar carries no component, so in a
monorepo whose ref set has several entries the binding fixes the repository and
the revision but not which component the document belongs to. Binding is a
write-time admission check only — an event is immutable, so locators already in
the ledger are never re-derived or retro-validated.

### Root-review ingress

After the final review bytes and a verified source snapshot exist, run the
shared receipt instead of constructing individual root events:

```text
python3 references/lineage-v4.py ingest-review --root . --snapshot snapshot.json --request review-ingress.json --artifact-file docs/audits/report.md
```

The request carries the project/repository identity, immutable run/artifact
IDs, a portable `document_ref`, the expected graph frontier, and stable local
producer keys plus normalized fingerprints. That frontier has no default at any
entry point — a caller who states nothing receives
`MISSING_REF:expected_graph_heads` and nothing is written. The receipt returns the final
artifact/run/ref set, heads, created/related cases, mappings, and any blocked
ambiguity. `new`, `exact`, `related`, and `regression` are distinct matching
outcomes; ambiguity never silently deduplicates. A report with no trustworthy
snapshot or verified external build identity remains useful to a human but is
`SOURCE_UNAVAILABLE`, appends nothing, and cannot plan implementation.

### Partial-bootstrap ingress

Every graph-touching skill can start the graph from the material it already
holds, not only a review. Without this, the most common real state — a
repository whose only code-observing artifact is a verification or
implementation report — had no cheap admission, and the contract's own warning
came true: a skill that answers a missing base with "run a full review first"
gets routed around.

One vocabulary difference is load-bearing and this section is where it is
missed: a proposal's list is carried under `items`, not `findings`, and may not
be empty — a proposal with no item is the operator's list having gone missing,
not a result. Every other ingress here uses `findings`, which is exactly why the
wrong key is the natural guess.

A partial bootstrap is an ordinary root in every mechanical respect: the same
atomic `ingest-review` receipt, the same verified snapshot, the same finalized
bytes, the same case operations. What separates it is a **marker on the root**
and the warning that marker produces (below).

| Source kind | Produced by | Opens cases from | Producer |
|---|---|---|---|
| `verification_report` | `impl-verify` | its findings table | `impl-verify` |
| `implementation_report` | `start-impl` | its `## Findings` table | `start-impl` |
| `delta_review` | `redo-code-review` | its delta findings table | that review's own producer |
| `session_note` | `session-wrap-up` | nothing — it has no findings table | `session-wrap-up` |
| `proposal` | `impl-guide` (`## OPERATOR PROPOSAL`) | its `items` list | `impl-guide-proposal` |

**`proposal` belongs to this table for the mechanism, not for the reason.** The
four rows above it observed *some* code and less than a full review would, so
their warning reads "this root sees only part of the tree." A proposal
observed **none** — it is the operator's own intent, finalized and hashed,
never a reading of the tree — so its earlier absence from
`ROOT_BOOTSTRAP_SOURCE_KINDS` was not a narrower case of the same rule, it was
that rule's relation inverted: the root with the least evidence carried no
warning at all, while every partial-but-real observation carried one forever.
It is admitted here under the same marker and the same
`ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE:<source_kind>` warning shape as the
other four, rather than a second warning code, because the `source_kind`
value alone already makes the two readable apart —
`ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE:proposal` is never the string any other
row produces — and a second code would cost a resolver and linter branch for a
distinction the value already carries.

A review report — including a scoped one — is **not** in this table. Narrowing a
review's area list is a scope statement, not a lesser kind of evidence, so it
produces an ordinary full root with no marker and no warning. A guide is not in
it either, for the reason `### Partial start from what the invocation has` gives:
a plan states intent nobody observed against code. `ROOT_BOOTSTRAP_SOURCE_KINDS`
in `lineage/model.py` is the closed enumeration; an unlisted kind is
`UNKNOWN_ROOT_BOOTSTRAP_SOURCE_KIND` and appends nothing.

**Producer keys and fingerprints.** Fixed here so they are never improvised at
admission time — two ingests of the same artifact must open the same case:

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

**The marker and its warning.** The ingress request carries
`bootstrap: {"source_kind": …, "reason": …}`. Both fields are required: the
warning is read by a person deciding whether to commission the review it
recommends, and "partial" alone does not tell them what was missing.

- It may be declared **only at `GENESIS`** (`BOOTSTRAP_FLAG_REQUIRES_GENESIS`).
  It describes how a graph started; a later re-review restating the root's
  provenance would make the warning worthless.
- It is never cleared. A full review performed later does not retroactively make
  the root a full one; it adds its own observations on top.
- `lint` and every `resolve` flow then return
  `ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE:<source_kind>` as a **warning, not an
  error**. Nothing is blocked: `complete` stays `complete`.
- **Every skill surfaces it to the operator in one line**, together with the
  recommendation to run a full review. It reaches them because all of them
  already run the shared linter and resolver — no skill implements its own
  check.

**The same authority applies away from `GENESIS`.** Case-opening belongs to the
artifact that observed the code, not to the moment the graph started, so a
report registered on an existing graph admits its findings through
`ingest-findings` — one atomic `findings_observed` event naming an artifact the
graph already holds, with the identical producer scheme and the same dedup,
`match` verdict and related-case rules. `CASE_OPENING_ARTIFACT_TYPES` in
`lineage/schema.py`, re-exported from `lineage/model.py`, is the closed set —
**named here and deliberately not re-listed.** This sentence used to spell out
three members and the code has held four since the operator-proposal route
landed, which is the same code-versus-prose drift the derivation rule fixes
everywhere else; read the symbol, not a copy of it. The criterion behind the set
is what does not drift: a type belongs to it when an artifact of that type
observed code. A `guide` is refused by name
(`ARTIFACT_TYPE_CANNOT_OPEN_CASES:guide`) — the boundary this never erases is
that a plan states intent nobody observed against code. `merged_review` is
refused too: it is presentation over observations whose cases already exist.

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

**Planning uses the same window, and did not always.** `_resolve_guide` gates
`source_ref_set` through the same carry-forward test, so a report whose findings
this ingress admits can also be named as `/impl-guide`'s source. While that gate
demanded strict equality, admission and planning disagreed about what "current"
means and the graph would open cases from a report that no guide could ever name
— cases with no route to work. Only `source_ref_set` relaxes: it records where an
immutable artifact was written, which never stops being true. `expected_head_set`,
`verified_ref_set` and `audited_ref_set` stay strict, because each asserts
something about the head a caller is acting on *now*, where a carried-forward
answer is a wrong answer rather than an old document.

For the same reason `/impl-guide` accepts an `implementation_report` as a
planning source. Every artifact type that may open a case must be plannable, or
the graph admits findings it can never act on; `merged_review` and `legacy` are
plannable without opening cases, so the containment runs one way and is asserted
that way rather than as equality.

The same rule governs a standalone `observation_recorded`, and deliberately so.
`_apply_observation` is one gate reached by three routes — `findings_observed`,
`review_ingested`, and the standalone event — and the claim it checks is
identical on all three: *this defect is present in code that still exists*. A
per-route flag would put two copies of one rule in the tree again, which is how
the contradiction this repairs got in. Review ingress is stricter in practice
anyway: `ingest_review` runs its own whole-state equality check before appending.

Only the **marker** stays `GENESIS`-only, because it describes how a graph
started. Admission is idempotent: an observation is identified by
`(artifact_id, producer_key)`, so re-admitting a report appends nothing and
returns `FINDINGS_ALREADY_ADMITTED`, while a report that gained rows admits
exactly the new ones. The caller states the `artifact_digest` it believes it is
admitting; a superseded value is `stale` and opens nothing.

#### Reading the rows out of the registered document

`ingest-findings` could always open cases from a report; until `--artifact-file`
existed it could not **read** one.
Every producer key, every fingerprint and every title had to be
transcribed into the request by hand — and a fingerprint is a sha256 over a
canonical object, which no skill composes reliably by looking at a table. So the
command existed, the authority existed, and admission was a step a person had to
remember. It was not remembered: five findings written into two registered
verification reports on 2026-07-28 sat on the graph in no form until they were
admitted by hand a day later.

`ingest-findings --artifact-file <the registered document>` closes that. The
request then carries `producer` and **no** `findings` key, and the command reads
the rows itself through the one parser `lint`'s unadmitted-findings detector
already uses, so a row the detector reports and a row this admits are the same
row by construction rather than by two implementations agreeing. Stating both
`findings` and `--artifact-file` is refused: two answers to one question, and
picking either silently is how a transcription drifts from its document.

**This is what earns `findings_observed` its place in the table above.** The
file's digest is compared to the `artifact_digest` the request states, so a
request naming the right revision while the rows come out of an edited file is
`FINDINGS_ARTIFACT_FILE_DIGEST_MISMATCH` and appends nothing. That is a fact
about bytes outside the event log, which projection cannot see — the criterion
`### Which events the generic writer may emit` states.

Four consequences:

- **The producing skill admits its own artifact's findings**, as the step after
  `register-artifact` in `### Artifact finalization order`. `impl-verify` and
  `start-impl` carry it in their `Allowed append` column for exactly that
  artifact. This opens a case; it closes none, and it is not a verification.
- **The artifact type gate is the detector's set**,
  `FINDINGS_TABLE_ARTIFACT_TYPES`, imported and not restated, so the two cannot
  drift. A `guide` and a `proposal` are each refused by name. The `proposal` half
  is load-bearing: it *is* in `CASE_OPENING_ARTIFACT_TYPES`, so nothing further
  down would stop it, and its items carry producer keys of a different shape.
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
own dedicated writer, and remains the only route to `verified_resolved`. Every
case starts `open`, including one whose defect the same report describes as
already fixed in the working tree — the fix has no attempt, so the graph has no
record of receiving it.

**State the cost where it is paid.** A partial source observes what its own run
touched, so long-standing debt nobody ever wrote into a findings table gets
**no case** from it. That debt needs a review — a re-review on the now-existing
graph, not a second root. Say this in the same line as the warning rather than
leaving the operator to discover the gap when a card has nowhere to attach.

A detached historical assessment
(`#### Detached historical implementation assessment`) is outside this ingress
entirely: its whole point is that it has no authority.

#### Later admission: producer reproduction, expiry, and one source artifact

An operator may find registered findings that were not admitted when their
artifact was finalized. Admission still reads the artifact's immutable bytes;
it does not grant a later skill permission to compose a row, choose a producer,
or combine sources for convenience. Three constraints make that safe.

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
and supplied literal to `review_case_fingerprint`. The caller carries
`producer` and no explicit `findings` list; the conflicting dual reading is
refused as `FINDINGS_LIST_CONFLICTS_WITH_ARTIFACT_FILE:findings`.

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
`ref_set_is_current_or_carried_forward` in `lineage.schema` is the one gate
used by findings ingress. It follows only the recorded carry-forward head
moves from an artifact's ref set to the current ref set. The first `revert`,
`rollback`, or `override` on that route ends the window permanently; an attempt
to admit then returns `STALE_CODE_HEAD:artifact.ref_set`. Do not retry the same
rows against a newer document or manually carry their wording across that
boundary.

**A guide has one source artifact, except for the explicit merged-review
projection.** `_resolve_guide` checks every selected case against an observation
whose artifact ID and ref set equal the guide's exact source. A mixed ordinary
source set is refused with `MISSING_REF:source_observation:{case_id}`. Group
admitted rows by their one source artifact and write one guide per group; only
the separately defined `merged_review` route may return its explicit raw source
set and projection. This is the resolver's gate, not a document-format rule.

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

Every source receipt also names `source_file`, the local path holding that
source report's finalized bytes. Merge re-reads and re-digests those bytes
immediately before ingest, because a digest recorded at ingest time is a claim
about bytes that may since have changed. A source report edited after
registration blocks the merge; a source file absent from this checkout is
`unavailable` and has no opt-out. The path is an invocation input exactly as it
is for `register-artifact`, and is never persisted in the graph.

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
nothing else. A writer that records its own wall clock carries the real offset
instead — `2026-07-28T13:20:01+02:00` is admitted and compares as the same moment
as `2026-07-28T11:20:01Z`. Wall-clock time *labelled* `Z` is never legal: it is
what put this ledger's head ~1h50m ahead of true UTC and refused every ingress
for that long. `utc_now()` has always produced a correct instant, so every skewed
stamp here came from a hand-authored `--event` document. Meeting a head stamped
in the future is a data defect in the event carrying it, not a reason to wait:
restate the parent's own `recorded_at` as yours — equality is accepted, so this
is always legal and never widens the skew — and then find who wrote the future
stamp. The refusal names what you need:
`RECORDED_AT_PRECEDES_PARENT:{yours}:{parent event_id}:{parent stamp}`. The full
procedure is in `lineage/model.py`, `utc_now` and
`_require_recorded_at_not_before_parents`.

**A future stamp is now refused where it is written.** An event may inherit a
future `recorded_at` from its parents, but may never add to one: the ceiling is
`max(utc_now() + 5 minutes, the latest parent's instant)`, checked at both write
sites before any file is created. On a healthy ledger that refuses a wall clock
labelled `Z` at the moment it is authored — the tolerance is bounded below by
real inter-host clock drift and above by the one-hour smallest non-zero civil
UTC offset, argued at `lineage/model.py`'s `RECORDED_AT_FUTURE_TOLERANCE`. On a
ledger whose head is already skewed the ceiling is that head's own instant, so
restating the parent's stamp still appends and only widening it is refused. The
refusal is
`RECORDED_AT_AHEAD_OF_WRITER_CLOCK:{yours}:{the writing host's utc_now()}:{tolerance in seconds}`;
fix it by omitting the field or carrying your real offset
(`2026-07-28T22:55:10+02:00`), never by relabelling local time `Z`. The check is
write-time only and cannot be retroactive — an event's digest covers its
`recorded_at` — so the stamps already on this ledger are untouched.

The shared launcher is `references/lineage-v4.py` relative to an installed
skill. It exposes only deterministic local operations:

```text
python3 references/lineage-v4.py init    --root . --project-id ... --project-key ... --repo-id ... --repo-key ... --initial-ref-set refs.json --confirm-standalone-init
python3 references/lineage-v4.py recover-init --root .
python3 references/lineage-v4.py snapshot --root . --repo-id ... --repo-key ... --component ... --output snapshot.json
python3 references/lineage-v4.py verify-snapshot --root . --manifest snapshot.json
python3 references/lineage-v4.py append  --root . --event event.json --expect evt_exact_frontier  # ordinary lifecycle events only
python3 references/lineage-v4.py record-integration --root . --event integration-event.json --expect evt_exact_frontier --receipt-file integration-receipt.md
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
python3 references/lineage-v4.py project-cases --root . [--case-id case_exact ...] [--compact-output /absolute/out.json]   # read-only; optional external full projection
python3 references/lineage-v4.py project-cases --root . --summary   # read-only bounded census; no titles, attempts or observations
python3 references/lineage-v4.py active-planning-set --root . --request active-planning-set.json   # read-only
```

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
| `project_registered`, `repository_registered` | `ingest-review` (`init` is recovery-only) | the root identity and its first refs describe a real verified tree |
| `artifact_registered` | `register-artifact` | the declared digest is the file's actual bytes, and the locator names an admitted revision |
| `review_ingested` | `ingest-review` | verified snapshot plus finalized review bytes |
| `findings_observed` | `ingest-findings` | the rows admitted are the rows the finalized document holds — see `#### Reading the rows out of the registered document` |
| `review_merged` | `ingest-merged-review` | finalized merged bytes |
| `attempt_started` | `start-impl-attempt` | the selected hypothesis and kind-specific strategy digest are exactly the header printed by the registered guide's raw bytes |
| `integration_recorded` | `record-integration` | the receipt's raw bytes still match at the moment the head moves |
| `verification_recorded` | `impl-verify-record` | the `impl-verify` producer, stamped rather than claimed |

Every other type is an ordinary lifecycle record: it asserts a relation between
things the graph already holds, so projection decides it in full.
`run_recorded` is the load-bearing example, which is why the movement route
above still records its integration run through `append`.
`reconciliation_recorded` also moves `current_refs` and is still ordinary — it
selects between ref sets its own parent heads already recorded; it imports
nothing new.

Two types satisfy the first half of the criterion and not the second, and are
deliberately left on `append` rather than handed a writer that could only
re-assert their own payload: `repository_component_registered`, which widens the
ref set of an already-admitted repository with no artifact, digest or manifest
bound to it, and `release_recorded`, whose `live_evidence` is free text. Both
are unguarded imports on the record.

This is a workflow authority boundary at the surface skills and operators
reach. It is not a claim that an actor with arbitrary repository write access
cannot alter local files.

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
`hypothesis_digest` or applicable strategy digest (`root_cause_digest` for an
all-defect attempt, `approach_digest` for an all-capability attempt) — the guard
compares those values and never `hypothesis_id`, so a fresh ID over an unchanged
hypothesis is still refused; a narrowed retry does not bypass this rule by
changing case scope or code head.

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

### Bound v1 progress evidence and legacy replay

The dedicated guide-bound writer stamps every new `attempt_started` event with
`evidence_digest_contract: "attempt-progress/v1"`; its dispatcher, not a
caller request or guide text, owns that value. `append_guide_bound_attempt`
rejects a new write that omits, changes, or invents the marker. A historical
event without the field remains `legacy` during replay so immutable earlier
ledgers stay readable; an explicit value other than `attempt-progress/v1` is
invalid.

For every v1 attempt, each `attempt_progressed` payload must contain a non-empty
literal `evidence` string and its digest must exactly equal:

```text
sha256({"attempt_id": attempt_id,
        "work_state": work_state,
        "evidence": evidence})
```

The projection recomputes that object before it changes any state, then stores
the literal evidence beside the progress record. A changed attempt ID, work
state, evidence byte, or digest is `ATTEMPT_PROGRESS_EVIDENCE_DIGEST_MISMATCH`;
missing evidence is `MISSING_REF:attempt_progress.evidence`. Do not pass
`canonical_json(...)` into `sha256(...)`: the helper canonicalizes the object
once. Legacy progress retains its old syntax-only behavior only for replay; no
current dedicated writer may create it.

**What the attempt digests cover.** Every attempt has immutable
`hypothesis_digest` and `evidence_digest`, plus exactly one immutable strategy
digest: `root_cause_digest` for an all-defect attempt or `approach_digest` for
an all-capability attempt. A guard that compares digests is worthless when two
runs digest different bytes for the same claim. Each named field is
`lineage.model.sha256` applied to exactly this object and nothing else:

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
conventions came to be written in this repository. Worked examples,
reproducible with `lineage.model.sha256` alone:

```text
sha256({"hypothesis": "An attempt is one coherent repair strategy."})
  = sha256:0852b470842e29a69b7c6f277895008374c63ad42ed0b2a52bf8d4ecd980b7fa
  → hypothesis_id hyp_0852b470842e29a6

sha256({"approach": "Generate CSV from the filtered report rows."})
  = sha256:89c55193755c7ca7dc182dacbd76c54568583845b2a1128dff2cdbe527c823d4
```

For a new all-capability `attempt_started` event, send
`approach_digest` and never `root_cause_digest`. The model keeps the accepted
value in its original `root_cause_digest` storage slot and `project-cases`
continues to return that historical key; this preserves old events and readers,
but does not authorize the old name in a new capability payload.

Deriving `hypothesis_id` from the digest is deliberate: the guard compares
digests and never the ID, so a derived ID makes a fresh label over an unchanged
hypothesis visibly identical instead of deceptively new. A named artifact type
was considered for these inputs and rejected — the digest must be computable
from a sentence the guide already prints, and an artifact would make every
attempt wait on a registered file before it could start.

**The unit is the attempt, not the card.** `hypothesis_digest` and its
kind-specific strategy digest (`root_cause_digest` or `approach_digest`) describe
one coherent repair strategy, which is what an attempt is; a guide emitting one
per card emits values no attempt can use. `evidence_digest` is narrower — one
`attempt_progressed` event — because an attempt progresses more than once and an
integration binds the latest one.

**`case_ids` is deliberately not digested.** The guard fires when two attempts
on one guide share any case and repeat their hypothesis and strategy digests, so
folding the case set into the digested object would hand a narrowed retry a fresh
digest for an unchanged strategy — exactly the bypass `## Independent state axes`
forbids.

**The hypothesis is what was tried, not necessarily what shipped.**
`hypothesis_digest` is fixed when the attempt opens, is immutable, and is the
value the blind-retry guard compares — so an attempt whose strategy execution
refutes can neither correct it nor hand the correction to a second attempt. The
divergence belongs in that attempt's **last** `attempt_progressed` evidence,
which is already `<what was run and what it showed>` and therefore already the
slot for *which route shipped and what refuted the recorded one*. Read a
`hypothesis_id` as the strategy the attempt opened with; read its progress
evidence to learn whether that strategy survived. `/start-impl` fixes the form
of the clause and where it is reprinted.

**A route change never mints a second attempt.** One coherent repair is one
attempt, so splitting it makes `attempt_count` count routes instead of repairs —
the same misreading `### A concurrent head move strands every open attempt`
warns about for its re-bind pair. The split would also need a *different*
hypothesis to clear `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS`, which is how a ledger
ends up holding two strategies for one repair with nothing saying which shipped.

**Rejected: a structured route-change field on `attempt_progressed`.** It would
be machine-checkable, and it loses to the digest rule directly above it. Outside
the digested object it is the one part of the event no digest covers, unbound on
an append-only ledger. Inside it the digested input changes, so every
`evidence_digest` published under the current formula stops reproducing — and
that value is compared, not decorative: `_apply_integration` refuses an
integration whose stated `progress_evidence_digest` differs from the attempt's
latest recorded one. Every historical `attempt_progressed` also lacks the field,
so its absence would mean "not recorded" and never "no divergence", which is a
field no check can read. The evidence clause needs no schema change, is covered
by the digest that already exists, and is verifiable rather than merely present:
recompute `evidence_digest` from the reprinted clause and the event either
matches or it does not.

Every `integration_recorded` event contains its `case_ids`, each source
attempt's exact `result_ref_set` plus its latest `progress_evidence_digest`, and
a finalized integration proof:
`integration_proof_run_id` (an `integration` run),
`integration_proof_artifact_id` (an `integration_receipt`), and its matching
`integration_proof_digest`. The receipt's run/artifact refs must equal the
integration result refs. Missing source, proof, scope, or incompatible head is
invalid; an integration is never inferred from a commit message.

**`case_ids` is the exact union of the attached attempts' case scopes** — not a
subset, not a superset, and not a hand-written summary of what the round felt
like it covered (`INTEGRATION_CASE_SCOPE_MISMATCH`, raised by
`_apply_integration` in `lineage/model.py`). With `attempt_ids` empty there is
no union to match and the check does not run; that is the attemptless movement
record `### Out-of-pipeline code movement` describes, and it leaves `case_ids`
empty.

**So compute the union first, then write the receipt from it.** A receipt is
registered from finalized bytes and pinned by digest, so one authored before the
union was computed states a scope its own event contradicts — in an append-only
ledger, permanently. This repository already holds such a receipt: a round-2/3
integration whose prose claims ten cases over an event carrying nine.

**An attempt stays verifiable after a later round moves the head.** A
round-level integration binds its attempts to the head *it* produced, and
`/start-impl` integrates per round, naming only that round's attempts — so
requiring the verified ref to equal an attempt's own integration result made
every earlier round permanently unverifiable the moment the next one landed.
It is a shape the procedure produces by construction, not an operator mistake.
The graph already records each move as `expected_head_set → result_ref_set`, so
`impl-verify` walks those edges backwards from the verified ref and accepts an
attempt whose integration result is any head reached that way. This reads
recorded evidence; it never assumes code survived a move nobody witnessed.
Findings admission walks the same edges for the same reason, so the traversal
now has more than one reader and lives in one place — see the carry-forward rule
under `### Partial-bootstrap ingress`.
Only `merge`, `cherry_pick`, `rebase` and `manual_hotfix` carry work forward —
`revert` and `rollback` exist to remove it, and `override` says only that a rule
was set aside, so the traversal stops at all three and the caller gets
`VERIFY_REF_ATTEMPT_MISMATCH`.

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
| `impl-guide` | source artifact ID + digest + producing run ID/ref, active case IDs, project identity, expected graph head; a `merged_review` also supplies every raw source receipt | planning run + new guide artifact; plus, where its source artifact's findings table names findings the graph has no case for, that artifact's `ingest-findings` admission **before** the plan | Creating an attempt, resolving a case, or opening a case from its own cards rather than from the source artifact's findings. |
| `start-impl` | guide ID + digest + producing run ID, selected case subset, new/resumed attempt ID, expected code and graph heads | attempt, explicit work progress, integration proof/receipt, reconciliation events; plus its own implementation report's `ingest-findings` admission, after that report is registered | `verified_resolved`, deployment, or live verification. |
| `impl-verify` | exact guide ID/digest/run, attempt IDs, selected covered cases, `verification_run_id`, `verify_artifact_id`, verified ref set, expected graph head | verify run/artifact, one matching observation per covered case, `verification_recorded`; plus its own verification report's `ingest-findings` admission, after that report is registered | Inferring merge/deploy/live state from tests. |
| `impl-verify` detached legacy assessment | explicit local guide bytes + current snapshot + one verified archive/fresh-root binding; it is not a resolver flow | none | All graph events, case/attempt import, `verified_resolved`, planning or implementation authority. |
| `redo-code-review` | explicit prior review artifact ID + digest + run (not highest version), exact audited refs, selected cases | review run/artifact and observations/relations | Calling a case fixed merely because it was not observed; it may record `regressed`. |

The `Allowed append` column governs each flow's own work. It does not withhold
the one routing append every skill shares: an `integration_recorded` movement
record under `### Out-of-pipeline code movement`, whose scope is a ref set and
nothing else. It is available to any skill running the routing preflight,
because a skill that cannot record the head it is standing on cannot run its
flow at all. It never carries work, evidence, closure, or release state, so it
does not widen any row's forbidden transition.

**The findings admission in the `start-impl` and `impl-verify` rows is the one
authority this table widened, and the boundary it lands on is stated rather than
assumed.** Those two skills may now open a case, which on an existing graph only
`impl-guide` could do. It is safe because the authority was
never the skill's in the first place: `### Partial-bootstrap ingress` puts
case-opening with **the artifact that observed the code**, and both
`verification_report` and `implementation_report` have been in
`CASE_OPENING_ARTIFACT_TYPES` since that ingress existed. The type system already
said those documents may open cases; only this table withheld the append, so the
finding waited for whoever remembered. Three limits keep the widening narrow:

- **Only its own artifact**, at the digest just registered, and only after
  registration — never another run's document.
- **Opening is not closing.** A newly opened case has no attempt, and
  `verification_recorded` resolves only cases an attempt covers, so neither skill
  can open a case and then close it. That is what `impl-verify`'s forbidden
  transition is actually about, and it is untouched: the row still forbids
  inferring merge, deploy or live state, and still routes closure through
  `impl-verify-record`.
- **Nothing new is trusted.** The rows come from bytes already digest-bound by
  `register-artifact`, read by the same parser `lint` uses. A skill that could
  write a findings table could always get a case opened from it; what changes is
  who runs the command, and when.

For every flow, run:

```text
resolve → append exact immutable event(s) with --expect <frontier> → lint → resolve postflight
```

**`start-impl`'s postflight `resolve` has a window, and the round's integration
closes it.** `_resolve_start` gates `expected_head_set` twice: once against the
graph's `current_refs` (`STALE_CODE_HEAD:expected_head_set`) and, for
`mode: resume`, once against the attempt's own recorded `expected_head_set`
(`ATTEMPT_EXPECTED_HEAD_MISMATCH`). Both must hold, so the postflight returns
`complete` only while those two values are still equal — that is, **after the
round's `attempt_started` and `attempt_progressed` events and before its
`integration_recorded`**. Run it there. `integration_recorded` is the event that
advances `current_refs` away from the head every attempt of the round opened at,
and after it no value returns `complete`: the current head fails the attempt gate
and the attempt's head fails the current-ref gate. That is the resolver correctly
refusing to call a closed attempt current, not a defect to route around by
guessing a ref set. Verifying a closed attempt against a carried-forward ref set
is `impl-verify`'s flow and its `verified_ref_set`; `start-impl` may not verify
(`| start-impl |` row above), so it has no business asking that question.

Outside that window the real postflight of a `start-impl` run is the read-only
set that does work at any frontier: `lint`, `verify-artifact` on the registered
bytes, and `project-cases` for the affected cases. Report those. A `stale` from
`resolve` after the integration is a misapplied check, not a finding, and
reporting it as the run's result misstates a correct round.

**Warnings are output, not noise.** A `complete` result carrying warnings is an
authorization plus something the operator must be told, and the skill states it
in one line rather than dropping it. In particular
`ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE:<source_kind>` — this graph started from
narrower material than a review of the code, so recommend a full review and name
what the partial source could not have seen (`### Partial-bootstrap ingress`).
`HISTORY_INCOMPLETE:<case_ids>` and `GUIDE_CASES_REMAIN_OUTSTANDING:<case_ids>`
get the same treatment. Suppressing a warning to present a clean result is the
one thing this contract cannot detect and the operator cannot recover from.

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
  (`## Authority and storage`), so a skill that needs a specific report resolves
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

A flow that produces a document — a guide, an implementation report, an
integration receipt, a verification report — appends several events, and their
order is fixed:

```text
preflight complete → finalize the bytes → record the run → register those exact bytes on the frontier the run left → append the events that resolve the artifact → lint → postflight resolve
```

**Before the first step, and outliving every one of them: the snapshot manifest
is on disk at `.review-lineage/pending/<run_id>.snapshot.json`.** The order above
binds a document to a frontier and to a ref set; the manifest is the only record
of what that ref set's digest described. A flow that finalizes bytes against a
head whose manifest was thrown away has produced an artifact whose source nobody
can re-derive, and no later event can supply the missing input. The manifest is
written by the `snapshot` that precedes the preflight rather than by any step in
the chain above, and the chain ending is not a reason to delete it.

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

**`lint` and the postflight `resolve` run after the bytes are bound, so nothing
they surface can enter the artifact that surfaced it.** `## Findings` is the only
part of a document a later `ingest-findings` reads, and the digest is fixed
before either step runs. A producing skill therefore names a collection deadline
that is earlier than this order's last two steps, and the two texts are not in
conflict — they govern different things. Stated in one direction so neither can
be read alone:

- **The two steps stay where the order puts them.** They confirm the append that
  has just happened. Run earlier, against events that do not yet exist, they
  would confirm nothing.
- **A finding either step surfaces belongs to the next artifact this loop
  produces that has a `## Findings` table** — the verification report, the next
  round's implementation report, or, where the loop would otherwise close first,
  a scoped review commissioned to observe it. It gets there the same way any
  finding travels: as a row in the receiving artifact's own findings table with
  the run and frontier that observed it, never as prose.
- **Both steps are read-only, so a flow that can run one earlier should.** The
  postflight `resolve` reads the graph and appends nothing, so a flow whose
  intended frontier already exists may run it **against that frontier before its
  document's bytes are finalized** — and then its result does reach the
  `## Findings` table of the artifact being written. `start-impl` is that flow,
  and its window is stated in `## Required preflight and postflight`.

The deadline governs what a run observed **while executing**; this order governs
what the graph **confirms after the append**. The second is not a source of
findings about the document it confirms.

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

### A concurrent head move strands every open attempt

`integration_recorded` requires one value to equal both the graph's
`current_refs` and every attached attempt's own `expected_head_set`. Any writer
advancing the head between an `attempt_started` and its round's integration
separates those two values permanently, and from then on **no value satisfies
both**: the current head fails the attempt gate, and the attempt's head fails
the current-ref gate. Every attempt open at that moment is stranded at
`integration_state: candidate`, and its work being merged and correct does not
change that — what is lost is the binding, not the code. Observed live: a
concurrent session recorded a `manual_hotfix` mid-round and both of that round's
attempts became `INTEGRATION_ATTEMPT_HEAD_MISMATCH` for good.

**This is a stated cost, not an oversight.** Relaxing the attempt half to the
carry-forward traversal was rejected, because that equality carries a second
rule: it is the middle of the three rules `start-impl` composes into *open a
round's attempts after the previous round's integration, never before*, and the
traversal does reach the abandoned head, so relaxing it would silently turn that
ordering rule back into a preference. One gate, two rules, and only one of them
is this window. It is also the answer `### Partial-bootstrap ingress` already
gives when it fixes which values may relax: `expected_head_set` is named there
among those that stay strict, precisely because it asserts something about the
head a caller is acting on now.

**The sanctioned recovery is to re-bind at the current head.** It is a
procedure, not an improvisation:

1. Do **not** rewrite, retro-date, or delete the stranded attempt. It stays on
   the ledger at `integration_state: candidate` as the record of what happened.
2. Record the intervening move first if it is not recorded yet — the concurrent
   writer's own `integration_recorded` under `### Out-of-pipeline code
   movement` — so `current_refs` names the head that actually exists.
3. Append a new `attempt_started` at that current head, for the same guide and
   the same case IDs, carrying the **same** `hypothesis_id`, hypothesis digest
   and root-cause digest as the stranded attempt. The work is unchanged, so
   claiming a new hypothesis would be false.
4. Append its `attempt_progressed`, then the round's `integration_recorded`
   naming the new attempt.

A re-bound attempt that then ships a different strategy from the one it
inherited has changed route, not repair: the hypothesis is what was tried, and
the divergence goes in its progress evidence — see `## Case-scoped attempts,
integration proof, and partial verification`.

Two consequences to expect rather than discover. The graph then carries two
attempts for one piece of work, so `project-cases` reports an `attempt_count`
one higher than the number of distinct repairs — read the pair, not the count.
And step 3 is refused with `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` if the stranded
attempt was already moved to `blocked` or `abandoned`, or to a failed, flaky,
environmental or inconclusive evidence state — the graph reads a repeated
hypothesis after one of those as a blind retry, which is exactly what this is
not. An attempt stranded at `implemented` is safe, because `implemented` is a
terminal work state and nothing can move it there. One stranded earlier can
still be tidied away, and tidying it away is what removes its own route back:
do not close out a stranded attempt until its replacement has integrated.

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

## V3 vault receipt boundary (brain-memory session contract)

At session end, use the brain-memory session-contract V3 note only as a compact
pointer:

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
