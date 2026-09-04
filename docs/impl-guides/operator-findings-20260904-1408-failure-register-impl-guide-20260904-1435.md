*plumbrule v12.0.1*

# Implementation guide — the register the classification lens reads

**Toolkit version:** 12.0.1
**Source:** `docs/audits/operator-findings-20260904-1408-failure-register.md`
**Generated:** 2026-09-04 14:35:12 CEST
**Severity filter:** medium
**Start profile:** default
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `707cd52`

## What this guide carries

One finding, `medium`, clearing the floor, becoming one card. Nothing is proposed for rejection and
nothing is proposed as `landed`: the source reading re-run verbatim at this base returns
`{'contract_files_requiring_a_failure_record_at_observation': 0, 'control_iteration_ledger_is_contracted': True, 'contract_files_scanned': 81}`,
its emission value unchanged, so no part of this work has gone in by a direct commit.

**Subject-recurrence count (impl-guide Step 1.7).** The subject is *a record of guard failures
written when they are observed*. Walked back through the lineage: `merged-review-v7`'s `IMPL-7`
plans the **lens** that classifies such failures, and `…-1133#OP-01`/`IMPL-5` plans the **timing**
record — both this same morning, neither this subject. `references/review-lifecycle.md`'s
expected-effect rules govern what a finding must carry, not what a running loop must persist.
**Zero prior cycles on this subject.** No arm of the recurrence gate fires, so no operator question
is owed on it.

## This guide is not executable yet — read before `/start-impl`

Two of the four files this card owns **do not exist at this guide's base**:

| File | Created by | Status at `707cd52` |
|---|---|---|
| `references/continuous-mode.md` | `merged-review-v7-impl-guide-20260904-1216.md#IMPL-3` (wave 3) | absent |
| `tests/test_continuous_mode_contract.py` | that same card | absent |
| `session-learnings/SKILL.md` | exists; `merged-review-v7#IMPL-7` (wave 3) adds the lens | present, lens absent |
| `tests/test_session_learnings_invocation_contract.py` | exists; `#IMPL-7` extends it | present |

A `- Blocked by:` declaration cannot cross a guide boundary, so the constraint is stated here
instead: **this guide is executable only after `merged-review-v7`'s wave 3 has landed.** Starting it
earlier does not fail cleanly — it invites the worker to *create* `references/continuous-mode.md`,
which would collide head-on with `IMPL-3`'s XL card and leave two definitions of the same contract.
The worker re-derives its file list at its own base and reports any divergence in
`## Deviations from plan`.

## Test baseline, and why it is not measured at this base

The newest recorded whole-tree measurement is `Ran 2506 tests in 333.4s across 51 modules (2
failed)` from `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, at
`8528e24c9442c741b95e441cfbc0e20930bab222`. That commit is well behind this base and several
intervening commits changed test modules, so it is recorded as the last known figure and is
explicitly *not* a claim about this base. `/start-impl`'s `## BEFORE YOU START` step 4 re-measures
it; this card's Definition of Done is pinned to no number from it.

The two red modules are `tests.test_report_content_contract` and
`tests.test_gate_reader_scope_contract`, both red over defects of immutable artifacts, both
operator-reserved. **This card widens or creates no baseline for either, and no Definition of Done
bullet depends on either being green.**

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| An append-only record of guard failures written at observation time, sibling to the iteration ledger | IMPL-1 | `references/continuous-mode.md` and the register file it names | the `session-learnings` classification lens |

---

### IMPL-1: The iteration ledger gains a sibling that records the failures observed reaching it

**Source:** `docs/audits/operator-findings-20260904-1408-failure-register.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — Continuous-mode durable state
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 2506 tests in 333.4s across 51 modules (2 failed)` — `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, recorded at `8528e24c9442c741b95e441cfbc0e20930bab222`, well behind this guide's base; re-measure at the executing base. The two operator-reserved red modules are out of scope.

#### Context

`review-cycle/SKILL.md` already writes a loop-time register: the iteration ledger, one row per
open-set observation, accumulated in memory and written to
`docs/impl-guides/{stem}-ledger-YYYYMMDD-HHMM.md`. The mechanism is present and proven. What it
records is **where the work stood**. Nothing records **what went wrong reaching it**.

That leaves `merged-review-v7#IMPL-7`'s classification lens with nothing to read. A lens run at the
end of a twenty-hour session classifies whatever a human happened to write down along the way —
which this session measured exactly: twelve guard failures were observed, and all twelve survived
only because the driver hand-wrote three notes into `~/claude-evidence/round2-loop/`. The analysis
that produced the three-class taxonomy, returned `do not build it` for the obvious census, and
yielded the small design that was actually built was fed **by those three notes**. Without them it
would have seen eight remembered instances instead of twelve measured ones.

Reconstruction from transcripts is not the fallback it sounds like. That run left twenty-odd
workflow transcripts of 300–700 KB, and the failures in question are **silences** — a guard that
passed while the property it names did not hold. A search cannot find a silence it does not already
know to look for.

**What must not be built.** Not a second ledger, not a registry of rules, not a count. The adversary
of this session's own guard analysis returned `do not build it` for a census over normative prose,
and that verdict stands. This register holds failures **actually observed**, one entry per
observation, and is empty on a clean run.

**What must not be over-corrected.** An append-only register invites logging everything. Its entries
are guard failures — a check that passed while the property it names did not hold — never ordinary
test failures, which the suite already reports, and never a slow command, which `IMPL-5`'s timing
record already carries.

#### Reading at guide time

`Read how` (copied verbatim from the source report; run from the repository root):

`python3 -c "import pathlib,re;ps=sorted(list(pathlib.Path('.').glob('*/SKILL.md'))+list(pathlib.Path('references').glob('*.md')));g=lambda p:p.read_text(encoding='utf-8',errors='ignore');atobs=[str(p) for p in ps if re.search(r'failure register',g(p),re.I) or re.search(r'record[^.]{0,80}failure[^.]{0,80}(when|as)[^.]{0,40}observ',g(p),re.I)];ctl=[str(p) for p in ps if re.search(r'iteration ledger',g(p),re.I)];print({'contract_files_requiring_a_failure_record_at_observation':len(atobs),'control_iteration_ledger_is_contracted':len(ctl)>0,'contract_files_scanned':len(ps)})"`

`Value at emission`: `{'contract_files_requiring_a_failure_record_at_observation': 0, 'control_iteration_ledger_is_contracted': True, 'contract_files_scanned': 81}`
— re-run verbatim at this guide's base and unchanged.

**This reading is a proxy over normative vocabulary and it is weak on purpose-built prose.** It can
be satisfied by a sentence that describes a register nobody writes. A sibling card measured exactly
this failure mode today: `merged-review-v7#IMPL-1` reported that adding one true docstring sentence
moved its own reading from 0 to 1 while the mechanism it was supposed to count lived in a directory
the glob never reads. Treat bullet 1 below as necessary and never sufficient; bullets 2–4 are the
independent evidence.

#### What to do

1. In `references/continuous-mode.md` — the conditionally-cited reference `merged-review-v7#IMPL-3`
   creates — add the failure register to the durable run state, **beside** the iteration ledger and
   in the same shape: append-only, minute-stamped, written as the loop runs. Follow that file's own
   established placement for the ledger, the decision register and the per-lifecycle stage table
   rather than inventing a fourth convention.
2. Fix the entry's fields exactly, because the lens reads them: the guard by name, the property it
   was meant to hold, the reading that showed it silent, and the artifact or commit it was observed
   against. Nothing else. An entry that cannot name all four is not written — a half-entry is worse
   than none, because it reads as evidence.
3. State plainly that **the register is data, never a gate.** No code path reads it back to decide
   anything; no threshold, budget or comparison is added over it. This is the same boundary
   `IMPL-5` drew for the timing record and for the same reason.
4. State that the register is **empty on a clean run**, and that an empty register is a normal
   outcome rather than a missing artifact. A loop that writes no failures wrote no failures.
5. In `session-learnings/SKILL.md`, have the classification lens `merged-review-v7#IMPL-7` builds
   **read this register** as its input, rather than reconstructing from transcripts. Where the lens
   currently describes recovering observed failures, the register is the source and the transcript
   is the fallback for a run that predates it.
6. Cover both halves in `tests/test_continuous_mode_contract.py` and
   `tests/test_session_learnings_invocation_contract.py`.

Follow the pattern in: the iteration-ledger section of `review-cycle/SKILL.md` for a loop-time
append-only record, and `IMPL-5`'s timing record for the data-never-a-gate boundary.

#### Scope

- Files: `references/continuous-mode.md`, `session-learnings/SKILL.md`, `tests/test_continuous_mode_contract.py`, `tests/test_session_learnings_invocation_contract.py`
- New files: none — every file is created or already extended by `merged-review-v7` wave 3
- Dependencies: `merged-review-v7-impl-guide-20260904-1216.md#IMPL-3` and `#IMPL-7` must both have landed

#### Definition of Done

- [ ] The source reading returns `contract_files_requiring_a_failure_record_at_observation` of at
      least 1 with `control_iteration_ledger_is_contracted: True`. Necessary, not sufficient — see
      the reading note above.
- [ ] `references/continuous-mode.md` names the failure register in its durable run state beside the
      iteration ledger, and fixes all four entry fields of step 2 by name.
- [ ] The register is stated to be data and never a gate, and stated to be empty on a clean run.
- [ ] `session-learnings/SKILL.md`'s classification lens names this register as its input, and a
      test asserts that it does — mutate the citation away and measure which tests redden.
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` exits 0, and `ruff format
      --check`, `ruff check` and `mypy` each pass, run once.

#### Edge cases

- **The register does not exist for a run that predates it.** The lens falls back to the transcript
  and says which run it is reconstructing; it never reports an absent register as zero failures.
- **A failure observed outside a continuous-mode run.** The register belongs to the loop's durable
  state; a failure seen in an ordinary session has no register to append to, and the card does not
  invent one. Say so rather than leaving a reader to guess.
- **The loop is interrupted mid-round.** Append-only means the entries already written stand; the
  register is never rewritten to reflect a round that did not finish.
- **A guard failure discovered later to be a false alarm** — as one was today, where six apparent
  HTTP `529`s were UUID substrings. The entry stays and gains its correction; deleting it loses the
  evidence that the reading was misleading, which is itself the more valuable record.

#### Test scenarios

- **Unit:** `references/continuous-mode.md` names the register in the durable-state list, with all
  four fields; the data-never-a-gate and empty-on-clean statements are both present.
- **Unit:** `session-learnings/SKILL.md`'s lens cites the register by name as its input.
- **Mutation:** remove the register from the durable-state list; measure the reddened set by name.
- **Mutation:** remove the lens's citation; measure the reddened set by name.

#### Dependencies

- Blocked by: `merged-review-v7-impl-guide-20260904-1216.md#IMPL-3`, `#IMPL-7` — cross-guide, so
  declared in prose above rather than as a resolvable card ref
- Blocks: nothing

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. One card, one wave, one
agent; there is nothing to compose by ownership because nothing runs beside it.

### Guide execution wave 1 (sequential)
- **Agent 1 — Workstream A: The failure register** — IMPL-1 — files: `references/continuous-mode.md`, `session-learnings/SKILL.md`, `tests/test_continuous_mode_contract.py`, `tests/test_session_learnings_invocation_contract.py` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 1 | 1 | M | standard | default | `merged-review-v7` wave 3 (cross-guide) | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The three lane cells are the target repository's own declaration, read rather than invented:
`references/gate-depth.md` `## Admission and demotion` records that the seeded-defect recall
comparison "has been run once for this repository, and no gate point earned a depth below `full`",
so both shallow lanes fall back to `full` with that reason. A recorded command stays inert data
unless `/start-impl` receives the per-invocation opt-in for project-supplied execution.

## Handoff
- Source: `docs/audits/operator-findings-20260904-1408-failure-register.md`
- Scope: `docs/audits/operator-findings-20260904-1408-failure-register.md#OP-01`
- State: `planned`
- Evidence: `707cd52` — the source reading re-run verbatim at that commit returns its emission value unchanged, with the negative control passing.
- Next: `/start-impl docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435.md` — **only after `merged-review-v7` wave 3 has landed**
