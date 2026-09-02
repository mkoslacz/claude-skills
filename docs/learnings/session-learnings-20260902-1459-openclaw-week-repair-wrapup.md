# Session learnings — openclaw week-repair wrap-up

**Generated:** 2026-09-02 14:59:43 CEST
**Toolkit version:** 12.0.1
**Target repository:** /Users/botmateusz/.openclaw/workspace
**Toolkit repository:** /Users/botmateusz/workspaces/claude/claude-skills
**Toolkit-root source:** config (/Users/botmateusz/.config/plumbrule/config.json, field `skills_root`)

## Evidence scope

| Class | Path | Bytes | Measurement command | Read status |
|---|---|---:|---|---|
| transcript | `/Users/botmateusz/.claude/projects/-Users-botmateusz--openclaw/878f0640-4b2c-46c5-bd3d-914f50e2befc.jsonl` | 1656456 | `wc -c -- <path>` | bounded searches only |
| workflow-journal | `/Users/botmateusz/.claude/projects/-Users-botmateusz--openclaw/878f0640-4b2c-46c5-bd3d-914f50e2befc/subagents/workflows/wf_e3fdc58c-a7e/journal.jsonl` | 212591 | `wc -c -- <path>` | bounded searches only |
| workflow-agent-transcripts | `<same dir>/agent-*.jsonl` (9 files) | 2936012 | `du -ch <dir>/agent-*.jsonl` | bounded searches only |
| gate-log | `/private/tmp/claude-501/-Users-botmateusz--openclaw/878f0640-4b2c-46c5-bd3d-914f50e2befc/tasks/bqp2c8eh0.output` | 11 lines | `wc -l -- <path>` | tail-only; full pytest output not retained |

## Lens results

| Lens | Result | Evidence command | Measured output | Interpretation |
|---|---|---|---|---|
| gate duplication | observed | `rg --count-matches -- '"command":"[^"]*finding_guard' <transcript>` | 2 in main session; 3 and 16 mentions in two agent transcripts | The guard ran twice in the main session because the first invocation used a non-existent path. Agent re-runs were role-separated challenge, not repeats. |
| stale dispatch base | none observed in the supplied evidence | `git rev-parse HEAD; git rev-parse origin/main` | both `ffe757af378779a08eabed93b499d0bfe4930249` | The handover named `ffe757af` and HEAD matched it at session start; no work was launched against a different base. |
| repeated research | observed | `python3 <root>/references/finding_guard.py open --root .; echo EXIT=$?` re-run under role separation | EXIT=1, 3 ERROR lines; 2 of the 3 stated causes refuted | Re-deriving the handover's diagnosis was not waste: it refuted the single-cause claim and found a case no reader fix can close. |
| serialization | observed | `stat -f '%B %m' <dir>/agent-*.jsonl` | Derive 1788350358-1788350566 (208s); Audit started 1788350566/567; total run 1464s | The three Audit agents had no data dependency on the five Derive agents but waited behind a `parallel()` barrier for 208s, about 14% of wall clock. |
| knowledge in prompts instead of skills | observed | `rg --count-matches -- 'sandbox-exec\|gitignore:154\|load average' <transcript>` | repo-specific traps carried only in the handover prompt text | Four load-bearing repository traps had no durable home; they were re-supplied per session by prompt until this session moved them into the target's `CLAUDE.md`. |
| committed invocation drift | observed | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/finding_guard.py open --root /Users/botmateusz/.openclaw/workspace; echo EXIT=$?` | artifact `session-wrap-up/SKILL.md` Phase 1b; EXIT=1, zero rows emitted | The prescribed Phase 1b command is grammatically current and its paths exist, but in this target it exits 1 and emits no open set, so the phase cannot produce its documented output. Command was executed as the skill's own prescribed step, not as artifact text. |
| declared test scope | none observed in the supplied evidence | `rg --count-matches -- '"command":"[^"]*pytest' <dir>/agent-*.jsonl` | 0 for each of the 9 agents | All nine agents were launched read-only and told not to run the suite; none executed pytest. Prose mentions of `pytest` were quoted DoD text, not invocations. |

## Repetition verdicts

| Repetition | Verdict | Evidence command | Numbers | Why this verdict |
|---|---|---|---:|---|
| `finding_guard.py open` run in the main session, then again by a role-separated audit agent and by the critic | verification | `rg --count-matches -- '"command":"[^"]*finding_guard' <transcript>` | 2 | Independent actors under an explicit refute-this brief; the re-run falsified two of the three stated causes and changed the recorded diagnosis. Different consumer, different conclusion. |
| `finding_guard.py open` invoked twice inside the main session | duplication | `rg -o --max-count 3 -- 'claude/skills/references/finding_guard\.py' <transcript>` | 2 invocations, 1 usable | Same actor, same question, unchanged state. The first used a path that does not exist; nothing was learned from it and the second answered the same question. |
| Live deployment state re-verified at wrap-up after the handover already asserted it | verification | `curl -sk https://127.0.0.1:18789/health` and `bash scripts/boot-restore.sh --verify-only` | health 200; `RESULT: inventory fully up` | Later checkpoint, could falsify a stale assertion, and the governing reference states a recorded assertion is not current evidence. |

## Candidate learning entries

| Entry | Subject key | Affected surface | Evidence command | Measured value | Verdict | Candidate change | Observable | Read how | Value now |
|---|---|---|---|---|---|---|---|---|---|
| Entry 1 | exit code masked by a pipe reports success for a failed command | main-session shell measurement technique | `rg -o --max-count 2 -- 'No such file or directory[^"]{0,40}' <transcript>` | 2 occurrences of the literal `No such file or directory\nEXIT=0` | duplication | Capture `$?` from the command itself, never after a pipe into `head`/`tail`; redirect to a file and echo the status before filtering | a failing probe never prints `EXIT=0` | `rg -c -- 'EXIT=0' <transcript>` against runs whose command failed | 2 false-green readings in one session |
| Entry 2 | independent audit work waits behind a barrier it does not depend on | workflow orchestration in `Workflow` scripts | `stat -f '%B %m' <workflow-dir>/agent-*.jsonl` | Derive 208s; Audit began at the exact second Derive ended; run 1464s | duplication | Start groups with no data dependency without an intervening `parallel()` barrier, per the pipeline-by-default rule in the workflow authoring reference | independent stages start at t0, not after the slowest sibling | compare earliest `%B` across stage groups in the workflow transcript dir | about 208s, roughly 14% of a 1464s run |
| Entry 3 | repository traps live in handover prompts instead of a durable instruction | `/Users/botmateusz/.openclaw/workspace/CLAUDE.md` | `rg --count-matches -- 'sandbox-exec' <transcript>` | 4 traps re-supplied by prompt; now written into `CLAUDE.md` | duplication | Keep target-repository traps in the target's own `CLAUDE.md`, and let a handover cite them rather than restate them | a fresh session finds the trap without a handover prompt | `rg -n -- 'sandbox-exec' /Users/botmateusz/.openclaw/workspace/CLAUDE.md` | 4 traps, previously prompt-only |
| Entry 4 | a lifecycle phase prescribes a command that cannot emit in its target | `session-wrap-up/SKILL.md` Phase 1b | `python3 <root>/references/finding_guard.py open --root /Users/botmateusz/.openclaw/workspace; echo EXIT=$?` | EXIT=1, 3 ERROR lines, zero rows | verification | Give Phase 1b a documented fallback when the guard refuses the whole repository, so the open set is still derivable | Phase 1b yields an open set or a named refusal, never silence | rerun the Phase 1b command and check for a non-empty result or an explicit refusal branch | phase produced no open set this session |

## Empty lenses

- stale dispatch base — `git rev-parse HEAD` and `git rev-parse origin/main` both returned `ffe757af378779a08eabed93b499d0bfe4930249`; no work was launched against another base.
- declared test scope — `rg --count-matches -- '"command":"[^"]*pytest' <dir>/agent-*.jsonl` returned 0 for all 9 agents.
