# Session learnings — travelio gate and report chain

**Generated:** 2026-08-29 15:02:50 +0200
**Toolkit version:** 12.0.1
**Target repository:** /Users/botmateusz/workspaces/szallas-apps-master/litro/travelio-creative
**Toolkit repository:** /Users/botmateusz/workspaces/claude/claude-skills
**Toolkit-root source:** config: /Users/botmateusz/.config/plumbrule/config.json (`skills_root`)

## Evidence scope

| Class | Path | Bytes | Measurement command | Read status |
|---|---|---:|---|---|
| transcript | `/Users/botmateusz/.codex/sessions/2026/08/29/rollout-2026-08-29T14-24-00-01a04d7a-1207-7170-9b2a-51b3d8305992.jsonl` | 6038705 | `wc -c -- /Users/botmateusz/.codex/sessions/2026/08/29/rollout-2026-08-29T14-24-00-01a04d7a-1207-7170-9b2a-51b3d8305992.jsonl` | bounded searches only |
| transcript | `/Users/botmateusz/.codex/sessions/2026/08/29/rollout-2026-08-29T14-26-00-01a04d7b-e37f-7471-942c-ead8647c0e2d.jsonl` | 1896104 | `wc -c -- /Users/botmateusz/.codex/sessions/2026/08/29/rollout-2026-08-29T14-26-00-01a04d7b-e37f-7471-942c-ead8647c0e2d.jsonl` | bounded searches only |
| workflow-journal | not supplied | — | — | not supplied; claim narrowed |
| gate-log | not supplied | — | — | not supplied; claim narrowed |
| repository state | `/Users/botmateusz/workspaces/szallas-apps-master/litro/travelio-creative` | — | `if test -e tools/lifecycle_gate_dispatch.py; then ...; fi; if test -e references/finding_guard.py; then ...; fi` | read |
| implementation-report inventory | `docs/impl-guides/` | 2 matching paths | `rg --files docs/impl-guides &#124; rg 'operator-findings-20260827-1646-mobile-read-write-delivery-impl-guide-20260827-1655-(impl-report&#124;verify-report)' &#124; sort` | read |

## Lens results

| Lens | Result | Evidence command | Measured output | Interpretation |
|---|---|---|---|---|
| gate duplication | none observed in supplied evidence | `rg --count-matches -- 'lifecycle_gate_dispatch&#124;finding_guard.py&#124;direct_launch_receipt' {parent} {verifier}` | parent 1134; verifier 275 textual matches | The counts include procedure text and tool payloads, so they do not prove duplicate gate execution. The prior learning placed missing gate files under this lens; that was coverage of a different failure mode, not evidence of duplication. |
| stale dispatch base | none observed in supplied evidence | `rg --count-matches -- 'git rev-parse HEAD&#124;git status --porcelain&#124;git status --short' {parent}` | 269 textual matches | The bounded count shows repository-state checks but does not establish that work was launched from or compared with a stale dispatch base. |
| repeated research | none observed in supplied evidence | `rg --count-matches -- 'begin_implementation_attempt&#124;start-impl&#124;implementation report' {parent}` | 937 textual matches | The count includes the orchestration instructions and payloads; it does not isolate the same repository fact being re-derived without a reachable prior measurement. |
| serialization | observed, necessary verification | `rg --count-matches -- 'multi_agent_v1__wait_agent' {parent}` | 43 textual matches | Waiting for an independently launched verification actor was required before consuming its report; the supplied evidence does not establish wasteful serialization. |
| knowledge in prompts instead of skills | observed as a coverage gap, not an admissible repetition | `rg --count-matches -- 'Follow the skill instructions&#124;direct_launch_receipt' {verifier}` | 96 textual matches | The verifier repeatedly carried the receipt rule in launch/procedure context, while the repository gate availability boundary was not a named lens. This supports developing a lens, but not claiming repeated waste. |

## Repetition verdicts

| Repetition | Verdict | Evidence command | Numbers | Why this verdict |
|---|---|---|---:|---|
| Parent waited for the independently launched verifier before consuming its report | verification | `rg --count-matches -- 'multi_agent_v1__wait_agent' {parent}` | 43 | The actor, checkpoint, and consumer differed: the parent needed the fresh verifier's report as an independent measurement. |

## Candidate learning entries

| Entry | Subject key | Affected surface | Evidence command | Measured value | Verdict | Candidate change | Observable | Read how | Value now |
|---|---|---|---|---|---|---|---|---|---|
| Entry 1 | staged gate availability and execution boundary | target `tools/lifecycle_gate_dispatch.py`, target `references/finding_guard.py`, staged-role gate | `if test -e tools/lifecycle_gate_dispatch.py; then ...; else ...; fi; if test -e references/finding_guard.py; then ...; else ...; fi;` | target_tools_gate=absent; target_repo_guard=absent | verification | Add a dedicated session-learnings lens that checks gate availability and resolver ownership separately from gate duplication: target paths, toolkit paths, staged state, and the actual executable boundary must be measured together. | A staged-role verification records a runnable executor and guard from an explicitly documented, repository-compatible location, or reports a precise availability block before semantic work. | `test -x tools/lifecycle_gate_dispatch.py && test -f references/finding_guard.py; echo $?` | `1` — both target paths are absent; toolkit counterparts were present. |
| Entry 2 | protected verifier launch receipt handoff | `direct_launch_receipt`, fresh verifier admission envelope | `rg --count-matches -- 'Follow the skill instructions&#124;direct_launch_receipt' {verifier}` | 96 textual matches; the committed verification report records the missing admission coordinate | verification | Keep direct launch receipt creation and consumption as a separately measurable pre-admission contract, with the receipt sealed into the verifier's admission record. | A fresh verification report contains a complete direct protected-admission object whose receipt fields match the code-owned launch record. | `rg -n --max-count 1 -- 'direct-protected-admission-v1' docs/impl-guides/*-verify-report-*.md` | no matching sealed admission in the blocked report. |
| Entry 3 | implementation-report chain inventory | `docs/impl-guides/` and the named mobile read-write guide chain | `rg --files docs/impl-guides &#124; rg 'operator-findings-20260827-1646-mobile-read-write-delivery-impl-guide-20260827-1655-(impl-report&#124;verify-report)' &#124; sort` | exactly 2 matching paths: one 2026-08-27 implementation report and one 2026-08-29 blocked verification report | verification | Before a repair verification, inventory the exact guide, newest implementation report, and newest verification head; if the repair report is absent, record the absence instead of treating the prior implementation report as the new attempt. | The repair produces a distinct newer implementation-report path that names the exact guide and prior verification-chain head. | `git log --format='%h %ad %s' --date=iso -- docs/impl-guides/operator-findings-20260827-1646-mobile-read-write-delivery-impl-guide-20260827-1655-\* &#124; head -8` | `266925c` blocked verification is newer than `1e8c135` implementation report; no newer repair implementation report existed at measurement time. |

## Empty lenses

- Gate duplication: no admissible duplication claim; textual counts include instructions and payloads.
- Stale dispatch base: no admissible mismatch claim from the bounded evidence.
- Repeated research: no admissible repeated unchanged question with a proven same consumer.
- Knowledge in prompts instead of skills: no admissible repetition claim; the observed result is a coverage gap for the new availability lens.
