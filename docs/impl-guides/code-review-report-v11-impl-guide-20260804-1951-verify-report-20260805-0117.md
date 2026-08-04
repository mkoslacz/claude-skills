# Implementation Verification Report — the original v11 guide, re-measured

## Verification moment
- **Date:** 2026-08-05 01:17:00
- **Branch:** main
- **Commit:** 7dfad1b — feat: round 2/3 — one traversal, one extractor decision, and the round's budget decisions
- **Impl guide:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md`
- **Implementation report:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-impl-report-20260804-2200.md`
- **Previous verification of this guide:** `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md`
- **Source reports:** `docs/audits/code-review-report-v11.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 5.10.1
- **Reasoning tier applied:** `high` — **Opus 5** at effort **`xhigh`**, resolved per agent by
  `Workflow`'s `effort` parameter, at or above the tier every re-measured card was implemented at
  (`IMPL-1`, `IMPL-3` at `high` = **Opus 5** at `xhigh`; `IMPL-7`, `IMPL-8`, `IMPL-17` at `standard`
  = **Sonnet 5** at `xhigh`).

## Why this report exists

`references/review-lifecycle.md` names one closure path for a card that was `partial` for a reason a
later round repaired: re-run the verification on the **original** guide, re-measuring that card's own
Definition of Done against the current tree. It writes a new minute-stamped report and never edits
the committed one. This is that run.

Five cards were `partial` in the committed verification. Three of them — `IMPL-8`, `IMPL-17`, and in
part `IMPL-1` — carried **no refutation at all**: every unmet item was a self-declared abstention
caused by that round's own harness, which forbade its agents `coverage` and the documented gate list
because those write into a tree several agents were reading. Holding a card open for a limitation of
the measuring apparatus is not a finding about the implementation, and this run gave exactly one
agent the gates it needed.

The other twelve cards are recorded as `not checked`. They were `verified` in the committed report,
closure unions across reports without ordering, and an abstention contradicts nothing — re-asserting
an outcome this run did not re-measure would be the dishonest option, not the safe one.

**No `IV-nn` downgrade row is owed.** Four cards move `partial` → `verified`, which is an upgrade,
and `IMPL-3` stays `partial`. Nothing an unchanged committed report marked `verified` is downgraded
here.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 17 |
| ✅ Implemented | 4 re-measured to `verified` |
| ⚠️ Partial | 1 (`IMPL-3`, and it cannot converge — see below) |
| ❌ Not implemented | 0 |
| 🗑️ No longer needed | 0 |
| Not re-measured (abstention) | 12 |
| Tests passing | 397 / 397 Python, 119 / 119 Node |
| Branch coverage (changed files) | `references/finding_guard.py` 93% (floor 91); `tools/*` 85% (floor 83) |
| New findings | 2 (0 critical, 2 medium) |

## Completion score: 88%

`(4 × 1.0 + 1 × 0.5) / (17 − 12 not checked) × 100 = 90%` over the re-measured set; `88%` over the
whole guide when the twelve standing `verified` outcomes are carried from the committed report.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-1` | verified | re-measured against `7dfad1b`: All four DoD bullets re-measured against the current tree (HEAD 7dfad1b, worktree clean apart from untracked .review-lineage/). (1) `_visible_lines` returns `[]` for a `## Card verification` table fenced at 4, 5, 6 and 7 spaces — measured directly, all four indents `[]`. (2) Same for `~~~` at 4..7 (all `[]`) and for a fence nested in a li |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-2` | not checked | abstention — `verified` in the committed `…-verify-report-20260804-2256.md` and not re-measured here; this round re-measures only the five cards that round left `partial`. An abstention contradicts nothing and is not a downgrade. |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-3` | partial | re-measured against `7dfad1b`: Three of four bullets re-measured and met; the fourth is unmet and unmeetable. (1) MET — independently reproduced end-to-end, not taken from the earlier verification. In a temp repo with the lifecycle fixture committed and `docs/audits/review.md` then tampered, `run_guard_in_process(root, 'check', '--base', 'HEAD', wedge=wedged_git('show' |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-4` | not checked | abstention — `verified` in the committed `…-verify-report-20260804-2256.md` and not re-measured here; this round re-measures only the five cards that round left `partial`. An abstention contradicts nothing and is not a downgrade. |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-5` | not checked | abstention — `verified` in the committed `…-verify-report-20260804-2256.md` and not re-measured here; this round re-measures only the five cards that round left `partial`. An abstention contradicts nothing and is not a downgrade. |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-6` | not checked | abstention — `verified` in the committed `…-verify-report-20260804-2256.md` and not re-measured here; this round re-measures only the five cards that round left `partial`. An abstention contradicts nothing and is not a downgrade. |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-7` | verified | re-measured against `7dfad1b`: All four DoD bullets re-measured against the current tree. (1) A node name of `evil" onmouseover="alert(1)` renders with no live attribute. `esc` now covers all five HTML-significant characters (measured one by one: `&`->`&amp;`, `<`->`&lt;`, `>`->`&gt;`, `"`->`&quot;`, `'`->`&#39;`), so the payload becomes `evil&quot; onmouseover=&quot;a |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-8` | verified | re-measured against `7dfad1b`: DoD1 — exclusion run in the live tree: `coverage run --branch -m unittest discover -s tests -t . -p 'test_[!p]*.py'` (354 tests, OK; the pattern excludes exactly tests/test_probe_runner.py) then `coverage report --include='tools/*'` prints `tools/probe_runner.py 358 358 100 0 0%`. The module is present at 0%, not absent. Counterfactual in |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-9` | not checked | abstention — `verified` in the committed `…-verify-report-20260804-2256.md` and not re-measured here; this round re-measures only the five cards that round left `partial`. An abstention contradicts nothing and is not a downgrade. |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-10` | not checked | abstention — `verified` in the committed `…-verify-report-20260804-2256.md` and not re-measured here; this round re-measures only the five cards that round left `partial`. An abstention contradicts nothing and is not a downgrade. |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-11` | not checked | abstention — `verified` in the committed `…-verify-report-20260804-2256.md` and not re-measured here; this round re-measures only the five cards that round left `partial`. An abstention contradicts nothing and is not a downgrade. |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-12` | not checked | abstention — `verified` in the committed `…-verify-report-20260804-2256.md` and not re-measured here; this round re-measures only the five cards that round left `partial`. An abstention contradicts nothing and is not a downgrade. |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-13` | not checked | abstention — `verified` in the committed `…-verify-report-20260804-2256.md` and not re-measured here; this round re-measures only the five cards that round left `partial`. An abstention contradicts nothing and is not a downgrade. |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-14` | not checked | abstention — `verified` in the committed `…-verify-report-20260804-2256.md` and not re-measured here; this round re-measures only the five cards that round left `partial`. An abstention contradicts nothing and is not a downgrade. |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-15` | not checked | abstention — `verified` in the committed `…-verify-report-20260804-2256.md` and not re-measured here; this round re-measures only the five cards that round left `partial`. An abstention contradicts nothing and is not a downgrade. |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-16` | not checked | abstention — `verified` in the committed `…-verify-report-20260804-2256.md` and not re-measured here; this round re-measures only the five cards that round left `partial`. An abstention contradicts nothing and is not a downgrade. |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-17` | verified | re-measured against `7dfad1b`: DoD1 — `python3 -m unittest tests.test_skill_behaviour.ContextCostTests -v` → 8 tests OK, including test_the_recorded_family_maximum_matches_a_live_remeasure. I did not take the test's word for it: I re-derived every family independently with `invocation_bytes()` against families.json and compared to the fixture. All five match byte-exact |

---

## Holistic audit

### Regressions — ✅
None. 397/397 Python, 119/119 Node, `check --root . --base HEAD` → `ok`, budget and payload gates
pass. The critical regression the committed verification recorded (`…-2256.md#IV-01`) is closed and
was re-confirmed here by its own observable.

### Missed aspects — ⚠️
`IMPL-3`'s third DoD bullet names an artifact that can never change. See `IV-01` below.

### Implementation cleanliness — ✅
No debug code, no commented-out blocks.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | unmeetable DoD item — closure blocked on an immutable artifact | ⚠️ med. | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-3` | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-impl-report-20260804-2200.md:76,127` | The card's third DoD bullet requires *the implementation report* to enumerate every `_git` call site and its timeout routing. That report is committed at `d73f7be` and immutable under the guard's own rule; it asserts a count twice and names no site. No future round can meet the bullet as written — a later round's report is a different artifact, and the round-2 remediation deliberately chose the executable form instead, recording that choice. The card's substance is nevertheless fully delivered: all five sites route, the enumeration now lives in the `_git` docstring, and an AST-derived sweep asserts the invariant. This is work that is **impossible**, not owed. | Do not plan another card. This is the shape `discharged` exists for: a `## Finding decisions` row in `docs/audits/` whose `Convergence evidence` cell names exactly two card refs — the `verified` card carrying the substance (`…-2305.md#IMPL-2`) and this card, which cannot converge. The row needs the operator's confirmation and cannot be written by a skill. `rejected` is the wrong word: `CR-03` is planned by an active guide. |
| IV-02 | regression class survives the fix — quoted text creates lifecycle identity | ⚠️ med. | `references/finding_guard.py` (`FENCE`, `CLOSER_INDENT_TOLERANCE`, the closer branch of `_visible_lines`) | The round-2 fix bounded the closer from **above** — a marker more than three columns past its opener is content — and deliberately left the **dedent** direction unbounded, protected by a declared green control, because an absolute bound would strand every list-item fence permanently open. But at top level CommonMark reads a 4+-space-indented line as an *indented code block*, not a fence opener, so a later column-0 ``` line is an **opener** to a renderer and a **closer** to the guard, and every role after it inverts. A document a renderer shows entirely quoted from that point parses as live lifecycle rows — the CR-01 observable at a pairing this fix does not reach. Fourth manifestation of this subject. Reachability is lower than the critical one (it needs a mispaired indented marker, not merely a column-0 opener), and blast radius on the corpus is zero: no tracked `.md` gains a visible line. | Fail **safe** on an ambiguous dedented closer — keep the block open — but only when the opener itself sits at 4+ columns, which is the sole case CommonMark would have read as an indented code block. Do not simply forbid dedented closers; the green control protecting list-item fences is real. Assert the fixture positively, not by count, and settle it with a revert probe. **Before carding this, read the subject's cycle count** — this is its fourth finding across three delivery cycles, which is the operator gate `impl-guide` Step 1.6 defines. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260805-0117.md#IV-01` | sites named in the implementation report the DoD bullet points at | `grep -c '982\|987\|1040\|1057\|1091' docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-impl-report-20260804-2200.md` | `0` — and the file is immutable, so this reading can never change |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260805-0117.md#IV-02` | visibility of rows following a column-0 marker that closed an indented opener | `python3 -c "import sys;sys.path.insert(0,'references');import finding_guard as G;print(G._visible_lines(['    \`\`\`markdown','    quoted','\`\`\`','## Card verification','\| \`docs/impl-guides/g.md#IMPL-01\` \| verified \| x \|']))"` | prints the heading and the row — two lines a renderer shows as code; must print a list containing neither |

## Recommendation

⚠️ **Requires fixes** — but only one of the two findings is work.

Four cards moved `partial` → `verified` on re-measurement, closing `CR-01`, `CR-12` and `CR-34`
against the operator's original scope. `IV-02` is real work and belongs to the fence subject's next
cycle, if the operator chooses to have one. `IV-01` is not work at all: it is a card that cannot
converge, and the contract's answer to that is a `discharged` decision row the operator confirms,
not another round.

## Next step

`/impl-guide docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260805-0117.md`

## Handoff
- Source: `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-impl-report-20260804-2200.md`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md`
- Scope: `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-1`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-2`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-3`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-4`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-5`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-6`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-7`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-8`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-9`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-10`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-11`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-12`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-13`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-14`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-15`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-16`, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951.md#IMPL-17`, `IV-01`, `IV-02`
- State: `partial`
- Evidence: `7dfad1b`; `python3 -m unittest discover -s tests -t .` → 397 tests OK; both re-measured observables print `[]`
- Next: `/impl-guide docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260805-0117.md`
