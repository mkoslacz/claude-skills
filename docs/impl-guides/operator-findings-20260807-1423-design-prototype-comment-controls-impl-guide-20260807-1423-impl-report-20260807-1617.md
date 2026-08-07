# Implementation Report — Review Cycle direct briefs and prototype comment controls

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md`
- **Source reports:** `docs/audits/operator-findings-20260807-1423-design-prototype-comment-controls.md`; `docs/audits/operator-findings-20260807-1357-review-cycle-direct-change-brief.md`; `docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md`; `docs/audits/latest-changes-review-20260807-1305.md`
- **Result commit:** pending; this report is staged with the implementation result and committed immediately after the recorded gates.
- **Toolkit version:** 7.1.1
- **Runtime and workspace mode:** Codex collaboration `spawn_agent`; shared working directory, with disjoint Workstreams A, B, and C integrated serially. The runtime call exposes model and reasoning-effort selection but no isolated-workspace option.
- **Reasoning tier applied:** every card required `high`; Workstreams A, B, and C each ran as `gpt-5.6-sol` at `xhigh`. No tier degraded, no mixed card bundle, and no off-table resolution occurred.
- **Agent bases:** every implementation workstream reported `68150b917ac0b767bd5708cc3a797f6da8996de7`, the current reachable base at dispatch.
- **Baseline evidence:** the guide recorded four failing targeted Review Cycle contracts and an unanchored comment composer. The pre-existing dirty inputs `review-cycle/SKILL.md` and `docs/impl-guides/review-cycle-capability-20260807-1237.md` were retained, reconciled, and included.
- **Final tests:** focused Python contracts 59/59; full Node suite 223 passed, 3 emulator-only tests skipped in that non-emulator suite; anchor emulator 7/7; owner/deletion emulator 10/10; Node coverage 223 passed. The full Python suite ran 591 tests and has one pre-existing version-copy failure documented under Warnings.
- **Coverage:** `references/finding_guard.py` 93% against a 91% floor; `tools/*` 89% against an 83% floor.
- **Total cards:** 5 | implemented 5 | partial 0 | rejected 0
- **Cards merged (shared root cause):** none.
- **Version:** not bumped; version-bump authority remains with the operator.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-01` | implemented | Direct English and Polish briefs, optional reference evidence, one-`OP-nn`-per-outcome materialisation, and legacy isolation are covered by `tests/test_review_cycle_change_brief_contract.py`; `review-cycle/SKILL.md` is 29,624 B. |
| `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-02` | implemented | `review-cycle/SKILL.md`, `references/review-cycle-change-entry.md`, and the repaired uncommitted capability guide carry the complete iterative handoff, exact ledger identities, scope gate, reachable baseline, and matching manual/Goal paths. |
| `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | implemented | The new Review Cycle contract suite, routing fixtures, family classification, expected-effects evidence, immutable-report check, routing/context/payload gates, and in-memory direct-entry/re-plan/isolation mutations pass. |
| `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-04` | implemented | `npm run test:comments-anchor` 7/7 proves selection-before-composer, cleanup, common anchor parity, trusted-boundary state handling, and Firestore Rules enforcement. |
| `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-05` | implemented | `npm run test:comments-owner` 10/10 proves exact owner authority, stale-role fail-closed behaviour, complete retryable deletion, Rules denials, and authoritative second-client removal. |

`review-cycle` now treats a target plus independently checkable requested outcomes as a direct source entry in either operator language. It writes the English source report before planning, retains older open refs as integrity evidence until the scope gate, and repeats the ordinary guide → implementation → fresh verification → re-plan sequence until target closure or an explicit stop condition.

Stakeholder comments now begin with a clear selection state rather than an empty composer. A valid target is required before a thread can be created. Browser, Admin, and Firestore boundaries share the declared anchor core; dynamic map values remain stricter at the trusted browser/Admin boundary and the Rules limitation is stated rather than hidden. Exact verified-email owners can delete from the pin, overview, and inline discussion surfaces through one capability; the persisted deletion state removes messages before the parent and only authoritative thread-document absence removes a live thread locally.

## Architectural changes

- One Review Cycle direct-change ingress feeds the existing lifecycle; reference-backed capability work is the same route with extra evidence, not a second executor.
- One canonical comment anchor is enforced before each new write, with an explicit Rules-versus-dynamic-state boundary and an isolated emulator lifecycle.
- One exact owner capability controls deletion across the three thread-management surfaces; deletion is durable, message-first, retryable, and realtime-authoritative.
- Node 22 native test output is parsed with either supported informational prefix, keeping coverage measurement portable without lowering any floor.

## Validation gates

- `npm audit --json` followed by `node quality/check-npm-audit.js /tmp/npm-audit.json` — pass; 0 advisory paths and 0 approved exceptions.
- `npm run test`, `npm run test:comments-anchor`, `npm run test:comments-owner`, `npm run test:coverage`, `npm run format:check`, and `npm run lint` under Node 22 and Java 21 — pass.
- `python3 -m unittest tests.test_review_cycle_change_brief_contract tests.test_lightweight_contract tests.test_design_prototype_stakeholder_loop -q` — pass, 59 tests.
- `python3 -m ruff format --check .`, `python3 -m ruff check .`, `python3 -m mypy`, and the tracked-shell-script `shellcheck` gate — pass.
- `python3 references/finding_guard.py check --root . --base HEAD` — pass before report staging: 484 findings, 252 cards, 214 open.
- `python3 tools/skill_payload_budget.py` — pass; `design-prototype` is 43,714 B under its reviewed exemption and `review-cycle` is below its 30,000 B target.
- Full Python coverage suite outside the restricted sandbox: 591 tests in 76.753 s; coverage floors pass. Its one failure is pre-existing and out of scope below.

## Warnings

- The full Python suite has one pre-existing failure: `tests.test_version_consistency.VersionConsistencyTests.test_version_copies_agree_on_the_live_tree` because `CLAUDE.md` already says 7.1.0 while `version.txt` and `CHANGELOG.md` say 7.1.1. `HEAD` already contains that `CLAUDE.md` value and this implementation did not edit the version line. It is outside this guide's five-card scope.
- Inside the restricted sandbox only, `tests.test_probe_runner.SignalledRunTests.test_a_command_still_alive_at_close_cannot_outlive_the_restore` cannot read process-group metadata because `/bin/ps` is denied. The same test passes outside the sandbox; the production files and test are unchanged.

## CLAUDE.md Changes Made

- Added the direct-change ingress, scoped legacy-evidence, and iterative re-plan convention for Review Cycle.
- Added the anchor-first, exact-owner, durable deletion, Node 22 coverage-parser, and emulator-lifecycle convention for stakeholder comments.

## Deviations from plan

- The first integrated PHASE 11 draft exceeded the design invocation ceiling. The binding rules remain in the phase, while detailed rollout, field bounds, Rules limitation, and restoration behaviour moved to the conditionally loaded review-pages reference. The live design maximum is now 50,669 B against the unchanged 51,000 B ceiling.
- Node 22 emits `#` informational test rows where the coverage parser previously accepted only `ℹ`; the parser and its focused test now accept both native forms without changing any coverage baseline floor.
- No committed lifecycle report or source guide was edited. The existing uncommitted Review Cycle skill and draft guide were explicitly preserved and committed as requested.

## Failed / skipped cards

None.

## Follow-up

- Run `/impl-verify docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md` in a fresh independent session.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md`
- Scope: `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05}`
- State: `implemented`
- Evidence: staged implementation result; direct-entry contract mutations; full Node suite and both isolated Firestore emulators; full Python suite with the documented pre-existing version-copy failure
- Next: `/impl-verify docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md`
