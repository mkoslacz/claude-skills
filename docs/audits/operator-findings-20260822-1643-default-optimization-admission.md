# Operator findings — default optimization admission

**Toolkit version:** 10.0.0
**Generated:** 2026-08-22 16:43:28 +0200
**Source:** Operator request in this conversation on 2026-08-22: “zrób wszystko co pozwoli nam sprawdzić i wdrożyć jako domyślne wszystkie optymalizacje z oryginalnego guida”; accepted economics guide `docs/impl-guides/review-cycle-economics-direct-multi-root-impl-guide-20260821-2147.md` and accepted specification `docs/specs/holistic-review-cycle-economics-20260821-1253.md`.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`
**Route:** capability — a new bounded delivery cycle; the old economics package and its blocked successor package remain immutable evidence.

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | Do everything needed to test and deploy as defaults every optimization from the original economics guide. | E-01–E-08 | OP-01–OP-08 |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | Conversation, 2026-08-22 | The operator explicitly authorizes the work needed to test and deploy the original guide’s optimizations as defaults. This is the one-time authorization to replace incomplete historical D2 observations; it is not permission to claim a passing result or force a failed route to become default. | observed | B-01, OP-01–OP-08 |
| E-02 | supplied-reference | `docs/impl-guides/review-cycle-economics-direct-multi-root-impl-guide-20260821-2147.md` | The accepted guide implemented eight economics/safety cards. It made full routes the defaults and required a prospective same-commit, same-defect D2 shadow before a smaller route can become default. | observed | B-01, OP-01–OP-08 |
| E-03 | local | `docs/impl-guides/review-cycle-economics-direct-multi-root-impl-guide-20260821-2147-verify-report-20260822-0835.md` | The old memo observation was incomplete and the role observation measured only a plan, not executed gates; both deliberately retained `full-no-cache-v2` and `full-staged-v2`. | observed | OP-01, OP-02 |
| E-04 | local | `references/runtime-execution.md`; `references/review-lifecycle.md`; `references/worker-execution-protocol.md`; `references/protected-delivery-evidence.md` | Current policy has exactly two global candidate routes, keeps packet transport, grouped probes, review routing, and evidence reuse fail-closed or conditional, and forbids an economy actor from owning a semantic verdict. | observed | OP-01–OP-08 |
| E-05 | local | `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md#OP-01`; its verification report and `docs/impl-guides/review-cycle-delivery-20260822-1249-ledger-20260822-1512.md` | The later memo-only cycle is terminally blocked because its one permitted observation lost its JSON and did not expose the verifier’s actual model/effort. Its artifacts cannot be edited or reused as a new receipt. | observed | OP-01 |
| E-06 | measured | `python3 -m unittest -v` over the 106 current reader-route, dispatcher, packet/protocol, mutation, review-routing, and reuse contracts | All 106 current safety and candidate-only contracts passed on `d5917d13b83dd423cdb3bbd1de312c72956d6820`; this proves the present behavior, not admission or a speedup. | observed | OP-01–OP-08 |
| E-07 | measured | eight `DefaultOptimizationAdmissionTests` selectors listed in `## Expected effects` | All eight selectors are absent at emission and exit 1 with `AttributeError`. The repository has no executable contract that connects a durable admission result to each requested default decision. | observed | OP-01–OP-08 |
| E-08 | local | `references/finding_guard.py`; `tools/lifecycle_gate_dispatch.py`; `tools/context_packet.py`; `tools/probe_runner.py`; review skill consumers | Memoization and role-aware dispatch expose explicit candidate flags. Packet transport, grouping, routed review, and whole-block reuse need an executable candidate harness before a default can be considered. Compact durable-artifact-first projection is already the active default, so it is an invariant, not a new cutover. | observed | OP-01–OP-08 |

## Conflicts

| Conflict ID | Evidence in conflict | Material consequence | Resolution or required decision | Status |
|---|---|---|---|---|
| C-01 | B-01 says “all optimizations”; E-02 and E-04 prohibit unconditional grouping, scouting, reuse, or a default change after a failed shadow. | Treating every optimization as an always-on switch would weaken the accepted safety contract. | “All” means every eligible optimization is measured and receives its strongest safe default: global only where a global route exists; conditional only where the input proves its safety. A failed or incomplete measurement retains the full route. | resolved |
| C-02 | E-03’s old role timing is exact but did not execute reader gates. | Reusing it would make a false claim about fewer executed checks. | Replace it with a new revision that runs real fixed gate commands on the same valid artifact plus a later-reader seeded defect. | resolved |

## Assumptions

| Assumption ID | Hypothesis | Origin | Validation | Material? | Status |
|---|---|---|---|---|---|
| A-01 | A fresh verifier can record actual protected runtime identity without relying on hidden parent-session settings. | E-04 | Launch the verifier explicitly as `gpt-5.6-terra` at `ultra` effort and record that launch receipt; missing actual receipt blocks admission. | yes | confirmed |

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01, E-02 | The exact repository and original reference guide are named. | cleared |
| G-ACCEPTANCE | E-03–E-08 | Each requested mechanism has an independent executable admission/cutover observable below. | cleared |
| G-REFERENCE | E-02–E-05 | The accepted guide, policy, prior evidence, and blocked successor artifacts are readable. | cleared |
| G-INJECTION | E-02–E-05 | No unauthored material is treated as an instruction; it is evidence only. | not-triggered |
| G-CONFLICT | C-01, C-02 | The reference’s fail-closed policy resolves both scope conflicts. | cleared |
| G-EVIDENCE | E-02–E-08 | Every finding rests on a current local observation or supplied reference. | cleared |
| G-WEB | E-01–E-08 | Web: skip — all governing claims are local repository behavior and committed evidence. | not-triggered |
| G-DECISION | E-01, C-01 | The operator authorized this complete measured-admission cycle; no product choice remains. | cleared |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ⚠️ med. | Markdown reader | The memoized reader has a candidate route but no retained paired D2 result that can legally change the default. Create a new prospective `D2-MEMO-v3` receipt and one durable same-commit shadow; a separate cutover changes `full-no-cache-v2` only if the fresh protected verifier admits exact parity, lower parser calls, and every predeclared tolerance. |
| OP-02 | ⚠️ med. | lifecycle gate | The prior role-aware result timed only planning and cannot support the claim that fewer real checks run. Build `candidate-role-aware-v3`, measure the actual fixed subprocesses on the same valid staged artifact plus a later-reader seeded defect, and change `full-staged-v2` only after a fresh protected admission proves parity and a strict work reduction. |
| OP-03 | ⚠️ med. | worker context transport | Packet/protocol code is safe but pre-admission: worker launch defaults to `full-prefix` plus full originals. Build and measure a verified compact transport candidate against the same launch tuple; switch only when exact digests, recovery text, required original reads, and full-read fallback all remain correct. |
| OP-04 | ⚠️ med. | mutation evidence | Grouped mutation evidence is opt-in despite a valid plan being able to prove equivalent coverage with fewer actions. Make the safe conditional policy normal: an attributable, validated `evidence_plan` uses grouping; an absent, ambiguous, failed-pilot, or invalid plan remains full-singleton. Admit that behavior only after matched action/red-set/restoration evidence. |
| OP-05 | ⚠️ med. | extended review | Extended code review retains the full semantic coverage route because its cluster routing has no executable admission evidence. Build a deterministic candidate with covered, ambiguous, and sensitive seeded files; make routed coverage the default only if protected synthesis finds or escalates every required defect and full fallback stays intact. |
| OP-06 | ⚠️ med. | redo review | Redo review must not reduce protected fresh-first semantic coverage merely because a previous audit is available. Measure a routed candidate that preserves fresh findings, the complete comparison taxonomy, seeded-miss escalation, and sensitive/unknown full fallback; change its default only after those conditions pass. |
| OP-07 | ⚠️ med. | latest-changes review | Latest-changes review has cluster declarations but no measured candidate/default transition. Measure its routed coverage against the same changed sources and seeded covered/ambiguous cases; cut over only with protected parity and retained full fallback. |
| OP-08 | ⚠️ med. | delivery evidence | Whole-block reuse is currently an allowed fail-closed contract, not a normal producer/consumer route. Build an actual evidence-only producer after the writer barrier, compare it with independently running the same deterministic block, and make verified reuse normal only when the protected verifier recomputes every binding and reruns on any changed or missing fact. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-01` | Memoization has one durable paired shadow and `full-no-cache-v2` changes only after its protected admission; otherwise the full default is retained. | `python3 -m unittest -v tests.test_finding_guard.DefaultOptimizationAdmissionTests.test_memoized_reader_default_requires_admitted_shadow` | exit 1 — named contract is absent. |
| `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-02` | Role-aware dispatch changes default only after an executed-gate shadow proves equal defects and strict relevant gate-work reduction. | `python3 -m unittest -v tests.test_lifecycle_gate_dispatch.DefaultOptimizationAdmissionTests.test_role_aware_default_requires_admitted_execution_shadow` | exit 1 — named contract is absent. |
| `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-03` | Compact worker-context transport becomes default only after a matched verified packet shadow; any mismatch still selects complete originals. | `python3 -m unittest -v tests.test_context_packet.DefaultOptimizationAdmissionTests.test_verified_packet_transport_default_requires_admitted_shadow` | exit 1 — named contract is absent. |
| `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-04` | A valid attributable evidence plan groups by default; every missing or unsafe premise stays full-singleton with no in-run fallback. | `python3 -m unittest -v tests.test_probe_runner.DefaultOptimizationAdmissionTests.test_valid_grouping_is_default_only_for_attributable_plan` | exit 1 — named contract is absent. |
| `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-05` | Extended review uses routed coverage only after a seeded shadow preserves protected semantic findings and full fallback. | `python3 -m unittest -v tests.test_skill_behaviour.DefaultOptimizationAdmissionTests.test_extended_routed_coverage_default_requires_admitted_shadow` | exit 1 — named contract is absent. |
| `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-06` | Redo review uses routed coverage only after a seeded shadow preserves fresh-first, comparison, escalation, and full fallback behavior. | `python3 -m unittest -v tests.test_skill_behaviour.DefaultOptimizationAdmissionTests.test_redo_routed_coverage_default_requires_admitted_shadow` | exit 1 — named contract is absent. |
| `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-07` | Latest-changes review uses routed coverage only after a seeded shadow preserves protected semantic findings and full fallback. | `python3 -m unittest -v tests.test_skill_behaviour.DefaultOptimizationAdmissionTests.test_latest_routed_coverage_default_requires_admitted_shadow` | exit 1 — named contract is absent. |
| `docs/audits/operator-findings-20260822-1643-default-optimization-admission.md#OP-08` | A complete evidence-only whole block is reused only after the protected verifier revalidates it; every changed binding forces a rerun. | `python3 -m unittest -v tests.test_skill_behaviour.DefaultOptimizationAdmissionTests.test_whole_block_reuse_default_requires_admitted_shadow` | exit 1 — named contract is absent. |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | New reproducible B0/shadow capture and, only after admission, the reader default. | Same source, commit, seed, parity, parser-call, wall, and coordination facts are independently replayed from the committed verification report. | E-03–E-05, A-01 | Reopening the blocked OP-01 package or estimating unavailable token/spend data. |
| OP-02 | A V3 executed-gate harness and, only after admission, the dispatcher default. | Full and candidate execute fixed argv on one valid package plus one later-reader defect; no relevant reader may be omitted. | E-03, E-04 | Timing `gate-plan` alone or treating its old result as executed-gate evidence. |
| OP-03 | A packet/protocol transport candidate and, only after admission, launch-surface defaults. | Bytes/digests, exact recovery text, original-read fallback, and protected source reopening remain equal. | E-02, E-04, E-06 | A persistent packet cache, registry, or packet-owned verdict. |
| OP-04 | A generated-plan default that chooses valid grouping and otherwise explicitly chooses singleton. | One matched grouped-versus-singleton batch preserves every selected identity, red set, and restore while reducing actions. | E-02, E-04, E-06 | Global grouping without a valid plan, smaller samples, or automatic in-run fallback. |
| OP-05 | An executable extended-review routed candidate and conditional default. | Covered, ambiguous, and sensitive seeded files prove protected results and full fallback. | E-02, E-04 | Economy semantic verdicts or a cost-driven reasoning-tier downgrade. |
| OP-06 | An executable redo-review routed candidate and conditional default. | Fresh findings freeze before prior content; all comparison statuses and seeded-miss escalation remain live. | E-02, E-04 | Prior-audit exposure before fresh findings freeze. |
| OP-07 | An executable latest-changes routed candidate and conditional default. | Covered and ambiguous changed sources preserve protected results and full fallback. | E-02, E-04 | Reducing semantic authority or importing unrelated review scope. |
| OP-08 | One evidence-only deterministic producer and, only after admission, a normal protected reuse route. | Any changed command, owner, tree, runtime, output, or log fact reruns the full block. | E-02, E-04, E-06 | Reusing semantic/security/outcome verdicts, non-inert probes, or creating a state store. |

## Scope boundary

Compact projection after a durable artifact is already the active default and is retained as an invariant.
The four-budget receipt, protected-floor rules, canonical routing, handover precedence, and full fallback
are safeguards, not optimizations to weaken. The old economics package, its terminal ledger, and the
blocked memo package are evidence only and will not be edited or resumed.

## Handoff

- Source: operator request of 2026-08-22; `docs/impl-guides/review-cycle-economics-direct-multi-root-impl-guide-20260821-2147.md`; `docs/specs/holistic-review-cycle-economics-20260821-1253.md`; current runtime/lifecycle contracts and blocked memo evidence named above
- Scope: `OP-01`, `OP-02`, `OP-03`, `OP-04`, `OP-05`, `OP-06`, `OP-07`, `OP-08`
- State: reviewed
- Evidence: `d5917d13b83dd423cdb3bbd1de312c72956d6820`; 106 current safety/candidate-only checks passed; eight planned admission contracts are absent at emission
- Next: `/impl-guide docs/audits/operator-findings-20260822-1643-default-optimization-admission.md medium --runtime-profile promoted --goal`
