# Implementation Report — prospective IV `Read how` guard

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914.md`
- **Source report:** `docs/audits/operator-findings-20260815-0912-prospective-iv-read-how-guard.md`
- **Invocation mode:** initial/full — delivery round 1/5
- **Verification feedback:** none — initial/full attempt
- **Previous verification-chain head:** none
- **Newest prior implementation evidence:** none — initial/full attempt
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914.md#IMPL-01`
- **Result commit:** uncommitted; the implementation, required handoff note, and this report are staged before the final artifact-aware rerun and commit.
- **Toolkit version:** 7.3.0
- **Runtime and workspace mode:** Codex desktop collaboration runner via `spawn_agent`; shared working directory; one sequential workstream because the template, its contract, and mandatory-path remeasurement overlap.
- **Reasoning tier applied:** Workstream A: standard — `gpt-5.6-sol` with `high` effort, resolved per-agent. No tier degradation, off-table resolution, or mixed-tier uplift.
- **Agent bases:** Workstream A reported `f5ae3fb9c866720ef794ed743e03dd39965aa1f1` before any reads or writes, matching the admitted guide base.
- **Baseline tests:** 65 focused behavior/runtime tests passed before the workstream.
- **Final tests:** 745 Python tests passed in 345.557 seconds (+1); Node 22.22.3 passed 301 tests with 4 explicit skips, and native Node coverage passed 305 tests.
- **Branch coverage (changed files):** N/A — the changed production artifact is a Markdown instruction and the new behavior is a test contract; the repository's mandatory coverage guards passed at 93% (`finding_guard.py`) and 89% (`tools/*`).
- **Mutation score (changed files):** 2/2 semantic in-memory mutations reddened the focused contract; 1/1 wording-only control remained green.
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none.

## Review-cycle admission

`begin_implementation_attempt` admitted exactly this guide and exact card before the agent launch:
delivery round 1/5, pending card set `{IMPL-01}`, no verification feedback. This is a new
direct-change branch from `OP-01`; the historical `EFF-01` remains context only and was not
reclassified, edited, or planned by this attempt.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914.md#IMPL-01` | implemented | live template now requires a self-contained exact command or named manual observation and explicit fresh fixture/root setup when needed; `ImplVerifyExpectedEffectReadHowContractTests` reads that live template and proves the prescribed mutations |

Fix level: inline (one live template boundary and its direct behavioral contract). The change adds
no parser or lifecycle authority to `finding_guard.py`, no state store, and no mutation to a
committed historical report.

## Mutation evidence

| Mutation | Target | Expected result | Result |
|---|---|---|---|
| replace the compliant command with `Run that test` | live fenced `impl-verify` verification-report template | only `IV-01` is rejected as vague | matched |
| remove `Create a fresh disposable root from ...` | live fenced template's `IV-03` Read how | only `IV-03` is rejected for missing fixture/root setup | matched |
| change only `record both values.` punctuation | live fenced template's manual-observation row | no finding is rejected | green control matched |

## Architectural changes

1. The `impl-verify` report template now makes an IV's `Read how` independently executable or
   independently observable: it names a command, or names what an independent verifier reads.
2. The fixture-dependent example puts its disposable-root creation and exact test command in the
   same cell. The manual-observation example names the verifier, subject, and reading.
3. `ImplVerifyExpectedEffectReadHowContractTests` extracts the unique live fenced report template
   by its `Findings`, `Expected effects`, and `Handoff` structure. It therefore fails if the
   semantic rule is removed, weakened, or moved into an unrelated copied string.

## CLAUDE.md Changes Made

Added one concise Gotcha pointing to the canonical live-template contract, including the immutable
historical-report boundary. It is a discovery aid for future implementers, not a duplicate rule.

## Deviations from plan

`tests/fixtures/skill-behaviour/context-budget.json` was remeasured but unchanged: delivery's
maximum remains byte-exactly `start-impl` at 88,015 B against the recorded 96,000 B ceiling, while
`impl-verify/SKILL.md` is 29,179 B and remains below its 30,000 B target. The required CLAUDE.md
handoff note is a post-wave implementation obligation; it introduces no additional mechanism.

## Quality evidence

- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_skill_behaviour` — 119 passed.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_runtime_execution_contract` — 44 passed.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_lightweight_contract.DocumentedTemplateTests tests.test_lightweight_contract.DocumentedReportTemplateTests` — 12 passed.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m coverage run --branch -m unittest discover -s tests -t .` — 745 passed; coverage gates 93% and 89% passed.
- `python3 references/finding_guard.py check --root . --base HEAD`, `python3 tools/skill_payload_budget.py`, Ruff format/check, mypy, and ShellCheck — passed before report staging.
- With `/usr/local/opt/node@22/bin` selected: npm 10.9.8 `npm ci`, captured `npm audit --json` policy (0 advisory paths), `npm run test`, native coverage, format, and lint — passed. A first capture used a shell-status variable form the checker rejected; an immediately repeated capture in a preserved temporary evidence directory passed without changing code or dependencies.
- `./install.sh` refreshed 40 links across the two configured agents.

## Follow-up

Start a fresh context, print and open:

`Implementation report under test: docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914-impl-report-20260815-0945.md`

Then run `/impl-verify docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914.md`. If it verifies `IMPL-01`, run a fresh `/outcome-review` for `docs/audits/operator-findings-20260815-0912-prospective-iv-read-how-guard.md`; only afterward may the separately approved historical `EFF-01` decision be recorded.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914.md`
- Scope: `docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914.md#IMPL-01`
- State: implemented
- Evidence: staged implementation; full Python coverage, static gates, and Node 22.22.3 gates passed; `ImplVerifyExpectedEffectReadHowContractTests`
- Next: fresh `/impl-verify docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914.md`
