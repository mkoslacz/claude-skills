# Operator decisions — an interrupted native Claude wave resumes under its own dispatch, released as 16.13.8

**Generated:** 2026-12-22 20:57:10
**Source:** the operator, typed in the plumbrule-guardian session on 2026-12-22 and carried verbatim by the delivery brief of that session. The guardian asked: "should I repair the interrupted-writer problem now?" with "Yes (my recommendation): I'd add a resume for native writers under the same dispatch and fix the contradictory rule. This needs you because the cost rule now says a started or aborted batch is spent, and a resume would no longer cost a repair cycle.", and "should it join 16.13.7 or follow as 16.13.8?". The operator answered, verbatim: "yes, .8".
**Target:** branch `guardian/native-writer-resume-20261222`, based on `1fdd97b3abff3ac621971ee2a4c1a4895182d3ca` (16.13.6)

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-464 | Repair the interrupted native writer now, and in which patch | "yes, .8" | the repair; the cost-rule change that a resume of the same dispatch costs no repair cycle; patch number 16.13.8, after 16.13.7. Nothing else: any other operator gate goes to the operator | Mateusz, in the guardian session | approved |

This register closes no finding. The guardian owns the 16.13.8 release.
