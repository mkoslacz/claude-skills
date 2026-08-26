# Operator findings — admission launch precondition and Codex effort floor

**Generated:** 2026-08-26 13:05:31
**Source:** operator decisions in conversation ("D1 B", "D2 B", "D3 A -> B+C przez operator brief",
"te dwie nowe pozycje z weryfikacji"); specification
`docs/specs/admission-launch-and-luna-effort-20260826-1305.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills` at `e4eec84d3756325e7d8d564a4f330b32179f2359`
**Toolkit version:** 11.0.0
**Route:** `direct-change` — every subject is existing behaviour of this repository; no external
reference evidence is required by the route.

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | "D1 B" — `economy`-tier Luna runs at `max` on the Codex route | `E-05`, `E-06`, `E-07` | `OP-04` |
| B-02 | "D2 B" — cross-harness delivery stays allowed, with the head discipline that makes it safe | `E-08`, `E-09` | `OP-05` |
| B-03 | "D3 A" — state the launch precondition where the operator reads it, first | `E-01`, `E-02`, `E-03` | `OP-01` |
| B-04 | "D3 B" — give the pre-admission blocked form a channel naming the missing coordinate | `E-10`, `E-11`, `E-12` | `OP-02` |
| B-05 | "D3 C" — document the runtime-neutral writer/verifier record map | `E-13`, `E-14` | `OP-03` |
| B-06 | "te dwie nowe pozycje z weryfikacji" — the two items the v15 verification produced | `E-15`, `E-16` | disposition below |

`B-06` carries two items with different lifecycle routes and therefore mints no `OP-nn` of its own:

- `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-1231.md#IV-01`
  already holds a stable identity as an emitted target finding. Re-minting it as an `OP-nn` would
  duplicate that identity; it is carried into the same delivery by an additional `**Source:**` ref on
  the card that implements it (`E-15`).
- `IMPL-3` is a `partial` card and stays on its own guide under the dirty-route boundary of
  `references/review-lifecycle.md`; creating a new guide for it is forbidden (`E-16`). Its route is
  `/start-impl docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md IMPL-3 docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-1231.md`.

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | local | `impl-verify/SKILL.md:37` | "**Run this skill in a fresh session**, never the implementation session." — no requirement that the session be launched | `observed` | `B-03`, `OP-01` |
| E-02 | local | `references/runtime-execution.md:167-168` | "Launch the fresh verifier with explicit model and effort selectors accepted by that launch call, and retain its launch receipt." | `observed` | `B-03`, `OP-01` |
| E-03 | runtime | `wc -c impl-verify/SKILL.md` = 32,991; `tools/skill_payload_budget.py:37` `TARGET_BYTES = 33_000`; `:183` `return 1 if over_target …` | 9 B of headroom; three candidate rewordings measured +88 B, +60 B, +44 B — all breach | `observed` | `OP-01` |
| E-04 | history | this session's verification transcript; blocked report `fa06a1f` | the inline top-level verifier made zero launch calls before admission, so no `agent-<runId>.jsonl` and no receipt existed | `observed` | `OP-01` |
| E-05 | local | `references/runtime-execution.md:339` | advisory calibration `economy` row, GPT column, reads "Luna at `xhigh`/`medium`" | `observed` | `B-01`, `OP-04` |
| E-06 | runtime | `~/.codex/models_cache.json` (`fetched_at` 2026-08-26T06:49:15Z) and `codex debug models` | `gpt-5.6-luna` accepts `low, medium, high, xhigh, max`; default `medium`; no `ultra` | `observed` | `B-01`, `OP-04` |
| E-07 | local | `tests/test_runtime_execution_contract.py:3462-3470` and its comment at `:580` | the pinned bindings are the `standard` row only; the comment states the `economy` row "is a calibration row, not a runtime row, and S never reads it" | `observed` | `OP-04` |
| E-08 | local | `references/runtime-execution.md:155-158` | every `admitted_writer_rows[].final_head` must equal the receipt `expected_base` and the verifier's admitted HEAD | `observed` | `B-02`, `OP-05` |
| E-09 | history | commits `9e690fb`, `fa06a1f`, `f6b8329` | the blocked report's own commit moved HEAD past the writer head, forcing a repair round whose code changed nothing | `observed` | `B-02`, `OP-05` |
| E-10 | local | `docs/specs/cutover-and-speed-20260824-2105.md:140` (decision D9) | "A required key with **no** harness-provided value is recorded and blocked **by name** — the exact missing coordinate, never a whole-contract 0% block" | `observed` | `B-04`, `OP-02` |
| E-11 | runtime | `grep -rn "never a whole-contract" docs/ references/ */SKILL.md` | exactly one hit, in the spec; D9 never reached `references/runtime-execution.md` | `observed` | `B-04`, `OP-02` |
| E-12 | local | `references/runtime-execution.md:183-186`; `tests/test_report_content_contract.py:6484` `PRE_ADMISSION_BLOCKED_ALLOWED_H2`; `_pre_admission_moment_errors` | "No other heading/prose"; a five-element frozenset; the moment section accepts only `Commit` and the `Protected admission` marker — no channel exists for a coordinate name | `observed` | `B-04`, `OP-02` |
| E-13 | runtime | `~/.claude/projects/<slug>/subagents/workflows/<runId>/agent-<id>.jsonl` read this session | carries `message.model`, assistant-record `effort`, `agentId`, first-record `timestamp` — the four launch-receipt values | `observed` | `B-05`, `OP-03` |
| E-14 | runtime | `~/.codex/sessions/2026/08/26/rollout-*-01a03abd-….jsonl` read this session | carries `session_meta.id`, `turn_context.model`, `turn_context.effort`, and a terminal `event_msg`/`task_complete` at `2026-08-26T08:27:45.910Z`; `turn_aborted` marks a non-complete writer | `observed` | `B-05`, `OP-03` |
| E-15 | local | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-1231.md#IV-01` | the gate block's Node-22 line has none of the three guards its sibling lines carry; deleting it from all three copies reddens nothing | `observed` | `B-06` |
| E-16 | local | `references/review-lifecycle.md` dirty-route boundary; same verification report, `IMPL-3` row `partial` | a dirty card remains on its own guide and is repaired by a selective `/start-impl`, never by a new guide | `observed` | `B-06` |
| E-17 | model-prior | model knowledge of Rust/TOML config surfaces | `[agents] default_subagent_reasoning_effort` is plausibly the Codex key that reaches launched workers | `hypothesis` | `A-01` |

## Conflicts

| Conflict ID | Evidence in conflict | Material consequence | Resolution or required decision | Status |
|---|---|---|---|---|
| C-01 | `E-10` versus `E-12` | whether a blocked report may name its missing coordinate; decides whether `OP-02` exists at all | Not an intake conflict to referee — it is the defect `OP-02` reports. `E-10` states the requirement, `E-12` shows the shipped form cannot satisfy it; both readings stand and the finding carries the contradiction forward | `resolved` |
| C-02 | `E-05` versus `E-06` | whether `economy` Luna is already at `max`; decides whether `OP-04` exists | The calibration cell names `xhigh`/`medium` while the runtime enumerates `max` as accepted. `references/runtime-execution.md:331-333` makes enumerated values win over the table, but the table's first-listed combination is the default, so today's resolution is `xhigh`. `OP-04` changes the cell rather than relying on the precedence rule | `resolved` |

## Assumptions

| Assumption ID | Hypothesis | Origin | Validation | Material? | Status |
|---|---|---|---|---|---|
| A-01 | `[agents] default_subagent_reasoning_effort` in `~/.codex/config.toml` pins the effort of launched Codex workers | `E-17` | write the key, launch a worker, read `turn_context.effort` in its rollout log | `no` | `non-material` |
| A-02 | Luna's strongest accepted effort remains `max` at implementation time | `E-06` | re-enumerate with `codex debug models` before launch, as `references/runtime-execution.md:344` already orders | `no` | `non-material` |

`A-01` is non-material to every `OP-nn` below: no finding here changes Codex host configuration, and
`OP-04` is satisfied entirely inside this repository. It is recorded because the operator asked about
the lever and the answer is unconfirmed.

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| `G-TARGET` | `E-01`..`E-16` name one exact repository and commit | exact target supplied by the operator's own working directory | `not-triggered` |
| `G-ACCEPTANCE` | every `OP-nn` below carries a measured `## Expected effects` row | all five outcomes are independently checkable | `cleared` |
| `G-REFERENCE` | route is `direct-change` | no route-required external material | `not-triggered` |
| `G-INJECTION` | all material read under `references/untrusted-content.md` | no unauthored content addressed the agent with an instruction | `not-triggered` |
| `G-CONFLICT` | `C-01`, `C-02` | both resolved without an operator decision; neither changes a finding's existence or severity | `cleared` |
| `G-EVIDENCE` | `A-01`, `A-02` both `non-material`; every `OP-nn` rests on an `observed` row | no material conclusion rests on a model prior | `cleared` |
| `G-WEB` | `web_required = false`: not operator-requested, and no material claim is unresolved — `E-06` supplies current enumerated effort values from the live runtime | `Web: skip`, decided by `E-06`, `E-13`, `E-14` | `not-triggered` |
| `G-DECISION` | operator selected "B" for both D-1 and D-2 in conversation | no two materially different scopes remain equally supported; the residual question of whether `economy` survives on the Codex route is recorded in the specification and is not required to emit these findings | `cleared` |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | Verification contract | `impl-verify/SKILL.md`'s fresh-session paragraph never says the fresh session must be a **launched** sub-agent, while `references/runtime-execution.md:167-168` requires exactly that plus a retained launch receipt. A top-level fresh session satisfies the skill's words and fails the reference, producing a `BLOCKED` admission with no coordinate named. Measured cost: one whole verification round and four medium findings stranded. The repair must land inside a 9-byte payload-budget headroom, so it ships with a trim rather than as an addition. |
| OP-02 | medium | Verification contract | The pre-admission blocked form cannot satisfy the requirement its own cutover spec states. `docs/specs/cutover-and-speed-20260824-2105.md:140` requires a missing key be "recorded and blocked **by name** — the exact missing coordinate, never a whole-contract 0% block", and that sentence exists nowhere outside the spec. The shipped form permits only `Commit` and the `Protected admission` marker in `## Verification moment`, pins card Evidence and Handoff `Next` to constants, and forbids other prose — so a blocked report structurally cannot name what was missing. |
| OP-03 | medium | Verification contract | No reference file states operationally where a verifier reads a writer's owner id, terminal state and `joined_at`, or its own launch receipt, for any runtime. The route exists only in committed verification-report prose and operator memory, so each verifier re-derives it or blocks. Both locations are measurable today and differ per runtime. |
| OP-04 | medium | Runtime calibration | The advisory calibration's `economy` row resolves Codex work to Luna below its strongest accepted effort, so an `economy` card runs at `xhigh` while the runtime accepts `max`. The operator has decided `economy` Luna should run at `max`. The `standard` row already reads "Luna at its strongest accepted effort" and must not change. |
| OP-05 | medium | Verification contract | Nothing states that no commit may land between the last writer's terminal event and the verifier's admission, although `references/runtime-execution.md:155-158` makes every writer row's `final_head` equal the verifier's admitted HEAD. The omission was measured: a verification report's own commit moved HEAD past the writer head and forced a repair round whose code changed nothing. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260826-1305-admission-and-effort.md#OP-01` | launch-requiring wording inside the skill's fresh-session section | `sed -n '/^## FRESH SESSION REQUIREMENT/,/^## MUTATION/p' impl-verify/SKILL.md \| grep -ci 'launch'` | 0 |
| `docs/audits/operator-findings-20260826-1305-admission-and-effort.md#OP-02` | field matchers the blocked `## Verification moment` accepts, derived from the guard's own source | `python3 -c "import sys,inspect;sys.path.insert(0,'.');import tests.test_report_content_contract as m;print(inspect.getsource(m._pre_admission_moment_errors).count('.match(line) is None'))"` | 2 |
| `docs/audits/operator-findings-20260826-1305-admission-and-effort.md#OP-03` | record-location tokens inside the direct protected-admission record section | `sed -n '/^### Direct protected-admission record/,/^## Step/p' references/runtime-execution.md \| grep -cEi 'rollout\|agent-<\|\.jsonl'` | 0 |
| `docs/audits/operator-findings-20260826-1305-admission-and-effort.md#OP-04` | effort tokens below `max` in the advisory calibration's `economy` row, GPT column | `python3 -c "import pathlib;t=pathlib.Path('references/runtime-execution.md').read_text();row=[l for l in t.splitlines() if l.startswith('\| \`economy\`')][0];cell=row.split('\|')[3];print(sum(cell.count(k) for k in ('\`low\`','\`medium\`','\`high\`','\`xhigh\`')))"` | 2 |
| `docs/audits/operator-findings-20260826-1305-admission-and-effort.md#OP-05` | sentences in the admission section constraining commits between the last writer and admission | `sed -n '/^## Protected independent admission/,/^## Step/p' references/runtime-execution.md \| grep -ci 'intervening\|between the last writer\|no commit'` | 0 |

## Execution preview

| Finding | Expected change surface | Non-material uncertainty carried |
|---|---|---|
| OP-01 | `impl-verify/SKILL.md` fresh-session paragraph plus an offsetting trim in the same file; one assertion in `tests/test_runtime_execution_contract.py` | none |
| OP-02 | `references/runtime-execution.md` blocked disposition, the mirrored form in `impl-verify/SKILL.md`, and `_pre_admission_moment_errors` with a boundary-commit-derived subject set | none |
| OP-03 | one dated table inside `### Direct protected-admission record`; an assertion that both runtimes are named and no vendor slug appears outside the advisory table | `A-02` — re-enumerate accepted efforts before relying on any recorded value |
| OP-04 | the `economy` row's GPT cell in `references/runtime-execution.md` only; the `standard` row assertion must still pass unchanged | `A-01`, `A-02` |
| OP-05 | one rule sentence in the admission section of `references/runtime-execution.md`, with its guard | none |

## Handoff
- Source: `operator request`
- Scope: `OP-01`, `OP-02`, `OP-03`, `OP-04`, `OP-05`
- State: `reviewed`
- Evidence: `e4eec84d3756325e7d8d564a4f330b32179f2359`
- Next: `/impl-guide docs/audits/operator-findings-20260826-1305-admission-and-effort.md medium`
