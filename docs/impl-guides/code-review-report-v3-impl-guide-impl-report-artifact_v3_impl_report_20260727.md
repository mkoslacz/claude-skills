# Implementation Report — code-review-report-v3-impl-guide

# Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide / attempt:** `artifact_v3_plan_20260727` @ `sha256:1de9b28390499d6332ed539182a4daf76b5852cff5656c1838c05fdebe17e70e`, producing run `run_v3_planning_20260727`. Seven attempts, all of this guide: `attempt_v3_wsa_20260727` (5 cases), `attempt_v3_wsb_20260727` (3), `attempt_v3_wsc_20260727` (1), `attempt_v3_wsd_20260727` (1), `attempt_v3_wse_20260727` (1), `attempt_v3_wsf_20260727` (2), `attempt_v3_wsg_20260727` (7 — the deferred cross-file DoD). Union of attempt case scopes = all 13 guide cases; **outstanding: none**
- **Base / expected / result refs:** `repo_claude_skills`/`toolkit`. Session start `sha256:535dcf54…` → movement `sha256:21604f70…` → Round 1 integration `sha256:12aade7a…` → Rounds 2–3 integration `sha256:0178023d0e031ca98cec2a067054bc583efac5be06899ae4e4b89499cd1b2e58`
- **Graph frontier:** `evt_round23_integration`; 34 events, 8 artifacts, 8 runs, 13 cases, 22 observations, 7 attempts, 0 errors, 0 warnings
- **Work state:** `implemented` on all seven attempts; **integration state:** `cherry-picked`
- **Integration proof:** Round 1 — `run_round1_integration_20260727` / `artifact_round1_integration_receipt_20260727` @ `sha256:aec5c3421eac4e4deeab4f565d79cbbb507d1181c9775acc44448e0ca213aa8b`. Rounds 2–3 — `run_round23_integration_20260727` / `artifact_round23_integration_receipt_20260727` @ `sha256:454011f175e4517f1549e253d26711f981b1f727b12e2aa043bdf821e8ba85a8`. Both appended through `record-integration`, which re-read each receipt's raw bytes immediately before the head moved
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

## Follow-up
- Run `/impl-verify` in a **new session** with: guide `artifact_v3_plan_20260727` @ `sha256:1de9b283…`, run `run_v3_planning_20260727`, all seven attempt IDs, all 13 case IDs, verified ref set `sha256:0178023d0e031ca98cec2a067054bc583efac5be06899ae4e4b89499cd1b2e58`, graph frontier `evt_round23_integration`. It is the only skill that can move any of these thirteen to `verified_resolved`, and nine of them have now been waiting two audits and one implementation round for it.
- Then `/redo-code-review` against `artifact_code_review_20260727_v3` to measure the delta — 75 new tests and six changed modules is a large enough round to warrant it.
