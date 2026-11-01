# Implementation guide — 16.11.0: the project work root, a wrap-up sweep and a wrap-up question at every cycle end, and four consumer repairs

**Toolkit version:** 16.10.0
**Source:** `docs/audits/pragmatic-review-report-v38.md`, `docs/audits/pragmatic-review-report-v37.md`, `docs/audits/operator-findings-20261101-0941-learning-ingest.md`
**Generated:** 2026-11-01 09:50 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261101-0950.md`
**Acceptance sweep:** none

## Subject history and triage

Mateusz's mandate of 2026-11-01 opens 16.11.0. Every worktree, clone and temporary directory is created inside the project directory, "nie obok, nie w tempie". Every finished cycle offers `/session-wrap-up` as a yes/no question. `/session-wrap-up` finds the clones, temporary directories and worktrees nobody needs any more and removes them. The evidence roots move into the project too, as one ignored Plumbrule temporary directory. The remaining consumer reports of the last three days ride along. The three ordered roots are:
- `docs/audits/pragmatic-review-report-v38.md` (`CR-01`..`CR-05`), the first source;
- `docs/audits/pragmatic-review-report-v37.md` (`CR-01`..`CR-05`), admitted as root 2 by `docs/audits/operator-decisions-20261101-0946-c21-cycle-delegation-and-admission.md#G-144`;
- `docs/audits/operator-findings-20261101-0941-learning-ingest.md` (`OP-01`), admitted as root 3 by `#G-145`.

The severity filter is `low`, so all eleven findings clear it, and each becomes one card, numbered in root order: IMPL-1..IMPL-5 plan v38 `CR-01`..`CR-05`, IMPL-6..IMPL-10 plan v37 `CR-01`..`CR-05`, and IMPL-11 plans `OP-01`. `python3 references/finding_guard.py open --root .` at the guide base lists 67 refs: these eleven and 56 others. None of the 56 is a persisting recurrence of these subjects. The nearest neighbours, `docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md#OP-01` and `#OP-02` and their verification's `#IV-01`, concern the managed probe child's temporary root, which both roots keep outside the work root by recorded constraint. This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row. The decisions it relies on are already committed (`## Triage notes`).

Mateusz's standing directions are "nie pytaj tylko działaj" and "Bez efektu produkcyjnego nie ma zmiany". So every card's Definition of Done ends in the production effect its finding's `Read how` measures at the round's result commit, and each card's new test fails against the guide base, so reverting the fix turns a named test red.

Evidence. Every planning reading, its script and its output are under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-20261101/readings/planner/` (P), inside this project's own work root:
- `P/SHA256SUMS` (SHA-256 `dacca8a5e6fc7911ed748f0386c6fef31693189303865b0dd40515c05f60c6c6`) pins 23 files;
- `P/guide-time/SHA256SUMS` (SHA-256 `d3be0a6d48c72969626250d1d0c1047e17ca99dde6a19680a25c2833c1737694`) pins the eleven source readings re-run at the guide base;
- `shasum -a 256 -c` reads every file `OK` in both.

All were measured at the guide base `d8cd1952d225fdd9e43d73f19af63d087deb3cc5`, on this host's live repository registry and evidence roots. Every reading was read-only except inside disposable directories under P: the clone `P/toolkit-clone` and the reproduction's fixture repositories `P/one-card-base-*`. Each card cites the readings its Context asserts.

Attempted cycles, derived per subject from the lineage. An attempted cycle wrote a card, executed it, recorded an outcome, and the subject still did not close.

| Subject | Earlier cycle that named it | Card ref and recorded outcome | Attempted |
|---|---|---|---|
| v38 `CR-01`, the one-card-base jump | `2c12019a` (2026-10-23, IMPL-5 of the 16.7.0 delivery) wrote the jump for two different card bases; v37 priced the single-base case as kept | that card converged; no card planned a single-base guard; fresh | 0 |
| v38 `CR-02`, one work root for checkouts, clones and scratch | none; the harness's `.claude/worktrees/` is the only in-project precedent | not attempted | 0 |
| v38 `CR-03`, evidence and wave runs in the project | `8bc7727b` (2026-10-23, IMPL-8) built `tools/evidence_retention.py` and its default roots; that guide's 13 cards were verified | converged; no card moved a root; fresh | 0 |
| v38 `CR-04`, the wrap-up question | none | not attempted | 0 |
| v38 `CR-05`, the wrap-up sweep | `evidence_retention.py` (16.7.0) and `codex_wave.py close --prune` (`c86d9a42`, 2026-09-06) each converged | no card planned a sweep at session end; fresh | 0 |
| v37 `CR-01`, an act across a context continuation | `e3aa3e09` (2026-10-08) bound the act to one invocation; `545b2a81` (2026-10-09) added the session binding and `test_a_reused_invocation_id_needs_a_new_act` | converged; no card planned a continuation; fresh | 0 |
| v37 `CR-02`, an outcome gap over inline repairs | `c765c208` (2026-10-28, 16.9.0 part 2, IMPL-15) derived the gaps; `744cbdc8` (2026-10-30) built inline repair | both converged; no card planned inline gaps; fresh | 0 |
| v37 `CR-03`, harness branches and outside worktrees | `c86d9a42` built the pruning rule | converged; it was never run as routine; fresh | 0 |
| v37 `CR-04`, `review-cycle/SKILL.md` payload room | `787f53a7` (2026-09-07) raised the target to 48,000 B (`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-04`) | converged; fresh | 0 |
| v37 `CR-05`, `outside the repository` in two scratch lines | `35d62512` (2026-09-28) wrote the clause | never carded; fresh | 0 |
| `OP-01`, the missing-accounting refusal | `1bd87c5e` (2026-10-02) wrote the message | never carded; fresh | 0 |

No subject reaches three attempted cycles, or two attempted cycles that each ended with a fresh finding, so the non-converging gate does not fire. Every earlier cycle listed changed tool or test files, so no subject has a paperwork cycle.

Tiers. Ten cards are `standard` or `economy`. None repeats a card that recorded `failed` or `partial`.
- IMPL-1 and IMPL-11 are `economy`: one condition or one message string plus one test, each in two files, revert-checkable, and leaving no design choice.
- IMPL-4, IMPL-8 and IMPL-10 are economy-sized, but each shares an agent with `standard` cards, and an agent carries one tier. Under `docs/audits/operator-decisions-20261101-0946-c21-cycle-delegation-and-admission.md#X-08` both tiers run on the same Codex Luna pair at `max`, so the uplift costs nothing.
- IMPL-3, IMPL-5, IMPL-6, IMPL-7 and IMPL-9 are `standard`.

IMPL-2 is `high` for one named architectural reason that no other card shares. It creates the shared work-root resolver that IMPL-3, IMPL-5 and IMPL-10 consume. It also rewrites the protected-output boundary, `tools/protected_workspace.py` `assert_external_paths`, which four protected callers read: the protected workspace's evidence, the protected Codex launch outputs, the terminal owner's outputs and the not-read recovery directory. The rewrite makes that boundary admit exactly the excluded work root. A defect in the resolver misplaces every later run. A defect in the boundary either refuses protected launches whose evidence lives in the project, or admits a path inside a checkout that protected evidence must never touch.

Standard and economy cards run on Codex Luna (the newest release the live catalogue offers) at `max`, through the Claude Workflow delegated pipeline under `#X-08`. IMPL-2 runs natively on Claude.

Wave derivation. Agents are packed by component (union-find over card → file), then checked against the four relations Step 4 names.
- File ownership.
  - IMPL-2, IMPL-3, IMPL-5, IMPL-7, IMPL-8 and IMPL-10 form one component:
    - IMPL-2 changes `tools/evidence_retention.py` (the resolver's home), `tools/wave_driver.py`, `tools/codex_wave.py`, `tests/test_evidence_retention.py`, `tests/test_wave_driver.py` and `tests/test_codex_wave.py`;
    - IMPL-3 and IMPL-5 change `tools/evidence_retention.py` and its tests;
    - IMPL-5 changes `tools/codex_wave.py` and `session-wrap-up/SKILL.md`;
    - IMPL-7 changes `tools/wave_driver.py` and `tests/test_wave_driver.py`;
    - IMPL-10 changes `session-wrap-up/SKILL.md` and `handover/SKILL.md`;
    - IMPL-8 changes no file.
  - The component is split along its dependency edge rather than run as one `high` agent. IMPL-2 runs alone in wave 1 as Agent 1. Wave 2 holds IMPL-7 (Agent 6) and IMPL-3, IMPL-5, IMPL-10 and IMPL-8 (Agent 7), so five cards keep their own tier on the delegated route instead of paying the `high` uplift.
  - The split costs one non-final wave boundary. Since 16.9.0 that boundary runs no clone and no gate.
  - IMPL-9 and IMPL-4 share `review-cycle/SKILL.md` (Agent 4, IMPL-9 first). IMPL-1 (Agent 2), IMPL-6 (Agent 3) and IMPL-11 (Agent 5) each own files no other card touches.
- Dependency.
  - IMPL-3, IMPL-5 and IMPL-10 use IMPL-2's resolver, and IMPL-5 reads IMPL-3's default roots.
  - IMPL-8 is the first run of IMPL-5's sweep.
  - IMPL-4 is paid for by IMPL-9's bytes.
  - Every blocker sits in an earlier wave or earlier in the same agent.
- Relation 1 (a card records a measurement over another card's bytes): IMPL-9's byte bound is read over `review-cycle/SKILL.md` at the round's result commit, and only Agent 4 changes that file. IMPL-8 reads repository refs and the worktree registry, never another card's bytes.
- Relation 2 (a card extends an artifact a sibling creates this round): IMPL-9 creates `references/divergent-ledger-dispatch.md`, and no other card extends it.
- Relation 3 (a card's edit moves a value recorded elsewhere) was derived by running `CLAUDE.md`'s context-budget one-liner over every scoped Markdown path at the guide base (`P/out/context-budget-relation3.txt`):
  - `review-cycle/SKILL.md` prints `[(75437, 'delivery')]`;
  - `session-wrap-up/SKILL.md` prints `[(64181, 'memory')]`;
  - `handover/SKILL.md` prints `[(102450, 'memory')]`;
  - the new reference is cited only conditionally and reaches no invocation;
  - every other scoped path is code and lies on no invocation path.

  So `review-cycle/SKILL.md` shrinks inside an invocation of 188,563 B, which is not the delivery maximum (239,607 B, `impl-verify`), and the memory-family files grow by a few hundred bytes inside invocations far below that family's maximum (105,638 B). No ceiling binds, and the context re-record stays the integration writer's single step. `tools/skill_payload_budget.py` binds `review-cycle/SKILL.md` (47,992 B against 48,000 B), and only Agent 4 changes it.
- Relation 4 (a card whose subject exists only after a sibling's removal): none.
- No pair of Definition-of-Done claims is mutually unsatisfiable.
  - IMPL-5's and IMPL-4's new prose must not reintroduce `outside the repository`, which IMPL-10's reading counts.
  - IMPL-5's proxy count includes IMPL-10's `<scratch>` line by construction, and its DoD says so.

Wall clock, for sizing only (no card is measured against it). The baseline run spent 1,301.0 s in `tests.test_wave_driver` (IMPL-2, IMPL-7), 405.3 s in `tests.test_round_close_effect_branch` (IMPL-11), 236.2 s in `tests.test_codex_wave` and 201.5 s in `tests.test_lightweight_contract`. The legacy-root classification the first sweep repeats took 21 min 56 s (`P/legacy-list.err`).

The repository declares no whole-set acceptance command, so `**Acceptance sweep:**` is `none`. Each card's own reading and tests are its measurement.

## Triage notes

Decisions this guide relies on, already committed and cited, never restated here as decisions:
- `docs/audits/operator-decisions-20261101-0946-c21-cycle-delegation-and-admission.md#X-08`: economy and standard implementation under this session's invocation `claude-code:a4000c1a-be52-4b1c-ac49-f1bc1d215928` runs on Codex Luna at `max` through the Claude Workflow delegated pipeline. `high` stays native Claude, and protected roles stay under the delegated capability floor.
- `#G-143`: the operator permitted raising the `SKILL.md` payload limit. The first choice is moving only the conditional content of `### Divergent blocked ledger` into a conditionally cited reference, with the paragraphs chosen by the readers that pin them. The fallback, raising the target and hard cap with their pinned copies, applies only if the readers forbid the move. IMPL-9 records that they do not.
- `#G-144` and `#G-145` admit roots 2 and 3, planned in this guide. `#G-146` limits the learning ingest to the two 2026-10-31 retrospectives.

Choices the sources left to the planner, taken here and not operator decisions:
- The resolver's home. The resolver lives in `tools/evidence_retention.py` as a `root` subcommand plus two functions, not in a new tool. `review-cycle/SKILL.md`'s step table must claim every shipped `tools/*.py` (`tests/test_continuous_mode_contract.py` `step_ownership_defects`), and that file has 8 B of payload room. A step row already claims `evidence_retention.py`, which also owns the roots the sweep reads.
- IMPL-2: what "every site calls the resolver" changes. The source's sites that pick their own location change their default: `wave_driver.py`'s `--records-root`, `codex_wave.py`'s session and the protected workspace's evidence directory. The sites that derive from a caller's root follow it unchanged: writer worktrees, close-round's final clone, codex's final clone, the launch-verify target and the gap checkout. An explicit path a caller passes keeps its given location.
- IMPL-2: the protected-output boundary admits a path under a repository's work root only while that repository's `info/exclude` carries the resolver's line. Without the line the path stays refused.
- IMPL-2: `wave_driver._ignored_bytes` skips the work root. It is the one Git-based reader that counted ignored bytes into a writer's install budget.
- IMPL-3: `DEFAULT_ROOTS` stays a module attribute, because the source's reading imports it. It is resolved without writing anything. Outside a repository it holds the legacy roots only. `close` marks matching wave runs in both waves roots.
- IMPL-5: the sweep is one `sweep` subcommand of `tools/evidence_retention.py` composing the three steps the source lists. `prune` and `list` keep today's behaviour. The source's three never-touch rules become three keep reasons and one keep set, derived from the measured shapes in IMPL-5's Context. "Of closed runs" is read as follows. For a checkout inside a swept evidence run, it means that run's retention state. For any other registered worktree and every `worktree-wf_*` branch, it means the existing `prune_writers` rule: commit integrated into `main` and clean, never this session's checkout, never one a process holds open.
- IMPL-9: the two conditional paragraphs move verbatim into a new reference rather than into `references/goal-loop.md`. That file already carries a near-copy of the divergent paragraph whose clauses the reader distinguishes ("manual/direct BLOCKED" against "manual/direct refused").
- IMPL-10: the two `<scratch>` lines become one coherent edit. The clause goes, and the resolver replaces `mktemp -d`. That is v38 `CR-02`'s prose half, read by IMPL-2's DoD at the result commit.
- IMPL-11: the refusal also names the accounting schema, because the finding states the message names "neither the flag nor its schema"; its checkable outcome is the flag.

Source assumptions carried into cards:
- A-01: the planning readings under P stay byte-identical until the closing outcome.
- A-02: a Claude Code continuation transcript begins with copies of its parent's rows since the parent's last compact boundary, under its own session id. This is measured on one asystent-2 pair; IMPL-6's fixtures copy that shape.
- A-03: harness `worktree-wf_*` branches created after the first sweep by this cycle's own runs are not among the items that sweep removed (IMPL-8's DoD separates them).

## Open at planning

- Until 16.11.0 is installed:
  - this cycle's runs pass an explicit `--records-root` under this project's work root;
  - a context continuation of this session commits a new executor-act row before its next `prepare` (`#X-08`'s context);
  - an inline repair made before this cycle's closing outcome needs a hand-built gap collection.
- After IMPL-9 and IMPL-4, `review-cycle/SKILL.md` stops being the largest skill. `tools/skill_payload_budget.py`'s headroom line then names `start-impl/SKILL.md` at 47,549 B, 451 B under the target. That is pre-existing, and no card here grows it.
- The legacy-root classification the sweep repeats took 21 min 56 s of wall clock on this host (669 s user, 586 s system). It walks every byte of 36 runs (16,847 MB) and runs `git status` per checkout. A `/session-wrap-up` that sweeps the legacy roots pays this until they drain. It is a candidate toolkit defect for the coordinator's `pragmatic-review` → `add-to-cycle` route, not a card here.
- `CLAUDE.md`'s "Keep generated caches outside the repository when practical" is narrowed to linter and type-checker caches by the orchestrator at the release step (v38 `CR-03`), after `CLAUDE.md`'s readers run.
- The consumer note to asystent-2 that IMPL-6 has landed, which also drops the per-continuation D-row workaround, is a release-step message.

New shared mechanisms (Step 5) are listed under `## New Patterns This Guide Introduces`.

Outside this guide's scope, and named so their absence is not read as completion:
- the 56 other refs `finding_guard.py open` lists at the guide base;
- both roots' `## Priced and kept` rows and their dropped additive recommendations;
- the 23 pending learning entries `#G-146` leaves for a later run.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v38.md#CR-01` | `round_evidence` collect, `launch-verify` before-verifier readiness and `close-round` → `worker_terminal_record.validate_writer_provenance` → `_writer_provenance`'s union base; IMPL-1, Agent 2 | v38 `CR-01` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v38.md#CR-02` | `wave_driver.py prepare`/`launch-outcome`/`retain`/`close` (`--records-root` default) → writer worktrees and close-round's final clone; `codex_wave.py` (session default) → its worktrees and final clone; `protected_codex.py` → `ProtectedWorkspace` (evidence default) and `assert_external_paths` at its four callers; the `<scratch>` prose lines (IMPL-10's edit); IMPL-2, Agent 1 | v38 `CR-02` reading; the nested-clone reader readings at the result commit | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v38.md#CR-03` | `evidence_retention.py list`/`prune`/`close` with no `--root`/`--waves-root` → `DEFAULT_ROOTS`, the project waves root; `evidence_retention.py root evidence <cycle>` for a cycle's evidence root; IMPL-3, Agent 7 | v38 `CR-03` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v38.md#CR-04` | `review-cycle` terminator report → the operator's yes/no answer → `/session-wrap-up`; IMPL-4, Agent 4 | v38 `CR-04` reading; this cycle's own terminator report (production observation) | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v38.md#CR-05` | `/session-wrap-up` Phase 4 step → `evidence_retention.py list`, then `sweep` → retention prune with keep reasons, `git worktree prune`, `codex_wave.prune_writers` with a keep set; IMPL-5, Agent 7 | v38 `CR-05` reading; the sweep's first run (IMPL-8) | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v37.md#CR-01` | `wave_driver.py prepare`, `tier_honouring` (`close:honouring`) and `round_evidence declare` → `delegated_routing.executor_choice_proof` → the launch record's session against the act's; IMPL-6, Agent 3 | v37 `CR-01` reading; asystent-2's next continued wave (consumer observation) | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v37.md#CR-02` | `wave_driver.py launch-outcome` → `_outcome_collections_with_gaps` → `append_gap` → `finding_guard.inline_repair_refusal` → `round_evidence.gap_collection`; IMPL-7, Agent 6 | v37 `CR-02` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v37.md#CR-03` | the orchestrator runs IMPL-5's `sweep` on this repository's primary checkout at the final integration; IMPL-8, Agent 7 (measure-only for the writer) | v37 `CR-03` reading before and after the apply | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v37.md#CR-04` | `review-cycle/SKILL.md` invocation and `tools/skill_payload_budget.py`; the conditional citation → `references/divergent-ledger-dispatch.md`; IMPL-9, Agent 4 | v37 `CR-04` reading | Orchestrator integrator |
| `docs/audits/pragmatic-review-report-v37.md#CR-05` | `handover` and `session-wrap-up` commit blocks → `<scratch>` → `evidence_retention.py root scratch`; IMPL-10, Agent 7 | v37 `CR-05` reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261101-0941-learning-ingest.md#OP-01` | `round_close.py resume … --outcome …` without `--outcome-accounting` → the closing-outcome replay's refusal; IMPL-11, Agent 5 | `OP-01` reading | Orchestrator integrator |

## Cards

### IMPL-1: One card base keeps the integration gap's base in writer provenance

**Source:** `docs/audits/pragmatic-review-report-v38.md#CR-01`
**Severity/Priority:** 💡 low
**Workstream:** A — Writer provenance base
**Wave:** 1
**Reasoning tier:** economy
**Test baseline:** `Ran 5837 tests in 3756.7s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7f3ce9fb50958fb4b3f9d6c5c63bf88e3d904711` (the 16.10.0 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/release/full.log`, SHA-256 `ea0161613b4bdc2bbc4845b49c1f13bb6ea736a7899c0aa2d8322d36ba807f94`); the guide base `d8cd1952d225fdd9e43d73f19af63d087deb3cc5` differs from it in no file under `tools/`, `references/` or `tests/` (`git diff --stat 7f3ce9fb d8cd1952 -- tools references tests` prints nothing). Modules: `tests.test_worker_terminal_record` 54.9 s; the seconds figure is retained only to size the run.

#### Context

`_writer_provenance` in `tools/worker_terminal_record.py` sets the union base to the receipts' common oldest base, then jumps it to `newest_card_base` when `lifecycle_apart(root, oldest_card_base, newest_card_base)` holds (lines 953–986). With one card base, oldest equals newest, and `lifecycle_apart(x, x)` is vacuously true: the diff is empty, and `all([])` holds. So the base jumps past an older integration-only gap receipt. `2c12019a` wrote the jump for two *different* lifecycle-apart bases (`test_writer_union_starts_at_newest_lifecycle_apart_card_base`).

asystent-2 reported `admitted tree changed paths differ from terminal writer union` on 16.8.3. v38 did not reproduce it.

Planning reproduced the jump's effect on current code with a constructed history:
1. an integration-only gap receipt `B_g → G`;
2. an unreceipted change of `src/q.py`, which becomes the card base `B_c`;
3. one card writer from `B_c`;
4. an unreceipted commit restoring `src/q.py`.

Over `B_g..admitted`, `src/q.py` is unchanged. Over `B_c..admitted` it changed, and no receipt names it. At the guide base the real `validate_writer_provenance` refuses this history with exactly the reported message. With the source's one-condition fix, it admits the history, and all 69 tests of `tests.test_worker_terminal_record` pass. `lifecycle_apart`'s same-commit `True` stays, because `terminal_owner.py:1825` and `wave_driver.py:4751` call it.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v38.md#CR-01` — Read how: `python3 -m unittest tests.test_worker_terminal_record.NetZeroWriterUnionTests.test_one_card_base_keeps_the_gap_collection_base` — run from the repository root. The observable is unittest's own result line, an exact structural reading.

Value at emission: At `9f5e24fe`: `FAILED (errors=1)`, because the test is absent.

Re-run at the guide base `d8cd1952`: exit 1, `FAILED (errors=1)`, `AttributeError: type object 'NetZeroWriterUnionTests' has no attribute 'test_one_card_base_keeps_the_gap_collection_base'` (`P/guide-time/v38-cr01.err`).

Planning readings this Context cites:
- `python3 P/one_card_base_probe.py P/toolkit-clone P` (P/toolkit-clone is a `git clone --shared` at `d8cd1952`) prints `one card base + older gap: refused: admitted tree changed paths differ from terminal writer union` (`P/out/one-card-base-at-base.txt`).
- With `P/standin-one-card-base.diff` (one added condition) applied in that clone, it prints `one card base + older gap: admitted`, and `python3 -m unittest tests.test_worker_terminal_record` prints `Ran 69 tests` and `OK` (`P/out/one-card-base-standin.txt`).

#### What to do

1. In `_writer_provenance`, add `oldest_card_base != newest_card_base` to the jump's condition at its caller: one condition, exactly the source's proposed subtraction. `lifecycle_apart` and both of its other callers stay byte-unchanged.
2. Add `NetZeroWriterUnionTests.test_one_card_base_keeps_the_gap_collection_base`, built on the shape `P/one_card_base_probe.py` constructs. It asserts that `validate_writer_provenance` admits the history. Use the module's own Git helpers and receipt shape, as `test_writer_union_keeps_an_unowned_source_change_between_card_bases` does.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the integration writer re-records the context figures once, at the round's final integration, and the orchestrator updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/worker_terminal_record.py`, `tests/test_worker_terminal_record.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `NetZeroWriterUnionTests.test_one_card_base_keeps_the_gap_collection_base` exists and passes. With only its `tests/` half applied to the guide base, it fails with `admitted tree changed paths differ from terminal writer union`.
- [ ] `test_writer_union_starts_at_newest_lifecycle_apart_card_base` and `test_writer_union_keeps_an_unowned_source_change_between_card_bases` pass unchanged. `git diff d8cd1952 -- tools/worker_terminal_record.py` changes only the jump's condition.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the guide base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v38 `CR-01`'s reading, run from the toolkit repository root at the round's result commit, exits 0 with `OK`.

#### Edge cases
- Two different lifecycle-apart card bases still start the union at the newer one; the existing test of that shape stays green.
- An unowned source change between two card bases is still refused with the union message; the existing test of that shape stays green.
- A wave with one card base and no gap receipt is judged exactly as at the base, because its oldest base already is the card base.

#### Test scenarios
- **Unit:** the constructed history (gap receipt `B_g → G`, unreceipted change to `B_c`, one card writer, unreceipted restore) is admitted by `validate_writer_provenance(root, receipts, admitted)`, and refused with the union message when the new condition is removed.
- **Integration:** collect, `launch-verify` readiness and `close-round` all reach the base through this function. The new test drives it with real commits, so any one of those callers refusing this history would mean the condition regressed.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: One work-root resolver places every persistent checkout, clone and scratch directory under the project

**Source:** `docs/audits/pragmatic-review-report-v38.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — Project work root
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 5837 tests in 3756.7s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7f3ce9fb50958fb4b3f9d6c5c63bf88e3d904711` (the 16.10.0 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/release/full.log`, SHA-256 `ea0161613b4bdc2bbc4845b49c1f13bb6ea736a7899c0aa2d8322d36ba807f94`); the guide base `d8cd1952d225fdd9e43d73f19af63d087deb3cc5` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: `tests.test_wave_driver` 1301.0 s, `tests.test_codex_wave` 236.2 s, `tests.test_protected_workspace` 37.9 s, `tests.test_evidence_retention` 37.4 s; the seconds figures are retained only to size the run.

#### Context

The source's sites pick their own location in three defaults:
- `tools/wave_driver.py` `_default_records_root()` returns `~/.local/share/plumbrule/waves` for `prepare`, `launch-outcome`, `retain` and `close`. Writer worktrees (`run_dir / "worktrees"`, provisioned by `_provision_worktree`'s `git worktree add`, line 337) and close-round's final clone (`log.directory / "final-clone"`, cloned at line 5423) live under it.
- `tools/codex_wave.py` `main` makes a `mkdtemp(prefix="codex-wave-<wave>-")` session in the system temporary directory when `--records` or `--worktrees` is omitted (line 2067). Its worktrees (`_cut_worktree`, line 321) and final clone (line 1884) live under that session.
- `tools/protected_workspace.py` makes `mkdtemp(prefix="protected-verifier-")` in the system temporary directory when no evidence directory is given (line 189).

Two more sites follow a caller's root: `launch-verify`'s `--target` defaults to `<--out>/target` (line 6465, cloned at line 4258), and `round_evidence.gap_collection`'s checkout sits beside its caller's output and is removed in `finally` (line 4944).

Three sites stay outside by recorded constraint: auto-deleted `TemporaryDirectory` contexts, `references/scratch_workspace.py`'s socket paths, and `tools/terminal_owner.py`'s `/tmp/claude-<uid>` fallback.

Planning measured what the work root reaches:
- **Filesystem readers.** With a nested `git clone --shared` under `.plumbrule/tmp.noindex/` and the resolver's exclude line, `git status --porcelain` prints nothing, `ruff check` sees 0 nested files and `ruff format --check` exits 0. Without the line, status shows the directory, `ruff check` reads 179 nested files and `ruff format --check` exits 1. The guard's artifact roots, the runner's `tests/` discovery and mypy's `files` are path-scoped in code. The exclude line is therefore load-bearing for the published gate.
- **The install budget.** `wave_driver._ignored_bytes` adds every ignored file of the primary checkout to each writer's install budget (`WAVE_DRIVER_WORKTREE_DISK_SPACE`) whenever an install command is declared. Evidence and clones under the work root would count there, although no writer worktree copies them.
- **The protected-output boundary.** `assert_external_paths` (line 139) refuses any path under the source checkout, the shared Git directory or the toolkit checkout. Its four callers are the protected workspace's evidence, `protected_codex.require_external_outputs`, `terminal_owner.require_external_terminal_outputs` and `outcome_measurement_recovery`. A work root lies inside the primary checkout of the toolkit and of every project, so without a narrowing the protected verifier's own new default and every protected output under a v38 `CR-03` evidence root would be refused.
- **The step table.** `review-cycle/SKILL.md`'s step table must claim every shipped `tools/*.py`, so the resolver lives in `tools/evidence_retention.py`, which a step row already claims.

This card's triage line names the architectural reason for `high` (`## Subject history and triage`).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v38.md#CR-02` — Read how: `python3 -m unittest tests.test_wave_driver.WorkRootTests.test_persistent_checkouts_land_under_the_project_work_root` — run from the repository root. The observable is unittest's own result line, an exact structural reading.

Value at emission: At `9f5e24fe`: `FAILED (errors=1)`, because the test is absent.

Re-run at the guide base `d8cd1952`: exit 1, `FAILED (errors=1)`, `AttributeError: module 'tests.test_wave_driver' has no attribute 'WorkRootTests'` (`P/guide-time/v38-cr02.err`).

Planning readings this Context cites:
- `zsh P/nested_clone_readers.sh P/toolkit-clone` prints, with the exclude line, `status lines: 0`, `ruff check files under the nested clone: 0` and `ruff format --check exit: 0`; without it, `status lines: 1`, `ruff check files under the nested clone: 179` and `ruff format --check exit: 1` (`P/out/nested-clone-readers.txt`).
- `ARTIFACT_PATHSPECS` (`references/finding_guard.py:93`), `package = root / "tests"` (`tools/concurrent_test_run.py:148`) and `files = ["tools", "references", "tools/codex"]` (`pyproject.toml:64`) are read from code in the same output.

#### What to do

1. In `tools/evidence_retention.py`, add the resolver.
   - **Path.** `<dirname(git rev-parse --path-format=absolute --git-common-dir)>/.plumbrule/tmp.noindex/<kind>/<owner>`, for kinds `worktrees`, `clones`, `scratch`, `evidence` and `waves`.
   - **Two functions.** A pure path function writes nothing. A provisioning function creates the directory and appends `/.plumbrule/tmp.noindex/` to `<git-common-dir>/info/exclude` exactly once. It creates `info/` when absent, and leaves a file that already carries the line byte-unchanged.
   - **Owner.** One path component, refused when empty, `.`, `..` or carrying a separator. An omitted owner provisions a fresh unique directory under the kind, the replacement for `mktemp -d`.
   - **CLI.** A subcommand `root <kind> [<owner>] [--repo PATH]` (default `--repo` is the working directory) prints the absolute directory. Read Git through the module's existing `_git` (`GIT_OPTIONAL_LOCKS=0`). Run from a linked worktree, it resolves the primary checkout's root.
2. Replace the three self-chosen defaults with the resolver:
   - `wave_driver._default_records_root` becomes the `waves` kind of the `--root` repository, resolved after argument parsing for `prepare`, `launch-outcome`, `retain` and `close`;
   - `codex_wave.main`'s session becomes a fresh directory under the `waves` kind of `--root`;
   - `ProtectedWorkspace`'s evidence becomes a fresh directory under the `scratch` kind of its source repository, and its "evidence parent" check reads that parent.

   Every explicit path a caller passes (`--records-root`, `--out`, `--target`, `--records`, `--worktrees`, `evidence_dir`) keeps its given location. The sites that derive from those roots change nothing. Import the resolver lazily where startup cost matters.
3. In `protected_workspace.assert_external_paths`, treat a path under the work root of the repository that contains it as external. The work root is `<dirname(git-common-dir)>/.plumbrule/tmp.noindex/`, and it qualifies only while that repository's `info/exclude` carries the resolver's line. The rule covers the source repository and the toolkit's own checkout. Every other path under the source checkout, the shared Git directory or the toolkit checkout stays refused, and so does a work root whose exclude line is missing.
4. In `wave_driver._ignored_bytes`, skip paths under the work root, as it already skips nested worktrees.
5. Add the tests below. `WorkRootTests` in `tests/test_wave_driver.py` holds the source's observable. It covers each default site, wave_driver's records root, codex_wave's default session and `ProtectedWorkspace`'s default evidence directory, from a fixture's primary checkout and from a linked worktree of it. It asserts that every directory created lies under `<primary>/.plumbrule/tmp.noindex/` and that `info/exclude` holds the line exactly once. Resolver unit tests and the CLI subprocess test go in `tests/test_evidence_retention.py`, the boundary tests in `tests/test_protected_workspace.py`, and the session default in `tests/test_codex_wave.py`.
6. The two prose `<scratch>` lines that send scratch to `mktemp -d` are IMPL-10's lines (they also carry v37 `CR-05`'s clause). This card supplies the `root` subcommand they name.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the integration writer re-records the context figures once, at the round's final integration, and the orchestrator updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/evidence_retention.py`, `tools/wave_driver.py`, `tools/codex_wave.py`, `tools/protected_workspace.py`, `tests/test_evidence_retention.py`, `tests/test_wave_driver.py`, `tests/test_codex_wave.py`, `tests/test_protected_workspace.py`, `tests/test_protected_codex_flow.py`
- New files: none
- Dependencies: none
- Named by the source's Location cell and changed by no step: `tools/round_evidence.py`. `gap_collection`'s checkout sits beside the output its caller passes, so the records-root default reaches it.
- `tests/test_protected_codex_flow.py` is scoped because `test_broker_refuses_cross_thread_and_caller_admission_objects` builds a `ProtectedWorkspace` with the default evidence directory this card moves.

#### Definition of Done
- [ ] `WorkRootTests.test_persistent_checkouts_land_under_the_project_work_root` exists and passes. With only its `tests/` half applied to the guide base, it fails.
- [ ] Resolver tests show:
  - the same root from a primary checkout and from a linked worktree;
  - an `info/exclude` holding the line once after two provisions, and a pre-existing line left byte-unchanged;
  - `info/` created when absent;
  - each refused owner form;
  - two owner-less provisions yielding two distinct directories;
  - the pure path function creating nothing.

  The `root` CLI, run as a real subprocess with the repository root filtered out of `PYTHONPATH` (`CLAUDE.md`'s CLI rule), prints the provisioned path.
- [ ] Boundary tests show `assert_external_paths` admits an evidence directory under the source's work root and under the toolkit checkout's work root when the line is present. It refuses one under a work root without the line, one under the source checkout outside the work root (`test_evidence_directory_cannot_modify_source` unchanged) and one under the shared Git directory. Every existing `tests.test_protected_workspace` and `tests.test_protected_measurement` test passes unchanged. `tests.test_protected_codex_flow` passes, changed only where a test reads the default evidence directory's location.
- [ ] A test shows `_ignored_bytes` excludes bytes placed under the work root and still counts an ignored file elsewhere. `test_install_budget_counts_ignored_bytes_and_admits_enough_free_space` passes unchanged.
- [ ] Every existing test that passes an explicit `--records-root`, `--out`, `--target`, `--records`, `--worktrees` or `evidence_dir` passes unchanged. `git diff d8cd1952 -- tools/terminal_owner.py references/scratch_workspace.py tools/round_evidence.py` prints nothing.
- [ ] At the round's result commit, measured once by the integration owner in a clean clone holding a nested `git clone --shared` under the resolver's work root, with the exclude line:
  - `git status --porcelain` prints nothing;
  - `python3 -m ruff check .` and `python3 -m ruff format --check .` exit 0;
  - `python3 -m mypy` exits 0;
  - `python3 references/finding_guard.py check --root . --base HEAD` exits 0;
  - `tools.concurrent_test_run.discover_modules(root)` returns the same list with and without the nested clone.

  The readings are recorded in the implementation report; they are the source's "the next cycle confirms each with a nested clone present".
- [ ] At the round's result commit, `git grep -n -F "evidence_retention.py root scratch" -- handover/SKILL.md session-wrap-up/SKILL.md` prints two lines. That is the source's prose half; IMPL-10 edits those lines.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the guide base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v38 `CR-02`'s reading, run from the toolkit repository root at the round's result commit, exits 0 with `OK`.

#### Edge cases
- Run from a linked worktree, the resolver returns a path under the primary checkout, never under the linked worktree's own directory.
- This repository's `info/exclude` already holds `/.plumbrule/tmp.noindex/`, and provisioning leaves the file byte-identical.
- A caller's explicit `--records-root` outside the work root is used as given; the default never overrides it.
- `assert_external_paths` refuses a path under `.git/` even when it also matches a work-root prefix spelling, because a work root is never inside the shared Git directory.
- The recorded-constraint sites keep their placement: the socket paths and the `/tmp/claude` fallback are unchanged, and the diff check in the DoD reads it.

#### Test scenarios
- **Unit:** the resolver returns `<primary>/.plumbrule/tmp.noindex/scratch/x` for owner `x` from both a primary checkout and its linked worktree, and a second provision leaves `info/exclude` byte-identical. `assert_external_paths(root, {"e": <work>/scratch/x})` passes with the line and raises `PROTECTED_OUTPUT_PATH` without it.
- **Integration:**
  - `codex_wave.main` with no `--records`/`--worktrees` creates its session under `<work>/waves`;
  - `ProtectedWorkspace(root, base)` with no evidence directory creates it under `<work>/scratch`;
  - `wave_driver`'s parsed `--records-root` default is `<work>/waves` for the `--root` repository.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-3, IMPL-5, IMPL-10

### IMPL-3: New evidence and wave runs default to the project's work root; the legacy roots are only read and pruned

**Source:** `docs/audits/pragmatic-review-report-v38.md#CR-03`
**Severity/Priority:** ⚠️ med.
**Workstream:** C — Wrap-up sweep and evidence roots
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5837 tests in 3756.7s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7f3ce9fb50958fb4b3f9d6c5c63bf88e3d904711` (the 16.10.0 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/release/full.log`, SHA-256 `ea0161613b4bdc2bbc4845b49c1f13bb6ea736a7899c0aa2d8322d36ba807f94`); the guide base `d8cd1952d225fdd9e43d73f19af63d087deb3cc5` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: `tests.test_evidence_retention` 37.4 s; the seconds figure is retained only to size the run.

#### Context

`tools/evidence_retention.py` sets `SHARE = ~/.local/share/plumbrule`, `DEFAULT_ROOTS = (SHARE/delivery-evidence, SHARE/waves)` and `DEFAULT_WAVES_ROOT = SHARE/waves` (lines 22–24). So `list` and `prune` with no `--root` read only the host-wide legacy roots, and `close` marks only wave runs under the legacy waves root.

Planning's `list` over the legacy roots measured 36 runs holding 16,847 MB: 11 under `delivery-evidence` and 25 under `waves`. Committed reports cite paths inside them, this toolkit's and consumers' alike. neutral-backend's committed reports cite `waves/br1-w1b`, `waves/br1-w2` and `waves/br2-w1c`. So the legacy roots are only read and pruned, never moved.

IMPL-2 moves the wave runs' default to the work root's `waves` kind. This card makes the retention defaults read the same place first, and gives a cycle its evidence root inside the project: `evidence_retention.py root evidence <cycle>`.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v38.md#CR-03` — Read how: `python3 -c "import sys;sys.path.insert(0,'.');from tools import evidence_retention as e;print([str(p) for p in e.DEFAULT_ROOTS])"` — run from the repository root; an exact structural reading of the tuple.

Value at emission: At `9f5e24fe`: `['/Users/botmateusz/.local/share/plumbrule/delivery-evidence', '/Users/botmateusz/.local/share/plumbrule/waves']`

Re-run at the guide base `d8cd1952` from the toolkit worktree: exit 0, the same list (`P/guide-time/v38-cr03.out`).

Planning readings this Context cites:
- `python3 tools/evidence_retention.py list --root ~/.local/share/plumbrule/delivery-evidence --root ~/.local/share/plumbrule/waves --repo /Users/botmateusz/workspaces/claude/claude-skills` (run from the toolkit worktree) exited 0. It listed 36 runs and 16,847 MB in all (`P/legacy-list.json`).
- `python3 -I P/legacy_attribution.py P/legacy-list.json` prints each run's reasons, plan and declared repositories (`P/out/legacy-attribution.txt`).
- `P/out/consumer-citations.txt` holds the read-only `git grep` of neutral-backend's `HEAD`. It shows 12 citations of those three runs in three committed reports.

#### What to do

1. `DEFAULT_ROOTS`: list the project's `evidence` and `waves` roots first, resolved through IMPL-2's pure path function for the working directory's repository and writing nothing. Then list the two legacy roots in today's order. Outside a repository it holds the two legacy roots only. It stays a module attribute, because the source's reading imports it; resolve it lazily if an import-time Git call is a concern.
2. `close`: with no `--waves-root`, mark matching wave runs under both the project's `waves` root and the legacy waves root, because a cycle started before this release keeps its runs there. An explicit `--waves-root` still replaces both.
3. `SHARE` stays only to name the legacy roots. No code path copies or moves a legacy run.
4. Update `test_default_roots_list_both_homes_and_explicit_root_replaces_them` and `test_close_marks_only_matching_cycle_wave_runs_and_prunes_default_waves_root` to the new roots. Add the tests below.
5. `CLAUDE.md`'s "Keep generated caches outside the repository when practical" is narrowed to linter and type-checker caches by the orchestrator at the release step, not by this card.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the integration writer re-records the context figures once, at the round's final integration, and the orchestrator updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/evidence_retention.py`, `tests/test_evidence_retention.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A test shows `DEFAULT_ROOTS`, read from a fixture checkout and from a linked worktree of it, lists `<dirname(git-common-dir)>/.plumbrule/tmp.noindex/evidence`, then `…/waves`, then the two legacy roots. Read outside any repository, it lists the two legacy roots only. Importing the module creates no directory and writes no exclude line. The DEFAULT_ROOTS case fails against the guide base.
- [ ] A test shows `close` with no `--waves-root` marks a matching wave run in each waves root and leaves a non-matching run in either one unmarked.
- [ ] A test shows the project `waves` root equals `wave_driver`'s parsed `--records-root` default for the same repository: one place for wave runs.
- [ ] A test shows `list` with no `--root`, run in a fixture checkout, lists a run created at `root evidence <cycle>`. A legacy-root run survives `list` and a dry `prune` byte-identical at its own path.
- [ ] `test_list_subprocess_runs_outside_repository_with_repository_pythonpath_filtered` passes, with the legacy roots as the defaults outside a repository.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the guide base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v38 `CR-03`'s reading, run from the toolkit worktree `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` at the round's result commit, prints exactly `['/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence', '/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves', '/Users/botmateusz/.local/share/plumbrule/delivery-evidence', '/Users/botmateusz/.local/share/plumbrule/waves']`. From any other clone of this repository, the first two entries name that clone's own work root, and the last two are unchanged.

#### Edge cases
- An explicit `--root` still replaces every default root for `list` and `prune`, as `test_default_roots_list_both_homes_and_explicit_root_replaces_them` asserts today.
- A missing project root is listed as nothing, never created, as `test_missing_default_roots_produce_empty_list` asserts for the legacy roots.
- `close` with an explicit `--waves-root` marks runs only under that root.

#### Test scenarios
- **Unit:** `DEFAULT_ROOTS` from a fixture checkout equals `(<fixture>/.plumbrule/tmp.noindex/evidence, <fixture>/.plumbrule/tmp.noindex/waves, <home>/.local/share/plumbrule/delivery-evidence, <home>/.local/share/plumbrule/waves)` with `HOME` set to a temporary directory.
- **Integration:** `evidence_retention.py close <run> --resume <record> --repo <fixture>` marks a matching run created under `<fixture>`'s `waves` root and one under the legacy waves root.

#### Dependencies
- Blocked by: IMPL-2
- Blocks: IMPL-5

### IMPL-4: Every cycle's terminator report asks one yes/no `/session-wrap-up` question

**Source:** `docs/audits/pragmatic-review-report-v38.md#CR-04`
**Severity/Priority:** 💡 low
**Workstream:** D — Review-cycle payload and wrap-up question
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_review_cycle_change_brief_contract.py`
**Test baseline:** `Ran 5837 tests in 3756.7s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7f3ce9fb50958fb4b3f9d6c5c63bf88e3d904711` (the 16.10.0 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/release/full.log`, SHA-256 `ea0161613b4bdc2bbc4845b49c1f13bb6ea736a7899c0aa2d8322d36ba807f94`); the guide base `d8cd1952d225fdd9e43d73f19af63d087deb3cc5` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: `tests.test_review_cycle_change_brief_contract` 1.9 s; the seconds figure is retained only to size the run.

#### Context

`review-cycle/SKILL.md` contains `/session-wrap-up` 0 times. A finished cycle never offers it, and the 16.10.0 session wrote its vault note by hand after the release. The operator's requirement is one yes/no question at every cycle end whose yes runs `/session-wrap-up`. It adds no new state and runs nothing automatically. The sentence costs about 150 B, paid for by IMPL-9 in the same agent.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v38.md#CR-04` — Read how: `python3 -c "import pathlib,sys;print(pathlib.Path(sys.argv[1]).read_text().count('/session-wrap-up'))" review-cycle/SKILL.md` — run from the repository root. proxy: the literal substring `/session-wrap-up` anywhere in the file; negative control: `impl-guide/SKILL.md` → 0 (executed)

Value at emission: At `9f5e24fe`: `0`

Re-run at the guide base `d8cd1952`: exit 0, `0`; the negative control on `impl-guide/SKILL.md` prints `0` (`P/guide-time/v38-cr04.out`, `P/guide-time/v38-cr04-control.out`).

#### What to do

1. In `### The four terminators, each ending in a report`, after "No terminator ends silently.", add one sentence. Every terminator's report ends with one yes/no question to the operator, whose yes runs `/session-wrap-up`. There is no new state and no automatic run, and a `BLOCKED` terminator's walkthrough comes first. Keep it at most 150 B, and keep every sentence a test pins byte-identical.
2. Add a prose test in `tests/test_review_cycle_change_brief_contract.py`. It shows the terminator section holds exactly one `/session-wrap-up` question, and that moving the sentence outside the section reddens the test, after the locality pattern `CycleAContinuationDocumentationTests` uses. Declare the prose subject, as `CLAUDE.md`'s prose-assertion gotcha requires.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the integration writer re-records the context figures once, at the round's final integration, and the orchestrator updates `CLAUDE.md` at the release step.

#### Scope
- Files: `review-cycle/SKILL.md`, `tests/test_review_cycle_change_brief_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The prose test exists and passes, and it fails against the guide base.
- [ ] The new sentence does not contain `outside the repository`: v37 `CR-05`'s reading prints no `review-cycle/SKILL.md` line at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the guide base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v38 `CR-04`'s reading, run from the toolkit repository root at the round's result commit, prints `1`, and its negative control still prints `0`. This cycle's own terminator report asks the question; that is a production observation, not this bullet's verdict.

#### Edge cases
- The question never runs `/session-wrap-up` on its own: a `no` ends the turn with nothing run.
- A `BLOCKED` terminator still produces the `guide-me` walkthrough first, and the question follows it.

#### Test scenarios
- **Unit:** the terminator section of `review-cycle/SKILL.md` contains one sentence naming `/session-wrap-up` with a yes/no answer. A copy of the file with that sentence moved under another heading is refused.
- **Integration:** not testable beyond the prose test, because the question is an instruction to the orchestrating session. The release step's question to the operator is its production observation.

#### Dependencies
- Blocked by: IMPL-9
- Blocks: nothing

### IMPL-5: `/session-wrap-up` sweeps this project's work root and its legacy evidence without touching another repository

**Source:** `docs/audits/pragmatic-review-report-v38.md#CR-05`
**Severity/Priority:** ⚠️ med.
**Workstream:** C — Wrap-up sweep and evidence roots
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_lightweight_contract.py`
**Test baseline:** `Ran 5837 tests in 3756.7s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7f3ce9fb50958fb4b3f9d6c5c63bf88e3d904711` (the 16.10.0 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/release/full.log`, SHA-256 `ea0161613b4bdc2bbc4845b49c1f13bb6ea736a7899c0aa2d8322d36ba807f94`); the guide base `d8cd1952d225fdd9e43d73f19af63d087deb3cc5` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: `tests.test_evidence_retention` 37.4 s, `tests.test_codex_wave` 236.2 s, `tests.test_lightweight_contract` 201.5 s; the seconds figures are retained only to size the run.

#### Context

`session-wrap-up/SKILL.md` contains `evidence_retention.py` 0 times, so nothing at a session's end removes what the session created. Planning measured what reusing the two existing tools as they stand would do on this host.

**`evidence_retention.py list` over the two legacy roots** took 21 min 56 s with `--repo` set to this repository. Its plan is exactly what `prune --apply` would execute:
- delete the whole run `waves/br2-w1c`, whose path neutral-backend's committed reports cite;
- remove the worktree `waves/br1-w1/worktrees/A` through `git worktree remove` in `~/workspaces/szallas-apps-master/szallasappsource`, a repository the operator's rules forbid modifying;
- remove regenerable checkouts inside `booking-record-20261027` (6), `c18-20261025` (7), `c20-20261030` (22), `br1-w1b` (1) and `br1-w2` (1).

**Who owns the legacy runs.** Each `waves` run declares its repository in `launch-input.json`. All 25 declare neutral-backend, flutter-promo-contract or litro-sym2023, or nothing; none declares this toolkit. Among the `delivery-evidence` runs:
- `c18` and `c20` declare only this toolkit;
- `c17` and `c19` declare this toolkit and other repositories;
- `asystent-beta-path` declares only asystent-2;
- six declare none.

**`codex_wave.py close --prune` (`prune_writers`, the documented "Wave-close pruning" rule)** classifies:
- the 79 unmerged `worktree-wf_*` branches as 47 patch-equivalent, 31 checked out in `.claude/worktrees/` worktrees that are themselves patch-equivalent and clean, and 1 unique;
- the 35 worktrees outside the primary checkout as 15 patch-equivalent, 3 ancestor, 13 unique, 3 parked (`codex/`, `wip/`, `feat/`) and 1 dirty.

It removes every clean integrated worktree beyond its `--root`. After 16.11.0's release fast-forwards `main`, that includes this session's own checkout, `claude-skills-overhead-cuts`, from inside which the wrap-up would run. Four of the outside worktrees lie inside the open legacy run `c19`.

So the sweep reuses both tools behind the source's three never-touch rules, made executable.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v38.md#CR-05` — Read how: `python3 -c "import pathlib,sys;print(pathlib.Path(sys.argv[1]).read_text().count('evidence_retention.py'))" session-wrap-up/SKILL.md` — run from the repository root. proxy: the literal substring `evidence_retention.py` anywhere in the file; negative control: `impl-guide/SKILL.md` → 0 (executed)

Value at emission: At `9f5e24fe`: `0`

Re-run at the guide base `d8cd1952`: exit 0, `0`; the negative control prints `0` (`P/guide-time/v38-cr05.out`, `P/guide-time/v38-cr05-control.out`).

Planning readings this Context cites:
- `P/legacy-list.json` and `P/legacy-list.err`: the classifier's plan and its time.
- `python3 -I P/legacy_attribution.py P/legacy-list.json`: per-run reasons, plan, declared repositories and foreign worktrees (`P/out/legacy-attribution.txt`).
- `P/out/consumer-citations.txt`: the citations.
- `python3 -I P/classify_residue.py <checkout>`, `python3 -I P/outside_worktrees.py <checkout>` and `python3 -I P/inside_worktrees.py <checkout>`: the `prune_writers` classification (`P/out/residue-by-prune-rule.txt`, `P/out/outside-worktrees.txt`, `P/out/inside-worktrees.txt`).

#### What to do

1. Add `sweep` to `tools/evidence_retention.py`. It is dry by default and acts with `--apply`. `--repo` (this project's primary checkout) is required, the roots default to `DEFAULT_ROOTS`, and `--upstream` defaults to `main`.
   1. Classify runs as `list` does. Then add three keep reasons:
      - `foreign-run`: in a root outside this project's work root, keep whole any run whose `launch-input.json` files, at any depth outside nested checkouts, name a repository other than `--repo`'s;
      - `unattributed`: in such a root, keep whole any run that names no repository;
      - `foreign-worktree`: in every root, keep any run holding a checkout registered as a worktree of another repository. No `git worktree remove` ever runs through another repository.

      Apply the remaining plan with `prune`'s existing removal and removal record.
   2. Run `git worktree prune` on `--repo` (`--dry-run` when dry).
   3. Run `codex_wave.prune_writers(root=<--repo>, upstream=<--upstream>)` with a new keyword-only keep set:
      - the checkout holding the current working directory;
      - every worktree under a swept root, left to step 1.1's run rule;
      - every worktree a process holds open (`open_handle_paths`; an unreadable process table keeps every worktree).

      Clean integrated worktrees and `worktree-wf_*` branches go, unique, dirty and parked ones are kept and named, and no other branch pattern is read or deleted.
   4. Print one JSON object listing, per step, the removed and kept items with their reasons.

   Import `tools.codex_wave` lazily inside `sweep`, and give the CLI the module-level `sys.path` line `CLAUDE.md` requires of a `python3 tools/<name>.py` CLI that imports `tools.`.
2. In `session-wrap-up/SKILL.md` Phase 4, after `### Commit & Verify`, add one step:
   - Run `python3 <resolved-toolkit>/tools/evidence_retention.py list --repo <primary checkout>`, then `sweep` without and then with `--apply`. Report the removed and kept counts in a `Work root sweep:` line of the summary block. Finally remove the `<scratch>` directory this wrap-up provisioned.
   - Never run the sweep while a wave of this repository is in flight (between `prepare` and its close) or while a protected owner runs.
   - It never touches another branch pattern (`codex/spa-signer-override-20261015` stays), an untracked user file or another repository, and it adds no state.
   - Do not use the phrase `outside the repository`, which v37 `CR-05`'s reading counts.
3. Add the tests below. Put the sweep in `tests/test_evidence_retention.py`, the keep set in `tests/test_codex_wave.py` (beside `CodexWavePruneTests`), and the step's prose test in `tests/test_lightweight_contract.py`. That last one is `@gate_scope(STAGED_ARTIFACT_SCOPE)`, like `test_session_wrap_up_derives_the_open_set_before_closing`.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the integration writer re-records the context figures once, at the round's final integration, and the orchestrator updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/evidence_retention.py`, `tools/codex_wave.py`, `session-wrap-up/SKILL.md`, `tests/test_evidence_retention.py`, `tests/test_codex_wave.py`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Sweep tests over fixture repositories reproduce the measured shapes:
  - a closed legacy-root run declaring another repository, which that repository's committed file cites;
  - a closed legacy-root run holding a worktree of another repository;
  - a closed legacy-root run declaring none;
  - a closed legacy-root run that declares only `--repo` and is cited by it, holding one uncited regenerable clone;
  - a closed, uncited run in the project's own work root.

  `sweep --apply` removes only the last two items: the cited run's uncited clone, and the work-root run as a whole. The other repository's `git worktree list --porcelain` and files stay byte-identical, and the JSON output names every kept run with its reason. The tests fail against the guide base, which has no `sweep`.
- [ ] Keep-set tests show `prune_writers` never removes the worktree holding the working directory, even when its commit is an ancestor of `main`, nor a kept worktree, nor a `codex/*` branch. Without a keep set it behaves exactly as at the base: every existing `CodexWavePruneTests` test passes unchanged.
- [ ] A test shows an untracked file in the fixture's primary checkout is byte-identical after `sweep --apply`. `prune` and `list` keep today's behaviour: every existing `tests.test_evidence_retention` test passes unchanged.
- [ ] The CLI, run as a real subprocess with the repository root filtered out of `PYTHONPATH`, runs `sweep` (dry) in a fixture repository and exits 0.
- [ ] The prose test shows the Phase 4 step names `evidence_retention.py list` before `sweep`, the in-flight window and the three never-touch rules. v37 `CR-05`'s reading prints no `session-wrap-up/SKILL.md` line at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the guide base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v38 `CR-05`'s reading, run from the toolkit repository root at the round's result commit, prints the number of `evidence_retention.py` occurrences in the new step plus one for IMPL-10's `<scratch>` line, which names the same tool (at least 2). The negative control still prints `0`. The prose test, not this proxy, isolates the step. The sweep's first run on this repository is IMPL-8's production effect.

#### Edge cases
- A run inside the project's own work root is never kept as `foreign-run` or `unattributed`, because the work root is the project's by location. A foreign worktree inside it is still kept.
- A legacy run declaring this repository through a linked worktree path (`c18`, `c20` name `claude-skills-overhead-cuts`) is attributed to it, because both resolve to one Git common directory.
- A declared repository that no longer exists (`c19` names a removed `/private/tmp/…/consumer`) counts as another repository, so the run is kept.
- A dirty worktree is kept and named, never forced.
- An unreadable process table keeps every registered worktree; `open_handle_paths` returns `None` and the sweep reads that as "held".

#### Test scenarios
- **Unit:** the classifier's added reasons over fixture runs:
  - a waves run whose `launch-input.json` names another repository is `foreign-run`;
  - one naming none is `unattributed`;
  - one naming the fixture through a linked worktree is swept by the existing rule.
- **Integration:** `evidence_retention.py sweep --repo <fixture> --apply` over a fixture with an integrated `worktree-wf_x` branch, a unique `worktree-wf_y` branch, a `codex/z` branch and the working directory's own integrated worktree:
  - it deletes only `worktree-wf_x`;
  - its JSON names `worktree-wf_y` (`unique`) and the working directory's worktree (`current`) as kept.

#### Dependencies
- Blocked by: IMPL-2, IMPL-3
- Blocks: IMPL-8

### IMPL-6: A launch record from a continued session keeps the act of the session it continues

**Source:** `docs/audits/pragmatic-review-report-v37.md#CR-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** E — Executor act across a continuation
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5837 tests in 3756.7s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7f3ce9fb50958fb4b3f9d6c5c63bf88e3d904711` (the 16.10.0 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/release/full.log`, SHA-256 `ea0161613b4bdc2bbc4845b49c1f13bb6ea736a7899c0aa2d8322d36ba807f94`); the guide base `d8cd1952d225fdd9e43d73f19af63d087deb3cc5` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: `tests.test_delegated_routing` 2.9 s; the seconds figure is retained only to size the run.

#### Context

`executor_choice_proof` in `tools/delegated_routing.py` (lines 461–548) compares the launch record's session (`launch_session`, line 413, from the Workflow record's `sessionId`) with the act's `Cycle invocation` session. It refuses `EXECUTOR_INVOCATION_MISMATCH` when they differ (line 520). A context continuation changes the native session ID while the operator's invocation stays the same. asystent-2 was refused twice: once at `prepare`, and once at `close:honouring` after the wave had integrated.

Planning read the two transcripts the source names (structure only) and found the link symmetric:
- The continuation `f5c25f8c` begins, at its first uuid-bearing row (index 7), with a `system`/`compact_boundary` row (`677c8eb4-…`).
- Its first `isCompactSummary` row (index 8) has that boundary as `parentUuid`.
- The act's transcript `6ab49e7b` holds the same boundary uuid at index 794. That is not its first uuid-bearing row (index 3), and its own first summary (index 795) points at it.
- The two transcripts share 467 row uuids, because the continuation begins with copies of the parent's rows since that boundary.

So "the summary's `parentUuid` occurs in the act's transcript" holds in both directions. Direction comes from which transcript *begins* at the boundary. A `continued-in` row naming the continuation exists in the act's transcript, but it was written 10 hours after the continuation started, and it is 1 such row in 455 local transcripts, so it cannot carry the proof at `prepare`. The binding itself stays: a different session reusing the act's invocation verbatim is still refused (`test_a_reused_invocation_id_needs_a_new_act`, `545b2a81`).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v37.md#CR-01` — Read how: `python3 -m unittest tests.test_delegated_routing.DelegatedRoutingTests.test_a_continued_session_keeps_its_invocation_act` — run from the repository root under the published gate's interpreter. The observable is unittest's own result line, an exact structural reading. The test drives the real `executor_choice_proof` with a parent transcript, a continuation transcript linked through its `isCompactSummary` row, and an unrelated session.

Value at emission: At `7f3ce9fb`: `FAILED (errors=1)`, because the test is absent.

Re-run at the guide base `d8cd1952`: exit 1, `FAILED (errors=1)`, `AttributeError: type object 'DelegatedRoutingTests' has no attribute 'test_a_continued_session_keeps_its_invocation_act'` (`P/guide-time/v37-cr01.err`).

Planning reading this Context cites:
- `python3 -I P/transcript_chain.py <act transcript> <continuation transcript>`, over `~/.claude/projects/-Users-botmateusz-workspaces-asystent-2/6ab49e7b-f7f1-48ee-a3a3-511fa6bb29b3.jsonl` and `…/f5c25f8c-c9c8-43f5-b169-655569982d50.jsonl`, prints the row indexes, the symmetric `True` and `row uuids shared by both transcripts: 467` (`P/out/transcript-chain.txt`).

#### What to do

1. In `executor_choice_proof`, where `launched != act` refuses, admit a Claude-family launch whose session descends from the act's session. Leave every other check unchanged.
   - Locate each session's transcript at `${CLAUDE_CONFIG_DIR:-~/.claude}/projects/*/<session>.jsonl`, as `terminal_owner._claude_native_path` and `inner_redispatch._workflow_launch` locate theirs.
   - One hop holds when:
     - the descendant's first `isCompactSummary` row names, as `parentUuid`, the compact boundary that is its own first uuid-bearing row;
     - that uuid is a row `uuid` in the ancestor's transcript;
     - in the ancestor's transcript it is not the first uuid-bearing row.
   - Follow every hop through transcripts of the same project directory, each transcript read at most once, until the act's session.
   - Anything unreadable, ambiguous or cyclic refuses with today's message. So does a link only prose states.
2. Keep every other binding byte-for-byte: the invocation-string equality (a new invocation still needs a new act), the Codex family route, the launcher-record route, scope, and capability.
3. Add `DelegatedRoutingTests.test_a_continued_session_keeps_its_invocation_act` with a temporary `CLAUDE_CONFIG_DIR` holding:
   - a parent transcript;
   - a continuation transcript in the measured shape: a copied boundary, then the summary, then copied rows, all under its own session id;
   - an unrelated session;
   - the reversed pair;
   - a two-hop chain.

   Build launch records with the module's `launch_record` helper.
4. The release-step consumer note to asystent-2 drops the per-continuation D-row workaround. That is not this card's file.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the integration writer re-records the context figures once, at the round's final integration, and the orchestrator updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/delegated_routing.py`, `tests/test_delegated_routing.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_a_continued_session_keeps_its_invocation_act` shows:
  - a record from the continuation is admitted, and the proof returns the act's invocation;
  - a two-hop continuation is admitted;
  - an unrelated session is refused with today's exact `EXECUTOR_INVOCATION_MISMATCH` message;
  - the reversed pair (the parent's record under an act naming the continuation) is refused;
  - a missing transcript is refused;
  - a continuation transcript with no `isCompactSummary` row is refused.

  The admitted cases fail against the guide base.
- [ ] `test_a_reused_invocation_id_needs_a_new_act` and the two launcher-record tests pass unchanged.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the guide base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v37 `CR-01`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, exits 0 with `OK`.

#### Edge cases
- The 467 shared row uuids mean a check that only finds the summary's `parentUuid` in the act's transcript would admit the reversed pair. The reversed pair must refuse.
- A session id that differs from the act's by case or by one character is still refused, as `test_a_reused_invocation_id_needs_a_new_act` asserts.
- A Codex-family launch record is judged exactly as at the base, because no Claude transcript chain applies.
- An act's transcript that cannot be found refuses; it never admits on the record alone.

#### Test scenarios
- **Unit:** the descent reader over the measured shape returns true for continuation → act, false for act → continuation, and false for an unrelated pair.
- **Integration:** `executor_choice_proof(guide=…, tier="standard", call=<act call>, record=<continuation launch record>)` returns the act's invocation; the same call with an unrelated session's record raises the existing message.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-7: `launch-outcome` derives a gap made of `Inline-repair:` commits

**Source:** `docs/audits/pragmatic-review-report-v37.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** F — Outcome gap over inline repairs
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5837 tests in 3756.7s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7f3ce9fb50958fb4b3f9d6c5c63bf88e3d904711` (the 16.10.0 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/release/full.log`, SHA-256 `ea0161613b4bdc2bbc4845b49c1f13bb6ea736a7899c0aa2d8322d36ba807f94`); the guide base `d8cd1952d225fdd9e43d73f19af63d087deb3cc5` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: `tests.test_wave_driver` 1301.0 s; the seconds figure is retained only to size the run.

#### Context

`_outcome_collections_with_gaps` in `tools/wave_driver.py` (lines 7069–7153) orders a round's collections and adds the lifecycle ranges between them through `append_gap`. That function refuses any non-lifecycle path, with `WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: …` (line 7134).

The 16.10.0 cycle needed three hand-built gap collections. Two of them exist only because of four commits carrying the dispatcher's own `Inline-repair:` trailer (`13f81f69`, `50d2d1d4`, `eb7f8653`, `80d0c486`). An inline commit has already passed the dispatcher's bound and targeted gate, and `references/finding_guard.py` `inline_repair_refusal` (line 3197) re-reads that bound for a given commit. The untrailered `[integration]` commit still needs its own route: v37 keeps that refusal.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v37.md#CR-02` — Read how: `python3 -m unittest tests.test_wave_driver.LaunchOutcomeTests.test_launch_outcome_derives_a_gap_over_inline_repair_commits` — run from the repository root. The observable is unittest's own result line, an exact structural reading.

Value at emission: At `7f3ce9fb`: `FAILED (errors=1)`, because the test is absent. The production refusal the test must reproduce is recorded in the CR-02 Price cell.

Re-run at the guide base `d8cd1952`: exit 1, `FAILED (errors=1)`, `AttributeError: type object 'LaunchOutcomeTests' has no attribute 'test_launch_outcome_derives_a_gap_over_inline_repair_commits'` (`P/guide-time/v37-cr02.err`).

#### What to do

1. In `append_gap`, when non-lifecycle paths appear, list the range's commits.
   - Admit the gap when every commit that changes a non-lifecycle path meets both conditions:
     - it carries exactly one `Inline-repair:` ref, read with the guard's `INLINE_REPAIR_FORMAT`;
     - `inline_repair_refusal(root, artifacts, ref, commit=sha)` returns `None`, with the artifacts taken from the guard's own analysis of the repository.
   - Then derive the gap with the existing `round_evidence.gap_collection`, unchanged.
   - Any other non-lifecycle commit refuses with today's message naming its paths.
   - Load the guard the way `wave_driver` already does (`report_preflight._guard()`).
2. Add `LaunchOutcomeTests.test_launch_outcome_derives_a_gap_over_inline_repair_commits` beside `test_launch_outcome_derives_lifecycle_gaps_and_distinct_final_owners`, following that test's local `commit_lifecycle` and `collection` helpers. Its fixture carries a source report whose finding names `pkg/mod.py`, so the guard's bound has a named file.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the integration writer re-records the context figures once, at the round's final integration, and the orchestrator updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none
- Named by the source and changed by no step: `references/finding_guard.py` (its `inline_repair_refusal` is called, not changed) and `tools/round_evidence.py` (`gap_collection` is reused as it is).

#### Definition of Done
- [ ] `test_launch_outcome_derives_a_gap_over_inline_repair_commits` shows that, between two collections:
  - an in-bound `Inline-repair:` commit and a lifecycle commit are derived into one gap collection;
  - an untrailered code commit in the same position still refuses with today's message naming its path;
  - a trailered commit outside the bound refuses.

  The admitted case fails against the guide base.
- [ ] `test_launch_outcome_derives_lifecycle_gaps_and_distinct_final_owners` passes unchanged, its `src/unowned.py` refusal included. `git diff d8cd1952 -- references/finding_guard.py tools/round_evidence.py` prints nothing.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the guide base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v37 `CR-02`'s reading, run from the toolkit repository root at the round's result commit, exits 0 with `OK`.

#### Edge cases
- A gap whose only non-lifecycle commit is trailered but names two refs is refused, as the guard refuses that trailer.
- A second inline commit for the same finding is refused, because the guard reads it as a second attempt.
- A gap of lifecycle paths only is derived exactly as at the base.

#### Test scenarios
- **Unit:** `_outcome_collections_with_gaps` over two collections, with one lifecycle commit and one in-bound inline commit between them, returns the gap collection in that position. Over the same history with the trailer stripped, it raises `WaveDriverError` naming the code path.
- **Integration:** `launch-outcome`'s collection derivation, `_outcome_collections_with_gaps(root, (second, first), head, guide, 1, out)`, returns `[first, gap-1, second]` when the inline commit lies between the two collections. `round_evidence.merge_collections` over that list names the gap's `orchestrator:outcome-gap-1-…` owner.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-8: The sweep's first run removes the integrated `worktree-wf_*` branches and outside worktrees, and keeps what is still needed

**Source:** `docs/audits/pragmatic-review-report-v37.md#CR-03`
**Severity/Priority:** ⚠️ med.
**Workstream:** C — Wrap-up sweep and evidence roots
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 5837 tests in 3756.7s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7f3ce9fb50958fb4b3f9d6c5c63bf88e3d904711` (the 16.10.0 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/release/full.log`, SHA-256 `ea0161613b4bdc2bbc4845b49c1f13bb6ea736a7899c0aa2d8322d36ba807f94`); the guide base `d8cd1952d225fdd9e43d73f19af63d087deb3cc5` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: none; this card runs no test module.

#### Context

The source's subject is this repository's refs and worktree registry. The wrap-up sweep is its mechanism, and this card is that sweep's first measured subject.

Planning's classification under `prune_writers` (IMPL-5's Context) predicts what the first run keeps, if nothing else changes before it:
- 1 unmerged `worktree-wf_*` branch, the unique one;
- 18 worktrees outside the primary checkout: 13 unique (this session's own among them, and 3 inside the open run `c19`), 1 patch-equivalent inside `c19` that the run rule keeps, 3 parked and 1 dirty.

That prediction sizes the run; it is not a threshold. Because the sweep acts on the shared Git directory, the writer changes no file for this card. Only the orchestrator runs it, at the final integration.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v37.md#CR-03` — Read how: `python3 -c "import subprocess as s,os;b=s.check_output(['git','for-each-ref','--format=%(refname:short)','--no-merged','main','refs/heads/'],text=True).split();w=s.check_output(['git','worktree','list','--porcelain'],text=True).split(chr(10));p=os.path.dirname(s.check_output(['git','rev-parse','--path-format=absolute','--git-common-dir'],text=True).strip());o=[l[9:] for l in w if l.startswith('worktree ') and not (l[9:]==p or l[9:].startswith(p+'/'))];print(sum(x.startswith('worktree-wf_') for x in b),len(o))"` — run from any checkout of this repository. proxy: a branch name with the prefix `worktree-wf_`, and a registered worktree path that is neither the primary checkout's directory nor under it; negative control: branch `codex/spa-signer-override-20261015` → not counted (executed: it is in the unmerged list and `startswith('worktree-wf_')` is `False`)

Value at emission: At `7f3ce9fb`: `79 35`

Re-run at the guide base `d8cd1952` from the toolkit worktree with `GIT_OPTIONAL_LOCKS=0`: exit 0, `79 35` (`P/guide-time/v37-cr03.out`).

Planning readings this Context cites: `P/out/residue-by-prune-rule.txt`, `P/out/outside-worktrees.txt` and `P/out/inside-worktrees.txt` (scripts and commands in IMPL-5's reading).

#### What to do

1. Writer: change no file and declare this card measure-only. The sweep acts on the primary checkout's shared Git directory, which a writer's sandbox cannot write and must not.
2. The orchestrator, at the round's final integration, runs the sweep once from the integrated checkout. That happens after the wave carrying IMPL-5 has closed and before the protected verifier launches, with no wave and no protected owner in flight:
   1. Run v37 `CR-03`'s reading (before).
   2. Take read-only snapshots, with `GIT_OPTIONAL_LOCKS=0`:
      - `git worktree list --porcelain` of `/Users/botmateusz/workspaces/szallas-apps-master/szallasappsource`;
      - the same of `/Users/botmateusz/workspaces/szallas-apps-master/mobile-api-review-20261006/litro-sym2023`;
      - `git status --porcelain --untracked-files=all` of the primary checkout `/Users/botmateusz/workspaces/claude/claude-skills`;
      - `git rev-parse codex/spa-signer-override-20261015`.
   3. Run `python3 tools/evidence_retention.py list --repo /Users/botmateusz/workspaces/claude/claude-skills`, then `sweep` with the same `--repo` (dry). Check that its plan holds no `foreign-run` or `unattributed` run, no worktree of another repository, not this checkout, and no branch outside `worktree-wf_*`.
   4. Run `sweep … --apply`.
   5. Re-run the reading (after), then the snapshots.

   Record every output and the apply's timestamp in the implementation report.

#### Scope
- Files: none
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Immediately after `sweep --apply`, v37 `CR-03`'s reading prints `K L`, where K is the number of `worktree-wf_*` branches and L the number of worktrees outside the primary checkout that the apply's JSON names as kept, each with its reason.
- [ ] The two consumer `git worktree list --porcelain` snapshots, the primary checkout's status snapshot and `codex/spa-signer-override-20261015`'s commit are byte-identical before and after the apply.
- [ ] Production effect: at verification and at the closing outcome, v37 `CR-03`'s reading prints `K L` or more. Every branch or worktree beyond the recorded kept set was created after the recorded apply, named with its reflog entry or registration path, and none of them is an item the apply removed.

#### Edge cases
- A `worktree-wf_*` branch this cycle's own harness creates after the apply is counted by the reading and named as later. It is never an item the apply listed as removed.
- The sweep keeps this session's checkout even if `main` already contains its HEAD.
- The 13 unique outside worktrees are kept and named, never removed, because their commits are on no branch of `main`.

#### Test scenarios
- **Unit:** not testable as a unit, because the subject is this repository's live registry; IMPL-5's tests cover the rule on fixtures.
- **Integration:** the recorded before/after readings and snapshots above, re-run by the verifier read-only.

#### Dependencies
- Blocked by: IMPL-5
- Blocks: nothing

### IMPL-9: The conditional divergent-ledger and combined-projection paragraphs leave `review-cycle/SKILL.md`

**Source:** `docs/audits/pragmatic-review-report-v37.md#CR-04`
**Severity/Priority:** ⚠️ med.
**Workstream:** D — Review-cycle payload and wrap-up question
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_review_cycle_change_brief_contract.py`
**Test baseline:** `Ran 5837 tests in 3756.7s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7f3ce9fb50958fb4b3f9d6c5c63bf88e3d904711` (the 16.10.0 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/release/full.log`, SHA-256 `ea0161613b4bdc2bbc4845b49c1f13bb6ea736a7899c0aa2d8322d36ba807f94`); the guide base `d8cd1952d225fdd9e43d73f19af63d087deb3cc5` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: `tests.test_review_cycle_phase_contract` 93.0 s, `tests.test_review_cycle_change_brief_contract` 1.9 s; the seconds figures are retained only to size the run.

#### Context

`review-cycle/SKILL.md` is 47,992 B against the 48,000 B target, and the recorded rule re-derives 53,000 B, over the 50,000 B hard cap. `### Divergent blocked ledger` holds 1,987 B in five blocks:
- the heading, 28 B;
- the divergent-ledger paragraph, 382 B;
- the combined-projection paragraph, 469 B;
- the newer-implementation-evidence rule, 271 B;
- the unplanned/re-measure rule, 827 B.

The readers that pin the section, read at the guide base:
- `CycleAContinuationDocumentationTests.SURFACES["Review Cycle"]` (`tests/test_review_cycle_phase_contract.py:3202`) pins the divergent clauses inside this section.
- `test_multi_source_delivery_dispatches_without_adopting_legacy_work` (`tests/test_review_cycle_change_brief_contract.py:578`) pins "a combined projection closes through original refs" and "it is never an effect source" anywhere in the file.
- `tests/test_skill_behaviour.py` pins only the two unconditional paragraphs.

Both conditional pins arrived with feature commits: `def4376d` (2026-08-21) for the divergent clauses, and `6fecfc7b` (2026-08-08) for the combined-projection phrases. Neither recorded a measured failure about placement, so the pins are repointed, not obeyed. `#G-143`'s fallback is not needed.

Moving the two conditional paragraphs and their separators frees 855 B. With the citation and IMPL-4's sentence, the file ends near 47,400 B.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v37.md#CR-04` — Read how: `wc -c < review-cycle/SKILL.md` — run from the repository root; an exact structural reading.

Value at emission: At `7f3ce9fb`: `47992`

Re-run at the guide base `d8cd1952`: exit 0, `47992` (`P/guide-time/v37-cr04.out`).

Planning readings this Context cites:
- The section's block sizes come from splitting the section of `review-cycle/SKILL.md` on blank lines at `d8cd1952`: 28, 382, 469, 271 and 827 B. That is reproducible with `python3 -I -c "t=open('review-cycle/SKILL.md','rb').read();s=t.index(b'### Divergent blocked ledger');e=t.index(b'### Scoped outcome beside repair',s);print([len(p) for p in t[s:e].split(b'\n\n')])"`, which prints `[28, 382, 469, 271, 827, 0]`.
- `python3 tools/skill_payload_budget.py` prints `headroom: review-cycle leaves 8 B under the 48000 B target, under the 500 B floor; the recorded rule re-derives 53000 B, over the 50000 B hard cap, which has no waivers — re-deriving the target is unavailable` (`P/out/skill-payload-budget.txt`).

#### What to do

1. Create `references/divergent-ledger-dispatch.md` holding the two paragraphs verbatim, under `## Divergent blocked ledger` and `## Combined projection`.
2. In `review-cycle/SKILL.md`, delete the two paragraphs. Open `### Divergent blocked ledger` with one conditional citation carrying a `CONDITION_MARKERS` word (`tests/test_skill_behaviour.py`), for example "When a ledger diverges or a combined projection dispatches, read `references/divergent-ledger-dispatch.md`." Keep the heading and the two unconditional paragraphs byte-identical.
3. Repoint the readers:
   - `SURFACES["Review Cycle"]` reads the new reference's `## Divergent blocked ledger` with the same clauses, plus a check that `review-cycle/SKILL.md`'s `### Divergent blocked ledger` section cites the reference in a sentence carrying a condition word.
   - `test_multi_source_delivery_dispatches_without_adopting_legacy_work` reads its two phrases from the new reference and checks the same citation.
   - The locality mutation test (`test_each_dispatcher_clause_is_local_and_cannot_be_satisfied_elsewhere`) keeps passing over the repointed surface.
4. Run `python3 tools/skill_payload_budget.py` after the edit.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the integration writer re-records the context figures once, at the round's final integration, and the orchestrator updates `CLAUDE.md` at the release step.

#### Scope
- Files: `review-cycle/SKILL.md`, `tests/test_review_cycle_phase_contract.py`, `tests/test_review_cycle_change_brief_contract.py`
- New files: `references/divergent-ledger-dispatch.md`
- Dependencies: none

#### Definition of Done
- [ ] The repointed readers pass. Each fails when the conditional citation is deleted from `review-cycle/SKILL.md`, and when one pinned clause is removed from the new reference. The citation check fails against the guide base.
- [ ] `test_every_reference_is_cited_by_an_active_instruction` passes. `references/divergent-ledger-dispatch.md` is in no skill's `invocation_files` (`tests/test_skill_behaviour.py`).
- [ ] The two unconditional paragraphs are byte-identical, and every `tests.test_skill_behaviour` pin on them passes unchanged.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 at the round's result commit.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the guide base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v37 `CR-04`'s reading, run from the toolkit repository root at the round's result commit, prints a value of at most `47500`, so at least the 500 B floor remains under the target with IMPL-4's sentence included.

#### Edge cases
- The heading `### Divergent blocked ledger` stays, so no reader outside this card's Scope that names it breaks.
- A dispatcher reading only `review-cycle/SKILL.md` still meets the divergent route as a conditional pointer in the same section. The repointed reader asserts it.
- `references/goal-loop.md`'s own `## Divergent blocked-ledger continuation` surface is unchanged and keeps its own clauses.

#### Test scenarios
- **Unit:** `SURFACES["Review Cycle"]`'s clauses are all found in the new reference's section. A copy of `review-cycle/SKILL.md` without the citation sentence fails the citation check.
- **Integration:** `mandatory_references(review-cycle/SKILL.md)` excludes the new reference, and `invocation_bytes("review-cycle")` falls by the moved bytes minus the citation.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-4

### IMPL-10: The two `<scratch>` lines name the work-root resolver instead of `outside the repository`

**Source:** `docs/audits/pragmatic-review-report-v37.md#CR-05`
**Severity/Priority:** 💡 low
**Workstream:** C — Wrap-up sweep and evidence roots
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_lightweight_contract.py`
**Test baseline:** `Ran 5837 tests in 3756.7s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7f3ce9fb50958fb4b3f9d6c5c63bf88e3d904711` (the 16.10.0 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/release/full.log`, SHA-256 `ea0161613b4bdc2bbc4845b49c1f13bb6ea736a7899c0aa2d8322d36ba807f94`); the guide base `d8cd1952d225fdd9e43d73f19af63d087deb3cc5` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: `tests.test_lightweight_contract` 201.5 s; the seconds figure is retained only to size the run.

#### Context

`handover/SKILL.md:100` and `session-wrap-up/SKILL.md:353` read `<scratch>: \`mktemp -d\`, outside the repository`. `35d62512` wrote the clause with no measured reason. `mktemp -d` creates in the system temporary directory, which the operator's requirement forbids. v37 says the placement comes from the routed work-root rule, which IMPL-2 delivers as `evidence_retention.py root scratch`. Inside the work root, `--capture-output <scratch>/capture.json` is an excluded path, so the dispatcher's untracked-path refusal does not see it.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v37.md#CR-05` — Read how: `git grep -n -F "outside the repository" -- handover/SKILL.md session-wrap-up/SKILL.md review-cycle/SKILL.md` — run from the repository root. proxy: the literal substring `outside the repository` in those three files; negative control: `review-cycle/SKILL.md` → no line (executed: it prints only the two lines below)

Value at emission: At `7f3ce9fb`: `handover/SKILL.md:100` and `session-wrap-up/SKILL.md:353`

Re-run at the guide base `d8cd1952`: exit 0, the same two lines (`P/guide-time/v37-cr05.out`).

#### What to do

1. In both lines, delete `, outside the repository` and replace `` `mktemp -d` `` with `` `python3 <resolved-toolkit>/tools/evidence_retention.py root scratch` ``, a fresh directory under this project's work root. Nothing else in either commit block changes.
2. Add a prose test in `tests/test_lightweight_contract.py` (`@gate_scope(STAGED_ARTIFACT_SCOPE)`). It shows that both lines name `evidence_retention.py root scratch` and that neither carries `mktemp -d` or `outside the repository`.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the integration writer re-records the context figures once, at the round's final integration, and the orchestrator updates `CLAUDE.md` at the release step.

#### Scope
- Files: `handover/SKILL.md`, `session-wrap-up/SKILL.md`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The prose test passes and fails against the guide base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the guide base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v37 `CR-05`'s reading, run from the toolkit repository root at the round's result commit, prints no line (exit 1).

#### Edge cases
- The commit block's other placeholders (`<resolved-toolkit>`, the dispatcher route, `--capture-base`) stay byte-identical.
- Two wrap-ups provision two different `<scratch>` directories, so `--capture-output` never meets an existing `capture.json`. IMPL-2's owner-less provision test asserts the distinct directories.

#### Test scenarios
- **Unit:** both lines contain `evidence_retention.py root scratch` and neither contains `mktemp -d` or `outside the repository`.
- **Integration:** not testable beyond IMPL-2's exclude test and IMPL-5's sweep test, because the line is an instruction to the session. The wrap-up at this cycle's end is its production observation.

#### Dependencies
- Blocked by: IMPL-2
- Blocks: nothing

### IMPL-11: The closing-outcome resume refusal names `--outcome-accounting` and its schema

**Source:** `docs/audits/operator-findings-20261101-0941-learning-ingest.md#OP-01`
**Severity/Priority:** low
**Workstream:** G — Accounting refusal names its flag
**Wave:** 1
**Reasoning tier:** economy
**Test baseline:** `Ran 5837 tests in 3756.7s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7f3ce9fb50958fb4b3f9d6c5c63bf88e3d904711` (the 16.10.0 release gate; log `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c20-20261030/release/full.log`, SHA-256 `ea0161613b4bdc2bbc4845b49c1f13bb6ea736a7899c0aa2d8322d36ba807f94`); the guide base `d8cd1952d225fdd9e43d73f19af63d087deb3cc5` differs from it in no file under `tools/`, `references/` or `tests/`. Modules: `tests.test_round_close_effect_branch` 405.3 s; the seconds figure is retained only to size the run.

#### Context

`tools/round_close.py` raises `resume/outcome: omitted EFF or missing entering-ref accounting` (line 4089). That one string constant carries the refusal. It names neither the resume option that supplies the accounting, `--outcome-accounting` ("provenance-bound entering-ref accounting JSON", declared at lines 8659 and 8727), nor its schema, `outcome-entering-ref-accounting-v1` (line 3005). So the Litro session rediscovered the requirement after its context compacted. That is out-of-repository provenance, carried by the source as such. No test pins the message.

#### Reading at guide time

`docs/audits/operator-findings-20261101-0941-learning-ingest.md#OP-01` — Read how: `python3 -c "import ast,sys;t=ast.parse(open(sys.argv[1],encoding='utf-8').read());m=[n.value for n in ast.walk(t) if isinstance(n,ast.Constant) and isinstance(n.value,str) and 'missing entering-ref accounting' in n.value];print([('--outcome-accounting' in v) for v in m])" tools/round_close.py` — run from the repository root. proxy: a string constant containing the substring `missing entering-ref accounting`, then the substring `--outcome-accounting` inside it; negative control: `tools/evidence_retention.py` → `[]` (executed)

Value at emission: `[False]`

Re-run at the guide base `d8cd1952`: exit 0, `[False]`; the negative control prints `[]` (`P/guide-time/op01.out`, `P/guide-time/op01-control.out`).

#### What to do

1. Extend that one string to name the flag and the schema, for example "…; pass --outcome-accounting <file> holding an outcome-entering-ref-accounting-v1 row for every entering ref". Keep it a plain string literal; adjacent literals join into one constant. An f-string would hide it from the source's AST reading.
2. Add a test to `EffectBranchResumeTests` in `tests/test_round_close_effect_branch.py`. It drives `resume` with a closing outcome that emits an `EFF` and no `--outcome-accounting`, and asserts the exact refusal line, as the module's other `resume/outcome:` tests do.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the integration writer re-records the context figures once, at the round's final integration, and the orchestrator updates `CLAUDE.md` at the release step.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close_effect_branch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The new test asserts the exact refusal line naming `--outcome-accounting` and `outcome-entering-ref-accounting-v1`, and it fails against the guide base.
- [ ] Every other `resume/outcome:` message, `unsupported entering-ref accounting` among them, is byte-unchanged. Every existing `tests.test_round_close_effect_branch` and `tests.test_round_close_outcome_resume` test passes unchanged.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the guide base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `OP-01`'s reading, run from the toolkit repository root at the round's result commit, prints `[True]`, and its negative control still prints `[]`.

#### Edge cases
- A resume whose accounting is supplied but malformed still refuses with `unsupported entering-ref accounting`, unchanged.
- A refusal that names the flag but reaches the AST as a `JoinedStr` would print `[]`. The plain-literal rule in `What to do` exists for that reason.

#### Test scenarios
- **Unit:** the refusal raised by the closing-outcome replay, given a non-empty emitted set and no accounting, is the new exact line.
- **Integration:** `round_close.py resume … --outcome <report>` without `--outcome-accounting`, over the module's effect-branch fixture, exits 1 with `round close blocked: ` followed by the new line.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| One project work root, `<dirname(git-common-dir)>/.plumbrule/tmp.noindex/<kind>/<owner>`, excluded through the repository's own `info/exclude` and resolved by `evidence_retention.py root` | IMPL-2 | `tools/evidence_retention.py` | IMPL-2's defaults in `wave_driver.py`, `codex_wave.py` and `protected_workspace.py`; IMPL-3; IMPL-5; IMPL-10's prose |
| The protected-output boundary admits exactly an excluded work root | IMPL-2 | `tools/protected_workspace.py` `assert_external_paths` | the protected workspace, protected Codex launch, terminal owner and not-read recovery |
| A project-scoped sweep: retention prune with `foreign-run`, `unattributed` and `foreign-worktree` keep reasons, then `git worktree prune`, then `prune_writers` with a keep set | IMPL-5 | `tools/evidence_retention.py sweep`, `tools/codex_wave.py` | `/session-wrap-up`; IMPL-8 |

**Note:** Cards that create patterns run before the cards that use them. IMPL-2 is in wave 1; IMPL-3, IMPL-5, IMPL-8 and IMPL-10 are in wave 2, and IMPL-8 is the last card of its agent.

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 mixes one native and four delegated agents, explicitly.
- Agent 1 is `high` and runs natively on Claude through the Workflow tool at the pair the installed toolkit resolves for `high`/`default`.
- Agents 2 to 5 run through the Claude Workflow delegated pipeline on Codex Luna (the newest release the live catalogue offers) at `max`, under `docs/audits/operator-decisions-20261101-0946-c21-cycle-delegation-and-admission.md#X-08`.
- `wave_driver.py prepare` refuses a delegated launch that also carries a native writer (`WAVE_DRIVER_MIXED_WAVE`). So wave 1 is prepared as two sibling runs from one cut and closed together.
- Within Agent 4, IMPL-9 runs before IMPL-4.

Wave 2 is all delegated. Within Agent 7, the cards run IMPL-3, IMPL-5, IMPL-10, IMPL-8. No commit lands between a wave's cut and its close.

### Guide execution wave 1 (parallel)
- Relation forced by: file ownership — Agent 4 is one agent because IMPL-9 and IMPL-4 both change `review-cycle/SKILL.md` and `tests/test_review_cycle_change_brief_contract.py`
- Relation forced by: dependency — IMPL-4 follows IMPL-9 inside Agent 4: its sentence is paid for by IMPL-9's bytes
- **Agent 1 — Workstream B: Project work root** — IMPL-2 — files: `tools/evidence_retention.py`, `tools/wave_driver.py`, `tools/codex_wave.py`, `tools/protected_workspace.py`, `tests/test_evidence_retention.py`, `tests/test_wave_driver.py`, `tests/test_codex_wave.py`, `tests/test_protected_workspace.py`, `tests/test_protected_codex_flow.py` — complexity: L — reasoning: high
- **Agent 2 — Workstream A: Writer provenance base** — IMPL-1 — files: `tools/worker_terminal_record.py`, `tests/test_worker_terminal_record.py` — complexity: S — reasoning: economy
- **Agent 3 — Workstream E: Executor act across a continuation** — IMPL-6 — files: `tools/delegated_routing.py`, `tests/test_delegated_routing.py` — complexity: M — reasoning: standard
- **Agent 4 — Workstream D: Review-cycle payload and wrap-up question** — IMPL-9, IMPL-4 — files: `review-cycle/SKILL.md`, `references/divergent-ledger-dispatch.md`, `tests/test_review_cycle_phase_contract.py`, `tests/test_review_cycle_change_brief_contract.py` — complexity: M — reasoning: standard
- **Agent 5 — Workstream G: Accounting refusal names its flag** — IMPL-11 — files: `tools/round_close.py`, `tests/test_round_close_effect_branch.py` — complexity: S — reasoning: economy

### Guide execution wave 2 (parallel; after wave 1)
- Relation forced by: file ownership — wave 1's Agent 1 changes `tools/wave_driver.py` and `tests/test_wave_driver.py` (Agent 6's files), and `tools/evidence_retention.py`, `tools/codex_wave.py`, `tests/test_evidence_retention.py` and `tests/test_codex_wave.py` (Agent 7's files)
- Relation forced by: dependency — IMPL-3, IMPL-5 and IMPL-10 use IMPL-2's resolver; IMPL-5 reads IMPL-3's default roots; IMPL-8 is the first run of IMPL-5's sweep
- **Agent 6 — Workstream F: Outcome gap over inline repairs** — IMPL-7 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py` — complexity: M — reasoning: standard
- **Agent 7 — Workstream C: Wrap-up sweep and evidence roots** — IMPL-3, IMPL-5, IMPL-10, IMPL-8 — files: `tools/evidence_retention.py`, `tools/codex_wave.py`, `session-wrap-up/SKILL.md`, `handover/SKILL.md`, `tests/test_evidence_retention.py`, `tests/test_codex_wave.py`, `tests/test_lightweight_contract.py` — complexity: L — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 5 | 6 | L | high, economy, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 2 | 5 | L | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own reading plus its own tests. Run a test class or method, or a fast module whole; never the whole suite. Concretely:
- IMPL-1: `python3 -m unittest tests.test_worker_terminal_record`, then v38 `CR-01`'s reading.
- IMPL-2:
  - `python3 -m unittest tests.test_evidence_retention tests.test_protected_workspace`;
  - `tests.test_wave_driver.WorkRootTests` and the `_ignored_bytes` class;
  - `tests.test_codex_wave.CodexWaveTests`;
  - `tests.test_protected_measurement` and `tests.test_protected_codex_flow` once, after the card's last edit;
  - then v38 `CR-02`'s reading.
- IMPL-3: `python3 -m unittest tests.test_evidence_retention`, then v38 `CR-03`'s reading.
- IMPL-4: `python3 -m unittest tests.test_review_cycle_change_brief_contract`, then v38 `CR-04`'s reading and `python3 tools/skill_payload_budget.py`.
- IMPL-5: `python3 -m unittest tests.test_evidence_retention tests.test_codex_wave.CodexWavePruneTests`, the new class of `tests.test_lightweight_contract`, then v38 `CR-05`'s reading.
- IMPL-6: `python3 -m unittest tests.test_delegated_routing`, then v37 `CR-01`'s reading.
- IMPL-7: `python3 -m unittest tests.test_wave_driver.LaunchOutcomeTests`, then v37 `CR-02`'s reading.
- IMPL-8: none for the writer; the orchestrator's readings are in the card.
- IMPL-9: `python3 -m unittest tests.test_review_cycle_phase_contract.CycleAContinuationDocumentationTests tests.test_review_cycle_change_brief_contract`, then v37 `CR-04`'s reading.
- IMPL-10: the new class of `tests.test_lightweight_contract`, then v37 `CR-05`'s reading.
- IMPL-11: `python3 -m unittest tests.test_round_close_effect_branch.EffectBranchResumeTests`, then `OP-01`'s reading.

Run every reading once, serially, from a clean `git clone --shared` of the result under this project's work root, never in the primary checkout. Run them under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset).

Runs and integration:
- Records roots. Until 16.11.0 is installed, the records default is the legacy waves root, so every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-20261101/records.noindex`. Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261101-0946-c21-cycle-delegation-and-admission.md#X-08 --cycle-invocation claude-code:a4000c1a-be52-4b1c-ac49-f1bc1d215928 --orchestrator-runtime claude-code`. Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
- Wave 1. The delegated run `c21-w1` is prepared with `--cards IMPL-1,IMPL-4,IMPL-6,IMPL-9,IMPL-11`, and the native run `c21-w1n` with `--cards IMPL-2`, both cut from the same head. They are closed together by `close-round 1 c21-w1 --with-run c21-w1n`. Wave 1 is not final, so the close ends after `close`.
- Wave 2. The delegated run `c21-w2` is prepared with `--cards IMPL-3,IMPL-5,IMPL-7,IMPL-8,IMPL-10` and closed by `close-round 2 c21-w2 --final`. The final integration owner is `orchestrator:integration-final`.
- Context re-record. After the writers are integrated and before the official gates run, the integration owner re-records the context figures that `review-cycle/SKILL.md` (delivery family) and `session-wrap-up/SKILL.md`/`handover/SKILL.md` (memory family) move. The first pass is `python3 tools/context_budget_rerecord.py apply --advance-provenance --allow-handover`, and the second `python3 tools/context_budget_rerecord.py apply --advance-provenance`, as separate commits, per `CLAUDE.md`'s gotcha. Until then, a `tests.test_skill_behaviour` failure that names only recorded context figures is expected.
- Whole-tree gate. The orchestrator runs the integrated whole-tree gate once, at the round's final integration commit, under the host lock, with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/asystent-frozen-9118d6c0`.
- Before the verifier. After that gate, the integration owner takes IMPL-2's nested-clone reader readings and runs IMPL-8's sweep, recording both in the implementation report. Then the protected verifier launches: `launch-verify --model opus --effort high`.
- Release step. `CLAUDE.md`'s current-state lines, and the cache sentence IMPL-3 names, are updated at the release step, after `CLAUDE.md`'s readers run.

## Handoff
- Source: `docs/audits/pragmatic-review-report-v38.md`, `docs/audits/pragmatic-review-report-v37.md`, `docs/audits/operator-findings-20261101-0941-learning-ingest.md`
- Scope: `docs/audits/pragmatic-review-report-v38.md#CR-01`, `docs/audits/pragmatic-review-report-v38.md#CR-02`, `docs/audits/pragmatic-review-report-v38.md#CR-03`, `docs/audits/pragmatic-review-report-v38.md#CR-04`, `docs/audits/pragmatic-review-report-v38.md#CR-05`, `docs/audits/pragmatic-review-report-v37.md#CR-01`, `docs/audits/pragmatic-review-report-v37.md#CR-02`, `docs/audits/pragmatic-review-report-v37.md#CR-03`, `docs/audits/pragmatic-review-report-v37.md#CR-04`, `docs/audits/pragmatic-review-report-v37.md#CR-05`, `docs/audits/operator-findings-20261101-0941-learning-ingest.md#OP-01`
- State: `planned`
- Evidence: `uncommitted`; planned at `d8cd1952d225fdd9e43d73f19af63d087deb3cc5` (its `tools/`, `references/` and `tests/` trees equal the baseline `7f3ce9fb50958fb4b3f9d6c5c63bf88e3d904711`)
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950.md`
