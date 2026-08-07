# Implementation Verification Report

## Verification moment

- **Date:** 2026-08-07 21:20:40 +0200
- **Branch:** `main`
- **Commit:** `b8fcc79c9031f42ceb0e51c9de59589a9087eec6` — `docs: record production gate implementation`
- **Impl guide:** `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-impl-report-20260807-2107.md`
- **Source reports:** `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md`
- **Reviewer:** Codex (`impl-verify` skill), fresh independent child task with no implementation context
- **Toolkit version:** 7.1.1
- **Reasoning tier applied:** `high` verification floor, executed on `gpt-5.6-sol` at per-agent `xhigh` reasoning; the parent launched this verifier with `fork_turns=none`. Implementing tiers read from the implementation report: IMPL-01 `standard` on `gpt-5.6-terra` at per-agent `high`; IMPL-02, IMPL-03, and IMPL-04 `high` on `gpt-5.6-sol` at per-agent `xhigh`.
- **Runtime and workspace mode:** Codex collaboration runtime, single-agent independent verification in the shared working directory; no sub-agent launch, staging, commit, or implementation edit was performed.

## Dashboard

| Metric | Value |
|---|---|
| Total cards | 4 |
| ✅ Implemented | 3 (75%) |
| ⚠️ Partial | 1 (25%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 19 |
| DoD points met | 17 (89.5%) |
| Tests required | 8 scenario groups |
| Tests existing | 7 complete groups plus 1 partial group; IMPL-02 lacks contradictory-capture and current npm-outage-envelope cases |
| Tests passing | All existing in-scope tests pass; the missing IMPL-02 cases are reproduced by independent adversarial checks |
| Branch coverage (changed files) | No single changed-file percentage is configured; Node 22 native ratchet passed for 229 tests, `references/finding_guard.py` reported 93%, and `tools/*` reported 89% |
| Mutation score (changed files) | N/A — no mutation runner is configured; contract mutations and independent adversarial inputs were used |
| New findings (holistic audit) | 1 |

## Completion score: 87.5%

Calculated as `(3 implemented + 1 partial × 0.5) / 4 = 87.5%`.

---

## Card verification

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md#IMPL-01` | verified | `5780db47`; unsupported Node 26 returns `NODE_COVERAGE_RUNTIME_UNSUPPORTED`, Node 26 behavior tests pass, and Node 22 coverage emits a valid 229-test receipt |
| `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md#IMPL-02` | partial | `593600e5`; 15/15 policy tests pass, but independent inputs show contradictory exit provenance is accepted and the current npm 11 outage envelope is misclassified; see IV-01 |
| `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md#IMPL-03` | verified | `593600e5`; `python3 -m unittest tests.test_skill_behaviour tests.test_finding_guard` passes 289/289 and materializes both Class-B graph shapes plus the decision boundary |
| `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md#IMPL-04` | verified | `d33c61aa`; workflow contract passes 4/4, the nine in-scope documentation/version-copy tests pass, published gate blocks are byte-identical, and Node 22 coverage passes |

---

## Per-card verification

### IMPL-01 — Make the native coverage runtime contract explicit ✅

**Status:** Verified at `5780db47`; the runtime preflight occurs before evidence allocation and child spawning.

**DoD checklist:**

- [x] Every non-22 major is rejected with stable code `NODE_COVERAGE_RUNTIME_UNSUPPORTED` before `openEvidence` and `spawnSync` — `design-prototype/tools/quality/run-node-coverage.js:117-128,152-162`.
- [x] Injected Node 21/26 proves no-spawn/no-evidence and injected Node 22 reaches the existing receipt path — `design-prototype/tools/test/quality/executable-quality.test.js`.
- [x] Real Node 22.23.2 produces the normal receipt for 229 tests and retains the 75.14% `proto-comments.js` floor; no baseline or product source changed in `c76c33f8..d33c61aa`.
- [x] The ordinary Node 26.7.0 suite remains runnable: 225 pass, 4 skip, 0 fail; its coverage command exits with the runtime error rather than `COVERAGE_REGRESSION`.

**Tests:** Unit/runtime 16 pass and 1 expected skip on Node 26; integration coverage receipt passes on Node 22.

**Edge cases:** A caller-selected evidence path remained absent for injected unsupported majors; future majors are rejected by the exact-major check; existing child-failure evidence behavior remains covered.

**Architecture:** Correct boundary in the existing wrapper and injected seams; no product branch, floor, or baseline was weakened.

### IMPL-02 — Preserve and validate npm-audit provenance fail-closed ⚠️

**Status:** Partial at `593600e5`; capture persistence and report invariants are strong, but the semantic provenance boundary is incomplete.

**DoD checklist:**

- [x] Complete v2 reports normalize as `clean` or `vulnerable`, and a valid vulnerable report with exit 1 reaches policy.
- [ ] Canonical unavailability and every contradictory capture are distinct from invalid evidence — **MISSING:** the live npm 11 outage envelope (`error,message` at the top level; `detail,summary` inside `error`) is classified `AUDIT_INVALID`, while a clean report with captured exit 1 is accepted as `clean`.
- [ ] Raw stdout, stderr, and exit provenance are fully validated — **MISSING:** byte/digest and canonical-integer validation exists, but no consistency check relates the captured exit status to `clean`, `vulnerable`, or `unavailable` observations.
- [x] Severity totals and string-form `via` reachability are enforced by independently discriminating fixtures.
- [x] Policy parsing remains `POLICY_INVALID`; approved and unapproved advisories still reach the reviewed-exception policy.

**Tests:** The shipped policy suite passes 15/15. It covers malformed/noncanonical captures but has no case for a canonical integer that contradicts the report, and its unavailable fixture does not match the current npm 11 envelope observed by the published command.

**Edge cases:** Missing and unsafe capture paths persist schema-v2 invalid evidence; stderr content is not leaked; normalized-output path protections remain intact. IV-01 covers the two untested semantic cases.

**Architecture:** The code remains in the correct quality boundary and reuses the evidence helpers. The defect is in `canonicalUnavailableReport` and the absence of observation/status reconciliation in `main`, not in CI wiring.

### IMPL-03 — Make Class-B outcome effects converge without rewriting history ✅

**Status:** Verified at `593600e5`; settled and unresolved historical Class-B paths now have opposite, convergent graph shapes.

**DoD checklist:**

- [x] A historical-only Class B with an exact independently verified prospective guard remains visible as `B — settled historical baseline` and emits no EFF.
- [x] Without that guard, the procedure emits an EFF whose expected effect reads a fresh emitter/test artifact rather than immutable history.
- [x] The shared lifecycle contract requires a mutable post-emission locus and permits committed lifecycle artifacts only as baseline.
- [x] Legacy EFF-01/EFF-02 receive a proposal-only operator-decision handoff; no historical report or decision row was changed or created.
- [x] Behavioral and lifecycle tests redden blind inheritance, a missing/unverified guard, automatic decisions, duplicate decisions, and rejection of active planned work.

**Tests:** `tests.test_skill_behaviour` plus `tests.test_finding_guard` pass 289/289, including materialized settled/unresolved reports and the active-card decision boundary.

**Edge cases:** The procedure requires exact `verified`, keeps mixed mutable/historical effects repairable, and leaves legacy EFFs open until operator confirmation.

**Architecture:** The detailed branching stays in `outcome-review/SKILL.md`; the shared reference carries only the cross-skill mutable-locus rule.

### IMPL-04 — Wire the repaired quality contracts into CI and the published gate block ✅

**Status:** Verified at `d33c61aa`; CI and all three published command blocks call the new interfaces consistently.

**DoD checklist:**

- [x] CI captures raw stdout, stderr, normalized evidence, and canonical exit status, uploads all four under `always()`, and uses neither `|| true` nor `continue-on-error`.
- [x] CI passes stderr/status/normalized paths to the checker and therefore fails after retaining invalid or unavailable evidence; valid vulnerability evidence still reaches policy.
- [x] `CLAUDE.md`, `AGENTS.md`, and `README.md` gate blocks are byte-identical and name exact Node 22 as the native-coverage precondition without a machine-specific path.
- [x] CI remains pinned to Node 22; workflow and documentation mutation contracts pass.
- [x] No coverage floor, baseline, security verdict, or test was weakened.

**Tests:** Workflow contract 4/4; nine scoped documentation/version tests pass; Node 22 integration receipt passes. The tenth version-consistency test is a scope-gated baseline failure documented below.

**Edge cases:** Exit 1 from `npm audit` is retained before policy; `always()` preserves available evidence after policy failure; the operator command uses `mktemp -d` and a portable PATH precondition.

**Architecture:** CI is the executable fourth copy while the three published blocks remain identical. IV-01 belongs to the checker implementation in IMPL-02; the integration wiring itself is complete.

---

## Independent adversarial checks

| Check | Command / input | Result |
|---|---|---|
| Contradictory clean capture | invoke `main` with `clean.json`, empty stderr, and canonical exit-status `1\n` | **Accepted** as `clean`; expected `AUDIT_INVALID` |
| Contradictory unavailable capture | invoke `main` with the shipped `unavailable.json`, empty stderr, and canonical exit-status `0\n` | Rejected as `AUDIT_UNAVAILABLE`; expected contradiction classification `AUDIT_INVALID` |
| Current npm 11 outage envelope | published capture sequence under Node 26.7.0 / npm 11.19.0 | exit 1; 202 stdout bytes; 388 stderr bytes; top-level keys `error,message`, nested keys `detail,summary`; checker persisted failure then returned `AUDIT_INVALID`, not `AUDIT_UNAVAILABLE` |
| Unsupported coverage runtime | `npm run test:coverage` on Node 26.7.0 | `NODE_COVERAGE_RUNTIME_UNSUPPORTED`, not a coverage regression |
| Supported coverage runtime | `PATH=/opt/homebrew/opt/node@22/bin:$PATH npm run test:coverage` | passed; 229 tests; bounded receipt emitted |

## Command results

| Command | Result |
|---|---|
| `node --test test/quality/executable-quality.test.js` | 16 pass, 1 expected skip, 0 fail on Node 26.7.0 |
| `node --test test/quality/npm-audit-policy.test.js` | 15/15 pass |
| `python3 -m unittest tests.test_skill_behaviour tests.test_finding_guard` | 289/289 pass |
| `python3 -m unittest tests.test_npm_audit_workflow_contract` | 4/4 pass |
| `python3 -m unittest tests.test_version_consistency` | 9 pass, 1 scope-gated baseline failure |
| `python3 -m coverage run --branch -m unittest discover -s tests -t .` | red only because the included version-copy test is already red at `593600e`; coverage data produced |
| `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` | 93%, pass |
| `python3 -m coverage report --include='tools/*' --fail-under=83` | 89%, pass |
| `python3 references/finding_guard.py check --root . --base HEAD` | pass: 490 findings, 257 cards, 203 open; 433/433 committed artifacts compared |
| `python3 tools/skill_payload_budget.py` | pass; all skills below hard cap, reviewed exemptions valid |
| `python3 -m ruff format --check .` | 114 files formatted, pass |
| `python3 -m ruff check .` | pass |
| `python3 -m mypy` | pass, 4 source files |
| `git ls-files -z -- '*.sh' \| xargs -0 --no-run-if-empty shellcheck --severity=error` | pass |
| `npm ci` | pass; 923 packages installed; Node 26 engine warning for dependencies supporting 20/22/24 |
| published live `npm audit` capture and checker | audit service unavailable locally; capture persisted and checker failed closed as `AUDIT_INVALID`; no vulnerability verdict was claimed |
| `npm run test` | 225 pass, 4 skip, 0 fail |
| Node 22 `npm run test:coverage` | pass, 229 tests |
| Node 26 `npm run test:coverage` | deliberate `NODE_COVERAGE_RUNTIME_UNSUPPORTED` |
| `npm run format:check` | pass |
| `npm run lint` | pass with zero warnings |

## Scope-gated baseline

`tests.test_version_consistency.VersionConsistencyTests.test_version_copies_agree_on_the_live_tree`
fails because `version.txt` and the newest `CHANGELOG.md` entry are `7.1.1`, while the
`CLAUDE.md` Current state line is `7.1.0`. This exact disagreement is present at commit
`593600e5eaecdfdb00d6cb65fee62049215bb74e`, before IMPL-04 started, and the implementation
only changed the quality-gate block in `CLAUDE.md`. It is outside OP-01..OP-03, is not caused by
this implementation, does not downgrade a card, and is therefore not assigned an `IV-nn` identity.

---

## Holistic audit

### Consistency across cards — ⚠️

The runtime pin, Class-B convergence contract, CI capture, and published blocks are mutually
consistent. The only cross-card gap is that the fully wired CI path reaches an audit checker whose
semantic provenance validation is incomplete; IMPL-04 is wired correctly, while IMPL-02 remains
partial under IV-01.

### Regressions — ⚠️

All in-scope targeted suites, Node behavior, Node 22 coverage, format, lint, type, shell, payload,
coverage-floor, and lifecycle gates pass. The full Python suite contains the one scope-gated
version-copy failure above. No earlier verification of these four cards exists, so no downgrade
finding is required.

### Missed aspects — ⚠️

OP-01 and OP-03 are fully realized. OP-02's retained evidence and report invariants landed, but its
explicit requirement to distinguish unavailable from contradictory/invalid capture did not fully
land. No skipped lower-severity source finding was introduced by this guide.

### Implementation cleanliness — ✅

The implementation commits are scoped, `git diff --check` is clean, no debug/WIP code or unrelated
dependency change was introduced, documentation was updated in the intended locations, and the
working tree was clean before this report was created.

### Quality metrics — ⚠️

Configured coverage floors pass at 93% for `finding_guard.py` and 89% for `tools/*`; the Node 22
native ratchet passes for 229 tests. Mutation tooling is not configured. The adversarial audit
inputs found a behavior that the 15-test npm policy suite does not cover, so the green nominal suite
is not sufficient evidence for IMPL-02.

### Security & performance of new code — ❌

No unbounded loop, unsafe normalized-output path, stderr disclosure, or child-process expansion was
found. Security evidence nevertheless remains fail-open for one contradictory state: a clean report
paired with captured exit 1 is accepted. The current npm outage shape is also mislabeled, which
reduces the diagnostic value of retained CI evidence. This is IV-01.

---

## Findings (sorted by severity)

Findings ready to be passed to `/impl-guide` as input for the next iteration.

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|---|---|---|---|---|---|---|
| IV-01 | DoD gap / security evidence | ❌ crit. | `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md#IMPL-02` | `design-prototype/tools/quality/check-npm-audit.js:172-180,462-489`; `design-prototype/tools/test/quality/npm-audit-policy.test.js:254-330` | The checker validates capture bytes and integer syntax but never reconciles exit status with the normalized observation. It accepts `clean.json` plus exit 1 as `clean`, and its strict unavailable shape rejects the current npm 11 outage envelope as `invalid`. This violates the card's explicit contradictory-capture and unavailable-vs-invalid DoD and leaves CI able to accept semantically contradictory security evidence. | Add an explicit observation/status consistency table, recognize the bounded current npm 11 unavailability envelope without accepting arbitrary error JSON, and add independent fixtures for clean+nonzero, vulnerable+zero if npm's contract forbids it, unavailable+zero, and the observed npm 11 outage shape. Preserve normalized evidence before every refusal. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120.md#IV-01` | named npm-policy tests reject a complete clean report with captured exit 1 as `AUDIT_INVALID` and classify the bounded current npm 11 outage envelope as `AUDIT_UNAVAILABLE` | after the repair, revert the observation/status reconciliation and npm-11-envelope recognition separately, then run `cd design-prototype/tools && node --test test/quality/npm-audit-policy.test.js`; the two named regression tests must redden independently | no such tests exist; independent probes accept `clean` + exit 1 and classify the observed npm 11 outage envelope as `AUDIT_INVALID` |

## Recommendation

⚠️ **Requires fixes** — one critical in-scope finding remains. Generate a focused repair guide from
this report, implement IV-01, then re-run `impl-verify` against the original guide so IMPL-02 can
converge from `partial` to `verified`.

## Suggested CLAUDE.md Updates

### Known Issues Updates

- **ADD:** Critical — npm-audit evidence validation does not reconcile captured exit status with
  `clean`/`vulnerable`/`unavailable`, and the current npm 11 outage envelope is classified as
  `invalid`. This update was not applied because the operator explicitly limited this pass to a new
  verification report and forbade edits to committed implementation artifacts.

## Next step

Run `/impl-guide docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120.md` in a fresh session, implement IV-01, then re-run `/impl-verify docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md`.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md`; `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-impl-report-20260807-2107.md`; `docs/audits/operator-findings-20260807-2018-review-cycle-production-gates.md`
- Scope: `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md#IMPL-01`; `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md#IMPL-02`; `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md#IMPL-03`; `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025.md#IMPL-04`; `IV-01`
- State: `partial`
- Evidence: `b8fcc79c9031f42ceb0e51c9de59589a9087eec6`; Node 22 229-test coverage receipt; Python 289/289 card suite; Node 225/4 behavior suite; independent contradictory-capture and npm-11-outage probes
- Next: `/impl-guide docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120.md`
