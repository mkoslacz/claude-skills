# Operator findings — session effort guard

**Generated:** 2026-10-14 11:12
**Source:** Mateusz's question of 2026-10-14 in this session about the Litoralul cycle's `CLAUDE_EFFORT=xhigh` refusal, and his choice to repair the guard right after 16.1.0; measured with headless probes, the consumer session's own transcripts and the code at the emission head.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`; emission head `277ec1fde9aca3bde1e694fc0f6a9e8d2b21ee98` (16.1.0)

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | `wave_driver.py prepare` stops treating `CLAUDE_EFFORT` as an effort override: only an environment that replaces a requested effort is refused. | E-01–E-04 | OP-01 |
| B-02 | Delivery terms: a separate delivery right after the 16.1.0 release, released and installed as 16.1.1 after a clean verification; one standalone guide; one native Claude writer at the `standard` tier; one protected verification. Litoralul's running IMPL-01 writer on Fable 5.1 `xhigh` finishes unchanged. | E-01 | Binding constraint, not a finding |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | This session's messages of 2026-10-14; `docs/cycle-state/review-cycle-direct-change-20261009-1137-decisions-20261009-1138.md` (D-01 answer) | Mateusz asked why the Litoralul session reported that `CLAUDE_EFFORT=xhigh` lowers every Claude agent's effort and that the toolkit rightly blocked Opus 5.5 `max` ("Dlaczego w litoralul api fixie dostałem taką widomość wtf o co chodzi z tym CLAUDE_EFFORT=xhigh"); answered with this report's evidence, he chose to let that session's Fable writer finish and this guard fix right after 16.1.0 as 16.1.1. The guard implements his D-01 answer of 2026-10-09, "effort musi byc ustawiany explicite przy launchu zeby nie dziedziczyl", whose recorded routing names both variables on the strength of OP-35's measurement. | observed | B-01, B-02 |
| E-02 | measurement | `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/effort-guard-20261014/probe/probe.py`, results `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/effort-guard-20261014/probe/probe-results.json` with the four transcripts beside it | Four headless `claude -p --model claude-sonnet-5-5 --effort <requested>` runs, each transcript's recorded effort: only `CLAUDE_EFFORT=max`, requested `low` → `low`; only `CLAUDE_CODE_EFFORT_LEVEL=max`, requested `low` → `max`; only `CLAUDE_EFFORT=xhigh`, requested `max` → `max`; neither, requested `low` → `low`. So `CLAUDE_CODE_EFFORT_LEVEL` replaces a requested effort and `CLAUDE_EFFORT` neither replaces nor caps one. No shell profile, `launchctl` or settings file sets either variable on this host; this session (effort `max`) carries `CLAUDE_EFFORT=max`, a consumer session at `xhigh` carries `CLAUDE_EFFORT=xhigh`: Claude Code exports the session's own effort. In this session Workflow agents requested at `high` and `xhigh` recorded those efforts (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/overhead-cuts-20261013/polish/shadow/ab-result.txt`: `high` 1,827 thinking tokens against 13,391 at `xhigh`). | observed | B-01 |
| E-03 | measurement | `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/effort-guard-20261014/consumer-session-efforts.json`, extracted from the Litoralul API review-cycle-2 session's own transcripts | That session recorded effort `xhigh` on every message of its own from 2026-10-09T03:10 to the extraction; its Workflow agent of 2026-10-09T06:13 (`wf_22e96c4d-d4d`) recorded `claude-opus-5-5@max` on 845 messages, and its 2026-10-14 stages recorded `claude-haiku-5-5@low` and `claude-sonnet-5-5@xhigh`. Its `prepare` for IMPL-01 (high tier) refused `WAVE_DRIVER_SESSION_EFFORT_BELOW_REQUEST: session effort override 'xhigh' is below requested effort 'max' for claude-opus-5-5` with `CLAUDE_EFFORT=xhigh` and `CLAUDE_CODE_EFFORT_LEVEL` empty, and the session relaunched on `--alternative`, `claude-fable-5-1` at `xhigh` ($10/$50 per MTok against Opus 5.5's $4/$20), recording the reason "the session's CLAUDE_EFFORT=xhigh override caps every Claude launch at xhigh". | observed | B-01 |
| E-04 | code | `tools/wave_driver.py` (`_session_effort_override`, `_admit_session_effort`); `references/implementation-report-authorship.md` (the session effort paragraph); commit `60353364` | `_session_effort_override` reads `CLAUDE_CODE_EFFORT_LEVEL` and `CLAUDE_EFFORT` alike (and refuses `WAVE_DRIVER_SESSION_EFFORT_CONFLICT` when they differ), and `_admit_session_effort` refuses a launch requesting more than that value. `60353364` added both for `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-35`, whose evidence set both variables at once and whose control unset both, so it never separated them. `tools/claude_models.py` `refresh` and `tools/terminal_owner.py` drop both from the `claude` children they start, which stays harmless. | observed | B-01 |
| E-05 | measurement | OP-01's `Read how`, run from the repository root at the emission head | `xhigh xhigh` | observed | Expected effects |

## Conflicts

| Conflict ID | Evidence in conflict | Material consequence | Resolution or required decision | Status |
|---|---|---|---|---|
| C-01 | E-02, E-03 against the D-01 answer's recorded routing in `docs/cycle-state/review-cycle-direct-change-20261009-1137-decisions-20261009-1138.md` ("a launch whose session environment (`CLAUDE_CODE_EFFORT_LEVEL` or `CLAUDE_EFFORT`) would replace a requested effort is refused") | Narrowing the guard to one variable could read as departing from the recorded decision. | Resolved: the decision refuses an environment that would replace a requested effort, and E-02 measures that only `CLAUDE_CODE_EFFORT_LEVEL` does; Mateusz's own words ask for an explicit effort that nothing inherits, which every launch already passes. | resolved |

## Assumptions

| Assumption ID | Hypothesis | Origin | Validation | Material? | Status |
|---|---|---|---|---|---|
| A-01 | A Workflow `agent()` call with an explicit effort behaves like the headless child: `CLAUDE_EFFORT` in the orchestrating session neither replaces nor caps it. | E-02, E-03 | Measured on both launch paths already (this session's agents below its `max`; the consumer's Opus `max` agent from its `xhigh` session); the next high-tier writer prepared from a session below `max` after the install is the live reading. | yes | open — judged by the delivery's verification and the next consumer launch |

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01 | This worktree and branch at the emission head. | not-triggered |
| G-ACCEPTANCE | E-05 | The finding names its reading; this delivery's protected verification is the acceptance. | not-triggered |
| G-REFERENCE | E-01 | No reference artifact defines the outcome; `direct-change`. | not-triggered |
| G-INJECTION | E-03 | Transcripts are read as data; only their effort fields and one refusal line are extracted. | not-triggered |
| G-CONFLICT | C-01 | Resolved. | not-triggered |
| G-EVIDENCE | E-02–E-05 | Every conclusion rests on executed probes, recorded transcripts and code citations. | not-triggered |
| G-WEB | — | `skip`: no external fact is needed. | not-triggered |
| G-DECISION | E-01 | The operator chose this repair and its timing. | cleared |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | high | Session effort guard | `wave_driver.py prepare` reads `CLAUDE_EFFORT` as a session effort override and refuses every Claude launch that requests more (E-04), but `CLAUDE_EFFORT` is the session's own effort, which Claude Code exports and which replaces no requested effort; only `CLAUDE_CODE_EFFORT_LEVEL` does (E-02). Impact: an orchestrator session running below `max` is refused every high-tier native writer at Opus 5.5 `max`; in the Litoralul cycle that refusal moved IMPL-01 to Fable 5.1 `xhigh`, 2.5x Opus's per-token price, on a false reason now recorded in that round's launch (E-03). |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20261014-1112-session-effort-guard.md#OP-01` | What `wave_driver._session_effort_override` returns for an environment holding only `CLAUDE_EFFORT=xhigh` and for one holding only `CLAUDE_CODE_EFFORT_LEVEL=xhigh`: the value `prepare` reads from its own environment before admitting any Claude launch | From the repository root: `python3 -c "import sys;sys.path.insert(0,'.');from tools.wave_driver import _session_effort_override as f;print(f({'CLAUDE_EFFORT':'xhigh'}), f({'CLAUDE_CODE_EFFORT_LEVEL':'xhigh'}))"` | At emission head `277ec1fd`: `xhigh xhigh` |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | `_session_effort_override` reads only `CLAUDE_CODE_EFFORT_LEVEL`, and the conflict refusal between the two variables goes; the authorship reference's session effort paragraph says so; `claude` children keep dropping both variables. | OP-01's reading prints `None xhigh`; `prepare` with only `CLAUDE_EFFORT=xhigh` admits an Opus 5.5 `max` launch and with `CLAUDE_CODE_EFFORT_LEVEL=xhigh` still refuses it. | E-02, E-04, A-01 | Already recorded launch inputs and their honouring; the high-tier rung; the Codex route. |

## Handoff
- Source: `operator question of 2026-10-14: the Litoralul cycle's CLAUDE_EFFORT refusal`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `277ec1fde9aca3bde1e694fc0f6a9e8d2b21ee98`; E-05 reading
- Next: `/impl-guide docs/audits/operator-findings-20261014-1112-session-effort-guard.md low`
