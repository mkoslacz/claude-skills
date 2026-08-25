# Implementation Guide — admissible effect readings, and a gate terminator that routes

**Toolkit version:** 10.0.0
**Source:** `docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md`, `docs/audits/outcome-review-operator-findings-20260825-0957-delivery-authoring-waste-20260825-1418.md`
**Generated:** 2026-08-25 15:35:48 +0200
**Severity filter:** medium
**Start profile:** promoted
**Goal doc:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260825-0023.md`

Four cards for the four `EFF-nn` rows the two outcome reviews emitted. The operator answered the
ledger's gate on 2026-08-25 with **A** on both halves: treat `OP-04` as not closed and repair it
prospectively, and re-emit the three inadmissible observables.

**Short filename on purpose.** `CLAUDE.md` records that long chained report names exhaust
filesystem component limits after several re-plans; the two sources are named in full above and in
every card's `**Source:**`.

**One rule governs all four cards: never edit a closed finding in place.** Every EFF says so
explicitly — *"Never a retroactive edit of the closed finding"*, *"Never edit `OP-03` in place"*.
A corrected observable is **re-emitted** into a new durable, executable form; the immutable rows stay
exactly as they were measured.

---

### IMPL-01: A gate terminator is a BLOCKED terminal state, and says so

**Source:** `docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md#EFF-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — the operator surface
**Wave:** 1
**Reasoning tier:** high

#### Context
`OP-04` shipped the rule that a terminal `BLOCKED` ends the driven turn by producing the `guide-me`
walkthrough in the reply and copying it into the ledger naming `guide-me` by path. Its **first real
test failed, on this cycle's own ledger**: `docs/impl-guides/review-cycle-delivery-20260825-0023-ledger-20260825-1433.md`
terminated at `gate`, carried the question, the options and their costs — and did **not** name
`guide-me`. The walkthrough reached the operator only because the operator invoked `/guide-me`
himself. Root cause is a reading, not a mechanism: the integrator treated terminator `gate` as
something other than `BLOCKED`, while `review-cycle/SKILL.md`'s own terminator table already says a
fired gate ends the run `BLOCKED` with the exact question and complete handover. The ledger is
immutable and `itself never appended to again`, so this repair is prospective by construction.

#### Reading at guide time
The restricted ledger command recorded at `docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md#EFF-02` — post-boundary ledgers recording a blocked
state, against those naming `guide-me`. Value at guide time: **1 recording BLOCKED, 0 naming
`guide-me`** (at emission it was `0 of 0`, an empty denominator).

#### What to do
1. In `review-cycle/SKILL.md`, state plainly that **every one of the four terminators other than
   `floor met` — `stall`, `bound` and `gate` — is a `BLOCKED` terminal state**, and that each
   therefore owes the `guide-me` walkthrough in the reply and the `guide-me` path in the ledger.
   The terminator table already implies it; the failure shows implication is not enough.
2. Add a contract test asserting that the skill states it — the same shape the repository already
   uses for a rule about what a document says.
3. **Byte discipline.** `review-cycle/SKILL.md` is 32,886 B with **114 B** of margin to the 33,000 B
   per-file target, and it sits on the `delivery` mandatory path whose maximum is
   `impl-verify/SKILL.md`. Pay for the addition in the same file, and re-derive the binding family
   with the CLAUDE.md one-liner before and after.
4. Do **not** touch the committed ledger, and do not write a second one for the same terminator.

#### Scope
- Files: `review-cycle/SKILL.md`, one contract test module under `tests/`
- New files: none required
- Dependencies: none

#### Definition of Done
- [ ] `review-cycle/SKILL.md` states that `stall`, `bound` and `gate` are each a `BLOCKED` terminal
      state owing the walkthrough and the `guide-me` path.
- [ ] A contract test asserts it and reddens when the statement is removed.
- [ ] `review-cycle/SKILL.md` is at or below 33,000 B and `tools/skill_payload_budget.py` exits 0.
- [ ] No family ceiling rises; the recorded maximum matches a live remeasure byte-exactly.
- [ ] The whole published quality block, both languages, is green.

#### Edge cases
- Removing the statement from `review-cycle/SKILL.md` reddens the new contract test.
- A terminator of `floor met` is **not** covered by the rule and the text says which three are.
- The addition does not push `review-cycle/SKILL.md` past 33,000 B.
- The committed ledger is unchanged; `git log --oneline -1 -- <ledger>` still names its original commit.

#### Test scenarios
- **Unit:** the contract test passes on the amended file and fails on a fixture with the statement
  deleted.
- **Integration:** `tools/skill_payload_budget.py` exits 0 and the mandatory-path derivation is
  unchanged or lower.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-02: Make the git-process reading survive the suite's own entry point

**Source:** `docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md#EFF-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — admissible readings
**Wave:** 1
**Reasoning tier:** high

#### Context
The recorded `Read how` for the git-process observable says to put a counting directory first on
`PATH`. On the delivered tree it returns **0** — a non-measurement that against a 2,950 emission
reads as a total elimination, indistinguishable from a perfect fix. `IMPL-06` of the cutover round
made `tests/__init__.py` prepend its own shim unless the leading `PATH` entry satisfies
`inherited_git_shim()`. The adapted recipe reads **672**.

#### Reading at guide time
Recorded recipe: **0** (inadmissible, a non-measurement). Adapted recipe — a directory whose
basename starts `plumbrule-suite-git-`, holding `git` as an executable symlink to a counting
wrapper, with the log written outside it: **672**, `Ran 38 tests`, `OK`. Target `≤ 1,000`.

#### What to do
1. Make the corrected reading **durable and executable**, not prose in a report: the recommendation
   offers two shapes — name the two conditions `inherited_git_shim()` checks, or count in-process
   rather than through `PATH`. Prefer the in-process counter if it is simpler, because it cannot be
   displaced by a future entry-point change at all.
2. State the module's **test count beside the process count**, as the recommendation requires: the
   same package cut `tests/test_context_packet.py` from 56 to 38 tests, so a process count alone
   cannot separate fewer spawns from fewer tests.
3. Do not edit `…-cutover-and-speed.md#OP-03` or its expected-effect row.

#### Scope
- Files: a durable reader under `tools/` or `tests/`, and its test
- New files: permitted — name it in the report
- Dependencies: none

#### Definition of Done
- [ ] The corrected reading is executable from the repository and returns a number in the same units
      as the emission, with the module's test count beside it.
- [ ] Running it on the current tree reports at most `1,000` git processes and states the test count.
- [ ] The reading cannot silently return `0` when nothing was counted — an uncounted run is an error,
      not a zero.
- [ ] The closed finding and its expected-effect row are unchanged.
- [ ] The whole published quality block, both languages, is green.

#### Edge cases
- A run where the counter is displaced or never invoked reports an error, never `0`.
- The reported process count changes when the number of tests changes, and the test count printed
  beside it makes that visible.
- The original `OP-03` row is byte-identical to its committed form.

#### Test scenarios
- **Unit:** an uncounted run raises or reports an explicit failure rather than returning zero.
- **Integration:** the reader run against the current tree reports ≤1,000 processes and the module's
  test count.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-03: Re-emit the cost-receipt reading as the predicate the implementation ships

**Source:** `docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md#EFF-03`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — admissible readings
**Wave:** 2
**Reasoning tier:** standard
**Starting profile:** promoted

#### Context
The recorded `Read how` is a **case-sensitive whole-file substring sweep** for `prompt/context byte`,
while the delivered label is `**Prompt/context bytes**`. Run verbatim it reports omissions that are
not omissions, and it also counts any file that merely quotes the string in a table cell — which is
how the pre-package census drifted from `15 of 15` to `15 of 16` by self-contamination. The shipped
predicate already gets this right and is the corrected observable.

#### Reading at guide time
Recorded recipe on post-boundary reports: **4 of 5** omitting — a false negative. Shipped predicate
`cost_vector_defect(cost_vector_field(text))` over ancestry-gated `Cost vector` field-bullet
carriers: **0 of 4**. Re-measured by the integrator at HEAD with the shipped predicate: **0 of 7**.

#### What to do
1. Make the shipped predicate the **executable, documented reading** for this observable — it is
   case-insensitive, matches the field bullet rather than the whole file, and requires a byte-unit
   number after the dimension.
2. Keep it in one place, so a future `outcome-review` reads the predicate rather than re-deriving a
   substring sweep.
3. Never a retroactive edit of `…-cutover-and-speed.md#OP-05` or its row.

#### Scope
- Files: the module that already owns `cost_vector_defect` / `cost_vector_field`, plus a durable
  documented invocation
- New files: none required
- Dependencies: none

#### Definition of Done
- [ ] The corrected reading is executable and returns `0 of N` on the current tree.
- [ ] It does **not** count a file that merely quotes the dimension in a table cell — demonstrate with
      a fixture that quotes it.
- [ ] It is case-insensitive — demonstrate with `Prompt/context bytes` and `prompt/context byte`.
- [ ] The closed finding and its expected-effect row are unchanged.
- [ ] The whole published quality block, both languages, is green.

#### Edge cases
- A report whose `Cost vector` bullet states a byte number passes regardless of the label's case.
- A report that quotes the dimension in prose, without a `Cost vector` field bullet carrying it, is
  not a subject.
- A report whose bullet names the dimension and states no number fails.

#### Test scenarios
- **Unit:** three fixtures — capitalised label, quoting-only, dimension-without-number — yield pass,
  non-subject and defect respectively.
- **Integration:** the reading over the ancestry-gated corpus reports `0 of N` at HEAD.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-04: Re-emit the corpus reading against the set the assertion actually uses

**Source:** `docs/audits/outcome-review-operator-findings-20260825-0957-delivery-authoring-waste-20260825-1418.md#EFF-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — admissible readings
**Wave:** 2
**Reasoning tier:** standard
**Starting profile:** promoted

#### Context
The recorded `Read how` reads `tracked_report_corpus(TIER_RULE_COMMIT)` — the **ungated** corpus —
while its `Observable` names "the post-rule subjects one rule asserts over". `IMPL-05` of the
previous round added the gate on top and deliberately left the ungated set intact, because the two
floors read it. Run verbatim the row therefore reports a **regression that did not happen**: the
ungated counts rose from 837/176 to 842/178 while the delivered effect was 176 → 2. A false negative
indistinguishable from a real regression — the mirror of the false pass in `IMPL-02`'s subject, and
the reason this card and that one are the same finding wearing two faces.

#### Reading at guide time
Recorded commands: **842 / 178**, both higher than emission — reads as a regression. Composed as the
live assertion composes it, `len(narrow_to_unsettled(post, settled_report_paths()))`: the delivered
effect is **176 → 2**, with both floors still asserted over 169 reports and 165 tier rows.

#### What to do
1. Make the corrected reading executable against the **gated** set, composed the way the live
   assertion composes it.
2. **Retain the ungated count and both floors as a second, separate row** — the recommendation is
   explicit that the parser-drift alarm must stay visible. A single number that hides the floors is
   a worse artifact than the defective row it replaces.
3. Never edit `…-delivery-authoring-waste.md#OP-03` in place.

#### Scope
- Files: the module that owns `narrow_to_unsettled` / `settled_report_paths`, plus a durable
  documented invocation
- New files: none required
- Dependencies: none

#### Definition of Done
- [ ] The corrected reading reports the gated subject count for the current tree.
- [ ] A second, separate reading reports the ungated count and both floor values.
- [ ] Blinding the parser still fires a floor under the gated reading — demonstrate it.
- [ ] The closed finding and its expected-effect row are unchanged.
- [ ] The whole published quality block, both languages, is green.

#### Edge cases
- The gated reading falls when a round settles subjects; the ungated reading does not.
- A blinded field parser fires `POST_RULE_REPORT_FLOOR` and blinded resolution predicates fire
  `POST_RULE_TIER_ROW_FLOOR`, under the gated reading as under the ungated one.
- The two readings are reported as two values, never collapsed into one.

#### Test scenarios
- **Unit:** the gated and ungated readings differ on the current tree and agree on every subject
  added since the boundary.
- **Integration:** a mutation that blinds the parser reddens a floor while the gated count is in use.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`. The
resolved launch call carries per-agent model and effort selectors, so distinct tier/profile pairs run
as separate agents inside one wave. Each agent owns exactly the files listed for it. All waves sit
inside this guide's first `/start-impl` attempt, which with its fresh verify forms one delivery
round — the third of five.

Cards run **sequentially** rather than in the two parallel waves the file ownership would allow: the
host has carried load averages between 10 and 320 from unrelated work all session, and IMPL-02's
reading is a process count that a concurrent test run would corrupt.

### Guide execution wave 1
- **Agent 1 — Workstream A: the operator surface** — IMPL-01 — files: `review-cycle/SKILL.md`, one contract test module — complexity: M — reasoning: high
- **Agent 2 — Workstream B: admissible readings** — IMPL-02 — files: a durable git-spawn reader and its test — complexity: M — reasoning: high

### Guide execution wave 2 (after wave 1)
- **Agent 3 — Workstream B: admissible readings** — IMPL-03 — files: the cost-vector predicate's module and its documented invocation — complexity: S — reasoning: standard — starting profile: promoted
- **Agent 4 — Workstream B: admissible readings** — IMPL-04 — files: the corpus predicate's module and its documented invocation — complexity: S — reasoning: standard — starting profile: promoted

### Guide execution wave 3 (sequential) — integration
- Run the whole published quality block in **both** languages, re-read each card's corrected reading,
  record before and after, and commit.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|---|---|---|---|---|---|---|
| 1 | 2 | IMPL-01, IMPL-02 | M | high | default | none |
| 2 | 2 | IMPL-03, IMPL-04 | S | standard | promoted | wave 1 |
| 3 | 1 sequential | integration | M | high | default | wave 2 |

## Handoff

- Source: `docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md`, `docs/audits/outcome-review-operator-findings-20260825-0957-delivery-authoring-waste-20260825-1418.md`
- Scope: `docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md#EFF-01`, `docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md#EFF-02`, `docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md#EFF-03`, `docs/audits/outcome-review-operator-findings-20260825-0957-delivery-authoring-waste-20260825-1418.md#EFF-01`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md`
