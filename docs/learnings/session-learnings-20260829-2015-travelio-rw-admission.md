*plumbrule v12.0.1*

# Session learnings — travelio read-write admission

**Generated:** 2026-08-29 20:15:43 +0200
**Toolkit version:** 12.0.1
**Target repository:** /Users/botmateusz/workspaces/szallas-apps-master/litro/travelio-creative
**Toolkit repository:** /Users/botmateusz/workspaces/claude/claude-skills
**Toolkit-root source:** config: /Users/botmateusz/.config/plumbrule/config.json (`skills_root`)

## Evidence scope

| Class | Path | Bytes | Measurement command | Read status |
|---|---|---:|---|---|
| transcript | `/Users/botmateusz/.codex/sessions/2026/08/29/rollout-2026-08-29T19-23-16-01a04e8c-0e00-7201-a421-6390f8e81e1b.jsonl` | 8420284 | `wc -c -- /Users/botmateusz/.codex/sessions/2026/08/29/rollout-2026-08-29T19-23-16-01a04e8c-0e00-7201-a421-6390f8e81e1b.jsonl` | bounded searches only |
| transcript | `/Users/botmateusz/.codex/sessions/2026/08/29/rollout-2026-08-29T19-27-55-01a04e90-4e18-7783-b22e-11436c329505.jsonl` | 1951970 | `wc -c -- /Users/botmateusz/.codex/sessions/2026/08/29/rollout-2026-08-29T19-27-55-01a04e90-4e18-7783-b22e-11436c329505.jsonl` | bounded searches only |
| workflow-journal | not supplied | — | — | not supplied; claim narrowed |
| gate-log | not supplied | — | — | not supplied; dispatcher output is retained in the transcript |
| repository state | `/Users/botmateusz/workspaces/szallas-apps-master/litro/travelio-creative` | — | `git status --porcelain=v1` and `git rev-parse HEAD` | read; one untracked verification report, HEAD `975e0cbdfe0f1e33fc9b16fa0d657187ee75ecb0` |

## Lens results

| Lens | Result | Evidence command | Measured output | Interpretation |
|---|---|---|---|---|
| gate duplication | none observed in supplied evidence | `rg --count-matches -- '"command":.*lifecycle_gate_dispatch\.py' /Users/botmateusz/.codex/sessions/2026/08/29/rollout-2026-08-29T19-23-16-01a04e8c-0e00-7201-a421-6390f8e81e1b.jsonl /Users/botmateusz/.codex/sessions/2026/08/29/rollout-2026-08-29T19-27-55-01a04e90-4e18-7783-b22e-11436c329505.jsonl` | parent 9; verifier 7 | Textual command records include prompts and outputs; they do not prove duplicate execution with the same consumer. |
| stale dispatch base | none observed in supplied evidence | `rg --count-matches -- '975e0cbdfe0f1e33fc9b16fa0d657187ee75ecb0&#124;expected_base&#124;started_head' /Users/botmateusz/.codex/sessions/2026/08/29/rollout-2026-08-29T19-23-16-01a04e8c-0e00-7201-a421-6390f8e81e1b.jsonl /Users/botmateusz/.codex/sessions/2026/08/29/rollout-2026-08-29T19-27-55-01a04e90-4e18-7783-b22e-11436c329505.jsonl` | parent 598; verifier 100 | The supplied records contain the expected base and HEAD checks; no measured mismatch was established. |
| repeated research | none observed in supplied evidence | `rg --count-matches -- 'direct_launch_receipt' /Users/botmateusz/.codex/sessions/2026/08/29/rollout-2026-08-29T19-23-16-01a04e8c-0e00-7201-a421-6390f8e81e1b.jsonl /Users/botmateusz/.codex/sessions/2026/08/29/rollout-2026-08-29T19-27-55-01a04e90-4e18-7783-b22e-11436c329505.jsonl` | parent 797; verifier 63 | The count is dominated by required rule text and tool payloads; it does not prove an unchanged question was re-derived without a reachable measurement. |
| serialization | observed, necessary verification | `rg --count-matches -- 'collaboration\.wait_agent&#124;wait timed out&#124;wait completed' /Users/botmateusz/.codex/sessions/2026/08/29/rollout-2026-08-29T19-23-16-01a04e8c-0e00-7201-a421-6390f8e81e1b.jsonl` | 2 | Waiting for the independently launched verifier was required role separation before consuming its result; the supplied evidence does not establish waste. |
| knowledge in prompts instead of skills | none observed in supplied evidence | `rg --count-matches -- 'direct_launch_receipt' /Users/botmateusz/.codex/sessions/2026/08/29/rollout-2026-08-29T19-23-16-01a04e8c-0e00-7201-a421-6390f8e81e1b.jsonl` | parent 797 | The count is textual rule and payload material; the rule was present in the active skill and launch brief, so no missing durable instruction claim is supported. |

## Repetition verdicts

| Repetition | Verdict | Evidence command | Numbers | Why this verdict |
|---|---|---|---:|---|
| Parent waited for the fresh verifier before consuming the verification result | verification | `rg --count-matches -- 'collaboration\\.wait_agent&#124;wait timed out&#124;wait completed' /Users/botmateusz/.codex/sessions/2026/08/29/rollout-2026-08-29T19-23-16-01a04e8c-0e00-7201-a421-6390f8e81e1b.jsonl` | 2 | The actor, checkpoint and consumer differ: the parent needed an independent verifier for protected role separation. |

## Candidate learning entries

| Entry | Subject key | Affected surface | Evidence command | Measured value | Verdict | Candidate change | Observable | Read how | Value now |
|---|---|---|---|---|---|---|---|---|---|
| Entry 1 | pre-admission blocked form versus downgrade rule | `impl-verify/SKILL.md`; `references/runtime-execution.md`; `references/finding_guard.py` | `python3 tools/lifecycle_gate_dispatch.py --root . --path docs/impl-guides/operator-findings-20260827-1646-mobile-read-write-delivery-impl-guide-20260827-1655-verify-report-20260829-1934.md --execute` | exit 1; `reopening a verified card requires an IV` | verification | Define one compatible contract: a pre-admission report with no semantic verdict must not be treated as a downgrade, or the blocked form must explicitly carry a non-closing state that the guard accepts; add a regression test. | The canonical pre-admission report with all cards `blocked` and zero `IV` rows passes the staged dispatcher. | `python3 tools/lifecycle_gate_dispatch.py --root . --path docs/impl-guides/operator-findings-20260827-1646-mobile-read-write-delivery-impl-guide-20260827-1655-verify-report-20260829-1934.md --execute` | exit 1; the report remains uncommitted |
| Entry 2 | code-owned protected launch receipt handoff | `direct_launch_receipt`; fresh verifier admission envelope | `rg --count-matches -- '"direct_launch_receipt":\{' /Users/botmateusz/.codex/sessions/2026/08/29/rollout-2026-08-29T19-23-16-01a04e8c-0e00-7201-a421-6390f8e81e1b.jsonl /Users/botmateusz/.codex/sessions/2026/08/29/rollout-2026-08-29T19-27-55-01a04e90-4e18-7783-b22e-11436c329505.jsonl` | 0 code-owned receipt objects matched | verification | Expose the structured receipt and terminal writer rows in the launch result or a code-owned runtime record consumable by the fresh verifier; never reconstruct it from prose. | A fresh verification report contains a complete `direct-protected-admission-v1` JSON object whose receipt fields equal the launch record. | `rg --count-matches -- '"direct_launch_receipt":\{' /Users/botmateusz/.codex/sessions/2026/08/29/rollout-2026-08-29T19-23-16-01a04e8c-0e00-7201-a421-6390f8e81e1b.jsonl /Users/botmateusz/.codex/sessions/2026/08/29/rollout-2026-08-29T19-27-55-01a04e90-4e18-7783-b22e-11436c329505.jsonl` | 0 |

## Empty lenses

- Gate duplication: no admissible duplication claim; command counts include prompt and tool-payload text.
- Stale dispatch base: no admissible mismatch claim from the bounded records.
- Repeated research: no admissible unchanged question with the same consumer.
- Knowledge in prompts instead of skills: no admissible missing-instruction claim; the active skill contains the rule.
