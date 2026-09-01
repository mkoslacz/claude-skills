# Session learnings — missing launch-rung lens

**Generated:** 2026-08-31 16:56:07 CEST
**Toolkit version:** 12.0.1
**Target repository:** /Users/botmateusz/workspaces/claude/claude-skills
**Toolkit repository:** /Users/botmateusz/workspaces/claude/claude-skills
**Toolkit-root source:** config, /Users/botmateusz/.config/plumbrule/config.json

This is a second observation of the same session, written as its own document because a learning
report is immutable: `session-learnings` forbids overwriting, appending to, or suffixing an existing
report and forbids changing a prior learning document, and directs a further observation to a later
minute stamp. Its subject is not the session's fan-out cost, which
`docs/learnings/session-learnings-20260831-1637-plumbrule-spec-fanout-tier.md` already records, but
the retrospection framework itself: the five lenses have no lens that asks whether agents were
launched at the right rung, which is why that finding had to be filed as a repetition verdict rather
than as a lens result. The five lens rows below carry the same session readings as the 16:37 report,
because the evidence is the same session; only the subject and the candidate entry are new.

## Evidence scope

| Class | Path | Bytes | Measurement command | Read status |
|---|---|---:|---|---|
| transcript | `~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/ff88a0b4-edbc-4f74-8f89-2633efaf1f44.jsonl` | 2867469 | `wc -c -- <path>` | bounded searches only |
| workflow journal | `.../subagents/workflows/wf_febffd34-e5e/journal.jsonl` | 360951 | `wc -c -- <path>` | bounded searches only |
| workflow journal | `.../subagents/workflows/wf_9feace18-bd6/journal.jsonl` | 57133 | `wc -c -- <path>` | bounded searches only |
| workflow agent records | `.../wf_febffd34-e5e/agent-*.jsonl` (10 files) | 4845568 | `du -ck <glob>` | bounded searches only |
| workflow agent records | `.../wf_9feace18-bd6/agent-*.jsonl` (5 files) | 1433600 | `du -ck <glob>` | bounded searches only |
| target repository | `session-learnings/SKILL.md` | 11793 | `wc -c -- <path>`, bounded `grep` | bounded file reads only |
| prior learning report | `docs/learnings/session-learnings-20260831-1637-plumbrule-spec-fanout-tier.md` | 10971 | `wc -c -- <path>`, bounded section slice | bounded section reads only |

The prior learning report is read as evidence about where a finding had to be filed. It is not
modified, superseded, or referenced as a decision; this document changes nothing in it.

## Lens results

| Lens | Result | Evidence command | Measured output | Interpretation |
|---|---|---|---|---|
| gate duplication | observed | bounded `tool_use` parse of the transcript counting `Bash` inputs containing `finding_guard.py check` | 4 real invocations among 145 orchestrator Bash calls; 2 of the 4 at the same tree state | Unchanged from the 16:37 reading. The repeated pair exists because the first was buried in a compound command that exceeded the foreground bound and returned no readable exit. |
| stale dispatch base | none observed in supplied evidence | `rg -o --no-filename -- '7060814[a-f0-9]*' <wf_9feace18-bd6>/agent-*.jsonl &#124; sort -u` | 2 spellings, both the one dispatch base | Unchanged from the 16:37 reading. No agent measured against another commit. |
| repeated research | observed | bounded `tool_use` parse of all 15 agent records, grouping identical `Bash` command strings by agent | 593 distinct commands; 3 issued by 2 agents each | Unchanged from the 16:37 reading. Partitioning held at 590 of 593. |
| serialization | observed | per-agent first/last record timestamps from every `agent-*.jsonl`, differenced against each run's last agent end | research run 5303 s idle across 10 agents; verification run 4890 s idle across 5 agents | Unchanged from the 16:37 reading. The verification barrier held a stage that consumed none of its inputs. |
| knowledge in prompts instead of skills | observed | `rg --count-matches -- 'READ ONLY'` across all 15 agent records, against the lens inventory in `session-learnings/SKILL.md` | 14 of 15 prompts; 5 lenses defined; 0 of them naming a launch rung | This is the lens that comes closest and still does not reach the subject. It measures a rule supplied through a prompt instead of a skill. The launch rung is the inverse case: not a rule that was retyped, but a coordinate nobody stated at all, which no lens is looking for. |

## Repetition verdicts

| Repetition | Verdict | Evidence command | Numbers | Why this verdict |
|---|---|---|---:|---|
| The launch-rung finding filed as a repetition verdict because no lens accepts it | duplication | section slice of the 16:37 report counting rung vocabulary in its lens table versus its verdict table | 0 hits in the lens section, 10 in the verdict section | The framework forced one classification pass to be redone under a different heading: the finding was measured as a lens-shaped observation about how agents were launched, then had to be re-expressed as a repetition between agents to be recordable at all. Same question, same evidence path, same consumer, and the second expression supplied no independent challenge — it only satisfied the template. |

## Candidate learning entries

| Entry | Subject key | Affected surface | Evidence command | Measured value | Verdict | Candidate change | Observable | Read how | Value now |
|---|---|---|---|---|---|---|---|---|---|
| Entry 1 | The retrospection framework has no lens for whether agents were launched at the rung their task class requires | `session-learnings/SKILL.md` section `## The five lenses` and the five pinned lens rows of its report template | `grep -c '^[0-9]\. \*\*' session-learnings/SKILL.md` and a bounded regex over the lens section for rung vocabulary | 5 lenses defined; 0 occurrences of model, rung, tier, economy, effort or cost across the whole lens section | duplication | Add a sixth lens — launch-rung appropriateness — that asks whether each launched agent's resolved model and effort match the task class `references/runtime-execution.md` routes it to, and that names an inherited rung as a resolution rather than a silence. It reads the model and effort actually recorded per agent, classifies the agent's work by whether it mutated anything, and reports a read-only fan-out running above `economy` as an observed result. Add its row to the five pinned template rows so a report cannot omit it. | Lenses defined by the skill, and occurrences of launch-rung vocabulary within them | `grep -c '^[0-9]\. \*\*' session-learnings/SKILL.md` together with a bounded regex count for `model&#124;rung&#124;tier&#124;economy&#124;effort` over the `## The five lenses` section | 5 lenses, 0 rung-vocabulary occurrences |

## Empty lenses

- stale dispatch base: `rg -o --no-filename -- '7060814[a-f0-9]*' <wf_9feace18-bd6>/agent-*.jsonl | sort -u` returned exactly two spellings of the one dispatch base and no other commit, so no admissible stale-base repetition exists in the supplied evidence.
