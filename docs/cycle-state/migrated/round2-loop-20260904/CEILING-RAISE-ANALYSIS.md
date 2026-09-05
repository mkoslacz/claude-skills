# The SKILL.md payload target — what four lenses measured, 2026-09-04

Operator asked to raise a ceiling. Measurement first established there are **two** ceiling
mechanisms and only one is tight:

| mechanism | tightest | headroom | tight? |
|---|---|---|---|
| payload target, per **file** (`TARGET_BYTES` 37,000) | `start-impl` 36,985 B | **15 B** | yes |
| context-family ceilings, per **invocation set** | `design` 51,416/57,000 | 5,584 B (90.2%) | no — `review`/`delivery` at ~68% |

29 agents: four analysis lenses, one adversarial refuter per claim, then synthesis.
**15 claims survived refutation, 9 were refuted.** Every surviving claim below was independently
re-run by a refuter instructed to default to `refuted` if it could not reproduce the command.

## 1. The recorded objection is wrong, and the repository already knows why

`tools/skill_payload_budget.py:70` says the third raise should not happen and that *"the next
occurrence should split the delivery family instead"*. Measured:

- Splitting the delivery family relieves **zero bytes** of the per-file target. They are different
  quantities: one is the byte length of a single `SKILL.md`, the other the sum of a skill's whole
  mandatory invocation set.
- Done properly — re-flooring the split family — it makes things **worse**: `start-impl`'s context
  headroom falls from 82,124 B to 18,124 B. `delivery` is the loosest of the five families at 67.8%.
- **The repository already recorded this exact conflation as `IV-11` and guards against it in
  `per_file_claim_defects`.** So the comment commits the very error the codebase elsewhere defends
  against.
- The comment's own supporting evidence is stale: both headings it cites no longer exist in either
  file, and its "11.6–15.7 kB free per file" does not reproduce (`start-impl` measures 738 B at
  level 2).

**Its warning against a third raise stands. Only its proposed remedy is wrong.**

## 2. Nothing is deletable — but a great deal is extractable

Two lenses that look contradictory are not:

- **Trim lens, negative result:** no defensibly-removable mass in either file. The one literal
  duplication is test-locked into both copies. Everything that looks untested by a naive heading
  check is pinned by contract tests on internal phrases, or is authorial heuristic text. High
  confidence: every section over 2 kB traced by hand to a test binding or a downstream reader.
- **Refactor lens, positive result:** explicitly **conditional** mass can move to on-demand
  references without deleting anything — 17,271 B (47.7%) in `impl-guide`, 7,635 B (20.6%) in
  `start-impl`.

The flagship case is `impl-guide`'s `### Step 7: Goal handoff package (only with --goal)` —
**12,839 B, 35.4% of the file**, whose own first line reads *"Skip this step entirely unless
`--goal` was passed"* and which already delegates to `references/goal-loop.md`, a file **not** on
`impl-guide`'s mandatory path. One extraction, a third of the file, and it is not the
procedure-splitting the target exists to prevent.

**Price it honestly before committing:** there are no unbound sections left — 121 test literal
bindings across 21 modules in `start-impl`, 108 across 20 in `impl-guide` — and tests use headings
as slice delimiters, so each extraction is a coordinated test change, not a text move.

## 3. What a raise costs, measured rather than argued

The repository's own formula gives **41,000** (largest non-exempt 36,985 × 1.10 → next 1,000).
It buys 4,015 B.

**The last raise bought 4,004 B and that headroom was gone in 30.5 hours** — 32,996 B at `18ede85`
to 36,985 B now, 130.9 B/h across five commits, 19 commits total. So the formula's answer buys about
30 more hours. That is the recorded objection measured instead of asserted, and it is also the
argument *against* the formula and *for* a larger single step.

## 4. The binding limit is not the hard cap

`HARD_CAP_BYTES` is 50,000. But the **real** binding value is **43,942** — `design-prototype`'s
size. At any target `>= 43,942` the `TARGET_EXEMPTIONS` entry goes stale and `stale_exemptions`
**fails the run**, because its condition is `item.bytes <= TARGET_BYTES`. `43,941` is the last
target that leaves the exemption intact.

This is not a blocker: above that line the exemption is genuinely unnecessary and deleting it is
correct. But it must be deleted **in the same change**, or the gate reddens immediately.

## 5. The complete change-set

Four coupled locations, all in one commit — `test_every_gate_document_publishes_the_live_payload_target`
reddens the instant the constant and any document disagree:

1. `tools/skill_payload_budget.py:75` — the constant, plus a new dated comment entry in the existing
   six-part shape: source finding, what forced it, the derivations, affordability re-derived, an
   explicit answer to the standing line-70 objection, and confirmation of what did not move.
2. `CLAUDE.md:390` — figure, prior value, raise commit SHA, `OP-nn` citation.
3. `AGENTS.md:112` — same.
4. `README.md:223` — same (phrasing differs, both match the shared regex).

Plus, for any target `>= 43,942`: remove `TARGET_EXEMPTIONS['design-prototype']`
(`tools/skill_payload_budget.py:93-113`).

**No test file needs editing.** `test_skill_payload_budget.py`, `test_skill_behaviour.py` and
`test_tests_review_contract.py` all derive from the constant and get more headroom, never less;
`test_version_consistency.py` is the reader, not a mirror.

## 6. Operator decision, and the one caveat on it

The operator was given +10% (41,000), +20% (44,400) and +30% (48,100) with the hard-cap margins
9,300 / 5,600 / 1,900 B, and **chose +20% → 44,400** on the ground that 48,100 leaves the target and
the waiver-free hard cap only 1,900 B apart — about 5–10 cards of warning at today's measured
card sizes of 177–336 B, against roughly 36 today.

**Caveat that must be honoured before the number is applied:** re-run the largest-non-exempt
measurement *after* the in-flight waves integrate. `merged-review-v7`'s `IMPL-2` executed against a
card citing "702 B of headroom" when the live figure was already 15 B.

**Booked follow-up, not optional:** the raise is a stopgap and must be committed together with the
conditional-mass extraction as its own finding and its own round — which is what the operator meant
by "podnieść i potem ściąć", and what §2 above shows is actually available.
