# Session learnings — DIX re-measurement fan-out cost

**Generated:** 2026-08-31 16:21:20 CEST
**Toolkit version:** 12.0.1
**Target repository:** /Users/botmateusz/workspaces/discinventoryz
**Toolkit repository:** /Users/botmateusz/workspaces/claude/claude-skills
**Toolkit-root source:** config, /Users/botmateusz/.config/plumbrule/config.json

## Evidence scope

| Class | Path | Bytes | Measurement command | Read status |
|---|---|---:|---|---|
| transcript | `~/.claude/projects/-Users-botmateusz-workspaces-discinventoryz/635b87a9-7bfa-4917-a34f-88668c14117b.jsonl` | 2174949 | `wc -c -- <path>` | bounded searches only |
| workflow journal | `.../subagents/workflows/wf_80a020e0-a69/journal.jsonl` | 215975 | `wc -c -- <path>` | bounded searches only |
| workflow journal | `.../subagents/workflows/wf_2b2c3e9a-4bf/journal.jsonl` | 73243 | `wc -c -- <path>` | bounded searches only |
| workflow agent records | `.../wf_80a020e0-a69/agent-*.jsonl` (24 files) | 8684000 | `du -ck <glob>` | bounded searches only |
| workflow agent records | `.../wf_2b2c3e9a-4bf/agent-*.jsonl` (6 files) | 1740000 | `du -ck <glob>` | bounded searches only |
| target repository | `/Users/botmateusz/workspaces/discinventoryz` | n/a | `git log`, `git merge-base`, `git rev-list --count` | bounded Git only |

Both journals and both agent-record sets are this session's own workflow outputs, whose paths the
Workflow tool returned in-conversation. No home directory was swept. The transcript path was
constructed from the session identifier already present in this session's scratchpad path.

## Lens results

| Lens | Result | Evidence command | Measured output | Interpretation |
|---|---|---|---|---|
| gate duplication | observed | `rg -o --no-filename -- '"command":"[^"]{0,700}' wf_80a020e0-a69/agent-*.jsonl &#124; rg -c 'xcodebuild'` | 20 | Twenty executed `xcodebuild` command records across one 15-agent fan-out, every one building the same `DIXApp` scheme at one commit. Two used a private `derivedDataPath`, so no build product was shared. |
| stale dispatch base | observed | `git merge-base --is-ancestor 9bff0c1 cc4711b; git rev-list --count 9bff0c1..cc4711b` | ancestor; 89 | One agent ran `tools/probe_runner.py --root /private/tmp/dix-verify-9bff0c1`, a mutation probe against a checkout 89 commits behind the dispatch base `cc4711b`. Re-measuring whether a finding is true *today* against an 89-commit-old ancestor answers a different question. |
| repeated research | observed | `rg -o --no-filename -- '"command":"[^"]{0,700}' wf_80a020e0-a69/agent-*.jsonl &#124; rg -c 'derivedDataPath'` | 2 | Each agent independently established its own build of the same scheme rather than consuming one. The 13 of 24 agent records carrying a build or test command each re-derived the same buildable state. |
| serialization | observed | live `ps -Ao pid,etime,args` during the run; `uptime` | 2 concurrent xcodebuild at etime 01:08:36 and 00:51:29; load average 886.59 | Independent per-finding measurements were correctly parallel, but each carried an unbounded build, so parallelism multiplied machine load rather than wall-clock throughput. The operator stopped the run. |
| knowledge in prompts instead of skills | observed | `rg -o --no-filename -- '"command":"[^"]{0,700}' <run>/agent-*.jsonl &#124; rg -c 'xcodebuild'` on both runs | run1 20, run2 0 | The no-build rule does not exist in any durable instruction. It was hand-authored into the second dispatch's prompt as an ABSOLUTE PROHIBITION block and took the count to zero. Nothing carries it into the next session. |

## Repetition verdicts

| Repetition | Verdict | Evidence command | Numbers | Why this verdict |
|---|---|---|---:|---|
| Per-agent rebuild of the same `DIXApp` scheme at one commit | duplication | `rg -o --no-filename -- '"command":"[^"]{0,700}' wf_80a020e0-a69/agent-*.jsonl &#124; rg -c 'xcodebuild'` | 20 | Question, state, evidence path and consumer are identical across agents: each needed a buildable binary at `cc4711b`, not an independent challenge to a prior build. No repeat could falsify an earlier one. |
| The mechanical half of re-measurement executed at the judgment model tier | duplication | `rg -o --no-filename -- '"model":"[^"]*"' <both runs>/agent-*.jsonl &#124; sort &#124; uniq -c` | 90 records, one value `claude-opus-5`, 30 of 30 agents | Running a published `Read how` and capturing its exact output is `mechanical evidence gathering`, which `references/runtime-execution.md:23` routes to `economy`/`evidence-only`. Every agent paid the judgment rung for that half; no repeat gained independence from the tier. |
| Detached build launches repeated per agent | duplication | `rg -o --no-filename -- '"command":"[^"]{0,700}' wf_80a020e0-a69/agent-*.jsonl &#124; rg -c 'nohup'` | 10 | Ten `nohup` launches of the same class of build. They were not independent verification of one another; after cancellation they became orphans doing work no consumer would read. |
| Second dispatch re-measuring 15 findings the first never returned | verification | `rg -c '"type":"result"' wf_80a020e0-a69/journal.jsonl` against 15 planned groups | 16 result rows; 20 of 35 findings salvaged | Not duplication: those 15 measurements never completed in run 1, so run 2 repeated no returned result. The 20 that did return were consumed rather than re-run. |

## Candidate learning entries

| Entry | Subject key | Affected surface | Evidence command | Measured value | Verdict | Candidate change | Observable | Read how | Value now |
|---|---|---|---|---|---|---|---|---|---|
| Entry 1 | Re-measurement dispatch bundles mechanical and judgment work into one model tier | `references/runtime-execution.md` task-class routing policy | `rg -o --no-filename -- '"model":"[^"]*"' <both runs>/agent-*.jsonl &#124; sort &#124; uniq -c` | 30 of 30 agents `claude-opus-5` | duplication | State that re-measuring an aged ref is a two-class job and must be dispatched as two stages: run the published `Read how` and capture exact output at `economy`/`evidence-only`, then judge verdict and surface at the outcome-measurement rung. The policy already routes both classes; nothing tells a caller that this job contains both. | Distinct model or effort values across the stages of one re-measurement fan-out | `rg -o --no-filename -- '"model":"[^"]*"' <run>/agent-*.jsonl &#124; sort -u &#124; wc -l` | 1 |
| Entry 2 | A re-measurement fan-out lets every agent build independently | `references/review-lifecycle.md` section `Re-measuring an aged ref` | `rg -o --no-filename -- '"command":"[^"]{0,700}' wf_80a020e0-a69/agent-*.jsonl &#124; rg -c 'xcodebuild'` | 20 executed build records, 2 private derivedDataPath, peak load average 886.59 | duplication | Bound the cost of re-measurement where the procedure is stated: a re-measure runs an observable only when it is cheap, and otherwise records `needs execution` rather than executing it. Where a build is genuinely required, one agent builds once and passes the artifact path to the rest. | Executed build commands per re-measurement fan-out | `rg -o --no-filename -- '"command":"[^"]{0,700}' <run>/agent-*.jsonl &#124; rg -c 'xcodebuild'` | 20 |
| Entry 3 | A finding's own `Read how` is an execution instruction the dispatch inherits unchecked | `references/review-lifecycle.md` `## Expected effects` revert-probe form | `rg -c 'only-testing:DIXAppUITests' wf_80a020e0-a69/agent-*.jsonl` against executed-command subset | 13 mentions, 1 executed, 12 quoted from report prose | duplication | The revert-probe form legitimately reads "revert the fix and confirm the test fails", so a literal re-measure runs a suite per finding. Say in the re-measure procedure that a `Read how` naming a UI suite, a full test run, or a mutation probe is reported as unread rather than obeyed, and name who may authorise running it. | UI-suite invocations executed by a re-measurement fan-out | `rg -o --no-filename -- '"command":"[^"]{0,700}' <run>/agent-*.jsonl &#124; rg -c 'only-testing:DIXAppUITests'` | 1 |
| Entry 4 | Detached background launches survive workflow cancellation | workflow subagent execution guidance | `rg -o --no-filename -- '"command":"[^"]{0,700}' wf_80a020e0-a69/agent-*.jsonl &#124; rg -c 'nohup'` | 10 nohup launches; after cancellation one orphaned `swift-test` at etime 48:01 with ppid 1 was still spawning children, and a `swift-frontend` ran etime 01:46:16 at 39.6 percent CPU | duplication | Tell workflow subagents not to launch build or test work with `nohup` or any detached form. `TaskStop` reaches the agent, not a process it deliberately detached, so cancellation leaves the most expensive work running with no consumer. | Orphaned toolchain processes surviving a workflow stop | `ps -Ao pid,ppid,comm &#124; rg XcodeDefault &#124; awk '$2==1' &#124; wc -l` | 0 after manual sweep, 5 before |

## Empty lenses

- None
