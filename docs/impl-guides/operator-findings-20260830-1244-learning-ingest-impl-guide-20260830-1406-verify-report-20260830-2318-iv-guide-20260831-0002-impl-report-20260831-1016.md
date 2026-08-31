# Implementation Report — operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002

**Delivery round:** 2 of 4
**Source:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md`

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md`
- **Source report:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md`
- **Goal doc:** docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-goal.md
- **First guide:** docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md
- **Parent cycle:** none — standalone goal
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** repair — target IV replan guide, operator-authorized continuation (see `### Round-2 admission` below; this round carries no machine-issued `begin_implementation_attempt`)
- **Verification feedback:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md`
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md`
- **Newest prior implementation evidence:** docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-impl-report-20260830-2034.md
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-02`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03`
- **Worker terminal receipts:** three canonical `worker-terminal-receipt-v1` objects below, emitted by `tools/worker_terminal_record.py` at exit 0 against the expected base add888b85a1c0d4a4821bb226232ad90941f97b9
- **Ownership result:** validated — three writers, disjoint owned-path sets, global changed-path set equal to the union of the three validated worker sets; collector exit 0 under `--workspace-mode shared --shared-serial`
- **Result commit:** 7f50b11102b268798b1f6641ef1e2c22c01c9a01
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** shared working directory, three writers executed serially (never concurrently); integrator/driver is Claude Code on claude-opus-5; Python 3.14.5 from the pinned venv, Node v22.22.3, pinned Chrome for Testing
- **Reasoning tier applied:** planned tiers were IMPL-01 high, IMPL-02 standard, IMPL-03 high, all on the `default` start profile. **The three writers' returns do not state the model or effort each resolved to, so the per-agent half of this field is unresolved rather than reported** — it is not inherited, not assumed, and not reconstructed here. The integrator half resolved to claude-opus-5 at this session's effort; that effort is a session-level coordinate, not a per-card one.
- **Agent bases:** all three writers reported `final_head` add888b85a1c0d4a4821bb226232ad90941f97b9, equal to the expected base; the integrator confirmed HEAD was still that commit before staging. No mismatch, so no recovery was performed.
- **Routing receipt:** source `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md`; target subset IV-01, IV-02, IV-03; route shared-directory serial writers plus one integrator; authority integrator/driver; capability full-route worker protocol transport (`context_packet.py full-prefix`, digest sha256:8a36796370c3429b8dd7d9bc906cb8d09e2e23d943023d40a71186bfa2065d5c, recomputed and matched before work); expected base add888b85a1c0d4a4821bb226232ad90941f97b9; started HEAD add888b85a1c0d4a4821bb226232ad90941f97b9; workspace shared; execution owners `worker:iv-01-producer`, `worker:iv-02-terminal-gate-test`, `worker:iv-03-node-bound`; verdict owner integrator (this report) with independent verdict reserved to a fresh `/impl-verify`; no fallback, no escalation. **Admission is the operator-authorized continuation recorded below, not a machine-issued admission.**
- **Runtime cost evidence:** the `runtime-cost-receipt-v1` under `## Code-owned cost evidence` is the only cost source in this report; native tokens and money were unavailable from the runtime and are therefore omitted rather than guessed. Local counts are discharged by number in that receipt.
- **Baseline tests:** Python 1,838 tests across 46 modules (round 1's recorded final count); Node 359 tests
- **Final tests:** Python 1,850 tests across 46 modules (+12); Node 371 tests, 366 pass, 0 fail, 5 skipped (+12)
- **Branch coverage (changed files):** all five published floors measured green from the combined dataset — `references/finding_guard.py` 92% (floor 91), `tools/*` 84% (floor 83), `references/scratch_workspace.py` 83% (floor 83), `references/review-cycle-phase-contract.py` 85% (floor 85), `references/learning_report_guard.py` 98% (floor 95). Node coverage receipt `design-prototype/node-coverage-receipt/v1` status `passed`, 371 tests.
- **Mutation score (changed files):** not measured as a score; 17 individual falsifying mutations were applied, run and restored, and are recorded row by row in `## Card walk`. No aggregate percentage is claimed.
- **Managed-probe capacity evidence:** not applicable — no managed-probe allocation was made in this round. Every mutation in `## Card walk` was applied in place in the shared working directory and restored, because the work under test is uncommitted by design in shared-directory mode: a probe pins an exact 40-character commit and would have measured the base tree, not the change. Each restore was verified by digest or by `git status --porcelain`, and both are recorded per row.
- **Managed-probe owner closeout:** no managed-probe owner was allocated; there is nothing to close out.
- **Source-integrity evidence:** measured before staging — worktrees beyond the primary checkout 5 (`git worktree list --porcelain | grep -c '^worktree '` = 6 including this checkout); `impl-save/*` tag count 0 (`git tag --list 'impl-save/*' | wc -l`); `worktree-wf_*` branch count 0 (`git for-each-ref --format='%(refname)' 'refs/heads/worktree-wf_*' | wc -l`); tracked-list bytes 87,041; untracked-list bytes 102 (the two new `design-prototype/tools/quality/` files); index-list bytes 143,241; refs 82; stashes 0. No local or shared Git configuration, ref, or Git-administration file was modified by this round.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` was **not run**, because no managed-probe workspace was ever allocated for it to audit; the equivalent whole-tree check that was run is `python3 references/finding_guard.py check --root . --base HEAD` → `finding guard: ok (814 findings, 560 cards, 127 open); 760 artifacts in scope, 760 Git-visible, 0 changed since the base`, exit 0, re-run after the result commit.
- **Total cards:** 3 | ✅ 3 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none — the three cards own disjoint surfaces

## Worker terminal receipts

```json
[{"actual_changed_paths":["references/runtime-execution.md","tests/test_protected_runtime_record.py","tools/protected_runtime_record.py"],"cards":["IMPL-01"],"collector_status":"normal","final_head":"add888b85a1c0d4a4821bb226232ad90941f97b9","owner":"worker:iv-01-producer","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},{"actual_changed_paths":["tests/test_memory_curate_terminal_gate.py"],"cards":["IMPL-02"],"collector_status":"normal","final_head":"add888b85a1c0d4a4821bb226232ad90941f97b9","owner":"worker:iv-02-terminal-gate-test","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},{"actual_changed_paths":["CLAUDE.md","design-prototype/tools/package.json","design-prototype/tools/quality/browser-executable.js","design-prototype/tools/quality/executable-quality-baseline.json","design-prototype/tools/quality/run-node-coverage.js","design-prototype/tools/quality/run-node-tests.js","design-prototype/tools/test/quality/executable-quality.test.js"],"cards":["IMPL-03"],"collector_status":"normal","final_head":"add888b85a1c0d4a4821bb226232ad90941f97b9","owner":"worker:iv-03-node-bound","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"}]
```

Collector invocation, exit 0:

```text
python tools/worker_terminal_record.py --manifest <manifest.json> --terminal-records <records.json> \
  --changed-inventory - --expected-base add888b85a1c0d4a4821bb226232ad90941f97b9 \
  --workspace-mode shared --shared-serial
```

`--shared-serial` is truthful for this round: the three writers ran one at a time in one shared
working directory and never concurrently. The changed-path inventory piped on stdin was the
concatenation of `git diff --name-status --no-renames -z <base> --` and
`git status --porcelain=v1 -z --untracked-files=all`.

**Two paths in the result commit are outside all three worker receipts and belong to the
integrator, not to a writer:** `tests/test_skill_behaviour.py` and
`tests/fixtures/skill-behaviour/context-budget.json`. They were changed *after* the collector ran
and are recorded in `## Deviations from plan`. The collector receipts above are the writers'
terminal evidence at their terminal state, which is exactly what protocol step 12 collects before
integration; they are not a claim about the integrator's own subsequent edits.

## Authoritative phase snapshots and routing

### Pre-implementation snapshot

| Field | Value |
|---|---|
| entry_projection | none |
| root_sources | [docs/audits/operator-findings-20260830-1244-learning-ingest.md] |
| work_source | docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md |
| effect_source | none |
| outcome_pending | [docs/audits/operator-findings-20260830-1244-learning-ingest.md] |
| effect_queue | [] |
| current_effect_source | none |
| closure_guide | docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md |
| current_guide | docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md |
| pending_implementation_attempt | none — `begin_implementation_attempt` was not obtainable (see `### Round-2 admission`) |
| latest_impl_report | docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-impl-report-20260830-2034.md |
| verification_chain_head | docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md |
| repair_cards | [] — the three dirty rows on the original guide are not planned in this round |
| invocation_interface_cards | [] |
| target_open_refs | [docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md#IV-01, docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md#IV-02, docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md#IV-03] |
| target_subset | [docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md#IV-01, docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md#IV-02, docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md#IV-03] |
| left(n) | [] |
| entered(n) | [] |
| entering_ref_accounting | [] |
| severity_floor | medium |
| delivery_round | 2/4 |
| phase | implement |

### Canonical post-implementation snapshot

| Field | Value |
|---|---|
| entry_projection | none |
| root_sources | [docs/audits/operator-findings-20260830-1244-learning-ingest.md] |
| work_source | docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md |
| effect_source | none |
| outcome_pending | [docs/audits/operator-findings-20260830-1244-learning-ingest.md] |
| effect_queue | [] |
| current_effect_source | none |
| closure_guide | docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md |
| current_guide | docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md |
| pending_implementation_attempt | none |
| latest_impl_report | docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-impl-report-20260831-1016.md |
| verification_chain_head | docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md |
| repair_cards | [] |
| invocation_interface_cards | [] |
| target_open_refs | [docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md#IV-01, docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md#IV-02, docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md#IV-03] |
| target_subset | [docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md#IV-01, docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md#IV-02, docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md#IV-03] |
| left(n) | [] |
| entered(n) | [] |
| entering_ref_accounting | [] |
| severity_floor | medium |
| delivery_round | 2/4 |
| phase | verify |

The only legal next phase is verify. No finding was closed by this report: an implementation report
never closes a target IV, and all three remain open until a fresh independent `/impl-verify`
records one outcome per card.

### Round-2 admission — recorded verbatim, and not a clean admission

The orchestrator tried to obtain `begin_implementation_attempt` for this round through the phase
contract's own sanctioned resume path and **could not**. Measured, not inferred:

- Round 1's verification reported the documented cross-language quality block as INCOMPLETE.
  `references/review-cycle-phase-contract.py::DeliveryPhaseMachine.accept_verification` stops with
  `StopReason.GLOBAL_GATE` whenever `evidence.global_checks.missing` is non-empty, so the round-1
  chain ends stopped and a further attempt needs an operator-opened new bounded run. (Code path
  read, not executed — say so exactly that way.)
- The only mechanism for that new bounded run is
  `DeliveryPhaseMachine.rehydrate_continuation`. It was executed and it REFUSED:
  `pc.EvidenceViolation: continuation parent cycle must be a repository-relative Markdown path`.
- Cause, measured with a two-value probe: `ContinuationPackageIdentity.__post_init__` calls
  `_exact_markdown_path(self.parent_cycle, ...)` unconditionally, while
  `TerminalPackageContext.__post_init__` explicitly exempts `STANDALONE_PARENT_CYCLE`
  (`"none — standalone goal"`), and `rehydrate_continuation` requires the two `parent_cycle` values
  to be equal. Probe result: with `parent_cycle="none — standalone goal"`,
  `ContinuationPackageIdentity` REFUSES and `TerminalPackageContext` accepts; with
  `parent_cycle="docs/impl-guides/parent-cycle.md"`, both accept.
- Consequence: **a standalone Goal package can never be rehydrated**, so it has no route to a new
  bounded run. This package is standalone (`Parent cycle: none — standalone goal`).

The operator explicitly instructed the cycle to continue and repair rather than stop
("nie blokuj tylko rozwiązuj aż na gotowo będzie wszystko zweryfikowane", 2026-08-31). The three
cards are therefore implemented as ordinary work. This round carries an **operator-authorized
continuation**, not a machine-issued `begin_implementation_attempt` admission.

The contract deadlock itself was deliberately **not fixed**: it is outside all three committed
cards, and widening a committed guide's scope is not the implementer's to do. It is recorded here so
the round-2 verifier can measure and emit it.

## Target findings and severity

| ID | Severity | State |
|---|---|---|
| `IV-01` | medium | implemented, awaiting independent verification |
| `IV-02` | medium | implemented, awaiting independent verification |
| `IV-03` | medium | implemented, awaiting independent verification |

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01` | implemented | 7f50b11102b268798b1f6641ef1e2c22c01c9a01; `python -m unittest tests.test_protected_runtime_record` 17 tests OK; strongest falsification re-measured first-hand by the integrator — deleting the `agentId` term from the Claude run-id chain reddens 8 distinct tests including `test_claude_transcript_yields_agent_id_not_parent_session`, restore byte-exact to sha256 97eceb3ad55946bb483540c8ab3ae64de535eb96febec5b4cb6996d4fac8d41b |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-02` | implemented | 7f50b11102b268798b1f6641ef1e2c22c01c9a01; the source finding's own `Read how` reversed from `status=0` to `status=1` — deleting `Terminal disposition: BLOCKED — unresolved operator gate` from `memory-curate/SKILL.md` now reddens `test_blocked_payload_names_every_proposal_path_and_guide_me_input`, measured first-hand by the integrator; module 6 tests OK restored |
| `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03` | implemented | 7f50b11102b268798b1f6641ef1e2c22c01c9a01; the published `npm run test` exited **0 in 244 s** where round 1 was killed at the 900 s bound (`test=124`), and `npm run test:coverage` exited 0 in 79 s where round 1 exited 1 on `COVERAGE_CHILD_TIMEOUT`; 371 tests, 366 pass, 0 fail, 5 skipped |

Fix level: IMPL-01 inline (1 module); IMPL-02 inline (1 test); IMPL-03 shared mechanism —
`quality/browser-executable.js` extracted rather than duplicated across the two gate entry points
(2 occurrences; the writer recorded this as a deliberate deviation from the protocol's
"inline + warning at 2 occurrences" rung, because a second copy of environment resolution is the
duplicate-parser root cause that rung exists to prevent).

## Gates

Every row's state is read from that command's own exit code, captured to a named marker file.

| Gate | Command | Exit | State |
|---|---|---:|---|
| Python full regression | `python3 tools/concurrent_test_run.py` | 1 | **red** — 1,850 tests in 673.0 s across 46 modules, 3 failures in 2 modules; all three attributed below, none caused by this round |
| Coverage floor — finding_guard | `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` | 0 | green (92%) |
| Coverage floor — tools | `python3 -m coverage report --include='tools/*' --fail-under=83` | 0 | green (84%) |
| Coverage floor — scratch_workspace | `python3 -m coverage report --include='references/scratch_workspace.py' --fail-under=83` | 0 | green (83%) |
| Coverage floor — phase contract | `python3 -m coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85` | 0 | green (85%) |
| Coverage floor — learning_report_guard | `python3 -m coverage report --include='references/learning_report_guard.py' --fail-under=95` | 0 | green (98%) |
| Lossless finding guard | `python3 references/finding_guard.py check --root . --base HEAD` | 0 | green — 814 findings, 560 cards, 127 open; 760 artifacts, 0 changed since base |
| Skill payload budget | `python3 tools/skill_payload_budget.py` | 0 | green |
| Ruff format | `python3 -m ruff format --check .` | 0 | green |
| Ruff check | `python3 -m ruff check .` | 0 | green |
| mypy | `python3 -m mypy` | 0 | green |
| shellcheck | `git ls-files -z -- '*.sh' \| xargs -0 shellcheck --severity=error` | 0 | green |
| Node — install | `npm ci` | 0 | green |
| Node — audit evidence policy | `node quality/check-npm-audit.js …` | 0 | green (raw `npm audit --json` exit 0) |
| Node — package test | `npm run test` | 0 | **green, 244 s** — resolves to `node quality/run-node-tests.js` |
| Node — native coverage | `npm run test:coverage` | 0 | green, 79 s; receipt `status: passed`, 371 tests |
| Node — format | `npm run format:check` | 0 | green |
| Node — lint | `npm run lint` | 0 | green |
| Foreign-target gate | `tests.test_foreign_repo_gate`, inside the full regression | 0 | green |
| Exact lifecycle gate | staged-role dispatch on this report | — | recorded in `## Deviations from plan` after this report is staged |
| Holistic regression audit | — | — | **not run — verifier-owned.** A fresh `/impl-verify` owns it. |

Node was v22.22.3; `CHROME_PATH` was the pinned Chrome for Testing 151.0.7922.47.

### The three Python failures, attributed by measurement

| Failure | Attribution | How it was measured |
|---|---|---|
| `tests.test_report_content_contract.CanonicalProbePayloadEvidenceTests.test_every_git_derived_post_rule_probe_row_replays_at_its_report_commit` (report=`docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md`) | **pre-existing**, not this round | Every one of this round's 13 changed paths was restored to its base content in place; both tests still printed `F`. Restored afterwards and verified by `shasum -a 256 -c`: all 13 `OK`. |
| `tests.test_report_content_contract.DirectProtectedAdmissionInVerificationReportsTests.test_every_post_rule_verification_report_has_one_valid_direct_record` (report=`docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md`) | **pre-existing**, not this round | Same measurement. Both failures are about the *text of round 1's committed BLOCKED verification report* — `"report must carry exactly one full 40-character 'Commit'; got 0"` and `"protected admission is neither a valid direct receipt nor the narrow pre-admission blocked form"`. That report is immutable; only a later lifecycle artifact can discharge it. |
| `tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_a_grandchild_cannot_outlive_the_probe_child_bound` | **load-induced flake**, not a regression | Failed with `"the child never reached its grandchild before the bound"` under the 46-module concurrent runner. Re-run alone: 1 test OK in 6.6 s. Whole module re-run alone: `Ran 54 tests`, **OK**, exit 0, 236.6 s. |

**These reds are reported, not waived.** The runner's exit code is 1 and this report does not claim
otherwise. What the measurements establish is only that no failure is attributable to IMPL-01,
IMPL-02, IMPL-03 or the integration edit.

## Target delta and closure boundary

| Quantity | Before attempt | After implementation report |
|---|---:|---:|
| O(n) global open refs | 127 | 127 |
| target IV open refs | 3 | 3 |
| target OP open refs | 0 | 0 |
| target EFF open refs | 0 | 0 |
| left(n) | [] | [] |
| entered(n) | [] | [] |
| effect queue | [] | [] |
| implementation reports for this attempt | 0 | 1 |
| verification reports for this guide | 0 | 0 |
| outcome reports | 0 | 0 |

No finding was silently closed or entered.

## Card walk

One row per edge/scenario bullet of all three cards. `Applied result` says what the change did when
it ran. `measured by` names who applied it: `integrator` rows were applied, run and restored by the
author of this report; `writer` rows were applied, run and restored by the card's owning writer and
are carried here as that writer's measurement.

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `edge 1 — agentId, never the parent sessionId` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01` | `tests.test_protected_runtime_record.test_claude_transcript_yields_agent_id_not_parent_session` | `or _first_text(records, "agentId")` → line deleted from the Claude run-id chain | `match` — measured by **integrator**: 8 distinct tests reddened (4 failures + 5 errors, one name in both), including the named test; restore verified byte-exact to sha256 97eceb3ad55946bb483540c8ab3ae64de535eb96febec5b4cb6996d4fac8d41b |
| `edge 2 — turn_aborted yields blocked and still validates` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01` | `tests.test_protected_runtime_record.test_codex_rollout_aborted_last_turn_is_blocked_and_still_validates` | `turn_aborted` mapped to `"blocked"` → mapped to `"complete"` | `match` — measured by **writer**: the named test reddened; source restored and digest-verified |
| `edge 3 — admitted writer absent from the native evidence is refused` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01` | `tests.test_protected_runtime_record.test_writer_evidence_still_binds_owners_runtimes_and_pairing` | `or owner not in native_writers` → clause dropped | `match` — measured by **writer**: the named test reddened; source restored and digest-verified |
| `edge 4 — a writer's model or effort can never leak into verifier_resolved_*` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01` | `tests.test_protected_runtime_record.test_reading_a_verifier_coordinate_from_the_writer_file_is_refused` | `read_verifier(native_path)` → `read_verifier(writer_native_path)` | `match` — measured by **writer**: 3 tests reddened, including the named one and `test_cross_runtime_handover_produces_one_validating_record`; source restored and digest-verified. The same applied change discharges scenario 2 below; it was applied once and is reported in both rows rather than counted twice. |
| `edge 5 — a file with neither shape exits 1 naming the FIRST missing coordinate` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01` | `tests.test_protected_runtime_record.test_unreadable_native_shapes_name_the_first_missing_coordinate` | `ADAPTER_COORDINATES` order: `writer_terminal_evidence` ↔ `issued_at` swapped | `match` — measured by **writer**, but only after a correction worth carrying forward: the first attempt came back `green-control`, because no fixture was missing *both* of the last two coordinates, so their order was unobservable. The writer added a fixture missing both rather than record a pass; it then reddened. |
| `scenario 1 (unit) — real Claude fixture yields agentId; real Codex fixture yields model and effort from payload` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01` | `tests.test_protected_runtime_record.test_codex_rollout_reads_model_and_effort_from_payload` | two separate mutations: (a) `payload.collaboration_mode.settings.model` descent deleted; (b) `payload.effort` read deleted | `match` — measured by **writer**: each mutation independently reddened the named test; sources restored and digest-verified. The `agentId` half of this bullet is the edge-1 row above, re-measured first-hand by the integrator. |
| `scenario 2 (integration) — cross-runtime handover produces one record --validate accepts` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01` | `tests.test_protected_runtime_record.test_cross_runtime_handover_produces_one_validating_record` | `read_verifier(native_path)` → `read_verifier(writer_native_path)` (the same single applied change as edge 4) | `match` — measured by **writer**: the named test reddened on the model/effort mismatch the card predicts |
| `edge 1 — ONE and SEVERAL still exercise every proposal row; reading SKILL only for the marker is a coverage trade` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-02` | `tests.test_memory_curate_terminal_gate.MemoryCurateTerminalGateTests.test_blocked_payload_names_every_proposal_path_and_guide_me_input` | `memory-curate/SKILL.md`: `\| Affected paths (exact, enumerated) \|` → `\| Affected paths \|` | `match` — measured by **integrator**: renaming one shipped contract column reddened the named test plus 3 siblings (4 failures of 6), proving the per-proposal assertions bind to the shipped header, not to the test's own build; `git status --porcelain memory-curate/SKILL.md` empty after restore |
| `edge 2 — a prose-only skill edit around the terminal block leaves the test green` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-02` | `tests.test_memory_curate_terminal_gate` (all 6) | `memory-curate/SKILL.md`: `The row is a request for a decision, not permission to apply it.` → `This row requests a decision; it is not permission to apply one.` | `match` — measured by **integrator**: the bullet predicts **no** redden and none occurred — `Ran 6 tests`, `OK`, exit 0 with a confirmed 1-line diff present. This is the bullet's own assertion, not a `green-control` gap: an empty reddened set is the predicted outcome here, not a failed falsification. Restore clean. |
| `edge 3 — the empty fixture still yields exactly one COMPLETE and no BLOCKED` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-02` | `tests.test_memory_curate_terminal_gate.MemoryCurateTerminalGateTests.test_empty_and_proposal_fixtures_have_exactly_one_terminal_marker` | `memory-curate/SKILL.md`: `Terminal disposition: complete — no operator decision` → `Terminal disposition: done — no operator decision` | `match` — measured by **integrator**: 5 failures of 6, including the `empty` subtest and the named blocked-payload test; restore clean |
| `scenario 1 (unit) — deleting the gate marker fails the test; restoring it passes` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-02` | `tests.test_memory_curate_terminal_gate.MemoryCurateTerminalGateTests.test_blocked_payload_names_every_proposal_path_and_guide_me_input` | `memory-curate/SKILL.md`: `Terminal disposition: BLOCKED — unresolved operator gate` → `Terminal disposition: complete` | `match` — measured by **integrator**, and this is the exact reversal the source finding demanded: 4 failures of 6 including the named test, against `Value at emission` of `status=0`. Restored: `git status --porcelain` empty, `Ran 6 tests`, `OK`. |
| `edge 1 — a child ignoring SIGTERM is still reaped, and the failure says which signal ended it` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03` | `design-prototype/tools/test/quality/executable-quality.test.js` (`NODE_TEST_BUDGET_EXCEEDED … ended by SIGTERM` / `already gone`) | `NODE_TEST_BUDGET_MS` 1_200_000 → 3_000, then restored | `match` — measured by **writer**: `npm run test` exited 1 in 5 s with `NODE_TEST_BUDGET_EXCEEDED: the Node package test exceeded its 3000 ms budget and was stopped; its process group was ended by SIGTERM.`; restore verified byte-exact by `cmp` and SHA-256. A committed test additionally drives the real seam with `sh -c` and proves a grandchild is reaped (`ESRCH`), which a direct-child kill would not do. |
| `edge 2 — on a platform without process groups the bound degrades to the direct child, stated not silent` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03` | `design-prototype/tools/quality/run-node-tests.js` `GROUP_SIGNALS_SUPPORTED` disclosure | none applied | `cited, not covered` — **not a runner verdict.** The host is macOS, where process groups exist, so the degraded branch cannot be entered without falsifying the platform itself. Two named independent mechanisms hold the bullet: the `GROUP_SIGNALS_SUPPORTED` constant's own stated disclosure, and the precedent it follows in the nested coverage spawn. Repeated in `## Deviations from plan`. |
| `edge 3 — a run finishing just inside the budget exits 0 with no diagnostic noise` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03` | `npm run test` end to end | none applied — the bullet asserts the unmutated behaviour | `match` — measured by **integrator** on the integrated tree: `npm run test` exited **0 in 244 s** against a 1,200,000 ms budget, `# fail 0`, and the log contains no `NODE_TEST_BUDGET` diagnostic. The bound is a failure path here, exactly as the bullet requires. |
| `edge 4 — the nested 300000 ms coverage bound is neither replaced nor shadowed, and the two failures stay distinguishable` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03` | `design-prototype/tools/test/quality/executable-quality.test.js` (`NODE_TEST_BUDGET_MS >= 2 * COVERAGE_PACKAGE_BUDGET_MS`) | none applied | `cited, not covered` — **not a runner verdict.** Two named independent mechanisms hold it: the committed inequality assertion above, which fails the gate if the outer budget could ever shadow the inner one, and the two distinct error codes `NODE_TEST_BUDGET_EXCEEDED` vs `COVERAGE_CHILD_TIMEOUT`, whose messages name "Node package test" and "coverage command" respectively. Repeated in `## Deviations from plan`. |
| `scenario 1 (unit) — an injected over-long spawn fails with a message naming the budget and the group kill` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03` | `design-prototype/tools/test/quality/executable-quality.test.js` bounded-runner tests | `NODE_TEST_BUDGET_MS` 1_200_000 → 3_000, then restored (the same applied change as edge 1) | `match` — measured by **writer**: named failure produced in 5 s, restore byte-exact. Applied once and reported in both rows rather than counted twice. |
| `scenario 2 (integration) — the exact command CLAUDE.md publishes runs to completion and exits 0; changing the published command reddens the contract test` | `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03` | `design-prototype/tools/test/quality/executable-quality.test.js` → `the published gate block IS the bounded package command, with no wrapper this file assumes` | `CLAUDE.md` published block: `npm run test` → `timeout 900 npm run test` | `match` — measured by **integrator**, both halves: the unmutated published command exited 0 (row `edge 3` above), and the card's named mutation reddened exactly the named contract test (`not ok 1`, `# fail 1`). `CLAUDE.md` restored byte-exact to sha256 f960aec3d0ad0c18d06849961ade062148fa5bea071a165410d4d31c99cb5f03. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

Zero rows: this round allocated no managed-probe workspace, so it makes no `run-probes` claim. The
reason is recorded under **Managed-probe capacity evidence** above and in `## Deviations from plan`.

## Architectural changes

Two mechanisms other surfaces now depend on:

1. **Separate verifier-receipt and writer-terminal evidence paths in one producer**
   (`tools/protected_runtime_record.py`). `read_verifier` and `read_writers` each compute and
   return only their own half, so in writer mode the launch coordinates are never resolved at all —
   a writer's model cannot reach `verifier_resolved_*` structurally rather than by convention.
2. **A code-owned bound on the outer Node package test**
   (`design-prototype/tools/quality/run-node-tests.js`, `NODE_TEST_BUDGET_MS`), plus a shared
   `quality/browser-executable.js` that bridges `CHROME_PATH` into the variable the browser-backed
   tests actually read. The second of these, not the bound, is what made the block finishable: the
   gate had been running its browser tests against the operator's daily-driver Chrome.

## Warnings

- `design-prototype/tools/README.md:70` still describes `CHROME_PATH` as being for `dump-dom.js`
  only; it now also selects the Node gate's browser. Outside every card's declared scope, so it was
  not edited. CLAUDE.md carries the record.
- `test/comments/panel-controls.test.js` still selects with `PUPPETEER_EXECUTABLE_PATH` and falls
  back to `/Applications/Google Chrome.app`. The bridge makes this correct in the gate, but the
  fallback remains for any caller that does not go through it.
- One nested coverage pass was measured at 234 s against its 300 s ceiling on a loaded run. Thin,
  and the likeliest future flake.

## CLAUDE.md Changes Made

`CLAUDE.md` gained three records under the Node gate section: the outer `npm run test` bound and
why it is code-owned rather than a published `timeout` wrapper; the wrong-Chrome diagnosis with its
measurements; and the note that the published block needed no edit because the command it always
named is now the bounded entry point. No other section was touched, and the published gate fence is
byte-unchanged — which matters, because
`tests/test_version_consistency.py::test_every_documented_gate_block_copy_is_identical` requires
the CLAUDE.md, AGENTS.md and README.md copies to be byte-identical and the latter two are outside
every card's scope.

## Deviations from plan

1. **The integrator changed two files no card and no worker owns:** `tests/test_skill_behaviour.py`
   and `tests/fixtures/skill-behaviour/context-budget.json`. IMPL-01's edit to
   `references/runtime-execution.md` (+1,132 B, measured 36,200 → 37,332 B) put the `review` and
   `delivery` families' mandatory-path maxima 1,132 B above the recorded figures, reddening 8 tests
   in `ContextCostTests`. The gate's own failure message instructs the integrator to
   "Re-measure with invocation_bytes() and record the new figure with its rationale", and the test's
   docstring says these numbers "are re-recorded by hand every integration round" — so this is the
   documented per-integration action, not a scope widening. It is nonetheless an integrator edit
   outside the three cards and is named as one here.
   Measured, not assumed: review 114,696 → 115,828 B (`redo-code-review`), delivery 126,457 →
   127,589 B (`impl-verify`), `experience`/`design`/`memory` +0 B, and
   `references/runtime-execution.md` is on the first two families' mandatory paths and not on the
   other three's. **No ceiling is breached** — review 115,828 ≤ 124,000 (8,172 B headroom), delivery
   127,589 ≤ 137,000 (9,411 B).
   The recording is a **successor receipt** (`iv_round_2_remeasurement`), never a rewrite: the
   continuation receipt was measured against code commit 55204f9 and claiming it produced today's
   number would be false. The continuation receipt is now also pinned as retained history, which it
   previously was not. That pin was falsified before it was trusted: setting
   `review.continuation_remeasurement.current_measured_max_bytes` to 114,697 reddened 5 tests.
2. **`git checkout --` destroyed an integrator edit during a probe restore, and the edit had to be
   re-applied.** In a shared working directory the work under test is uncommitted, so restoring a
   mutated file with `git checkout -- <path>` restores the *committed* blob and silently discards
   the round's own change. It did exactly that to `context-budget.json`. Every later restore in
   this round used a saved copy plus `shasum -a 256 -c` instead. `git checkout --` remained correct
   for `memory-curate/SKILL.md`, which this round never modified. This is the round's one `retry`
   event in the cost receipt.
3. **No managed-probe workspace was allocated.** `references/scratch_workspace.py run-probes` pins
   an exact 40-character commit and checks that tree out; this round's work was uncommitted by
   design in shared-directory mode, so a probe would have measured the base tree rather than the
   change under test. Every mutation was therefore applied in place and restored with digest
   verification. Consequence, stated rather than hidden: `## Probe results` has zero rows and the
   post-join `scratch_workspace.py audit --assert-clean` was not run, because no managed workspace
   existed to audit.
4. **Two `## Card walk` rows are `cited, not covered`, not runner verdicts** — IMPL-03 edge 2 (the
   no-process-group platform, unreachable on this macOS host without falsifying the platform) and
   IMPL-03 edge 4 (the outer bound not shadowing the inner one). Each names two independent
   mechanisms in its row. Neither is a pass and neither is a measured falsification.
5. **The per-agent resolved model and effort are unresolved.** The three writers' returns do not
   state them, and this report does not reconstruct them. Recorded as unresolved in
   `Reasoning tier applied` rather than filled in.
6. **IMPL-01's writer declined to add one refusal a literal reading of an edge bullet suggests** —
   refusing a writer-evidence file that names an owner absent from the admitted `writers`. On the
   single-file path the verifier's own transcript names the verifier's `agentId` as a writer and the
   verifier is never in `writers`, so that refusal would block both real-record runs and
   contradict DoD bullets 1 and 3. The bullet's own trailing clause — "exactly as the single-file
   path already refuses it" — points at the existing refusal, which is what was implemented and
   tested on the new path.
7. **The Python regression gate is red at exit 1** with three failures, every one attributed by
   measurement to something other than this round. See `### The three Python failures`. This is
   reported as a red, not waived.

## Failed / skipped cards

None. All three attempted cards are `implemented`.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-impl-report-20260831-1016.md`
  using this exact implementation-report path; never discover or substitute it. The verifier owns
  the holistic regression audit, the independent falsification of every card, and the two
  `cited, not covered` rows above.
- The verifier should also measure and emit the standalone-package rehydration deadlock recorded in
  `### Round-2 admission`, which this round deliberately did not fix.
- The two `tests.test_report_content_contract` failures concern round 1's committed BLOCKED
  verification report. IMPL-01 makes the producer usable, which is the precondition for a valid
  protected-admission record; discharging that report is a later lifecycle artifact's job, not an
  edit to an immutable one.

## Code-owned cost evidence

```json
{"artifact_commit":"7f50b11102b268798b1f6641ef1e2c22c01c9a01","artifact_path":"docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-impl-report-20260831-1016.md","artifact_sha256":"sha256:c0b8985b078984979a1b861f22b255a647a318390cebafe86113ee82f11e7268","coordination":{"handoffs":3,"launches":3,"provenance":"event-identities","retries":1,"waits":4},"events":[{"id":"round2:launch:iv-01-producer","kind":"launch"},{"id":"round2:launch:iv-02-terminal-gate-test","kind":"launch"},{"id":"round2:launch:iv-03-node-bound","kind":"launch"},{"id":"round2:handoff:iv-01-producer","kind":"handoff"},{"id":"round2:handoff:iv-02-terminal-gate-test","kind":"handoff"},{"id":"round2:handoff:iv-03-node-bound","kind":"handoff"},{"id":"round2:wait:python-tier-01","kind":"wait"},{"id":"round2:wait:python-tier-02","kind":"wait"},{"id":"round2:wait:node-block","kind":"wait"},{"id":"round2:wait:scratch-module-rerun","kind":"wait"},{"id":"round2:retry:context-budget-reapply","kind":"retry"},{"id":"round2:close:integrator","kind":"close"}],"local":{"context_bytes":{"provenance":"context_packet.py full-prefix --toolkit-root /Users/botmateusz/workspaces/claude/claude-skills","value":14439},"prompt_bytes":{"provenance":"exact-iv-guide-bytes","value":27650},"wall_clock_seconds":{"provenance":"sum of four measured gate runs: concurrent_test_run 673.0 s, npm run test 244 s, npm run test:coverage 79 s, tests.test_scratch_workspace_contract rerun 236.6 s","value":1232.6}},"native":{},"schema":"runtime-cost-receipt-v1"}
```

## Handoff

- Source: `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md`
- Scope: `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-01`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-02`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md#IMPL-03`
- State: `implemented`
- Evidence: 7f50b11102b268798b1f6641ef1e2c22c01c9a01; `npm run test` exit 0 in 244 s (round 1: exit 124 at 900 s); `python -m unittest tests.test_protected_runtime_record` 17 tests OK; the IMPL-02 gate-marker probe reversed from `status=0` to `status=1`
- Next: `/impl-verify docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-impl-report-20260831-1016.md`
