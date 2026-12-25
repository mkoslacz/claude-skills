# Operator decisions — two repairs after the last delivery round of the closing path

**Generated:** 2026-12-25 23:52:00 CET
**Source:** the operator, in a Claude Code session on 2026-12-25 at 21:27:00 CET (transcript row `c6ac3abc-4856-4487-9c02-53cdc526e700`, origin human), verbatim, one line of a longer message: "co do plumbrule to najpierw poprawic". It answers the assistant message of the same session at 21:20:50 CET, verbatim: "**A:** najpierw naprawić dwie ostatnie małe usterki i sprawdzić tylko je." and "**B:** szykować wydanie od razu, z opisanymi ograniczeniami." and "O samo wydanie i tak zapytam osobno." The coordinating session of the program read these rows itself.
**Target:** cards IMPL-3 and IMPL-7 of `docs/impl-guides/operator-findings-20261223-1212-closing-path-impl-guide-20261223-1240.md`, both `partial` in the fourth verification

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-492 | Repair the two defects of the fourth verification first, or prepare the release with both named | repair first, and check only the repair | the two defects; no release | Mateusz | approved |

## The deviation, settled by the coordinating session

- **The cycle allows four delivery rounds and all four are spent. This repair is work after the last round.** It is no fifth round and no budget amendment: the bound stays 4, and no implementation or verification report of the cycle exists for it.
- So the cycle's documents keep IMPL-3 and IMPL-7 at `partial`, and `resume` keeps saying that the bound is reached, although the repair passed an independent check. Only a verification of the cycle may say `verified`. Wave W2 of package P2 takes both cards up and measures them again.
- The closing outcome of this wave needs a clean verification, so it waits for W2 as well. The note of 2026-12-24 that a release follows the committed outcome cannot be kept as written. The release question tells the operator so.

## What was done

- `692994a0`: both defects, and `references/inline-repair.md`, which asked a closing outcome to measure what the code refuses.
- `ee2fc88b`: the first check failed IMPL-3 in one case, a register with a misspelt heading. This closes it.
- Read by a second model that did not write the final change, and checked by a fresh independent session limited to the two cards and the text: met, nothing of weight left. The full local gate passed at `ee2fc88b`: 7,812 tests, 0 failed, 11 quality gates. The code is 4,419,947 B of the allowed 4,420,000 B.

## Known and left for W2

- A sound report of other work that quotes the heading of a decision register and names this cycle's implementation report as its Source makes its own open finding owed here. The same was true before for a guide or a verification.
- A decision about a finding of an implementation report that was committed wrong stays a contradiction after it is corrected in place, as it does for a verification.
- An open finding that the cycle plan itself holds is owed.
- A refused register is known by its file name `operator-decisions-…`; under another name a misspelt heading still says nothing.
- Fenced tables whose only tie to the cycle is a comment, or a finding of a report that is no root, are read too widely or not at all.

This register closes no finding.
