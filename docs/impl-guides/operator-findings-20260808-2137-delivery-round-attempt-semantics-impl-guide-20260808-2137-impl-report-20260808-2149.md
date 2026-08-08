# Implementation Report — delivery-round attempt semantics

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md`
- **Source report:** `docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md`
- **Invocation mode:** initial/full
- **Verification feedback:** none — initial/full attempt
- **Previous verification-chain head:** none
- **Newest prior implementation evidence:** none — initial/full attempt
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md#{IMPL-01,IMPL-02,IMPL-03}`
- **Result commit:** `4a6eb157e2d73ddb993c30ddf966e04f965fe09c` — fix: bound delivery rounds by fresh verification attempts
- **Toolkit version:** 7.2.0
- **Runtime and workspace mode:** Codex collaboration runner; shared working directory; two sequential guide execution waves and one integration pass.
- **Reasoning tier applied:** Workstreams A and B: high — `gpt-5.6-sol` with `high` effort, resolved per-agent and not inherited. No tier degradation, off-table resolution, or mixed-tier uplift.
- **Agent bases:** result commit parent `466ee8d7af0acd888ff8c766b4dd1621aa2ab425` (the exact guide commit); no agent-base mismatch was reported.
- **Invocation-interface change:** none. The implementation adds pre-start admission and target-IV routing, but changes neither the positional `/start-impl` initial/repair grammar nor the `/impl-verify` grammar; the existing interface gate remains applicable.
- **Baseline tests:** 699 discoverable tests at baseline `7e6b07dd016db4c7ae640d9ff5b54c6f3a79f3e1`.
- **Final tests:** 713/713 passing at `012c8e56a83435bdc4b7c343824be4b001bf5074` (+14). That HEAD differs from the result commit only by the two later comment-control planning artifacts.
- **Branch coverage (changed files):** N/A — the repository has no changed-file branch-coverage metric; the full Python coverage gates passed at 93% for `references/finding_guard.py` and 89% for `tools/*`.
- **Mutation score (changed files):** N/A — there is no configured mutation-score reporter; the changed phase-contract suite contains in-process mutation/revert assertions.
- **Total cards:** 3 | ✅ 3 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md#IMPL-01` | implemented | `4a6eb157e2d73ddb993c30ddf966e04f965fe09c`; full Python suite 713/713; pre-start-admission, dirty-repair, fifth/sixth-bound, and mutation contract coverage |
| `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md#IMPL-02` | implemented | `4a6eb157e2d73ddb993c30ddf966e04f965fe09c`; target-IV no-bypass, exact replan, chain-reset, and fifth/sixth-bound contract coverage |
| `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md#IMPL-03` | implemented | `4a6eb157e2d73ddb993c30ddf966e04f965fe09c`; static/mutation delivery-contract coverage, runtime/guide-execution-wave contracts, payload budget, and full quality gates |

## Gate results

All results below were reproduced at stable HEAD `012c8e56a83435bdc4b7c343824be4b001bf5074`.

- `python3 -m coverage run --branch -m unittest discover -s tests -t .` — 713/713 passing.
- `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` — 93%.
- `python3 -m coverage report --include='tools/*' --fail-under=83` — 89%.
- `python3 references/finding_guard.py check --root . --base HEAD` — passed: 505 findings, 276 cards, 208 open; 460/460 artifacts compared.
- `python3 tools/skill_payload_budget.py` — passed: `impl-guide` 24,271 B, `review-cycle` 28,826 B, `start-impl` 28,730 B; all within configured cap/exemption policy.
- `python3 -m ruff format --check .` — passed: 123 files already formatted.
- `python3 -m ruff check .` — passed.
- `python3 -m mypy` — passed: no issues in 4 source files.
- `git ls-files -z -- '*.sh' | xargs -0 --no-run-if-empty shellcheck --severity=error` — passed.
- Node.js 22 `npm run test` — 288 tests: 285 passed, 3 skipped, 0 failed.
- Node.js 22 `npm run test:coverage` — passed: 288 tests; receipt digest `sha256:e05b089e86c154cb01e0cab439b7b4b8e19d51926f7b4d24e5fe06b9cf2a38dd`.
- Node.js 22 `npm run format:check` and `npm run lint` — passed.
- Node.js 22 `npm audit --json` through `quality/check-npm-audit.js` — passed: 0 advisory paths, 0 approved exceptions.

## Architectural changes

- `ImplementationAttemptAdmission` and `begin_implementation_attempt` make the delivery-round
  boundary explicit before agents and before an implementation report can exist.
- `accept_target_iv_guide` makes an open target IV a separate replan branch, not a same-guide repair,
  while preserving global ledgers and cycle-wide attempt accounting.
- Scheduling is now named a guide execution wave across planner, executor, Review Cycle, goal-loop,
  and runtime docs; only an admitted implementation attempt through fresh verification is a
  `delivery_round`.

## Warnings

None.

## CLAUDE.md Changes Made

None. The durable behavior belongs to the existing phase-machine and delivery-contract references;
the project-level `CLAUDE.md` architecture summary remains accurate and was outside the declared card
scope.

## Deviations from plan

None. The source/guide were committed first in `466ee8d7af0acd888ff8c766b4dd1621aa2ab425`; all
three planned cards landed together in the result commit. The later stable-gate HEAD contains only
the separately scoped comment-control source and guide artifacts, not a code or interface change to
this implementation.

## Failed / skipped cards

None.

## Follow-up

The invocation-interface gate remains open because this attempt did not change its grammar cards.
In a fresh independent session, print and open exactly:

```text
Implementation report under test: docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-impl-report-20260808-2149.md
```

Then run the exact gated verification command:

```text
/impl-verify docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-impl-report-20260808-2149.md
```

## Handoff

- Source: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md`
- Scope: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md#{IMPL-01,IMPL-02,IMPL-03}`
- State: implemented
- Evidence: `4a6eb157e2d73ddb993c30ddf966e04f965fe09c`; full gates reproduced at `012c8e56a83435bdc4b7c343824be4b001bf5074`
- Next: `/impl-verify docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-impl-report-20260808-2149.md`
