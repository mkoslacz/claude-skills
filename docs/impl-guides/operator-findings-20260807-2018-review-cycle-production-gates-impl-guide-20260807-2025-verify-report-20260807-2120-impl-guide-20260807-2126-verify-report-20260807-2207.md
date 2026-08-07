# Implementation Verification Report

## Verification moment

- **Date:** 2026-08-07 22:07:48 +0200
- **Branch:** `main`
- **Commit:** `2f403e59faeb00ede4ed1b5841253bb3be127f38` — `docs: reverify production gate repairs`
- **Impl guide:** `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120-impl-guide-20260807-2126.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120-impl-guide-20260807-2126-impl-report-20260807-2137.md`
- **Source finding report:** `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120.md`
- **Latest original-guide remeasurement:** `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2155.md`
- **Reviewer:** Codex (`impl-verify` skill), fresh independent child task
- **Toolkit version:** 7.1.1
- **Reasoning tier applied:** `high` verification floor on `gpt-5.6-sol`; the collaboration runtime does not expose this child task's live effort value, recorded as an explicit abstention rather than inferred. The repair implementation report records `high` on `gpt-5.6-sol` at per-agent `xhigh`.
- **Runtime and workspace mode:** Codex collaboration runtime, single-agent independent verification in the shared working directory. Destructive checks ran in a local clone at the verified commit; no source edit, staging, commit, or sub-agent launch was performed.
- **Verifier start commit:** `2f403e59faeb00ede4ed1b5841253bb3be127f38`

## Dashboard

| Metric | Value |
|---|---|
| Total cards | 1 |
| ✅ Implemented | 1 (100%) |
| ⚠️ Partial | 0 |
| ❌ Not implemented | 0 |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 5 |
| DoD points met | 5 (100%) |
| Tests required | 2 integration groups plus the unit matrix named by the guide |
| Tests existing | All required states, legacy cases, and eight bounded-lookalike fixtures |
| Tests passing | 20/20 focused; 230 pass, 4 environment-dependent skip, 0 fail in full Node behavior |
| Branch coverage (changed files) | `check-npm-audit.js` 76.12% under the passing Node 22 native ratchet |
| Mutation score (changed files) | N/A — no mutation runner; two independent controlled reverts reddened 2 and 1 exact tests |
| New findings (holistic audit) | 0 |

## Completion score: 100%

Calculated as `(1 implemented × 1.0) / 1 = 100%`.

---

## Card verification

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120-impl-guide-20260807-2126.md#IMPL-01` | verified | repair `2865c72afc5a5378996610ffc96e979f09968ae8` at tested HEAD `2f403e59`; independent five-state CLI matrix, 20/20 focused tests, two controlled reverts, 230/4 full Node behavior, and a 234-test Node 22 coverage receipt |

---

## Per-card verification

### IMPL-01 — Reconcile npm-audit observation with captured exit provenance ✅

**Status:** Verified. The implementation closes `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120.md#IV-01`: observation and canonical exit provenance now reconcile before policy, the current npm 11 transport envelope is recognized narrowly, and normalized evidence is persisted before every refusal.

**DoD checklist:**

- [x] A complete clean v2 report with status `1` persists `observation: invalid` and `AUDIT_INVALID`; status `0` stays clean — `design-prototype/tools/quality/check-npm-audit.js:197-202,483-525` and `design-prototype/tools/test/quality/npm-audit-policy.test.js:254-271`.
- [x] The bounded npm 11 envelope with status `1` persists `unavailable` and `AUDIT_UNAVAILABLE`; the same envelope with status `0` persists `invalid` and `AUDIT_INVALID` — `design-prototype/tools/quality/check-npm-audit.js:172-195,197-202,483-525` and `design-prototype/tools/test/quality/npm-audit-policy.test.js:384-425`.
- [x] A valid vulnerable report remains policy-driven with both status `1` and status `0` — `design-prototype/tools/test/quality/npm-audit-policy.test.js:273-335`. Independent public-interface calls accepted both as `vulnerable` under the same reviewed fixture exception.
- [x] Legacy canonical unavailable, malformed, unsafe, noncanonical-status, policy-invalid, and normalized-output protection cases all pass in the 20-test focused suite. Normalized evidence retains only capture byte counts, digests, canonical status, observation, advisories, and stable error code; neither the injected stderr secret nor the npm 11 URL appears in it.
- [x] Independent controlled revert A removed only observation/status reconciliation and reddened exactly the clean+nonzero and unavailable+zero tests. Controlled revert B removed only npm 11-envelope recognition and reddened exactly the bounded-envelope/no-leak test. The isolated clone was restored byte-for-byte and ended clean after both measurements.

**Tests:**

- Unit and focused integration: `cd design-prototype/tools && node --test test/quality/npm-audit-policy.test.js` — 20/20 pass.
- Independent CLI matrix: `clean+1 → AUDIT_INVALID/invalid`; `npm11+1 → AUDIT_UNAVAILABLE/unavailable`; `npm11+0 → AUDIT_INVALID/invalid`; `vulnerable+1 → accepted/vulnerable`; `vulnerable+0 → accepted/vulnerable`.
- Bounded lookalikes: extra top-level field, extra nested field, multiline message, NUL-bearing message, string-valued `error`, wrong message form, non-string `detail`, and non-string `summary` all persist `AUDIT_INVALID/invalid` without evidence leakage.
- Full Node behavior: `npm run test` — 230 pass, 4 environment-dependent skip, 0 fail.
- Native Node 22 coverage: `PATH=/opt/homebrew/opt/node@22/bin:$PATH npm run test:coverage` — passing receipt for 234 tests; `check-npm-audit.js` has 86.82% line, 76.12% branch, and 92.50% function coverage.

**Edge cases:** The recognizer requires exact top-level `error,message` keys, exact nested `detail,summary` keys, string values, and one single-line `request to … failed, reason: …` message. The exit status is a canonical integer in `0..255`; only clean and unavailable observations have status coherence constraints, so vulnerability remains a policy decision rather than a transport inference.

**Architecture:** The repair stays inside the existing audit-evidence boundary and its focused fixtures. The policy exception layer, CI workflow, public CLI arguments, coverage baseline, and documentation blocks are unchanged. No declared-scope file changed after repair commit `2865c72a` through tested HEAD `2f403e59`.

---

## Independent adversarial checks

| Check | Independent result |
|---|---|
| Clean v2 report + canonical status `1` | CLI exits nonzero; normalized evidence is `invalid` / `AUDIT_INVALID` |
| Bounded npm 11 outage + status `1` | CLI exits nonzero; normalized evidence is `unavailable` / `AUDIT_UNAVAILABLE` |
| Same npm 11 outage + status `0` | CLI exits nonzero; normalized evidence is `invalid` / `AUDIT_INVALID` |
| Vulnerable report + status `1` | Accepted under the reviewed fixture exception; observation remains `vulnerable` |
| Vulnerable report + status `0` | Accepted under the same exception; observation remains `vulnerable` |
| Eight bounded-envelope lookalikes | All persist `invalid` / `AUDIT_INVALID`; injected stderr and outage URL remain absent from normalized JSON |
| Remove status reconciliation in an isolated clone | Exactly 2 tests red: clean+nonzero and npm11-unavailable+zero |
| Remove npm 11 recognition separately | Exactly 1 test red: bounded npm 11 envelope classified as unavailable without leakage |
| Published npm 11 capture in the restricted environment | `npm audit` exits `1`; checker exits `1` with `AUDIT_UNAVAILABLE`; 202 stdout bytes and 388 stderr bytes are retained only as byte counts and digests |

## Command results

| Command | Result |
|---|---|
| `node --test test/quality/npm-audit-policy.test.js` | 20/20 pass |
| Independent public-interface matrix and eight lookalikes | 13/13 expected classifications; evidence-first/no-leak assertion passes in every case |
| Two independent controlled reverts in a local clone | status reconciliation: 2 exact reds; npm 11 recognition: 1 exact red; clone restored clean |
| `python3 -m coverage run --branch -m unittest discover -s tests -t .` | 604 run; 3 failures and 1 error, all reproduced unchanged at pre-repair commit `b8fcc79c`; see Scope gates |
| `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` | 93%, pass |
| `python3 -m coverage report --include='tools/*' --fail-under=83` | 89%, pass |
| `python3 references/finding_guard.py check --root . --base HEAD` | pass before report: 491 findings, 258 cards, 201 open; 437/437 committed artifacts compared |
| `python3 tools/skill_payload_budget.py` | pass; hard caps and reviewed exemptions valid |
| `python3 -m ruff format --check .` | 114 files, pass |
| `python3 -m ruff check .` | pass |
| `python3 -m mypy` | pass, 4 source files |
| `git ls-files -z -- '*.sh' \| xargs -0 --no-run-if-empty shellcheck --severity=error` | pass |
| `npm ci` | pass; 923 packages installed; expected Node 26 engine warning |
| Published `npm audit` capture and checker in the restricted environment | fail-closed as `AUDIT_UNAVAILABLE`; normalized evidence persisted; no vulnerability verdict claimed |
| `npm run test` | 230 pass, 4 skip, 0 fail |
| Node 22 `npm run test:coverage` | pass; 234-test receipt and 76.12% branch coverage for the changed checker |
| `npm run format:check` | pass |
| `npm run lint` | pass with zero warnings |
| `git diff --check` | pass |

## Scope gates

The full regression sweep found no new in-scope critical or medium issue. Its four non-green Python results were reproduced with the exact same assertions at `b8fcc79c9031f42ceb0e51c9de59589a9087eec6`, before repair commit `2865c72a`:

1. `tests.test_version_consistency.VersionConsistencyTests.test_version_copies_agree_on_the_live_tree` still sees `version.txt` and `CHANGELOG.md` at `7.1.1` while `CLAUDE.md` says `7.1.0`.
2. `NamedModelInReportsTests.test_every_post_rule_report_names_the_model_its_tier_resolved_to` still finds no named model in the committed 17:22 verification report.
3. `NamedModelInReportsTests.test_the_recorded_exception_still_names_a_live_defect` still sees the same report defect without an exception.
4. `SignalledRunTests.test_a_command_still_alive_at_close_cannot_outlive_the_restore` still reads an empty `command-group` file and errors.

The repair changed neither the affected report, version copy, nor probe-runner path. These are proven pre-existing baseline defects outside the one-card guide, so this verification assigns no new `IV-nn` identity to them. The restricted npm-audit transport failure is the intended fail-closed unavailability state, not a dependency-vulnerability verdict.

---

## Holistic audit

### Consistency across cards — ✅

The one-card repair reconciles the checker with the provenance interface already used by the published command and CI. Clean, vulnerable, unavailable, and invalid remain distinct observations with stable codes and one evidence schema.

### Regressions — ⚠️

All in-scope Node behavior, Node 22 coverage, format, lint, type, shell, payload, coverage-floor, and lifecycle gates pass. The full Python suite retains exactly the four independently baseline-proven failures above; none intersects the repair's declared scope or behavior.

### Missed aspects — ✅

Every aspect of source `IV-01` is now realized: semantic status reconciliation, bounded npm 11 recognition, vulnerable-zero policy behavior, evidence-first persistence, no raw stderr/outage leakage, negative lookalikes, and independently failing guards.

### Implementation cleanliness — ✅

Repair commit `2865c72a` contains only the checker, its focused test module, and narrowly named npm-audit fixtures. There is no debug code, policy exception, dependency change, baseline relaxation, public-interface change, or later edit to that scope.

### Quality metrics — ✅

The changed checker has 76.12% branch coverage under the passing Node 22 ratchet. Repository coverage floors pass at 93% for `finding_guard.py` and 89% for `tools/*`. Mutation tooling is not configured; the two independent controlled reverts prove that each new guard fails on its own invariant.

### Security & performance of new code — ✅

Contradictory clean evidence cannot reach policy, npm 11 transport failure cannot masquerade as clean or vulnerable, zero-status unavailability is invalid, and structurally similar error JSON remains invalid. Normalized evidence exposes only bounded metadata and stable codes. The repair adds constant-size key, type, message-form, and status checks with no new subprocess, network call, retry, or loop.

---

## Findings (sorted by severity)

No new in-scope critical or medium findings.

## Recommendation

✅ **Implementation complete** — the repair guide's only card is independently verified. This verification closes `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120.md#IV-01` through its exact planned card. The pre-existing repository failures remain separately scope-gated and are not silently relabeled as repair regressions.

The skill's post-report `CLAUDE.md` phase and the usual stage/commit durability step were deliberately not performed because the operator restricted this task to one new report and explicitly forbade staging, committing, or any other file edit.

## Next step

Run `/outcome-review docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120.md docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120-impl-guide-20260807-2126-verify-report-20260807-2207.md` in a fresh session.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120-impl-guide-20260807-2126.md`; `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120-impl-guide-20260807-2126-impl-report-20260807-2137.md`; `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120.md`; `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2155.md`
- Scope: `docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120-impl-guide-20260807-2126.md#IMPL-01`
- State: `verified`
- Evidence: `2f403e59faeb00ede4ed1b5841253bb3be127f38`; independent five-state CLI matrix; 20/20 focused tests; two controlled reverts; 230/4 full Node behavior; Node 22 234-test coverage receipt; pre-repair baseline reproduction of all unrelated red gates
- Next: `/outcome-review docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120.md docs/impl-guides/operator-findings-20260807-2018-review-cycle-production-gates-impl-guide-20260807-2025-verify-report-20260807-2120-impl-guide-20260807-2126-verify-report-20260807-2207.md`
