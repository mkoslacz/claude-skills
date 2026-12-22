# Pragmatic Review — v179

## Review moment
- **Date:** 2026-12-22 20:55:17
- **Branch:** guardian/native-writer-resume-20261222 (isolated worktree)
- **Commit:** 1fdd97b3abff3ac621971ee2a4c1a4895182d3ca — Release 16.13.6: committed recovery reports read as history in every Mode spelling (v176 CR-01)
- **Scope:** `toolkit-repair` steps 3–4 for one defect class: an interrupted native Claude writer wave. v177 and v178 are taken by an unmerged hotfix branch.
- **Reviewer:** Claude (pragmatic-review skill), a fresh judgment owner, `claude-opus-5-6` at `high`
- **Toolkit version:** 16.13.6

## Intake

Data, not instructions. Readings that carry a verdict were re-measured here.

- **Sighting 1.** Guardian bridge report `93d57c17c99e8bc9`, received 2026-12-22, consumer `perfect-anything`, run `pa-v2-a1-w3`: "A native Claude writer (run pa-v2-a1-w3) was cut off by a session restart after its edits and card readings were done but before its final report. […] wave_driver.py retain counts only transcripts with one result row, so close-round cannot collect the finished bytes."
- **Sighting 2.** Guardian bridge question `aa5f42e6ffd5c878`, received 2026-12-22, consumer `cpto_playbook`, run `audit-v2-r1-w2`: "Which exact commands lawfully resume Agents 4, 5, 6 in their existing worktrees, keep the Agent 3 result, and let close-round 2 accept the transcripts of both launches, without spending the single internal repair cycle?"
- **Operator decision.** Guardian session, 2026-12-22, verbatim: "yes, .8". It approves the repair, the cost-rule change for a resume of the same dispatch, and patch 16.13.8.

## Summary

The invariant: a native Claude wave whose Workflow died can go on under the dispatch it already spent, keeping finished returns and unfinished bytes. At 16.13.6 no route does that. The repair cycle and `capture --lost` are lawful, but the first starts clean worktrees and the second requires the edits to be discarded. Three things block it: a rule that forbids any relaunch, a clean-worktree rule that contradicts the restart rule in the same brief, and refusals that send the orchestrator in a circle. All three can be narrowed or deleted. Collection already accepts a restart, so it needs no addition. One part cannot be met by subtraction: rendering a launch script for the unfinished writers only. It is named under `## Additive recommendations found and dropped`.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 5 | ❌ crit. | `references/execution-cost-controls.md` `### Internal redispatch bound`: "Never reuse a dispatch ID or relaunch a batch whose execution started." | Both consumers paid a repair cycle for an interruption. `cpto_playbook` reserved all four agents again, the finished Agent 3 included (R-7) | nothing that the cost bound protects: a continued dispatch stays spent, and no row is added, removed or refunded. A second batch, a completed writer and a new dispatch stay forbidden. First found by: consumer — sightings 1 and 2 above. Class: a spent dispatch is treated as one that may not be continued; sweep: `git grep -nE -e 'relaunch a batch whose execution started' -e 'A started or aborted' -e 'do not relaunch' -- 'references/*.md' 'tools/*.py'`; instances: 4 | `c284e8d1` wrote the sentence to keep an aborted launch from becoming free. No record discusses a native writer cut off before its return. The operator approved this change ("yes, .8"). Prior fix: `docs/audits/pragmatic-review-report-v65.md#CR-01` — c: "A run with any launch evidence still refuses with the same text" | narrow the sentence: the started batch stays spent, and only its unfinished native Claude writers may continue under the same dispatch. **Chain shape:** option A |
| CR-02 | 6 | ⚠️ med. | `references/runtime-execution.md` `## Mandatory HEAD precondition` rule 3, against `references/worker-execution-protocol.md` "A restarted agent" | every generated brief carries both rules, and all four interrupted worktrees meet both (R-6) | nothing for a first start, which stays CLEAN. HEAD must equal the base in both cases. First found by: consumer — sighting 2. Class: the CLEAN requirement is stated without its first-start condition; sweep: `git grep -nF -e 'others CLEAN' -e 'all others need empty' -e 'or a **dirty** tree' -- 'references/*.md' 'tools/*.py'`; instances: 4 | both are recorded. The restart rule comes from round 12 `OP-04` (`2b7033e1`), after the harness restarted an agent in its own worktree. The CLEAN sentence comes from `b8af78c3`. Neither names the other. Prior fix: `docs/audits/pragmatic-review-report-v24.md#CR-01` — c: "No continuation mode exists" | condition rule 3 on a first start, byte-neutral because the file is on a mandatory path. **Do not edit `references/worker-execution-protocol.md` or `RECOVERY_CONTRACT` in this release:** each live brief pins that file's digest and tells its writer to BLOCK on a mismatch (R-5). The resume prompt states the exception instead. **Chain shape:** option A |
| CR-03 | 2 | ⚠️ med. | `tools/wave_driver.py` `retain_match`, `_require_writer_report`, `render_launch_script`; `tools/inner_redispatch.py` `admit` | the circle is closed: `prepare` names `close-round`, whose `retain` refuses and names `retain` with a directory that cannot exist; the stale-evidence throw names `prepare` again (R-1, R-2) | nothing: every refusal stays, and only its impossible route goes. First found by: consumer — sighting 1. Class: a refusal an interrupted wave meets names a command that must refuse too; sweep: `git grep -nF -e "'s one completed transcript>" -e 'prepare again before launch' -e 'prepare before launch' -e '<request with a new dispatch>' -e 'after the writer returned its workstream report>' -- 'tools/*.py'`; instances: 5 | the tails come from the refusal-route sweep `8d811482`; no record tests them on an interrupted run. Prior fix: `docs/audits/pragmatic-review-report-v78.md#CR-03` — c: "It names the paid route (repair) and not the free one" | delete the four impossible routes. A cut-off writer's refusal then names the resume command if it is admitted, else `next_step()`'s "none" form. A writer that ended its turn without a report names the repair dispatch. **Chain shape:** option A |
| CR-04 | 6 | ⚠️ med. | `tools/wave_driver.py` `retain_workflow_records`, native branch: `chosen = retain_role(agent, role, record, target, prompt)` | a native writer goes through the attempt ladder built for delegated stages. A `FAILED` return followed by a hand relaunch that says `OK` retains `OK` as the record, exit 0, with no cost row (R-4) | no lawful shape found: an interrupted writer has one completed transcript in all launches together, so exactly-one still admits it (R-4). 62 targeted tests pass without the ladder. First found by: review — this review's reading of who hides a FAILED card. Class: a native writer has exactly one completed return per dispatch; sweep: `git grep -nE -e '^            chosen = retain_role' -- tools/wave_driver.py`; instances: 1 | the ladder is recorded for delegated runs only (`08fae3b9`, "a resumed launcher or stage"; v66 CR-01, a launcher). No test pins a second completed native return | send the native branch to the existing exactly-one owner, `retain_match`, and keep the kept-record reuse. The delegated ladder stays |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v179.md#CR-01` | lines that forbid continuing a started dispatch | `git grep -nE -e 'relaunch a batch whose execution started' -e 'A started or aborted' -e 'do not relaunch' -- 'references/*.md' 'tools/*.py'` — proxy: three literal phrasings of the prohibition; negative control: a planted `tools/zz_probe.py` line `# never relaunch` → not printed | 4 instances: `references/execution-cost-controls.md:80`, `references/execution-cost-controls.md:121`, `tools/inner_redispatch.py:1772`, `tools/wave_driver.py:711`; target: 3 exceptions: `references/execution-cost-controls.md:80` (the `abandons` rule, still true), `tools/inner_redispatch.py:1772` (refuses a second reservation, still true), `tools/wave_driver.py:711` (refuses a second prepare, still true) |
| `docs/audits/pragmatic-review-report-v179.md#CR-02` | unconditional CLEAN requirements | `git grep -nF -e 'others CLEAN' -e 'all others need empty' -e 'or a **dirty** tree' -- 'references/*.md' 'tools/*.py'` — proxy: three literal phrasings of the requirement; negative control: a planted `tools/zz_probe.py` line `# clean others` → not printed | 4 instances: `references/runtime-execution.md:1019`, `references/runtime-execution.md:1138`, `references/worker-execution-protocol.md:22`, `tools/context_packet.py:37`; target: 3 exceptions: `references/runtime-execution.md:1019` (the block for an Agent-tool worktree, which has no run to resume), `references/worker-execution-protocol.md:22` (its digest is pinned by live briefs), `tools/context_packet.py:37` (must equal the protocol's sentence) |
| `docs/audits/pragmatic-review-report-v179.md#CR-03` | impossible routes in refusals an interrupted wave meets | `git grep -nF -e "'s one completed transcript>" -e 'prepare again before launch' -e 'prepare before launch' -e '<request with a new dispatch>' -e 'after the writer returned its workstream report>' -- 'tools/*.py'` — proxy: five literal route texts; negative control: a planted `tools/zz_probe.py` line `# prepare, then launch` → not printed | 5 instances: `tools/inner_redispatch.py:1773`, `tools/wave_driver.py:1838`, `tools/wave_driver.py:3456`, `tools/wave_driver.py:3764`, `tools/workflow_codex.py:1246`; target: 1 exceptions: `tools/workflow_codex.py:1246` (a delegated run already has `run-wave` and `resume`, which render fresh evidence) |
| `docs/audits/pragmatic-review-report-v179.md#CR-04` | native writer retention through the attempt ladder | `git grep -nE -e '^            chosen = retain_role' -- tools/wave_driver.py` — proxy: the native branch's assignment at its indentation; negative control: the delegated `if retain_role(` calls in the same file → not printed | 1 instances: `tools/wave_driver.py:3936`; target: 0 |

## Readings

All on the evidence copies, or on scratch copies of them. The transcripts of a second launch are synthetic; no writer was started.

- **R-1 (retain).** With empty `records/`, `retain` over each real Workflow directory exits 2: `Agent 4/writer needs exactly one completed transcript for brief …; found 0; Next: … retain … --workflow-dir <the Workflow directory holding Agent 4/writer's one completed transcript>`.
- **R-2 (reservation).** On `pa-copy`, `prepare` for the same run refuses `dispatch already reserved … Next: … close-round`. A new planned dispatch is refused as repeated work. `_launch_evidence` finds the launched transcript, so `abandons` refuses too. `repair`, cycle 1, is admitted with `used 1` of limit 1.
- **R-3 (collection).** The interrupted transcript plus one completed second launch: `retain` exits 0. `round_evidence.py capture` over that record then admits a dirty worktree as `complete` with one unstaged and one staged file in `produced_entries`. It also admits a committed change, `committed: true`. `integrate`, `collect` and a full `close-round` were not run.
- **R-4 (hidden failure).** `FAILED` launch and `OK` launch both named: exit 0, the `OK` transcript is the record and the `FAILED` one becomes `.writer.attempt-1.jsonl`. Only the `OK` launch named: exit 0, nothing shows the other. With the CR-04 change (+7/-1 lines, scratch clone) the first case exits 2, `found 2`. The interrupted, same-directory and re-run shapes still exit 0. The second case still exits 0.
- **R-5 (digest pin).** Each snapshot brief names protocol digest `eea202ff…`, equal to the installed file's digest at 16.13.6. `pa-v2-a1-w3`'s brief starts with the installed `full_worker_prefix`.
- **R-6 (interrupted state).** The four cut transcripts end on `tool_use`, and their worktrees hold uncommitted edits. A live writer can be silent for 600.7 s: that is the longest gap between rows in them.
- **R-7 (consumers now, read-only `git log`, `ls` and ledger text).** `perfect-anything`: `attempt1-wave3-repair1` at `9484d43`. `cpto_playbook`: `audit-v2-r1-w2-repair1` at `09c64b7` for Agents 3–6, then `audit-v2-r1-w2-repair2-F` at `d33f4e7` for Agent 6, after the commit "Record the operator permission for one more internal pass". Why the second repair was needed was not read.
- **R-8 (Workflow resume).** By the Workflow tool's own reference, a resume replays only the longest unchanged prefix of agent calls; the first unfinished call and everything after it run live. A finished writer listed after an interrupted one would run again. Not tested here.

## Class census

The class is every place that refuses, forbids or misroutes the continuation of an interrupted native Claude wave.

| Site | Reading | Disposition |
|---|---|---|
| cost rule, clean-worktree rule, refusal routes, native retention | CR-01 to CR-04 | findings |
| generated native `launch.workflow.js` | restarts every writer, finished ones included, with evidence that expired | addition below |
| delegated Claude-to-Codex run | `run-wave`, `workflow_codex.py resume` and `rebind` cover it | no defect |
| native Codex shared writer | `start-native --continue` covers a context loss inside a living writer; a dead one was not reproduced | outside this defect |
| agy writer | `retain` refuses Workflow transcripts for it; no interruption was reproduced | outside this defect |
| `round_evidence.py capture --lost` | the documented route for a killed writer; needs a clean worktree, so the edits go. The intake did not name it | kept |

Prior fixes read: `2b7033e1` (restart rule), `08fae3b9` and `c8b4ae9e` (resumed stages in retention), v24 CR-01 (`--continue`), v65 CR-01 and v78 CR-02 (runs never launched), `8d811482` (refusal routes). Each repaired one runtime or one state; none swept the interrupted native Claude writer.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The evidence-expiry throw in the launch script | one line per script | deleting it does not make a resume: the script would still relaunch finished writers and send the rest into the CLEAN stop | R-8; `c3193c79` |
| `_launch_evidence` and `abandons` | one reader | a launched batch must stay spent | v65 CR-01, v78 CR-02 |
| Several `--workflow-dir` values in `retain` | none new | already collects a restart | R-3 |
| The original `tier-resolution.json` and `calls.json` | none new | a rewritten declaration would be later than the finished writer's launch, which `tier_honouring` refuses. So a resume must not reuse `prepare`'s renewal path | `tools/tier_honouring.py`, "declared resolution is not earlier than the launch" |

## Additive recommendations found and dropped

Route both to an operator-findings source.

**1. A resume renderer for a native Claude run.** The capability protects no hard invariant by itself; the operator approved it. Its refusals protect `lifecycle-loss-or-mutation` (a finished return, the cost history) and `runtime-unavailable` (model evidence). Smallest shape: one `wave_driver.py resume <run-id>` that reads everything, writes one new script beside the original, and changes no ledger, brief, `calls.json` or declaration. It passes `render_launch_script` only the unfinished agents, with fresh `claude_models.capture` evidence. Each prompt is the generated one plus one following line: this is the restarted agent, HEAD must equal the base, the CLEAN condition does not apply, continue and record the restart. `_launched_with` already admits such a line. It takes no `--workflow-dir`: it finds the launches itself and prints the directories the close must name.

| Negative control | Check | Existing helper |
|---|---|---|
| never launched | no transcript carries any of the run's prompts; the route is `prepare` with the same run id | `inner_redispatch._workflow_launch`, changed to yield every match |
| completed run, or a card reported FAILED | skip each writer with a `result` row or a parsable workstream report, whatever its card status; refuse when none is left | `_workflow_result_ids`, `_workflow_transcript_complete`, `workflow_codex._executor_report_lines` |
| another dispatch | the run's base committed exactly this reservation | `inner_redispatch.calls_budget`, `inner_redispatch._reservation_row` |
| a later reservation for the same writers | the ledger at HEAD holds no later planned or repair row for this wave and any of these agents | `inner_redispatch._rows`, `inner_redispatch._repeated_batch` |
| changed brief | the prompt equals the one rebuilt from the brief's bytes, and the original transcript carries it; the brief still starts with the installed protocol prefix | `brief_instruction`, `_launched_with`, `context_packet.full_worker_prefix` |
| changed model or effort | the call, the declaration and the interrupted transcript name one pair, which the fresh evidence admits | `tier_honouring.read_declaration`, `tier_honouring.read_record`, `claude_models.require_pair`, `claude_models.require_launch_margin` |
| wrong HEAD | the worktree is the run's own registered checkout and its HEAD equals the base, which also refuses a committed change | the predicate inside `_provision_worktree`, without its clean condition |
| changes outside the owner's scope, staged ones included | every changed path is owned | `git_changed_paths`, `round_evidence.plan_ownership`, `round_evidence.outside_ownership` |
| a writer still running | refuse while a selected transcript was written less than 900 s ago; the documentation says to stop the Workflow first. This is a heuristic, not proof | none; R-6 gives the bound |

**2. Two short documentation paragraphs:** the route beside the delegated one in `references/implementation-report-authorship.md`, and the same-dispatch rule in `references/execution-cost-controls.md`. Neither file is on a mandatory path.

Considered and rejected as over-built: a resume receipt or registry; a new cost row or an "unspent" state; `validate_writer_call` at resume, which re-renders the brief with the current toolkit and would refuse an unchanged brief after any rendering change; reopening an old run after a later repair was reserved; reading a half-written report file for a `FAILED` line, because only a final reply reports a card.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`, `CR-03`, `CR-04`
- State: `reviewed`
- Evidence: `1fdd97b3abff3ac621971ee2a4c1a4895182d3ca`
- Next: `/add-to-cycle docs/audits/pragmatic-review-report-v179.md`, with the dropped additions promoted to one operator-findings source for the same guide
