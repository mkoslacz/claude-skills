# Session learnings — b7 review blind spots cycle and 16.12.82 release

**Generated:** 2026-12-09 21:01:26 CET
**Toolkit version:** 16.12.82
**Target repository:** /Users/botmateusz/workspaces/claude/claude-skills-b7
**Toolkit repository:** /Users/botmateusz/workspaces/claude/claude-skills
**Toolkit-root source:** config (`/Users/botmateusz/.config/plumbrule/config.json`, `skills_root`)

## Evidence scope

| Class | Path | Bytes | Measurement command | Read status |
|---|---|---:|---|---|
| transcript | `/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b7/45151b80-7de2-4ef1-831a-bc1ff1566935.jsonl` | 6851278 | `wc -c -- <path>` | bounded searches and a streaming per-line Bash tool_use counter only |
| workflow journal | `…/subagents/workflows/wf_6e18d075-404/journal.jsonl` (wave 1) | 19827 | `wc -c -- <path>` | agent meta files read for model |
| workflow journal | `…/subagents/workflows/wf_032efe79-385/journal.jsonl` (wave 2) | 8710 | `wc -c -- <path>` | agent meta files read for model |
| workflow journal | `…/subagents/workflows/wf_979b461c-693/journal.jsonl` (wave 3) | 5540 | `wc -c -- <path>` | agent meta files read for model |
| workflow journal | `…/subagents/workflows/wf_623c9c4e-18d/journal.jsonl` (round 2) | 3658 | `wc -c -- <path>` | agent meta files read for model |
| gate log | `/Users/botmateusz/workspaces/claude/claude-skills-b7/.plumbrule/tmp.noindex/evidence/b7-20261209/close-w1*.out` (4 files) | 4 files | `ls … close-w1*.out &#124; wc -l` | bounded `rg -c` only |
| gate log | `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b7-r2-w1/close-round/handover.md` | bounded | `rg --count-matches 'launch-outcome' <path>` | bounded search only |

## Lens results

| Lens | Result | Evidence command | Measured output | Interpretation |
|---|---|---|---|---|
| gate duplication | observed | `ls .plumbrule/tmp.noindex/evidence/b7-20261209/close-*.out &#124; wc -l` | 8 close-round runs: wave 1 four, wave 2 one, wave 3 two, round 2 one | every rerun followed a repair commit or a corrected integration declaration; the third wave-1 run (`close-w1c.out`) refused at `collect` before any gate ran (`rg -n 'reach-default' close-w1c.out` → 0 lines) |
| stale dispatch base | observed | `python3 count_cmds.py <transcript> 'git reset --keep'` | 4 Bash commands matching | a manual `inner_redispatch --reserve` for Agent 1 committed `f8f42fe3` before `prepare`, which then refused `dispatch already reserved`; the commit was dropped and `prepare` reserved all six agents itself |
| repeated research | observed | `python3 count_cmds.py <transcript> 'b6-w3' 'launch-outcome --help'` | 5 and 4 commands | the `launch-outcome` argument set was re-derived from the B-6 run directory and `--help` because the final close's handover lists no outcome step |
| serialization | none observed in supplied evidence | `ls .plumbrule/tmp.noindex/evidence/b7-20261209/prepare-w*.out &#124; wc -l` | 3 prepares, one per guide wave | waves were ordered by the guide's declared relations; no independent work waited |
| knowledge in prompts instead of skills | observed | `rg --count-matches 'launch-outcome' …/b7-r2-w1/close-round/handover.md` | 0 | the post-close sequence stops at `launch-verify`; the outcome launch, its collections and its target-subset precondition live only in prior sessions and CLAUDE.md prose |
| committed invocation drift | none observed in supplied evidence | no committed artifact path was supplied for this lens | 0 artifacts inspected | no prescription was validated |
| declared test scope | none observed in supplied evidence | `rg --count-matches 'concurrent_test_run' <each workflow journal>` | 0 in all four writer journals | writers ran module-level unittest only; the whole suite ran only inside close-round and the release gate |
| launch rung | observed | `python3 -c 'json.load(meta)' for each agent-*.meta.json` | writers: 4 claude-haiku-5-5 (low), 6 claude-sonnet-5-5 (high); signers: 2 claude-sonnet-5-5 (high); verifiers: 2 opus (high); outcome: 1 opus (high); planners: 2 opus (max, Agent tool) | read-only verifier, outcome and planner agents ran above every mutating writer; effort is read from each generated `launch.workflow.js`, not from the meta file |
| holistic pass | observed | `rg -c 'changed outside guide ownership' close-w1*.out` | 1 file (`close-w1c.out`) | the third wave-1 close was spent only on an omitted `--integration-path` for an earlier repair commit; universally checkable as a count of close-round reruns whose only change is their argument list |

## Repetition verdicts

| Repetition | Verdict | Evidence command | Numbers | Why this verdict |
|---|---|---|---:|---|
| wave-1 close-round reruns after repairs `bd94ad72` and `2edbb3d7` | verification | `ls close-w1*.out &#124; wc -l` | 4 | the integrated tree changed between runs 1, 2 and 3, and each rerun gated a new decision (admit the wave) |
| wave-1 close-round run 4 after run 3's `collect` refusal | duplication | `rg -c 'changed outside guide ownership' close-w1*.out` | 1 | same tree and consumer; only the omitted integration path changed, a refusal an argument check before `retain` would have raised |
| `launch-outcome` command shape re-derived from the B-6 run directory | duplication | `python3 count_cmds.py <transcript> 'b6-w3'` | 5 | the B-6 session already derived the same argument set; no state, consumer or question differed |
| release gate on `5a2ef70d` after round 2's close gate on `f1e10131` | verification | `rg 'Ran ' .plumbrule/tmp.noindex/evidence/b7-release/full.log` | 7053 | the release commit merged `main` and bumped four files, and the release act requires its own gate |

## Candidate learning entries

| Entry | Subject key | Affected surface | Evidence command | Measured value | Verdict | Candidate change | Observable | Read how | Value now |
|---|---|---|---|---|---|---|---|---|---|
| Entry 1 | outcome launch missing from the final close handover | `tools/wave_driver.py` close-round `## Post-close sequence` | `rg --count-matches 'launch-outcome' …/b7-r2-w1/close-round/handover.md` | 0 | duplication | append the commit-verification, `observe`, and `launch-outcome` steps (all close-round `collect.json` plus `launch-verify/collect-final.json`, and the empty-target-subset precondition) to the generated post-close sequence | count of `launch-outcome` lines in a final close's handover | `rg --count-matches 'launch-outcome' <run>/close-round/handover.md` | 0 |
| Entry 2 | integration repair paths not carried across close-round reruns | `tools/wave_driver.py` close-round `collect` | `rg -c 'changed outside guide ownership' close-w1*.out` | 1 | duplication | have close-round derive already-committed repair paths of the current wave or refuse before `retain` with the full list | close-round reruns whose only change is the argument list | `rg -c 'changed outside guide ownership' <evidence>/close-*.out` | 1 |

## Empty lenses

- serialization — `ls .plumbrule/tmp.noindex/evidence/b7-20261209/prepare-w*.out | wc -l` printed 3; no wait on unrelated work was observed.
- committed invocation drift — no committed artifact path was supplied; 0 prescriptions inspected.
- declared test scope — `rg --count-matches 'concurrent_test_run'` printed 0 for each of the four writer journals.
