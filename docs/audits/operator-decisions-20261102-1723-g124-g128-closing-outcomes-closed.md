# Operator decisions — 16.9.0 closing outcomes owed by G-124 and G-128, closed by operator decision

**Generated:** 2026-11-02 17:23:22
**Source:** Mateusz in this session's chat, 2026-11-02: "G124 i g128 zamknac jako landed, i 2 i 3 przez pragmatic review"; standing instruction "nie pytaj tylko działaj"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `a6788543cb03baf1cf5c6c279eaa2e591c77e37d`

## Context

`docs/audits/operator-decisions-20261028-2110-part-three-admission.md#G-124` released 16.9.0 part 2 without the closing outcome of its guide's eight roots, and `docs/audits/operator-decisions-20261029-0350-part-three-closure.md#G-128` did the same for part 3's two roots. Both kept those outcomes "owed and not claimed achieved". The two guides are `docs/impl-guides/pragmatic-review-report-v23-impl-guide-20261028-0830.md` (roots pragmatic reviews v23 to v30) and `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md` (roots v31 and v32).

Every root finding is already closed: its card was `verified` by the independent verification of its guide, or its sole Source was closed by the committed decisions G-119, G-122 and G-126. So no finding is open, and a `landed` finding row cannot apply. `references/review-lifecycle.md` admits `landed` only for a finding no card planned, and the planned-work rule strips a `landed` row that names a carded finding. What G-124 and G-128 left open is only the closing outcome pass, which no lifecycle state records. This register closes that pass on the terms `landed` asks for: a resolved delivery commit, a reading a third party re-runs, and its value at decision. Those are the independent verifier's own `## Effect readings` of each guide:

- part 2: `docs/impl-guides/pragmatic-review-report-v23-impl-guide-20261028-0830-verify-report-20261028-1951.md`, committed in `ad0d97a5d63a9eec349395dcddbfa041582bf01a`, 15 effect rows, one per verified card. Pragmatic review v29 `CR-01` was closed `landed` by G-119 before planning, and the sole Source of the partial `IMPL-16` (v30 `CR-02`) was closed by G-122.
- part 3: `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120-verify-report-20261029-0256.md`, committed in `60dfed7f3a0c9a108113cfc6ca02effd7f89b275`, 7 effect rows, one per verified card. The verifier read v32 `CR-04`'s effect itself for the partial `IMPL-6`, and G-126 discharged it.

16.10.0 and 16.11.0 were built and released on top of both rounds, and their own whole-tree gates were green (16.11.0: 5,896 tests, 0 failed).

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-152 | Run the closing outcomes G-124 (eight roots of part 2) and G-128 (two roots of part 3) still owe? | no: closed by operator decision, on landed terms | The ten roots' closing outcome pass is no longer owed. The effect evidence for 16.9.0 is the two verifications' `## Effect readings` named above, each with its committed report, reading and measured value; this register restates none of them. No `/outcome-review` runs for these roots, no outcome is claimed `achieved` by an outcome review, and no finding row, card status or earlier decision changes. A later `/outcome-review` of any of these roots remains legal and would take precedence as a measurement | Mateusz ("G124 i g128 zamknac jako landed", 2026-11-02) | approved |

## Handoff
- Source: `operator chat 2026-11-02`
- Scope: none — this register decides no finding; G-152 retires the closing outcome pass G-124 and G-128 left owed
- State: `reviewed`
- Evidence: `ad0d97a5d63a9eec349395dcddbfa041582bf01a`; `60dfed7f3a0c9a108113cfc6ca02effd7f89b275`
- Next: none
