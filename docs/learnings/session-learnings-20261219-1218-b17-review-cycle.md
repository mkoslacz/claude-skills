# Session learnings — B-17 review cycle

**Generated:** 2026-12-19 12:18:19 CET
**Toolkit version:** 16.12.95
**Target repository:** /Users/botmateusz/workspaces/claude/claude-skills-b17
**Toolkit repository:** /Users/botmateusz/workspaces/claude/claude-skills-b17
**Toolkit-root source:** argument (`--skills-root /Users/botmateusz/workspaces/claude/claude-skills-b17`); the config value `/Users/botmateusz/.config/plumbrule/config.json` `skills_root` names the primary checkout on `main`, which this session's operator boundary kept unchanged

## Evidence scope

| Class | Path | Bytes | Measurement command | Read status |
|---|---|---:|---|---|
| transcript | `/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945.jsonl` | 5643567 | `wc -c -- '/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945.jsonl'` | bounded searches only |
| workflow journal | `/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945/subagents/workflows/wf_1709fe23-da8/journal.jsonl` | 813 | `wc -c -- '/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945/subagents/workflows/wf_1709fe23-da8/journal.jsonl'` | bounded searches only |
| workflow journal | `/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945/subagents/workflows/wf_2e8726ac-f54/journal.jsonl` | 836 | `wc -c -- '/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945/subagents/workflows/wf_2e8726ac-f54/journal.jsonl'` | bounded searches only |
| workflow journal | `/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945/subagents/workflows/wf_c7abf248-ef6/journal.jsonl` | 3990 | `wc -c -- '/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945/subagents/workflows/wf_c7abf248-ef6/journal.jsonl'` | bounded searches only |
| workflow journal | `/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945/subagents/workflows/wf_cecf941e-0b5/journal.jsonl` | 893 | `wc -c -- '/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945/subagents/workflows/wf_cecf941e-0b5/journal.jsonl'` | bounded searches only |
| workflow journal | `/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945/subagents/workflows/wf_f75b4c88-a26/journal.jsonl` | 2539 | `wc -c -- '/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945/subagents/workflows/wf_f75b4c88-a26/journal.jsonl'` | bounded searches only |
| gate log | `/private/tmp/claude-501/s/958238884689/scratchpad/gate/full-r1.log` | 25773 | `wc -c -- '/private/tmp/claude-501/s/958238884689/scratchpad/gate/full-r1.log'` | bounded searches only |
| gate log | `/private/tmp/claude-501/s/958238884689/scratchpad/gate/full-r1-verify.log` | 25773 | `wc -c -- '/private/tmp/claude-501/s/958238884689/scratchpad/gate/full-r1-verify.log'` | bounded searches only |
| gate log | `/private/tmp/claude-501/s/958238884689/scratchpad/gate/full-r1-v2.log` | 25773 | `wc -c -- '/private/tmp/claude-501/s/958238884689/scratchpad/gate/full-r1-v2.log'` | bounded searches only |
| gate log | `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b17-r2/close-round/full-gate.log` | 18439 | `wc -c -- '/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b17-r2/close-round/full-gate.log'` | bounded searches only |

## Lens results

| Lens | Result | Evidence command | Measured output | Interpretation |
|---|---|---|---|---|
| gate duplication | observed | `rg -n --max-count 1 -- '^Ran [0-9]+ tests' <each gate log>` | 4 host full runs: 486.2 s at `8204346`, 457.6 s at `92f64cbd`, 461.6 s at `39fc89fa`, 515.4 s at `4f8c8a7b`; 7482 tests each | three round 1 host runs covered byte-identical code; HEAD moved only by lifecycle commits, and the same-HEAD rule required each; see verdicts |
| stale dispatch base | none observed in supplied evidence | `rg --count-matches -- 'HEAD differs&#124;stale against' '/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945.jsonl'` | 2 matches, both quoted toolkit prose, no dispatch refusal | every writer and verifier confirmed its expected base before work |
| repeated research | observed | `rg -l -- 'report signer' '/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945/subagents'/*.meta.json '/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945/subagents/workflows'/*/*.meta.json` | 4 signer launches for 2 implementation reports | round 1 needed 3 signers because the report bytes changed twice after signing; each re-ran the same 3 readings over unchanged code |
| serialization | none observed in supplied evidence | `rg --count-matches -- 'isolation' '/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945/subagents'/agent-aff951aaa3244d763.meta.json` | round 1 writers ran in parallel isolated worktrees; verifiers ran alone by design | no independent work waited on unrelated work |
| knowledge in prompts instead of skills | observed | `rg --count-matches -- 'capture --unadmitted' '/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945.jsonl'` | 45 matches | the rule that a Claude-orchestrated round's writers must launch through `wave_driver.py prepare` was learned only when the first verifier stopped before admission (`rg --count-matches -- 'pre-admission-blocked' '/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945.jsonl'` = 44) |
| committed invocation drift | none observed in supplied evidence | no committed artifact path was supplied for inspection | 0 artifacts inspected | the lens ran on no prescription |
| declared test scope | none observed in supplied evidence | `rg --count-matches -- '"command":"[^"]*concurrent_test_run' <each writer transcript>` | 0 whole-suite commands for writer agents aff951aaa3244d763, a1a665b34b132c06a, aacbb56d94352b694; targeted unittest commands 19, 3, 2 | writers stayed inside the declared targeted scope |
| launch rung | observed | `rg -o -- '"effort":"[a-z]+"' <each agent transcript>` | planner 1, writer 1, writer 2: `claude-opus-5-5` `high` inherited (no effort parameter; resolved from the session's model catalog state `claude-opus-5-5` effort `high`); planner 2 `claude-opus-5-5` `xhigh`; 4 signers `claude-sonnet-5-5` `high`; 3 verifiers and 1 outcome owner `claude-opus-5-5` `high`; round 2 writer `claude-haiku-5-5` `medium` (mutating) | read-only verifiers and outcome owner ran above the mutating round 2 writer, as the routing table prescribes; planner 1 ran below the planning rung `xhigh` by inheritance |
| holistic pass | observed | `rg --count-matches -- 'dispatcher refused' '/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945.jsonl'` | 12 matches | hand-assembled lifecycle publication needed repeated staged-gate refusals before each commit; a per-artifact publication-retry count is checkable for any session |

## Repetition verdicts

| Repetition | Verdict | Evidence command | Numbers | Why this verdict |
|---|---|---|---:|---|
| host full gate at `92f64cbd` and `39fc89fa` after the run at `8204346` | verification | `rg -n --max-count 1 -- '^Ran [0-9]+ tests' '/private/tmp/claude-501/s/958238884689/scratchpad/gate/full-r1-verify.log'` | 7482 | the gate reads lifecycle documents, HEAD moved by lifecycle commits, and the same-HEAD rule bound each run to a new verifier dispatch |
| round 1 verifier re-ran the published block at `39fc89fa` beside the bound host run | verification | `rg -n --max-count 1 -- '^Ran [0-9]+ tests' '/private/tmp/claude-501/s/958238884689/scratchpad/gate/full-r1-v2.log'` | 7482 | independent actor under role separation; its own run could falsify the host record |
| three signers re-ran the same three readings on round 1 | duplication | `rg -l -- 'report signer' '/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945/subagents'/*.meta.json` | 3 | code, question and readings unchanged; only report bytes changed, which the signer could have read once after the full staged gate ran on the final draft |

## Candidate learning entries

| Entry | Subject key | Affected surface | Evidence command | Measured value | Verdict | Candidate change | Observable | Read how | Value now |
|---|---|---|---|---|---|---|---|---|---|
| Entry 1 | writers launched outside wave_driver lose their captures | `review-cycle/SKILL.md`, `start-impl/SKILL.md` | `rg --count-matches -- 'capture --unadmitted' '/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945.jsonl'` | 45 | duplication | state in the Claude-orchestrated route that writers launch only through `wave_driver.py prepare` and its Workflow script | `capture --unadmitted` acts per cycle | `rg --count-matches -- 'capture --unadmitted' <session transcript>` | 45 matches, 1 committed act |
| Entry 2 | sign an implementation report once on final bytes | `implementation-report authorship route` | `rg -l -- 'report signer' '/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945/subagents'/*.meta.json` | 3 | duplication | run the staged dispatcher without commit on the unsigned draft and fix every non-signer refusal before the first signer launch | signer launches per implementation report | `rg -l -- 'report signer' <subagent meta files>` | 3 for one report |
| Entry 3 | propose lens: publication retries | `session-learnings lens list` | `rg --count-matches -- 'dispatcher refused' '/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945.jsonl'` | 12 | duplication | propose lens: publication retries | staged-gate refusals before each lifecycle commit | `rg --count-matches -- 'dispatcher refused' <session transcript>` | 12 |

## Empty lenses

- stale dispatch base: `rg --count-matches -- 'HEAD differs&#124;stale against' '/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b17/bcb9ab69-b6da-47fe-b76e-d4214016f945.jsonl'` returned 2 matches, both quoted prose.
- serialization: no independent work waited on unrelated work in the supplied evidence.
- committed invocation drift: no committed artifact path was supplied.
- declared test scope: 0 whole-suite commands across the three writer transcripts.

