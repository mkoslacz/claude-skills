# Operator findings — delivery authoring waste

**Toolkit version:** 10.0.0
**Generated:** 2026-08-25 09:57:59 +0200
**Source:** Operator observation during the cutover round of 2026-08-25, watching a fresh verifier
run: first that the staged-report gate "sprawdza o wiele za wiele", then that a mandatory table's
shape should not have to be reconstructed by each agent, then that the agent "za log odpala". Each
was measured before promotion; one of the three hypotheses was disproved by that measurement and is
recorded as disproved rather than dropped.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`
**Base:** `74491b6`
**Route:** `direct-change` — the subject is this repository's own delivery skills and contract
tests, and every figure below is a current-tree measurement.

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ⚠️ medium | a cell rule that only the failure message states | **The `—` form for a declared green control is documented nowhere an author reads.** `## Probe results`'s `Reddened (set difference)` cell must be `—` when a green control reddened nothing, but both delivery skills document only the seven columns, the verdict vocabulary and "never the spec's predicted" — never the `—` form. Its sole statement is the assertion message at `tests/test_runtime_execution_contract.py:6101-6104`, which an author sees only after failing. **Two independent actors hit it in one session**: the orchestrator on the CR-01 implementation report (`PROBE-02`, wrote "none — empty set difference, which is this probe's declared green control") and the fresh verifier of the cutover round on its own report. The tested-and-rejected hypothesis is recorded so it is not re-derived: the template is **not** missing and is **not** mis-copied — the verifier's header is byte-identical to the documented one, seven columns, same words. A scaffold would have prevented neither failure. Add the sentence to the caption in both delivery skills, beside the rules already there. |
| OP-02 | ⚠️ medium | agents busy-poll their own background jobs | **A launched agent spends most of its tool budget asking whether a job has finished.** The delivery skills correctly tell an agent to background a long command — the harness kills a foreground command at ten minutes — but never say how to *wait*, so agents re-`tail` the log in a tight loop. Measured on the cutover round's fresh verifier: **267 of 406 tool calls, 65%, were log polls, median gap 4.6 s, 231 of them under 10 s apart.** Each poll is a full model turn, so the cost is tokens and latency, and it scales with how slow the host is — the same run's gate iterations were 3-4x slower than baseline under unrelated host load, multiplying the polling with them. The busy-wait does not slow the child; it inflates the agent. Replace "poll the log" with the blocking form the harness already supports (one call that returns when the condition is true), in the same place the backgrounding instruction already lives, in both delivery skills. |
| OP-03 | ⚠️ medium | a corpus sweep priced per round, useful per rule change | **The report-corpus contracts re-assert over the whole immutable corpus on every staged-report gate, to validate the one new report a round produces.** Measured: `tracked_markdown_records()` returns **837** records; `NamedModelInReportsTests` asserts over **176** post-rule subjects; the whole cutover round changed **4** `docs/**/*.md` files and added **1** report. Committed reports are immutable, so those 176 cannot have changed since they passed. The sweep is not waste — the **rule and parser** live in the test module and change every round, and the floors exist to catch a parser that silently stops matching — but the cost is paid per round while the benefit arrives per rule-or-parser change. Gate the sweep on ancestry since the rule's own boundary commit, retaining the full sweep when the rule module itself changed. **Any repair must keep the floors load-bearing**; removing them removes the parser-drift detection that is the sweep's real product, which would be a worse outcome than the cost it saves. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md#OP-01` | Statements of the `—` green-control form in the two delivery skills that document the probe table. | `grep -c 'green control' impl-verify/SKILL.md start-impl/SKILL.md` | `0` in both |
| `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md#OP-02` | Share of a launched delivery agent's tool calls that only re-read a log, and the median gap between them. | Parse the agent's own transcript under `~/.claude/projects/<slug>/subagents/workflows/<runId>/agent-*.jsonl`, count `tool_use` records whose Bash command matches a read of a `*.log`, divide by all `tool_use` records, and take the inter-arrival median. | `267 of 406` = 65%, median gap `4.6 s` |
| `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md#OP-03` | Records the corpus helper sweeps, against the post-rule subjects one rule asserts over and the reports a round actually adds. | `python3 -c "import sys;sys.path.insert(0,'.');from tests.contract_support import tracked_markdown_records;print(len(list(tracked_markdown_records())))"` and `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_report_content_contract as C;p,_=C.tracked_report_corpus(C.TIER_RULE_COMMIT);print(len(p))"` | `837` swept, `176` asserted, for `1` new report |

## Handoff

- Source: `operator observation of 2026-08-25, measured before promotion; the scope gate this raised was answered `include` by the operator in conversation`
- Scope: `OP-01`, `OP-02`, `OP-03`
- State: `reviewed`
- Evidence: `74491b6`; the `—` form absent from both delivery skills with two independent actors having hit it in one session; 267 of 406 verifier tool calls being log polls at a 4.6 s median; 837 records swept and 176 subjects asserted to validate 1 new report
- Next: `/impl-guide docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md medium --runtime-profile promoted`
