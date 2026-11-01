# Session learnings — litro website loyalty review cycle

**Generated:** 2026-10-31 20:12:17 CET
**Toolkit version:** 16.10.0
**Target repository:** /Users/botmateusz/workspaces/szallas-apps-master/worktrees/litoralul-mobile-review/website-loyalty
**Toolkit repository:** /Users/botmateusz/workspaces/claude/claude-skills
**Toolkit-root source:** config (`/Users/botmateusz/.config/plumbrule/config.json`, field `skills_root`)

## Evidence scope

| Class | Path | Bytes | Measurement command | Read status |
|---|---|---:|---|---|
| transcript | `/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-szallas-apps-master-worktrees-litoralul-mobile-review-website-loyalty/39d105ba-889d-404c-a1da-771010cbede5.jsonl` | 10009145 | `wc -c -- <path>` | bounded rg searches and line-streamed tool_use extraction only |
| workflow journal | `/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-szallas-apps-master-worktrees-litoralul-mobile-review-website-loyalty/39d105ba-889d-404c-a1da-771010cbede5/workflows/*.json` (13 files) | 441825 | `wc -c -- <dir>/*.json` | bounded rg -o extraction of model and effort tokens |
| gate log | `/Users/botmateusz/workspaces/szallas-apps-master/worktrees/litoralul-mobile-review/outputs/cycle-runs/loyalty-{w2-20261030-220339,a2w2r1-20261031-023231,a3w2-20261031-041506}/close-round/target-gate.log` | 8961 | `wc -c -- <three paths>` | byte count only |
| writer events | `/Users/botmateusz/workspaces/szallas-apps-master/worktrees/litoralul-mobile-review/outputs/cycle-runs/loyalty-*/codex-B.events.jsonl` (4 files) | 1834049 | `wc -c < <file>` per file | line-streamed command_execution items only |
| dispatch decisions | `/private/tmp/claude-501/-Users-botmateusz-workspaces-szallas-apps-master-worktrees-litoralul-mobile-review-website-loyalty/39d105ba-889d-404c-a1da-771010cbede5/scratchpad/decisions-*.json` (4 files) | 21363 | `wc -c < <file>` per file | rg --count-matches only |
| repository | target repository at `f3a9e7b68085796284d7b318578fbac16c499ffa` | n/a | `git show <commit>:<path>` | committed artifacts at named commits |

## Lens results

| Lens | Result | Evidence command | Measured output | Interpretation |
|---|---|---|---|---|
| gate duplication | none observed in supplied evidence | line-streamed transcript extraction of Bash tool_use commands matching `run-php83-dir ... run.php`, with result lines matched for `N passed, M failed` | 13 orchestrator offline-suite runs; passed counts 29, 44, 55, 56, 56, 55 (1 failed), 64, 66, 66 across the cycle; persisted timing log `~/.local/state/plumbrule/gate-timings.jsonl` holds 0 records for this target (`rg --count-matches 'shared-customer-directory'` printed nothing) | every run is separated by a changed case count or a commit, except two untimestamped 56-pass runs whose state boundary the evidence cannot establish, so no admissible duplication; no timing record exists, so durations are unmeasured |
| stale dispatch base | none observed in supplied evidence | `rg -o -m5 '.{60}(HEAD mismatch&#124;base mismatch&#124;stale base).{40}' -- <transcript>` | 7 raw matches; every sampled match is this retrospective's own search command text | no dispatch was reported against a base other than the one named |
| repeated research | observed | line-streamed extraction of `round_close resume` tool calls with result lines | 12 resume calls; the identical block `resume/outcome: omitted EFF or missing entering-ref accounting` returned at 2026-10-31T05:20Z and again at 07:49Z; 3 search commands at 07:48Z for the earlier resume invocation returned nothing usable | the accounting-JSON requirement learned at 05:20 lived only in a scratchpad file and the compacted context, so it was re-derived after compaction; later blocks (digest mismatch, open-set reconciliation) followed real state changes |
| serialization | none observed in supplied evidence | line-streamed extraction of `wave_driver ... prepare` calls | 13 prepare calls; one Codex writer per dispatch; wave 2 depended on wave 1 bytes per the guide | no independent work is shown waiting on unrelated work |
| knowledge in prompts instead of skills | observed | `rg --count-matches -i 'PHP 7\.2&#124;7\.2 syntax' -- <scratchpad>/decisions-*.json` | 4, 2, 1, 3 matches across the four dispatch decision payloads | the PHP 7.2 syntax rule was restated in every writer dispatch although the target's CLAUDE.md already carries it as a durable rule |
| committed invocation drift | none observed in supplied evidence | `git show de79b9d02610aed09c7b67ea460a5fd7614853b8:docs/audits/outcome-review-operator-findings-20261030-2120-customer-directory-loyalty-20261031-0559.md` then `rg -n '^- Next:'` | artifact exists at that commit; Next is `/impl-guide docs/audits/outcome-review-operator-findings-20261030-2120-customer-directory-loyalty-20261031-0559.md`; arity 1, expected 1 to 2 (path plus optional severity filter); path exists in the target; no flags expected or present; verify report `a896d2950ae5c6cae35b37526a48c2de5bc64498` Next is `none` | current; commands were not executed; the outcome Next was later superseded by an operator decision row |
| declared test scope | observed | line-streamed count of `item.started` command_execution items containing `shared-customer-directory/run.php` per writer events file | codex writer B (gpt-6-luna): 7 runs in loyalty-w2, 4 in loyalty-a2w2, 12 in loyalty-a2w2r1, 15 in loyalty-a3w2 | the writer brief says writers run scoped tests and never the whole suite, but the offline suite has no case filter and the cards' DoD names that whole runner, so every writer test run was a whole-suite run |
| launch rung | observed | `rg -o 'model\\": \\"claude-[a-z0-9-]+\\"[^}]{0,80}' -- <workflow>.json` and `rg -o 'effort[^,}]{0,18}' -- <workflow>.json`; Codex launch `rg -o -m2 'model_reasoning_effort=[a-z]+' -- codex-B.launch.json` | Haiku 5.5 low launcher (4 workflows); Codex gpt-6-luna max writer, mutating (4); Sonnet 5.5 high integrator (3) and fixer (1), mutating; Opus 5.5 max: 3 read-only verifiers, 3 report signers, 1 outcome reviewer, 1 complex-card writer (mutating) | read-only Opus max verifiers ran above the Sonnet high integrator and fixer in the same fan-outs, by declared routing for judgment roles; no rung was inherited, since every workflow agent carried an explicit effort |
| holistic pass | observed | `rg --count-matches -i 'narrow' -- docs/impl-guides/operator-findings-20261030-2120-customer-directory-loyalty-verify-report-2026103*.md` | 3, 6, 2 matches; the round-2 report line 221 keeps IMPL-3 partial for a narrowing of OP-03 that no operator decision covers | the orchestrator's own repair direction added a 4-digit earn bound that no source finding or decision stated, which cost delivery round 3 of 3; this is universally checkable, so a lens is proposed below |

## Repetition verdicts

| Repetition | Verdict | Evidence command | Numbers | Why this verdict |
|---|---|---|---:|---|
| resume blocked on missing entering-ref accounting, re-hit after compaction | duplication | line-streamed extraction of `round_close resume` results | 2 | same question (how to call resume for a closing outcome), same missing flag, same consumer (the orchestrator); the 07:49 repeat supplied no new challenge |
| orchestrator offline-suite runs across the cycle | verification | line-streamed extraction of offline-suite runs with pass counts | 13 | each run followed a writer commit or repair; case counts changed 29 to 66, and one run caught a failure (55 passed, 1 failed) |
| round-3 re-verification of IMPL-3 | verification | `rg --count-matches -i 'narrow' -- <round-2 verify report>` | 6 | a fresh independent verifier re-measured after the repair removed the bound; required by role separation |

## Candidate learning entries

| Entry | Subject key | Affected surface | Evidence command | Measured value | Verdict | Candidate change | Observable | Read how | Value now |
|---|---|---|---|---|---|---|---|---|---|
| Entry 1 | resume accounting requirement rediscovered after compaction | `tools/round_close.py` resume and observe, plus the review-cycle closing-outcome procedure | line-streamed extraction of `round_close resume` results in the transcript | 2 identical blocks, 3 failed searches | duplication | when resume blocks on missing accounting, name the exact `--outcome-accounting` schema and the last accounting path recorded for this ledger; or record that path in the ledger row so it survives compaction | a closing-outcome resume succeeds on its first call after a context compaction | `rg --count-matches 'omitted EFF or missing entering-ref accounting' -- <session transcript>` | 13 raw matches in this transcript, including this retrospective's own commands |
| Entry 2 | writers can only run the whole offline suite | the target's `tests/shared-customer-directory/run.php`, and the impl-guide card DoD test-command field | line-streamed count of writer command_execution items containing `shared-customer-directory/run.php` | 7, 4, 12, 15 | verification | when a target suite has no case filter, the guide either declares the whole runner as the writer's scoped command or adds a case-prefix filter, so the brief's never-the-whole-suite rule is not contradicted | writer briefs and card DoD agree on the writer's test command | `rg -n -m3 'never the whole suite' -- <run>/codex-B.brief.txt` | the brief forbids whole-suite runs while the DoD prescribes the only runner |
| Entry 3 | durable project rule restated in every dispatch | writer dispatch decision payloads (`--decisions`) | `rg --count-matches -i 'PHP 7\.2&#124;7\.2 syntax' -- <scratchpad>/decisions-*.json` | 4, 2, 1, 3 | duplication | stop restating rules the target CLAUDE.md already carries; keep decision payloads to card-specific defects and operator decisions | decision payloads carry no rule already in the target CLAUDE.md | `rg --count-matches -i 'PHP 7\.2' -- <decisions file>` | 1 to 4 per payload |
| Entry 4 | orchestrator-introduced narrowing in repair directions | repair `--decisions` payloads and impl-verify verdicts | `rg --count-matches -i 'narrow' -- <verify reports>` | 3, 6, 2 | verification | propose lens: orchestrator narrowing | count of verify-report verdicts that keep a card partial for a narrowing no operator decision covers | `rg -n -i 'narrowing .* no operator decision' -- docs/impl-guides/*-verify-report-*.md` | 1 verdict in this cycle (round-2 report, line 221) |

## Empty lenses

- gate duplication: no admissible duplication; timing log `rg --count-matches 'shared-customer-directory' -- ~/.local/state/plumbrule/gate-timings.jsonl` printed nothing (0 records for this target).
- stale dispatch base: `rg -o -m5 '.{60}(HEAD mismatch&#124;base mismatch&#124;stale base).{40}'` matched only this retrospective's own commands.
- serialization: 13 prepare calls, no evidence of independent work waiting.
- committed invocation drift: the only operative Next prescription is current.
