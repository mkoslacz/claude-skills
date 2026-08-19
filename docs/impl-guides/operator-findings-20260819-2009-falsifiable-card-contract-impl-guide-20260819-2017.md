# Implementation Guide — a card point that must be able to produce a red test

**Toolkit version:** 9.0.0
**Source:** `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md`
**Generated:** 2026-08-19 20:17:00
**Severity filter:** low
**Start profile:** default

## Triage notes

All six findings clear the `low` filter and all six become cards. None is proposed for rejection and
none is `landed`: nothing in this repository has done any of this work.

**Cycle count for the subject — the Step 1.7 gate does not fire, and the reason matters.** No prior
finding in this repository names the card's `Edge cases` or `Test scenarios` sections as the defect
surface (`grep -rlE '"Test scenarios"|#### Test scenarios|Edge cases.*card' docs/audits/*.md` →
nothing outside the source report itself). The adjacent hits are a different subject in the same
*class*: the revert probe's own non-inertness, and individual guards measured unable to fail. Both
converged. That is exactly why this repair is small — **the mechanism's shape already exists and
only its default is wrong.** A subject at zero prior cycles gets its cards.

**This guide's own cards are written in the shape `IMPL-01` introduces.** Every `#### Edge cases`
and `#### Test scenarios` bullet below states an observable claim, not a circumstance, so each one
can be turned into a test that dies. A guide adding this rule while breaking it would be its own
first counterexample.

**Byte room.** `IMPL-28` raised the per-file target to 33,000 B one commit before this guide, which
leaves `impl-guide` 3,136 B, `start-impl` 3,028 B and `impl-verify` 3,030 B of headroom, and the
`delivery` family 10,748 B. The repair fits without a trim. That is luck of ordering, not design —
record the real delta anyway.

**The constraint that outranks brevity here.** The rule against assertions that cannot fail must not
itself become a rule that cannot fail. Every card below owes a *visible* failure mode: a missing
row, an unexecuted measurement, or a bullet with no named mutation, readable by a third party from
the artifact alone. `IMPL-07` is where that stops being an intention.

## Card index

| Card | Source | Workstream | Wave | Tier |
|---|---|---|---|---|
| IMPL-01 | `#OP-01` | A — the card template | 2 | high |
| IMPL-02 | `#OP-02` | B — the mandatory card walk | 2 | high |
| IMPL-03 | `#OP-03` | C — verification samples | 2 | high |
| IMPL-04 | `#OP-04` | D — what a green ratchet does not prove | 1 | standard |
| IMPL-05 | `#OP-05` | C — verification samples | 2 | high |
| IMPL-06 | `#OP-06` | E — probe selection | 1 | standard |
| IMPL-07 | all six | F — the guards | 3 | high |

---

### IMPL-01: A card point states a claim, not a circumstance

**Source:** `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md#OP-01`
**Severity/Priority:** ❌ critical
**Workstream:** A — the card template
**Wave:** 2
**Reasoning tier:** high

#### Context
The card template prompts `- [What happens when...]` under `#### Edge cases` and
`- **Unit:** [inputs, expected outputs]` under `#### Test scenarios`. Neither asks for anything that
can be contradicted, and every downstream skill inherits the result. "What happens when the list is
empty" is a circumstance; "an empty list renders a sentence instead of blank space" is a claim, and
a test can die on it. This card creates the shape `IMPL-02` and `IMPL-03` then measure against.

#### What to do
1. Rewrite both placeholders so each asks for an observable claim — what must be true, stated so it
   can be contradicted — rather than a situation to consider.
2. Add one short rule beside them: a point from which no red test can be constructed is a defect of
   the **plan**, not of the implementation. Name where such a point is reported (`start-impl`'s
   `## Deviations from plan`), so the obligation has an owner rather than a sentiment.
3. Do not add a checklist item. The planner does not yet know the code and cannot name the
   falsifying change; requiring one here would be unmeetable and would train planners to write
   something unfalsifiable to satisfy it.

#### Scope
- Files: `impl-guide/SKILL.md`

#### Definition of Done
- [ ] Both placeholders prompt for a claim; a reader cannot satisfy either with a bare situation
- [ ] The plan-defect rule names `start-impl`'s deviations section as where such a point surfaces
- [ ] `python3 tools/skill_payload_budget.py` exits 0 and `impl-guide/SKILL.md` stays under target
- [ ] The net byte delta on `impl-guide/SKILL.md` is recorded, and the `delivery` family re-measured
- [ ] Existing tests pass

#### Edge cases
- A card whose point genuinely has no test — a documentation-only change — is stated as such in the point itself and is not silently dropped: the template's rule admits "not testable, and why" as a legal point, so the honest case has a spelling and does not have to be disguised as a claim.
- A planner copying the old prompt from an immutable committed guide still produces a circumstance; the template is the only surface this card can change, and the rule text says so rather than implying retroactive reach.

#### Test scenarios
- **Unit:** scanning the template's two list regions for a bullet naming a falsifiable claim returns a non-empty set, where it returns `[]` today.
- **Integration:** a card written from the new template yields at least one point `IMPL-02`'s walk can name a falsifying change for; a card written from the old one yields none.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-07

---

### IMPL-02: The card walk is mandatory, and it is a measurement

**Source:** `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md#OP-02`
**Severity/Priority:** ❌ critical
**Workstream:** B — the mandatory card walk
**Wave:** 2
**Reasoning tier:** high

#### Context
`redden` occurs once in the whole of `## HOW TO IMPLEMENT A CARD`, inside a step that fires only
where a DoD names a revert probe. Whether falsifiability is checked is therefore a property of the
planner, and the measurement says planners do not: 10 mentions across one guide's 24 cards, 1 across
the next guide's 29, 0 across the third's 19 — and 28 measured probes in the round whose planner
typed it in against zero in the round whose planner did not.

#### What to do
1. Add a mandatory step to `## HOW TO IMPLEMENT A CARD`: for every bullet of both card lists, record
   the test name, the exact product change that reddens it, **and the result of actually applying
   that change**. The third element is the whole point — a prediction is what the current probe spec
   already allows and what four verification rounds elsewhere failed to catch.
2. Add the matching table to `## REPORT FORMAT`, one row per bullet, with the applied result as its
   own cell. Reuse the existing probe vocabulary rather than minting a second one.
3. State the two disposals explicitly: a bullet whose falsifying change cannot be named goes to
   `## Deviations from plan`, never into the table as satisfied; a bullet held by two independent
   mechanisms and therefore unfalsifiable by any single change is recorded as *cited, not covered*.
4. Keep it short. A long step is skimmed, which is one of the reasons this rule kept dying.

#### Scope
- Files: `start-impl/SKILL.md`

#### Definition of Done
- [ ] The step is inside `## HOW TO IMPLEMENT A CARD` and applies to every card, with no opt-in branch
- [ ] It demands the applied result, not a prediction, and says so in words a skimmer cannot misread
- [ ] `## REPORT FORMAT` carries the table, one row per bullet, with the applied result in its own cell
- [ ] Both disposals are named: unnameable → deviations; unfalsifiable-by-one-change → cited, not covered
- [ ] `python3 tools/skill_payload_budget.py` exits 0 and `start-impl/SKILL.md` stays under target
- [ ] The net byte delta is recorded and the `delivery` family re-measured
- [ ] Existing tests pass — `verifier_whole_tree_claim()` requires the string `run whole, every time` to occur exactly once in `impl-verify/SKILL.md` and separately verbatim in `start-impl/SKILL.md`; it raises rather than fails

#### Edge cases
- A card with zero bullets in both lists produces an empty table rather than a missing section, so the reader can tell "nothing to walk" from "walk not done" — those two are indistinguishable today and that is the defect one level up.
- A bullet covered by an existing test needs no new test but still needs the applied mutation result, so an inherited green test cannot pass as evidence it checks the bullet.

#### Test scenarios
- **Unit:** the count of falsifiability obligations inside `## HOW TO IMPLEMENT A CARD` rises above 1, and the obligation reached is unconditional rather than guarded by "where a DoD names".
- **Integration:** a report whose card-walk table omits a row for a card bullet is distinguishable from one whose card had no bullets, by reading the report alone.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-07

---

### IMPL-03: Verification asks whether a test can fail, and samples to find out

**Source:** `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md#OP-03`
**Severity/Priority:** ❌ critical
**Workstream:** C — verification samples
**Wave:** 2
**Reasoning tier:** high

#### Context
All four bullets of `#### 2c. Tests` check presence or a passing run. A test that exists, passes and
cannot fail satisfies every one of them — the shape that flowed past four consecutive verification
rounds in the reporting repository. Existence checked one round later is still existence checked.
The managed revert probe already gives verification the mechanism; nothing requires it to run one.

#### What to do
1. Replace 2c's existence bullets with a sampling obligation: take a sample of the card's
   assertions, apply a mutation, confirm the sampled tests redden, restore the tree, and record all
   four parts. Use the managed probe CLI already documented in this skill rather than a hand-rolled
   driver.
2. Say what an unrecorded sample means — it is a skipped sample, not a passed one — so the absence
   is readable rather than assumed benign.
3. State how the sample size is chosen and that it is recorded, so a sample of zero is visible.
4. Keep the passing-run check; it is still necessary. It is sufficiency that is being removed.

#### Scope
- Files: `impl-verify/SKILL.md`

#### Definition of Done
- [ ] 2c asks whether a sampled test can fail, and the four recorded parts are named: sample, mutation, reddened set, restoration
- [ ] An unrecorded sample is stated to be a skipped one
- [ ] The sample size rule is stated and a zero sample is visible in the report rather than implicit
- [ ] The verification report format carries the sample's evidence
- [ ] `python3 tools/skill_payload_budget.py` exits 0 and `impl-verify/SKILL.md` stays under target
- [ ] Existing tests pass — `ReMeasurementScopeGuardTests` pins two full sentences verbatim in both `impl-verify/SKILL.md` and `review-cycle/SKILL.md`, and `test_selective_pass_never_scopes_the_global_checks` slices this file at `## REPORT FORMAT` and requires its fragments inside that slice

#### Edge cases
- A card whose change is documentation-only has no assertion to mutate; the report records a zero sample with that reason, so "nothing to sample" reads differently from "did not sample".
- A mutation that reddens nothing is a finding about the test, not a failed verification step, and 2c says which — otherwise a verifier facing an inert guard has no legal outcome and will round it up to a pass.

#### Test scenarios
- **Unit:** the bullets under `#### 2c. Tests` include at least one asking whether a test can fail, where today all four ask only whether one exists or passes.
- **Integration:** a verification report with no recorded sample is distinguishable from one with a recorded zero sample, by reading the report alone.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-07

---

### IMPL-04: State what a source-scoped coverage floor cannot see

**Source:** `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md#OP-04`
**Severity/Priority:** ⚠️ medium
**Workstream:** D — what a green ratchet does not prove
**Wave:** 1
**Reasoning tier:** standard

#### Context
All four coverage floors are `--include=` on a source path and none includes a test path. A dead
assertion in a test body therefore cannot move any of them, which is the reported reason a defect
flowed four rounds beside a ratchet reading 100%. This is a property of what coverage measures, not
a misconfiguration: the harm is reading the green as a stronger claim than it makes.

#### What to do
1. Add one short sentence beside the documented gate block saying coverage answers "was this line
   executed" and never "would anything notice if it stopped working", so a green ratchet stops being
   read as evidence of a live assertion.
2. Do **not** change any floor or add a test-path include. Widening the include would make the
   number worse, not better — test files are executed by definition.
3. The gate command block itself is mirrored byte-identically in `CLAUDE.md`, `AGENTS.md` and
   `README.md` and a test requires that; put the sentence in the surrounding prose, which already
   differs per document, and keep the block untouched.

#### Scope
- Files: `CLAUDE.md`, `AGENTS.md`, `README.md`

#### Definition of Done
- [ ] Each of the three documents states the limit in its own prose, outside the mirrored gate block
- [ ] `test_every_documented_gate_block_copy_is_identical` still passes — the block is byte-identical and unedited
- [ ] No coverage floor value changed
- [ ] Existing tests pass

#### Edge cases
- A reader who finds the sentence but not the gate block still learns the limit, because the sentence names what coverage measures rather than pointing at the block.

#### Test scenarios
- **Unit:** searching the gate region of each of the three documents for a statement of the limit returns a hit in all three, where it returns none today.
- **Integration:** the four mirrored copies of the gate command block remain byte-identical after the edit.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-07

---

### IMPL-05: Where a skill suggests a test command, say how to read its output

**Source:** `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md#OP-05`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — verification samples
**Wave:** 2
**Reasoning tier:** high

#### Context
`impl-verify` and `learn-project` suggest running a suite; no skill says how to read the result.
Reading a build's output from a live pipe interleaves stdout and splits result lines mid-token, so a
`grep` for a failure marker reports a clean run that in fact failed. The reporting repository hit
exactly this as a **false negative on a falsifiability probe** — the worst place for it, because it
makes a dead assertion look alive.

#### What to do
1. Beside each suggested test command, say to redirect output to a file and then read the exit code
   and the failure block from that file — never to grep a live pipe.
2. Keep it next to the suggestion. A general note elsewhere is not read by the person following the
   command, which is the only person who can hit this.

#### Scope
- Files: `impl-verify/SKILL.md`, `learn-project/SKILL.md`

#### Definition of Done
- [ ] Both skills that suggest a test command state the redirect-then-read rule beside the suggestion
- [ ] The rule names the exit code and the failure block as what to read, not a marker to grep
- [ ] `python3 tools/skill_payload_budget.py` exits 0
- [ ] Existing tests pass

#### Edge cases
- A runner whose output is already a file needs no redirect, and the rule says the reading part still applies, so the honest case is not forced through a pointless redirect.

#### Test scenarios
- **Unit:** the set of skills suggesting a test command and also stating the redirect-then-read rule equals the set suggesting one, where it is empty today.
- **Integration:** the rule sits within the same section as the command it governs, not in a distant note.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-07

---

### IMPL-06: Batched mutations must target disjoint assertions

**Source:** `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md#OP-06`
**Severity/Priority:** 💡 low
**Workstream:** E — probe selection
**Wave:** 1
**Reasoning tier:** standard

#### Context
`tools/probe_runner.py` runs specs in batches by design, and nothing anywhere warns that two
mutations in one batch can hit the same test. The reporting repository records a cycle where exactly
that happened and only an isolated re-run settled which mutation was doing the work — so a batch can
return a confident verdict about the wrong mutation.

#### What to do
1. Where the revert probe is specified in `references/review-lifecycle.md`, state the selection
   rule: mutations batched together target disjoint assertions.
2. State the resolution for an ambiguous attribution — re-run the mutation alone — rather than
   reasoning about which one must have caused the red.

#### Scope
- Files: `references/review-lifecycle.md`

#### Definition of Done
- [ ] The probe specification section states the disjointness rule and the isolated re-run resolution
- [ ] The net byte delta is recorded and every family that reads this file is re-measured; this file is on four families' mandatory paths
- [ ] Existing tests pass

#### Edge cases
- A batch of one mutation is trivially disjoint and the rule does not force a ceremony on it.

#### Test scenarios
- **Unit:** searching the probe specification region for the disjointness rule returns a hit, where it returns none today.
- **Integration:** the family maxima that read this file stay under their ceilings after the addition.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-07

---

### IMPL-07: The guards, and a probe for each

**Source:** `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md#OP-01`, `#OP-02`, `#OP-03`, `#OP-04`, `#OP-05`, `#OP-06`
**Severity/Priority:** ❌ critical
**Workstream:** F — the guards
**Wave:** 3
**Reasoning tier:** high

#### Context
This is the card that keeps the round honest. Five prose cards add obligations; without a derived
guard each one is a sentence that cannot fail, which is the defect this delivery exists to end, one
level up. The operator's constraint is explicit: there must be an observable way in which the
requirement itself fails.

#### What to do
1. Add one new contract module, `tests/test_falsifiable_card_contract.py`, holding one guard per
   obligation. Derive every subject set — the skills that suggest a test command, the bullets in the
   template's list regions, the bullets under 2c — never a literal list, per this repository's
   standing convention.
2. Every guard is proven non-inert by a revert probe run through the mandated
   `references/scratch_workspace.py run-probes` CLI: specify the target, the byte-exact payload, the
   command, and record the runner's own reddened set. A guard shipped without a probe is the exact
   thing this delivery forbids.
3. Assert invariants and floors, never counts a growing corpus can outgrow.

#### Scope
- Files: `tests/test_falsifiable_card_contract.py`
- New files: `tests/test_falsifiable_card_contract.py`

#### Definition of Done
- [ ] One guard per obligation from IMPL-01 … IMPL-06, each deriving its subject set rather than listing it
- [ ] Each guard has a revert probe run through the managed CLI, with the runner's own reddened set recorded — not the spec's prediction
- [ ] Every probe verdict is `match`, or is a declared `green-control` with the reason it cannot redden anything
- [ ] No assertion is a bare count over a set that grows with the corpus
- [ ] The full Python gate block and the Node gate block are green on Node 22
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` passes

#### Edge cases
- A guard that no single mutation can redden is recorded as a declared green control with its reason, not quietly dropped — that is the disposal IMPL-02 defines for the same situation one level down, and using the same word in both places is deliberate.
- A probe whose mutation also reddens a neighbouring guard is re-run alone before its reddened set is recorded, per IMPL-06.

#### Test scenarios
- **Unit:** each guard reddens under its own probe and stays green under the others', so the set difference names that guard alone.
- **Integration:** reverting any one of the five prose changes reddens exactly the guard that covers it, and reverting none leaves the module green.

#### Dependencies
- Blocked by: IMPL-01, IMPL-02, IMPL-03, IMPL-04, IMPL-05, IMPL-06
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| A card point stated as a falsifiable claim | IMPL-01 | `impl-guide/SKILL.md` | IMPL-02, IMPL-03, IMPL-07 |
| The mandatory card walk, measured rather than predicted | IMPL-02 | `start-impl/SKILL.md` | IMPL-03, IMPL-07 |
| Verification sampling for falsifiability | IMPL-03 | `impl-verify/SKILL.md` | IMPL-07 |
| `cited, not covered` as a legal disposal | IMPL-02 | `start-impl/SKILL.md` | IMPL-07 |

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
Guide execution waves are composed by tier and start profile — one combination per wave, cheapest
first — then split by file ownership inside each wave. All waves remain inside this guide's initial
`/start-impl` attempt; no wave alone consumes or increments `delivery_round`. Each agent below owns
exactly the files listed for it; no path is owned by two agents in the same wave, and no agent line
carries a tier range.

### Guide execution wave 1 — `standard` (parallel)
- **Agent 1 — Workstream D: what a green ratchet does not prove** — IMPL-04 — files: `CLAUDE.md`, `AGENTS.md`, `README.md` — complexity: S — reasoning: standard
- **Agent 2 — Workstream E: probe selection** — IMPL-06 — files: `references/review-lifecycle.md` — complexity: S — reasoning: standard

### Guide execution wave 2 — `high` (parallel; after wave 1)
- **Agent 3 — Workstream A: the card template** — IMPL-01 — files: `impl-guide/SKILL.md` — complexity: M — reasoning: high
- **Agent 4 — Workstream B: the mandatory card walk** — IMPL-02 — files: `start-impl/SKILL.md` — complexity: M — reasoning: high
- **Agent 5 — Workstream C: verification samples** — IMPL-03, IMPL-05 — files: `impl-verify/SKILL.md`, `learn-project/SKILL.md` — complexity: M — reasoning: high

### Guide execution wave 3 (sequential) — the guards
- **Agent 6 — Workstream F: the guards** — IMPL-07 — files: `tests/test_falsifiable_card_contract.py` — complexity: L — reasoning: high
- One new contract module guarding all six obligations, each proven non-inert by its own managed revert probe; then both gate blocks whole, in both languages, on Node 22.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|---|---|---|---|---|---|---|
| 1 | 2 | 2 | S | standard | default | none |
| 2 | 3 | 4 | M | high | default | wave 1 |
| 3 | 1 sequential | 1 | L | high | default | wave 2 |

Every wave is single-tier; no wave keeps a mixed bundle, so no uplift line is owed.

**Ownership note the executor must respect.** `impl-verify/SKILL.md` is edited by one agent for two
cards (`IMPL-03`, `IMPL-05`) and by nobody else. `references/review-lifecycle.md` is edited in wave 1
and by no later wave, so the byte cascade it feeds is measured once, before the wave-2 files move.
No card outside wave 3 creates or edits a test module.

## Handoff
- Source: `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md`
- Scope: `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md#OP-01`, `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md#OP-02`, `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md#OP-03`, `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md#OP-04`, `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md#OP-05`, `docs/audits/operator-findings-20260819-2009-falsifiable-card-contract.md#OP-06`
- State: `planned`
- Evidence: `7a23863`; all six defect surfaces re-measured against the current tree rather than inherited from the reporting repository's line numbers; the Step 1.7 cycle count for this subject is zero, with the adjacent converged subjects named; per-file headroom 3,136 / 3,028 / 3,030 B and `delivery` family headroom 10,748 B measured at plan time
- Next: `/start-impl docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017.md`
