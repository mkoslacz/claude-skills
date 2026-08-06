# Operator findings — what the inline-discussion round shipped without

**Toolkit version:** 6.0.1
**Generated:** 2026-08-06 13:00
**Source:** operator request (working session, 2026-08-06)
**Artifacts under review:** `design-prototype/` at `81839d8`

`81839d8` shipped inline discussion under changelog entries and use cases: a working feature, green
on every gate, floored at its measured coverage. It shipped without three things this repository
normally requires of a change, and the operator's instruction was to hand those to the goal loop
rather than finish them by hand. They are recorded here so the loop has something to plan against.

`OP-01` is the one with a real decision inside it. The other two are owed work with a known shape.

## Findings

| ID | Severity | Subject | Finding |
|----|----------|---------|---------|
| OP-01 | ⚠️ med. | `design-prototype/SKILL.md` | The skill documents no way to put comments under a document entry. A prototype built from it gets `templates/proto-discussion.js`, `proto-discussion.css` and two pages that already call them, and an operator reading `SKILL.md` learns none of it: not that the module exists, not that it mounts on `data-c`, not that `data-c` must come from the data because both pages are regenerated, not that the layer is mounted `overview: true` beside it. **This cannot be paid for with another trim.** The file sits at 50,976 B against a 51,000 B ceiling — 24 B — after this session already cut 517 B of restatement out of it, and the fixture's own rationale records that the next addition has no trim of that kind left to fund it. The answer is structural (an on-demand `references/` file the phase cites, which is what the budget's `on_failure` ranks first) or an argued ceiling, and the choice is the card's to make and state. |
| OP-02 | ⚠️ med. | `design-prototype/templates/`, `design-prototype/tools/test/` | Nine mechanisms shipped in `81839d8` with no revert probe: the four seam methods, the entry-scoped filter, the non-optimistic write, the signed-out branch, the once-per-thread hydration, and the absolute-path fix in the vm harness. Every one has a test; not one has been shown to *fail* when its mechanism is removed. `CLAUDE.md` records seven measured shapes of a guard that could not fail, and the round that introduced this discipline in this repository ran 31 probes over 22 mechanisms — this one ran none. The absolute-path fix is the most exposed: it was found by accident, and a bare filename would silently restore `COVERAGE_SCOPE_MISSING` on a file that reads as fully tested. |
| OP-03 | 💡 low | `design-prototype/templates/comments.html` | `loadDetail` now exists as the fetch without the navigation, and `comments.html` still borrows `openThread` — which scrolls, rewrites history and opens a popover — by stubbing `history.replaceState` under an in-flight counter and restoring it. That machinery exists only to neutralise behaviour the new method does not have. Two routes to the same data, one of which needs a counter to stay correct, is the shape `81839d8` removed from the overview's pin chrome and left here. The counter and its guards are correct today; the finding is that they are load-bearing for no reason. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260806-1300.md#OP-01` | whether `design-prototype/SKILL.md` names the inline-discussion module on any invocation path, and the family headroom that constrains saying so | `grep -c "proto-discussion" design-prototype/SKILL.md`, then the live `invocation_bytes('design-prototype')` against the recorded ceiling | `0` mentions; headroom `24 B` of `51,000 B` |
| `docs/audits/operator-findings-20260806-1300.md#OP-02` | mechanisms from `81839d8` shown to redden a test when reverted | the round's probe record — the implementation report for `81839d8`, and any `## Probe results` section naming `proto-discussion.js` | `0` probes over 9 mechanisms; the commit states the omission in its own message |
| `docs/audits/operator-findings-20260806-1300.md#OP-03` | `history.replaceState` stubbing in the overview page | `grep -c "history.replaceState = " design-prototype/templates/comments.html` and `grep -c "loadDetail" design-prototype/templates/comments.html` | `1` stub installed, `0` uses of the method that removes the need for it |

## Handoff
- Source: `operator request`
- Scope: `OP-01, OP-02, OP-03`
- State: `reviewed`
- Evidence: `81839d8` — suite 172/172, lint, format, coverage receipt `passed`, repository suite 505/505, `finding_guard.py check` ok; measured against that commit
- Next: `/impl-guide docs/audits/operator-findings-20260806-1300.md --goal`
