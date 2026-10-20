# Operator decisions — delegation cycle repair scope

**Generated:** 2026-10-20 09:17:43
**Source:** operator answers in session, 2026-10-20 — Mateusz replied `all-recommended` (`D1-A`, `D2-A`) to the two-decision walkthrough this session displayed from the operator notes of `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-0310.md`, for the cycle `docs/impl-guides/review-cycle-delivery-20261019-0416.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `dd3e1e729fffd682bb36befdb10f28d64eaec7fd`

## Context

The cycle's first verification left two operator questions. Its Recommendation records that `c7a288a5`, written by the integration owner in a card's files, reversed G-07's eviction of a cached provenance success over pruned commits (`docs/audits/operator-decisions-20261019-2106-delegation-cycle-final-gate-repairs.md`) without a decision row. Its notes on `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md#IMPL-20` ask whether G-08's `Global` strict supersession reading also covers repository-wide scans.

Measured before the second question was asked: on SPA's documentation clone at `4b348882`, `round_close.py resume --guide docs/impl-guides/code-review-report-v1-impl-guide-20261008-2225.md --verification docs/impl-guides/code-review-report-v1-impl-guide-20261008-2225-verify-report-20261017-1712.md --ledger docs/cycle-state/review-cycle-delivery-20261008-2115-ledger-20261009-0131.md` prints `round close blocked: Superseded report section needs exactly one This report supersedes <path> sentence` at `dd3e1e72`, and prints the same with `_declared_successors` read leniently: SPA's committed P2 (`docs/impl-guides/code-review-report-v1-impl-guide-20261008-2225-impl-report-20261016-1223.md`, `464028c4`) is that guide's own report, which the strict reading of `_attempt_successors` and `attempt_lineage` refuses. Its section names exactly one earlier implementation report of the same guide, without the canonical sentence.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-10 | Does `c7a288a5` stand, or does the provenance memo return to G-07's per-hit `git cat-file` probe with a changed IMPL-2 Definition of Done? | D1-A | `c7a288a5` stands as a fifth one-time exception to the delegated-writer rule: a memo hit in `tools/worker_terminal_record.py` starts no Git process, as IMPL-2's Definition of Done requires, and the pruned-writer test clears the derivation cache after its `gc`, as a fresh process would start. The accepted residual: within one process the memo can admit a commit `gc` pruned after the first derivation. IMPL-2's outcome and its Definition of Done are unchanged; IV-04 still owes the memo test. | Mateusz | approved |
| G-11 | How is a `## Superseded report` section without the canonical sentence read? | D2-A | Amends G-08. A report not active at HEAD (the subject of draft preflight, a staged or on-disk successor) still needs exactly one `This report supersedes <path>` sentence. A committed implementation report whose section lacks that sentence is read by one general legacy rule: its section names exactly one path of an earlier implementation report of the same guide, backticked or bare, and that report is its declared predecessor, proven by the same-attempt checks every declaration passes; zero or several such paths still refuse in the guide's own reads, and repository-wide scans read the same rule without refusing. No exception is bound to an artifact or to SPA's sentence; SPA's P2 is read as the successor of its P1, so no attempt is counted twice. Repairs IMPL-20 and IMPL-21 within the cycle's repair round. | Mateusz | approved |

## Handoff
- Source: `operator answers in session, 2026-10-20`
- Scope: none — this register decides no finding; it records an integration exception and the supersession reading rule the repair round implements
- State: `reviewed`
- Evidence: `dd3e1e72`
- Next: `/start-impl docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md IMPL-13,IMPL-14,IMPL-20,IMPL-21,IMPL-28,IMPL-29 docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-0310.md`
