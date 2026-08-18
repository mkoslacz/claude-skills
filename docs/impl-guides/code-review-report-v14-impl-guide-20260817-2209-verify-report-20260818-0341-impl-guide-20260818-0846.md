# Implementation Guide — make the implementation report's Git-residue claim derivable

**Toolkit version:** 9.0.0
**Source:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md`
**Generated:** 2026-08-18 08:46:14
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-goal.md`
**First guide:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260817-2209.md`

## Scope and triage

One card, from one target `IV-nn` emitted by the round-1 verification. This guide replaces the
current guide for the target-IV branch; `IMPL-06`'s selective repair on the original guide is
sequenced **after** this branch reaches a clean verification, per the Goal doc's loop step 4.

**The cleanup half is already done and is not carded.** The finding's recommendation has two halves.
The first — remove the stale worktree, prune, delete `impl-save/B`, delete the eight
`worktree-wf_*` branches — was executed by the orchestrator immediately on reading the finding, after
confirming by `git cherry main <branch>` that all eight branches were patch-equivalent to `main` and
that `19df4f9`'s tree was byte-identical to the merged `3060a44`. The finding's own observable now
reads `0`, `0`, `0` against `1`, `1`, `8` at emission. That closes nothing: only an independent
`verified` outcome or an operator-confirmed decision row closes a finding, and the second half — the
part that stops it recurring — is unbuilt. This card is that second half.

**Subject recurrence.** This is the **fifth** cycle on the subject "a rule lives in repository prose
and no code derives it from the artifact it describes", and the **second consecutive round** in which
it has been carded:

| Cycle | What it changed | What it emitted about the subject afterwards |
|---|---|---|
| `docs/audits/code-review-report-v11.md#CR-26` | added `guard_outcome_vocabularies()`, AST-reading the guard's own vocabulary | class persisted |
| `docs/audits/code-review-report-v13.md#CR-06` | deleted stale skill-payload figures from `CLAUDE.md` | emitted a stale *test name* IV |
| the `IV-01` replan (`7e50e46`) | added `test_every_documented_test_name_resolves_to_a_defined_test` | emitted `code-review-report-v14.md#CR-04` and `…-1751.md#IV-01` |
| this round's `IMPL-07` | derived eight estimator shapes from production by AST, floored at 8 | — |
| this round's `IMPL-08` | added `ChainHeadInImplementationReportsTests`, boundary `d3109e3` | — |

The two cards this round closed two *cells*. This finding is a third cell in the same report
template, and it was written false by the orchestrator in the very round that closed the other two.
That is the strongest available evidence that per-cell guards do not close the class — and it is
also why this card is scoped to one cell anyway. The class-level fix (a guard that derives *every*
mandated report cell that asserts a measurable fact) is not attempted here: it has no measured
design, and inventing one mid-cycle is how the previous four attempts each shipped a narrower guard
than they intended. **Recorded as the open question, not silently deferred:** if a sixth instance
appears, the next round should plan the class, not the cell.

---

### IMPL-01: Make the implementation report's Git-residue claim measured, not narrated

**Source:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md#IV-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — report-content lineage guard
**Reasoning tier:** standard

#### Context

`start-impl/SKILL.md`'s implementation-report template mandates a `Source-integrity evidence` cell.
It is prose: the template asks for "status, tracked/untracked bytes, index, local/shared Git config,
refs, and Git administration before/after", and an author who believes the cleanup happened writes
that it happened. In round 1 of this cycle the orchestrator did exactly that — the cleanup ran after
waves 1 and 2, was skipped after wave 3, and the cell was written from habit rather than from a
reading. Measured at `0864f06`: one live worktree, one surviving `impl-save/*` tag, eight
`worktree-wf_*` branches, against a cell asserting none of the three.

Nothing detects it. `finding_guard.py` does not read the cell. `scratch_workspace.py audit
--assert-clean` is scoped to the managed probe root and is structurally blind to
`.claude/worktrees/`. No test opens an implementation report's integrity claim at all.

#### What to do

1. **Make the template demand a reading rather than a narration.** `start-impl/SKILL.md`'s
   `Source-integrity evidence` bullet must require the three residue counts to be present *as
   measured numbers with the commands that produced them* — worktrees beyond the primary checkout,
   `impl-save/*` tags, and `worktree-wf_*` branches — not a sentence asserting they are absent.
2. **Add the guard**, in `tests/test_report_content_contract.py`, in the
   `ChainHeadInImplementationReportsTests` shape that landed in this same round: subject set from
   `tracked_markdown_records()` narrowed by the `-impl-report-` role name and the
   `docs/impl-guides/` prefix; a boundary commit consumed through the existing
   `paths_added_before(...)`; floors rather than equalities over the growable half; literal pins over
   the frozen half; and a mutation probe that swaps the predicate's module global, runs the
   regression proof through a fresh `unittest.TestResult()`, and restores in `finally`.

Follow the pattern in: `tests/test_report_content_contract.py::ChainHeadInImplementationReportsTests`
and its neighbour `AbsoluteLineRangeInExpectedEffectsTests`. Do not invent a second shape.

#### Scope

- Files: `start-impl/SKILL.md`, `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

**Never edit a committed report.** `…-impl-report-20260818-0249.md` is immutable; its cell stays
false and the guard's pre-rule corpus is what records that.

#### Definition of Done

- [ ] `start-impl/SKILL.md`'s `Source-integrity evidence` bullet requires the three residue counts as
      measured numbers with their commands, so an author cannot satisfy it with an assertion.
- [ ] A new test class in `tests/test_report_content_contract.py` derives its subject set from
      `tracked_markdown_records()` narrowed by role name **and** the `docs/impl-guides/` prefix, and
      **skips** (never fails) a report carrying no such cell.
- [ ] The boundary is a module constant consumed through the existing `paths_added_before(...)`; **no
      second ancestry helper is added**. Justify the exact commit chosen by showing it leaves zero
      post-boundary violators **and** that one commit earlier would strand an immutable violator with
      no legal repair — the same two-sided proof `CHAIN_HEAD_RULE_COMMIT` carries.
- [ ] A prospective test asserts no post-boundary tracked implementation report violates the rule.
- [ ] A pre-rule regression proof uses `assertGreaterEqual` floors, names
      `…-impl-report-20260818-0249.md` exactly via a module constant with `assertIn`, and asserts the
      post set's **violating dict** is `{}` — never that the post set itself is empty.
- [ ] A constructed both-directions test asserts the predicate on hand-built strings: a cell carrying
      three measured counts passes; a cell asserting cleanliness in prose fails; a cell carrying some
      but not all three fails.
- [ ] A mutation-visibility self-probe swaps the predicate's module global, runs the pre-rule proof
      through a fresh `unittest.TestResult()`, asserts `not result.wasSuccessful()`, and restores in
      `finally`.
- [ ] The module comment states the exception mechanism is **deliberately absent, not merely empty**,
      citing the stance already recorded above `LINE_RANGE_RULE_COMMIT`.
- [ ] **Byte budget, and this card is expected to breach it.** `start-impl/SKILL.md` measures
      **29,996 B** against a 30,000 B target with **no** `TARGET_EXEMPTIONS` entry — 4 B of headroom.
      Try the rewrite first: the existing bullet is long prose and may be reworded to demand the
      counts within budget. If it cannot, **growth is operator-approved** (2026-08-17) and you record
      all four justifications required by
      `docs/audits/operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md`: why
      rewrite-in-place was insufficient rather than merely inconvenient; which family bound it,
      **re-measured live** with `invocation_bytes()` rather than copied from any table; why the new
      number is that number and what headroom it leaves; and what it costs the other readers. The
      live figures at planning: `delivery` ceiling 96,000 B; `start-impl` invocation 92,051 B;
      `impl-guide` 95,448 B; `impl-verify` 94,761 B.
- [ ] `impl-verify/SKILL.md` is **not** touched — `tests/test_skill_behaviour.py` pins its template
      line byte-exactly.
- [ ] `git diff --stat` shows only the two scoped files; no file under `docs/` is edited.
- [ ] A revert probe is specified with its measured reddened set.
- [ ] `python3 -m unittest tests.test_report_content_contract tests.test_lightweight_contract
      tests.test_skill_behaviour` is green, and `python3 tools/skill_payload_budget.py` exits 0.

#### Edge cases

- **The post-rule subject set is empty at landing**, exactly as `IMPL-08`'s was, so the prospective
  assertion is vacuous on the committed tree and all non-vacuity comes from the frozen pre-corpus
  plus the mutation probe. State that, and state that the **first real post-rule subject is this
  branch's own implementation report the moment it is staged**.
- **The predicate must not be satisfiable by the word "0" alone.** A cell reading "0 worktrees" with
  no command is still a narration. Decide what the predicate actually requires and say so in the
  module comment.
- **`paths_added_before` sees only committed adds** while `tracked_markdown_records()` reads
  `git ls-files`, so a staged-but-uncommitted report lands in the post set.

#### Test scenarios

- **Unit:** the constructed both-directions predicate test; the mutation probe.
- **Integration:** the prospective sweep and the pre-rule regression proof over the tracked corpus.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`. One
card, one workstream, one guide execution wave, so no file-ownership split is needed and no
mixed-bundle line is owed. This guide's `/start-impl` and its fresh independent verification are one
`delivery_round`.

### Guide execution wave 1 — `standard`
- **Agent 1 — Workstream A: report-content lineage guard** — IMPL-01 — files: `start-impl/SKILL.md`, `tests/test_report_content_contract.py` — complexity: M — reasoning: standard

### Guide execution wave 2 (sequential) — Integration
- Both documented quality-gate blocks whole, with the new files staged, Node 22 first on `PATH` and
  every Node suite invocation wrapped in `timeout 900`. The integrator executes the card's revert
  probe and records the reddened set.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|-------|--------|-------|------------|-----------|---------------|--------------|
| 1     | 1 | 1 | M | standard | default | none |
| 2     | 1 sequential | integration | S | standard | default | wave 1 |

## Handoff
- Source: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md`
- Scope: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md#IV-01`
- State: `planned`
- Evidence: `3714de824a6f2f17d4ef13b7b37909aa98128f90`; the finding's own observable measured at `0`, `0`, `0` after the cleanup half, against `1`, `1`, `8` at emission
- Next: `/start-impl docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846.md`
