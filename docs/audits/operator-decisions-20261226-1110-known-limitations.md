# Operator decisions — findings the sorting agent rejects

**Generated:** 2026-12-26 11:10:00 CET
**Source:** the operator, in a Claude Code session on 2026-12-24 at 23:48:56 CET (transcript row `370a8a49-f8da-4ef7-b016-58f6c74fcc1a`, origin human), verbatim, the first words of a longer message: "odrzucanie tak". It answers the assistant message `4126ca5e-355f-40ea-8c68-a282cba17fa6` of the same session, verbatim: "dziś odrzucić uwagę możesz tylko Ty. Proponuję, żeby odrzucone przez agenta zostawały na liście jako „znane ograniczenie” i nie wstrzymywały końca cyklu. Jeśli się zgadzasz, napisz „odrzucanie tak”." The coordinating session of the program read both rows itself.
**Target:** `references/review-lifecycle.md` `## Finding decisions`, `known_limitations` in `references/finding_guard.py`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-493 | May a finding that the agent rejects stay listed as a known limitation and not hold up the end of a cycle | yes | that state; no release, and no final `rejected` without the operator | Mateusz | approved |

## Narrower than the answer, settled by the coordinating session

- An `OP-nn`, `IV-nn` or `EFF-nn` never becomes a known limitation. The first is what the operator asked for, the others come from a check of finished work.
- The second model has to agree to the exact finding, or the first one judges it again. Without a second model nothing is rejected.
- The operator's committed row restores a finding for good. `finding_guard.py check` refuses a new row that would restore nothing.

This register closes no finding.
