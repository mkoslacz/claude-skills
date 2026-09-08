# Implementation Report — the round-25 package — eleven of twelve on Codex

**Delivery round:** 25 of 50 (`D-12`)
**Source:** `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md`, `none`

## Summary
- **Source guide:** `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md`
- **Source report:** `docs/audits/operator-findings-20260908-2230-round-25-package.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-1`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-2`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-3`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-4`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-5`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-6`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-7`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-8`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-9`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-10`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-11`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-12`
- **Worker terminal receipts:** twelve canonical `worker-terminal-receipt-v1` records — eleven delegated Codex writers plus `orchestrator:integration-r25` — every one `complete` with a clean closeout.
- **Ownership result:** clean. Each writer changed only its own scoped files, 1 to 4 paths, all disjoint. Agent 9 changed nothing and refused rather than widening its scope, which is the correct behaviour and is recorded below.
- **Installation:** `tracked 30; agent 30` — `./install.sh` exit 0
- **Result commit:** `1a177c6` — eleven delegated writer commits cherry-picked, then the integration commit
- **Toolkit version:** 14.0.0
- **Runtime and workspace mode:** **Codex, twelve agents in one wave**, `--sandbox workspace-write`, one detached worktree each, launched by `python3 tools/codex_wave.py`. The route was derived rather than assumed: both registered runtimes were measured against this exact wave first — `codex ACCEPTS — 12 briefs bound to 12 agents`, `claude-code ACCEPTS — 12 agents, every brief on disk` — and the choice is recorded beside the rejection of none, because there was none.
- **Reasoning tier applied:** resolved live from the Codex catalogue: `high` → `gpt-5.6-sol` at `ultra` for agents 1, 4, 5, 8, 9 and 11; `standard` → `gpt-5.6-luna` at `max` for agents 2, 3, 6, 7, 10 and 12.
- **Agent bases:** all twelve opened at the wave base `29ffd1d`; no recovery was needed, which matters because `F-107` established that the recovery the brief instructs cannot be performed under this sandbox.
- **Routing receipt:** `codex-wave-v1` with its own `tier-resolution.json`, `calls.json` and `model-list.json`.
- **Cost vector:** twelve delegated Codex writers. Prompt/context bytes: **375,376 B** of worker briefs, passed by path. Token and wall-clock totals are `unavailable` from the wave record. Orchestrator-side: 1 launch, 0 re-runs, 0 handoffs, two whole-tree runs — the first red on three named tests, the second the verdict.
- **Wave gate exit status:** wave 1: 0 (12 canonical `worker-terminal-receipt-v1` records; tier honouring `agents=12 agree=12 mismatch=0 refused=0`) — `tools/worker_terminal_record.py` over `round_evidence.py collect --cards IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5,IMPL-6,IMPL-7,IMPL-8,IMPL-10,IMPL-11,IMPL-12` (eleven writer captures plus one integration capture, base `79be3bc`), base `29ffd1d`, head `1a177c6`. `IMPL-9` is excluded by `--cards` because its writer produced no bytes.
- **Baseline tests:** `Ran 3377 tests in 236.7s across 56 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c591727`
- **Final tests:** 3424 (+47 against the 3377 baseline, and one new module), `Ran 3424 tests in 262.4s across 57 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `1a177c6`, exit 0
- **Branch coverage (changed files):** the five declared floors all exit 0 at the measurement commit
- **Mutation score (changed files):** `unavailable` — no card declared a mutation probe
- **Managed-probe capacity evidence:** `unavailable`
- **Managed-probe owner closeout:** `unavailable`
- **Source-integrity evidence:** worktrees beyond the primary checkout **62** (`git worktree list | wc -l` minus one); `impl-save/*` tags **0** (`git tag -l 'impl-save/*' | wc -l`); `worktree-wf_*` branches **86** (`git branch --list 'worktree-wf_*' | wc -l`); uncommitted paths at the result commit **0** (`git status --porcelain | wc -l`).
- **Final post-join global audit:** eleven gates `exit0=11 exit1=0` — `finding_guard.py check`, five coverage floors, `skill_payload_budget.py`, `ruff format --check`, `ruff check`, `mypy` and `shellcheck --severity=error`
- **Total cards:** 12 | ✅ 11 | ❌ 0 | ⏸️ 1

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-1` | implemented | Codex — reading re-run by the orchestrator in a detached worktree at the result commit `1a177c6`: ``{'wave_driver_runs_the_check': False, 'codex_wave_runs_the_check': True}`` — moved from its value at emission, ``{'wave_driver_runs_the_check': False, 'codex_wave_runs_the_check': False}``. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-2` | implemented | Codex — reading re-run by the orchestrator in a detached worktree at the result commit `1a177c6`: ``{'live_report_sweep_symbol': True, 'ceiling_mapping': True}`` — moved from its value at emission, ``{'live_report_sweep_symbol': False, 'ceiling_mapping': False}``. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-3` | implemented | Codex — reading re-run by the orchestrator in a detached worktree at the result commit `1a177c6`: ``{'figure_agreement_symbol': True}`` — moved from its value at emission, ``{'figure_agreement_symbol': False}``. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-4` | implemented | Codex — reading re-run by the orchestrator in a detached worktree at the result commit `1a177c6`: ``{'reading_scope_reader_exists': True}`` — moved from its value at emission, ``{'reading_scope_reader_exists': False}``. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-5` | implemented | Codex — reading re-run by the orchestrator in a detached worktree at the result commit `1a177c6`: ``{'floor_coverage_symbol': True, 'prose_closure_symbol': True}`` — moved from its value at emission, ``{'floor_coverage_symbol': False, 'prose_closure_symbol': False}``. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-6` | implemented | Codex — reading re-run by the orchestrator in a detached worktree at the result commit `1a177c6`: ``{'literal_needle_defects': 1, 'loop_over_literal_tuple_defects': 1}`` — moved from its value at emission, ``{'literal_needle_defects': 1, 'loop_over_literal_tuple_defects': 0}``. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-7` | implemented | Codex — reading re-run by the orchestrator in a detached worktree at the result commit `1a177c6`: ``{'retention_after_the_literal': ['alpha.md'], 'retention_before_the_literal': ['beta.md']}`` — moved from its value at emission, ``{'retention_after_the_literal': ['alpha.md'], 'retention_before_the_literal': []}``. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-8` | implemented | Codex — reading re-run by the orchestrator in a detached worktree at the result commit `1a177c6`: ``{'node_gate_resolves_a_project_first': True, 'node_gate_exists': True}`` — moved from its value at emission, ``{'node_gate_resolves_a_project_first': False, 'node_gate_exists': True}``. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-9` | blocked | Codex — the writer refused rather than widening its scope, which is the behaviour the brief demands. Reading re-run by the orchestrator in a detached worktree at the result commit `1a177c6`: ``{'recovery_clause_names_ff_only': True, 'names_a_sandbox_safe_alternative': False}`` — **unmoved, correctly**, because nothing landed. See `## Failed / skipped cards`. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-10` | implemented | Codex — reading re-run by the orchestrator in a detached worktree at the result commit `1a177c6`: ``{'collect_refusal_names_cards': True, 'tier_refusal_names_record': True}`` — moved from its value at emission, ``{'collect_refusal_names_cards': False, 'tier_refusal_names_record': False}``. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-11` | implemented | Codex — reading re-run by the orchestrator in a detached worktree at the result commit `1a177c6`: ``{'artifact_roots_reference_exists': True, 'skills_resolving_through_it': 2}`` — moved from its value at emission, ``{'artifact_roots_reference_exists': False, 'skills_resolving_through_it': 0}``. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-12` | implemented | Codex — reading re-run by the orchestrator in a detached worktree at the result commit `1a177c6`: ``{'read_progress_cell_exists': True, 'reads_the_newest_row_not_the_first_table': True}`` — moved from its value at emission, ``{'read_progress_cell_exists': True, 'reads_the_newest_row_not_the_first_table': False}``. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|----------------------------|----------------|
| 1 | IMPL-1 | `tests.test_codex_wave` | the admission precondition was named in prose and run by nothing → the launching tool runs it and refuses a stale collection | `codex_wave_runs_the_check` False → True |
| 2 | IMPL-2 | `tests.test_worker_terminal_record` | the wave-gate reader's every call site passed a synthetic string → it sweeps live reports behind a per-report ceiling | both keys False → True |
| 3 | IMPL-3 | `tests.test_report_content_contract` | nothing compared `Final tests:` with the Handoff figures → one reader refuses a disagreement | the symbol exists |
| 4 | IMPL-4 | `tests.test_runtime_execution_contract` | a card's reading could measure only files the card does not own → a guide reader refuses a disjoint reading | the reader exists |
| 5 | IMPL-5 | `tests.test_report_content_contract_2` | a guide could drop a floor-level finding or claim a closure its cards omit → two readers refuse both | both symbols exist |
| 6 | IMPL-6 | `tests.test_lightweight_contract` | the reader saw a literal needle and not a loop over one → it resolves the loop | `loop_over_literal_tuple_defects` 0 → 1 |
| 7 | IMPL-7 | `tests.test_falsifiable_card_contract` | the control set lived in a commit message and the window reached only after the literal → five assertions, and the window reaches before it | `retention_before_the_literal` [] → ['beta.md'] |
| 8 | IMPL-8 | `tests.test_lifecycle_gate_dispatch`, `tests.test_foreign_repo_gate` | the Node gate ran `npm ci` at the target root unconditionally → it resolves a Node project first and skips by name when there is none | `node_gate_resolves_a_project_first` False → True |
| 9 | IMPL-10 | `tests.test_round_evidence`, `tests.test_tier_honouring` | two refusals hid the narrower form that admits the work → each names its own flag | both keys False → True |
| 10 | IMPL-11 | `tests.test_artifact_roots` | `docs/plumbrule/` had a reader half and no writer half → one declared root reference, and the two skills that instruct a save resolve through it | `skills_resolving_through_it` 0 → 2 |
| 11 | IMPL-12 | `tests.test_continuous_mode_contract` | the status reader took the first table's last row → it takes the newest observation | the key False → True |

## Probe results

No card declared a mutation probe and no card's Definition of Done names one, so none is owed.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Architectural changes

**Three rules that were prose become executables in one round.** The admission precondition now runs inside the launcher (`IMPL-1`); the wave-gate field reader now reads real reports rather than fixtures (`IMPL-2`); and two guide readers now refuse a card whose reading measures nothing it owns and a guide that drops a finding at its own floor (`IMPL-4`, `IMPL-5`). That is the class this round was built to close, and it is the shape the round-23 verifier and the orchestrator reached independently.

**`docs/plumbrule/` gains its writer half.** `references/artifact-roots.md` is the one declared root list and the two skills that instruct a save resolve through it. The remaining 28 skills are owed and `IMPL-11` says so rather than widening.

**A foreign repository without a Node project is no longer blocked.** The Node gate resolves a project before running and skips by name when there is none, which is `F-112` and the operator's own scope item closed by one change.

## Warnings

**`IMPL-9` is blocked, and the reason is a defect of my plan rather than of the writer.** Its Scope names `references/worker-execution-protocol.md` and a test file, while the recovery clause it must change is generated by `tools/context_packet.py` and separately emitted by `tools/wave_driver.py:474`. The writer measured that, refused to widen its scope, and reported `blocked` with the list — exactly what the brief asks for. This is `F-119` recurring **inside the guide whose execution plan claims that closure was applied**, and it is recorded as `F-120`.

**One wave relation the plan said did not exist.** `IMPL-2` adds a `wave_gate_field` key to a fixture whose top-level field set is pinned by a reader in `tests/test_runtime_execution_contract.py`, which `IMPL-4` owns. That is wave relation four, which `CLAUDE.md` says must be derived by running the reader that writes the value; I derived it by reading the cards instead. It failed `test_every_post_rule_guide_satisfies_header_contract` at integration and was repaired there. Same root cause as above, same row.

**`impl-guide/SKILL.md` has 290 B of headroom and the target cannot be raised.** The payload gate still exits 0, so this is a warning today and a hard stop the next time that file grows — and two of this round's own cards add guide rules whose natural home is that file. Recorded as `F-121`.

## CLAUDE.md Changes Made

None by hand. `tools/context_budget_rerecord.py apply` rewrote its own fixture, which is the rule `F-111` established after I hand-edited it.

## Deviations from plan

`IMPL-9` is the only card not delivered and the only deviation. Every other writer kept inside its declared scope, and the wave gate confirms it: twelve receipts, ownership disjoint, no violation.

## Failed / skipped cards

- `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-9` — **blocked**, not failed. The writer did the work of establishing that the card cannot be satisfied inside its own ownership and stopped rather than exceeding it. Carried to round 26 with a Scope that names `tools/context_packet.py` and `tools/wave_driver.py`, derived by running the readers rather than by reading the cards.

## Suggested Memory Updates

- A plan claim about scope closure or wave relations is admissible only when the derivation that produced it was executed; reading the cards is not deriving the relation.
- A writer that refuses to widen its scope is doing its job — that refusal is the measurement that finds the plan defect.

## Follow-up

- `IMPL-9`, `F-120` and `F-121` are round 26's, together with the `IV` rows this round's verification emits and the 28 skills `IMPL-11` leaves out.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md`
- Scope: `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-1`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-2`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-3`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-4`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-5`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-6`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-7`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-8`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-9`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-10`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-11`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-12`
- State: `implemented`
- Evidence: result commit `1a177c6`; `Ran 3424 tests in 262.4s across 57 modules (0 failed)` exit 0; eleven gates `exit0=11 exit1=0`; wave gate exit 0 with twelve receipts
- Next: `/impl-verify docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245-impl-report-20260908-2350.md`
