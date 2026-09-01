# Implementation Report — chapter 1 target-IV repair (IMPL-78, IMPL-79)

**Toolkit version:** 12.0.1

**Delivery round:** 1 of 5 | `none` outside a Review Cycle
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md`, `none`

## Summary

- **Source guide:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md
- **Source report:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551.md
- **Goal doc:** none — standalone target-IV guide
- **First guide:** none — standalone target-IV guide
- **Parent cycle:** none — outside a Review Cycle
- **Severity floor:** low
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** none — initial/full attempt on this guide
- **Previous verification-chain head:** none
- **Newest prior implementation evidence:** none — initial/full attempt
- **Attempted card subset:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md#IMPL-78, docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md#IMPL-79
- **Worker terminal receipts:** none — the sole worker became unresponsive before producing a worker-terminal-receipt-v1
- **Ownership result:** local completion changed only tests/test_runtime_execution_contract.py, tests/fixtures/runtime-execution/guide-plan-defect-baseline.json, and CLAUDE.md; no worker commit or receipt was available
- **Result commit:** 076a2db43946ebdf5a4897471df2f90dfdf7a3bc
- **Base:** ffab26f93276fb255789182a6c085d902205a0d2
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** multi_agent_v1 was attempted for the one sequential guide wave; gpt-5.6-luna at max reasoning; after the worker stopped responding, the same scoped work was completed locally in the shared working directory
- **Reasoning tier applied:** Workstream E standard; gpt-5.6-luna with max effort; one sequential worker as the guide requires; no mixed bundle, uplift, degradation, or off-table card
- **Agent bases:** expected base ffab26f93276fb255789182a6c085d902205a0d2 was verified before launch; the worker returned no terminal base, so the local fallback used that exact base
- **Routing receipt:** source-report#IV-01 and source-report#IV-02; initial/full standalone route; low severity; gpt-5.6-luna/max worker launch; expected base ffab26f93276fb255789182a6c085d902205a0d2; worker execution owner unavailable; local integrator completion and test owner; no receipt, no retry
- **Cost vector:** tokens unavailable; money unavailable; wall-clock runtime not retained as a single measure; coordination was one worker launch, bounded waits, one interruption/close, and one local fallback. Prompt/context bytes: 17,511 B for the generated full-prefix packet; the worker-specific prompt bytes were not persisted.
- **Baseline tests:** focused module 134 tests before the cards; IMPL-78 reading at emission was 36 in-scope, 23 failing, 23 subtest failures, test false
- **Final tests:** focused module 143 tests, OK; whole Python runner 1,920 tests across 47 modules with the target module green (+9 focused tests)
- **Branch coverage (changed files):** N/A — repository floors are path-scoped, not a changed-file percentage
- **Mutation score (changed files):** N/A — no managed mutation probe was allocated; card-defined synthetic mutations are covered by focused tests
- **Managed-probe capacity evidence:** not applicable — no managed probe workspace was allocated
- **Managed-probe owner closeout:** not applicable — no managed probe owner was started
- **Source-integrity evidence:** measured commands: worktree count beyond primary checkout: 5 (`git worktree list --porcelain | wc -l` reports 6 total, subtracting primary); impl-save tag count: 0 (`git tag -l 'impl-save/*' | wc -l`); worktree-wf_* branch count: 0 (`git branch --list 'worktree-wf_*' | wc -l`). No untracked files or unrelated staged paths; local/shared Git config, refs, index, worktrees and administration were inspected before/after with no mutation.
- **Final post-join global audit:** not applicable — no managed probe worktree or owner existed
- **Total cards:** 2 | ✅ 2 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** IMPL-78 and IMPL-79, one sequential Workstream E over the shared runtime-contract test file

Admission was accepted at the exact base above by the in-memory phase machine:
begin_implementation_attempt(target-guide, IMPL-78,IMPL-79), with target refs
source-report#IV-01 and source-report#IV-02, round 1/5, severity floor low, and no
prior verification feedback. The admission snapshot had no entry projection, no
repair or invocation-interface cards, and both target refs in O(n).

The guide's one sequential Workstream E was attempted with the resolved
multi_agent_v1 runtime, gpt-5.6-luna at max reasoning. The worker became
unresponsive during its own verification and returned neither a commit nor a
worker-terminal-receipt-v1. After it was closed, its partial changes were present
in the shared primary checkout; the integrator completed and verified the scoped
patch locally. No worker receipt or commit is claimed here.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md#IMPL-78` | implemented | 076a2db; generated historical per-guide ceiling fixture at 7caa24a1df736bde07e37f52c1731486a9e38a2a, Counter comparator, duplicate-key loader, scope/ancestry guard, and trim helper. Read how: in_scope 39, failing 23, subtest_failures 0, test_passed True. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md#IMPL-79` | implemented | 076a2db; newest-by-basename-stamp anchor, composed-scope membership, template-derived full header, empty-cell guard, tie selector, boundary and scratch mutations. The exact reader over this guide returns defects: []. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|---|---|---|---|---|
| IMPL-78-01 | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md#IMPL-78` | IMPL-78 Read how | zero-defect equality → per-guide recorded ceiling | match — 39 in-scope, 23 failing, 0 subtest failures, test passed |
| IMPL-78-02 | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md#IMPL-78` | fixture shape guard | hand-typed totals → generated paths and exact defect strings | match — 23 guide entries; no total or count field |
| IMPL-78-03 | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md#IMPL-78` | Counter comparator tests | count-only comparison → multiplicity and exact-string comparison | match — empty ceiling, duplicate, subset, and swap cases pass |
| IMPL-78-04 | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md#IMPL-78` | fixture guard tests | unguarded ceiling → scope and adding-commit ancestry guard | match — outside-scope and unreachable cases fail with the path |
| IMPL-78-05 | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md#IMPL-78` | unresolved commit path | unresolved measurement → named failure; no Git → existing skip | match — exact measured commit is resolvable and guarded |
| IMPL-78-06 | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md#IMPL-78` | focused runtime-contract suite | 134 tests → 143 tests | match — all 143 pass and the prior 134-test surface remains |
| IMPL-78-07 | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md#IMPL-78` | Node-22 Python whole-tree runner | runtime module in failing set → runtime module green | match — only the two recorded pre-existing modules remain failed |
| IMPL-78-08 | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md#IMPL-78` | git diff path check | tracked guide edits allowed → docs/impl-guides unchanged | match — no guide path changed between base and result commit |
| IMPL-78-09 | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md#IMPL-78` | Ruff, mypy, coverage, payload and guard gates | unverified patch → quality-gated patch | match — all listed Python/static gates pass |
| IMPL-79-01 | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md#IMPL-79` | exact target-guide reader | source guide path → this delivery's guide path | match — guide_card_plan_assignments returns [] |
| IMPL-79-02 | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md#IMPL-79` | boundary exclusion unit test | newest guide assumed in scope → membership asserted | match — synthetic exclusion names the guide |
| IMPL-79-03 | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md#IMPL-79` | missing Fast lane mutation | partial wave header accepted → template-derived full header | match — missing Fast lane fails |
| IMPL-79-04 | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md#IMPL-79` | empty-cell mutation | empty row cell tolerated → named empty cell failure | match — synthetic empty first cell fails |
| IMPL-79-05 | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md#IMPL-79` | same-stamp selector unit test | sorted-first selection → all newest ties | match — both newest paths are retained |
| IMPL-79-06 | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md#IMPL-79` | literal-path scan | hardcoded guide path → basename-stamp selection | match — no merged-review-v5 occurrence in the test module |
| IMPL-79-07 | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md#IMPL-79` | report handoff | operator-supplied wave note → plan-backed chapter 3–5 reading | match — interim IV-02 instruction is retired below |

## Probe results

No managed mutation-probe worktree was allocated. The guide's explicit mutations
are pure helper and scratch-text scenarios, and they run in the focused contract
module; an independent fresh verifier owns managed probes for closure.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|---|---|---|---|---|---|---|

## Quality gates

| Gate | Result |
|---|---|
| python3 -m unittest tests.test_runtime_execution_contract | 143 tests, OK |
| IMPL-78 Read how | in_scope 39; failing 23; subtest_failures 0; test_passed True |
| IMPL-79 exact-guide reader | target guide defects: [] |
| PATH=/usr/local/opt/node@22/bin:$PATH python3 tools/concurrent_test_run.py | 1,920 tests across 47 modules; 2 pre-existing modules failed: tests.test_skill_behaviour context-budget drift and tests.test_dependency_contract exact-pin drift; tests.test_runtime_execution_contract passed |
| five Python coverage floors | 92%, 85%, 83%, 85%, 98%; all rc 0 |
| python3 references/finding_guard.py check --root . --base HEAD | ok: 874 findings, 872 cards, 173 open; 793 artifacts in scope and Git-visible; 0 changed since base |
| python3 tools/skill_payload_budget.py | rc 0; all non-exempt skills within target/hard cap |
| ruff format --check / ruff check / mypy / shellcheck | rc 0 / rc 0 / rc 0 / rc 0 |
| Node 22 npm ci and normalized npm audit gate | rc 0; 0 vulnerabilities and 0 approved advisory paths |
| Node 22 npm run test | failed closed at NODE_TEST_BUDGET_EXCEEDED after the declared 1,200,000 ms budget in a browser-backed comments test |
| Node 22 npm run test:coverage | failed closed at COVERAGE_CHILD_TIMEOUT after the declared 300,000 ms nested-child budget; evidence was persisted |
| Node 22 npm run format:check / npm run lint | rc 0 / rc 0 |

The two Python failures are outside this card scope and reproduce the baseline
drift named by the guide: live context maxima differ from context-budget.json,
and the installed Ruff 0.16.2 / coverage 7.15.4 differ from the declared pins
Ruff 0.16.0 / coverage 7.15.2. The Node browser commands also fail closed in
the existing environment; their formatting and lint gates pass. The Node 26
ambient runtime was not used for the final Python result.

## Architectural changes

- tests/test_runtime_execution_contract.py now exposes one Git adding-commit map
  for both the post-boundary corpus and the fixture ancestry guard.
- The guide-plan sweep compares per-guide Counter ceilings, refuses duplicate JSON
  keys, validates scope and ancestry, and keeps trim as an explicit pure helper.
- The newest stamped guide is checked against the composed scope and the live
  execution-plan template, including all required lane columns and non-empty rows.
- tests/fixtures/runtime-execution/guide-plan-defect-baseline.json stores the
  generated historical debt at the exact measurement commit without totals.
- CLAUDE.md now records the per-guide fixture ceiling and newest-guide plan anchor.

## CLAUDE.md changes made

Added the project-memory rule that the post-boundary guide-plan sweep uses
tests/fixtures/runtime-execution/guide-plan-defect-baseline.json as a per-guide
ceiling and requires the newest stamped tracked guide to remain inside the
composed scope and match the full execution-plan template header.

## Warnings

1. The implementation worker produced no terminal receipt or commit; local
   completion is recorded above as the fallback.
2. Full Python verification is not globally green because of the two
   pre-existing module failures listed in Quality gates.
3. The browser-backed Node test and coverage commands timed out under their
   declared fail-closed budgets. This is an environment/test-runner warning,
   not a card-specific failure.
4. No deployment or live product verification was performed.

## Deviations from plan

1. The planned sequential worker did not return a terminal state, so the
   integrator finished the same owned files locally after closing it. No
   parallel workstream or off-guide card was introduced.
2. The guide's whole-tree green expectation could not be met because the two
   recorded context/dependency drifts remain; the target module is green and
   absent from the failing-module set.
3. Node 22 was resolved and used as required, but the browser-backed package
   gates reached their existing diagnostic timeouts. Their independent
   format/lint and audit gates passed.
4. No version bump was needed; no tracked file under docs/impl-guides was changed.

## Failed / skipped cards

None. IMPL-78 and IMPL-79 are implemented. The global gate warnings above are
preserved for independent verification rather than reclassified as card failures.

## Follow-up

Run a fresh independent verification:

    /impl-verify docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-impl-report-20260901-2033.md

That verifier should repeat the exact card readings, run its own managed probes
where capacity permits, and decide the source IV-01/IV-02 lifecycle state. This
implementation report does not close those findings.

## Handoff

- Source: docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md
- Scope: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md#{IMPL-78,IMPL-79}`
- State: implemented
- Evidence: 076a2db; focused 143-test module; IMPL-78 Read how 39/23/0/True; IMPL-79 exact-guide reader []; Node-22 Python whole-tree result with only the two recorded pre-existing modules failed; static, coverage, audit, format and lint gates as listed above
- Next: /impl-verify docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813-impl-report-20260901-2033.md
