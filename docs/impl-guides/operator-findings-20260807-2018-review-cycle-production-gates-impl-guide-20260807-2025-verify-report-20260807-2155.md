# Implementation Verification Report

## Verification moment

- **Date:** 2026-08-07 21:55:15 +0200
- **Branch:** `main`
- **Commit:** `88e674fe0cd702800ee50169f55a560c0062c44c` — `docs: record npm audit provenance repair`
- **Impl guide:** `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-impl-report-20260807-2107.md`
- **Previous verification:** `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120.md`
- **Repair guide:** `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120-impl-guide-20260807-2126.md`
- **Repair implementation report:** `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120-impl-guide-20260807-2126-impl-report-20260807-2137.md`
- **Source reports:** `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md`
- **Reviewer:** Codex (`impl-verify` skill), fresh independent child task
- **Toolkit version:** 7.1.1
- **Reasoning tier applied:** `high` verification floor on `gpt-5.6-sol`; the collaboration runtime did not expose this child task's live effort value, recorded as an explicit abstention rather than inferred. Implementing tiers read from the original report: IMPL-01 `standard` on `gpt-5.6-terra` at `high`; IMPL-02, IMPL-03, and IMPL-04 `high` on `gpt-5.6-sol` at `xhigh`. The repair report records `high` on `gpt-5.6-sol` at `xhigh`.
- **Runtime and workspace mode:** Codex collaboration runtime, single-agent independent remeasurement in the shared working directory; no sub-agent launch, implementation edit, staging, or commit was performed.

## Dashboard

| Metric | Value |
|---|---|
| Total guide cards | 4 |
| Cards remeasured | 1 |
| ✅ Verified in this pass | 1 (100% of remeasured slice) |
| ⚠️ Partial | 0 |
| ❌ Failed | 0 |
| Not checked | 3 — prior-verified scopes unchanged since `b8fcc79c` |
| Total guide DoD points | 19 |
| DoD points remeasured | 5 / 5 (100%) |
| Test scenarios remeasured | 2 / 2 groups; 20/20 focused policy tests pass |
| Branch coverage (changed files) | `check-npm-audit.js` 76.12% branches under the Node 22 native ratchet |
| Mutation score (changed files) | N/A — no mutation runner; two independent controlled reverts reddened 2 and 1 named tests respectively |
| New in-scope findings | 0 |

## Completion score: 100% of the remeasured slice; 4/4 cards closed cumulatively

This remeasurement verifies the only previously partial card. The other three cards abstain as
`not checked`; their earlier `verified` outcomes remain the lifecycle closure evidence.

---

## Card verification

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md#IMPL-01` | not checked | Verified in the 21:20 report; no declared-scope file changed between `b8fcc79c` and `88e674fe` |
| `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md#IMPL-02` | verified | `2865c72a`; 20/20 focused tests, direct CLI evidence for all three repaired states, two independently reddened controlled reverts, 230/4 full Node behavior, and a 234-test Node 22 coverage receipt |
| `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md#IMPL-03` | not checked | Verified in the 21:20 report; no declared-scope file changed between `b8fcc79c` and `88e674fe` |
| `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md#IMPL-04` | not checked | Verified in the 21:20 report; no declared-scope file changed between `b8fcc79c` and `88e674fe` |

---

## Per-card verification

### IMPL-01 — Make the native coverage runtime contract explicit

**Status:** Not checked. Its declared scope did not change since the previous verification commit,
and the full Node 22 coverage gate still passes.

### IMPL-02 — Preserve and validate npm-audit provenance fail-closed ✅

**Status:** Verified at `2865c72a`. The repair closes both reasons for the prior `partial` outcome:
captured exit provenance is reconciled with the observation, and the bounded current npm 11
transport envelope is classified as unavailable without accepting lookalikes.

**DoD checklist:**

- [x] Complete v2 reports remain distinct `clean` and `vulnerable` observations. A vulnerable
  report reaches policy with captured status `0` or `1`; a nonzero status alone does not relabel it
  as unavailable — `design-prototype/tools/quality/check-npm-audit.js:498-525` and focused tests
  at `design-prototype/tools/test/quality/npm-audit-policy.test.js:273-359`.
- [x] Canonical unavailability and invalid, missing, corrupt, unsafe, and contradictory capture
  states persist schema-v2 normalized evidence with stable `AUDIT_UNAVAILABLE` or `AUDIT_INVALID`
  codes. Direct CLI checks independently produced `clean + 1 → invalid`,
  `npm11-unavailable + 1 → unavailable`, and `npm11-unavailable + 0 → invalid`.
- [x] Raw stdout, raw stderr, and canonical integer status are represented only by byte count,
  digest, and status value or explicit unreadable metadata. Neither stderr nor the outage URL is
  copied into normalized evidence.
- [x] Severity subtotals reconcile with the declared total and every string-form `via` chain must
  reach an object-form advisory. The independently run 20-test suite includes isolated mismatch,
  dangling, and cyclic fixtures.
- [x] Policy parsing remains `POLICY_INVALID`; approved, unapproved, expired, unmatched, and
  scope-mismatched advisories still reach the reviewed-exception policy after capture validation.

**Tests:**

- Focused policy suite: 20/20 pass.
- Full Node behavior: 230 pass, 4 environment-dependent skips, 0 fail.
- Node 22 native coverage: 234-test receipt passed; `check-npm-audit.js` branch coverage is 76.12%.
- Controlled revert A: removing observation/status reconciliation reddened the clean+nonzero and
  unavailable+zero tests independently; vulnerable+zero stayed green.
- Controlled revert B: removing npm 11 envelope recognition reddened the bounded-envelope test;
  lookalike refusals stayed green.

**Edge cases:** The npm 11 recognizer requires exact top-level and nested fields, string types, and
a single-line `request to … failed, reason: …` message. Extra fields, multiline/NUL content,
non-string detail/summary, arbitrary messages, and string-valued `error` remain invalid. Unsafe or
existing normalized-output paths are refused without overwrite.

**Architecture:** The change stays inside the existing audit-evidence boundary and preserves the
policy layer, CI interface, output-path protections, and evidence-first write ordering.

### IMPL-03 — Make Class-B outcome effects converge without rewriting history

**Status:** Not checked. Its declared scope did not change since the previous verification commit;
the whole-tree regression sweep did not identify an in-scope downgrade.

### IMPL-04 — Wire the repaired quality contracts into CI and the published gate block

**Status:** Not checked. Its declared scope did not change since the previous verification commit;
the published Node gate and Node 22 coverage entrypoint still execute successfully.

---

## Independent adversarial checks

| Check | Independent result |
|---|---|
| Clean v2 report + canonical status `1` | Checker exits nonzero, persists `observation: invalid`, `error_code: AUDIT_INVALID` |
| Bounded npm 11 outage + status `1` | Checker exits nonzero, persists `observation: unavailable`, `error_code: AUDIT_UNAVAILABLE` |
| Same npm 11 outage + status `0` | Checker exits nonzero, persists `observation: invalid`, `error_code: AUDIT_INVALID` |
| Remove status reconciliation in a local scratch clone | Two named contradiction tests red; vulnerable+zero remains green |
| Remove npm 11 recognition in a separate scratch state | The bounded-envelope test reds; lookalike refusals remain green |

## Command results

| Command | Result |
|---|---|
| `node --test test/quality/npm-audit-policy.test.js` | 20/20 pass |
| `python3 -m coverage run --branch -m unittest discover -s tests -t .` | 604 run; 3 failures and 1 error, all reproduced unchanged at pre-repair commit `b8fcc79c`; see Scope gates |
| `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` | 93%, pass |
| `python3 -m coverage report --include='tools/*' --fail-under=83` | 89%, pass |
| `python3 references/finding_guard.py check --root . --base HEAD` | pass before report: 491 findings, 258 cards, 202 open; 436/436 committed artifacts compared |
| `python3 tools/skill_payload_budget.py` | pass; all hard caps and reviewed exemptions valid |
| `python3 -m ruff format --check .` | 114 files, pass |
| `python3 -m ruff check .` | pass |
| `python3 -m mypy` | pass, 4 source files |
| `git ls-files -z -- '*.sh' \| xargs -0 --no-run-if-empty shellcheck --severity=error` | pass |
| `npm ci` | pass; 923 packages installed; expected Node 26 engine warning |
| Published `npm audit` capture and checker in the restricted environment | fail-closed as `AUDIT_UNAVAILABLE`; normalized evidence persisted; no vulnerability verdict claimed |
| `npm run test` | 230 pass, 4 skip, 0 fail |
| Node 22 `npm run test:coverage` | pass; 234-test receipt, 76.12% branches for changed executable `check-npm-audit.js` |
| `npm run format:check` | pass |
| `npm run lint` | pass with zero warnings |

## Scope gates

The full regression sweep has no new in-scope critical or medium finding. Its non-green results are
outside this card and reproduce at `b8fcc79c`, before the repair:

1. `version.txt` and the newest `CHANGELOG.md` entry are `7.1.1`, while `CLAUDE.md` Current state
   remains `7.1.0`. This is the operator-confirmed pre-existing drift and receives no `IV-nn`.
2. `NamedModelInReportsTests` finds the committed 17:22 verification report's tier field names no
   model and has no recorded exception. Both failures reproduce at `b8fcc79c`; the repair changed
   neither the report nor the contract test, so this pass does not mint an `IV-nn` for it.
3. `SignalledRunTests.test_a_command_still_alive_at_close_cannot_outlive_the_restore` reads an empty
   `command-group` file and errors reproducibly at `b8fcc79c`. The repair changed no probe-runner
   path; it is not an IMPL-02 regression and receives no `IV-nn` here.

The restricted network returned the real bounded npm 11 outage envelope, which the checker correctly
persisted as `unavailable` and rejected. An unrestricted rerun was not authorized by the execution
policy, so this report makes no live dependency-vulnerability claim.

---

## Holistic audit

### Consistency across cards — ✅

The repaired checker now matches the provenance interface already wired by IMPL-04. It preserves
the original policy semantics, output schema, and CI arguments; no conflict with IMPL-01 or IMPL-03
was introduced.

### Regressions — ⚠️

All Node behavior, Node 22 coverage, format, lint, type, shell, payload, coverage-floor, and
lifecycle checks pass. The full Python suite and live audit verdict are not green for the
scope-gated reasons above. Exact targeted reproduction at `b8fcc79c` proves the Python failures are
not repair regressions, and the restricted audit failure is the intended fail-closed transport
state rather than an accepted security verdict.

### Missed aspects — ✅

OP-02 is now realized in full: complete reports, invalid evidence, canonical unavailability,
capture provenance, status reconciliation, report accounting, transitive advisory resolution, and
policy failures are distinct and tested. No source aspect remains partial.

### Implementation cleanliness — ✅

The repair commit touches only the checker, its focused test module, and narrowly named fixtures.
No CI, policy exception, coverage floor, product source, debug code, or unrelated documentation was
changed.

### Quality metrics — ✅

The changed executable has 76.12% branch coverage under the passing Node 22 ratchet. Repository
floors pass at 93% for `finding_guard.py` and 89% for `tools/*`. No mutation runner is configured;
the two independent controlled reverts demonstrate that the new guards fail for their own invariant
rather than only for neighboring behavior.

### Security & performance of new code — ✅

Contradictory clean evidence can no longer pass policy, current npm 11 transport failure is retained
without leaking its message or stderr, and bounded lookalikes stay invalid. The change adds constant-
size key/type/status checks and no new loop, subprocess, network operation, or unbounded input path.

---

## Recommendation

✅ **Implementation complete for the original guide** — the only previously partial card is now
verified, so the cumulative result for that guide is 4/4 verified. This closes the original OP-02
card path; it does not substitute for independently verifying the repair guide's own IMPL-01, so
the later `…-2120.md#IV-01` finding remains graph-open until that separate card is verified. The
unrelated pre-existing red gates remain scope-gated work and are not silently relabeled as
regressions of this implementation.

## Next step

No fix plan is required for the original guide. Verify the already-implemented one-card repair guide
next so its own IV-01 identity can close, then run a fresh `/outcome-review` against the original
source report. The scope-gated repository failures need their own source finding or operator routing
outside this guide.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md`; `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-impl-report-20260807-2107.md`; `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120.md`; `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120-impl-guide-20260807-2126.md`; `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120-impl-guide-20260807-2126-impl-report-20260807-2137.md`; `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md`
- Scope: `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md#IMPL-01`; `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md#IMPL-02`; `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md#IMPL-03`; `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md#IMPL-04`
- State: `verified`
- Evidence: `88e674fe0cd702800ee50169f55a560c0062c44c`; `node --test test/quality/npm-audit-policy.test.js` 20/20; `npm run test` 230/4; Node 22 234-test coverage receipt; independent CLI states and two controlled reverts
- Next: `/impl-verify docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120-impl-guide-20260807-2126.md`
