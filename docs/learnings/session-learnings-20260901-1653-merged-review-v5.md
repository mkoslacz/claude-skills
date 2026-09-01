# Session learnings — merged-review-v5

**Generated:** 2026-09-01 16:53:10 +0200
**Toolkit version:** 12.0.1
**Target repository:** /Users/botmateusz/workspaces/claude/claude-skills
**Toolkit repository:** /Users/botmateusz/workspaces/claude/claude-skills
**Toolkit-root source:** config: /Users/botmateusz/.config/plumbrule/config.json

## Evidence scope

| Class | Path | Bytes | Measurement command | Read status |
|---|---|---:|---|---|
| transcript | not supplied | 0 | not measured | no transcript path supplied; no whole-transcript read |
| workflow-journal | not supplied | 0 | not measured | no workflow-journal path supplied |
| gate-log | not supplied | 0 | not measured | no gate-log path supplied; gate evidence was bounded from the active session and committed artifacts |
| repository artifact | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-impl-report-20260901-1411.md` | 37218 | `wc -c -- docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-impl-report-20260901-1411.md` | bounded `rg` and Git metadata only |
| repository artifact | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551.md` | 80928 | `wc -c -- docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551.md` | bounded Git metadata only |
| repository artifact | `docs/impl-guides/review-cycle-delivery-20260901-1532.md` | 14719 | `wc -c -- docs/impl-guides/review-cycle-delivery-20260901-1532.md` | bounded Git metadata only |
| committed instruction | `session-learnings/SKILL.md` at `a6eb0ddc8428e32dd33cfe60a16a114b7d490b37` | 14831 | `wc -c -- session-learnings/SKILL.md` | read fully before evidence; treated as instructions |

## Lens results

| Lens | Result | Evidence command | Measured output | Interpretation |
|---|---|---|---|---|
| gate duplication | observed verification repeats; no duplication proven | `python3 tools/lifecycle_gate_dispatch.py --root . --path docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-impl-report-20260901-1411.md --execute` | 3 staged executions observed; 2 gate-assertion commits in the bounded history | Each run followed report or artifact state change, and the final reader had a distinct checkpoint; classify as verification. |
| stale dispatch base | none observed in supplied evidence | `rg --count-matches -- 'clean exact-base checkout' docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-impl-report-20260901-1411.md` | 1 exact-base statement; 4 worker-base or launch statements | The committed implementation report records clean exact-base worker checkouts and the delayed dependent launch after its prerequisite; no stale-base claim is made. |
| repeated research | observed verification; no duplication proven | `rg --count-matches -- 'high-rung re-attempt' docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-impl-report-20260901-1411.md` | 1 high-rung re-attempt marker; 1 new verification artifact in the bounded history | The same guide-header corpus was re-read by an independent retry and verifier after state changed; it could falsify a safe correction, so it is verification. |
| serialization | observed necessary dependency ordering | `rg --count-matches -- 'dependency reordering' docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-impl-report-20260901-1411.md` | 1 dependency reordering marker | Dependent work was delayed until its prerequisite was integrated; the ordering defect caused coordination cost, but the delay itself prevented stale dependent work. |
| knowledge in prompts instead of skills | observed discovery gap | `rg --count-matches -- 'multi_agent_v1__spawn_agent' docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-impl-report-20260901-1411.md` | 1 persisted API marker; the report records 8 launch calls | The callable agent API was established from live capability discovery after an earlier blocked assumption; this is an environment-discovery gap, not a lifecycle finding. |
| committed invocation drift | none observed in supplied evidence | `git cat-file -t HEAD:session-learnings/SKILL.md` and `test -f references/learning_report_guard.py` | blob; both required paths present; no concrete operative Handoff Next or target-specific launch recipe in the supplied skill | The supplied committed skill's barrier grammar has a current owning reader; artifact command examples were not treated as executable prescriptions. |
| declared test scope | none observed in supplied evidence | `rg --count-matches -- 'worker-terminal-receipt-v1' docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-impl-report-20260901-1411.md` | 7 worker receipts; per-agent command and declared-scope counts absent | The receipts prove worker closeout and ownership paths but do not provide enough per-agent command data to assert an out-of-scope test run. |

## Repetition verdicts

| Repetition | Verdict | Evidence command | Numbers | Why this verdict |
|---|---|---|---:|---|
| Staged lifecycle gate after report corrections | verification | `python3 tools/lifecycle_gate_dispatch.py --root . --path docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-impl-report-20260901-1411.md --execute` | 3 | The report changed between runs; later runs tested a different staged artifact state and the final reader separated report validity from the corpus blocker. |
| Python full-suite baseline and integrated run | verification | `python3 tools/concurrent_test_run.py --depth full` | 2 | Baseline and integrated trees differed, so the second run could expose regressions and was a required integration consumer. |
| Guide-header corpus replay | verification | `python3 -m unittest tests.test_runtime_execution_contract` | 2 direct runs | Standard and high-rung workers were separate actors and the retry could falsify the first result; the repeated 23-failure result was evidence, not waste. |

## Candidate learning entries

| Entry | Subject key | Affected surface | Evidence command | Measured value | Verdict | Candidate change | Observable | Read how | Value now |
|---|---|---|---|---|---|---|---|---|---|
| Entry 1 | live agent API preflight | `start-impl/SKILL.md` preflight | `rg --count-matches -- 'multi_agent_v1__spawn_agent' docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-impl-report-20260901-1411.md` | 1 API marker and 8 launch calls | verification | Add live callable-tool discovery before declaring the launcher unavailable | No false blocked preflight when a callable launcher exists | `rg --count-matches -- 'multi_agent_v1__spawn_agent' docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-impl-report-20260901-1411.md` | API callable in this session |
| Entry 2 | dependency-aware wave ordering | execution plan and worker dispatch | `rg --count-matches -- 'dependency reordering' docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-impl-report-20260901-1411.md` | 1 ordering correction and 1 dependent delay | verification | Derive a topological wave order before launching workers and surface conflicts explicitly | No dependent card launches before its prerequisite | `rg --count-matches -- 'dependency reordering' docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-impl-report-20260901-1411.md` | Delay was used to preserve correct bases |
| Entry 3 | staged gate provenance | lifecycle artifact production | `git rev-list --count 3e2d53877aa12a8f8709b0624e4a7049a667ada3..HEAD` | 12 commits and 4 added lifecycle artifacts | verification | Keep one immutable gate matrix per artifact while retaining required independent reader checkpoints | Every repeated gate names its state boundary and consumer | `git log --format='%B' 3e2d53877aa12a8f8709b0624e4a7049a667ada3..HEAD` | Repeated gates were verification, not duplication |

## Empty lenses

- None: all seven lenses have an explicit measured result above; no lens was omitted.
- No transcript, workflow-journal, or gate-log file was supplied, so no claim is made about events absent from repository evidence.
