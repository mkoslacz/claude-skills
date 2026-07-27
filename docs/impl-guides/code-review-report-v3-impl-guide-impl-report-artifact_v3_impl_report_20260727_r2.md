# Implementation Report — code-review-report-v3-impl-guide (revision 2)

**Supersedes** `artifact_v3_impl_report_20260727` @ `sha256:25341fdc316a2319ce8ab7f0313b08e2e825e2a8e764de17a44012fe86b97541`, which stays registered and immutable. This revision adds `## Process findings from executing this guide — for verification`: fifteen defects in the toolkit that running `/start-impl` from this repository against this repository demonstrated. Nothing else changed — the implementation result, refs, deviations and boundary are identical.

# Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide / attempt:** `artifact_v3_plan_20260727` @ `sha256:1de9b28390499d6332ed539182a4daf76b5852cff5656c1838c05fdebe17e70e`, producing run `run_v3_planning_20260727`. Seven attempts, all of this guide: `attempt_v3_wsa_20260727` (5 cases), `attempt_v3_wsb_20260727` (3), `attempt_v3_wsc_20260727` (1), `attempt_v3_wsd_20260727` (1), `attempt_v3_wse_20260727` (1), `attempt_v3_wsf_20260727` (2), `attempt_v3_wsg_20260727` (7 — the deferred cross-file DoD). Union of attempt case scopes = all 13 guide cases; **outstanding: none**
- **Base / expected / result refs:** `repo_claude_skills`/`toolkit`. Session start `sha256:535dcf54…` → movement `sha256:21604f70…` → Round 1 integration `sha256:12aade7a…` → Rounds 2–3 integration `sha256:0178023d0e031ca98cec2a067054bc583efac5be06899ae4e4b89499cd1b2e58`
- **Graph frontier:** `evt_round23_integration`; 34 events, 8 artifacts, 8 runs, 13 cases, 22 observations, 7 attempts, 0 errors, 0 warnings
- **Work state:** `implemented` on all seven attempts; **integration state:** `cherry-picked`
- **Integration proof:** Round 1 — `run_round1_integration_20260727` / `artifact_round1_integration_receipt_20260727` @ `sha256:aec5c3421eac4e4deeab4f565d79cbbb507d1181c9775acc44448e0ca213aa8b`. Rounds 2–3 — `run_round23_integration_20260727` / `artifact_round23_integration_receipt_20260727` @ `sha256:454011f175e4517f1549e253d26711f981b1f727b12e2aa043bdf821e8ba85a8`. Both appended through `record-integration`, which re-read each receipt's raw bytes immediately before the head moved
- **This artifact:** `artifact_v3_impl_report_20260727_r2`, superseding `artifact_v3_impl_report_20260727`. `/impl-verify` should resolve **this** ID; the superseded one carries the same result without the process findings
- **Evidence/release boundary:** `unverified`. Not merged to any upstream, not pushed, not deployed, not live-verified. Never infer live state.

**Correction to an immutable receipt.** `artifact_round23_integration_receipt_20260727`
states its `case_ids` covers "ten of the thirteen". It is **nine**: attempts E
and G both name `case_373ae0f84de280040b83386e`, so the union is 9 distinct
cases, which is what the event carries. The receipt is registered by digest and
is not editable; this is the correction of record.

## Semantic retrieval
- **Semantic summary:** First implementation round ever executed against this project's own review lineage graph — thirteen cases open across two audits with zero attempts now carry seven attempts, all `implemented`/`unverified`, hardening the graph's admission boundaries (dedicated provenance writers, preflight-validated frontier carried to the CAS append, locator-to-ref binding, raw source bytes re-read before merge, unioned snapshot exclusions) and adding `project-cases`, the read path four blocked report columns depended on; suite 68 → 143, nothing merged upstream, nothing verified.
- **Delivery state:** implemented. Not `verified`, not `merged` upstream, not `deployed`. The fresh verification belongs to `/impl-verify`.
- **Provenance:** guide `docs/impl-guides/code-review-report-v3-impl-guide-artifact_v3_plan_20260727.md` @ `sha256:1de9b283…`; changes `567255a..fde0aba` on `main` (10 commits); verification `python3 -m unittest discover -s tests -t .` → 143 OK, `python3 references/lineage-v4.py lint --root .` → complete, `./install.sh` → exit 0, `snapshot` + `verify-snapshot` → complete at 134 files, `[ -L {skill}/references ]` → 16/16.
- **Live/deployment boundary:** committed on local `main`, not pushed, not deployed
- **Retrieval terms:** lineage graph admission hardening, dedicated provenance event writer, preflight frontier carried to CAS append, read-only case projection command, out-of-pipeline movement record, exclusive file ownership deferral, attemptless integration coverage

## Summary
- **Source guide:** `docs/impl-guides/code-review-report-v3-impl-guide-artifact_v3_plan_20260727.md`
- **Source report:** `docs/audits/code-review-report-v3.md`
- **Toolkit version:** 1.15.0 (bumped from 1.14.0 this round, operator-approved)
- **Baseline tests:** 68
- **Final tests:** 143 (+75 new)
- **Branch coverage (changed files):** N/A — no coverage tooling exists in this repo
- **Mutation score (changed files):** N/A — no mutation tooling exists in this repo
- **Total cards:** 13 | ✅ 13 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** IMPL-3 was split across two workstreams by file ownership rather than merged — its ingress half in Workstream A, its CLI half inside IMPL-8. No two cards were implemented as one fix; the guide had already scoped them apart.

## Results

| IMPL | Title | Status | Root cause | Fix level | Files changed | New tests | Notes |
|------|-------|--------|------------|-----------|---------------|-----------|-------|
| IMPL-1 | Carry the preflight-validated frontier into the CAS append | ✅ | Ingress validated a frontier then discarded it and re-read heads from disk; `StaleGraphHead` subclasses `GraphError`, so even a real CAS failure surfaced as `invalid` | inline+warning (2 occ.) | `lineage/ingress.py` | 3 | DoD 5/6 — "single locked transaction" delivered as a CAS property; an outer lock self-deadlocks |
| IMPL-2 | Validate every case operation before any write | ✅ | Pure ordering: `init_ledger()` ran before `_prepare_case_operations()` | inline (1 occ.) | `lineage/ingress.py` | 3 | Decided: an empty-but-valid finding list is legal |
| IMPL-3 | Require an explicit graph frontier at every entry point | ✅ | Entry point invented the assertion the preflight demanded | inline (2 sites, 2 workstreams) | `lineage/ingress.py`, `lineage/cli.py` | 4 | Pinned by an `inspect.signature` assertion — behaviour alone cannot distinguish "required" from "defaults to GENESIS" |
| IMPL-4 | Bind the document locator to the admitted snapshot ref | ✅ | Syntax check with nothing binding the locator to the ref set being admitted | shared mechanism (4 occ.) | `lineage/locator.py` (new), `lineage/ingress.py`, `references/lineage-v4.md` | 3 | DoD 4/5 — `model.py:509` and `legacy_bootstrap.py` still call the bare check |
| IMPL-5 | Verify raw source bytes immediately before merge | ✅ | Merge compared a declared digest to a recorded one — two claims, neither the bytes | inline (1 occ.) | `lineage/ingress.py`, `merge-reviews/SKILL.md`, `references/lineage-v4.md` | 3 | Absent source file is `unavailable`, no opt-out. Broke two unowned test files |
| IMPL-6 | Narrow the generic writer to ordinary lifecycle events | ✅ | The boundary was never finished: one refusal existed because it was the only one anybody routed. No criterion existed | shared mechanism (7 types) | `lineage/model.py`, `lineage/cli.py`, `references/lineage-v4.md` | 6 | DoD 6/7 at agent hand-off, 7/7 after Round 3. **Deviation: refusal sits in `append_lifecycle_event`, not `append_event`** |
| IMPL-7 | Allow an empty `case_ids` for an attemptless movement record | ✅ | A rule written for integrations carrying attempts applied to one that repairs nothing | inline (1 occ.) | `lineage/model.py`, `references/lineage-v4.md` | 2 | `evt_movement_20260727_integration` stays immutable under the old rule |
| IMPL-8 | Atomic, structured snapshot manifest write | ✅ | A hand-rolled `write_text` where the module next door owned a durable atomic writer | shared mechanism (2 occ.) | `lineage/cli.py`, `lineage/model.py` | 2 | Also moved `mkdir` inside the guarded block — a parent-is-a-file target escaped as a traceback |
| IMPL-9 | Union caller exclusions with the immutable defaults | ✅ | Caller value replaced a mandatory default instead of extending it | inline (1 occ.) | `lineage/snapshot.py`, `references/lineage-v4.md`, `impl-verify/SKILL.md` | 3 | `__pycache__` added to defaults; docstring states the no-route rule |
| IMPL-10 | State one executable artifact finalization order | ✅ | The order was never written down once, so three copies drifted independently | shared mechanism (4 occ.) | `references/lineage-v4.md`, `impl-guide/SKILL.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md` | 7 | Old order proven non-executable on a scratch ledger: `MISSING_REF:run:…`, exit 13 |
| IMPL-11 | Add the read-only case projection command | ✅ | Recorded state with no read path | shared mechanism (4+ consumers) | `lineage/projection.py` (new), `lineage/cli.py`, 3 review SKILL.md, `impl-verify/SKILL.md`, `references/goal-loop.md`, `references/lineage-v4.md` | 17 | A fifth consumer found: `references/goal-loop.md`'s case-exhaustion guardrail |
| IMPL-12 | Pin the routing preflight and movement contract | ✅ | Coverage allocated by when tests were written, not by what carries weight | new test file | `tests/test_lineage_v4_routing_contract.py` (new) | 19 | Negative check run for real: 6 mutations, all caught, each naming the skill or state |
| IMPL-13 | Cover the attemptless integration path end to end | ✅ | The documented movement route, exercised twice for real, had no test | same test file | `tests/test_lineage_v4_routing_contract.py` | 6 | Asserts the post-IMPL-7 rule; drives the real CLI including `record-integration` |

Fix level: inline (1 occ.) | inline+warning (2 occ.) | shared mechanism (3+ occ.)

## Architectural changes

**A stated authority criterion, not a longer if-statement.** IMPL-6's durable
output is the rule that decides which events need a dedicated writer: an event
type is provenance-establishing when it makes something outside the event log
authoritative inside it **and** there is a check on that outside thing the graph
provably cannot run, because projection sees only events. The second clause is
what makes it operational rather than taste — a dedicated writer exists to run
exactly that missing check immediately before the CAS append. Seven types are
refused by name; two (`repository_component_registered`, `release_recorded`)
satisfy the first clause and not the second and are recorded as unguarded
imports rather than silently reclassified.

**`lineage/locator.py`** — one canonical document-locator parser plus binding.
It calls the existing `validate_document_ref` for grammar, so the syntax stays
defined once, and adds the ref-set binding on top. It exists as a module because
the call has four sites across three modules; two are migrated, and the module
is where the other two migrate to.

**`lineage/projection.py`** — the graph's read path. Read-only, no writer lock,
`load_graph` only. Ordering comes from `Graph.topological_order` rather than
list position in `case["observations"]`, because `_merge_case_state` concatenates
parallel parents in parent order — the two agree until two branches are joined,
which is exactly when "earliest" would start lying.

**`record-integration`** — a new CLI writer, and the movement route now runs
through it. This changed a procedure this very session had already executed
twice through the generic `append`; the reference, `start-impl/SKILL.md` and one
contract assertion were all updated to the route the code now permits.

## Warnings

- **Two atomic-JSON-write implementations.** Shared `write_atomic_json` in `lineage/model.py` and a private copy in `lineage/legacy_bootstrap.py` — same temp/fsync/replace shape, different error vocabulary. Consolidating it would have been behaviour-preserving cleanup riding along with a writer-authority change. Card next round.
- **`StaleGraphHead` ordering.** It subclasses `GraphError`, so any `except GraphError` not preceded by `except StaleGraphHead` reports a CAS failure as `invalid`. Fixed at the two `ingress.py` sites; `legacy_bootstrap.py` unchecked.
- **The "field the caller must state" check is inline in `lineage/cli.py` for `ingest-review` only.** A third entry point needing it should extract rather than copy — two is the limit.
- **`validate_document_ref` still called bare** at `lineage/model.py:509` and in `lineage/legacy_bootstrap.py`. IMPL-4's "one parser everywhere" holds for ingress only.

## CLAUDE.md Changes Made

- **Known Issues rewritten in full.** All thirteen cases remain listed and open, each annotated with its attempt ID and `implemented / unverified`, with a header stating plainly that implemented is not fixed and that `project-cases` — not this file — is where attempt history is read.
- **Four new non-case findings added:** the snapshot swallowing agent worktrees (738 files vs 128); worktree agents receiving a stale base; `case["events"]` declared and never written; `cli.py`'s bare `lint` fall-through for an unregistered subcommand. Plus the two write-path warnings above.
- **The CLAUDE.md-invalidates-its-own-snapshot entry updated** from "demonstrated during the v3 audit" to demonstrated twice, with the cost named: it is what forced this session's opening movement record. The remedy recorded is ordering — write CLAUDE.md before the snapshot the integration will pin, which is what this round did.
- **Current State:** the writer/read-path model, and `lineage/` described as six modules with 143 tests.
- **Gotchas:** the routing contract test added to the exact-string list; a new entry on pinned-sentence-versus-changed-behaviour collisions and which side wins.
- **Tool & Workflow Notes:** three new entries — cherry-pick needs a committed base, exclusive file ownership defers work rather than removing it, and the orchestrator owns the files no workstream claimed.

## Deviations from plan

1. **IMPL-6's refusal layer.** The card and report locate it in `append_event` (`lineage/model.py:2123-2124`); it was implemented in `append_lifecycle_event`, which the CLI `append` routes to. Refusing inside `append_event` breaks roughly 60 of the 68 baseline tests across five files that workstream did not own, because `tests/lineage_test_support.py` builds `repository_registered`, `artifact_registered` and `integration_recorded` through it. The refusal covers the operator-facing surface the finding's own demonstrated exploit used. **Whether that satisfies the finding is `/impl-verify`'s call, not this report's.**
2. **IMPL-1's single locked transaction** delivered as a CAS property rather than one lock, with the deadlock demonstrated rather than argued: `init_ledger` and `_append_event` each take `flock` on their own descriptors, and a second `flock(LOCK_EX)` on the same path in the same process blocks forever.
3. **IMPL-4's "one parser everywhere"** is true for ingress only; the two remaining sites are in files no workstream owned this round.
4. **Workstream G was not in the plan.** The execution plan's Round 3 was "apply the paragraphs Rounds 1–2 deferred to D's file". Attempts A–D were already `implemented` and integrated by then, and `implemented` has no onward transition, so that work had nowhere to be recorded. It became a seventh attempt with its own hypothesis over the seven affected cases — a real attempt, not bookkeeping, and deliberately not a movement record.
5. **One contract assertion corrected rather than preserved.** IMPL-12 pinned the movement procedure's step-3 sentence; IMPL-6 made that sentence false. The assertion was updated to the true one.

## Failed / skipped cards

None. All thirteen cards implemented.

## Out-of-scope work this round required

- **A movement record before any code could be written.** `/start-impl`'s preflight opened on `STALE_CODE_HEAD`: the v3 review's POST-REPORT step had written CLAUDE.md after its own ingest pinned the tree, so the graph's head described a tree that no longer existed. Recorded as `evt_movement_claudemd_20260727_integration` (attemptless `manual_hotfix`), operator-approved. Its `case_ids` names `case_dd63e4b49cd1fd1df53548cf` — the case that documents the very constraint forcing a non-empty value — because no case's files had moved. IMPL-7, landed this round, removes that constraint.
- **Committing 25 files of pre-existing uncommitted work** (`567255a`) so the agents' commits had a real three-way base. Without it `git cherry-pick` refuses outright, and file-copying would have silently overwritten ~300 lines of the 1.14.0 routing contract.
- **Two one-line patches to unowned test files** (`tests/test_lineage_v4_merge.py`, `tests/test_lineage_v4_e2e.py`) for IMPL-5's mandatory `source_file`.
- **Removing agent worktrees before every snapshot.** Not hygiene: leaving them in recorded four nested repository copies as the audited head.

## Suggested Memory Updates

### Feedback
- **Ceremony that produces a wrong record is worse than no record.** Across this round three graph decisions were resolved by asking what the event would *mean* rather than what would validate: one attempt per workstream instead of one per guide (so one failing card cannot burn the hypothesis for twelve working ones), a seventh attempt for deferred work instead of a movement record (movement must never stand in for work), and a correction-of-record for an immutable receipt instead of editing the file. Each cost more steps than the alternative. **Why:** the operator's stated filter is trzeba/warto/masturbacja, and all three passed as *trzeba* on the same test — would a later reader be misled by the cheaper version. **How to apply:** when a lineage or audit record can be produced two ways, choose by what a stranger would conclude from it in six months, not by step count; state the reasoning in the record itself.

## Process findings from executing this guide — for verification

`/start-impl` was run from this repository against this repository, so the
toolkit was simultaneously the tool and the subject. Everything below is a
defect in the toolkit that this run **demonstrated**, not a hypothesis about it.
Each item is something the run had to work around, invent, or discover from the
code because no skill or contract stated it.

These are inputs to `/impl-verify` and then to the next `/impl-guide`. They are
deliberately not cards in this guide and not lineage cases: they were found by
running the pipeline, and the review that observes them has not happened yet.
`PROC-` IDs are report-local, exactly as `IMPL-`/`CR-` keys are.

Ordering is by what would break the next run soonest, not by how much text each
takes.

### PROC-1 — `start-impl` assumes one attempt per run; the anti-loop guard makes that wrong — critical

`start-impl/SKILL.md` names a single `attempt_id` throughout: the preflight
requires "an exact ... `attempt_id`", step 4 says "Append `attempt_started`",
and the report template's Lineage block has one `{attempt_id}` and one
base/expected/result ref triple.

One attempt over all 13 cases is not merely imprecise here, it is unsafe. The
`BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` guard compares `hypothesis_digest` +
`root_cause_digest` against prior attempts sharing any case. A single attempt
means one hypothesis for all thirteen cases, so **one failing card burns the
hypothesis for the twelve that worked** and blocks their retry. This run opened
seven attempts, one per workstream plus the deferral, and had to run seven
preflights and seven appends with no procedure describing it.

To address: state the unit of an attempt (one coherent repair strategy — in
practice one workstream), loop the preflight/append over it, and make the report
Lineage block a list.

### PROC-2 — `impl-guide` and `start-impl` disagree about what a hypothesis belongs to — critical

The guide emits a `Hypothesis ID` and digest **per card** (13 of them, each
pinned in the guide's immutable bytes). `start-impl` opens attempts, and an
attempt is per strategy. Those units do not match, so **all 13 guide hypothesis
digests went unused** — this run wrote seven fresh workstream-level hypotheses
and digested those instead. The guide's most carefully specified field was
inert.

To address: pick one unit and make both skills use it. Either `impl-guide` emits
one hypothesis per workstream (which is what its own execution plan already
groups by), or `start-impl` opens one attempt per card and accepts the retry
consequence in PROC-1.

### PROC-3 — deferred cross-file work has nowhere to be recorded — critical

Three mechanisms combine into a hole:

1. workstreams own files exclusively, so a card whose behaviour is *documented*
   in another workstream's file can only report the required text;
2. the round-level integration is mandatory before the next round;
3. `allowed_transitions["implemented"]` is the empty set (`lineage/model.py`).

So once an attempt is integrated, its leftover DoD items can never be recorded
against it. `references/lineage-v4.md` alone was named by four cards across two
rounds. This run invented a seventh attempt with its own hypothesis over the
seven affected cases. That is defensible — a movement record must never stand in
for work — but it was improvised, and nothing in the skill, the contract or the
guide anticipates it.

To address: name this in `start-impl` as a normal round shape (a deferral
attempt closing the ownership fence), or stop integrating an attempt until every
DoD item it raised is applied. The second option conflicts with parallel rounds,
so the first is likely correct — but it must be a written rule, not an
invention.

### PROC-4 — the run's last snapshot is taken before its last in-scope write, reproducing the bug that blocked this very session — critical

`/start-impl` opened on `STALE_CODE_HEAD` because the v3 **review** wrote
CLAUDE.md after its own ingest pinned the tree. `start-impl` has the identical
ordering defect: the integration snapshot happens inside the per-round merge
protocol, while "Update CLAUDE.md (mandatory)", the version bump and
`CHANGELOG.md` all come afterwards in "AFTER ALL CARDS" — and all three files
are inside the audited tree.

Followed literally, the skill leaves its final recorded head describing a tree
that no longer exists, and the next skill opens on `STALE_CODE_HEAD` again. This
run avoided it by writing CLAUDE.md, `version.txt` and `CHANGELOG.md` **before**
the final snapshot. That reordering is not in the file.

To address: state that the last snapshot of a run must follow every in-scope
file write, and list which files those are. The same statement fixes the
review-skill instance of this bug, which has now been demonstrated twice.

### PROC-5 — the isolation mechanism poisons the integration snapshot — critical

`isolation: "worktree"` materializes full repository copies under
`.claude/worktrees/agent-*`. `snapshot` walks the filesystem and does not
consult the git index, so `.gitignore` does not exclude them: the first
post-round snapshot recorded **738 entries against a true 128**, four nested
repositories and their `.git` directories included, as the audited head. This is
not a generic snapshot bug — it is `/start-impl`'s own isolation choice breaking
`/start-impl`'s own integration record.

To address: add `.claude/worktrees` to `DEFAULT_EXCLUSIONS`, and have the skill
remove worktrees after each round anyway. Nothing in the skill currently says to
clean them up at all, so they also simply accumulate.

### PROC-6 — the merge protocol has an unstated precondition: a committed tree — medium

The whole "How to merge after agents complete" section assumes `git cherry-pick`
runs. It refuses outright when the working tree is dirty on the paths a pick
touches. This repository had 25 uncommitted files covering exactly those paths,
so the protocol was unusable until that state was committed — which required
asking the operator, because committing someone else's pending work on the
default branch is their call.

The fallback the skill offers instead (copy from the worktree path) is actively
dangerous here: it has no three-way merge, so it would have silently overwritten
~300 lines of uncommitted 1.14.0 contract work. Worktree agents branch from
committed `HEAD`, so the committed base is what makes a real three-way merge
possible at all.

To address: put "the working tree is committed, or the operator has decided what
to do about it" in "BEFORE YOU START", and mark the file-copy fallback as
lossy-by-construction when the main tree has uncommitted changes on the same
paths.

### PROC-7 — agent worktrees can be based on the wrong commit, and nothing checks it — medium

Both Round 2 agents received worktrees at the commit *before* Round 1 rather
than current `main`; Round 1's code was simply absent from their trees. Both
detected it themselves and fast-forwarded before writing a line. An agent that
did not check would have implemented against a tree that no longer exists and
produced a commit that cherry-picks cleanly onto contradictory code — the worst
available failure mode, because nothing looks wrong afterwards.

The skill's recovery priority (tag → hash → branch → worktree path → LOSS)
addresses a *missing* commit, never a commit from the wrong base.

To address: state the expected base commit in every agent prompt, require the
agent to verify it before starting, and have the orchestrator run
`git merge-base --is-ancestor <expected-base> <agent-commit>` before each
cherry-pick.

### PROC-8 — `evidence_digest`, `hypothesis_digest` and `root_cause_digest` have no defined content — medium

Three required immutable fields, and neither `start-impl/SKILL.md` nor
`references/lineage-v4.md` says what bytes they digest. This run invented a
convention: a finalized evidence document per round and a hypotheses document
per attempt, both under `docs/impl-guides/`, digested over their exact bytes.
The convention is reasonable and it is recorded — but a different session will
invent a different one, and then the digests are not comparable across runs,
which is the entire point of having them.

Note the consequence for the anti-loop guard specifically: it compares digests
across attempts. Two sessions with different digest conventions cannot detect a
blind retry between them.

To address: define the digest input in the contract, ideally as a named
artifact type so the digest is verifiable rather than merely asserted.

### PROC-9 — `start-impl` step 8 hand-parses the event log; this round built the command that replaces it — medium

Step 8 of "BEFORE YOU START" instructs reading "the content-addressed event
files under `.review-lineage/v4/events`" to collect prior attempt history per
case. That is exactly what IMPL-11's `project-cases` now returns, including
`attempt_count` and each attempt's `hypothesis_digest` / `root_cause_digest` /
`evidence_state` — the precise fields the "known dead ends" briefing needs.

To address: replace the hand-parsing instruction with
`project-cases --root . --case-id {case_id}`. The same substitution is already
made in `impl-verify` and `goal-loop.md`; `start-impl` was missed because its
step reads events for a different purpose.

### PROC-10 — the integration event's `case_ids` rule is undocumented, and this run got it wrong in an immutable receipt — medium

`_apply_integration` requires `case_ids` to equal **exactly** the union of the
attached attempts' case scopes (`INTEGRATION_CASE_SCOPE_MISMATCH`). Neither the
skill nor the contract states it; it was found by reading the model. Worse, the
Rounds 2–3 receipt was authored before the union was computed and claims "ten of
the thirteen" where the event carries nine — attempts E and G share one case.
The receipt is registered by digest and cannot be corrected; the correction
lives in this report's Lineage block.

To address: state the rule in the skill's integration step, and order it
explicitly — compute the union first, then write the receipt that describes it.

### PROC-11 — the report template cannot express a multi-round run — medium

The template's Lineage block holds one attempt, one base/expected/result ref
triple and one integration proof. This run had seven attempts, four distinct
code heads, two integrations plus a movement record, and two evidence documents.
Everything above the `## Summary` line in this report is improvised structure.

To address: make the block repeatable per attempt and per integration, and give
the movement record a named slot — it is a routing append every skill may make,
so every report may need to mention one.

### PROC-12 — agents are asked to run `lint`, which is meaningless inside a worktree — low

Each agent prompt inherited an instruction to confirm
`lint --root .` returns `complete`. In a worktree the ledger is either absent or
a stale copy: two agents dutifully reported `complete` against a 5-event,
9-case ledger that had nothing to do with the 27-event ledger in the main
checkout. The check cost tokens and proved nothing.

To address: `lint` is an orchestrator check. Agents should be told the ledger is
not theirs and not to run it.

### PROC-13 — the quality feedback loop reads as if tooling exists — low

Step 5 mandates a coverage run, a <30s target and profiling the slowest tests.
This repository has no coverage, mutation, lint or package tooling at all; the
fallback hierarchy does permit "neither → skip", but the section's shape made it
necessary to write an explicit "tier 1 only, do not invent one, do not add a
dependency" paragraph into all six agent prompts by hand.

To address: detect the available tier once in "BEFORE YOU START", state it, and
carry it into the agent prompt template rather than having each orchestrator
re-derive and re-explain it.

### PROC-14 — the attempt lifecycle is not interleaved with rounds in the procedure — low

`attempt_started` requires `expected_head_set == current_refs`, and the
round-level integration advances `current_refs`. Therefore a later round's
attempts must be opened **after** the previous round's integration, not
alongside the earlier ones. "How to launch a round" describes agents, merges and
commits, and never mentions when attempts come into existence.

To address: put the attempt open/progress/integrate cycle into the round
procedure explicitly.

### PROC-15 — process findings must be collected before the report is finalized — low

The report is registered from finalized bytes, so it is immutable the moment it
is bound. Any insight arriving afterwards — including this entire section —
requires a superseding artifact. That is correct by design and should not
change, but the skill's ordering ("Implementation report and lineage postflight"
last) gives no cue to gather process observations first.

To address: add a "collect process findings" step before finalization, listing
what to capture: workarounds, invented conventions, rules discovered from code,
and anything an agent reported that no card covered.

### Mechanisms this run validated — do not "fix" these

Recorded so the next iteration does not treat them as suspects:

- **Tag anchoring works.** All six agent commits were recovered through
  `impl-save/{letter}`; no worktree loss occurred, and the stale-tag sweep at
  run start found nothing to clear.
- **Exclusive file ownership prevented every file collision.** Six agents, zero
  overlapping edits. Its cost is PROC-3, not a collision.
- **The exact-string contract tests earned their keep.** They caught a real
  cross-workstream contradiction — IMPL-12 pinned the movement procedure's
  step-3 sentence while IMPL-6 made it false — that no reviewer would have
  noticed by reading either diff alone.
- **Confirming only what costs something held up.** Three operator questions in
  a session with roughly forty tool-driven decisions: the movement append, the
  merge strategy, the version bump. Each changed what happened next.


## Follow-up
- Run `/impl-verify` in a **new session** with: guide `artifact_v3_plan_20260727` @ `sha256:1de9b283…`, run `run_v3_planning_20260727`, all seven attempt IDs, all 13 case IDs, verified ref set `sha256:0178023d0e031ca98cec2a067054bc583efac5be06899ae4e4b89499cd1b2e58`, graph frontier `evt_round23_integration`. It is the only skill that can move any of these thirteen to `verified_resolved`, and nine of them have now been waiting two audits and one implementation round for it.
- Carry the `PROC-` findings above into that verification's output, then into the next `/impl-guide`. Five are critical and four of those (PROC-1, PROC-2, PROC-3, PROC-4) are contradictions **between** skills or between a skill and the contract — they cannot be fixed inside one file, so they need planning rather than a spot edit.
- Then `/redo-code-review` against `artifact_code_review_20260727_v3` to measure the delta — 75 new tests and six changed modules is a large enough round to warrant it.
