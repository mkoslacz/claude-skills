# Lineage V4 — recovery: the error paths

On-demand companion to [`lineage-v4.md`](lineage-v4.md). Read it only when a
check has already failed: an interrupted journal, two graph heads, an attempt
stranded by a concurrent writer, a skewed `recorded_at`, or a ledger this
toolkit's code cannot read.

Nothing here repairs history. Every route below either records what actually
happened or stops. Editing an event file, back-dating a stamp, or synthesizing a
second genesis is never one of them.

## An interrupted journal

`ingest-review` at `GENESIS` and `impl-verify-batch` both write through a
durable recovery journal, because each materializes several events that must
land together. If a process dies between the journal write and the events,
`load`, `lint` and every append fail closed with an unavailable result.

Run exactly one command and inspect its result:

```text
python3 references/lineage-v4.py recover --root .
```

It finishes whichever journaled transaction is pending — initialization or
verification batch — and nothing else. Do not delete a journal, do not run a
second recovery, and do not "unblock" the ledger by removing files. A journal
that cannot be completed is a report, not a repair job.

This is a legacy/journal recovery only. A post-cutover sidecar transaction is
immutable and is either readable in full or unavailable; do not use `recover`
to invent, rewrite, or complete a missing transaction. Resolve its storage
state with `sidecar-status`, fetch/import the declared namespace in a clean
clone, validate it, and lint before any graph operation:

```text
python3 references/lineage-v4.py sidecar-fetch --root . --remote <declared-remote>
python3 references/lineage-v4.py sidecar-status --root .
python3 references/lineage-v4.py lint --root .
```

The producing checkout uses `sidecar-push --root . --remote <declared-remote>`
to create-only publish its validated transactions before a recovery reader
fetches them. A same-name/different-object transaction ref is a collision, not
a reason to force-update either side. No recovery reader copies legacy events
or writes Git refs directly. A missing cutover marker, partial import,
unreadable transaction, or ambiguous legacy/sidecar selection remains
unavailable.

## Which stale state you are actually in

`### Out-of-pipeline code movement` ([`lineage-v4.md`](lineage-v4.md)) is one of
four states that share a `STALE_CODE_HEAD`-shaped error, and the remedy differs.
Decide which one you are in before appending anything:

- **Exactly one graph head, and the checkout's git ref set differs from
  `current_refs`** → out-of-pipeline movement. Record it with the procedure in
  the operating contract. First prove it is external and obtain explicit
  operator confirmation; only then record the attemptless `manual_hotfix`.
  Never auto-carry the observed checkout head. A producer's own document commit
  uses its bounded `pipeline_settlement`, not this recovery route.
- **The caller's stated ref set differs from `current_refs`, but the checkout
  equals `current_refs`** → nothing moved; the *request* is stale, typically
  because it was written before an earlier movement. Correct the request and
  append nothing. Skipping this check appends an identity movement —
  `expected_head_set` equal to `result_ref_set` — which the model accepts and
  the ledger then keeps forever, recording that code moved when it did not.
- **More than one graph head** → competing worktrees. That is
  reconciliation (`## CAS, worktrees, and manual changes`), not
  movement, and this route does not apply.
- **`STALE_CODE_HEAD` for any other reason** — a wrong
  `expected_graph_heads`, a superseded artifact, an identity
  mismatch — stays BLOCKED.

## Two graph heads

Concurrent worktrees that produce independent valid events remain as two graph
heads. Every append that states one expected frontier then returns `stale`, and
`lint` and `project-cases` answer `ambiguous` and return no case rows — after a
split the materialized state belongs to one branch only.

Do not cherry-pick over it silently. Record the actual competing heads and
append `reconciliation_recorded` with both parent event heads and one exact
`result_ref_set`. A post-reconciliation attempt is new and points at that
resulting head.

If parallel branches also disagree about a case or attempt state, the graph
stays `ambiguous` after code-head reconciliation until that same event carries
an explicit `case_resolutions` or `attempt_resolutions` choice for every
conflicting axis. Each choice must exactly equal a state asserted by one of the
reconciled parents; it cannot manufacture `implemented`, `verified_resolved`,
`verified_delivered`, `accepted-risk`, `deferred`, `verified`, `deployed`, or
`live-verified`. Those facts still require their own work, verification, policy,
or release events and evidence.

Normal reconciliation uses every current parallel parent. If a recovery has
already left one observable head, append a `reconciliation_recorded` event with
`mode: single_head_recovery`, the unchanged surviving `result_ref_set`, and a
`recovery_provenance` list containing the surviving event ID/digest/ref set and
each unavailable competing head ID/digest/ref set, plus `recovery_proof_digest`.
It is a CAS-recorded recovery receipt, not permission to recreate a lost event,
change code, or close a case. If this evidence is not available, stop with the
precise unavailable/conflict result; never repair the ledger by editing event
files.

## A concurrent head move strands every open attempt

`integration_recorded` requires one value to equal both the graph's
`current_refs` and every attached attempt's own `expected_head_set`. Any writer
advancing the head between an `attempt_started` and its round's integration
separates those two values permanently, and from then on **no value satisfies
both**: the current head fails the attempt gate, and the attempt's head fails
the current-ref gate. Every attempt open at that moment is stranded at
`integration_state: candidate`, and its work being merged and correct does not
change that — what is lost is the binding, not the code. Observed live: a
concurrent session recorded an explicitly confirmed external `manual_hotfix`
mid-round and both of that round's attempts became
`INTEGRATION_ATTEMPT_HEAD_MISMATCH` for good. A producer's own document
finalization is a `pipeline_settlement`, never a disguised `manual_hotfix`.

**This is a stated cost, not an oversight.** Relaxing the attempt half to the
carry-forward traversal was rejected, because that equality carries a second
rule: it is the middle of the three rules `start-impl` composes into *open a
round's attempts after the previous round's integration, never before*, and the
traversal does reach the abandoned head, so relaxing it would silently turn that
ordering rule back into a preference. One gate, two rules, and only one of them
is this window. It is also the answer the ingress carry-forward rule already
gives when it fixes which values may relax: `expected_head_set` is named there
among those that stay strict, precisely because it asserts something about the
head a caller is acting on now.

**The sanctioned recovery is to re-bind at the current head.** It is a
procedure, not an improvisation:

1. Do **not** rewrite, retro-date, or delete the stranded attempt. It stays on
   the ledger at `integration_state: candidate` as the record of what happened.
2. Identify the intervening record before doing anything else. If it was an
   unrecorded external move, prove that fact and obtain explicit confirmation
   before appending its attemptless `manual_hotfix` under
   `### Out-of-pipeline code movement` ([`lineage-v4.md`](lineage-v4.md)). If
   it was the producer's own finalized document commit, it must already have a
   bounded `pipeline_settlement`; do not re-label it external. In neither case
   does a newer checkout create an `observed` carry edge. Continue only once
   `current_refs` names the actual recorded head.
3. Append a new `attempt_started` at that current head, for the same guide and
   the same case IDs, carrying the **same** `hypothesis_id`, hypothesis digest
   and root-cause digest as the stranded attempt. The work is unchanged, so
   claiming a new hypothesis would be false.
4. Append its `attempt_progressed`, then the round's `integration_recorded`
   naming the new attempt.

A re-bound attempt that then ships a different strategy from the one it
inherited has changed route, not repair: the hypothesis is what was tried, and
the divergence goes in its progress evidence — see `## Route change` below.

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

## Route change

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
the same misreading `## A concurrent head move strands every open attempt` warns
about for its re-bind pair. The split would also need a *different*
hypothesis to clear `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS`, which is how a ledger
ends up holding two strategies for one repair with nothing saying which
shipped.

**Rejected: a structured route-change field on `attempt_progressed`.** It would
be machine-checkable, and it loses to the digest rule directly. Outside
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

## A skewed or future `recorded_at`

`Z` means UTC and nothing else. Wall-clock time *labelled* `Z` is what once put
this repository's ledger head ~1h50m ahead of true UTC and refused every ingress
for that long. `utc_now()` has always produced a correct instant, so every
skewed stamp came from a hand-authored `--event` document.

Meeting a head stamped in the future is a data defect in the event carrying it,
not a reason to wait: restate the parent's own `recorded_at` as yours — equality
is accepted, so this is always legal and never widens the skew — and then find
who wrote the future stamp. The refusal names what you need:
`RECORDED_AT_PRECEDES_PARENT:{yours}:{parent event_id}:{parent stamp}`.

Writing ahead of your own clock is refused where it is written. The ceiling is
`max(utc_now() + 5 minutes, the latest parent's instant)`, checked at both write
sites before any file is created — the tolerance is bounded below by real
inter-host clock drift and above by the one-hour smallest non-zero civil UTC
offset, argued at `lineage/model.py`'s `RECORDED_AT_FUTURE_TOLERANCE`. On a
ledger whose head is already skewed the ceiling is that head's own instant, so
restating the parent's stamp still appends and only widening it is refused. The
refusal is
`RECORDED_AT_AHEAD_OF_WRITER_CLOCK:{yours}:{the writing host's utc_now()}:{tolerance in seconds}`;
fix it by omitting the field or carrying your real offset
(`2026-07-28T22:55:10+02:00`), never by relabelling local time `Z`. Both checks
are write-time only and cannot be retroactive — an event's digest covers its
`recorded_at` — so the stamps already on a ledger are untouched.

## The primary checkout is behind an authorized worktree settlement

An authorized linked-worktree settlement advances `current_refs` to the
worktree's document commit; the primary checkout's HEAD does not move. Nothing
is corrupted: the commit exists in the shared repository, every graph read from
any root of the plane already sees it, and `lint` stays `complete`.

The one-step recovery is to bring the primary's branch up to that commit —
`git merge --ff-only <settled-commit>` (or check it out) from the primary —
before the primary's next producer invocation. A primary that instead commits
new work from its stale tip simply records the next movement the ordinary way;
nothing here strands an attempt or requires reconciliation, because the plane
has one ref store and the settlement was granted, not competing.

## A sidecar is missing from a clean clone

Do not diagnose a post-cutover clone from the absence or presence of
`.review-lineage/v4/events/`: it is read-only legacy material and is never an
active-ledger fallback. Ask the repository owner for the declared sidecar
remote, then run the bounded storage route:

```text
python3 references/lineage-v4.py sidecar-fetch --root . --remote <declared-remote>
python3 references/lineage-v4.py sidecar-status --root .
python3 references/lineage-v4.py lint --root .
```

Only a `complete` storage status and lint authorize graph reads or writes. The
source checkout that created transactions publishes them through the approved
create-only sidecar transport before handing off. A linked worktree that is not
the current bounded write owner must stop: if its own or the primary owner's
head moved, the primary checkout explicitly reclaims or grants a new handoff;
it never retries by moving a ref. A missing marker, partial transaction set,
byte/digest mismatch, unreadable Git object, ownership refusal, or ambiguous
source is BLOCKED. Do not copy an event directory, reconstruct a transaction,
mutate a ref, or use an ordinary branch fetch as a substitute.

## A sealed legacy directory no longer matches

`sidecar-migrate --write-cutover-marker` freezes the complete legacy JSON
inventory: every relative path and every exact byte sequence under
`.review-lineage/v4/events/` is bound to the immutable imported transaction.
The production marker writer is the only writer for that receipt. A later
deletion, addition, byte edit, rename, or stray JSON file answers
`SIDECAR_CUTOVER_LEGACY_MISMATCH` and blocks both reads and appends.

This is an integrity boundary, not an interrupted-journal recovery. Do not
delete the marker, reformat an event, import a second transaction, or append
beside the mismatch. Restore the exact sealed files from the same committed
source state (or use a clean clone), then fetch the declared immutable sidecar
namespace and validate it with `sidecar-status` and `lint`. `recover` only
finishes a durable pre-cutover journal; it never repairs or rewrites the
byte-freeze proof.

Reading a valid cutover walks immutable objects through one bounded
`git cat-file --batch` child per graph load. The validated marker/import is
cached only for the current process and the exact marker bytes, transaction
objects, legacy paths, and legacy bytes. The measured fixture bound is one
batch child for both 111 and 1,000 event replays; changing any proof input
forces a fresh validation.

## Sidecar lifecycle inventory and host-local cleanup

`gc` is an inventory and bounded scratch-cleanup command, not a transaction
history rewriter:

```text
python3 references/lineage-v4.py gc --root . --inventory-only
python3 references/lineage-v4.py gc --root . --settlement-retention-seconds <seconds>
```

Its deterministic output lists each local immutable transaction ref and every
settlement intent/receipt state. The default command may remove only
caller-owned `.review-lineage/pending` staging; it never removes a transaction
ref, legacy event byte, cutover marker, or remote object. The inventory marks
a byte-for-byte redundant non-marker ref as `orphaned`; a reachable,
unreadable, conflicting, or marker-bearing ref is never removable.

The local summary has the fixed counters `total`, `reachable`, `orphaned`,
`unreadable`, and `conflicting`. `gc --inventory-only --remote
<declared-remote>` additionally reports `remote_only_transactions`. Those
rows are observations, never local deletion targets: a removal preflight for
one fails before mutation because no exact local ref/object pair exists.

For an orphaned row, the only exposed route is a non-mutating preflight:

```text
python3 references/lineage-v4.py gc --root . \
  --removal-preflight <ref> --expected-object <object-id> \
  --confirm-removal <ref>@<object-id> --remote <declared-remote>
```

It proves the exact ref/object pair, unchanged graph projection, current write
ownership, and the same object at the declared remote, then reports
`mutation: not_performed`. There is deliberately no generic ref-prune or
delete route in `gc`: the actual compare-and-delete is the separately
authorized maintenance command below, which repeats this exact preflight
immediately before it changes a ref.

```text
python3 references/lineage-v4.py sidecar-remove-transaction --root . \
  --ref <ref> --expected-object <object-id> \
  --confirm-removal <ref>@<object-id> --remote <declared-remote>
```

It deletes through Git's native compare-and-delete (`update-ref -d` with the
expected object), so a ref that moved or vanished after the preflight is
refused with `SIDECAR_GC_REMOVAL_RACE_LOST` rather than removed. One exact
ref, one exact object, stated twice; never a namespace, wildcard, or reachable
transaction, and the declared remote must still retain the exact object so the
deleted bytes stay recoverable.

`--settlement-retention-seconds` is report-only: it lists exact
`cleanup_candidates` but never unlinks a metadata file by itself. A deletion
requires every candidate to be named explicitly, in lexical order, and then
repeated verbatim in the confirmation:

```text
python3 references/lineage-v4.py gc --root . \
  --settlement-retention-seconds <seconds> \
  --prune-settlement-target intent:<name>.json:sha256:<intent-digest> \
  --prune-settlement-target receipt:<name>.json:sha256:<intent-digest> \
  --confirm-settlement-prune 'intent:<name>.json:sha256:<intent-digest>,receipt:<name>.json:sha256:<intent-digest>'
```

The target flags must form a sorted, duplicate-free exact list; wildcards,
directories and inferred selection are rejected. The command first proves a
complete graph, the age threshold and the current file identity, and only the
primary worktree (or a currently authorized handoff) may pass that preflight.
Eligible records are published metadata, a retained receipt whose intent is
already published, or a conclusively stale intent; prepared, pending,
orphaned, mismatched, invalid and unproven metadata remain protected. Repeating
the same exact confirmed request after its unlink is an idempotent no-op, not a
broader re-scan.

Intent and receipt writers serialize with this cleanup through a common-dir
metadata lock. A prepared intent stays protected while any registered linked
worktree remains at its pinned base or a valid direct finalization child. The
cleanup rechecks both ownership and file identity immediately before unlinking
each explicitly confirmed target.

## A ledger this toolkit's code cannot read

A ledger written by an earlier generation of this contract can be structurally
intact yet unreadable by the current code. A descendant event cannot make a
malformed ancestor true. Do **not** edit old event files, append a retroactive
proof, manufacture a run or receipt, mark a case resolved, or pass its guide or
attempt to a normal continuation.

The archived world is reached through git history, not through live code. This
repository performed exactly one such cutover, on 2026-07-31: the complete
snapshot-manifest-era graph — 945 events, 248 cases, `lint` complete at its last
frontier — moved byte-for-byte to `.review-lineage-archive/20260731-v4/` with a
tombstone receipt, and its 95 active cases were exported to
`docs/lineage-backlog-20260731.md`. That archive is readable with the
pre-cutover toolkit at tag `v1.32.0`; the contract it was written under is
beside it as `lineage-v4-contract.md`. It carries no live graph authority, is
never repaired in place, and its work re-enters a graph only through a new
review or proposal ingest against the fresh root.

The lesson generalizes: **archive and start a real current root review**, never
mass-import cases from an unreadable ledger. `history_incomplete: true` is the
only bridge, it is one case at a time inside an otherwise valid graph, and it
cannot become `verified_resolved` until a verification event carries
`legacy_reconciled: true`.

There is no command for this **archive → fresh-root** cutover. It is a
deliberate, operator-confirmed move of a directory plus a written tombstone,
and the fresh root then starts from git-bound ordinary ingress:
`ingest-review → impl-guide → start-impl → impl-verify`.

Do not confuse that archival recovery with a readable storage migration. A
complete readable legacy event directory may be imported byte-for-byte once by
the explicit `sidecar-migrate --write-cutover-marker` procedure, then published
and fetched as the immutable Git-ref sidecar. The legacy files remain read-only.
An unreadable, partial, or mismatched ledger is not eligible for that migration
and follows the archive route above.
