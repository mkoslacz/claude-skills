# Implementation Guide — the merged-review-v1 round's own residue

**Source report:** `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md`
**Generated:** 2026-08-04 12:46:25
**Severity filter:** `medium` — plus one operator-directed inclusion at `💡 low` (`IV-05`)
**Toolkit version:** 5.10.0
**Base commit:** `9e31347` — *docs: independent verification of the merged-review-v1 round…*
**Cycle plan:** `docs/impl-guides/review-cycle-delivery-20260804-1057.md`, iteration 2

## What this guide delivers

The previous round shipped a guard that reads report content, and then its own report walked into
that guard. **The suite is red at HEAD.** Five cards: one fixes the predicate that makes it red and
is the round's critical path, three close the residue the verification found in the same guard, and
one writes down the ordering rule that would have caught all of it before the commit.

`OP-01` and `OP-02` get no new card. They are not unaddressed — they are `verification open` because
a finding closes only when **every** card citing it verifies, and `…-1108.md#IMPL-3` and `#IMPL-4`
came back `partial`. The work that flips them is in this guide; the closure is a re-verification of
that guide, which `## Re-verification` below makes an explicit step.

## Scope

| Source ref | Severity | Disposition |
|---|---|---|
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-01` | ❌ crit. | `IMPL-1` (repair (a) — the predicate, not a waiver) |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-02` | ⚠️ med. | `IMPL-1` |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-03` | ⚠️ med. | `IMPL-2` |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-06` | ⚠️ med. | `IMPL-4` |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-05` | 💡 low | `IMPL-3` — **operator-directed inclusion**, below the filter |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-04` | 💡 low | below the filter — stays open, unplanned, **not** proposed for rejection |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-02` | 💡 low | below the filter — stays open |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-03` | 💡 low | below the filter, and separately budget-blocked |

### Triage

**No rejection is proposed.** `IV-05` is below the `medium` filter and is in scope only because the
operator was asked and said to pull it in — recorded here because a card the filter would exclude
needs its authorization visible, not inferred. `IV-04` was offered in the same question and
deliberately left out; it stays open and unproposed.

### Persisting recurrences

`IMPL-1` carries `docs/audits/operator-findings-20260804-1033.md#OP-02` as an additional
`**Source:**`. `OP-02`'s substance is that the named-model rule is enforced nowhere; the previous
round built the enforcement and this card is what makes it correct in both directions. The ref is
still open (`finding_guard.py open` lists it as `verification open`), so `CLAUDE.md`'s rule that a
card addressing a finding cites every still-open recurrence applies.

## Boundary

- **No card edits `references/review-lifecycle.md`.** The `review` family's 316 B of headroom is
  untouched again and the ceiling gate stays unfired. If a card's chosen location moves into that
  file, stop and raise the gate.
- **No card edits any committed report.** `…-1214.md` is immutable; `IV-01` is repaired in the
  predicate, never in the artifact it misjudges.
- **`IMPL-5` bumps the version to `5.10.1`** — authorized by the operator in this cycle, conditional
  on a green suite. A red suite at integration time means the bump does not happen and the card says
  so rather than forcing it.

---

## Workstream A — The predicate that makes the suite red

### IMPL-1: A tier row is one that resolves a tier, not one that says "effort"

**Source:** `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-02`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-01`, `docs/audits/operator-findings-20260804-1033.md#OP-02`
**Severity/Priority:** ❌ crit.
**Workstream:** A — The predicate that makes the suite red
**Reasoning tier:** high

#### Context

`EFFORT_CLAIM` is `re.compile(r"\beffort\b", re.IGNORECASE)`, and `rows_resolving_an_effort()` treats
any nested bullet matching it as a tier row that must name a model. Measured, it is wrong in both
directions:

- **False positive** — `…-impl-report-20260804-1214.md`'s summary bullet ("No tier degraded, no card
  resolved off-table … the pre-launch session-wide-effort check is vacuous here by construction")
  mentions the word and resolves nothing. This is what makes the suite red at HEAD:
  `Ran 285 tests … FAILED (failures=2)`. `…-1017.md`'s equivalent bullet escaped only because it
  happens to say "combination".
- **False negative** — the exact defect the guard was built for, with one word changed — *"**the
  model this session runs on**, at the live **setting** the operator stated when asked: `ultracode`"*
  — returns `rows_naming_no_model() == []` and passes. The verification constructed and measured it
  in-process.

The constant's own comment defends the choice as "the word the rule itself uses for the coordinate,
never the row's layout". A synonym is not layout; the comment argues for the wrong invariant.

#### What to do

1. Make the predicate about **resolution**, not vocabulary. A row is a tier row when it resolves a
   tier — it names a tier from the calibration vocabulary (`high`, `standard`, `economy`), or carries
   the `tier … →` resolution shape both delivery templates use. Only then is the model half required.
2. Keep the layout-independence the old comment wanted, by testing for a **tier name** rather than
   for punctuation or a bold run.
3. Add both constructed rows as fixtures so the predicate is falsifiable in **both** directions: the
   summary bullet must not be read as a row, and the synonym-swapped defect must be caught.
4. Do not edit `…-impl-report-20260804-1214.md`. It is committed and immutable, and its bullet is not
   a defective tier row.
5. Do not add a `TIER_ROW_EXCEPTIONS` entry for it. Repair (b) in `IV-01` exists but the verification
   argues against it and so does this guide: waiving a non-defect records a defect that is not one.

#### Scope
- Files: `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `python3 -m unittest discover -s tests -t .` is **green on a clean tree at HEAD** — this is the card's headline and the reason it runs first
- [ ] The summary bullet of `…-1214.md` is not read as a tier row, and a test asserts that specific bullet by fixture
- [ ] The synonym-swapped defect row (`setting` in place of `effort`) is **caught**, asserted by fixture
- [ ] The genuine defect in `…-1017.md` is still caught, and its `TIER_ROW_EXCEPTIONS` entry is still needed — the exception must not become vacuous as a side effect
- [ ] `names_a_model()` and `VENDOR_MODEL_NAMES` are reused, not forked
- [ ] Two revert probes: one per direction, each reddening a named test
- [ ] Test count does not drop below 285
- [ ] Suite, ruff, mypy green

#### Edge cases
- **A report that writes the whole field as one paragraph or a table** has no nested bullets, and
  `tier_rows()` returns the block as a single row. That row does name tiers, so it stays in scope —
  confirm this still holds after the predicate changes.
- **A row naming a tier but deliberately abstaining on the model** does not exist in the corpus today.
  Do not invent a carve-out for it; the remedy is an exception entry, which leaves a finding ref.
- The field's lead-in bullet is not a row when rows follow it. That behaviour already exists and must
  survive.

#### Test scenarios
- **Unit:** the two constructed fixtures, both directions; the live corpus passes.
- **Integration:** full suite green at HEAD on a clean tree.

#### Dependencies
- Blocked by: none
- Blocks: `IMPL-5`

---

## Workstream B — The residue in the same guard

### IMPL-2: A waiver names one row, and it is asserted to

**Source:** `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-03`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — The residue in the same guard
**Reasoning tier:** standard

#### Context

`TIER_ROW_EXCEPTIONS`'s `row` is checked only with `startswith`, which `""` satisfies for every row.
Measured as `IV-P8`: adding an entry with `"row": ""` for the currently-failing report heals both red
tests and **reddens nothing** — verdict `green-control`, which here means the guard was defanged in
silence. The entry's own comment claims `row` keeps a second defect in the same file from being
absorbed; nothing enforces that. `reason` is asserted non-blank and `finding` is resolved against the
filesystem; `row` is asserted neither way. `CLAUDE.md`'s new gotcha lists three ways to defang this
guard — this is an unlisted fourth, and unlike the other three no assertion sees it.

#### What to do

1. Assert `row` the way `reason` already is: non-blank.
2. Assert it is a prefix of **exactly one** row of that report's field — over **all** rows, not only
   defective ones, so a prefix that grows ambiguous as a report gains rows is caught too.
3. Update the constant's comment to say what is now enforced rather than what was hoped.

#### Scope
- Files: `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] An empty `row` fails, with a named test
- [ ] A `row` matching two rows of the same report fails, with a named test
- [ ] A `row` matching zero rows still fails (the existing assertion), unchanged
- [ ] Revert probe per direction, each reddening a named test — `IV-P8` must flip from `green-control` to a `match`
- [ ] Suite, ruff, mypy green

#### Edge cases
- The uniqueness check runs over **all** rows, so a legitimate waiver whose prefix is short enough to
  match a neighbouring row must fail — that is the point, and the repair is a longer prefix.
- A report in `TIER_ROW_EXCEPTIONS` that carries no field at all must still fail loudly rather than
  divide by zero.

#### Test scenarios
- **Unit:** empty prefix, ambiguous prefix, absent prefix, valid prefix.
- **Integration:** the live exception for `…-1017.md` still validates.

#### Dependencies
- Blocked by: `IMPL-1` (same file; and its predicate change moves which rows exist)
- Blocks: `IMPL-5`

---

### IMPL-3: An assertion pins the clause, not the paragraph

**Source:** `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-05`
**Severity/Priority:** 💡 low — operator-directed inclusion below the severity filter
**Workstream:** B — The residue in the same guard
**Reasoning tier:** standard

#### Context

`test_the_off_scale_effort_answer_is_named_and_never_folds_into_the_model` pins **437 of the
addition's 470 bytes verbatim — 93%**, as four `assertIn` literals of 101, 55, 144 and 137
characters. The card that wrote it said to pin the branch's *distinguishing clause*, "not the whole
paragraph". Any editorial rewording reddens it, and the natural repair for a red test that is only a
transcription mismatch is to loosen it — which is how a guard becomes vacuous later.

#### What to do

1. Reduce each of the four pins to the shortest fragment no other sentence in
   `references/runtime-execution.md` could satisfy — the labels rather than the sentences:
   "is not a resolution", "off-scale", "strongest available option", "never folded into the model
   half" or their nearest unique equivalents.
2. Verify uniqueness against the live file rather than assuming it: a fragment that matches a second
   sentence is not a pin.
3. `IV-P1` — deleting the off-scale branch — must still redden this test afterwards.

#### Scope
- Files: `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Each of the four pins is materially shorter, and the total pinned bytes are well under 437
- [ ] Each fragment is asserted unique in the file, not merely present
- [ ] `IV-P1` still reddens this test by name — recorded as a probe
- [ ] An editorial rewording of the paragraph that preserves all four labels leaves the test green — demonstrate it with a probe declaring `green_control` and saying what staying green shows
- [ ] Suite, ruff, mypy green

#### Edge cases
- Shortening too far makes the pin non-unique and the guard vacuous; the uniqueness assertion is what
  stops the fix from overshooting.
- The card that added this text is closed and verified; do not reopen or edit
  `references/runtime-execution.md`.

#### Test scenarios
- **Unit:** the four fragments, each unique; the assertion green at HEAD.
- **Integration:** `IV-P1` reddens; the rewording control stays green.

#### Dependencies
- Blocked by: `IMPL-1` (same file)
- Blocks: `IMPL-5`

---

### IMPL-4: A gate over the round's own artifacts is measured with them staged

**Source:** `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-06`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — The residue in the same guard
**Reasoning tier:** standard

#### Context

`tracked_markdown_records()` reads `git ls-files`, so a report becomes a subject the moment it is
**staged**. The previous round ran its gate block, then wrote and committed its report, and nothing
re-ran — so a defect that was free to fix became an immutable one. The module's own comment predicted
it: an uncommitted report "is not in the returned set and is therefore in scope, which is the one
moment the defect is still cheap to fix". The guard's whole design rests on that asymmetry —
repairable while uncommitted, exception-only afterwards — and the round landed on the wrong side of
it.

#### What to do

1. State the ordering where integration is specified in `start-impl/SKILL.md`: the integrator stages
   the round's own report and **re-runs the suite before committing it**.
2. Write the generalization, one line: any gate whose input includes the round's own artifacts is
   measured with those artifacts staged.
3. Guard the addition in the same card — a contract assertion, per `CLAUDE.md`'s sixth shape. Text
   added to a `SKILL.md` gets an assertion or the card records why it needs none.
4. Consider whether `impl-verify/SKILL.md` owes the same line; add it only if it does, and say so
   either way.

#### Scope
- Files: `start-impl/SKILL.md`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `start-impl/SKILL.md` states the stage-then-re-run ordering at its integration step
- [ ] The one-line generalization is present and is not a restatement of the specific case
- [ ] A named test reddens when either is deleted; revert probe recorded
- [ ] The byte delta of `start-impl/SKILL.md` is measured and handed to `IMPL-5` — it sits on the **delivery** family's mandatory path, which has 3,885 B of headroom
- [ ] Suite, ruff, mypy, `skill_payload_budget.py` green

#### Edge cases
- `start-impl/SKILL.md` is the delivery family's maximum at 74,115 B. A long addition eats real
  headroom; keep it to the rule and its generalization.
- The rule must not read as "stage everything and re-run every gate every time" — it is scoped to
  gates whose input includes the round's own artifacts.

#### Test scenarios
- **Unit:** the assertion reddens on each deletion.
- **Integration:** payload budget green; the family delta measured.

#### Dependencies
- Blocked by: `IMPL-1` (same test file)
- Blocks: `IMPL-5`

---

## Workstream C — Integration

### IMPL-5: Round integration and the authorized version bump

**Source:** `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-06`
**Severity/Priority:** ⚠️ med.
**Workstream:** C — Integration
**Reasoning tier:** standard

#### Context

One card grows a file on a mandatory invocation path (`IMPL-4`, `start-impl/SKILL.md`, delivery
family). The budget is re-measured once, here. This round is also the first to run under `IMPL-4`'s
own new rule, and it must obey it: the report is staged and the suite re-run **before** the commit.

#### What to do

1. Re-derive all five family maxima with `invocation_bytes()`; re-record `context-budget.json` once.
2. Confirm and record that the `review` family did not move. If it did, stop and raise the ceiling
   gate.
3. **Stage this round's own implementation report, then run the full gate block including the Node
   block.** This is `IMPL-4`'s rule applied to the round that writes it; doing it in the old order
   would reproduce `IV-01` verbatim.
4. `finding_guard.py check` against `HEAD` and against the pre-round base `9e31347`.
5. Collect every probe into `## Probe results` with exact reddened **set differences** and `ran=N`.
6. Update `CLAUDE.md` — at minimum the fourth defang path for the content guard (`IV-03`) now being
   closed, and the staging rule.
7. **Bump `version.txt` to `5.10.1` and write the `CHANGELOG.md` entry**, then commit as
   `chore: bump version to 5.10.1 [post-impl]` and tag `v5.10.1`. The operator authorized this bump
   in this cycle, conditional on a green suite.

#### Scope
- Files: `tests/fixtures/skill-behaviour/context-budget.json`, `CLAUDE.md`, `version.txt`, `CHANGELOG.md`
- New files: the implementation report under `docs/impl-guides/`
- Dependencies: none

#### Definition of Done
- [ ] All five family maxima re-derived and recorded to the byte; `review` confirmed unmoved
- [ ] The gate block was run **with the implementation report staged**, and the report says so explicitly
- [ ] Full gate block green including the Node block
- [ ] `finding_guard.py check` ok against `HEAD` and against `9e31347`
- [ ] `## Probe results` carries one row per probe with its set difference and `ran=N`
- [ ] `version.txt` is `5.10.1`, `CHANGELOG.md` has its entry, the bump commit is tagged `v5.10.1`
- [ ] The `Reasoning tier applied` field names a model by name and an effort by name per workstream — and the round's own guard is now the thing that checks it
- [ ] **If the suite is not green, the bump does not happen** and the report records why

#### Edge cases
- A ceiling breach is an operator gate: report and stop, do not re-floor.
- The bump is authorized but **conditional**. A red suite revokes the condition, not the authorization.

#### Test scenarios
- **Integration:** the whole gate block with the report staged; `check` against two bases.

#### Dependencies
- Blocked by: `IMPL-1`, `IMPL-2`, `IMPL-3`, `IMPL-4`
- Blocks: nothing

---

## Re-verification — how `OP-01` and `OP-02` actually close

`OP-01` and `OP-02` are `verification open`, not unplanned: their cards
`…-1108.md#IMPL-1`/`#IMPL-4` and `…-1108.md#IMPL-3` exist and were attempted, and a finding closes
only when **every** card citing it is `verified`. `…-1108.md#IMPL-3` and `#IMPL-4` came back
`partial` for reasons this guide's cards repair. After `IMPL-5`, therefore:

1. Run `/impl-verify docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md` — a **second**
   verification of that guide, minute-stamped as a new report, never an edit of the first.
2. Closure is an optimistic union, so a `verified` outcome there closes those cards even though the
   `…-1233.md` report says `partial`. That is the mechanism, not a loophole.
3. Then run `/impl-verify` on **this** guide.

Neither run may assume the other's result. If the re-verification still finds `IMPL-3` or `IMPL-4`
short, `OP-01`/`OP-02` stay open and the next iteration plans them again.

---

## New Patterns This Guide Introduces

None. Every card repairs a mechanism the previous round created.

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
Rounds are composed by tier — one tier per round — then split by file ownership inside each round.

Four of the five cards write `tests/test_lightweight_contract.py`, so **file ownership serializes
this round**, exactly as it did the last one. A worktree is not an option (`core.symlinks=false`
materializes every `{skill}/references` symlink as a 13-byte text file and fails the symlink contract
18 times), so one agent per round is the plan rather than a degradation of it.

### Round 1 — `high` (single agent)
- **Agent 1 — Workstream A: The predicate that makes the suite red** — IMPL-1 — files: `tests/test_lightweight_contract.py` — complexity: M — reasoning: high

### Round 2 — `standard` (single agent; after Round 1)
- **Agent 2 — Workstream B: The residue in the same guard** — IMPL-2, IMPL-3, IMPL-4 — files: `tests/test_lightweight_contract.py`, `start-impl/SKILL.md` — complexity: M — reasoning: standard

### Round 3 — `standard` (sequential; after Round 2) — Integration
- **Agent 3 — Workstream C: Integration** — IMPL-5 — files: `tests/fixtures/skill-behaviour/context-budget.json`, `CLAUDE.md`, `version.txt`, `CHANGELOG.md` — complexity: S — reasoning: standard

Every round is single-tier; no round keeps a mixed bundle, so no uplift line is owed. Round 1 runs
**before** the cheaper Round 2 in deliberate departure from cheapest-first: `IMPL-1` is what makes the
suite green, and every later card's gate measurements are noise until it lands. The dependency graph
outranks the ordering rule, which is what the planner's own Step 4.3 says.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1 | 1 | 1 | M | high | none |
| 2 | 1 | 3 | M | standard | Round 1 |
| 3 | 1 sequential | 1 | S | standard | Round 2 |

## Handoff
- Source: `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md`
- Scope: `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-01`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-02`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-03`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-05`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233.md#IV-06`, `docs/audits/operator-findings-20260804-1033.md#OP-02`
- State: `planned`
- Evidence: `uncommitted; planned at 9e31347 with the suite red (285 tests, 2 failures) — the red is IV-01 and IMPL-1 is the repair; finding_guard check ok (123 findings, 120 cards, 10 open)`
- Next: `/start-impl docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1233-impl-guide-20260804-1246.md`
