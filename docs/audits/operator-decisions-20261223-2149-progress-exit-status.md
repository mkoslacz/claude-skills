# Operator decisions — the exit status of `progress` in wave W1

**Generated:** 2026-12-23 21:49:00 CET
**Source:** the operator, in a Claude Code session on 2026-12-23 at 09:36:37 CET (transcript row `37d4f7e0`, origin human): "skoordynuj to dzialanie tak, aby sesje plumbrule naprawily glowne problemy". It answers the plan in the assistant message `1d7b3356` of the same session at 09:33:44 CET, whose third point reads: "a historie wszystkich repo przechodzą bez nowych odmów". This session read both rows itself.
**Target:** `docs/impl-guides/operator-findings-20261223-1212-closing-path-impl-guide-20261223-1240.md#IMPL-4`, step 3 and the invariant test of its Definition of Done

**Who settled the wording:** the coordinating session of the program, on 2026-12-23. The operator accepted the principle quoted above. The operator was not asked about `progress` or about an exit status.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-481 | Which exit status `progress` returns when the documents of a cycle contradict each other | 0, with the contradiction named | IMPL-4 asks for the exit status of `resume`. Narrowed: `progress` prints every row it can derive, names each contradiction in its State line and exits 0; `resume` keeps exit 1. A row that a contradiction makes underivable still prints `unavailable` with that reason. The agreement of `progress --json` and `resume` on verified cards, spent rounds, round bound and head stays as IMPL-4 asks | principle: Mateusz; wording: the coordinating session | settled by the coordinator, operator not asked |

**Case.** On copies of consumer histories three cycles rendered with exit 0 under 16.13.11 and would exit 1 after IMPL-4. `resume` refused all three before as well. For whoever runs `progress`, exit 1 is a new refusal of a history the toolkit had accepted.

This register closes no finding.
