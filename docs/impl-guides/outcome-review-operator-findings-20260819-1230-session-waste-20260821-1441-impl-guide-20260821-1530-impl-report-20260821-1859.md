# Implementation Report — make Cycle A's measured delivery contracts readable again

**Delivery round:** 8 of 12

## Summary

- **Source guide:** `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md`
- **Source report:** `docs/audits/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441.md`
- **Goal doc:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md`
- **First guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-2235.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-01`, `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-02`, `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-03`, `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-04`
- **Result commit:** `1bbed981c5511b203540019a4fa2bbd4eb61c462`
- **Toolkit version:** 10.0.0
- **Runtime and workspace mode:** Codex collaboration API; shared working directory. Two disjoint high workstreams were integrated serially by the orchestrator; only the orchestrator staged and committed.
- **Reasoning tier applied:** Workstreams A and B: `high` → `gpt-5.6-sol` at `ultra` effort, per agent. Independent reviews were read-only; no tier was degraded or mixed.
- **Agent bases:** both workstreams began at clean `eb20a11416bbc6f13c51e90bca68cdbadd7cc171`, the admitted base. No recovery was needed.
- **Cycle admission:** typed in-memory replay rehydrated Cycle A rounds 1–6, replayed round 7's implementation and verification plus both outcome reports, then admitted this exact IMPL-01–IMPL-04 set as round 8 of 12 with feedback `none`.
- **Baseline tests:** 1328/1328 at the verified Cycle A head; A and B also recorded their scoped baselines before mutation work.
- **Final tests:** Python 1331/1331 (+3); Node 22.22.3: 357 total / 353 pass / 4 skip / 0 fail.
- **Branch coverage (changed files):** N/A — the changed production paths are Markdown procedures and their contract tests; the documented production floors passed at 94/90/84/85.
- **Mutation score (changed files):** N/A — no mutation-score gate is configured for these paths; byte-restored falsification evidence is recorded in `## Card walk`.
- **Managed-probe capacity evidence:** not applicable — no managed workspace was allocated for this wording-and-reader repair.
- **Managed-probe owner closeout:** not applicable.
- **Source-integrity evidence:** at result commit `1bbed981c5511b203540019a4fa2bbd4eb61c462` and again before report staging: worktree count beyond the primary checkout: 1 (`git worktree list --porcelain | awk '/^worktree / {count += 1} END {print count - 1}'`); `impl-save/*` tag count: 0 (`git tag -l 'impl-save/*' | wc -l`); `worktree-wf_*` branch count: 0 (`git branch --list 'worktree-wf_*' | wc -l`). The one non-primary worktree is the pre-existing `claude-skills-mutation-evidence-1011` on `wip/20260821-1011-mutation-evidence-cycle`, preserved untouched. Before report creation the primary tree was `827002555485f4eeda46af51845abffa3e71968a`; `git status --porcelain=v1 -z | wc -c` → 0, `git ls-files -s | wc -l` → 979, `git ls-files --others --exclude-standard -z | wc -c` → 0, `git config --local --list | shasum -a 256` → `27d3e06bc3a3e94fd0973382fc8ffc79474325c8d94206cf7b64fe54f23be4f0`, and `git for-each-ref | wc -l` → 63. The source commit changes only the six guide-owned paths; no worktree, ref, configuration, or Git-administration mutation was made by this delivery.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` returned `managed_registered_count: 0`, `managed_path_count: 0`, `allocated_bytes: 0`, and `violations: []`.
- **Total cards:** 4 | ✅ 4 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-01` | implemented | `1bbed981c5511b203540019a4fa2bbd4eb61c462`; `LandedDecisionContractTests` proves the published reader, its sole operative home, and contradictory-fallback rejection. |
| `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-02` | implemented | `1bbed981c5511b203540019a4fa2bbd4eb61c462`; `ExecutionPlanTierTests` executes the bounded public reader and planner/adapter tier policy. |
| `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-03` | implemented | `1bbed981c5511b203540019a4fa2bbd4eb61c462`; `RuntimeExecutionContractTests.test_impl_verify_remeasures_report_claims_against_current_evidence` keeps Step 2c independent. |
| `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-04` | implemented | `1bbed981c5511b203540019a4fa2bbd4eb61c462`; bounded launch-brief and workspace-mode tests read the real numbered items. |

Fix level: inline — each repair is one owned procedure/test pair; no shared runtime mechanism was added.

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `edge 1` — producer stays inside the owned item | `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-01` | `tests.test_report_content_contract.LandedDecisionContractTests.test_the_published_reader_matches_inside_the_owned_landed_item` | producer sentence inside the anchored item → ordinary paragraph after its boundary | `match` — immutable raw reader stayed positive but owned operative-reader assertion reddened; restored byte-identically. |
| `edge 2` — no deferred empty-tail fallback | `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-01` | `tests.test_report_content_contract.LandedDecisionContractTests.test_the_owned_landed_unit_rejects_a_later_pass_fallback` | no fallback → later verification may omit tail fields and supply a guessed delivery commit | `match` — contradictory-fallback detector reddened; restored byte-identically. |
| `unit` — compatible phrase is operative | `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-01` | `tests.test_report_content_contract.LandedDecisionContractTests.test_the_owned_reader_rejects_removed_relocated_and_out_of_window_producers` | visible producer phrase → HTML comment, inline code, and fenced-code carriers | `match` — raw reader remained positive while the operative-reader assertion reddened for every inert carrier; restored byte-identically. |
| `integration` — one normative producer home | `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-01` | `tests.test_report_content_contract.LandedDecisionContractTests.test_the_landed_normative_rule_has_one_active_instruction_home` | one landed producer item → second active landed producer item | `match` — active normative-unit count changed from one to two; restored byte-identically. |
| `edge 1` — per-agent rule stays inside bounded Step 4 | `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-02` | `tests.test_runtime_execution_contract.ExecutionPlanTierTests.test_published_wave_reader_stays_inside_ownership_first_planning` | operative `per-agent` clause → clause outside the bounded planning range | `match` — bounded public-reader assertion reddened; restored byte-identically. |
| `edge 2` — session-wide is not per-agent | `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-02` | `tests.test_runtime_execution_contract.ExecutionPlanTierTests.test_planner_and_adapter_share_the_tier_boundary_policy` | per-agent selector clause → session-wide selector clause | `match` — planner/adapter tier-direction assertion reddened; restored byte-identically. |
| `unit` — reader-compatible wording remains exact | `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-02` | `tests.test_runtime_execution_contract.ExecutionPlanTierTests.test_published_wave_reader_stays_inside_ownership_first_planning` | `per-agent` → `per-worker` in the bounded clause | `match` — public-reader regression reddened; restored byte-identically. |
| `integration` — boundaries are real list items | `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-02` | `tests.test_runtime_execution_contract.ExecutionPlanTierTests.test_published_wave_reader_stays_inside_ownership_first_planning` | live bounded planner range → fenced whole-range and continuation-only marker variants | `match` — Markdown operative-content reader refused both compatibility-only forms; restored byte-identically. |
| `edge 1` — report remains a claim set | `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-03` | `tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_impl_verify_remeasures_report_claims_against_current_evidence` | claim set to re-measure → current accepted evidence | `match` — Step 2c claim/evidence assertion reddened; restored byte-identically. |
| `edge 2` — compatible phrase cannot move outside Step 2c | `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-03` | `tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_impl_verify_remeasures_report_claims_against_current_evidence` | live Step 2c reader phrase → same phrase outside Step 2c | `match` — bounded Step 2c derivation reddened; restored byte-identically. |
| `unit` — independent remeasurement remains explicit | `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-03` | `tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_impl_verify_remeasures_report_claims_against_current_evidence` | `run the readings yourself` → an unrecognised equivalent | `match` — published-reader and derived instruction assertion reddened; restored byte-identically. |
| `integration` — inverse wording is rejected | `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-03` | `tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_impl_verify_remeasures_report_claims_against_current_evidence` | independent Step 2c → report-preferred disagreement variants | `match` — exact and grammatical inverse variants reddened; restored byte-identically. |
| `edge 1` — shared and isolated boundaries stay truthful | `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-04` | `tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_workspace_mode_binds_verification_and_launch_environment` | shared-before-launch and isolated-own-HEAD split → one undifferentiated pre-launch rule | `match` — workspace-mode contract reddened; restored byte-identically. |
| `edge 2` — host facts stay in the launch brief | `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-04` | `tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_published_launch_brief_reader_is_positive_and_bounded` | bounded host facts → same facts outside the brief | `match` — bounded host predicate reddened; restored byte-identically. |
| `edge 3` — compatible list prefix is non-vacuous | `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-04` | `tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_published_launch_brief_reader_is_positive_and_bounded` | reader-compatible `\n - ` item prefix → indented zero-count form | `match` — exact source-reader count became zero and assertion reddened; restored byte-identically. |
| `unit` — end boundary is required | `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-04` | `tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_published_launch_brief_reader_is_positive_and_bounded` | real Step 3 boundary → removed boundary | `match` — reader raised its boundary error rather than reporting a measurement; restored byte-identically. |
| `unit` — boundary cannot be fenced compatibility text | `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-04` | `tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_published_launch_brief_reader_is_positive_and_bounded` | operative numbered item → fenced copy plus unrelated Step 3 | `match` — Markdown item parser rejected the marker; restored byte-identically. |
| `integration` — bounded brief and workspace split agree | `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-04` | `tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_published_launch_brief_reader_is_positive_and_bounded`, `tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_workspace_mode_binds_verification_and_launch_environment` | separately move host facts outside the bounded brief and replace isolated own-HEAD verification with the shared pre-launch rule | `match` — the bounded-reader and workspace-mode assertions reddened on their respective direct mutations; restored byte-identically. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Architectural changes

- Outcome readers now bind to one real normative Markdown unit and reject inert compatibility carriers.
- Planner, verifier, and launch readers parse their operative bounded instructions rather than rely on broad raw-text presence.

## Warnings

`start-impl/SKILL.md` is 32,999 B against its 33,000 B target. The payload gate passed, but this mandatory path has 1 B of target headroom.

## CLAUDE.md Changes Made

None — this guide's declared scope excludes `CLAUDE.md` and introduces no new project-level
convention. This is recorded as the scope-bound exception to the generic post-wave update step.

## Deviations from plan

- The generic `start-impl` post-wave `CLAUDE.md` update was not made: the explicit guide scope is
  limited to its six owned paths and no durable project convention changed. The exception is
  recorded rather than silently expanding the delivery.
- A lint-only `C405` correction was made before the final gate run. A prior process that did not
  retain a complete traceback was not accepted as evidence; the final verbose discovery completed
  1331/1331.

## Failed / skipped cards

None. All four admitted cards are implemented.

## Follow-up

- **Verify next:** in a fresh session run `/impl-verify docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530-impl-report-20260821-1859.md`.

## Handoff

- Source: `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md`
- Scope: `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-01`, `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-02`, `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-03`, `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md#IMPL-04`
- State: implemented
- Evidence: `1bbed981c5511b203540019a4fa2bbd4eb61c462`; strongest targeted command `python3 -m unittest tests.test_report_content_contract tests.test_runtime_execution_contract`; Python 1331/1331 and Node 357 total (353 pass / 4 skip / 0 fail) on Node 22.22.3; all documented local gates green.
- Next: `/impl-verify docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530-impl-report-20260821-1859.md`
