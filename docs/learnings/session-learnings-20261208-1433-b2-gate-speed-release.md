# Session learnings — Package B-2 review cycle and 16.12.78 release

**Generated:** 2026-12-08 14:33:19 CET
**Toolkit version:** 16.12.78
**Target repository:** /Users/botmateusz/workspaces/claude/claude-skills-b2
**Toolkit repository:** /Users/botmateusz/workspaces/claude/claude-skills-b2
**Toolkit-root source:** argument (the worktree holding this cycle's branch; `~/.config/plumbrule/config.json` `skills_root` names the primary checkout `/Users/botmateusz/workspaces/claude/claude-skills`, the same repository, fast-forwarded to the same commit `36addf8a`)

## Evidence scope

| Class | Path | Bytes | Measurement command | Read status |
|---|---|---:|---|---|
| transcript | `/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b2/2447a472-b9f3-47de-bcb8-dc975560e008.jsonl` | 5733902 | `wc -c -- <path>` | bounded searches only |
| workflow journal | `…/subagents/workflows/wf_b2c77ec1-443/journal.jsonl` (four writers) | 21945 | `wc -c -- <path>` | per-agent meta and bounded searches |
| workflow journal | `…/subagents/workflows/wf_12b002da-65d/journal.jsonl` (report signer) | 2897 | `wc -c -- <path>` | per-agent meta only |
| workflow journal | `…/subagents/workflows/wf_baf0f5f6-30b/journal.jsonl` (verifier), `wf_b5fb3298-6f8` (outcome) | 864, 820 | `wc -c -- <each journal>` | per-agent meta and bounded searches |
| gate log | `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b2-w1/close-round/full-gate.log` | 17896 | `wc -c -- <path>` | summary lines only |
| gate log | `/private/tmp/claude-501/s/916840762276/scratchpad/release-gate.log` | 25915 | `wc -c -- <path>` | summary lines only |
| timing record | `/Users/botmateusz/.local/state/plumbrule/gate-timings.jsonl` | 25456420 | `wc -c -- <path>` | streamed, filtered to 2026-12-08 full-depth records |
| repository | `/Users/botmateusz/workspaces/claude/claude-skills-b2` at `3d45ea3c..36addf8a` | n/a | `git log --oneline 3d45ea3c..36addf8a` | bounded Git reads |

## Lens results

| Lens | Result | Evidence command | Measured output | Interpretation |
|---|---|---|---|---|
| gate duplication | observed, no duplication | `rg --no-filename '"timestamp": "2026-12-08T1[1-4]' gate-timings.jsonl` grouped by commit for `depth == full` | full runs at `ebf8d758` (189 modules, 1 failed), `3a216f68` (189, 0 failed), `36addf8a` (189, 0 failed); `load_before` 21.0, 21.0, 20.7 | three whole-tree runs over three different trees: an integration repair separates the first two, a merge of `main` plus the release commit separates the last two; contention was equal, so the elapsed times (653.1 s, 656.2 s, 629.8 s) are comparable |
| stale dispatch base | none observed in supplied evidence | `rg --count-matches -- 'HEAD precondition failed&#124;expected_base mismatch&#124;STALE_BASE' <writer, signer, verifier and outcome agent records>` | 0 in every agent record; the 27 transcript hits are this session's own search commands | every launched agent confirmed its expected base |
| repeated research | observed | `rg --count-matches -- '874bd6fc-e79f-43fd-a025-7081c350ae51' <transcript>` | 114 | the orchestrator re-derived the reserve, prepare, Workflow, close-round, report-kit, signer, launch-verify, launch-outcome and resume sequence by mining the previous cycle's transcript rather than from one active instruction |
| serialization | none observed in supplied evidence | `ls …/waves/b2-w1/close-round-1-run-*.json &#124; wc -l` | 3 close-round runs, each after the previous refusal or failure | the four writers ran in one parallel wave; the three close runs were ordered by their own refusals, not by unrelated work |
| knowledge in prompts instead of skills | observed | `rg --count-matches -- 'Workflow script file not found' <transcript>` | 4 | `launch-verify` and `launch-outcome` write `dispatch-calls.json` but no Workflow script; the orchestrator hand-wrote `verify.workflow.js` and `outcome.workflow.js` from it, as the previous cycle did |
| committed invocation drift | none observed in supplied evidence | `git show 4b45a903:<guide> &#124; grep '^- Next:'`; `git show 6710d68d:<impl report>` Handoff `Next` | guide `/start-impl <guide>` (1 path, exists); report `/impl-verify <guide> <report>` (2 paths, both exist) | both prescriptions current: arity and every path match the owning skills' grammar; neither was executed from the artifact text |
| declared test scope | none observed in supplied evidence | `rg --count-matches -- '"command":"[^"]*tools/concurrent_test_run\.py' <each agent record>` | writers: Agent 1 2 (both `sed -n` reads of the runner's source), Agents 2 to 4 0; signer 0; verifier 2 (both its report heredoc citing the reused run); outcome 0 | no agent executed the whole suite; the verifier reused the integration run through gate-reuse v3 |
| launch rung | observed | `rg -o --no-filename '"model":"claude-[a-z0-9-]+"' <agent meta>` plus the launch scripts' `effort` fields | Agent 1 opus high (mutating), Agents 2 and 3 sonnet high (mutating), Agent 4 haiku low (mutating), signer sonnet high (read-only for tracked files), verifier opus high (read-only), outcome opus high (read-only) | the two read-only judgment owners ran above three of the four mutating writers, as the independent-judgment floor requires; no rung was inherited |
| holistic pass | observed | `rg --count-matches -- 'admitted tree changed paths differ from terminal writer union' <transcript>` | 4 | the first `close-round --final` refused at readiness although the three context re-record paths and their reasons were passed; the same refusal hit the previous cycle's first close |

## Repetition verdicts

| Repetition | Verdict | Evidence command | Numbers | Why this verdict |
|---|---|---|---:|---|
| whole-tree run at `3a216f68` after the run at `ebf8d758` | verification | `rg --no-filename '"timestamp": "2026-12-08T1[1-4]' gate-timings.jsonl` | 1 failed, then 0 failed | the integration repair `3a216f68` changed the tree, and the rerun gated the implementation report |
| release-gate run at `36addf8a` after the gate of record at `3a216f68` | verification | `rg -n '^Ran ' release-gate.log` | 6869 tests, 0 failed | a merge of `main` and the release commit changed the tree, and the run gated the push and tag |
| first `close-round --final` refused at readiness, then rerun with identical flags | duplication | `ls …/waves/b2-w1/close-round-1-run-*.json &#124; wc -l` | 3 | run 2 passed readiness with the same integration paths and reasons; the only difference was that run 1 had itself created the re-record commits, so run 1's readiness refusal decided nothing new |

## Candidate learning entries

| Entry | Subject key | Affected surface | Evidence command | Measured value | Verdict | Candidate change | Observable | Read how | Value now |
|---|---|---|---|---|---|---|---|---|---|
| Entry 1 | close-round readiness refuses its own context re-record commits | `tools/wave_driver.py close-round` | `rg --count-matches -- 'admitted tree changed paths differ from terminal writer union' <transcript>` | 4 | duplication | let the readiness step admit the re-record commits the same close-round run just made for paths passed as `--integration-path` with reasons | close-round runs owed before readiness passes in a round whose writers move mandatory-path bytes | `ls <run>/close-round-1-run-*.json &#124; wc -l` | 3 runs in this round, 4 in the previous cycle's first round |
| Entry 2 | verifier and outcome launches emit no Workflow script | `tools/wave_driver.py launch-verify`, `launch-outcome` | `rg --count-matches -- 'Workflow script file not found' <transcript>` | 4 | duplication | render `verify.workflow.js` and `outcome.workflow.js` beside `dispatch-calls.json`, carrying the exact `agent()` arguments | Workflow scripts present after each launch | `ls <run>/launch-verify/verify.workflow.js <run>/launch-outcome/outcome.workflow.js` | absent; hand-written in this and the previous cycle |
| Entry 3 | gate elapsed time bounded by total work, not by the longest module | `tools/concurrent_test_run.py`, `~/.local/state/plumbrule/gate-timings.jsonl` | `rg --no-filename '"commit": "3a216f68' gate-timings.jsonl` summed per commit | 11808 module-seconds / 18 jobs = 656, runner elapsed 656.2 s; longest module 302 s | verification | propose lens: throughput bound — compare a full run's elapsed time with its total module-seconds divided by `jobs` before planning another long-pole split | ratio of runner elapsed to module-seconds / jobs | `python3 -c "import json,sys;r=[json.loads(l) for l in open(sys.argv[1]) if sys.argv[2] in l];print(sum(x['seconds'] for x in r)/r[0]['jobs'],max(x['seconds'] for x in r))" ~/.local/state/plumbrule/gate-timings.jsonl 3a216f68` | 656.0 and 302.3 at `3a216f68` |

## Empty lenses

- stale dispatch base: `rg --count-matches -- 'HEAD precondition failed&#124;expected_base mismatch&#124;STALE_BASE'` printed 0 for every agent record.
- serialization: no independent work waited on unrelated work; the three close runs were ordered by their own outcomes.
- committed invocation drift: both inspected Handoff `Next` prescriptions are current.
- declared test scope: no agent executed the whole suite.
