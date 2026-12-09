# Session learnings — b6 deterministic runner cycle and 16.12.81 release

**Generated:** 2026-12-09 15:49:33 CET
**Toolkit version:** 16.12.81
**Target repository:** /Users/botmateusz/workspaces/claude/claude-skills-b6
**Toolkit repository:** /Users/botmateusz/workspaces/claude/claude-skills-b6
**Toolkit-root source:** argument (`--skills-root /Users/botmateusz/workspaces/claude/claude-skills-b6`; the config's `skills_root` names the primary checkout `/Users/botmateusz/workspaces/claude/claude-skills`, which shares this repository)

## Evidence scope

| Class | Path | Bytes | Measurement command | Read status |
|---|---|---:|---|---|
| transcript | `/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b6/55241351-0c54-43e1-ab10-e676428386e2.jsonl` | 4364004 | `wc -c -- <path>` | bounded searches only |
| workflow journal | `…/subagents/workflows/wf_cc2b0414-878/journal.jsonl` (wave 1 writers) | 12368 | `wc -c -- <path>` | bounded searches only |
| workflow journal | `…/subagents/workflows/wf_f06a7f53-fd2/journal.jsonl` (wave 2 writer) | 8299 | `wc -c -- <path>` | bounded searches only |
| workflow journal | `…/subagents/workflows/wf_d6984fdd-344/journal.jsonl` (wave 3 writer) | 6546 | `wc -c -- <path>` | bounded searches only |
| workflow journal | `…/subagents/workflows/wf_df91b4c6-c3e/journal.jsonl` (signer) | 3577 | `wc -c -- <path>` | bounded searches only |
| workflow journal | `…/subagents/workflows/wf_52aa0e3f-0c0/journal.jsonl` (verifier) | 893 | `wc -c -- <path>` | bounded searches only |
| workflow journal | `…/subagents/workflows/wf_46d41fb8-526/journal.jsonl` (outcome owner) | 825 | `wc -c -- <path>` | bounded searches only |
| gate log | `/Users/botmateusz/workspaces/claude/claude-skills-b6/.plumbrule/tmp.noindex/evidence/b6-20261209/planning-base-full.out` | 17950 | `wc -c -- <path>` | bounded searches only |
| gate log | `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b6-w3/close-round/full-gate.log` | 18072 | `wc -c -- <path>` | bounded searches only |
| gate log | `/private/tmp/claude-501/s/990280715376/scratchpad/release-gate.log` | 18775 | `wc -c -- <path>` | bounded searches only |

## Lens results

| Lens | Result | Evidence command | Measured output | Interpretation |
|---|---|---|---|---|
| gate duplication | observed | `rg -o --no-filename -- 'Ran [0-9]+ tests in [0-9.]+s across [0-9]+ modules \([0-9]+ failed\)' <three gate logs>` | three whole-suite runs: 6924 tests 488.4 s at `95e3da07` (planning base), 6976 tests 424.0 s at `12e59add` (close-round run of record), 6976 tests 443.7 s at `7937c4b0` (release gate); the verifier reused the run of record under gate-reuse v3 | each run measured a different tree; verdicts below |
| stale dispatch base | none observed in supplied evidence | `rg -o --max-count 5 -- 'Base: [0-9a-f]{40}' <each writer journal>` | wave 1: 2 × `94d8a8cf`; wave 2: 1 × `79c24c44`; wave 3: 1 × `68fab033` | every writer named the base its own wave was prepared on |
| repeated research | observed | `rg --count-matches -- 'claude-skills-b5' <transcript>` | 181 | the coordinator re-derived the cycle's command recipe (package facts, request JSON, signer decisions, facts `authorship`, terminal ledger form) from the previous cycle's transcript and evidence directory |
| serialization | none observed in supplied evidence | `rg -o -- '"(model&#124;effort)": "[^"]+"' <each wave launch.workflow.js>` | wave 1 ran two writers in parallel; waves 2 and 3 ran one writer each, ordered by the guide's derived dependency and file-ownership relations | no independent work waited on unrelated work |
| knowledge in prompts instead of skills | observed | `rg --count-matches -- 'round close blocked&#124;SKIP_STEP_UNKNOWN&#124;JSONDecodeError' <transcript>` | 47 matching lines | argument-shape refusals while driving the cycle: `package-preflight` full check before `ledger-init` (again, as in B-5), `resume`/`observe` needing `--outcome-accounting` and `--target-subset` after an EFF, `--skip reach-new` refused, a non-JSON `launch_preconditions.py rung` read |
| committed invocation drift | none observed in supplied evidence | not run: no committed artifact path and commit were supplied for this lens | 0 artifacts inspected | no claim about committed prescriptions |
| declared test scope | none observed in supplied evidence | `rg --count-matches -- 'concurrent_test_run' <each writer journal>` | 0, 0, 1 (the one match is the module name `tests.test_concurrent_test_run`, not a whole-suite run) | no writer ran the whole suite; the planning-base, close-round and release runs are coordinator or integrator runs |
| launch rung | observed | `rg -o -- '"(model&#124;effort)": "[^"]+"' <launch.workflow.js of b6-w1, b6-w2, b6-w3>` and `rg -n --max-count 4 -- 'opus&#124;high' <verify.workflow.js> <outcome.workflow.js>` | mutating writers: Agent 1 `claude-sonnet-5-5`/high, Agent 2 `claude-opus-5-5`/high, Agent 3 `claude-opus-5-5`/high, Agent 4 `claude-sonnet-5-5`/high; read-only signer `claude-sonnet-5-5`/high (report-kit route); read-only verifier and outcome owner `opus`/high; planner `opus`/max (Agent tool, effort set explicitly) | the agent meta records carry no effort, so effort is read from the generated launch scripts; the read-only judgment agents ran at or above every writer |
| holistic pass | observed | `rg --count-matches -- '^\&#124; EFF-[0-9]+ \&#124; C \&#124;' <closing outcome report>` | 1 | the source report's OP-03 `Read how` could never print its target (keyword-only arguments passed positionally, unregistered runtime `codex-app-server`); the planner caught it before implementation, but the source was already immutable, so the cycle stopped at an operator gate after a full delivery |

## Repetition verdicts

| Repetition | Verdict | Evidence command | Numbers | Why this verdict |
|---|---|---|---:|---|
| whole suite at the planning base, then at the integration head | verification | `rg -o --no-filename -- 'Ran [0-9]+ tests in [0-9.]+s' <planning-base-full.out> <full-gate.log>` | 488.4 / 424.0 | the tree changed by four writer commits, one integration repair and two context re-records; the first fixed the baseline, the second is the run of record |
| whole suite at the integration head, then at the release commit | verification | same command over `full-gate.log` and `release-gate.log` | 424.0 / 443.7 | the release commit changed `version.txt`, `CLAUDE.md`, `CHANGELOG.md` and the lifecycle reports; the release act requires the published block on its own commit |
| non-final `reach-new` over the same 13 base-red modules in waves 1 and 2 | verification | `rg --count-matches -- 'WAVE_DRIVER_REACH: tests.test_admission_parity_e2e_4' <transcript>` | 6 | each run measured a tree a different writer changed; the coordinator's one base run proved the red set pre-existing, which no wave run could |
| re-deriving the coordinator recipe from the previous cycle's transcript | duplication | `rg --count-matches -- 'claude-skills-b5' <transcript>` | 181 | same question (how to call each pre- and post-close tool), unchanged tools, same consumer (the coordinator); the answer existed only in an earlier session's transcript and ignored evidence directory, as B-5 already measured |

## Candidate learning entries

| Entry | Subject key | Affected surface | Evidence command | Measured value | Verdict | Candidate change | Observable | Read how | Value now |
|---|---|---|---|---|---|---|---|---|---|
| Entry 1 | coordinator recipe still lives only in prior evidence | `references/execution-cost-controls.md` `## Pre-close sequence`; `tools/wave_driver.py` handover | `rg --count-matches -- 'claude-skills-b5' <transcript>` | 181 | duplication | extend the pre-close sequence with the package-facts shape, `ledger-init` before the full `package-preflight`, the per-wave request JSON, the final close's `--collection` per earlier wave, and the EFF `--outcome-accounting` / `--target-subset` arguments | reads of an earlier cycle's transcript or evidence directory in the next cycle's transcript | `rg --count-matches -- 'claude-skills-b[0-9]+/\.plumbrule&#124;claude-skills-b[0-9]+/[0-9a-f-]{36}\.jsonl' <next transcript>` | 181 |
| Entry 2 | non-final reach-new red on a pre-existing set | `tools/gate_depth.py` `test_reach`; `tools/wave_driver.py` `_run_wave_reach` | `rg --count-matches -- 'WAVE_DRIVER_REACH: tests.test_admission_parity_e2e_4' <transcript>` | 6 | verification | select the `new` half from `tests/artifact_layout.py` `LANE` only, or subtract the base's own red set, so an unchanged pre-existing failure does not stop every non-final close | non-final `close-round` exit on a wave that changes none of the 13 modules | `python3 tools/wave_driver.py close-round <N> <run> --root . --workflow-dir <dir>` then `rg --count-matches -- 'failed reach-new' <close-round.out>` | 1 per non-final close |
| Entry 3 | source reading never run against a repaired tree before promotion | `operator-brief/SKILL.md` promotion; `references/review-lifecycle.md` forward half | `rg --count-matches -- '^\&#124; EFF-[0-9]+ \&#124; C \&#124;' <closing outcome report>` | 1 | verification | propose lens: inadmissible source reading — count class-C EFF rows the session's closing outcome reports emit | class-C EFF rows per closing outcome report | `rg --count-matches -- '^\&#124; EFF-[0-9]+ \&#124; C \&#124;' <each closing outcome report committed in the session>` | 1 |

## Empty lenses

- stale dispatch base: `rg -o --max-count 5 -- 'Base: [0-9a-f]{40}' <writer journal>`; every writer named its wave's base.
- serialization: wave 1 ran two writers in parallel and waves 2 and 3 were ordered by derived relations.
- committed invocation drift: no committed artifact was supplied for this lens.
- declared test scope: `rg --count-matches -- 'concurrent_test_run' <writer journal>` matched a module name only.
