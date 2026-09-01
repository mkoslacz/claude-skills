# Session learnings — plumbrule spec authoring fan-out tier

**Generated:** 2026-08-31 16:37:50 CEST
**Toolkit version:** 12.0.1
**Target repository:** /Users/botmateusz/workspaces/claude/claude-skills
**Toolkit repository:** /Users/botmateusz/workspaces/claude/claude-skills
**Toolkit-root source:** config, /Users/botmateusz/.config/plumbrule/config.json

## Evidence scope

| Class | Path | Bytes | Measurement command | Read status |
|---|---|---:|---|---|
| transcript | `~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/ff88a0b4-edbc-4f74-8f89-2633efaf1f44.jsonl` | 2867469 | `wc -c -- <path>` | bounded searches only |
| workflow journal | `.../subagents/workflows/wf_febffd34-e5e/journal.jsonl` | 360951 | `wc -c -- <path>` | bounded searches only |
| workflow journal | `.../subagents/workflows/wf_9feace18-bd6/journal.jsonl` | 57133 | `wc -c -- <path>` | bounded searches only |
| workflow agent records | `.../wf_febffd34-e5e/agent-*.jsonl` (10 files) | 4845568 | `du -ck <glob>` | bounded searches only |
| workflow agent records | `.../wf_9feace18-bd6/agent-*.jsonl` (5 files) | 1433600 | `du -ck <glob>` | bounded searches only |
| target repository | `/Users/botmateusz/workspaces/claude/claude-skills` | n/a | `git log`, `git status`, bounded `grep` | bounded Git and file reads only |

Both journals and both agent-record sets are this session's own workflow outputs, whose paths the
Workflow tool returned in-conversation. No home directory was swept. The transcript path was
constructed from the session identifier already present in this session's scratchpad path. The
target repository and the toolkit repository are the same checkout in this session; the report is
still written through the separately resolved toolkit root.

## Lens results

| Lens | Result | Evidence command | Measured output | Interpretation |
|---|---|---|---|---|
| gate duplication | observed | bounded `tool_use` parse of the transcript counting `Bash` inputs containing `finding_guard.py check` | 4 real invocations among 145 orchestrator Bash calls; 2 of the 4 ran at the same tree state | Two of the four ran the same subject set at the same tree. The first of that pair was buried inside a compound `git add … && python3 … check` that exceeded the foreground bound and returned no readable exit, so the gate was re-run to obtain one. The other two ran at genuinely different staged states. |
| stale dispatch base | none observed in supplied evidence | `rg -o --no-filename -- '7060814[a-f0-9]*' <wf_9feace18-bd6>/agent-*.jsonl &#124; sort -u` | 2 forms, both the same commit: `7060814` and `7060814bfb87862e8bd28ba33a805e8931527189` | Every base named in the verification fan-out resolves to the one dispatch base. No agent measured against another commit, and no delayed agent re-reported against a superseded HEAD. |
| repeated research | observed | bounded `tool_use` parse of all 15 agent records, grouping identical `Bash` command strings by agent | 593 distinct commands; 3 issued by 2 agents each | Partitioning held: 590 of 593 distinct commands were issued by exactly one agent. The three shared commands are two reference reads and one repository-state read, each by two agents on different partitions. |
| serialization | observed | per-agent first/last record timestamps from every `agent-*.jsonl`, differenced against each run's last agent end | research run 5303 s idle across 10 agents; verification run 4890 s idle across 5 agents | Both runs used a `parallel()` barrier. In the research run the barrier was justified — the critic consumed the full collected digest. In the verification run it was not: the fidelity auditor read only the specification and the operator request and consumed none of the four refuters' output, yet was serialized behind them, and the fastest refuter idled 1737 s after a 259 s run. |
| knowledge in prompts instead of skills | observed | `rg --count-matches -- 'READ ONLY'` and `-- 'change no files'` across all 15 agent records | 14 and 14 | The read-only constraint was hand-authored into 14 of 15 agent prompts. It worked — 0 mutating tool calls across the whole fan-out — but no durable instruction carries it, so the next fan-out re-authors it or omits it. |

## Repetition verdicts

| Repetition | Verdict | Evidence command | Numbers | Why this verdict |
|---|---|---|---:|---|
| Read-only evidence gathering executed at the judgment model rung | duplication | `rg -o --no-filename -- '"model":"[^"]*"' <both runs>/agent-*.jsonl &#124; sort &#124; uniq -c` then a `tool_use` name census over the same records | 1038 model records, one value `claude-opus-5`, 15 of 15 agents; 0 mutating tool calls; 596 `Bash`, 8 `Read`, 15 `StructuredOutput`; leading verbs grep 208, sed 143, cat 32, awk 26, wc 11, ls 7 | Question, state, evidence path and consumer are identical across the fan-out's mechanical half: each agent enumerated repository text and returned it. `references/runtime-execution.md` routes `mechanical evidence gathering` to `economy`/`evidence-only`; every agent paid the judgment rung for that half and no repeat gained independence from the tier. The orchestrator passed no per-agent model, so the rung was inherited rather than chosen. |
| The lossless gate re-run at an unchanged tree after an unreadable first run | duplication | bounded `tool_use` parse of transcript `Bash` inputs containing `finding_guard.py check` | 4 invocations, 2 at the same tree state | Same subject set, same tree, same consumer, and the second run supplied no independent challenge. It existed only because the first was buried in a compound command that exceeded the foreground bound and produced no readable exit code. |
| The context-budget gate measured by the orchestrator and again by an independent refuter | verification | orchestrator ran `python3 -m unittest tests.test_skill_behaviour.ContextCostTests`; a verification agent independently re-ran the same module against the same tree | orchestrator recorded 4 family drifts; the refuter returned `Ran 25 tests` / `FAILED (failures=12)` across 6 methods | Command-identical and state-identical, but the actor was independent and the second reading falsified the first: the orchestrator's recorded claim of four failures was corrected to twelve across six methods, and the correction reached the committed report. A repeat that exposes a wrong number is verification, not waste. |
| Two reference files and one repository-state read issued by two agents each | verification | bounded `tool_use` parse grouping identical `Bash` commands by agent across all 15 agent records | 3 of 593 distinct commands, each by 2 agents | Different agents on different partitions, each able to falsify the other's use of the same source. The rate — 3 of 593 — shows the fan-out was partitioned rather than broadcast. |

## Candidate learning entries

| Entry | Subject key | Affected surface | Evidence command | Measured value | Verdict | Candidate change | Observable | Read how | Value now |
|---|---|---|---|---|---|---|---|---|---|
| Entry 1 | A workflow fan-out inherits one model rung for every agent regardless of task class | `references/runtime-execution.md` Step 1 and Step 2, and the orchestration path that launches a research fan-out | `rg -o --no-filename -- '"model":"[^"]*"' <both runs>/agent-*.jsonl &#124; sort -u &#124; wc -l` | 1 distinct value across 1038 records and 15 agents, with 0 mutating tool calls | duplication | Step 2 already resolves a rung per card for a guide execution wave; state that a non-card fan-out resolves a rung per agent the same way, so a read-only enumeration agent resolves to `economy`/`evidence-only` while a judging agent keeps the measuring rung. The orchestrator passing no per-agent model must be recorded as an inherited resolution, exactly as an inherited effort already is. | Distinct model values across the agents of one read-only fan-out | `rg -o --no-filename -- '"model":"[^"]*"' <run>/agent-*.jsonl &#124; sort -u &#124; wc -l` | 1 |
| Entry 2 | A gate buried in a compound command returns no readable exit and is re-run | `start-impl/SKILL.md` launch brief host-facts bullet and `references/worker-execution-protocol.md` gate steps | bounded `tool_use` parse of transcript `Bash` inputs containing `finding_guard.py check`, comparing tree state between invocations | 4 invocations, 2 at the same tree state, the first of that pair inside `git add … && python3 … check` | duplication | Say that a mandated gate is issued as its own command whose exit code is read, never chained behind `git add` or another command in one invocation: a gate that exceeds the foreground bound inside a compound command yields neither output nor exit and is then re-run at the same state. | Mandated gate invocations sharing a tree state with an earlier invocation in the same session | bounded `tool_use` parse counting gate commands per distinct tree state | 2 of 4 |
| Entry 3 | A barrier serializes a stage that consumes none of the prior stage's output | workflow orchestration guidance for `parallel()` versus `pipeline()` | per-agent first/last record timestamps from every `agent-*.jsonl`, differenced against each run's last agent end | verification run 4890 s barrier idle across 5 agents, fastest agent idle 1737 s after a 259 s run | duplication | Record that a stage whose prompt references no prior-stage result must not sit behind that stage's barrier; the fidelity audit read only the specification and the operator request and could have run concurrently with the refuters. Name the test: if the later prompt does not consume a prior result, it is not a barrier consumer. | Barrier idle seconds for agents whose stage consumes no prior-stage result | per-agent first/last timestamp difference against the run's last agent end | 4890 s across 5 agents |
| Entry 4 | The read-only constraint for an evidence fan-out is hand-authored per prompt | agent launch brief content in `start-impl/SKILL.md` and the orchestration path for review and research fan-outs | `rg --count-matches -- 'READ ONLY'` and `rg --count-matches -- 'change no files'` across all 15 agent records | 14 and 14, against 15 agents and 0 mutating tool calls | duplication | Carry the read-only constraint for evidence-gathering agents in a durable instruction rather than in each prompt, so a fan-out cannot silently omit it. The constraint held here, but its holding depended on the orchestrator retyping it 14 times. | Evidence-gathering fan-outs whose read-only constraint comes from a durable instruction rather than the prompt | `rg --count-matches -- 'READ ONLY' <run>/agent-*.jsonl` against the agent count | 14 of 15 prompts |

## Empty lenses

- stale dispatch base: `rg -o --no-filename -- '7060814[a-f0-9]*' <wf_9feace18-bd6>/agent-*.jsonl | sort -u` returned exactly two spellings of the one dispatch base and no other commit, so no admissible stale-base repetition exists in the supplied evidence.
