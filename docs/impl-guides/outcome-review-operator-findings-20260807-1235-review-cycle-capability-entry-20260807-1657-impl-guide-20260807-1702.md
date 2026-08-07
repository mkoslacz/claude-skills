# Implementation Guide — restore the reference-backed `capability` contract

**Source:** `docs/audits/outcome-review-operator-findings-20260807-1235-review-cycle-capability-entry-20260807-1657.md`
**Previous attempts on the overlapping subject:** `docs/impl-guides/review-cycle-capability-20260807-1237.md` and `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md`
**Generated:** 2026-08-07 17:02:00 +0200
**Baseline commit:** `1736ec0e4459800df4e8f64080853b0a83b478c6` — feat: add Review Cycle briefs and comment controls
**Severity filter:** medium — `EFF-01` is included
**Toolkit version:** 7.1.1

---

## Scope and recurrence

| Finding | Severity | Card | Required observable |
|---|---|---|---|
| `docs/audits/outcome-review-operator-findings-20260807-1235-review-cycle-capability-entry-20260807-1657.md#EFF-01` | ⚠️ med. | IMPL-01 | `capability` requires an exact target, reference evidence, and independently checkable outcome(s), then writes its canonical operator-findings report as the first `/impl-guide` source. A separate `direct-change` route continues to accept target + outcome(s) without reference evidence. |

The subject has one completed delivery cycle: the combined guide's IMPL-01 implemented source ingress
and the independent outcome review emitted `EFF-01` because it made reference evidence optional. The
older capability plan is a predecessor that was folded into that combined execution, not a second
completed attempt with its own post-implementation finding. This is below the Step 1 recurrence gate.
The operator has additionally required this bounded repair → verify → outcome loop to continue until
the target effect is measured, so this card does not widen into legacy review work.

The existing direct-change routing fixtures are evidence that a reference-free route is needed; they
are not authority to weaken the historical `capability` contract. Do not edit the committed source
reports, earlier guides, implementation reports, or verification reports.

### IMPL-01: Split the reference-backed and reference-free Review Cycle entries

**Source:** `docs/audits/outcome-review-operator-findings-20260807-1235-review-cycle-capability-entry-20260807-1657.md#EFF-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — capability entry contract
**Reasoning tier:** high

#### Context

`review-cycle/SKILL.md` currently treats `capability` as a direct-change route: target and
independently checkable outcomes are sufficient, while reference evidence is optional. That is useful
for an operator's direct request, but it does not satisfy the historical source finding whose
observable explicitly requires target + reference + outcome. The outcome review confirms that source
ingress and standard lifecycle routing work; only this input boundary failed to move.

The repair must make the distinction visible where an operator chooses a pipeline, in the detailed
source-report authoring reference, and in a mutation-resistant contract test. Both entries still
produce the same canonical operator-findings report and use the same standard lifecycle afterwards;
they are alternative ingress contracts, not two executors or state models.

#### What to do

1. Make `capability` explicitly reference-backed: it requires an exact target, at least one concrete
   reference artifact or specification, and one or more independently checkable outcomes. If only the
   reference is missing, ask for that blocking input and do not silently route it as `direct-change`.
2. Add or make explicit a separate `direct-change` entry for a target plus independently checkable
   outcome(s) with no reference evidence. An explicitly named existing report or guide must still
   select `delivery`; neither entry may infer or absorb legacy findings.
3. Keep the canonical source-report shape, first-guide root, target lineage, global open-set view,
   scope gate, no-auto-invoke boundary, and fresh verification/outcome steps identical for both
   entries. Update `references/review-cycle-change-entry.md` so its authoring steps and examples say
   which route requires reference evidence and which does not.
4. Update the focused contract tests so they prove both positive contracts and both discriminating
   failures. The reference-free EN/PL routing cases must remain valid direct-change examples;
   `capability` without a reference and a direct change made to require one must each redden an exact
   named test. Do not edit the historical capability plan merely to make a new test pass.
5. Keep `review-cycle/SKILL.md` at or below its 30,000-byte target. Move only conditional authoring
   detail to the existing shared reference if space is needed; do not raise a budget or add a waiver.

#### Scope

- Files: `review-cycle/SKILL.md`, `references/review-cycle-change-entry.md`, `tests/test_review_cycle_change_brief_contract.py`
- New files: none expected
- Dependencies: none
- Explicitly out of scope: committed lifecycle artifacts, `tests/fixtures/skill-behaviour/routing-briefs.json` unless the existing direct-change examples genuinely need a mechanically equivalent label update

#### Definition of Done

- [ ] `capability` visibly requires target + reference evidence + independently checkable outcome(s),
      and says that its report is the first `/impl-guide` source.
- [ ] `direct-change` visibly accepts target + outcome(s) without reference evidence and follows the
      same canonical source-report and lifecycle route.
- [ ] A missing reference for `capability` has one deterministic result: ask only for reference
      evidence; it does not silently downgrade to `direct-change` or import backlog.
- [ ] The source-report authoring reference names the route-specific input rule while preserving
      canonical `OP-nn`, expected-effect, Handoff, lineage, scope, and lifecycle rules.
- [ ] Focused contract tests cover both inputs and mutation probes prove that relaxing the
      `capability` requirement or adding a reference prerequisite to `direct-change` reddens the
      matching named test.
- [ ] `python3 -m unittest tests.test_review_cycle_change_brief_contract`,
      `python3 -m unittest tests.test_skill_behaviour`,
      `python3 references/finding_guard.py check --root . --base HEAD`, and
      `python3 tools/skill_payload_budget.py` pass.
- [ ] The full repository gate block in `CLAUDE.md` passes, except for separately evidenced,
      pre-existing failures outside this scope.

#### Edge cases

- A screenshot, local path, URL, specification, or design file is reference evidence only when the
  operator actually supplies it; a stale nearby report is not a substitute.
- If an operator supplies reference evidence but asks only for a direct change, route selection must
  be explicit rather than inferred from file proximity.
- `direct-change` and `capability` must not mint differently shaped reports, duplicate an open-set
  register, or create a separate implementation or closure mechanism.
- The test must read the committed historical capability plan only as integrity evidence; it must not
  claim that a retrospective artifact contains the repaired contract.

#### Test scenarios

- **Unit:** a `capability` request with target + reference + checkable outcome(s) is accepted; the
  same request without reference evidence requests precisely that missing input.
- **Unit:** EN and PL direct-change requests with target + checkable outcome(s) remain valid without
  reference evidence; making the direct route reference-backed reddens its named test.
- **Mutation:** replacing `capability`'s reference requirement with optional wording reddens the
  capability test, while replacing direct-change's reference-free wording with a prerequisite reddens
  the direct-change test.
- **Integration:** `finding_guard.py` parses a representative direct-change operator report and the
  full behavioural fixture still routes its direct-change examples to `review-cycle`.

#### Dependencies

- Blocked by: none
- Blocks: the fresh independent verification and the follow-up outcome review for `EFF-01`

## New patterns this guide introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Two explicit change-entry contracts with one canonical lifecycle | IMPL-01 | `review-cycle/SKILL.md`, `references/review-cycle-change-entry.md` | all future Review Cycle change requests |

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.

### Round 1 — `high`

- **Agent 1 — Workstream A: capability entry contract** — IMPL-01 — files:
  `review-cycle/SKILL.md`, `references/review-cycle-change-entry.md`,
  `tests/test_review_cycle_change_brief_contract.py` — complexity: M — reasoning: high

### Round 2 — integration

- Run the focused tests, the complete `CLAUDE.md` gate block, and the lifecycle check after the
  implementation report is staged. Preserve all staged verification and outcome artifacts from the
  preceding cycle.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---:|---|---|---|---|
| 1 | 1 | IMPL-01 | M | high | none |
| 2 | 1 sequential | integration | M | high | Round 1 |

## Verification gates

```bash
python3 -m unittest tests.test_review_cycle_change_brief_contract
python3 -m unittest tests.test_skill_behaviour
python3 -m coverage run --branch -m unittest discover -s tests -t .
python3 -m coverage report --include='references/finding_guard.py' --fail-under=91
python3 -m coverage report --include='tools/*' --fail-under=83
python3 references/finding_guard.py check --root . --base HEAD
python3 tools/skill_payload_budget.py
python3 -m ruff format --check .
python3 -m ruff check .
python3 -m mypy
git ls-files -z -- '*.sh' | xargs -0 --no-run-if-empty shellcheck --severity=error
cd design-prototype/tools && npm ci && npm audit --json > /tmp/npm-audit.json || true
cd design-prototype/tools && node quality/check-npm-audit.js /tmp/npm-audit.json
cd design-prototype/tools && npm run test && npm run test:coverage && npm run format:check && npm run lint
```

## Handoff

- Source: `docs/audits/outcome-review-operator-findings-20260807-1235-review-cycle-capability-entry-20260807-1657.md`; previous attempts `docs/impl-guides/review-cycle-capability-20260807-1237.md`, `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md`
- Scope: `docs/audits/outcome-review-operator-findings-20260807-1235-review-cycle-capability-entry-20260807-1657.md#EFF-01`
- State: `planned`
- Evidence: baseline `1736ec0e4459800df4e8f64080853b0a83b478c6`; guide checked with `python3 references/finding_guard.py check --root . --base HEAD` after staging
- Next: `/start-impl docs/impl-guides/outcome-review-operator-findings-20260807-1235-review-cycle-capability-entry-20260807-1657-impl-guide-20260807-1702.md`
