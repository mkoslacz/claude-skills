# Implementation Verification Report — prospective IV `Read how` guard

## Verification moment

- **Date:** 2026-08-15 10:19:07 +0200
- **Branch:** `codex/probe-worktree-handoff-20260814`
- **Commit:** `7b05d888c48c7f5a983bd8e5e2bb3a2d7532d5ff` — `docs: guard self-contained IV Read how [IMPL-01]`
- **Impl guide:** `docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914-impl-report-20260815-0945.md`
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914.md#IMPL-01`
- **Source reports:** `docs/audits/operator-findings-20260815-0912-prospective-iv-read-how-guard.md`
- **Reviewer:** Codex (fresh independent `impl-verify` context)
- **Toolkit version:** 7.3.0
- **Reasoning tier applied:** standard verification floor in a Codex collaboration child; the child interface did not expose a separate model/effort selector. Implementing tier read from the implementation report: standard, `gpt-5.6-sol` at `high` effort.

The verifier's first action was `git -C /Users/botmateusz/workspaces/claude/claude-skills rev-parse HEAD`; it returned the expected full SHA above before any content read or write.

## Dashboard

| Metric | Value |
|---|---|
| Total cards | 1 |
| ✅ Implemented | 1 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 6 |
| DoD points met | 6 (100%) |
| Tests required | 3 semantic scenarios plus repository integration gates |
| Tests existing | 3/3 semantic scenarios (100%) |
| Tests passing | focused 1/1; clean full Python 745/745; Node 22 normal 301 passed + 4 explicit skips; native coverage 305-test receipt passed on clean explicit-evidence rerun |
| Branch coverage (changed files) | N/A for Markdown instruction plus contract test; repository gates: `finding_guard.py` 93%, `tools/*` 89% |
| Mutation score (changed files) | 2/2 semantic mutations detected; 1/1 wording control green |
| New findings (holistic audit) | 0 |

## Completion score: 100%

## Card verification

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914.md#IMPL-01` | verified | commit `7b05d888c48c7f5a983bd8e5e2bb3a2d7532d5ff`; focused live-template contract 1/1; independent in-memory mutations produced `IV-01`, `IV-03`, and empty defect sets respectively; clean full Python/static and Node 22 gates described below |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914-impl-report-20260815-0945.md`
- Previous verification-chain head: none
- New head: `docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914-verify-report-20260815-1019.md`
- Attempted set: `docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914.md#IMPL-01`
- Re-measured set: `docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914.md#IMPL-01`
- Cumulative verified set: `docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914.md#IMPL-01`

## Probe results

These probes were performed only in memory against the live fenced template; no repository or Git administration was mutated.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|---|---|---|---|---|---|---|
| `PROBE-01` | `docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914.md#IMPL-01` | live `impl-verify` Expected-effects command row | `` `npm test -- tests/users.validation.test.ts` `` → `Run that test` | independent disposable Python parser over in-memory text | match | `IV-01` |
| `PROBE-02` | `docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914.md#IMPL-01` | live disposable-root row | `Create a fresh disposable root from …, then` → `In the existing checkout,` | independent disposable Python parser over in-memory text | match | `IV-03` |
| `PROBE-03` | `docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914.md#IMPL-01` | live named-manual row | `record both values.` → `record both values!` | independent disposable Python parser over in-memory text | green-control | none |

The independent parser did not import or call the implementation test's assertion helper. It measured exactly four columns (`Finding`, `Observable`, `Read how`, `Value at emission`), three worked rows, one named-manual row with no command, and no live defects.

## Per-card verification

### IMPL-01 — Require self-contained IV measurements in the verification template ✅

**Status:** Implemented as planned and independently verified.

**DoD checklist:**

- [x] The live template states the exact-command/named-manual-observation rule and the conditional fresh fixture/root requirement while retaining exactly four expected-effects columns — `impl-verify/SKILL.md` and independent parser output.
- [x] The worked rows are self-contained: `IV-01` gives an exact npm command; `IV-02` names the independent verifier and the response values read; `IV-03` gives the fresh fixture root and exact Python command.
- [x] `ImplVerifyExpectedEffectReadHowContractTests` reads the unique live fenced report template and accepts both the command and named-manual branches.
- [x] The vague-command and missing-root mutations each redden only the intended row; punctuation-only wording remains green, both in the focused contract and in a separate in-memory verifier.
- [x] Expected-effects wiring, documented template, runtime, context-budget, lifecycle, Python/static, and Node 22 gates passed on their final clean measurements. `impl-verify/SKILL.md` is 29,179 bytes, below the 30,000-byte target.
- [x] `finding_guard.py check --root . --base HEAD` passed at the verified commit: 518 findings, 289 cards, 204 open, 510/510 committed artifacts compared.

**Tests:**

- Focused: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v tests.test_skill_behaviour.ImplVerifyExpectedEffectReadHowContractTests` — 1/1 passed.
- Full Python: `TMPDIR=/tmp/impl-verify-retry.fN4Cud/runtime-temp PYTHONDONTWRITEBYTECODE=1 COVERAGE_FILE=/tmp/impl-verify-retry.fN4Cud/.coverage python3 -m coverage run --branch -m unittest discover -s tests -t .` — 745/745 passed in 205.812 seconds.
- Repository static block: coverage floors 93% and 89%; finding guard, payload budget, Ruff format/check, mypy, and ShellCheck all passed.
- Node runtime: `/usr/local/opt/node@22/bin/node --version` — `v22.22.3`; npm `10.9.8`.
- Node dependencies/audit: `npm ci` passed; audit policy accepted 0 advisory paths with 0 exceptions.
- Node normal: `npm run test` — 301 passed, 4 explicitly skipped, 0 failed (305 total).
- Node native coverage: `npm run test:coverage -- --evidence-file /tmp/impl-verify-retry.fN4Cud/node-retry.DR8xeM/coverage-retry.log` — passed, 305 tests; receipt digest `sha256:1fe7df430f6f132eba8706bfc8c6be855608eb062365b2375ddca7284635d4dc`, 84,292 bytes.
- Node static: `npm run format:check` and `npm run lint` — passed.

**Environmental retries disclosed:**

- The first Python full run completed 745 tests with one unrelated `OSError: [Errno 28] No space left on device` from `tempfile.TemporaryDirectory()` in `ReviewCycleChangeBriefContractTests`. That exact test passed alone (1/1), then the full suite passed 745/745 under the explicit temporary root.
- The first Node attempt passed install, audit, and 83 tests without failures but its Chrome child stopped progressing for more than five minutes under the same system-temp pressure and was interrupted. No code changed.
- The clean explicit-temp Node retry passed the complete normal suite. Its first coverage invocation retained a failed transcript (`sha256:0cf2c889c69a93c095e4b87536f490926ddbd17e7644363d5ec03e4df1690b18`) with two unrelated inventory-test failures; both had passed in the normal suite. The immediate explicit-evidence coverage rerun passed all 305 tests and every floor. This instability is disclosed as host-pressure evidence, not presented as a target regression.

**Context budget:** Live family maxima equal the fixture exactly: review 64,614/70,000; delivery 88,015/96,000; experience 116,127/117,000; design 50,669/51,000; memory 63,323/66,000 bytes. `impl-verify` itself measures 80,719 invocation bytes. No ceiling or fixture change is required.

**Architecture:** The change stays in the mutable template and its direct live-template contract. It adds no semantic parser to `finding_guard.py`, no registry or second lifecycle store, and does not change committed historical evidence.

## Holistic audit

### Consistency across cards — ✅

There is one card. Template prose, worked rows, the focused contract, and the CLAUDE.md discovery note describe the same prospective rule.

### Regressions — ✅

Final clean Python/static and Node 22 measurements are green. The temporary-root incidents above were reproduced as environmental instability and did not follow the target change's semantics.

### Missed aspects — ✅

The source report's full intent is covered. Historical `EFF-01` remains immutable context only; it was not made a target IV, decision, source, or repaired report.

### Implementation cleanliness — ✅

The committed implementation changes only `impl-verify/SKILL.md`, its focused behavioral test, the implementation report, and a concise CLAUDE.md pointer. The context-budget fixture correctly remains unchanged. No debug or lifecycle sidecar mechanism was introduced.

### Quality metrics — ✅

The changed Markdown contract has direct semantic mutation evidence. Repository coverage floors, payload limits, context ceilings, and Node native coverage passed on the final clean measurements.

### Security & performance of new code — ✅

No runtime input, endpoint, dependency, or production loop was added. The test performs bounded in-memory parsing of one live fenced template.

## Recommendation

✅ **Implementation complete** — cumulative closure covers `IMPL-01`, no target IV was emitted, and final clean global measurements are green. Proceed to a fresh outcome review of the exact source report if the operator continues this branch.

## Next step

Fresh `/outcome-review` for `docs/audits/operator-findings-20260815-0912-prospective-iv-read-how-guard.md` against this verification report. The separately approved historical `EFF-01` decision remains a separate action.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914.md`; `docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914-impl-report-20260815-0945.md`; Previous verification-chain head: `none`
- Scope: `docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914.md#IMPL-01`
- State: verified
- Evidence: commit `7b05d888c48c7f5a983bd8e5e2bb3a2d7532d5ff`; focused contract 1/1; independent mutations matched; Python 745/745; Node 22 normal 301 passed + 4 skipped and explicit-evidence native coverage 305 passed
- Next: fresh `/outcome-review docs/audits/operator-findings-20260815-0912-prospective-iv-read-how-guard.md docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914-verify-report-20260815-1019.md`

This report is intentionally untracked and unstaged under the operator's no-stage/no-commit boundary. Therefore the content-level gate that discovers verification reports through `git ls-files` could not include this report itself; the committed-tree lossless check passed before report creation, and no claim is made that the unstaged report received the staged-artifact gate.
