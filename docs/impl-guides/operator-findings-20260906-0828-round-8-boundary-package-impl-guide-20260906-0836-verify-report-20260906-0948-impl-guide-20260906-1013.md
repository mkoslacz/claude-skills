*plumbrule v12.0.1*

# Implementation guide — the selector sweep reads single selections whatever they filter by, and a guide-time reading's control key reads outside the card

**Toolkit version:** 12.0.1
**Source:** `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md`
**Generated:** 2026-09-06 10:13:00 CEST
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `22dfc09`

## Why this guide, and what round 8 already proved

Round 8 delivered five cards on the Claude harness under `D-15` and its fresh verifier found every card `verified`
and emitted two target `IV` rows on the round-8 guide: the selector sweep `IMPL-5` shipped admits a single-selection
wildcard glob over a lifecycle directory when it filters by neither report suffix (`IV-01`), and two of the guide's
own reading keys named `control_…` were the observable's complement (`IV-02`). This is the direct target-IV replan
the phase machine owns for that shape: two cards, one agent, one wave, both `standard` under `D-15`. The round-8 guide
stays closed; nothing here rewrites a committed artifact.

## Triage notes (Step 1)

Two findings clear the `medium` filter; both become cards. No rejection and no `landed` row is proposed.

### Recurrence (Step 1.7) — attempted cycles per subject, from the lineage

- **Lifecycle-globbing selectors (IV-01).** Round 8, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836.md#IMPL-5`
  (`verified`) closed `OP-05` and `OP-14`; the sweep it shipped is what the verifier measured incomplete. A converged
  cycle whose subject grew a fresh finding — **attempted = 0** for the new identity.
- **Guide-time reading control keys (IV-02).** Never carded; the shape was written by the round-8 planner and read by
  the round-8 verifier. **attempted = 0.**

### Paperwork spinning (Step 1.8)

Neither subject has a paperwork cycle: `IV-01`'s only prior cycle changed a test module and two call sites' subject.

### Three hazards for the writers

1. **Mandatory-path file.** `impl-guide/SKILL.md` is on the mandatory path (40,693 B, 3,207 B under its target); the
   context-budget re-record is the integration writer's step, never the card's. `start-impl/SKILL.md` is touched by no card.
2. **The sweep reads test modules as text, never imports them**, and excludes its own text and fixtures by construction;
   the two `tests/test_skill_behaviour.py` call sites become exact paths, so the sweep's own live census reads 0.
3. **Table cells.** No raw bar character inside a Markdown table cell, in prose or in a code span; alternations are
   tuples in code and words in prose.

---

### IMPL-1: The sweep flags a single-selection lifecycle glob whatever it filters by, and the two live sites read exact paths

**Source:** docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md#IV-01
**Severity/Priority:** medium
**Workstream:** A — the sweep and the control-key rule
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Test baseline:** `Ran 2967 tests in 268.1s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `3afe70d0cee11934509c53cc5d16836745ac44ae`

#### Context

`lifecycle_glob_selector_offenders` (round 8, `IMPL-5`) flags a wildcard glob reaching a lifecycle directory only when
its statement names exactly one of `impl-report`/`verify-report`. `tests/test_skill_behaviour.py` lines 5383 and 5407
read `next((root / "docs/impl-guides").glob("*impl-guide*.md"))` — a single-guide selection with no suffix filter,
`F-30`'s shape minus the filter; the sweep returns no offender for that source, and a fixture whose name contains
`impl-guide` would re-create `F-30` silently.

#### Reading at guide time

`python3 -c "import sys,re,pathlib;sys.path.insert(0,'.');from tests.test_falsifiable_card_contract import lifecycle_glob_selector_offenders as f;s='guide = next((root / '+chr(34)+'docs/impl-guides'+chr(34)+').glob('+chr(34)+'*impl-guide*.md'+chr(34)+'))';t=pathlib.Path('tests/test_skill_behaviour.py').read_text();print({'sweep_admits_a_single_selection_lifecycle_glob':f([('f.py',s)])==[],'live_single_selection_sites':len(re.findall(r'next\(\(root / .docs/impl-guides.\)\.glob\(',t))})"` — run from the repository root.

Value at emission: ``{'sweep_admits_a_single_selection_lifecycle_glob': True, 'live_single_selection_sites': 2}``

#### What to do

1. Widen the rule's third arm in `tests/test_falsifiable_card_contract.py`: a wildcard glob reaching `docs/impl-guides`
   or `docs/audits` whose result is consumed by a single selection — `next(`, an index `[0]`, or a one-element
   unpacking — is an offender whatever it filters by; a call whose every match is read stays a corpus sweep.
2. Fix the two `tests/test_skill_behaviour.py` call sites to exact paths (the fixture chain names its files; read them
   by name, not by pattern).
3. Tests: the widened arm over a fixture with the round-8 verifier's exact source line → one offender; over a corpus
   sweep → none; the live census `test_no_tracked_test_module_offends` stays green over the edited tree.

#### Scope
- Files: `tests/test_falsifiable_card_contract.py`, `tests/test_skill_behaviour.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `sweep_admits_a_single_selection_lifecycle_glob: False` and `live_single_selection_sites: 0`, the declared negative control unchanged
- [ ] `python3 -m unittest tests.test_falsifiable_card_contract tests.test_skill_behaviour` exits 0 apart from the context-budget figures the integration writer re-records
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A single selection over a non-lifecycle directory is not the sweep's business.
- The sweep never imports a test module; the consumption shape is read from the statement's text.

#### Test scenarios
- **Unit:** the verifier's source line → offender; a `for` over every match → none; the edited `test_skill_behaviour.py` → none.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-2: A guide-time reading's control key reads outside the card's own scope, and a reader says so

**Source:** docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md#IV-02
**Severity/Priority:** medium
**Workstream:** A — the sweep and the control-key rule
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Test baseline:** `Ran 2967 tests in 268.1s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `3afe70d0cee11934509c53cc5d16836745ac44ae`

#### Context

Two of round 8's five reading cells carried a key named `control_…` that was the observable's own complement
(`control_alias_pair_today` called `launch_pair` with the alias the card teaches it to refuse; `control_glob_present_today`
tested for the glob the card removes), so the DoD line "control unchanged" was unsatisfiable by construction and the
verifier had to decide case by case. Nothing in the toolkit reads for the shape.

#### Reading at guide time

`python3 -c "import pathlib,re;g=pathlib.Path('impl-guide/SKILL.md').read_text();ts=sorted(pathlib.Path('tests').glob('test_*.py'));print({'impl_guide_requires_a_control_key_the_repair_cannot_move':bool(re.search(r'control[^.]{0,200}outside the card',g,re.I)),'a_reader_flags_a_control_key_the_repair_moves':any(any(re.search(r'def (test_)?[a-z_]*control[a-z_]*'+w+r'[a-z_]*\(',p.read_text()) for w in ('key','moved')) for p in ts)})"` — run from the repository root.

Value at emission: ``{'impl_guide_requires_a_control_key_the_repair_cannot_move': False, 'a_reader_flags_a_control_key_the_repair_moves': False}``

#### What to do

1. `impl-guide/SKILL.md` (the card-format or Step 3 text that describes the guide-time reading): one sentence — a
   reading key named `control` must read something outside the card's own scope of changes, so the repair cannot move it;
   the negative control the source report declares is a different input, not a key.
2. A reader in `tests/test_falsifiable_card_contract.py` (beside `card_reading_command`): for every card of a staged or
   committed post-rule guide, a `control`-named key whose expression names a path or symbol the card's `- Files:` line
   declares it changes is a defect named by card and key; the round-8 guide's two cells are the fixture that must be
   flagged, and this guide's own two cells (which read a different module in place of the subject) must pass.
3. Tests: the fixture cells → two defects; a cell whose control reads `references/version-display.md` → none.

#### Scope
- Files: `impl-guide/SKILL.md`, `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `impl_guide_requires_a_control_key_the_repair_cannot_move: True` and `a_reader_flags_a_control_key_the_repair_moves: True`, the declared negative control unchanged
- [ ] `python3 tools/skill_payload_budget.py` exits 0
- [ ] `python3 -m unittest tests.test_falsifiable_card_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A key named `control_…_found` or `control_…_read` that reads only the subject's existence is a control by the rule's letter; the reader flags a key whose expression touches a declared path or symbol, not the word.
- The rule is prospective: the committed round-8 guide is read as a fixture, never edited.

#### Test scenarios
- **Unit:** the two round-8 cells → flagged; this guide's cells → clean; the skill sentence reader → present.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Single-selection arm of the lifecycle-glob sweep | IMPL-1 | `tests/test_falsifiable_card_contract.py` | every test module |
| Control-key scope reader | IMPL-2 | `tests/test_falsifiable_card_contract.py` | every staged guide |

**Note:** Cards that CREATE patterns must be implemented BEFORE cards that USE them. The execution plan below reflects this.

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and
dependencies first; split by tier/profile only when the launch call requires it. All waves remain
inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That
attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent
owns its listed files, and no agent line carries a tier range.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: the sweep and the control-key rule** — IMPL-1, IMPL-2 — files: `tests/test_falsifiable_card_contract.py`, `tests/test_skill_behaviour.py`, `impl-guide/SKILL.md` — complexity: M — reasoning: standard

### Integration (after the last wave) — the integration writer
- Re-record the context budget (`python3 <resolved-toolkit>/tools/context_budget_rerecord.py apply`, then `check`), run `./install.sh`, take the whole-tree verdict and diff its record-set block against the previous integration commit's, and close the wave through `tools/codex_wave.py close` and `close --integration` when the wave ran on Codex.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 1 | 2 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The three lane cells are the target repository's own declaration, read rather than invented:
`references/gate-depth.md` admits no gate point below `full` for this repository, so both shallower
lanes record `full` with that reason, and the full lane is the published runner.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md`
- Scope: `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md#IV-01`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md#IV-02`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md`
