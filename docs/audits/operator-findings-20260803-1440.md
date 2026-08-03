# Operator findings — the effort half of a tier is a lever, not a degradation

*claude-skills v5.6.0*

Captured immediately before `/start-impl` on
`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md`, while deciding the
orchestrating session's own model and reasoning effort. The observation is about how the adapter
describes effort resolution, so it carries its own `OP-nn` identity rather than reopening any
committed report.

Relationship to neighbours: `docs/audits/operator-findings-20260803-1413.md#OP-01` fixed the
*model* half of tier resolution (bundling silently takes `max()`). This is the same failure in the
*effort* half — the other coordinate of the same model×effort pick the calibration table specifies.

## Findings

| ID | Severity | File:Line | Problem | Fix |
|----|----------|-----------|---------|-----|
| OP-01 | ⚠️ | `references/runtime-execution.md:84-88`, `:31-35`; `start-impl/SKILL.md:56-62` | The adapter calls the effort half of a tier a **degradation** — "the effort half degrades to the session's own setting and is recorded as degradation" — when in the runtime this toolkit actually runs on it is the orchestrator's own session setting, which the orchestrator chooses. Framing a controllable lever as an unavoidable loss means nobody is ever told to set it, and `start-impl` never asks the orchestrator to state or choose it. The calibration table specifies combinations, not models: `standard` is "Sonnet 5 at `xhigh`" and `high` is "Opus 5 at `xhigh`". If the orchestrating session runs at a lower effort, every `standard` and `high` agent silently lands one coordinate below its calibrated combination while the implementation report records a compliant-looking model list. Measured: `…-impl-report-20260803-1330.md:14-16` records "effort degraded to the session setting (recorded per the adapter rule)" and **never states what that setting was** — so the last round has no record of the effort any agent actually ran at, only of the fact that it was inherited. The record is exactly as complete as the rule asks and still useless. | Three parts, no new machinery. (1) In `references/runtime-execution.md`, stop calling the inherited case a degradation and name it what it is: when the launch call carries no effort parameter, the orchestrating session's own effort **becomes** the effort half for every agent it launches, so choosing that session's effort is a resolution decision, not a fallback. State the consequence: run the orchestrating session at the effort the strongest tier in the plan requires, or every agent at or above that tier resolves below its calibrated combination. (2) In `start-impl`, make the orchestrator state its own resolved model **and effort** before launching, in the same breath as the runtime and workspace mode. (3) The implementation report's `Reasoning tier applied` field records the effort each agent actually ran at — the inherited value by name, not the word "inherited". |
| OP-02 | 💡 | `references/runtime-execution.md:11-16` (Step 1), `:31-35` (Step 2 table) | Step 1 asks one question of "the agent API" — "does it accept a **workspace-isolation** parameter, and does it accept a **model or reasoning-effort** selector" — and Step 2's table answers it once per runtime. A runtime may expose more than one agent-launching call with different parameter sets, and this one does: the plain sub-agent launch and the multi-agent orchestration call accept different selectors in the same session, the latter including a per-agent effort parameter the former lacks. The binary framing cannot express that, so a session honestly records "no effort selector" while an effort selector exists on another call it could have used — and the previous round did record exactly that. This is not a request to name tools or APIs in this file, which deliberately carries no such list; it is that the question is asked at the wrong granularity. | Ask the detection question **per launch call**, not per runtime: enumerate every call this session offers that launches a sub-agent, and record which selectors each one accepts, because the choice of call is itself a tier-resolution lever. Keep the file free of tool names — the rule is "enumerate at run time", which it already says for values and should also say for calls. Where a second call would give finer control at a cost (an explicit user opt-in, a different execution model), that cost is the orchestrator's to state, not to silently avoid. |

## Boundary

Neither row changes the tier vocabulary (`high | standard | economy`), the runtime-neutrality
decision, or any calibration figure. Neither is a defect in an implemented card, and neither
downgrades a verification outcome. OP-01 is one reframing plus two record fields; OP-02 is one
granularity change in a question the adapter already asks.

Both are planned by `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md`, an
addendum to the committed `…-20260803-1430.md` guide, because that guide is immutable and its
Workstream N is the right owner for this work.

## Handoff
- Source: `operator request`
- Scope: `OP-01, OP-02`
- State: `reviewed`
- Evidence: `measured at 1acf2c3: references/runtime-execution.md:84-88 names the inherited effort a degradation; start-impl/SKILL.md:56-62 asks for model×effort resolution per workstream but never for the orchestrating session's own effort; docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211-impl-report-20260803-1330.md:14-16 records the degradation without naming the inherited value`
- Next: `/impl-guide docs/audits/operator-findings-20260803-1440.md`
