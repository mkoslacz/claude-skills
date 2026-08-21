# Implementation Guide — make Cycle A's measured delivery contracts readable again

**Toolkit version:** 10.0.0
**Source:** `docs/audits/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441.md`
**Previous attempt:** `docs/impl-guides/session-learnings-impl-guide-20260819-1620.md`
**Generated:** 2026-08-21 15:30:27 +0200
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md`
**First guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-2235.md`

## Scope and prior-cycle check

Each subject has exactly one prior delivery cycle; the rehydrated delivery-round number
(`7 of 12`) is parent-cycle accounting, not seven prior cycles of any individual subject.

| Subject | Prior cycle changed | What that cycle emitted afterwards |
|---|---|---|
| EFF-01 / OP-06 | IMPL-16 made the `landed` tail-cell producer explicit in `references/review-lifecycle.md` and added its derived contract. | The verifier marked IMPL-16 `verified`; this outcome emitted EFF-01 because the published reader still returned false. |
| EFF-02 / OP-09 | IMPL-07 made planner tier boundaries conditional on launch-selector granularity and added planner/adapter contracts. | The verifier marked IMPL-07 `verified`; this outcome emitted EFF-02 because its old bounded reader reached no current section. |
| EFF-03 / OP-10 | IMPL-13 made Step 2c re-measure implementation-report claims and added claim/evidence contracts. | The verifier marked IMPL-13 `verified`; this outcome emitted EFF-03 because its historical phrase did not match the live wording. |
| EFF-04 / OP-11 | IMPL-08 added host facts to the launch brief and its workspace-mode contract. | The verifier marked IMPL-08 `verified`; this outcome emitted EFF-04 because the reader's closing boundary no longer exists. |

No subject reaches the Step 1.7 non-convergence gate.

Three findings are reader-contract drift rather than missing policy: the current prose already
expresses the intended meaning, but a published immutable reader no longer recognizes its
boundary or vocabulary. This guide restores stable, test-owned reader-compatible wording without
duplicating the underlying policy. EFF-04 is different: the reader is genuinely not executable
because its closing boundary disappeared.

### IMPL-01: Make the `landed` producer readable in its sole normative home

**Source:** `docs/audits/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441.md#EFF-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — lifecycle decision contract
**Wave:** 1
**Reasoning tier:** high

#### Context

`references/review-lifecycle.md` already assigns the three `landed` tail cells to the pass that
judges the finding, but the published outcome reader accepts only `same pass`, `in the pass`,
`who judges`, or `at the moment` within the first 1,200 characters after the anchored decision
paragraph. It therefore still returns false even though the rule is semantically present. The
repair is wording plus a derived contract test, not a new decision workflow or a change to
`finding_guard.py`.

#### Reading at guide time

`python3 -c "import pathlib;lc=pathlib.Path('references/review-lifecycle.md').read_text(encoding='utf-8');i=lc.index('closes a finding no card planned');print('landed paragraph names the judging pass:', any(s in lc[i:i+1200] for s in ('same pass','in the pass','who judges','at the moment')))"`

Measured at emission: `landed paragraph names the judging pass: False`

#### What to do

1. Keep the `landed` rule under its existing second `## Finding decisions` anchor as the sole
   normative home; make the producer sentence contain one stable phrase the published reader can
   evaluate, without creating a later-pass fallback.
2. Extend the existing derived `LandedDecisionContractTests` rather than creating a second prose
   oracle: it must execute or faithfully derive the published bounded reader and fail if the
   compatible producer phrase moves outside the anchored decision unit.
3. Keep the current one-home, SHA provenance, and contradictory-fallback protections active.

#### Scope

- Files: `references/review-lifecycle.md`, `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The published EFF-01 `Read how` command returns `landed paragraph names the judging pass: True`.
- [ ] The exact anchored `landed` list item still makes one pass produce all three tail cells and
  rejects a later pass that leaves them blank.
- [ ] A derived regression fails when the compatible producer phrase is removed, relocated past
  the list-item boundary, or paired with a contradictory later-pass fallback.
- [ ] The lifecycle mandatory-path budget stays valid; remeasure the owning family only if the
  net source bytes require it.
- [ ] Existing tests pass.

#### Edge cases

- Moving the producer sentence into an ordinary paragraph after the list item makes the derived
  reader and contract test fail.
- A sentence that permits a later pass to invent tail cells makes the contradiction test fail.

#### Test scenarios

- **Unit:** mutate the compatible producer phrase out of the anchored item; the derived landed
  contract test reddens while the restored source is green.
- **Integration:** run the exact published EFF-01 reader after the contract tests; it prints true
  and the one-home sweep still names only `references/review-lifecycle.md`.

#### Dependencies

- Blocked by: none
- Blocks: none

### IMPL-02: Preserve the published per-agent wave-reading boundary

**Source:** `docs/audits/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441.md#EFF-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — planner and verifier reader contracts
**Wave:** 1
**Reasoning tier:** high

#### Context

The live Step 4 policy already says per-agent selectors keep independently owned tier/profile
pairs in one guide-execution wave. The immutable outcome reader, however, bounds its search from
`1. **Group the cards by` to `2. **Split each guide`; those headings were renamed, so it sees an
empty range and reports zero. Restore a structural boundary that expresses the actual ownership-
first policy; do not add a competing tier policy or weaken the session-wide fallback.

#### Reading at guide time

`awk '/^1\. \*\*Group the cards by/,/^2\. \*\*Split each guide/{n+=gsub(/per-agent/,"&")} END{print n+0}' impl-guide/SKILL.md`

Measured at emission: `0`

#### What to do

1. Give the current ownership/dependency-first and selector-granularity steps stable compatible
   headings so the published bounded reader reaches the existing per-agent rule.
2. Preserve the complete current distinction: file ownership/dependencies define workstreams;
   per-agent model and reasoning-effort selectors use separate agents in the same wave; only one
   session-wide tier creates a tier-only wave boundary.
3. Extend `ExecutionPlanTierTests` to derive the bounded reader from the owning planner text and
   prove both the positive per-agent and negative session-wide branches.

#### Scope

- Files: `impl-guide/SKILL.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The exact EFF-02 `awk` command returns a positive count without matching prose outside Step 4.
- [ ] The planner still puts file ownership/dependencies before launch-selector tier handling.
- [ ] The session-wide selector case still creates a separate wave; the per-agent case does not.
- [ ] A regression reddens if either compatible boundary heading or the per-agent clause is removed.
- [ ] `impl-guide/SKILL.md` remains within its payload budget and existing tests pass.

#### Edge cases

- A `per-agent` occurrence outside the bounded Step 4 region does not make the published reader pass.
- Replacing the per-agent rule with a session-wide rule reddens the planner/adapter contract.

#### Test scenarios

- **Unit:** remove the per-agent clause from the bounded planner region; the derived reader test fails.
- **Integration:** run the exact EFF-02 `awk` command and the planner/adapter consistency tests;
  both directions of selector granularity remain explicit.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-03, IMPL-04

### IMPL-03: Align verifier claim evidence wording with its published reader

**Source:** `docs/audits/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441.md#EFF-03`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — planner and verifier reader contracts
**Wave:** 1
**Reasoning tier:** high

#### Context

`impl-verify` correctly treats the implementation report as a claim set to re-measure, but its
current sentence says `Run its readings yourself`, while the preserved outcome reader recognizes
`run the readings yourself`, `your measurement is the finding`, or `never evidence that`. Make
the verification instruction readable by that public observable without diluting its independent-
measurement rule or turning report content into evidence.

#### Reading at guide time

`python3 -c "import pathlib;print('impl-verify states the report is a claim to re-measure:', any(p in pathlib.Path('impl-verify/SKILL.md').read_text(encoding='utf-8') for p in ('your measurement is the finding','run the readings yourself','never evidence that')))"`

Measured at emission: `impl-verify states the report is a claim to re-measure: False`

#### What to do

1. Adjust only the Step 2c claim/evidence instruction so it keeps the existing meaning and contains
   a stable phrase accepted by the source reader.
2. Update the existing runtime contract constant/derivation rather than maintaining a second,
   hand-copied policy sentence.
3. Keep the untrusted-content boundary and the rule that a verifier re-runs readings independent;
   this card does not alter report staging, falsifiability sampling, or global gates.

#### Scope

- Files: `impl-verify/SKILL.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: IMPL-02

#### Definition of Done

- [ ] The exact EFF-03 `Read how` command prints true.
- [ ] Step 2c still says that the implementation report is a claim set to re-measure, readings are
  run by the verifier, and a disagreeing measurement is the finding.
- [ ] The regression derives its assertion from the Step 2c block and reddens for removal or a
  wording change that makes the published reader false.
- [ ] `impl-verify/SKILL.md` remains within its payload budget and existing tests pass.

#### Edge cases

- Treating the report as accepted evidence instead of a claim reddens the verifier contract test.
- A compatible phrase outside Step 2c does not satisfy the derived Step 2c assertion.

#### Test scenarios

- **Unit:** mutate the Step 2c reader-compatible phrase to an unrecognized equivalent; the
  verifier claim/evidence test and published reader fail.
- **Integration:** run the exact EFF-03 command with the runtime-execution contract module; it
  confirms the same independence rule used by a fresh verifier.

#### Dependencies

- Blocked by: IMPL-02
- Blocks: none

### IMPL-04: Restore a stable launch-brief boundary for host facts

**Source:** `docs/audits/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441.md#EFF-04`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — planner and verifier reader contracts
**Wave:** 1
**Reasoning tier:** high

#### Context

The host-fact launch bullet exists, but the published reader slices from `**Launch one agent per
workstream**` to `3. **Verify each workspace`. The former is still present and the latter was
renamed, so the command raises `ValueError` rather than measuring the brief. Re-establish the
stable closing boundary on the real pre-launch workspace verification step; do not create an empty
compatibility section or move the host-fact bullet out of the launch brief. The immutable reader
counts source-level `\n - ` list items, so the real brief items must retain that compatible
Markdown prefix; an end anchor paired with a zero count is not a measurement.

#### Reading at guide time

`python3 -c "import pathlib;t=pathlib.Path('start-impl/SKILL.md').read_text(encoding='utf-8');b=t[t.index('**Launch one agent per workstream**'):t.index('3. **Verify each workspace')];print('launch-brief items:', b.count(chr(10)+' - '), 'names any host execution fact:', any(p in b for p in ('PATH','wall clock','node_modules','interpreter','timeout','minutes')))"`

Measured at emission: `not read — exit 1: ValueError: substring not found`

#### What to do

1. Make the existing pre-launch workspace verification item the stable, semantically truthful
   `3. **Verify each workspace` boundary while retaining its separate shared/sequential and
   isolated-workspace behavior.
2. Keep the host-facts bullet inside the launch brief and preserve its three facts: toolchain on
   `PATH`, realistic gate duration, and an explicit timeout above the harness default.
3. Keep every real launch-brief item in the reader-compatible `\n - ` form, then add a runtime
   contract regression that runs the exact reader and proves its item count is positive and its
   host predicate true. It must fail if the end boundary vanishes, a compatible item prefix is
   replaced with a zero-count indentation, or host facts move outside the bounded brief.

#### Scope

- Files: `start-impl/SKILL.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: IMPL-02

#### Definition of Done

- [ ] The exact EFF-04 reader exits zero, reports a positive launch-brief item count, and reports
  a true host-fact predicate.
- [ ] The closing boundary names real pre-launch verification behavior, not a compatibility-only
  marker.
- [ ] The bounded reader fails if its end boundary is removed or if all host facts are moved outside
  the agent brief.
- [ ] `start-impl/SKILL.md` remains within its payload budget and existing tests pass.

#### Edge cases

- An isolated workspace retains post-launch own-HEAD verification while the shared/sequential path
  retains pre-launch verification.
- A host-fact phrase elsewhere in the skill does not make the bounded launch-brief test pass.
- A closing boundary plus zero reader-compatible launch items fails rather than passing vacuously.

#### Test scenarios

- **Unit:** remove the stable end boundary; the exact source-reader regression fails rather than
  returning an unmeasured success.
- **Unit:** replace the launch brief's compatible list prefix so the immutable count is zero; the
  same regression fails.
- **Integration:** run the EFF-04 reader and the workspace-mode contract suite; the brief remains
  bounded and the mode split stays intact.

#### Dependencies

- Blocked by: IMPL-02
- Blocks: none

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Reader-compatible semantic boundary | IMPL-01 | `references/review-lifecycle.md` | outcome readers and `LandedDecisionContractTests` |
| Published-reader regression | IMPL-02 | `tests/test_runtime_execution_contract.py` | IMPL-02, IMPL-03, IMPL-04 |

## Execution plan

Runtime and workspace mode are resolved at execution time through
`references/runtime-execution.md`. Workstream A and workstream B own disjoint files and both use
the high tier, so this plan does not create a tier-only boundary. Workstream B keeps IMPL-02–04
together because all three modify `tests/test_runtime_execution_contract.py`.

### Guide execution wave 1 — contract repairs

- **Agent 1 — Workstream A: lifecycle decision contract** — IMPL-01 — files:
  `references/review-lifecycle.md`, `tests/test_report_content_contract.py` — complexity: S —
  reasoning: high
- **Agent 2 — Workstream B: planner and verifier reader contracts** — IMPL-02, IMPL-03, IMPL-04 —
  files: `impl-guide/SKILL.md`, `impl-verify/SKILL.md`, `start-impl/SKILL.md`,
  `tests/test_runtime_execution_contract.py` — complexity: M — reasoning: high

### Guide execution wave 2 (sequential) — Integration

- Reconcile the two disjoint workstreams, run their combined contract suites, check all three
  payload budgets, and make the single mandatory-path remeasurement only if a real byte change
  requires it.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|---|---:|---:|---|---|---|---|
| 1 | 2 | 4 | S/M | high | default | none |
| 2 | 1 sequential | integration | S | high | default | wave 1 |

## Handoff

- Source: `docs/audits/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441.md`, `docs/impl-guides/session-learnings-impl-guide-20260819-1620.md`
- Scope: `docs/audits/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441.md#EFF-01`, `docs/audits/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441.md#EFF-02`, `docs/audits/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441.md#EFF-03`, `docs/audits/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441.md#EFF-04`
- State: `planned`
- Evidence: `276fb0bed7f96bcc4346de5275b0e87c2da67392`; exact current readers re-run during planning
- Next: `/start-impl docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md`
