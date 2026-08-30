# Session learnings — OpenClaw week repair

**Generated:** 2026-08-29 11:03:18 CEST (+0200)
**Toolkit version:** 12.0.1
**Target repository:** /Users/botmateusz/.openclaw/workspace-impl-20260828-week-repair
**Toolkit repository:** /Users/botmateusz/workspaces/claude/claude-skills
**Toolkit-root source:** config `/Users/botmateusz/.config/plumbrule/config.json`, field `skills_root`

## Evidence scope

| Class | Path | Bytes | Measurement command | Read status |
|---|---|---:|---|---|
| repository implementation report | `/Users/botmateusz/.openclaw/workspace-impl-20260828-week-repair/docs/impl-guides/operator-findings-20260828-2140-openclaw-week-repair-impl-guide-20260828-2243-impl-report-20260829-0718.md` | 53792 | `wc -c -- /Users/botmateusz/.openclaw/workspace-impl-20260828-week-repair/docs/impl-guides/operator-findings-20260828-2140-openclaw-week-repair-impl-guide-20260828-2243-impl-report-20260829-0718.md` | readable; bounded `rg` only |
| repository verification report | `/Users/botmateusz/.openclaw/workspace-impl-20260828-week-repair/docs/impl-guides/operator-findings-20260828-2140-openclaw-week-repair-impl-guide-20260828-2243-verify-report-20260829-1043.md` | 24799 | `wc -c -- /Users/botmateusz/.openclaw/workspace-impl-20260828-week-repair/docs/impl-guides/operator-findings-20260828-2140-openclaw-week-repair-impl-guide-20260828-2243-verify-report-20260829-1043.md` | bounded `sed` and `rg` only |
| transcript | not supplied | — | no `--transcript` argument | unavailable |
| workflow-journal | not supplied | — | no `--workflow-journal` argument; bounded target discovery returned `0` | unavailable |
| gate-log | not supplied | — | no `--gate-log` argument; bounded target discovery returned `0` | unavailable |

Claims below are limited to these two committed repository artifacts and bounded Git queries. The shell working directory `/Users/botmateusz/.openclaw` is a supervisor directory, not a Git root; the target is the active implementation worktree carried by the preceding task.

## Lens results

| Lens | Result | Evidence command | Measured output | Interpretation |
|---|---|---|---|---|
| gate duplication | none observed in supplied evidence | `target=/Users/botmateusz/.openclaw/workspace-impl-20260828-week-repair; find "$target" -maxdepth 3 -type f \( -iname '*workflow*journal*' -o -iname '*gate*log*' \) -print &#124; wc -l`; `rg --count-matches --no-heading -e 'finding_guard\.py check' -e 'lifecycle_gate_dispatch\.py' -e 'tests/run-tests\.sh' -e 'architecture-unification-gate\.sh' -e 'mypy' <implementation-report>` | `0` workflow/gate log files; `8` command mentions in the report | The 8 mentions are not an execution ledger. Without a transcript or gate log, repeated gate calls cannot be classified as duplication. |
| stale dispatch base | none observed in supplied evidence | `rg -n --max-count 1 'No base mismatch' <implementation-report>`; `git -C /Users/botmateusz/.openclaw/workspace-impl-20260828-week-repair diff --name-only 1e8d675827f0ea21543c3aae5fa9117747cebfd5 HEAD` | explicit `No base mismatch required recovery`; exactly one post-report path, the verification report | Worker bases were recorded and matched their expected checkpoints. The later verification artifact was blocked by missing `admitted_writer_rows`, which is an admission failure, not a stale base. |
| repeated research | none observed in supplied evidence | no `--transcript` or research journal supplied; bounded target workflow/gate discovery command above | `0` discovered workflow/gate logs | No actor, state boundary or decision-consumer evidence exists to prove repeated repository research. |
| serialization | observed | `rg -n --max-count 1 'Agent 21 temporarily' <implementation-report>`; `rg -n --max-count 1 'Agents 20, 22 and 24 ended without terminal reports' <implementation-report>`; `rg -n --max-count 1 'Coordination was 19 Wave 1 workstreams, 6 Wave 2 launches, 1 IMPL-27 relaunch' <implementation-report>` | `1` out-of-scope ownership incident; `3` agents without terminal reports; coordination `19 / 6 / 1` | The report records overlapping Ask ownership that required reconciliation and missing worker reports that forced orchestrator review after bounded waits. These are the only admissible waste patterns in the supplied evidence. |
| knowledge in prompts instead of skills | none observed in supplied evidence | no transcript, workflow journal or dispatch log supplied; bounded target discovery command above | `0` supplied prompt/workflow evidence files | Prompt payload repetition cannot be established from repository reports alone. |

## Repetition verdicts

| Repetition | Verdict | Evidence command | Numbers | Why this verdict |
|---|---|---|---:|---|
| Temporary out-of-scope ownership of the Ask surface followed by orchestrator reconciliation | duplication | `rg -n --max-count 1 'Agent 21 temporarily' /Users/botmateusz/.openclaw/workspace-impl-20260828-week-repair/docs/impl-guides/operator-findings-20260828-2140-openclaw-week-repair-impl-guide-20260828-2243-impl-report-20260829-0718.md` | 1 incident and 1 reconciliation | The worker touched a surface outside its assigned scope; the same seam was then restored and completed by the orchestrator. No independent consumer or state change justified the overlap. |
| Missing terminal worker reports followed by orchestrator re-review and a no-op relaunch | duplication | `rg -n --max-count 1 'Agents 20, 22 and 24 ended without terminal reports' /Users/botmateusz/.openclaw/workspace-impl-20260828-week-repair/docs/impl-guides/operator-findings-20260828-2140-openclaw-week-repair-impl-guide-20260828-2243-impl-report-20260829-0718.md`; `rg -n --max-count 1 'Coordination was 19 Wave 1 workstreams, 6 Wave 2 launches, 1 IMPL-27 relaunch' /Users/botmateusz/.openclaw/workspace-impl-20260828-week-repair/docs/impl-guides/operator-findings-20260828-2140-openclaw-week-repair-impl-guide-20260828-2243-impl-report-20260829-0718.md` | 3 agents without reports; 1 relaunch with no work; 19 / 6 / 1 coordination counts | The expected worker artifact was absent, so the orchestrator had to inspect preserved changes after waits; the later relaunch added no work. A mandatory terminal receipt would remove this re-review path. |

No other repetition meets the evidence bar. The 8 recorded gate/proof mentions are not classified as waste because the supplied report does not establish the individual invocations, and state-changing checkpoints can make identical checks verification rather than duplication.

## Candidate learning entries

| Entry | Subject key | Affected surface | Evidence command | Measured value | Verdict | Candidate change | Observable | Read how | Value now |
|---|---|---|---|---|---|---|---|---|---|
| Entry 1 | disjoint worker ownership | shared implementation worktree and Ask seam | `rg -n --max-count 1 'Agent 21 temporarily' /Users/botmateusz/.openclaw/workspace-impl-20260828-week-repair/docs/impl-guides/operator-findings-20260828-2140-openclaw-week-repair-impl-guide-20260828-2243-impl-report-20260829-0718.md` | 1 out-of-scope edit incident | duplication | Add a pre-launch ownership overlap check that rejects any worker file outside its exact assigned scope before work starts. | Future wave has zero out-of-scope worker path changes and zero orchestrator restoration events. | `rg --count-matches --no-heading -e 'out-of-scope' -e 'outside its assigned' <new-implementation-report>` | 1 incident in this session; restored before final commit |
| Entry 2 | mandatory worker terminal receipt | multi-agent orchestration and handoff | `rg -n --max-count 1 'Agents 20, 22 and 24 ended without terminal reports' /Users/botmateusz/.openclaw/workspace-impl-20260828-week-repair/docs/impl-guides/operator-findings-20260828-2140-openclaw-week-repair-impl-guide-20260828-2243-impl-report-20260829-0718.md` | 3 agents without terminal reports; coordination was 19 Wave 1, 6 Wave 2, 1 relaunch | duplication | Require a machine-readable terminal receipt on normal completion, bounded shutdown and no-op relaunch, with collector status visible before integration. | Next wave reports zero missing terminal receipts and zero no-op relaunches caused by missing worker evidence. | `rg --count-matches --no-heading -e 'without terminal reports' -e 'relaunch did no work' <new-implementation-report>` | 3 missing reports and 1 no-op relaunch recorded |

## Empty lenses

- **Gate duplication:** no admissible repetition; `0` workflow/gate logs were found in the bounded target search, and the `8` report mentions do not identify executions.
- **Stale dispatch base:** no base mismatch; the implementation report explicitly records no recovery, and the post-report change is one verification-only path.
- **Repeated research:** no admissible repetition; no transcript or research journal was supplied.
- **Knowledge in prompts instead of skills:** no admissible repetition; no transcript, prompt log or dispatch journal was supplied.
