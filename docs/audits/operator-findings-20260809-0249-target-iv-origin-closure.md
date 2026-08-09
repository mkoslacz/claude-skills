# Operator findings — retain originating source closure through a target-IV replan

**Generated:** 2026-08-09 02:49:00 +0200
**Toolkit version:** 7.2.0
**Source:** operator's active delivery requirements and the independently verified comment-controls IV on 2026-08-09
**Target:** Markdown-authoritative target-IV replan contract and lifecycle closure derivation
**Route:** `direct-change`
**Baseline commit:** `77a6595e26e7622d1e15c82dce21e9bdde75f383` — docs: verify comment controls implementation

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | A target IV repair must close its originating source finding as well as the IV after an independently clean verification; no lifecycle rule may silently leave a partial source ref open or permit an invalid replan. | E-01, E-02, E-03, E-04, E-05 | OP-01 |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | active conversation, 2026-08-08 to 2026-08-09 | The delivery contract requires every source ref and its target IV/EFF to close through independent verification, forbids weakening lifecycle semantics, and requires a partial card to be repaired through its emitted IV before outcome. | observed | B-01 |
| E-02 | local | `docs/impl-guides/operator-findings-20260808-2137-comment-controls-impl-guide-20260808-2137-verify-report-20260809-0239.md#IV-01` | The fresh verification marks the original `IMPL-02` partial and emits one current IV for its delayed-init listener leak and short-mobile overlay collision. | observed | B-01 |
| E-03 | local | `python3 references/finding_guard.py open --root .`, 2026-08-09 02:48 +0200 | The authoritative Markdown graph lists both the originating `...comment-controls.md#OP-02` as `verification open` and the new `...verify-report-20260809-0239.md#IV-01` as `unplanned`. | observed | B-01 |
| E-04 | local | `references/review-cycle-phase-contract.py:1473-1539` | The direct target-IV admission accepts a guide rooted only in the current verification head and rejects every card source outside the emitted current IV set; it then resets target findings to the IV set only. | observed | B-01 |
| E-05 | local | `references/finding_guard.py:1641-1684` | Markdown closure is direct: a finding closes only when all cards in one guide group that cite that finding have an independent `verified` outcome. A future direct-IV card that cannot cite its originating OP cannot close the still-partial OP. | observed | B-01 |

**Deterministic web decision:** `Web: skip`. E-02–E-05 are current, sufficient local
evidence for a repository-internal lifecycle contract; no external API, standard, or unstable claim
can change the target, severity, acceptance observation, or execution preview.

## Conflicts

None.

## Assumptions

None.

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-02–E-05 | The target is the in-memory phase contract plus its Markdown-derived source mapping, not comment product behavior, SPA CZ Admin, a consumer project, or legacy backlog. | cleared |
| G-ACCEPTANCE | E-01–E-05 | A valid exact provenance route can be tested before replan, and a verified repair card can be observed by the Markdown guard to close both its source OP and current IV. | cleared |
| G-REFERENCE | E-02–E-05 | The current verify report, phase contract, guard closure algorithm, and live open-set observation have been read. | cleared |
| G-CONFLICT | E-01–E-05 | The direct-IV admission rule and Markdown closure rule agree on their local guarantees but conflict in this combined partial-source path; the repair must preserve both rather than choose either. | cleared |
| G-EVIDENCE | E-02–E-05 | The finding rests only on observed repository behavior and code, not model inference. | cleared |
| G-INJECTION | E-02–E-05 | No unauthored source addressed the agent with an instruction. | not-triggered |
| G-WEB | E-02–E-05 | The deterministic local-only decision is satisfied. | cleared |
| G-DECISION | E-01–E-05 | The operator's closure requirement selects strict, finite provenance rather than an arbitrary extra-source or general ancestry mechanism. | cleared |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | high | review-cycle lifecycle integrity | A direct target-IV guide can currently cite only its emitted IV, while the Markdown guard can close the originating partial OP only through a later verified card that also cites that OP. A compliant direct-IV repair therefore cannot make the source branch fully closed; any workaround either fails pre-start admission or leaves the original finding permanently open. Add one finite, typed origin-provenance admission route that retains the exact original OP only when it is demonstrably the sole source of the card named by the direct IV, preserves the singleton dirty-head guide source, and resets the target subset to both refs. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260809-0249-target-iv-origin-closure.md#OP-01` | A direct-IV replan with exact typed origin provenance is accepted only when the current head, original guide card, original OP, and card-source set form the one valid finite chain; a verified repair card citing that exact IV and OP closes both refs in `finding_guard.py open`. | Add direct positive and refusal tests to `tests/test_review_cycle_phase_contract.py`, add a Markdown-closure fixture to `tests/test_finding_guard.py`, then run `python3 -m unittest tests.test_review_cycle_phase_contract tests.test_finding_guard`. | The current direct admission rejects an OP source beside the IV, and the live open graph retains both `...comment-controls.md#OP-02` and `...verify-report-20260809-0239.md#IV-01`. |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | Add a separate immutable, finite direct-origin provenance type and admission branch; require singleton direct dirty head, exact direct IV, exact original-guide-card-to-OP linkage, exact two-ref source set on every target card, and target/open reset to those same refs. Preserve the existing direct-only, carried, and recarried routes. | Positive/negative phase-machine tests and mutations prove every relation; guard fixture proves a later verified repair card closes both the original OP and IV; full gates remain green. | E-02–E-05. | General ancestry lists, filesystem discovery, a graph/state store, arbitrary extra source refs, edits to committed lifecycle artifacts, comment UI changes, SPA CZ Admin, consumer Firebase projects, and legacy backlog. |

## Handoff

- Source: operator delivery requirement and E-01–E-05
- Scope: `OP-01`
- State: reviewed
- Evidence: baseline `77a6595e26e7622d1e15c82dce21e9bdde75f383`; exact live open-set observation and phase/guard readings above
- Next: `/impl-guide docs/audits/operator-findings-20260809-0249-target-iv-origin-closure.md low`
