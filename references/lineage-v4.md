# The review lineage graph — an immutable case graph (on-disk format version V4)

The operating contract for the anti-loop mechanism every graph-touching skill
uses. It stops a pipeline from treating a renamed report, a fresh worktree, or a
passing local test as proof that an earlier logical problem is gone. It is a
**repo-local, append-only graph**, not a report chain, a semantic-search result,
or a mutable registry.

**This file holds the rules every graph skill obeys.** Three companions are read
**on demand**, never at entry:

- [`lineage-v4-ingress.md`](lineage-v4-ingress.md) — when *admitting* a
  document: root-review and partial-bootstrap ingress, producer keys and
  fingerprints, reading rows out of a registered document, later admission and
  its expiry window, explicit review merge, the active-planning companion, and
  matching a described subject to a case.
- [`lineage-v4-artifacts.md`](lineage-v4-artifacts.md) — when *writing*: the
  event envelope, which events need a dedicated writer, attempts and their
  digests, integration, verification, artifact names, and the finalization
  order.
- [`lineage-v4-recovery.md`](lineage-v4-recovery.md) — when a check has already
  *failed*: an interrupted journal, two graph heads, an attempt stranded by a
  concurrent writer, a route change, a skewed `recorded_at`, and a ledger this
  toolkit's code cannot read.

## Section index

Read only the section you need.

- **What "V4" versions** — what the number does and does not number.
- **Authority and storage** — where the graph lives, how a code head is named,
  how the first event is created, and how the graph is read.
- **Routing preflight** — is this invocation standing on the base its flow
  needs, and if not, what one action creates it?
- **Immutable references** — the exact IDs and ref set a continued flow supplies.
- **Ingress** — the four rules that bind every admission.
- **The CLI surface** — the twelve commands, and why there is no preflight one.
- **Independent state axes** — the five words that must never collapse into
  "done", and the single closure writer.
- **Required preflight and postflight** — per flow: input, allowed append,
  forbidden transition.
- **CAS, worktrees, and manual changes** — competing heads.
- **Legacy, split, merge, and duplicate** — historical cases and relations.
- **V3 vault receipt boundary** — what a session may write to the vault.

## What "V4" versions

The mechanism is the **review lineage graph** (short forms: *the lineage graph*,
*the graph*). `V4` is a version number on it, not another name for it. It
versions this continuity contract and the on-disk event format
(including its storage protocol), and nothing else in this repository.

- It is not the toolkit version. That is the semver in `version.txt`, released
  through `CHANGELOG.md`; a toolkit release never renumbers this contract.
- It is not a report version. A rerun's `v{N}` filename suffix is a locator,
  never identity: a case stays stable across report numbers and locations,
  and there is deliberately no report-level lineage root.
- There was **no lineage V1, V2 or V3** in this repository. The `4` names an
  internal design generation, not a migration ladder.
- Where this document says `V3` it means the brain-memory session-note contract
  (`session_contract: 3`, declared in the vault's `AI/Sessions/__manifest.md`
  outside this repository), never a predecessor of V4.

## Authority and storage

After an explicit V4 storage cutover, the canonical ledger is a Git-ref
sidecar, not a directory of files in the checkout:

```text
refs/review-lineage/v4/transactions/<transaction-id>
```

Each immutable transaction ref names a Git object containing the canonical
bytes of one or more content-addressed events. The projection is materialized
from the union of imported transaction objects; events are never rewritten,
deleted, compacted, or inferred from a ref name. A normal append publishes one
new transaction through compare-and-swap, without changing the target
worktree. Concurrent writers can therefore publish independent valid
transactions; their events remain as separate graph heads until an explicit
reconciliation joins them.

`.review-lineage/v4/events/` is a **read-only legacy source**. It remains
readable only so a pre-cutover graph can be imported and replayed byte for byte;
no post-cutover writer may append, rewrite, delete, compact, or silently prefer
it over the sidecar. The old local append lock is likewise legacy recovery
material, not authority for a sidecar append.

Cutover is explicit and auditable. The storage procedure imports the complete
legacy event set into immutable sidecar transactions, verifies every imported
raw byte and digest, and publishes a cutover marker that binds the imported
set. A repository with both stores is authoritative only when that marker and
its imported set validate. A missing marker, a partial import, duplicate event
bytes with different digests, or a transaction that cannot be read is a
fail-closed storage error — never an invitation to fall back to whichever local
directory happens to exist.

Sidecar transport is explicit and bidirectional. A producing checkout uses
the storage interface to create-only publish its validated
`refs/review-lineage/v4/transactions/*` namespace to one declared remote; a
fresh clone or another checkout then create-only fetches that namespace before
a resolver, linter, or writer uses the graph. A same-name/same-object retry is
idempotent. A same-name/different-object ref is a collision and leaves the
existing local or remote ref untouched; neither route force-updates immutable
transactions. Normal branch fetches, machine-local Git directories, absolute
paths, and an unverified ref listing are not substitutes for that transport.
The storage interface owns its final CLI spelling; callers do not hand-compose
paths or ref updates.

The storage plane is discovered through Git's canonical common directory, not
by probing `root/.git`: repository subdirectories and linked worktrees see the
same refs and metadata. The primary checkout is the implicit local write owner.
A linked worktree may publish only after that primary checkout grants a bounded
handoff pinned to both worktree identities and heads. If either head moves, or
another linked checkout tries to write, the operation is refused; the primary
must explicitly reclaim or issue a fresh handoff. This local ownership boundary
does not travel through the remote and does not alter graph authority.
**An authorized worktree settlement leaves the primary checkout behind by
design**: `current_refs` then names the worktree's document commit while the
primary HEAD stays on its own branch tip. That is a documented ordinary state,
not corruption — the commit is reachable in the shared repository — and its
one-step recovery is `## The primary checkout is behind an authorized worktree
settlement` in [`lineage-v4-recovery.md`](lineage-v4-recovery.md).

**A code head is a plain git commit on a clean tree.** `lineage/git_head.py` is
the single source of that identity: `head` is `git:<commit-sha>`, `tree` is
`git-tree:<tree-sha>`, and `content_digest` is a sha256 over the canonical
`{git_head, git_tree}` pair, so any host re-derives it from the commit alone.

**A dirty tree is refused, not recorded** —
`GIT_TREE_DIRTY:<n>:<first-five-relative-paths>` names how many paths are
pending and the first five repository-relative porcelain paths; untracked
counts the same as modified. An observation of uncommitted state names no
revision anyone can return to, so the stale-head
guarantee would be fiction. This is the write-time half of stale-head detection;
`STALE_CODE_HEAD` raised against `current_refs` in the projection handlers is
the graph-side half. A stated ref set that does not describe this checkout is
`SOURCE_HEAD_STALE:<field>:<stated>:<actual>`. One consequence is load-bearing:
**generated files inside the working tree block admission**, so redirect every
tool's caches and coverage data outside the tree rather than deleting them
afterwards.

**There is exactly one legal genesis.** `Graph._require_project`
(`lineage/model.py`) raises `PROJECT_REGISTERED_FIRST` on any first event other
than `project_registered`, and the root-review ingest performs it: at `GENESIS`,
`ingest_review` initializes the ledger itself and appends the review ingest in
one atomic batch, written through a durable recovery journal. No skill
initializes a graph by hand, and no command does it standalone. An interruption
that leaves the journal behind makes every operation fail closed
([`lineage-v4-recovery.md`](lineage-v4-recovery.md)).

### Consumer staging

`.review-lineage/pending/` is caller-written staging, never ledger state; `gc`
deletes what is left there.

A graph-hosting repository **must ignore `.review-lineage/pending/` in
`.gitignore`** before an ingress request is staged; caller-written staging must
not make the checkout dirty before admission.

### Reading the graph

`lint` is the read-only integrity check and the only preflight there is. On one
walk it re-reads every registered artifact whose `document_ref` resolves under
`--root`, compares its bytes to the bound digest, and compares each registered
case-opening artifact's `## Findings` table against the producer keys already
admitted against it. For post-cutover artifacts, `document_ref` is resolved
against the separately bound `document_ref_set`, not guessed from the semantic
`ref_set`; a legacy record without that field remains readable under its
historical binding. Both results are **warnings, not errors** —
`ARTIFACT_BYTES_MUTATED:<ids>` and `ARTIFACT_FINDINGS_UNADMITTED:<ids>` leave
`complete` as `complete`, because the graph is internally consistent. For a
post-cutover artifact the bytes are read at the bound revision, so a working-tree
edit cannot raise the warning: it now means the bound revision's bytes disagree
with the registered digest — a wrong or corrected binding. Only for a legacy
record without `document_ref_set` does it still mean a local file that moved. A document that is absent, moved or
archived is counted `unavailable`, so an ordinary checkout without `docs/` is
never fatal. Every result carries a `document_integrity` census and an
`unadmitted_findings` census, each summing to the number of registered
artifacts, so a clean check is told apart from one that resolved nothing.
`unadmitted_findings_rows` carries each row's artifact ID, `document_ref` and
row number so the row can be opened without searching.

**The unadmitted-row warning is one of the three invariants this graph exists
for.** It keeps a finding written into a report but never admitted loudly
visible. Suppressing it hides real work.

`project-cases` is the graph's only read path for per-case history. It returns,
per case, the case `title`, the current `outcome`, `attempt_count` and the
`attempts` list with each attempt's `hypothesis_id`, `hypothesis_digest`,
`root_cause_digest` and `evidence_state`; `earliest_observation` (artifact, run
and ref set of the review that first recorded the case); and
`last_ingress_match`, the most recent ingress verdict. It appends nothing and
takes no writer lock, so it is safe against a live ledger. Restrict it with
`--case-id` (repeatable); an unknown ID answers `unavailable` rather than being
silently absent from a longer list. Like `lint`, a divergent frontier answers
`ambiguous` and returns no case rows. Asking the reverse
question — does a case already exist for this described subject — is
`## Matching a described subject to a case` in
[`lineage-v4-ingress.md`](lineage-v4-ingress.md).

The default is the complete canonical JSON on stdout and remains
byte-compatible for callers that do not opt in. Where that projection is too
large to carry in a bounded transport, pass
`--compact-output /absolute/path/project-cases.json`. The CLI resolves and
rejects a target inside `--root` before it writes any evidence. The target must
be an absolute, new path: an existing file or symlink is an `ALREADY_EXISTS`
refusal, never followed or replaced. It then atomically publishes the same full
canonical projection outside the checkout. Its stdout is instead the bounded
`lineage-project-cases-compact-receipt/v1`: status, selection counts, and the
external file's path, raw-byte `content_digest`, and `byte_count`; it never
copies case rows, graph heads, warnings, or reasons. Read those facts from the
external file only after comparing its bytes to that receipt. This external
transport never appends a graph event or takes the writer lock.

Absence is stated, never omitted: a case with no attempts reports
`attempt_count: 0` with an empty list, and `absent` carries
`NO_ATTEMPT_RECORDED`, `NO_OBSERVATION_RECORDED` or `NO_INGRESS_MATCH_RECORDED`
for each value the graph does not hold, and `TITLE_TRUNCATED` where it holds
only the head of one. Because a review ingest is atomic, a non-`complete`
ingress appended nothing, so a missing verdict is never `new`. Filling any of
these values from a previous report instead is the banned carry-forward.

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
census for the subject match in
[`lineage-v4-ingress.md`](lineage-v4-ingress.md).

## Routing preflight

Read-only, and run before the flow's own preflight in
`## Required preflight and postflight`. It answers one question:
**is this invocation standing on the base its flow requires, and if not, what is
the one action that creates it?**

**The default on a missing base is to bootstrap from the entry point and build
up, out of what the invocation already has.** Whatever the operator invoked is
where the route starts: walk this skill's prerequisite chain to the highest
missing link, produce that one thing, and return to the original request — now
on a real base.

**Admission is not analysis, and this ordering is the whole point.** The graph
needs a clean checkout, a finalized artifact, and that artifact's findings
projected to fingerprints. It does not need a freshly commissioned audit. A
report already sitting in `docs/audits/` satisfies every one of those, so
**ingest what exists before commissioning anything new.** A skill that answers a
missing base with "run a full review first" has turned a cheap admission into an
expensive one and will simply be routed around.

| Detected state | Correct action |
|---|---|
| No graph (`GENESIS`), the invoked skill **is** a root review | Proceed. Its ingest initializes the graph atomically. |
| No graph or no matching case, and a **finalized report exists** for this scope — review, verification, implementation, delta, or a session note | Ingest that report (`## Partial start from what the invocation has` and `## Partial-bootstrap ingress`, both in [`lineage-v4-ingress.md`](lineage-v4-ingress.md)). It is the same atomic ingest a review performs, so it also initializes the graph, marking the root when the source is narrower than a review. Then continue the original request. |
| No graph or no matching case, and **no report exists** | Run a review **scoped to what this invocation touches**, not a full audit, and let its ingest be the root. Then continue. |
| Graph and cases exist | Continue into the flow's own preflight. |
| Graph and cases exist, but the flow's preflight returns `STALE_CODE_HEAD` on a ref-set field and the graph has exactly one head | Stop and establish whether the movement was external. Only an explicitly confirmed external move may be recorded through `### Out-of-pipeline code movement`; a same-invocation document settlement follows the finalization protocol instead. No reader auto-carries an observed checkout head. |
| A ledger this toolkit's code cannot read | Stop. It is an archived world, not a repairable one (`lineage-v4-recovery.md`). |
| Nothing to review yet — empty greenfield repo | The one irreducible exception (`### The one state that cannot be routed`). |

Three states resemble a row above without being it:

- A graph plus pre-graph reports and guides in `docs/`: where the graph already
  carries a case for the request, the graph is authority and those files are
  history — routing never substitutes them for it. That is a rule about
  *authority*, not about *admission*: an un-ingested report is not a source you
  may plan from, and is exactly the material `## Partial start from what the
  invocation has` ([`lineage-v4-ingress.md`](lineage-v4-ingress.md)) admits so
  that it becomes one.
- A monorepo where one component has a graph and another does not: the request's
  `repo_id` / `component` pair decides which base is missing, never the
  repository root.
- A review skill invoked where there is nothing worth reviewing yet: answer
  "nothing to do yet" — a ceremonial audit is not a base.

### Terminal continuation is not lineage authority

A completed top-level skill may render and locally persist the advisory handoff
defined by [`terminal-continuation.md`](terminal-continuation.md), but that
renderer and writer append no graph event, close no case, and run no check. For
a stale or advanced graph, first collect this section's read-only evidence —
exact graph heads, the checkout's git-bound ref set, and the expected/current
full ref sets — and only then may the handoff ask for explicit recovery
confirmation or name a reconciliation/fresh-source refusal. It never treats
rendering, a memory record, or a user-visible question as consent to append a
movement or retarget a source.

### Out-of-pipeline code movement

`current_refs` is the last code head the graph actually recorded. A review or
ingress **pins** the head it audited; it never advances the graph merely because
the reader can observe a newer checkout. So any work done outside `start-impl`
— a hand edit, a guide executed directly, a hotfix, a branch merged in — leaves
the graph's head behind the working tree, and every flow then fails closed
because they all require `ref_set_matches_current`.

That looks like a deadlock — review needs a current head, advancing the head
needs an integration, an integration needs an attempt, and an attempt needs the
head that is already gone. **It is not a deadlock, and the state is ordinary.**
The graph is correctly refusing to describe code it has no record of receiving.
What is missing is the record, not the permission. Three states share this error
and are **not** this route: a stale *request* against an unmoved tree, more than
one graph head, and `STALE_CODE_HEAD` raised for any other reason — each is
triaged in [`lineage-v4-recovery.md`](lineage-v4-recovery.md).

An ingress does not bypass this procedure. Observing a checkout is evidence for
the artifact it reads, not evidence that the graph received every intervening
change. `observed` auto-carry is forbidden: it hides an external movement under
an otherwise valid artifact append. The procedure below is for a proven external
move and for any flow that needs the head moved without integrating a recorded
attempt:

1. Establish in a read-only preflight that the graph has exactly one head, the
   checkout is clean, and the difference is external rather than an unfinished
   pipeline invocation. If that cannot be established, follow stale/recovery
   handling; do not append.
2. Propose the bounded external movement and obtain explicit confirmation.
3. Record the `integration` run with `append` at the checkout's git ref set,
   then append `integration_recorded` with `append`, using
   `operation: manual_hotfix`, `expected_head_set` equal to the graph's current
   refs, `result_ref_set` equal to the checkout's ref set, an empty
   `attempt_ids`, and a `reason` naming what moved the code.
4. Leave `case_ids` empty. A movement record claims no repair, so it names no
   case: the model accepts an empty `case_ids` exactly when `attempt_ids` is
   empty (`_apply_integration`). The event records that code arrived. Only
   `impl-verify` may resolve one.
5. `lint`, then re-run the flow's own preflight on the new frontier. Continue
   only on `complete`.

This costs an append to an append-only ledger, so it falls under **confirm only
what costs something**: propose it in one line, take one yes, then proceed. It
must never stand in for work — it claims no implementation, closes no case, and
is not an attempt. Where the movement *was* somebody's hand-made repair, the
honest record is still this event plus a real attempt and verification
afterwards, never an attempt backdated to a head the graph never held.

`pipeline_settlement` is deliberately not this escape hatch. It is the bounded,
same-invocation finalization record for a document producer: final bytes are
committed first, then its run, artifact binding, and settlement are published
together through the sidecar. It may carry the pipeline only from its known
source commit to that commit's one direct, non-merge child; it cannot make an
unrelated stale checkout current, bind an attempt, claim a repair, or replace
external-movement recovery.

### Never prepare the graph for a review

A skill may **admit** an artifact; it never **prepares** the graph for a review
somebody else will run. Concretely: no skill appends ahead of a review it is not
itself performing.

The partial start in the ingress companion is not an exception: there the skill
performs the entire atomic ingest itself — the one legal genesis — rather than
laying ground for a later one. What is banned is the half-step: moving the
graph, then handing it to a review that expected to find it untouched. A root
review initializes the graph in the same operation as its ingest, so anything
that moves it off `GENESIS` first breaks the exact review it was meant to
prepare for — admission returns `stale` with `STALE_GRAPH_HEAD`, or
`PROJECT_MISMATCH` when the pre-registered identity differs. The mirror gate
returns `ROOT_REVIEW_EXPECTS_EXISTING_GRAPH` when a caller expected an existing
graph and found `GENESIS`.

Treat neither check as a safety net. A review that recomputes
`expected_graph_heads` from whatever it happens to find will ingest onto a graph
it did not create and raise nothing at all — the rule above is the protection,
and these error codes are only what it looks like once it is already broken.

### Prerequisite chains

Bootstrapping is mechanical, not improvised. Each skill walks its own chain to
the highest missing link:

| Invoked skill | Chain, nearest prerequisite first |
|---|---|
| `impl-verify` | an attempt ← `start-impl` ← a guide ← `impl-guide` ← cases ← **an ingested report** ← a clean checkout |
| `start-impl` | a guide ← `impl-guide` ← cases ← **an ingested report** ← a clean checkout |
| `impl-guide` | cases ← **an ingested report** ← a clean checkout |
| `merge-reviews` | >=2 finalized review receipts ← the reviews that produce them ← a root review ← a clean checkout |
| `redo-code-review` | the prior review artifact ← a root review ← a clean checkout |
| a root review — `extended-code-review`, `product-review`, `ux-review`, `conversion-review` | a clean checkout |

The chains end at the checkout to show where authority comes from, not to hand
an agent a step to run: an ingest reads and verifies the git head itself. Walk
the chain only to the **highest link that is actually missing** — when a
finalized report already exists, the missing link is its ingest, not a new
review, and the walk stops there.

Name the **specific command**: which report or review, with which arguments,
against which repository and component. "Run a review first" is a category, not
a route. **Confirm only what costs something**: ingesting a report the operator
already has is part of doing what they asked, so do it and say so in one line,
while commissioning a **new** review is a cost they did not ask for — propose it
with a one-line reason and wait for a single yes covering the whole bootstrap.
Never turn a chain into a questionnaire.

### Graphless mode — a declined route, not a parallel track

Graphless work is defined so the state has an answer, never so it has an
attraction. It is reachable only after the bootstrap route has been shown to the
operator and declined, and the skill states its cost in one line where it is
entered: **no cases, no closure, not an input to planning.**

| Skill | Its graphless destination |
|---|---|
| `impl-guide` | a graphless root plan; its flow preflight governs continuations only |
| `start-impl` | a graphless root run (`### Graphless root run` in [`start-impl-routing.md`](start-impl-routing.md)) |
| `impl-verify` | none — it stays BLOCKED (see below) |

`impl-verify` deliberately has no graphless destination: it is the only closure
gate, so a run with no attempt to verify has nothing to gate.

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
document it admits has a findings table.

Outside it by design: `latest-changes-review` writes no artifact and is not a
node; `legal-review` and `vault-review` emit no graph events today;
`design-prototype` builds a design artifact, records no event and opens no case;
`kickstart`, `learn-project`, and `brain-memory` are neither review nor pipeline
nodes — `brain-memory` handles only the vault pointer receipt (`## V3 vault
receipt boundary (brain-memory session contract)`).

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

## Immutable references

Every continued flow supplies exact IDs plus a `ref_set`:

```json
[
  {
    "repo_id": "repo_catalog",
    "component": "services/search",
    "head": "git:0123456789abcdef0123456789abcdef01234567",
    "tree": "git-tree:89abcdef0123456789abcdef0123456789abcdef",
    "content_digest": "sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
  }
]
```

An attempt carries both `base_ref_set` and `head_ref_set`; an integration
carries `expected_head_set` and `result_ref_set`; verification carries
`verified_ref_set`. For a monorepo, include every affected component. For an
initiative spanning repositories, keep one governance ledger in the designated
project repository and include a ref for each affected `repo_id` / component. A
partial or mismatching set is rejected instead of silently treating another
repository as unchanged.

The graph's identity is portable. `project_id` / `project_key` name the logical
project; `repo_id`, `repo_key` and `component` name a repository and its
monorepo component; artifact, run, case, observation, hypothesis, attempt and
event IDs are opaque stable IDs (`art_*`, `run_*`, `case_*`, `obs_*`, `hyp_*`,
`attempt_*`, `evt_*`) and never paths. A path, branch, PR URL, tag, worktree
path, or the word `latest` is a locator at most — never authority.

An artifact uses a portable canonical document locator such as
`repo:github.com/acme/catalog@git:<full-sha>:docs/audits/report.md`; absolute
host paths, `file:` URLs, `..` traversal, symbolic refs, and every spelling of
`artifact://` are invalid. A continuation supplies the artifact's ID **and**
content digest plus the producing `run_id`; an ID alone is not enough to bind a
human-selected document to its exact revision.

An artifact has two deliberately different reference roles. Its semantic
`ref_set` says which code state its run observed, planned, implemented, or
verified. Its `document_ref_set` says which committed revision contains the
final document bytes named by `document_ref`. The latter is a locator binding,
not a replacement semantic source: the two sets may be equal, but must never be
collapsed just because they often point at the same commit. A post-cutover
writer verifies the document bytes at the declared document revision before it
publishes the artifact; it never substitutes the working tree, `HEAD`, or a
later branch tip.

Post-cutover artifact integrity resolves raw document bytes from
`document_ref_set` and never from a mutable working-tree path or `HEAD`.

Syntax is not enough either. At ingress the locator is *bound* to the ref set
being admitted: its repository key must be the registered `repo_key` of a
repository in that set, and its revision must equal the `head` of one of that
repository's admitted refs. Binding is a write-time admission check
only — an event is immutable, so locators already in the ledger are never
re-derived.

`artifact://docs/...` is an opaque MCP retrieval handle for one allowed corpus.
It is neither a graph ID nor a global artifact ID, and it must not be used as
`artifact_id`, `run_id`, or a canonical ref. The Obsidian vault receives only a
brain-memory session-contract V3 receipt/pointer after durable work; it never
gets an event mirror, mutable registry, or copied report body.

## Ingress

Four rules bind every admission. The procedures — root review, partial
bootstrap, findings on an existing graph, explicit merge, and the producer
ladder — are in [`lineage-v4-ingress.md`](lineage-v4-ingress.md).

1. **Only an artifact that observed code may open a case.**
   `CASE_OPENING_ARTIFACT_TYPES` in `lineage/schema.py`, re-exported from
   `lineage/model.py`, is the closed set — named there and read as a symbol,
   never copied. A `guide` is refused by name
   (`ARTIFACT_TYPE_CANNOT_OPEN_CASES:guide`) because a plan states intent nobody
   observed against code; `merged_review` is refused because it is presentation
   over observations whose cases already exist.
2. **A case is opened from a `## Findings` table row and nothing else.** The
   producer key is `<artifact_id>:finding-<n>` and the fingerprint covers
   `{"type", "severity", "location", "problem"}` from that row, trimmed and
   lowercased. A dashboard, a completion score, a per-card verdict, a
   recommendation paragraph or an appendix is not an observation, so a finding
   carried in prose reaches no case and its artifact is already immutable.
3. **Admission is idempotent and digest-bound.** Re-admitting a report appends
   nothing (`FINDINGS_ALREADY_ADMITTED`); a report that gained rows admits
   exactly the new ones; a superseded `artifact_digest` is `stale` and opens
   nothing.
4. **Ingress opens cases and closes none.** Every case starts `open`, including
   one whose defect the same report describes as already fixed in the working
   tree — the fix has no attempt, so the graph has no record of receiving it.

A registered report admits its findings while the head chain carries its ref set
forward into `current_refs`, not only while the two are equal. The window, and
the operations that end it permanently, are in the ingress companion.

## The CLI surface

The shared launcher is `references/lineage-v4.py` relative to an installed
skill. It exposes deterministic local lifecycle operations:

```text
python3 references/lineage-v4.py recover              --root .
python3 references/lineage-v4.py sidecar-status       --root .
python3 references/lineage-v4.py sidecar-migrate      --root . --write-cutover-marker
python3 references/lineage-v4.py sidecar-fetch        --root . --remote <declared-remote>
python3 references/lineage-v4.py sidecar-push         --root . --remote <declared-remote>
python3 references/lineage-v4.py append               --root . --event event.json --expect evt_exact_frontier
python3 references/lineage-v4.py register-artifact    --root . --event artifact-event.json --artifact-file finalized.md --expect evt_exact_frontier
python3 references/lineage-v4.py prepare-pipeline-settlement --root . --request settlement-intent.json
python3 references/lineage-v4.py finalize-pipeline-artifact --root . --request finalization.json --artifact-file finalized.md --expect evt_exact_frontier
python3 references/lineage-v4.py finalize-pipeline-verification-batch --root . --request verification-finalization.json --artifact-file finalized-verify-report.md --expect evt_exact_frontier
python3 references/lineage-v4.py ingest-review        --root . --request ingress.json --artifact-file finalized-review.md
python3 references/lineage-v4.py ingest-proposal      --root . --request proposal-ingress.json --artifact-file finalized-proposal.md
python3 references/lineage-v4.py ingest-findings      --root . --request findings.json [--artifact-file registered-document.md]
python3 references/lineage-v4.py ingest-merged-review --root . --request merge.json --artifact-file finalized-merged-review.md
python3 references/lineage-v4.py impl-verify-batch    --root . --request verification.json --artifact-file finalized-verify-report.md --expect evt_exact_frontier
python3 references/lineage-v4.py project-cases        --root . [--case-id case_exact ...] [--compact-output /absolute/out.json]
python3 references/lineage-v4.py project-cases        --root . --summary   # bounded census
python3 references/lineage-v4.py active-planning-set  --root . --request active-planning-set.json   # read-only
python3 references/lineage-v4.py lint                 --root .
python3 references/lineage-v4.py gc                   --root .
```

The storage and finalization surface is explicit. Cutover/fetch/push validates
the marker, immutable event bytes and immutable-ref collision boundary; a
document producer persists one bounded settlement intent before its source
commit, then uses the matching atomic finalizer. A caller must not emulate any
of them by copying event files, writing Git refs, generic appends, or relying on
ordinary branch fetches. In particular, post-cutover verification closes only through
`finalize-pipeline-verification-batch`; `impl-verify-batch` remains the
complete-legacy writer.

There is no separate preflight command. Every rule a preflight layer once
enforced before a write is enforced at apply time by the projection handlers —
`STALE_CODE_HEAD`, scope, guide and case validation — which is where the write
path always re-checked it. `lint` is the read-only check, and a non-zero status
is never replaced by guessing a newer file or search hit. Which of these
commands a given event type requires, and why, is
`### Which events the generic writer may emit` in
[`lineage-v4-artifacts.md`](lineage-v4-artifacts.md).

## Independent state axes

Do not collapse these words into a generic “done” state:

| Axis | Canonical values | What it proves |
|---|---|---|
| Attempt work | `planned`, `in_progress`, `implemented`, `blocked`, `abandoned` | What was worked on. `implemented` proves neither integration nor correctness. |
| Integration | `candidate`, `merged`, `cherry-picked`, `rebased`, `manual-hotfix`, `reverted`, `rolled-back`, `overridden` | How code moved between heads. `merged` proves neither deployment nor verification. |
| Evidence | `unverified`, `verified`, `failed`, `flaky`, `environmental`, `inconclusive` | What exact test/review evidence established. |
| Release | `not-deployed`, `deployed`, `live-verified` | Deployment and independently observed live behavior. |
| Case outcome | `open`, `verified_resolved`, `verified_delivered`, `accepted-risk`, `deferred`, `reverted`, `regressed`, `duplicate`, `merged`, `split` | The current logical problem outcome. |

**Single-writer closure is the second of the three invariants.** Only the
dedicated `impl-verify-batch` writer may append a `verification_recorded` event;
it stamps `emitted_by: impl-verify`, and the generic `append` writer rejects
that event type. After that event, a case may move to `verified_resolved` (a
defect) or `verified_delivered` (a capability). `start-impl` may record an
implemented attempt; it can never close a case.

`flaky`, `environmental`, and `inconclusive` verification retain an open case.
An additional attempt after a failed/inconclusive one must carry a different
`hypothesis_digest` or applicable strategy digest (`root_cause_digest` for an
all-defect attempt, `approach_digest` for an all-capability attempt) — the guard
compares those values and never `hypothesis_id`, so a fresh ID over an unchanged
hypothesis is still refused; a narrowed retry does not bypass this rule by
changing case scope or code head. What each digest covers, and the exact
formulas, are in [`lineage-v4-artifacts.md`](lineage-v4-artifacts.md).

## Required preflight and postflight

Each skill runs the **same** linter. Preflight is read-only; postflight
validates the graph after appended events. `complete` is the only authorization
to continue.

| Flow | Exact preflight input | Allowed append | Forbidden transition |
|---|---|---|---|
| `merge-reviews` | explicit >=2 review artifact receipts (ID/digest/run/ref), complete source-observation coverage, project identity, exact current refs and graph head | one `review_merged` run/artifact/projection receipt | Selecting `latest`, a filename, or mutating case/observation/attempt state. |
| `impl-guide` | source artifact ID + digest + producing run ID/ref, active case IDs, project identity, expected graph head; a `merged_review` also supplies every raw source receipt | planning run + new guide artifact; plus, where its source artifact's findings table names findings the graph has no case for, that artifact's `ingest-findings` admission **before** the plan | Creating an attempt, resolving a case, or opening a case from its own cards rather than from the source artifact's findings. |
| `start-impl` | guide ID + digest + producing run ID, selected case subset, new/resumed attempt ID, expected code and graph heads | attempt, explicit work progress, integration, reconciliation events; plus its own implementation report's `ingest-findings` admission, after that report is registered | `verified_resolved`, `verified_delivered`, deployment, or live verification. |
| `impl-verify` | exact guide ID/digest/run, attempt IDs, selected covered cases, `verification_run_id`, `verify_artifact_id`, verified ref set, expected graph head | one journalled `impl-verify-batch` run/artifact, one matching observation per covered case, `verification_recorded`; plus its own verification report's `ingest-findings` admission, after that report is registered | Inferring merge/deploy/live state from tests. |
| `redo-code-review` | explicit prior review artifact ID + digest + run (not highest version), exact audited refs, selected cases | review run/artifact and observations/relations | Calling a case fixed merely because it was not observed; it may record `regressed`. |

The `Allowed append` column governs each flow's own work. It does not withhold
the one routing append every skill shares: an `integration_recorded` movement
record under `### Out-of-pipeline code movement`, whose scope is a ref set and
nothing else. It is available to any skill running the routing preflight,
because a skill that cannot record the head it is standing on cannot run its
flow at all. It never carries work, evidence, closure, or release state, so it
does not widen any row's forbidden transition.

The findings admission in the `start-impl` and `impl-verify` rows is the one
authority this table widened; why it is safe, and the three limits that keep it
narrow, are in [`lineage-v4-ingress.md`](lineage-v4-ingress.md).

For every flow, run:

```text
lint → append exact immutable event(s) with --expect <frontier> → lint
```

The fixed order a document-producing flow follows inside that shape, and the
artifact naming rule, are in
[`lineage-v4-artifacts.md`](lineage-v4-artifacts.md).

**Warnings are output, not noise.** A `complete` result carrying warnings is an
authorization plus something the operator must be told, and the skill states it
in one line rather than dropping it. In particular
`ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE:<source_kind>` — this graph started from
narrower material than a review of the code, so recommend a full review and name
what the partial source could not have seen.
`ARTIFACT_FINDINGS_UNADMITTED:<ids>`, `HISTORY_INCOMPLETE:<case_ids>` and
`GUIDE_CASES_REMAIN_OUTSTANDING:<case_ids>` get the same treatment. Suppressing
a warning to present a clean result is the one thing this contract cannot detect
and the operator cannot recover from.

## CAS, worktrees, and manual changes

Before an integration, `expected_head_set` must equal the graph's exact current
refs. If another worktree advances that head first, the append returns `stale`;
do not cherry-pick over it silently. Two graph heads is reconciliation, and a
concurrent head move strands every attempt open at that moment — both states,
their sanctioned recoveries, and what reconciliation may never manufacture are
in [`lineage-v4-recovery.md`](lineage-v4-recovery.md). If that evidence is not
available, stop with the precise unavailable/conflict result; never repair the
ledger by editing legacy event files or sidecar Git objects.

A revert does not erase previous verification; it sets the integration/case
result to `reverted`. A later observation can then mark it `regressed`.

## Legacy, split, merge, and duplicate

`history_incomplete: true` is a small, explicit bridge for one manually admitted
historical case **inside a valid current graph** — `case_opened` with that flag
and a `legacy_root` locator. Such a case may retain history and be planned, but
cannot become `verified_resolved` until a verification event includes
`legacy_reconciled: true`. It is not a mass migration, and not the remedy for a
ledger this toolkit's code cannot read: that one is archived, never repaired in
place and never continued through its old guides or attempts
([`lineage-v4-recovery.md`](lineage-v4-recovery.md)).

The same distinction applies to storage migration. A readable legacy event
directory may be imported once through the explicit sidecar cutover protocol;
it stays read-only afterwards. An unreadable, partial, or mismatched store is
not "legacy" in this sense — it is unavailable until recovery establishes a
complete immutable source.

Use `case_related` rather than deleting or editing an old case:

- `split`: one broad problem becomes two or more child cases;
- `merged_into`: several cases are recognized as one canonical problem;
- `duplicate_of`: a newly reported symptom maps to an existing case.

A continuation that names a non-canonical duplicate/merged/split case without
resolving its intended target is `ambiguous`.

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
