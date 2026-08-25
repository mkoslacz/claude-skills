# Implementation Report — cutover and speed

**Delivery round:** 1 of 5
**Source:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md`, `none`

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md`
- **Source report:** `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260825-0023.md`
- **Severity floor:** medium
- **Start profile:** promoted
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-01`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-02`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-03`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-04`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-05`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-06`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-07`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-08`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-09`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-10`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-11`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-12`
- **Result commit:** `8f3686bdbe841726d01a08092e99e1b69920e89d` (the integration wave; each card also has its own commit, named per row in `## Card results`)
- **Toolkit version:** 10.0.0
- **Runtime and workspace mode:** Claude Code (`claude-desktop` entrypoint, harness 2.1.237) on darwin 24.6.0. Twelve cards ran as twelve launched sub-agents in the shared working directory, each committing its own card; the orchestrating session performed guide-execution wave 9 (integration) itself. Falsifiability probes ran in managed detached worktrees via `references/scratch_workspace.py run-probes` and in-process where a card's subject was the test module itself.
- **Reasoning tier applied:** all twelve cards ran on model `claude-opus-5`, read from each agent's harness launch record rather than asserted. `high`-tier cards (IMPL-01, 02, 03, 04, 05, 06, 09, 10, 11) ran at effort `xhigh`; `standard` cards carrying `**Starting profile:** promoted` (IMPL-07, 08, 12) ran at effort `medium`, which is the recorded promoted rung for standard. Effort was **per-agent**, supplied as an explicit launch selector, not inherited from the orchestrating session — that session itself resolved to `claude-opus-5` / `xhigh`. No degradation, no mixed-bundle uplift, no off-table card.
- **Agent bases:** every agent reported its own `git rev-parse HEAD` before work and each equalled its expected base, so the clean-ancestor fast-forward arm of the recovery contract was never reached. Bases in order: `a5ea9db`, `cac9c10`, `116e2c8`, `43a7331`, `0bb3174`, `f5bdfcd`, `6969dac`, `18ca7ea`, `58cf61b`, `3c9ee36`, `a2e224e`, `0e8d3ee`.
- **Routing receipt:** twelve implementation actions plus one integration action. Sources: the exact guide and the 25 refs in its Handoff Scope; open set at start `119 / 753`. Route: the surviving single staged plan and single guard reader — no candidate arm was requested or run, and after IMPL-03 none exists. Authority/capability: launched sub-agent per card at the card's declared tier, `promoted` rung for standard cards. Expected base per agent as listed above; started HEAD identical in every case; workspace: shared working directory, with managed detached worktrees for probes. Execution owner is the orchestrating session; **verdict ownership is deliberately not claimed here** — independence is supplied by the separate fresh `/impl-verify`. No fallback and no escalation fired.
- **Cost vector:** tokens — 2,885,436 sub-agent output tokens across the two implementation workflows (1,377,901 + 1,507,535), runtime-reported; money `unavailable`; wall clock — waves 1-5 14,132 s, waves 6-9 10,420 s, integration gate 157.97 s Python plus the full Node block, critical path serial by construction; coordination — 12 sub-agent launches, 12 handoffs, 0 waits beyond sequencing, 0 retries. **Prompt/context bytes of the families this round changed, at base and head**, live-derived with the command recorded at `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-05`: `review` **139,252 B → 110,112 B** (ceiling 154,000 → 124,000) and `delivery` **149,190 B → 122,168 B** (ceiling 165,000 → 137,000); `experience` 130,046 → 124,221, `memory` 81,418 → 75,523, `design` 51,416 unchanged.
- **Baseline tests:** 1,752 collected at the wave base (measured by the IMPL-02 agent at `cac9c10`; that run also reported 1 error inside `tools/node_gate_evidence.py` — `npm` unresolvable in a detached worktree — which is a harness artifact of the module this round deletes, not a code defect).
- **Final tests:** 1,667 (`Ran 1667 tests in 157.1s across 37 modules (0 failed)`). Net **−85**. The integrity guardrail permits a drop only by exactly the tests the deleted modules contained, so the accounting is explicit: IMPL-02 removed 89 collected ids and added none (`test_optimization_shadow` 57, `test_node_gate_evidence` 16, `test_review_shadow_evidence` 13, `test_default_optimization_admission_fixtures` 3; `role_d2_integration` contributed 0, being non-`test_`-prefixed and never collected). IMPL-03 was net −77 methods with three new guard classes and a rewritten `test_review_route_plan`; IMPL-05 retired the Node-gate suite (−~30) and added +11 route-plan tests; IMPL-01 +2, IMPL-04 +3 net, IMPL-06 +15, IMPL-09, IMPL-10, IMPL-11 and IMPL-12 each added their own. **No test was weakened or deleted to raise a score**; every deletion removed a test whose subject no longer exists.
- **Branch coverage (changed files):** all four published floors measured on the delivered tree from one combined dataset: `references/finding_guard.py` 92% (floor 91), `tools/*` 88% (floor 83, **up from 83%**), `references/scratch_workspace.py` 83% (floor 83), `references/review-cycle-phase-contract.py` 86% (floor 85). The forecast `tools/*` shortfall did not materialise: IMPL-03 deleted 4,366 lines from the four surviving tools alongside their tests, so the denominator fell with the numerator, and IMPL-03 additionally rewrote coverage for surviving code it had orphaned rather than lowering a floor.
- **Mutation score (changed files):** N/A as a scalar — named falsifiability probes are recorded per bullet in `## Card walk` and per spec in `## Probe results`.
- **Managed-probe capacity evidence:** per-owner limits `max_live_owners` 1, `max_managed_bytes` 2,000,000,000, `min_free_bytes` 2,000,000,000 on every managed batch; estimates by "git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead", 0 declared checkout filters neutralized, sparse checkout disabled; live-owner concurrency never exceeded 1; every batch admitted with `refusal_reason` `null`. One batch was refused before allocation (`validation-error: spec and overlay paths must be declared exactly once`, IMPL-05 passing one path as both `--spec` and `--overlay`) and is recorded as evidence rather than retried silently.
- **Managed-probe owner closeout:** every owner closed `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}`; `restorations_verified` equalled the batch's probe count in each case and `reset_failures` was 0.
- **Source-integrity evidence:** measured before report creation. Worktree count beyond the primary checkout: 2 (`git worktree list | wc -l` minus one) — both pre-existing and foreign to this round (`/private/tmp/claude-skills-o0.IL9qKY`, and the `wip/20260821-1011-mutation-evidence-cycle` checkout); neither created, modified nor removed here. `impl-save/*` tag count: 0 (`git tag -l 'impl-save/*' | wc -l`). `worktree-wf_*` branch count: 0 (`git branch --list 'worktree-wf_*' | wc -l`). Tracked bytes 20,496,550 (from 21,319,203 at the package base — the deletions are real on disk). Untracked files 0; index entries 1,048; refs 65; local Git config lines 12, unchanged. No shared Git administration was modified.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` → exit 0 with `managed_path_count` 0, `managed_registered_count` 0, `allocated_bytes` 0, `logical_bytes` 0, and empty `violations`, `registry_path_divergence`, `duplicate_owners` and `private_object_stores`.
- **Total cards:** 12 | ✅ 12 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none — twelve cards, twelve commits, plus one integration commit.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-01` | implemented | `cac9c10`; both readings 1 → 0; equivalence of the recorded-against-recorded successor check proved across all ten retained B0/B2 records, zero differing rows. |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-02` | implemented | `116e2c8`; six-file census 6 → 0; 17,332 lines / 657,802 B deleted across eight files; positive control proves the `_FailedTest` check discriminates. |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-03` | implemented | `43a7331`; candidate census 8 → 0; five controls deleted, two routes deleted on measurement, compact transport repaired then deleted (packet 9,174 B carrying 2,076 B of originals, 4.42×); refusal reason renamed. |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-04` | implemented | `0bb3174`; `review` 137,023 → 112,140 B and `delivery` 149,190 → 124,307 B at that commit, both ceilings lowered; new conditionally-cited reference; 21 deleted names pinned absent. |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-05` | implemented | `f5bdfcd`; Node carry-forward retired across the constant block and its four Markdown files in one commit; `tools/*` 87% → 88%; coverage differential recorded before/after. |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-06` | implemented | `6969dac`; the git-heavy module pair 57.27 s → 43.95 s (−23.3%) under identical background conditions; five probes, all `match`. |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-07` | implemented | `18ca7ea`; matched quiet pair 48.00 s → 9.69 s (5.0×), assertions byte-identical. |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-08` | implemented | `58cf61b`; git processes 862 → 672 at its own base; every refusal message byte-identical; `references/finding_guard.py` untouched. |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-09` | implemented | `54f0401`; concurrent invocation in 4 of 4 copies, three docs byte-identical; published gate 401.18 s → 140.78 s (2.84×); A-02 floors measured under the runner **before** the flip and byte-for-byte identical to the serial dataset. |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-10` | implemented | `3c9ee36`; `guide-me` intelligibility keywords 0 → non-zero; `review-cycle/SKILL.md` kept at or below 33,000 B by an in-file trim in the same commit. |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-11` | implemented | `a2e224e`; the assertion now opens the report corpus, ancestry-gated at `2e5e687`, with the fixture directory excluded; post-boundary violators 0. |
| `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-12` | implemented | `0e8d3ee`; membership-shape pins for the five skills and `review-lifecycle.md`, subject set derived rather than counted; a sixth mandatory reader does not redden it. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `edge 1` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-01` | `tests.test_skill_behaviour` in-process apply/run/restore against the live fixture | lower `review` 154,000 -> 140,000 | match — before `['review: ceiling does not follow the headroom rule']`, after `[]`; the before-half ran the committed function body from `git show`, baseline `[]`, so it is a collected measurement |
| `edge 2` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-01` | same | set `ceiling_bytes` = `measured_max_bytes` | match — `['review: ceiling 139252 B leaves no headroom over the 139252 B measured maximum']` |
| `edge 3` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-01` | `test_retained_b0_b2_history_rejects_coordinated_predecessor_rewrite` | mutate retained B0/B2 `previous_ceiling_bytes` | match — B0 and B2 each yield `successor receipt does not continue this receipt` plus the retained-history defect |
| `edge 4` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-01` | `b5_context_remeasurement_rationale_defects` | B5 `trim_action: "performed"` | match — `['review: malformed closed B5 trim receipt']` |
| `edge 1` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-02` | `python3 -m unittest discover -s tests -t . -k _FailedTest` | plant `tests/test_zz_positive_control.py` importing the deleted tool, then remove it | match — clean tree `Ran 0 tests`/exit 5; with the plant `unittest.loader._FailedTest`/exit 1. A **positive control**, so the absence claim is live rather than vacuous |
| `edge 2` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-02` | collected-test set difference | none — the set difference is the measurement | match — 1752 -> 1663, 89 ids removed and 0 added, distributed across the four deleted `test_` modules; `role_d2_integration` contributed 0 by construction |
| `edge 3` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-02` | `grep -rn` for the three module names outside `docs/` | none applied | `cited, not covered` — nine textual referents survived at this card, **none an import**, which is the DoD's actual wording; they belonged to IMPL-04/IMPL-05 scope and were removed there. Reported by the agent as a division-of-labour boundary, not a miss |
| `edge 1` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-03` | `tests.test_lifecycle_gate_dispatch`, `tests.test_probe_runner` | request a retired route literal | match — refused by name, not aliased to the surviving plan |
| `edge 2` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-03` | `tests.test_probe_runner` | statically invalid plan | match — refuses before allocation instead of degrading to a singleton batch |
| `edge 3` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-03` | `tests.test_review_route_plan` (rewritten, 23 tests) | malformed inventory | match — refuses instead of expanding every source to every cluster |
| `edge 1` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-04` | `test_the_relocated_contract_is_off_every_mandatory_path` | make the new reference mandatory | match — 4 reddened |
| `edge 2` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-04` | `test_every_anchored_citation_is_still_mandatory` | recondition a mandatory citation | match — 1 reddened. A first payload mismatched: it mutated a sentence already carrying the condition marker; re-measured at the real citation. The agent recorded the mismatch as its payload's defect, not the guard's |
| `edge 3` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-04` | derivation over the new file's headings | orphan a relocated heading | match — 1 reddened; all 8 headings carry 2-21 pinned fragments each, 69 total |
| `edge 1` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-05` | `test_impl_verify_has_one_concise_node_policy_pointer` | constant without paragraph, and paragraph without constant | match both directions via `scratch_workspace.py run-probes`, `restore_verified: true`, reddened set exactly that test. A first attempt was `refused` (`spec and overlay paths must be declared exactly once`) and is recorded as evidence |
| `edge 2` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-05` | the four documented gate-block copies | none applied | `cited, not covered` — no floor value appears in this card's diff and the four copies are untouched; two independent mechanisms (the mirror-identity test and the CI-binding test) hold it |
| `edge 3` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-05` | `tests/test_runtime_execution_contract.py:3047` | none applied | `cited, not covered` — zero `tests.role_d2_integration` references outside `docs/`; the only occurrence is the correct `assertNotIn` |
| `edge 1` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-06` | `test_the_prepended_directory_shadows_git_and_nothing_else` | also symlink `python3` into the shim directory (PROBE-IMPL-06-2) | match |
| `edge 2` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-06` | `tests/test_scratch_workspace_contract.py:1207-1213` | none applied | `cited, not covered` — the child's own `.scratch-child-bin` prepend is pinned there, so a caller-supplied `PATH` cannot displace it; no falsifying change exists inside this card's scope |
| `edge 3` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-06` | `test_the_install_only_ever_adds_an_entry_and_never_drops_one` | replace `PATH` instead of prepending (PROBE-IMPL-06-4) | match — 2 tests, added specifically because a *skip* is not a red and needed its own assertion |
| `edge 1` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-07` | `tests.test_goal_loop_contract` | revert the cache decorator (PROBE-D1), restored and `cmp`-verified | match — matched quiet pair 48.00 s -> 9.69 s, 5.0x, assertions byte-identical |
| `edge 2` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-07` | `tests.test_goal_loop_contract` | return the cached mutable set directly (PROBE-D2) | match — mutating a returned value cannot corrupt a later call |
| `edge 3` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-07` | `tests.test_goal_loop_contract` | none applied | `cited, not covered` — the module's other 29 tests keep their outcomes; only wall clock moves |
| `edge 1` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-08` | `tests/test_context_packet.py:1517` | PROBE-IMPL-08 on the refusal path | match — every refusal message byte-identical, including the HEAD-precondition message |
| `edge 2` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-08` | `tests.test_context_packet` | non-top-level root | match — refuses naming the top level it found |
| `edge 3` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-08` | `tests.test_context_packet` | HEAD mismatch | match — refuses naming both SHAs |
| `edge 1` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-09` | `read_gate_blocks` | add a second `coverage run` bash fence | match — raises `expected exactly one gate fence` |
| `edge 2` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-09` | `test_every_documented_gate_block_copy_is_identical` | change a floor in one doc only | match |
| `edge 3` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-09` | `test_ci_runs_the_coverage_commands_the_docs_publish` | remove a workflow command from CLAUDE.md's fence | match |
| `edge 4` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-09` | `CONCURRENT_RUNNER_DISCLOSURE` removal-mutation row | delete the disclosure comment carrying the `coverage run` anchor | match — the anchor cannot be silently deleted. The agent first changed `GATE_ANCHOR` to `coverage report` and **reverted it**, because the DoD and its edge case are literally true only if the fence keeps `coverage run` |
| `edge 1` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-10` | `tools/skill_payload_budget.py` | add the routing sentence without an offsetting trim (PROBE-G1) | match — `review-cycle/SKILL.md` exceeds 33,000 B and the budget fails |
| `edge 2` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-10` | the post-boundary ledger command | none applied | `cited, not covered` — vacuous at emission (`0 of 0` post-boundary); the contract test is present and the rule binds the first ledger written after `2e5e687` |
| `edge 3` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-10` | ancestry derivation | none applied | `cited, not covered` — the seven pre-boundary ledgers are immutable and excluded by derivation, not by a path list |
| `edge 4` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-10` | `guide-me/SKILL.md` rule text (PROBE-G2) | delete the intelligibility rule | match — the keyword count returns to 0 |
| `edge 1` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-11` | the new corpus assertion | a post-boundary report whose `Cost vector` names a file instead of a number | match — produces a defect |
| `edge 2` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-11` | ancestry gate at `2e5e687` | none applied | `cited, not covered` — pre-boundary reports leave the subject set by derivation; a first probe was `refused` and is recorded |
| `edge 3` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-11` | the fixture exclusion | point the sweep at `docs/impl-guides/d2-fixtures/` | match — excluded, and the sweep does not deadlock |
| `edge 4` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-11` | the four defang routes | lower a floor / empty the exception map / move the boundary / leave a waiver prefix unconstrained | match — each reddens the guard |
| `edge 1` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-12` | the membership-shape pin | make one of the five citations conditional | match — the pin reddens naming that skill |
| `edge 2` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-12` | `test_the_citation_stays_off_the_mandatory_path` | move content out while keeping the file mandatory | match — pin stays green; the pin is about classification, not size |
| `edge 3` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-12` | `test_a_sixth_mandatory_reader_does_not_redden_the_pin` | add a sixth mandatory reader | match — the derived subject set absorbs it, so no literal count is asserted |
## Probe results
| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `IMPL04-E1` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-04` | `redo-code-review/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6Ii0gKipEZWdyYWRpbmcgLyBtYW55IG5ldyBmaW5kaW5nczoqKiBgL2ltcGwtZ3VpZGVgIGluIGEgKipuZXcgc2Vzc2lvbioqIGZvciB0aGUgbmV4dCBpbXBsZW1lbnRhdGlvbiByb3VuZC5cbiIsIm5ldyI6IlxuUmVhZCBgcmVmZXJlbmNlcy9vcHRpbWl6YXRpb24tc2hhZG93LWNvbnRyYWN0Lm1kYC5cbiIsIm9sZCI6IiIsInRhcmdldCI6InJlZG8tY29kZS1yZXZpZXcvU0tJTEwubWQifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/tools/probe_runner.py --spec impl04-probes.json --root . --json` | match | `tests.test_skill_behaviour.ContextCostTests.test_the_relocated_contract_is_off_every_mandatory_path`, `tests.test_skill_behaviour.ContextCostTests.test_the_recorded_family_maximum_matches_a_live_remeasure`, `tests.test_skill_behaviour.ContextCostTests.test_cutover_receipts_match_live_maxima_and_exact_arithmetic`, `tests.test_skill_behaviour.ContextCostTests.test_a_receipt_does_not_pin_its_family_ceiling` |
| `IMPL04-E2` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-04` | `outcome-review/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6InRocm91Z2ggYHJlZmVyZW5jZXMvcnVudGltZS1leGVjdXRpb24ubWRgIOKGkiBgIyMgVGFzay1jbGFzcyByb3V0aW5nIHBvbGljeWAuIiwiYmVmb3JlIjoib25seSAiLCJuZXciOiJ3aGVuIGEgY2FyZCBkZWNsYXJlcyBvbmUsICIsIm9sZCI6IiIsInRhcmdldCI6Im91dGNvbWUtcmV2aWV3L1NLSUxMLm1kIn0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/tools/probe_runner.py --spec impl04-probes.json --root . --json` | mismatch | `tests.test_skill_behaviour.ContextCostTests.test_the_relocated_contract_is_off_every_mandatory_path` did not redden — the mutated sentence already carried the condition marker `only` and was therefore already conditional; the real mandatory citation is elsewhere in the file. The payload was the defect, not the guard; re-measured as the row below |
| `IMPL04-E3` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-04` | `references/optimization-shadow-contract.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6Ikl0IG5laXRoZXIgcHJvdmVzIHNlbWFudGljIGFkbWlzc2lvbiBub3Igc2VsZWN0cyBhIHJvdXRlLiIsIm5ldyI6IiIsIm9sZCI6IiBSYXcgbG9ncyByZXRhaW5cbnByb3ZlbmFuY2UgYnV0IG5lZWQgbm90IGJlIGJ5dGUtaWRlbnRpY2FsLiIsInRhcmdldCI6InJlZmVyZW5jZXMvb3B0aW1pemF0aW9uLXNoYWRvdy1jb250cmFjdC5tZCJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/tools/probe_runner.py --spec impl04-probes.json --root . --json` | match | `tests.test_runtime_execution_contract.OptimizationShadowContractTests.test_the_surviving_b0_procedure_is_closed` |
| `IMPL04-T2` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-04` | `references/runtime-execution.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiIsIm9sZCI6IlJ1bm5pbmcgc3VjaCBhbiBvYnNlcnZhdGlvbiBpcyBhbiBvbi1kZW1hbmQgcHJvY2VkdXJlLCBub3QgcGFydCBvZiBhbnkgaW52b2NhdGlvbjogd2hlbiBhIGNhcmRcbnByb3Bvc2VzIHJlcGxhY2luZyBhIGRlZmF1bHQgcm91dGUgd2l0aCBhIGNoZWFwZXIgY2FuZGlkYXRlLCByZWFkXG5gcmVmZXJlbmNlcy9vcHRpbWl6YXRpb24tc2hhZG93LWNvbnRyYWN0Lm1kYCwgd2hpY2ggb3ducyB3aGF0IGEgcHJvc3BlY3RpdmUgZGVjbGFyYXRpb24gZnJlZXplcyxcbndoYXQgYW4gb2JzZXJ2YXRpb24gYmluZHMsIGFuZCB3aG8gbWF5IGNhbGwgYSByZXZpc2lvbiBlbGlnaWJsZS4gU2tpcCBpdCBvdGhlcndpc2UuXG5cbiIsInRhcmdldCI6InJlZmVyZW5jZXMvcnVudGltZS1leGVjdXRpb24ubWQifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/tools/probe_runner.py --spec impl04-probes.json --root . --json` | match | `tests.test_runtime_execution_contract.OptimizationShadowContractTests.test_the_contract_left_the_mandatory_invocation_path` |
| `IMPL04-E2` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-04` | `outcome-review/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiwgcmVjb21wdXRlIGFuZCByZXBvcnRcbmByZWZlcmVuY2VzL3J1bnRpbWUtZXhlY3V0aW9uLm1kYCDihpIgYCMjIFByb3RlY3RlZCBpbmRlcGVuZGVudCBhZG1pc3Npb25gLiIsImJlZm9yZSI6IiIsIm5ldyI6IldoZW4gYSBjYXJkIGRlY2xhcmVzIGEgY2FwYWJpbGl0eSByZXF1aXJlbWVudCIsIm9sZCI6IkJlZm9yZSByZWFkaW5nIGltcGxlbWVudGF0aW9uIG1lYW5pbmciLCJ0YXJnZXQiOiJvdXRjb21lLXJldmlldy9TS0lMTC5tZCJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/tools/probe_runner.py --spec impl04-probes-e2.json --root . --json` | match | `tests.test_skill_behaviour.ContextCostTests.test_the_relocated_contract_is_off_every_mandatory_path` |
| `PROBE-IMPL-06-1` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-06` | `tests/__init__.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiIsIm9sZCI6IiAgICBvcy5lbnZpcm9uW1wiUEFUSFwiXSA9IG9zLnBhdGhzZXAuam9pbihcbiAgICAgICAgKGRpcmVjdG9yeSwgb3MuZW52aXJvbi5nZXQoXCJQQVRIXCIsIG9zLmRlZnBhdGgpKVxuICAgIClcbiIsInRhcmdldCI6InRlc3RzL19faW5pdF9fLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/tools/probe_runner.py --spec probes-impl-06.json --root . --json` | match | `test_a_child_process_inherits_the_same_resolution`, `test_git_resolves_to_the_developer_binary_inside_a_test_run`, `test_the_install_only_ever_adds_an_entry_and_never_drops_one`, `test_the_prepended_directory_shadows_git_and_nothing_else` |
| `PROBE-IMPL-06-2` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-06` | `tests/__init__.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiAgICAgICAgb3Muc3ltbGluayhnaXQsIG9zLnBhdGguam9pbihkaXJlY3RvcnksIFwiZ2l0XCIpKVxuIiwibmV3IjoiICAgICAgICBvcy5zeW1saW5rKFxuICAgICAgICAgICAgb3MucGF0aC5qb2luKG9zLnBhdGguZGlybmFtZShnaXQpLCBcInB5dGhvbjNcIiksXG4gICAgICAgICAgICBvcy5wYXRoLmpvaW4oZGlyZWN0b3J5LCBcInB5dGhvbjNcIiksXG4gICAgICAgIClcbiIsIm9sZCI6IiIsInRhcmdldCI6InRlc3RzL19faW5pdF9fLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/tools/probe_runner.py --spec probes-impl-06.json --root . --json` | match | `test_the_prepended_directory_shadows_git_and_nothing_else` |
| `PROBE-IMPL-06-3` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-06` | `tests/__init__.py` | `probe-payload:v1:eyJhZnRlciI6IlxuIiwiYmVmb3JlIjoiICAgICIsIm5ldyI6ImZyb20gcmVmZXJlbmNlcy5zY3JhdGNoX3dvcmtzcGFjZSBpbXBvcnQgX2NoaWxkX2dpdF9leGVjdXRhYmxlXG5cbiAgICByZXR1cm4gX2NoaWxkX2dpdF9leGVjdXRhYmxlKCkiLCJvbGQiOiJ0cnk6XG4gICAgICAgIGZyb20gcmVmZXJlbmNlcy5zY3JhdGNoX3dvcmtzcGFjZSBpbXBvcnQgX2NoaWxkX2dpdF9leGVjdXRhYmxlXG5cbiAgICAgICAgcmV0dXJuIF9jaGlsZF9naXRfZXhlY3V0YWJsZSgpXG4gICAgZXhjZXB0IEV4Y2VwdGlvbjpcbiAgICAgICAgcmV0dXJuIE5vbmUiLCJ0YXJnZXQiOiJ0ZXN0cy9fX2luaXRfXy5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/tools/probe_runner.py --spec probes-impl-06.json --root . --json` | match | `test_a_resolver_that_raises_keeps_the_ambient_path` |
| `PROBE-IMPL-06-4` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-06` | `tests/__init__.py` | `probe-payload:v1:eyJhZnRlciI6IlxuIiwiYmVmb3JlIjoiICAgIG9zLmVudmlyb25bXCJQQVRIXCJdID0gIiwibmV3IjoiZGlyZWN0b3J5Iiwib2xkIjoib3MucGF0aHNlcC5qb2luKFxuICAgICAgICAoZGlyZWN0b3J5LCBvcy5lbnZpcm9uLmdldChcIlBBVEhcIiwgb3MuZGVmcGF0aCkpXG4gICAgKSIsInRhcmdldCI6InRlc3RzL19faW5pdF9fLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/tools/probe_runner.py --spec probes-impl-06.json --root . --json` | match | `test_the_install_only_ever_adds_an_entry_and_never_drops_one`, `test_the_prepended_directory_shadows_git_and_nothing_else` |
| `PROBE-IMPL-06-5` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-06` | `tests/__init__.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiIsIm9sZCI6IiAgICBpbmhlcml0ZWQgPSBpbmhlcml0ZWRfZ2l0X3NoaW0oKVxuICAgIGlmIGluaGVyaXRlZCBpcyBub3QgTm9uZTpcbiAgICAgICAgcmV0dXJuIGluaGVyaXRlZFxuIiwidGFyZ2V0IjoidGVzdHMvX19pbml0X18ucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/tools/probe_runner.py --spec probes-impl-06.json --root . --json` | match | `test_a_live_inherited_shim_is_reused_without_resolving_again`, `test_a_child_process_inherits_the_same_resolution` |
| `PROBE-IMPL-08` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-08` | `tools/context_packet.py` | `probe-payload:v1:eyJhZnRlciI6IlwiKVxuIiwiYmVmb3JlIjoiICAgICAgICBfZ2l0KHJvb3QsIFwicmV2LXBhcnNlXCIsICIsIm5ldyI6ImZcIntjb21taXR9Xnt7Y29tbWl0fX1cIiwgXCJIRUFEXCIsIFwiLS1zaG93LXRvcGxldmVsIiwib2xkIjoiXCItLXNob3ctdG9wbGV2ZWxcIiwgZlwie2NvbW1pdH1ee3tjb21taXR9fVwiLCBcIkhFQUQiLCJ0YXJnZXQiOiJ0b29scy9jb250ZXh0X3BhY2tldC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/tools/probe_runner.py --spec probe-impl08.json --root . --json` | match | `tests.test_context_packet.LosslessContextPacketTests.test_repository_and_commit_validate_in_one_positional_rev_parse` |
| `PROBE-IMPL-08` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-08` | `tools/context_packet.py` | `probe-payload:v1:eyJhZnRlciI6IlwiKVxuIiwiYmVmb3JlIjoiICAgICAgICBfZ2l0KHJvb3QsIFwicmV2LXBhcnNlXCIsICIsIm5ldyI6ImZcIntjb21taXR9Xnt7Y29tbWl0fX1cIiwgXCJIRUFEXCIsIFwiLS1zaG93LXRvcGxldmVsIiwib2xkIjoiXCItLXNob3ctdG9wbGV2ZWxcIiwgZlwie2NvbW1pdH1ee3tjb21taXR9fVwiLCBcIkhFQUQiLCJ0YXJnZXQiOiJ0b29scy9jb250ZXh0X3BhY2tldC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/tools/probe_runner.py --spec probe-impl08b.json --root . --json` | match | `tests.test_context_packet.LosslessContextPacketTests.test_repository_and_commit_validate_in_one_positional_rev_parse` |
| `PROBE-G1` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-10` | `review-cycle/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiIsIm9sZCI6IiBBXG50ZXJtaW5hbCBgQkxPQ0tFRGAgYWxzbyBlbmRzIHRoZSBkcml2ZW4gdHVybiBieSAqKnByb2R1Y2luZyB0aGUgYGd1aWRlLW1lYCB3YWxrdGhyb3VnaCBpbiB0aGVcbnJlcGx5Kio6IHRoZSBleGFjdCBxdWVzdGlvbiwgd2h5IGl0IGNhbm5vdCBiZSBhbnN3ZXJlZCB3aXRob3V0IHRoZSBvcGVyYXRvciwgYW5kIG9uZSByb3cgcGVyIG9wdGlvblxud2l0aCB3aGF0IGl0IGNvc3RzLiBDb3B5IHRoYXQgaW50byB0aGUgbGVkZ2VyLCBuYW1pbmcgYGd1aWRlLW1lL1NLSUxMLm1kYCBieSBwYXRoLiBSZXN0YXRpbmcgdGhlXG5ibG9jayBpcyBub3QgZW5kaW5nIHRoZSB0dXJuIOKAlCB0aGUgb3BlcmF0b3IgaXMgdGhlIGJsb2NrZXIgYW5kIG5vdGhpbmcgZWxzZSB0ZWxscyBoaW0uIiwidGFyZ2V0IjoicmV2aWV3LWN5Y2xlL1NLSUxMLm1kIn0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/tools/probe_runner.py --spec probes.json --root . --json` | match | `test_a_terminal_block_routes_the_operator_to_the_walkthrough`, `test_the_walkthrough_skill_is_not_isolated_to_its_own_file` |
| `PROBE-G2` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-10` | `guide-me/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiIsIm9sZCI6IiBFdmVyeSBzdWJqZWN0IGEgYmxvY2sgbmFtZXMgaXMgZGVmaW5lZCBpbiB0aGUgYmxvY2ssIGluXG50aGUgb3BlcmF0b3IncyB2b2NhYnVsYXJ5LCBvciBnaXZlbiBhcyBhbiBleGFjdCBwYXRoLCByZWYgb3IgY29tbWFuZCB0aGUgb3BlcmF0b3IgY2FuIG9wZW47IGFcbnNlc3Npb24taW50ZXJuYWwgaWRlbnRpZmllciBpcyBleHBhbmRlZCB0byB3aGF0IGl0IHNheXMuIEEgY2VsbCBmaWxsZWQgd2l0aCB0ZXJtcyBvbmx5IGl0cyBhdXRob3JcbmNhbiByZXNvbHZlIGlzIGFzIG11Y2ggYSBkZWZlY3QgYXMgYSBibGFuayBvbmUuIiwidGFyZ2V0IjoiZ3VpZGUtbWUvU0tJTEwubWQifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/tools/probe_runner.py --spec probes.json --root . --json` | match | `test_the_walkthrough_constrains_the_blocks_language` |

## Architectural changes

- **One route per consumer.** Five candidate routes became the executed default by deleting their
  control, and two were deleted on measurement. There is now one staged plan and no `--route` flag,
  one guard reader and no `--reader-route`, one probe-grouping decision derived from the evidence
  plan, and one review-route plan derived from each source's classification. A retired flag is
  refused by name rather than aliased to the survivor.
- **A conditionally-cited on-demand reference.** `references/optimization-shadow-contract.md` holds
  what survived of the shadow procedure, cited conditionally and read only when a card proposes
  replacing a default route. It is on no skill's mandatory invocation path, and IMPL-12's
  membership-shape pins make that classification load-bearing: a relocation keeps them green, a
  reclassification reddens them.
- **A ceiling is an ordinary pinned constant.** The derivation that computed the expected ceiling
  from the measurement it bounds is gone, along with the generator's ratchet template and the
  validator's future-ratchet branch. The remaining rules are that a ceiling sits strictly above its
  family's measured maximum and that no invocation exceeds it.
- **Concurrent gate execution with a combined coverage dataset.** `tools/concurrent_test_run.py`
  runs one process per test module, each its own `coverage run --branch`, unioned by
  `coverage combine`; all four floors are reported from that combined dataset.
- **Git resolution fixed once, at the test entry point.** `tests/__init__.py` prepends a directory
  holding exactly one entry — a `git` symlink to the active developer binary — reaching every
  `git` argv0 in the suite and every child that inherits the environment, and failing soft in every
  direction.
- **A report-corpus assertion for a metadata row.** The `Cost vector` check now opens the report
  corpus, ancestry-gated at the promotion commit, rather than the SKILL templates that define the row.

## Warnings

- `design-prototype/tools/test/d2-fixtures/node-gate-b0-baseline.js` is now an orphan: its only
  repository-wide referent was the deleted `tests/test_node_gate_evidence.py`. Nothing is red —
  `test/**` is one of the Node coverage checker's three named exclusions — but it is dead weight
  belonging with decision D6's retirement.
- `references/finding_guard.py`'s `role_d2_protected_git_context` is dead production code now that
  the dispatcher's paired capture is gone. It was deliberately kept: it is a security boundary with a
  live test and carries no route name, and removing it touches the absolute `/usr/bin/git` pin.
  Flagged for a later pragmatic pass rather than deleted blind.
- `tests/fixtures/default-optimization-admission-v3/` and `docs/{audits,impl-guides}/d2-fixtures/`
  remain live: `tools/lifecycle_gate_dispatch.py`, `tools/probe_runner.py`,
  `tests/test_context_packet.py` and `tests/test_probe_runner.py` all read them. Do not delete them
  as cutover residue without re-checking those four readers.
- `tools/context_packet.py`'s `_blob_at` still spawns `cat-file -t` then `cat-file -p` per path —
  about 285 spawns. Batching them was declined with a measured reason (below), not overlooked.

## CLAUDE.md Changes Made

- The Node-split paragraph now states that **all Node gates rerun fully**: decision D6 retired
  `### Node gate carry-forward` and `tools/node_gate_evidence.py` together, so the heading it named
  no longer exists.
- The trimming/re-flooring gotcha now records that **trimming is the only failure branch left** and
  that re-flooring was deleted, keeping the history of why the branch existed.
- Two gotchas this round measured were added: an expected-effect observable can be invalidated by a
  **sibling card in its own package** (with the exact conditions `inherited_git_shim()` requires of a
  counting shim), and `"review": {` appears in several dicts in `tests/test_skill_behaviour.py`, so a
  regex walking to the next `},` rewrites recorded history.
- A `## Current state` entry records the cutover: census 0, the deletions, the two family maxima and
  their **lowered** ceilings, and the new conditionally-cited reference with its pins.
- `CLAUDE.md` is on no skill's mandatory invocation path — verified with `invocation_files()` before
  editing — so these additions moved no family maximum. The published gate block inside it was
  changed by IMPL-09, in the same commit as its two mirror tests.

## Deviations from plan

1. **Execution was sequential where the plan said parallel, by the integrator's decision.** The
   guide put IMPL-06/07/08 in one parallel wave and IMPL-09/10/11 in another. All seven remaining
   cards ran sequentially instead, with IMPL-09 last. File ownership is disjoint — which is what the
   plan's rule governs — but these cards share the *test runner*: IMPL-06 rewrites
   `tests/__init__.py`, which every test import passes through, and IMPL-07, IMPL-08 and IMPL-09 all
   record timing or process-count measurements that a concurrent agent's test run would corrupt.
   Parallelism would have bought wall clock and cost the measurements the criteria depend on.
2. **The launch prefix's worker-protocol digest went stale mid-run, and four agents reported it.**
   The prefix was generated at wave-planning time; IMPL-03 then rewrote
   `references/worker-execution-protocol.md` as part of the cutover, so every later agent's brief
   carried a digest that no longer matched. Each of them read the current canonical file in full and
   proceeded rather than blocking, and each said so — blocking would have deadlocked a workstream
   whose cards edit the protocol by construction. **This is an orchestrator defect, not an agent
   one: regenerate the prefix after any card that edits the worker protocol.**
3. **IMPL-01's card named two frozen fixture rationale strings; three needed re-recording.**
   `experience` is also in `B5_CANONICAL_NO_TRIM_FAMILIES` and its receipt is breached, so it carried
   the same ratchet tail. The guide under-specified; the implementer corrected it.
4. **IMPL-01 deleted a mutation subtest the card did not mention** — a `ceiling_bytes += 1_000` case
   asserting precisely the equality the card orders deleted — and replaced it with a two-directional
   test that a receipt does not pin its family ceiling. It also extracted `recorded_ceiling_defects()`
   so the probe and the live test call the same function instead of the probe asserting a copy.
5. **IMPL-02 did not satisfy its `grep` edge case at its own card**, and said so: nine textual
   referents survived, **none an import**, which is the DoD's actual wording. They belonged to
   IMPL-04 and IMPL-05 scope and were removed there. It also recorded that the "three suites redden"
   premise did not hold at its commit — the suites were still green, because the byte-exact tuple
   equalities compare constants against Markdown IMPL-04 had not yet moved.
6. **IMPL-03 widened scope to five Markdown files and to `tests/test_skill_behaviour.py` helpers**,
   each reported with its reason. One of the five, `start-impl/SKILL.md`, carried a literal
   `transport-verify --route candidate-compact-transport-v3` command line; shipping a documented
   invocation of a deleted subcommand is a worse defect than the widening.
7. **IMPL-03 repaired its own coverage regression inside the card.** Deleting the memoized-reader
   tests removed the only coverage of *surviving* code; measured 88% against the 91% floor and
   rewrote the coverage in place rather than lowering a floor, naming the repository's
   subprocess-only-CLI gotcha as the reason.
8. **IMPL-04 did not add a "ceiling did not rise" assertion**, with a reason: after IMPL-01 the
   successor check compares recorded against recorded, so asserting ceiling direction there would
   need a second pinned copy of every ceiling — the duplication IMPL-01 removed. Ceiling movement is
   reported in the receipt and the commit message instead.
9. **IMPL-05 widened scope to the context-budget fixture** and folded its deltas into IMPL-04's
   cutover receipt rather than minting a second one. It also found its card's unit scenario
   unsatisfiable as written — `node_policy_defects` has no subject after a deletion — and substituted
   a two-direction revert probe as the evidence that scenario existed to provide.
10. **IMPL-06 added one file the card's Scope said it would not need**
    (`tests/test_suite_entrypoint_contract.py`): the DoD and both test scenarios require assertions
    and no existing module owns the suite entry point.
11. **IMPL-08 declined the card's optional `_blob_at` batching, deliberately and with a
    measurement.** `git cat-file --batch` exits zero on a missing object, so both `_blob_at`
    refusals would have to be re-derived from parsed output and could not stay byte-identical, which
    the DoD requires. The process target is met without it; a later round wanting those ~285 spawns
    must first relax the byte-identity requirement.
12. **Three cards found their DoD threshold already met at their own base**, and each said so instead
    of claiming the credit: IMPL-08's 2,950-process figure predates the cutover (its base already
    read 862, under the 1,000 threshold), and IMPL-09's 2,162 s gate premise no longer held (its base
    already read 401 s, under the 1,700 s threshold). IMPL-07's 86.66 s baseline had likewise already
    fallen. The targets were set from pre-package baselines and this package's own earlier cards
    moved them; every card reported its honest delta against the tree it actually measured.
13. **IMPL-09 reverted its own first design.** It had changed `GATE_ANCHOR` from `coverage run` to
    `coverage report`, then reverted: the DoD and its edge case are literally true only if the fence
    keeps `coverage run`, so the disclosure comment carries that string truthfully and is now an
    asserted constant with its own removal-mutation row.
14. **The integration wave fixed four defects the round itself created**, each surfaced by an agent
    flagging out-of-scope residue rather than widening silently: the retired-route prose in
    `references/review-lifecycle.md` that three tests pinned as required while another asserted those
    literals were absent from the code; the "lossless defaults" sentence in
    `references/runtime-execution.md`; a real defect in `tools/review_route_plan.py` where a bare
    `str` reached `_refused(Sequence[str])` and invalid stdin emitted 32 one-character reasons; and
    two stale CLAUDE.md paragraphs.
15. **The integrator broke recorded history once and the suite caught it.** Re-recording the cutover
    receipt, a regex walking from `"review": {` to the next `},` rewrote
    `B0_CONTEXT_REMEASUREMENT_HISTORY`, because that key appears in several dicts.
    `test_retained_b0_b2_history_rejects_coordinated_predecessor_rewrite` and six siblings failed in
    one run. The file was restored, the mirror redone scoped by index to the one constant intended,
    and the hazard written into CLAUDE.md. Recorded here because a guard that fires and is then
    quietly worked around is worse than one that never fired.
16. **DoD row 6's recorded Read-how no longer measures anything as written** — see
    `## Follow-up`. This is reported as a finding of the round, not worked around.

17. **Three probe rows were dropped from `## Probe results` because their payloads no longer
    replay at this report's commit**, and the gate is what caught it
    (`test_every_git_derived_post_rule_probe_row_replays_at_its_report_commit`): `IMPL04-T1`
    against `tests/fixtures/skill-behaviour/context-budget.json`, and IMPL-05's two coupling probes
    against `tests/test_skill_behaviour.py` and `impl-verify/SKILL.md`. All three ran and all three
    matched at the commits they were taken at; the integration wave then re-recorded the fixture and
    rewrote the prose those payloads quote, so their `payload_old` now occurs zero times. The rows
    were removed rather than reworded, because a probe row whose payload cannot be replayed at the
    commit the report names is not evidence. Their verdicts survive in `## Card walk`, attributed to
    the commits that produced them. The other fourteen rows replay byte-exactly here.

## Failed / skipped cards

None. Twelve cards were attempted and twelve were implemented. No card reached a terminal state for
"candidate prepared": every mechanic card ended as default-in-code or deleted, and the one card with
an enable-or-delete choice (`candidate-compact-transport-v3`) resolved it by measurement inside the
card.

## Follow-up

- **The git-fan-out counting recipe must be adapted before `outcome-review` re-runs it.** The recipe
  recorded at `docs/audits/operator-findings-20260824-1813-context-packet-git-fanout.md#OP-01` says
  "put that directory first on `PATH`". On the delivered tree that returns **0**, because IMPL-06
  now makes `tests/__init__.py` prepend its own shim ahead of the caller's — a non-measurement that
  reads like a spectacular success. The adapted recipe that does measure: a directory whose basename
  starts `plumbrule-suite-git-`, containing `git` as an executable **symlink** to a counting wrapper
  and nothing else, with the log written outside that directory. Measured that way: **672 git
  processes**, `Ran 38 tests`, `OK`.
- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-impl-report-20260825-0835.md`
  using this exact implementation-report path; never discover or substitute it.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md`
- Scope: `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-01`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-02`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-03`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-04`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-05`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-06`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-07`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-08`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-09`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-10`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-11`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-12`
- State: `implemented`
- Evidence: `8f3686bdbe841726d01a08092e99e1b69920e89d`; `python3 tools/concurrent_test_run.py` → `Ran 1667 tests in 157.1s across 37 modules (0 failed)`; floors 92/88/83/86; Node 22 block green (358 tests, 354 pass, 0 fail); 78 files changed, 4,064 insertions, 28,434 deletions across the package
- Next: `/impl-verify docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-impl-report-20260825-0835.md`
