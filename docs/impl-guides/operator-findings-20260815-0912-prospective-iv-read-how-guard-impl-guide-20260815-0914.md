# Implementation guide — prospective IV `Read how` guard

**Toolkit version:** 7.3.0
**Generated:** 2026-08-15 09:14:29 +0200
**Source:** `docs/audits/operator-findings-20260815-0912-prospective-iv-read-how-guard.md`
**Context only:** `docs/audits/outcome-review-operator-findings-20260814-1404-probe-worktree-correction-and-bloat-proof-impl-guide-20260814-1404-verify-report-20260814-2212-20260815-0106.md#EFF-01` is immutable historical evidence, not this card's source or a report to edit.
**Severity filter:** `medium` — includes `OP-01`.
**Planning baseline:** committed `5d008d0e93b93093372074ec917679d799f8345e`. Preserve all foreign worktree changes and temporary data; do not stage, reset, stash, or absorb it.

## Objective

Make the mutable `impl-verify` report template reject the emission failure that made the historical
outcome review inadmissible: an IV's `Read how` must name an exact command or named manual
observation, plus any required fresh fixture/root setup. This is a prospective delivery-evidence
guard. It does not rewrite a committed source report, reclassify `EFF-01`, or create another
lifecycle authority.

## Triage and recurrence

`OP-01` is a new direct-change finding about a mutable template/test boundary. The older `EFF-01`
is context only; it is immutable historical evidence and has no prior delivery cycle for this new
prospective guard. The operator explicitly authorized this guard and the separate later decision for
the historical EFF.

### IMPL-01: Require self-contained IV measurements in the verification template

**Source:** `docs/audits/operator-findings-20260815-0912-prospective-iv-read-how-guard.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — prospective IV measurement contract
**Reasoning tier:** standard

#### Context

`impl-verify/SKILL.md` emits `## Expected effects` for new IV findings, but its worked template
permits vague `Read how` text such as “Run that test” or “Run the runtime/integration contract.” A
third party cannot reproduce such a reading, especially when a disposable root is necessary. The
prevention point is the live report template and a focused contract that reads it.

#### What to do

1. Clarify the `impl-verify` verification-report template: every emitted IV's `Read how` names an
   exact executable command or a named manual observation, and includes the exact fresh
   fixture/root setup whenever the reading needs one. Explicitly reject pronoun-only placeholders
   and inferred contracts.
2. Replace the template's worked IV rows with self-contained examples. Retain the existing
   expected-effects table shape and the boundary that an IV observes its own symptom rather than a
   card's DoD.
3. Add a focused behavioral contract in `tests/test_skill_behaviour.py` that reads the live
   `impl-verify` template, not a copied string. It must discriminate a compliant exact command, a
   named-manual-observation alternative, vague wording, and a missing required fixture/root clause.
4. Prove non-vacuity with in-memory mutations: changing compliant `Read how` into `Run that test`
   and removing its fixture/root setup must each redden the focused contract; an unrelated
   wording-only control must remain green. Do not turn `finding_guard.py` into a semantic-language
   parser and do not add a report registry.
5. Re-measure the mandatory-path context fixture for the `impl-verify` instruction change. Keep
   existing ceilings unless the headroom rule requires a new value. Run `./install.sh` because a
   skill instruction changes.

#### Scope

- Files: `impl-verify/SKILL.md`, `tests/test_skill_behaviour.py`, `tests/fixtures/skill-behaviour/context-budget.json`
- New files: none
- Dependencies: none
- Explicitly out of scope: committed reports, `references/finding_guard.py`, managed-worktree
  behavior, clone/marker/state mechanisms, and the historical `EFF-01` decision row.

#### Definition of Done

- [ ] The live template states the self-contained exact-command/named-observation rule and the
  fixture/root condition without changing the four-column expected-effects shape.
- [ ] Its worked IV rows demonstrate the rule rather than leaving “that test” or inferred setup.
- [ ] One focused contract reads the live template and fails on vague wording and missing required
  fixture/root conditions, while accepting the named-manual-observation branch.
- [ ] The two semantic in-memory mutations redden exactly the focused contract; the wording-only
  control is green.
- [ ] Existing expected-effects wiring, report-template, runtime, context-budget, lifecycle, and
  repository quality gates pass; `impl-verify/SKILL.md` remains below its 30,000-byte target.
- [ ] `finding_guard.py check --root . --base HEAD` passes after the implementation report is staged.

#### Edge cases

- A manual observation is valid only when it names what is read and by whom; do not require a shell
  command for an external observable.
- A simple repository test may need no fresh fixture clause; a disposable-root or managed-worktree
  observation must name its setup rather than rely on surrounding prose.
- The test proves a prospective boundary and must not claim that a historical committed report was
  repaired.

#### Test scenarios

- **Unit:** parse the live template and verify compliant exact-command and named-manual examples.
- **Mutation:** replace a compliant Read how with `Run that test`; remove the required fresh
  fixture/root wording; each makes the focused contract fail. A punctuation-only control stays green.
- **Integration:** existing expected-effect wiring and documented report-template contracts remain
  green, as do context-budget and lifecycle checks.

#### Dependencies

- Blocked by: none
- Blocks: fresh independent verification and a new outcome review for `OP-01`.

## New patterns this guide introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Self-contained IV `Read how` contract | IMPL-01 | `impl-verify/SKILL.md`, `tests/test_skill_behaviour.py` | every future `impl-verify` report that emits an IV |

## Execution plan

Runtime and workspace mode: shared source directory, one sequential standard-reasoning workstream.
The template, its direct contract, and context remeasurement overlap, so parallel edits would not
improve safety or speed.

### Guide execution wave 1 — `standard` (sequential)

- **Agent 1 — Workstream A: prospective IV measurement contract** — IMPL-01 — files:
  `impl-verify/SKILL.md`, `tests/test_skill_behaviour.py`,
  `tests/fixtures/skill-behaviour/context-budget.json` — complexity: S — reasoning: standard

### Guide execution wave 2 — integration (sequential)

1. Run the new focused template contract, expected-effects and documented-report-template contracts,
   context-budget tests, `./install.sh`, and the full quality block.
2. Stage only attributed files plus the minute-stamped implementation report, run the lossless
   check, and commit. Preserve `tmp.*/probe`, `claude-501`, and all unrelated temporary data.
3. In a fresh context, run `/impl-verify` on this exact guide and report, then run a fresh
   `/outcome-review` on `operator-findings-20260815-0912-prospective-iv-read-how-guard.md`.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---|---|---|---|---|
| 1 | 1 sequential | IMPL-01 | S | standard | none |
| 2 | 1 sequential | integration | S | standard | wave 1 |

## Quality gates

```bash
python3 -m unittest tests.test_skill_behaviour
python3 -m unittest tests.test_runtime_execution_contract
python3 -m coverage run --branch -m unittest discover -s tests -t .
python3 -m coverage report --include='references/finding_guard.py' --fail-under=91
python3 -m coverage report --include='tools/*' --fail-under=83
python3 references/finding_guard.py check --root . --base HEAD
python3 tools/skill_payload_budget.py
python3 -m ruff format --check .
python3 -m ruff check .
python3 -m mypy
git ls-files -z -- '*.sh' | xargs -0 --no-run-if-empty shellcheck --severity=error
```

Then run the Node 22 npm gates in `design-prototype/tools` exactly as `AGENTS.md` specifies. Run
`./install.sh` after the skill-instruction change. This guide does not authorize an upgrade from the
repository-required Node 22 coverage runtime.

## Handoff

- Source: `docs/audits/operator-findings-20260815-0912-prospective-iv-read-how-guard.md`
- Scope: `docs/audits/operator-findings-20260815-0912-prospective-iv-read-how-guard.md#OP-01`
- State: planned
- Evidence: baseline `5d008d0e93b93093372074ec917679d799f8345e`; E-01 through E-04 in the source report
- Next: `/start-impl docs/impl-guides/operator-findings-20260815-0912-prospective-iv-read-how-guard-impl-guide-20260815-0914.md`
