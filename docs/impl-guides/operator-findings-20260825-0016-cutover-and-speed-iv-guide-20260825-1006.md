# Implementation Guide — IV-01, the IMPL-03 residue, and three measured authoring wastes

**Toolkit version:** 10.0.0
**Source:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-verify-report-20260825-0916.md`, `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md`
**Generated:** 2026-08-25 10:06:22 +0200
**Severity filter:** medium
**Start profile:** promoted
**Goal doc:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260825-0023.md`

A re-plan inside the same cycle, batching everything that remains rather than spending a round per
subject. Two sources: the verification report that emitted `IV-01` and left `IMPL-03` `partial`,
and the operator-findings report promoted after the operator answered the scope gate `include`.

The batching is deliberate and costed: a fresh verification is ~55-65 min and ~300-450k tokens and
is unavoidable for closure, while re-planning costs ~1h20. Three separate rounds would have bought
two extra verifications — about two hours and 800k tokens — for no additional evidence.

---

### IMPL-01: Make the route-plan tests assert why a plan is refused, not merely that it is

**Source:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-verify-report-20260825-0916.md#IV-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — refusal identity
**Wave:** 1
**Reasoning tier:** high

#### Context
`tests/test_review_route_plan.py` asserts *that* a plan is refused and never *why*. Measured by the
verifier as a green control: deleting `_safe_path`'s `.git`/`..` containment branch leaves all 34
tests green, empty reddened set. Containment then rests on a downstream **availability** check —
confirmed by driving the mutated planner and reading back `source '../src/safe.py' is unavailable`.
A containment guard whose removal changes no test outcome is a guard nothing holds.

#### Reading at guide time
The verifier's own measurement: delete the containment branch in `_safe_path`, run
`python3 -m unittest tests.test_review_route_plan`, and record the reddened set.
Value at emission: **empty reddened set, 34 tests green** — a green control, i.e. an assertion gap.

#### What to do
1. Assert the **reason**, not just the refusal: a traversal or `.git` path must be refused *by the
   containment branch*, with its own message, distinguishable from the availability message.
2. Keep the existing refusal assertions; this adds discrimination, it does not replace coverage.
3. Prove the new assertion is non-inert by re-running the same mutation: deleting the containment
   branch must now redden a named test.

#### Scope
- Files: `tests/test_review_route_plan.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Deleting `_safe_path`'s containment branch reddens at least one named test.
- [ ] The containment refusal and the availability refusal are asserted separately and cannot
      satisfy each other.
- [ ] `python3 -m unittest tests.test_review_route_plan` passes.
- [ ] The whole published quality block, both languages, is green.

#### Edge cases
- A `..` traversal is refused with the containment message, not the availability message.
- A path inside `.git` is refused with the containment message.
- A genuinely missing but well-formed source is still refused with the availability message.

#### Test scenarios
- **Unit:** a traversal source yields the containment reason; a missing source yields the
  availability reason; neither message can stand in for the other.
- **Integration:** the mutation that was a green control at emission now reddens a named test.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-02: Remove the retired-route instructions from impl-verify/SKILL.md

**Source:** `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-02`, `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-04`, `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md#OP-01`
**Severity/Priority:** ❌ critical
**Workstream:** B — the delivery skills
**Wave:** 2
**Reasoning tier:** high

#### Context
This is the residue that left `IMPL-03` `partial`. `impl-verify/SKILL.md:198-200` still instructs
`Only \`grouping_route: candidate-grouped-v3\` with valid \`evidence_plan\` groups` and
`uses full-singleton before allocation`, and `:207` names `full-singleton` again — all three
retired by the cutover. The verifier **measured** it rather than reading it: a spec written exactly
as that file instructs exits `1` with `grouping_route is retired; a top-level evidence_plan selects
grouped execution and 'candidate-grouped-v3' names no route`. `start-impl/SKILL.md` carries zero
occurrences and is already correct — the same card fixed it there and missed here.

#### Reading at guide time
The census command recorded in
`docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-04` reads `0` for
`references/*.py` + `tools/*.py`. The residue is in Markdown, which that census does not cover, so
the reading for this card is:
`grep -c 'grouping_route\|candidate-grouped-v3\|full-singleton' impl-verify/SKILL.md` —
**value at guide time: 4** (lines 198, 200 ×2, 207); `start-impl/SKILL.md` reads **0**.

#### What to do
1. Rewrite the grouping sentences to the surviving contract: a valid top-level `evidence_plan`
   selects grouped execution; there is no `grouping_route` key and no named route; a
   statically-invalid plan refuses before allocation rather than degrading.
2. Mirror the wording `start-impl/SKILL.md` already uses where the two overlap, so the two delivery
   skills do not drift again.
3. **Byte discipline:** `impl-verify/SKILL.md` is the `delivery` family maximum. Re-derive the
   binding family with the CLAUDE.md one-liner before and after, and re-record
   `measured_max_bytes` in the same commit if it moves — the fixture compares it byte-exactly.
   Headroom at guide time is 14,832 B (122,168 against a 137,000 ceiling), so no ceiling may rise.

#### Scope
- Files: `impl-verify/SKILL.md`, `tests/fixtures/skill-behaviour/context-budget.json`,
  `tests/test_skill_behaviour.py` (only if the recorded receipt must follow the maximum)
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `grep -c 'grouping_route\|candidate-grouped-v3\|full-singleton' impl-verify/SKILL.md` prints `0`.
- [ ] A probe spec written exactly as the amended file instructs is **accepted**, not refused —
      demonstrate it by running one.
- [ ] No family ceiling rises; the recorded maximum matches a live remeasure byte-exactly.
- [ ] The whole published quality block, both languages, is green.

#### Edge cases
- A spec following the amended instructions runs; the one following the old instructions still
  refuses, naming `grouping_route` as retired.
- `start-impl/SKILL.md` and `impl-verify/SKILL.md` describe grouping in mutually consistent terms.
- The `delivery` family maximum after the edit is still below 137,000 B.

#### Test scenarios
- **Unit:** the amended instructions produce an accepted spec; the retired key still refuses.
- **Integration:** `tests.test_skill_behaviour` and `tests.test_runtime_execution_contract` pass with
  the fixture re-recorded if the maximum moved.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-03, IMPL-04 (same files)

---

### IMPL-03: Document the `—` form for a declared green control

**Source:** `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — the delivery skills
**Wave:** 3
**Reasoning tier:** standard
**Starting profile:** promoted

#### Context
`## Probe results`'s `Reddened (set difference)` cell must be `—` when a declared green control
reddened nothing. Both delivery skills document the seven columns, the verdict vocabulary and that
`Reddened` is this run's set difference "never the spec's predicted" — and never the `—` form. Its
only statement is the assertion message at `tests/test_runtime_execution_contract.py:6101-6104`,
which an author sees only after failing. **Two independent actors hit it in one session.** The
disproved hypothesis is recorded so nobody rebuilds the wrong fix: the template is not missing and
was not mis-copied — the verifier's header is byte-identical to the documented one, seven columns,
same words. A scaffold would have prevented neither failure; one sentence prevents both.

#### Reading at guide time
`grep -c 'green control' impl-verify/SKILL.md start-impl/SKILL.md` — value at emission: `0` in both.

#### What to do
1. Add one sentence to the caption under the probe table in **both** delivery skills, beside the
   rules already there: a declared green control writes `—` in `Reddened`, because an empty set
   difference has no test names to list and a word such as "none" reads as a count.
2. Put it where the author is already looking — the caption, not a separate section.
3. Byte discipline as in IMPL-02: re-derive the binding family before and after; the addition is
   small but `impl-verify/SKILL.md` is the `delivery` maximum.

#### Scope
- Files: `impl-verify/SKILL.md`, `start-impl/SKILL.md`,
  `tests/fixtures/skill-behaviour/context-budget.json` (only if a maximum moves)
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `grep -c 'green control' impl-verify/SKILL.md start-impl/SKILL.md` is non-zero in both.
- [ ] The sentence states the `—` form and why a count is wrong there.
- [ ] No family ceiling rises; the recorded maximum matches a live remeasure byte-exactly.
- [ ] The whole published quality block, both languages, is green.

#### Edge cases
- The two delivery skills state the rule in mutually consistent terms.
- A row whose verdict is `green-control` and whose `Reddened` cell reads `none` still fails
  `rows_recording_a_count`; the documentation changes what an author knows, not what the gate accepts.
- The addition does not push `delivery` past its ceiling.

#### Test scenarios
- **Unit:** the keyword reading is non-zero in both files.
- **Integration:** `tests.test_runtime_execution_contract` passes, and a report whose green-control
  row writes `—` passes the same check that rejects `none`.

#### Dependencies
- Blocked by: IMPL-02
- Blocks: nothing

---

### IMPL-04: Tell agents how to wait, not only to background

**Source:** `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md#OP-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — the delivery skills
**Wave:** 3
**Reasoning tier:** standard
**Starting profile:** promoted

#### Context
The delivery skills correctly tell an agent to background a long command — the harness kills a
foreground command at ten minutes — but never say how to wait, so agents re-`tail` the log in a
tight loop. Measured on the cutover round's fresh verifier: **267 of 406 tool calls, 65%, were log
polls, median gap 4.6 s, 231 of them under 10 s apart.** Each poll is a full model turn, so the cost
is tokens and latency, and it scales with host slowness. The busy-wait does not slow the child; it
inflates the agent.

#### Reading at guide time
Parse a launched delivery agent's own transcript under
`~/.claude/projects/<slug>/subagents/workflows/<runId>/agent-*.jsonl`, count `tool_use` records
whose Bash command matches a read of a `*.log`, divide by all `tool_use` records, and take the
inter-arrival median. Value at emission: **267 of 406 = 65%, median gap 4.6 s**.

#### What to do
1. In both delivery skills, beside the existing backgrounding instruction, replace "poll the log"
   with the blocking form: one call that returns when the condition is true — an `until` loop on a
   completion marker, or a single wait on the job — rather than repeated reads.
2. Say why, in one clause: each poll is a model turn, so a 4-second cadence spends the agent's
   budget, not the machine's.
3. Keep it to a sentence; this is guidance an author acts on, not a new mechanism.

#### Scope
- Files: `impl-verify/SKILL.md`, `start-impl/SKILL.md`,
  `tests/fixtures/skill-behaviour/context-budget.json` (only if a maximum moves)
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Both delivery skills state the blocking wait beside the backgrounding instruction.
- [ ] Neither still tells an author merely to "poll" without saying how.
- [ ] No family ceiling rises; the recorded maximum matches a live remeasure byte-exactly.
- [ ] The whole published quality block, both languages, is green.

#### Edge cases
- The guidance keeps the ten-minute foreground limit intact — it changes how to wait, not whether to
  background.
- A bound-kill is still not a gate failure, and the skills still say so.
- The wording does not name a tool the harness may not expose; it states the shape.

#### Test scenarios
- **Unit:** both files contain the blocking-wait guidance beside the backgrounding rule.
- **Integration:** the skill payload budget and the mandatory-path derivation stay green after the
  addition.

#### Dependencies
- Blocked by: IMPL-02
- Blocks: nothing

---

### IMPL-05: Gate the report-corpus sweep on what actually changed

**Source:** `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md#OP-03`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — corpus economics
**Wave:** 1
**Reasoning tier:** high

#### Context
The report-corpus contracts re-assert over the whole immutable corpus on every staged-report gate to
validate the one report a round adds. Measured: `tracked_markdown_records()` returns **837**
records; `NamedModelInReportsTests` asserts over **176** post-rule subjects; the cutover round
changed **4** `docs/**/*.md` files and added **1** report. Committed reports are immutable, so those
176 cannot have changed since they passed. **The sweep is not waste** — the rule and parser live in
the test module and change every round, and the floors exist to catch a parser that silently stops
matching. The defect is the pricing: cost per round, benefit per rule-or-parser change.

#### Reading at guide time
`python3 -c "import sys;sys.path.insert(0,'.');from tests.contract_support import tracked_markdown_records;print(len(list(tracked_markdown_records())))"`
and
`python3 -c "import sys;sys.path.insert(0,'.');import tests.test_report_content_contract as C;p,_=C.tracked_report_corpus(C.TIER_RULE_COMMIT);print(len(p))"`
— value at emission: **837** swept, **176** asserted, for **1** new report.

#### What to do
1. Gate the per-subject assertion on ancestry since the rule's own boundary commit, so a round pays
   for what it added rather than for the whole corpus.
2. **Retain the full sweep when the rule module itself changed** — that is the case the sweep exists
   for, and it is the only case where re-reading immutable subjects can find something.
3. **The floors stay load-bearing.** `POST_RULE_REPORT_FLOOR` and `POST_RULE_TIER_ROW_FLOOR` assert
   that the parser still matches; a change that makes them trivially satisfiable removes the sweep's
   real product and is worse than the cost it saves. If you cannot keep them meaningful under the
   gating, say so and stop — an honest `blocked` with that measurement is the right ending.

#### Scope
- Files: `tests/test_report_content_contract.py`, `tests/contract_support.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A round that adds one report asserts over materially fewer subjects than 176, measured before
      and after.
- [ ] Changing the rule module still triggers the full sweep, demonstrated.
- [ ] The floors still fail when the parser is made to match nothing — demonstrate with a mutation.
- [ ] The whole published quality block, both languages, is green.

#### Edge cases
- A report added since the boundary is still asserted over; one older is not.
- Editing the rule module restores the full sweep in the same run.
- Making the parser match nothing still fails a floor, gated or not.

#### Test scenarios
- **Unit:** the subject set for an unchanged corpus is smaller than the ungated one, and the gated
  and ungated sets agree on every subject added since the boundary.
- **Integration:** a mutation that blinds the parser reddens a floor under the gated sweep.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`. The
resolved launch call carries per-agent model and effort selectors, so distinct tier/profile pairs run
as separate agents inside one wave and create no tier-only boundary. Each agent owns exactly the
files listed for it; no path is owned by two agents in the same wave. All waves sit inside this
guide's first `/start-impl` attempt, which with its fresh verify forms one delivery round.

`impl-verify/SKILL.md` is owned by three cards (IMPL-02, IMPL-03, IMPL-04) and is the `delivery`
family maximum, so those three are one workstream in wave order, never parallel.

### Guide execution wave 1 — independent test work (parallel)
- **Agent 1 — Workstream A: refusal identity** — IMPL-01 — files: `tests/test_review_route_plan.py` — complexity: S — reasoning: high
- **Agent 2 — Workstream C: corpus economics** — IMPL-05 — files: `tests/test_report_content_contract.py`, `tests/contract_support.py` — complexity: L — reasoning: high

### Guide execution wave 2 — the residue that left IMPL-03 partial (after wave 1)
- **Agent 3 — Workstream B: the delivery skills** — IMPL-02 — files: `impl-verify/SKILL.md`, `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` — complexity: M — reasoning: high

### Guide execution wave 3 — authoring guidance (after wave 2)
- **Agent 3 — Workstream B: the delivery skills** — IMPL-03, IMPL-04 — files: `impl-verify/SKILL.md`, `start-impl/SKILL.md`, `tests/fixtures/skill-behaviour/context-budget.json` — complexity: S — reasoning: standard — starting profile: promoted

### Guide execution wave 4 (sequential) — integration
- Run the whole published quality block in **both** languages, re-measure every source finding's
  observable with its exact `Read how`, record before and after, and commit.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|---|---|---|---|---|---|---|
| 1 | 2 | IMPL-01, IMPL-05 | S/L | high | default | none |
| 2 | 1 | IMPL-02 | M | high | default | wave 1 |
| 3 | 1 | IMPL-03, IMPL-04 | S | standard | promoted | wave 2 |
| 4 | 1 sequential | integration | M | high | default | wave 3 |

## Handoff

- Source: `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-verify-report-20260825-0916.md`, `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md`
- Scope: `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-verify-report-20260825-0916.md#IV-01`, `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-02`, `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-04`, `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md#OP-01`, `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md#OP-01`, `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md#OP-02`, `docs/audits/operator-findings-20260825-0957-delivery-authoring-waste.md#OP-03`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md`
