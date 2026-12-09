# Session learnings — b5 guardian fixes cycle and 16.12.80 release

**Generated:** 2026-12-09 10:57:39 CET
**Toolkit version:** 16.12.80
**Target repository:** /Users/botmateusz/workspaces/claude/claude-skills-b5
**Toolkit repository:** /Users/botmateusz/workspaces/claude/claude-skills-b5
**Toolkit-root source:** argument (`--skills-root /Users/botmateusz/workspaces/claude/claude-skills-b5`; the config's `skills_root` names the primary checkout `/Users/botmateusz/workspaces/claude/claude-skills`, which shares this repository)

## Evidence scope

| Class | Path | Bytes | Measurement command | Read status |
|---|---|---:|---|---|
| transcript | `/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b5/040de3f2-3bc5-436c-a8cc-50d47342c352.jsonl` | 3297347 | `wc -c -- <path>` | bounded searches only |
| workflow journal | `…/subagents/workflows/wf_33b69b1a-e51/journal.jsonl` (wave 1 writers) | 21384 | `wc -c -- <path>` | bounded searches only |
| workflow journal | `…/subagents/workflows/wf_c205c6f6-131/journal.jsonl` (signer) | 2891 | `wc -c -- <path>` | bounded searches only |
| workflow journal | `…/subagents/workflows/wf_d1bad99f-034/journal.jsonl` (verifier) | 862 | `wc -c -- <path>` | bounded searches only |
| workflow journal | `…/subagents/workflows/wf_19e4f186-d69/journal.jsonl` (outcome owner) | 834 | `wc -c -- <path>` | bounded searches only |
| gate log | `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b5-w1/close-round/full-gate.log` | 17981 | `wc -c -- <path>` | bounded searches only |
| gate log | `/private/tmp/claude-501/s/204529516233/scratchpad/release-gate.log` | 18684 | `wc -c -- <path>` | bounded searches only |

## Lens results

| Lens | Result | Evidence command | Measured output | Interpretation |
|---|---|---|---|---|
| gate duplication | observed | `rg -o --max-count 20 -- 'Ran [0-9]+ tests in [0-9.]+s across [0-9]+ modules' <transcript>` | three whole-suite runs: 6906 tests 676.8 s at `3093d906` (planner baseline), 6924 tests 427.7 s at `7794818a` (close-round run of record), 6924 tests 406.9 s at `29868000` (release gate); the verifier reused the run of record under gate-reuse v3 | each run measured a different tree; see the verdicts below; the 453.2 s lines are quotations of the B-4 session note, not runs |
| stale dispatch base | none observed in supplied evidence | `rg --count-matches -- 'Base: 8607498cd6cc7880a0c4b1a9745c772359c5fcaf' <wf_33b69b1a-e51 journal>` | all five writer returns name the expected base `8607498c` | no stale base among the five writers |
| repeated research | observed | `rg --count-matches -- 'claude-skills-b4/.plumbrule/tmp.noindex' <transcript>` | 58 | the coordinator re-derived the cycle's mechanical recipe (package facts shape, request JSON, signer decisions, facts `authorship` key, terminal ledger form) by reading the previous cycle's ignored evidence directory |
| serialization | none observed in supplied evidence | `rg --count-matches -- '"model": "claude-sonnet-5-5"' <launch.workflow.js>` | 5 writers in one parallel wave; 500842 ms workflow duration | no independent work waited on unrelated work |
| knowledge in prompts instead of skills | observed | `rg --count-matches -- 'round close blocked&#124;WAVE_DRIVER_OUTCOME: --collection is required&#124;EVIDENCE_RETENTION: no run directory&#124;unrecognized arguments:  --path&#124;requires one existing session basename' <transcript>` | 22 matching lines | refusals met while driving the cycle: `package-preflight` full check before `ledger-init`, `launch-outcome` without `--collection`, `evidence_retention.py close` with a bare run name, zsh not word-splitting `--path` arguments, `doctor.sh --note` without `.md`; no active skill instruction carried these argument shapes |
| committed invocation drift | none observed in supplied evidence | not run: no committed artifact path and commit were supplied for this lens | 0 artifacts inspected | no claim about committed prescriptions |
| declared test scope | none observed in supplied evidence | `rg --count-matches -- 'concurrent_test_run' <wf_33b69b1a-e51 journal>` | 0 | no writer ran the whole suite; the planner's baseline run was required by its brief and the close-round and release runs are integrator runs |
| launch rung | observed | `python3 -c "…print(meta['model'])" <each agent .meta.json>` and `rg -n --max-count 3 -- '"model": "opus"&#124;"effort": "high"' <verify.workflow.js> <outcome.workflow.js>` | 5 mutating writers `claude-sonnet-5-5`/high; read-only signer `claude-sonnet-5-5`/high; read-only verifier and outcome owner `opus`/high; planner `opus`/max (Agent tool, effort set explicitly) | the read-only judgment agents ran above the mutating writers, as the independent-judgment floor requires; the meta records carry no effort, so effort is read from the generated launch scripts |
| holistic pass | none observed in supplied evidence | `rg --count-matches -- 'index.lock' <transcript>` | 3 | the one stale `index.lock` came from a sandboxed planner run and was removed by that planner; session-specific, no lens proposed |

## Repetition verdicts

| Repetition | Verdict | Evidence command | Numbers | Why this verdict |
|---|---|---|---:|---|
| whole suite at the planning base, then at the integration head | verification | `rg -o --max-count 20 -- 'Ran [0-9]+ tests in [0-9.]+s across [0-9]+ modules' <transcript>` | 676.8 / 427.7 | the tree changed by five writer commits; the first fixed the baseline, the second is the run of record |
| whole suite at the integration head, then at the release commit | verification | same command | 427.7 / 406.9 | the release commit changed `version.txt`, `CLAUDE.md`, `CHANGELOG.md` and the lifecycle reports; the release act requires the published block on its own commit |
| re-deriving the coordinator recipe from the previous cycle's evidence | duplication | `rg --count-matches -- 'claude-skills-b4/.plumbrule/tmp.noindex' <transcript>` | 58 | same question (how to call each post-close tool), unchanged tools, same consumer (the coordinator); the answer existed only in an ignored directory of an earlier session |

## Candidate learning entries

| Entry | Subject key | Affected surface | Evidence command | Measured value | Verdict | Candidate change | Observable | Read how | Value now |
|---|---|---|---|---|---|---|---|---|---|
| Entry 1 | coordinator post-close recipe lives only in prior evidence | `CLAUDE.md` Current state; `tools/wave_driver.py` handover `## Post-close sequence` | `rg --count-matches -- 'claude-skills-b4/.plumbrule/tmp.noindex' <transcript>` | 58 | duplication | make the final handover print the signer decisions shape, the facts `authorship` merge and the `launch-outcome --collection` arguments as resolved commands | count of reads of an earlier cycle's evidence directory in the next cycle's transcript | `rg --count-matches -- '/.plumbrule/tmp.noindex/evidence/' <next transcript>` | 58 |
| Entry 2 | argument-shape refusals while driving a cycle | `tools/round_close.py package-preflight`; `tools/wave_driver.py launch-outcome`; `tools/evidence_retention.py close` | `rg --count-matches -- 'round close blocked&#124;WAVE_DRIVER_OUTCOME: --collection is required&#124;EVIDENCE_RETENTION: no run directory' <transcript>` | 22 lines across five refusal kinds | duplication | name each tool's required argument set in the handover sequence so a coordinator calls it once | refusal lines per cycle transcript | `rg --count-matches -- 'round close blocked&#124;WAVE_DRIVER_OUTCOME&#124;EVIDENCE_RETENTION' <next transcript>` | 22 |

## Empty lenses

- stale dispatch base: `rg --count-matches -- 'Base: 8607498cd6cc7880a0c4b1a9745c772359c5fcaf' <writer journal>`; every writer named the expected base.
- serialization: one parallel wave of five writers; nothing waited on unrelated work.
- committed invocation drift: no committed artifact was supplied for this lens.
- declared test scope: `rg --count-matches -- 'concurrent_test_run' <writer journal>` printed 0.
- holistic pass: the single `index.lock` observation is session-specific.
