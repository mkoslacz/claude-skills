# Implementation Guide — merged review v1 (the 0837-round residue)

**Source report:** `docs/audits/merged-review-v1.md`
**Generated:** 2026-08-04 11:08:49
**Severity filter:** `medium` — `❌ crit.` + `⚠️ med.` become cards
**Toolkit version:** 5.10.0
**Base commit:** `da9fb09` — *docs: bounded delivery cycle plan for the 0837-round residue*
**Cycle plan:** `docs/impl-guides/review-cycle-delivery-20260804-1057.md`, iteration 1

## What this guide delivers

Four cards over three findings. `OP-01` closes the rule hole that produced a defective tier row;
`OP-02` and `IV-01` are two instances of the class the round kept reproducing — text that ships with
no guard at all — and each gets a falsifiable assertion in the same card that writes the rule.
`IMPL-4` is the round's integration.

The source is a presentation-only merge. Every card below binds to the **original** report ref, never
to a merge row.

## Scope

| Source ref | Severity | Disposition |
|---|---|---|
| `docs/audits/operator-findings-20260804-1033.md#OP-01` | ⚠️ med. | `IMPL-1` |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-01` | ⚠️ med. | `IMPL-2` |
| `docs/audits/operator-findings-20260804-1033.md#OP-02` | ⚠️ med. | `IMPL-3` |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-02` | 💡 low | below the filter — stays open, unplanned, **not** proposed for rejection |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-03` | 💡 low | below the filter — stays open, unplanned, and separately budget-blocked |

### Triage

**No rejection is proposed.** All three findings clearing the `medium` filter are worth doing, so no
`## Finding decisions` row is owed and no operator confirmation is requested by this guide. `IV-02`
and `IV-03` are excluded by the filter itself, which means they stay open and **unproposed** — they
are not a silent drop and they are not a rejection.

### Persisting recurrences

`finding_guard.py open` at `da9fb09` lists exactly the five refs above and nothing else. `OP-02`,
`IV-01` and `IV-02` share a defect class with `…-verify-report-20260804-0030.md#IV-01`, `#IV-03` and
`#IV-05`, but all three of those are closed by verification, so no card carries an extra `**Source:**`
ref for them.

## Boundary

Three things this guide deliberately does not do.

- **No card edits `references/review-lifecycle.md`.** `OP-01`'s own recommendation argues its rule
  into `references/runtime-execution.md` precisely to avoid that file, and `IV-03` — the one finding
  that must land there — is below the filter. The cycle plan's `review`-family ceiling gate is
  therefore **live but not fired**; if any card's chosen location moves into that file, stop and
  raise the gate rather than spending the 316 B.
- **No card touches `version.txt` or `CHANGELOG.md`.** The version bump is an operator gate raised at
  the end of the round, by `IMPL-4`, as a question — never as an edit.
- **No effort vocabulary is added anywhere.** `references/runtime-execution.md:51` deliberately
  carries no list of accepted effort values; a stale list silently downgrades work.

---

## Workstream A — The rule hole and the unguarded skill

### IMPL-1: The ask branch has no answer for an off-scale reply

**Source:** `docs/audits/operator-findings-20260804-1033.md#OP-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — The rule hole and the unguarded skill
**Reasoning tier:** standard

#### Context

`references/runtime-execution.md` tells the orchestrator to **ask the operator** for the live session
effort when it cannot be observed (`:78-79`, and `:102` "resolve it at run time or ask"). It never
says what to do when the answer that comes back is not a value the chosen launch call's effort
parameter accepts. The one measured run asked, received a session-mode name, and — having no branch
for that case — wrote the raw answer into the effort half and left the model half as a description
("the model this session runs on"). That row is at
`docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-impl-report-20260804-1017.md:14`,
committed and immutable; this card fixes the rule, not the row.

`grep -cin "off-scale\|not a value the chosen call\|outside that enumerated set" references/runtime-execution.md`
returns `0` today. The adapter already has the right shape for this elsewhere — an unmappable tier
"degrades to the strongest available option and the degradation is recorded" — so this is extending
an existing treatment to a case it does not currently reach, not inventing one.

#### What to do

1. In `references/runtime-execution.md`, extend the ask branch (the inherited-effort bullet and/or
   the *Where a mapping is genuinely unknown* rule — pick the one home that reads naturally and do
   not restate it in the other) with the off-scale case:
   - an operator answer that is not a value the chosen call's effort parameter accepts is **not a
     resolution**;
   - it is recorded verbatim **and named explicitly as off-scale**;
   - the effort half then resolves to the strongest available option with the degradation stated —
     the same treatment an unmappable tier already gets;
   - the model half is resolved and named independently; an off-scale answer is never folded into it
     to make a row look resolved.
2. Add the guard in the same card, in `RuntimeExecutionContractTests`
   (`tests/test_lightweight_contract.py`): read the owning section with the existing `section_body()`
   helper, normalize as the sibling assertions do, and pin the branch's **distinguishing clause** —
   not the whole paragraph.
3. Specify and run a revert probe with `python3 tools/probe_runner.py`. Record the reddened set as a
   difference against that command's own baseline.

Follow the pattern in: `test_the_inherited_effort_is_a_resolution_the_orchestrator_owns` and
`test_the_effort_coordinate_resolves_per_card_or_states_its_fallback` — both read a section body and
pin the clause that identifies the rule.

#### Scope
- Files: `references/runtime-execution.md`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `grep -cin "off-scale\|not a value the chosen call\|outside that enumerated set" references/runtime-execution.md` is **> 0**, and the text says all four things in `What to do` step 1
- [ ] No enumeration of accepted effort values was added anywhere — `references/runtime-execution.md:51`'s prohibition still holds and the file still carries no list
- [ ] A named test in `tests/test_lightweight_contract.py` fails when the off-scale branch is deleted
- [ ] Revert probe executed through `tools/probe_runner.py`, reddened set recorded by test name with `ran=N`, tree restored byte-for-byte
- [ ] Byte delta of `references/runtime-execution.md` measured and handed to `IMPL-4`
- [ ] Full Python suite green; `ruff format --check`, `ruff check`, `mypy` green

#### Edge cases
- **An unstated effort is not an off-scale effort.** "The operator did not state it in this turn" is
  an existing, legitimate abstention (the `…-1041.md` verification report records exactly that). The
  new branch must not turn an abstention into a defect — it governs an answer that *was* given.
- **Do not weaken "record it verbatim."** The refuted half of the source's own diagnosis was the
  claim that recording `ultracode` was itself wrong; it is not. The defect is failing to label it.
- The addition lands on the **delivery** family's mandatory path (4,359 B of headroom at last
  measure). Size it accordingly; `IMPL-4` re-measures.

#### Test scenarios
- **Unit:** the new assertion passes on the current file after the edit, and fails when the off-scale
  clause is removed.
- **Integration:** full suite; `python3 tools/skill_payload_budget.py` exit 0.

#### Dependencies
- Blocked by: none
- Blocks: `IMPL-4`

---

### IMPL-2: The cycle skill's termination contract gets a guard

**Source:** `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — The rule hole and the unguarded skill
**Reasoning tier:** standard

#### Context

The last round's headline deliverable is unfalsifiable. Deleting `review-cycle/SKILL.md`'s entire
`## Termination` section (3,893 B), its `## The boundary: this skill invokes nothing` section
(1,170 B), or its `## Operator gates` section (1,332 B) each leaves the suite at 280/280 green —
measured as `PROBE-IV-D`, `PROBE-IV-E` and `PROBE-IV-F` in the source report. `IMPL-1` of that round
delegated its unit coverage to routing and family-accounting assertions, which read neither.
`CLAUDE.md` now records the four-element termination contract as a convention every future autonomous
loop owes, pointing at text any edit can delete silently.

#### What to do

1. Add one assertion in `tests/test_lightweight_contract.py` that reads `review-cycle/SKILL.md`,
   normalized, and pins **shape rather than prose**:
   - the five termination elements each present under their own heading — the progress measure being
     the open **set** rather than its count, the stall window, the round bound, the severity floor,
     and why "until zero" is not the default terminator;
   - the no-auto-invoke boundary stated;
   - the operator-gate list non-empty.
2. Derive each needle from the section body it lives in, the way `IMPL-5`..`IMPL-8` of the previous
   round did — `section_body()` plus the clause that identifies the rule.
3. Specify and run **one revert probe per deleted section** (three), each of which must flip
   `PROBE-IV-D`/`-E`/`-F` from `green-control` to a `match` naming the new test.

#### Scope
- Files: `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Deleting `## Termination` reddens the new test by name
- [ ] Deleting `## The boundary: this skill invokes nothing` reddens it by name
- [ ] Deleting `## Operator gates` reddens it by name
- [ ] All three probes run through `tools/probe_runner.py`, each reddened set recorded with `ran=N`, tree restored byte-for-byte after each
- [ ] The assertion pins **no** cost arithmetic and **no** example numbers from that file
- [ ] `review-cycle/SKILL.md` is not edited by this card
- [ ] Full Python suite green; ruff and mypy green

#### Edge cases
- **Three probes over one assertion is correct here, not a blast radius to shrink.** The previous
  round's `IMPL-7` set this precedent deliberately; a single probe would leave two of the three
  sections unproven.
- **The five elements are a shape, not a word list.** Pin what each element *is* (a set, a window, a
  bound, a floor, a stated reason), not the sentence that currently expresses it.
- The skill's cost table and its measured example (13 cards closed, 7 findings emitted) legitimately
  change; anchoring on them would make the guard brittle for the wrong reason.

#### Test scenarios
- **Unit:** the new assertion passes at HEAD and fails under each of the three deletions.
- **Integration:** full suite green; the skill-count and symlink contracts unaffected.

#### Dependencies
- Blocked by: none
- Blocks: `IMPL-4`

---

## Workstream B — A guard that reads what a report says

### IMPL-3: The named-model rule is enforced against report content

**Source:** `docs/audits/operator-findings-20260804-1033.md#OP-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — A guard that reads what a report says
**Reasoning tier:** high

#### Context

"Resolved to a **named model and a named effort**" is stated in `references/runtime-execution.md:238`,
repeated in `start-impl/SKILL.md:320`, and carried by both delivery templates. Nothing enforces it.
`grep -rn "Reasoning tier applied" tests/*.py` returns no match; the one test carrying that name
(`test_the_reasoning_tier_applied_label_matches_across_both_templates`) compares a *label* across the
two `SKILL.md` templates and opens no report. `references/finding_guard.py` mentions neither
"Reasoning tier" nor "named model". A report can therefore satisfy every test in the suite while
naming no model at all — which is what happened, at 280/280 green.

This card creates a new kind of assertion for this repository: one that reads the **content of
committed lifecycle artifacts** rather than the prose of an instruction file. Design it as a
precedent, because the next such rule will copy it.

#### What to do

1. Derive the subject set from the artifacts: `tracked_markdown_records()` (already in
   `tests/test_lightweight_contract.py:387`), narrowed to implementation and verification reports
   under `docs/impl-guides/` that carry a `Reasoning tier applied` field. **Never a literal file
   list** — `CLAUDE.md` records five measured instances of a guard that could not fail, one of them
   exactly "a sweep listing only already-clean files".
2. Gate on the rule's own boundary. The rule landed in `cc3ca4d` (2026-08-03 16:31); the 8 reports
   that predate it are outside the class and are immutable, so an ungated check deadlocks with no
   legal repair. Exclude a report whose adding commit is an ancestor of that boundary — derive it
   (`git log --diff-filter=A` for the path, then an ancestry test), and skip the whole assertion when
   there is no Git work tree, exactly as the sibling helpers do.
3. Read the field as a **block**, not a line: it is a multi-line nested bullet list in both
   templates, and one row per workstream is normal.
4. Detect "named by description instead of by name". `VENDOR_MODEL_NAMES`
   (`tests/test_lightweight_contract.py:272`) is the existing vocabulary for a model name — reuse it
   rather than inventing a second one.
5. Handle the one known-defective post-boundary row as a **recorded exception, not an exclusion
   path**: `…-impl-report-20260804-1017.md`'s integration row is committed and immutable, and
   `docs/audits/operator-findings-20260804-1033.md` is the finding that documents it. Record it in a
   named constant carrying the path, the reason, and the finding ref — the shape
   `tools/skill_payload_budget.py`'s `TARGET_EXEMPTIONS` already uses.
6. **Probe the constant, not just the files.** Assert the recorded exception against something
   derived from the artifact: the exception must still be genuinely non-compliant, so it fails the
   day the row stops being a defect or the file stops existing. A recorded exemption that goes stale
   must fail, which is the property `tools/skill_payload_budget.py` enforces for its own.
7. Specify and run a revert probe: with the exception entry removed, the assertion must fail on the
   known-defective row by name.

#### Scope
- Files: `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `grep -rn "Reasoning tier applied" tests/*.py` returns matches, and at least one opens a report under `docs/impl-guides/`
- [ ] The subject set is derived from `tracked_markdown_records()`; no report path is hardcoded as a *subject*
- [ ] Pre-`cc3ca4d` reports are excluded by a derived ancestry test, not by a list of 8 paths
- [ ] The assertion skips cleanly with no Git work tree
- [ ] The known-defective row is a recorded exception naming its path, reason and finding ref
- [ ] A staleness assertion fails if that exception ever becomes compliant or its file disappears
- [ ] Revert probe: removing the exception makes the assertion fail on `…-1017.md` by name; recorded through `tools/probe_runner.py` with `ran=N` and a byte-for-byte restore
- [ ] Full Python suite green; ruff and mypy green

#### Edge cases
- **An explicit abstention is legal and must pass.** `…-verify-report-20260804-1041.md` records its
  own effort as "not stated by the operator in this turn" and deliberately not inferred; the adapter
  calls an unreadable tier an abstention, not a failure. The defect is a *description presented as a
  resolution*, not a coordinate openly recorded as missing.
- **A verification report's second half is a quotation.** It records the *implementing* tier read
  from the implementation report; when that report's row is defective, the verification report
  faithfully says so. Quoting a defect is not committing one — decide this case explicitly and write
  the decision down, whichever way it goes.
- The 8 pre-boundary reports and the 8 compliant post-boundary ones are both real subjects: the
  assertion must be seen to pass on the compliant eight, or it is a sweep over an empty set.
- No new file may be added under `docs/` by this card; the corpus is evidence, not fixture space.

#### Test scenarios
- **Unit:** passes on the 8 compliant post-boundary reports; fails on `…-1017.md` with the exception
  removed; skips with no work tree.
- **Integration:** full suite; `finding_guard.py check --root . --base HEAD` still `ok`.

#### Dependencies
- Blocked by: none — but it shares `tests/test_lightweight_contract.py` with Workstream A, so it runs in its own round
- Blocks: `IMPL-4`

---

## Workstream C — Integration

### IMPL-4: Round integration

**Source:** `docs/audits/operator-findings-20260804-1033.md#OP-01`
**Severity/Priority:** ⚠️ med. (inherited from `OP-01`, the one card whose file grows on a mandatory invocation path)
**Workstream:** C — Integration
**Reasoning tier:** standard

#### Context

One card in this round grows a file on a mandatory invocation path (`IMPL-1`,
`references/runtime-execution.md`, **delivery** family). The budget is re-measured once, here, rather
than per card — which is the whole reason the two source reports were merged into one guide.

#### What to do

1. Re-derive all five family maxima live with `invocation_bytes()` and re-record
   `tests/fixtures/skill-behaviour/context-budget.json` **once**, with the round's delta and its
   reason.
2. Confirm and record that the **`review` family did not move**: no card in this guide edits
   `references/review-lifecycle.md`, so its 316 B of headroom is untouched and no ceiling decision is
   owed by this round. If that turns out to be false, **stop and raise the ceiling gate** instead of
   spending the headroom.
3. Run the full gate block from `CLAUDE.md`, including the Node block, and record each result.
4. `python3 references/finding_guard.py check --root . --base HEAD` and again against the pre-round
   base `da9fb09`, so the immutability guard confirms nothing committed was rewritten.
5. Collect every card's probe into the implementation report's `## Probe results` section with exact
   reddened **set differences** and `ran=N` per row — never a raw failure total.
6. Update `CLAUDE.md` only for a durable rule this round actually established.

#### Scope
- Files: `tests/fixtures/skill-behaviour/context-budget.json`, `CLAUDE.md`
- New files: the implementation report under `docs/impl-guides/`
- Dependencies: none

#### Definition of Done
- [ ] All five family maxima re-derived with `invocation_bytes()`; every figure recorded to the byte
- [ ] `review` family confirmed unmoved and the confirmation written down
- [ ] Full gate block green, Node block included, each result stated
- [ ] `finding_guard.py check` `ok` against `HEAD` **and** against `da9fb09`
- [ ] `## Probe results` carries one row per probe with its set difference and `ran=N`
- [ ] `version.txt` and `CHANGELOG.md` **untouched** by every commit in this round
- [ ] The version bump is raised to the operator as a question, with what changed, and left unanswered by this card
- [ ] The `Reasoning tier applied` field names a **model by name and an effort by name** per workstream — this round is the one that guards that rule, so its own report may not violate it

#### Edge cases
- **A ceiling breach is an operator gate, not an integration decision.** If a family breaches, report
  it and stop; do not re-floor.
- **The version bump is an operator gate.** Ask; do not bump.
- If `IMPL-3` reports the verification-report quotation case (see its edge cases) as undecided, carry
  it forward as a note rather than deciding it here.

#### Test scenarios
- **Integration:** the whole gate block, plus `finding_guard.py check` against two bases.

#### Dependencies
- Blocked by: `IMPL-1`, `IMPL-2`, `IMPL-3`
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| An assertion that reads the **content of committed lifecycle reports**, with a derived subject set, a derived pre-rule boundary gate, and a self-invalidating exception for immutable known defects | IMPL-3 | `tests/test_lightweight_contract.py` | IMPL-3; the next content-level rule that needs enforcing |

`IMPL-3` is the only pattern-creating card, and nothing in this round consumes the pattern, so it does
not have to run first. It runs in its own round for file ownership, not for precedence.

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
Rounds are composed by tier — one tier per round, cheapest first — then split by file ownership
inside each round. Each agent below owns exactly the files listed for it; no path is owned by two
agents, and no agent line carries a tier range.

All three implementation cards write `tests/test_lightweight_contract.py`. **File ownership, not
tier, is what serializes this round**: no two of them may run concurrently in a shared working
directory, and a worktree is not an option here (`core.symlinks=false` materializes every
`{skill}/references` symlink as a 13-byte text file and fails the symlink contract 18 times). One
agent per round is therefore the plan, not a degradation of it.

### Round 1 — `standard` (single agent)
- **Agent 1 — Workstream A: The rule hole and the unguarded skill** — IMPL-1, IMPL-2 — files: `references/runtime-execution.md`, `tests/test_lightweight_contract.py` — complexity: M — reasoning: standard

### Round 2 — `high` (single agent; after Round 1)
- **Agent 2 — Workstream B: A guard that reads what a report says** — IMPL-3 — files: `tests/test_lightweight_contract.py` — complexity: M — reasoning: high

### Round 3 — `standard` (sequential; after Round 2) — Integration
- **Agent 3 — Workstream C: Integration** — IMPL-4 — files: `tests/fixtures/skill-behaviour/context-budget.json`, `CLAUDE.md` — complexity: S — reasoning: standard

Every round is single-tier; no round keeps a mixed bundle, so no uplift line is owed. Round 3 sits at
`standard` **after** a `high` round because integration is blocked by every card — the dependency
graph outranks cheapest-first ordering, and splitting it up a tier would buy nothing.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1 | 1 | 2 | M | standard | none |
| 2 | 1 | 1 | M | high | Round 1 (file ownership) |
| 3 | 1 sequential | 1 | S | standard | Round 2 |

## Handoff
- Source: `docs/audits/merged-review-v1.md`
- Scope: `docs/audits/operator-findings-20260804-1033.md#OP-01`, `docs/audits/operator-findings-20260804-1033.md#OP-02`, `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-01`
- State: `planned`
- Evidence: `uncommitted; planned at da9fb09 on a clean tree; finding_guard check ok (117 findings, 116 cards, 5 open) before planning`
- Next: `/start-impl docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md`
