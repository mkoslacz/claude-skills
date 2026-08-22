# Implementation Guide — make the memoized-reader observation reproducible

**Toolkit version:** 10.0.0
**Source:** `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md`
**Entry projection:** `none`
**Generated:** 2026-08-22 12:49:21 +0200
**Baseline commit:** `a3a2e86fffd7b827c68ccea680ced4a1aca1a14f` — docs: record review cycle scope-gate ledger
**Severity filter:** medium
**Start profile:** promoted
**Goal doc:** `docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260822-1249.md`

## Protected planning admission

- **Task class / route / authority:** planning / `standard/promoted` / final.
- **Required reasoning tier / start profile:** `standard` / `promoted`; a missing protected
  capability blocks rather than downgrading the measurement.
- **Expected and started base:** `a3a2e86fffd7b827c68ccea680ced4a1aca1a14f`; recovery, if
  required, follows the mandatory fast-forward instruction below.
- **Fallback:** `full-no-cache-v2` and `full-staged-v2`; the candidate remains an explicit,
  evidence-only arm.

## Scope and lineage

This is a new one-root delivery package for the separately open
`docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md#OP-01`.  The
operator authorized this scope on 2026-08-22 after the prior economics cycle stopped at its scope
gate.  The prior `CR-06` and `EFF-01` artifacts establish provenance only; they are not sources,
cards, or roots of this package.

The target is unplanned at the baseline.  `python3 references/finding_guard.py open --root .`
reported 93 open refs among 721 findings; only OP-01 is in this guide's target subset.  No previous
B0 result is reused: the earlier memo observation never obtained its second arm.  This card records
one user-authorized replacement observation of the unchanged `candidate-memoized-v2` revision.

The work measures memoization only.  It must not modify `references/finding_guard.py`, change a
reader or staged-gate default, run `candidate-role-aware-v2`, create a persistent service/store, or
claim D2 admission, performance selection, or cutover.  `full-no-cache-v2` and `full-staged-v2`
remain the actual defaults after every result.

Every generated worker prompt carries verbatim:

```text
a CLEAN tree whose HEAD is an ANCESTOR of the expected base runs git merge --ff-only <base> and PROCEEDS; only a divergent or dirty tree stops.
```

## Delivery constraints

- The implementation report contains a prospective B0 declaration before either candidate command.
  It is committed first; the fresh verifier owns the paired results on that exact report commit.
- Both arms use a detached clean worktree at that commit and one temporary, never-committed,
  guide-shaped Markdown file.  It has an `IMPL-01` source row for OP-01 and an intentionally empty
  Handoff scope, producing the same lossless scope-mismatch defect in both arms.
- The primary dimension is canonical CommonMark `core.process` calls: candidate must be strictly
  lower, with noise `0` calls.  Correctness is the same exit and normalized stdout/stderr digest.
  Tokens and money are `unavailable` unless exposed.  Wall time is recorded with a predeclared
  noise band `max(1.0 s, 25% of the control)`; it never selects a reasoning tier or default.
  Coordination is one fresh process per arm, zero retries, and no unrecorded reads/actions.
- A missing pair, parity mismatch, hidden retry, or material wall regression leaves the full default
  in place.  A favorable observation also leaves it in place because OP-01 does not authorize a
  cutover.

## Cards

### IMPL-01: Make the memoized-reader D2 shadow reproducible

**Source:** `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** M1 — evidence-only memoization measurement
**Wave:** 1
**Reasoning tier:** standard
**Starting profile:** promoted

#### Context

The behavioral source already proves the default reads equal Markdown twice and an explicit
candidate reads it once.  The missing fact is a reproducible actual guard-path observation with a
matching same-defect control.  This card supplies only that evidence; it must not equate fewer
parser calls with a faster full lifecycle gate.

#### Reading at guide time

`python3 -m unittest -v tests.test_finding_guard.MarkdownReaderCandidateDefaultTests.test_full_no_cache_is_the_actual_default_and_candidate_is_explicit`

Value at emission: `OK` — Ran 1 test; the default two-parse and explicit-candidate one-parse assertions passed.

#### What to do

1. Add a focused, test-only guard-path contract in `tests/test_finding_guard.py`.  It must exercise
   `finding_guard.main()` with the omitted `full-no-cache-v2` selection and the explicit
   `candidate-memoized-v2` flag, count canonical `core.process` calls, and prove that cache state is
   new for each route/process.  It must fail if the route flag, staged seed, result parity, or count
   relationship changes.
2. Emit a new implementation report whose B0 declaration fixes the exact report-commit, temporary
   seed bytes/digest, command launcher, primary/noise rule, all four dimensions and tolerances,
   zero-retry rule, and the operator-authorized single repeat.  Run only the full B0 control before
   that report is committed; do not append candidate results to it.
3. After that report commits, let a fresh protected verifier run exactly one fresh process per arm
   against its same staged seed.  The launcher wraps canonical `core.process`, invokes the real
   `finding_guard.main()` check path, and emits only structured route/exit/digest/count/time data.
4. Record raw results and the default-retention decision in the verification report.  No result from
   this card changes `full-no-cache-v2`, `full-staged-v2`, a dispatcher route, or any decision row.

#### Scope

- Files: `tests/test_finding_guard.py`
- New lifecycle evidence: this guide's implementation and verification reports only.
- Dependencies: none.

#### Definition of Done

- [ ] The actual `finding_guard.main()` selection path is covered for both reader routes; the
  unflagged route remains full/no-cache and the candidate needs its flag.
- [ ] The one paired observation has the same immutable report commit, staged seed bytes, exit,
  normalized diagnostics, source tree, and selected assertion in both arms.
- [ ] Candidate parser calls are strictly lower with noise zero, cache state is process-local, and
  every cost-vector field is present or literally `unavailable`.
- [ ] The B0 declaration is committed before the candidate command and records one repeat only.
- [ ] Defaults remain full/no-cache and full-staged; the report makes no D2-admission, cutover, or
  "faster gates" claim.

#### Edge cases

- One changed input byte, a parser replacement, or a fresh process must not re-use a cached answer.
- If the temporary seed is not staged, its scope mismatch is not comparable and the shadow fails.
- Equal parse results are not enough: different normalized diagnostics, an extra retry, or a
  material wall regression retains the full route.

#### Test scenarios

- **Unit:** `python3 -m unittest -v tests.test_finding_guard.MarkdownReaderCandidateDefaultTests`
  proves default/candidate behavior and the new main-path contract.
- **Integration:** the fresh verifier runs both `finding_guard.py check` reader routes against the
  same staged malformed guide and records identical defect/exit plus the parse-call vector.

#### Dependencies

- Blocked by: none.
- Blocks: outcome measurement.

## Execution plan

Runtime and workspace mode resolve from `references/runtime-execution.md`.  The test change and
report are serial; the independent verifier works in its own clean workspace after the report
commit.  Economy code may count parser calls only; a protected verifier owns the interpretation.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|---|---|---|---|---|---|---|
| 1 | protected implementation owner | IMPL-01 | M | standard | promoted | none |
| 2 | fresh protected verifier | verification | M | standard | promoted | committed implementation report |

## Handoff

- Source: `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md`
- Scope: `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md#OP-01`
- State: planned
- Evidence: `a3a2e86fffd7b827c68ccea680ced4a1aca1a14f`; source behavioral reading passed at guide emission; no candidate result has run in this package
- Next: activate direct phase driver, run one-card `begin_implementation_attempt`, then `/start-impl` this guide
