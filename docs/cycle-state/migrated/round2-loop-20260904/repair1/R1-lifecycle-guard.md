# R1-lifecycle-guard — repair round 2, cards IMPL-9 and IMPL-41

Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`
Verification consumed: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md`
Base: `51ef0356816d40529305eb813971adf33ca52c94` (ff-only from `ad535d7`, HEAD verified)
Worktree: `/Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_9c42ab6d-952-1`

---

## IMPL-9 — Bound the re-measure procedure's own cost

### The bullet measured unmet

DoD bullet 4, **second half only**: "…and that ref is still listed by
`python3 references/finding_guard.py open --root .` after this card", where the ref is
`docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md#OP-01`.
The verification recorded the first half (nothing in the section restates or implements that
finding's probe-batch baseline rule) as **met**, and emitted `IV-32` naming the second half
inadmissible.

### Re-measured at my base — the verifier's number and its causal story both hold

- `python3 references/finding_guard.py open --root .` → exit 0, **150 lines**;
  `grep -c probe-baseline-per-batch` over that output → **0**. The ref is not in the open set.
- Cause, checked independently rather than taken from the verification:
  `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md:74` carries
  `**Source:** docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md#OP-01`
  on its `IMPL-1`, and
  `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551.md:70`
  closes that card **`verified`** on 2026-09-01 — before this guide's own base. The bullet was
  false at the moment the card started.

**The bullet cannot be met by any implementation.** Its remediation, per `IV-32`, is to restate
the bullet in the guide or drop the open-set half; the guide is a committed immutable artifact and
is outside this workstream's file set, so a repair worker cannot take that route. Nothing in my
file set can put a `verified`-closed ref back into the open set, and doing so would be a lifecycle
regression, not a repair. **Reported not met, with the reason, rather than reported complete.**

### What I did change

The half of bullet 4 that *is* a real requirement — "nothing in the section restates or implements
that finding's probe-batch baseline rule" — was green by the verifier's inspection and asserted by
nothing. It is now a live, derived assertion.

`tests/test_falsifiable_card_contract.py`,
`RemeasureCostBoundTests.test_the_cost_bound_does_not_restate_the_probe_batch_baseline_rule`:
neither of the owning finding's two subject words (`baseline`, `batch` — derived from
`docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md#OP-01`, whose whole
contract is baseline reuse inside one probe batch) may appear in `### Re-measuring an aged ref`.
The section's existing word `probe` is deliberately not asserted against: `IMPL-10` legitimately
put "a mutation probe or a revert probe" there.

This is one method, no product change, and no new machinery.

### Mutation applied, and the measured reddened set

Baseline, current tree: `python3 -m unittest tests.test_falsifiable_card_contract`
→ exit 0, `Ran 95 tests in 1.421s`, `OK`.

Mutation, `references/review-lifecycle.md`, byte-exact, product Markdown only — a restatement of
the other finding's rule inserted into the cost bound:

- old: `rest consume it — a caller rule bound to that pass, never a stored result.\n`
- new: `rest consume it — a caller rule bound to that pass, never a stored result.\nA probe batch measures one baseline and every later probe in that batch reuses it.\n`

Predicted red set: `test_the_cost_bound_does_not_restate_the_probe_batch_baseline_rule`.

**Measured red set** (`python3 -m unittest tests.test_falsifiable_card_contract`, `Ran 95 tests in
1.249s`, `FAILED (failures=1)`):

```
FAIL: test_the_cost_bound_does_not_restate_the_probe_batch_baseline_rule
      (tests.test_falsifiable_card_contract.RemeasureCostBoundTests)
```

Exactly the predicted set — one member, no superset. Verdict: **match**.

### Restore proof

`shasum -a 256 references/review-lifecycle.md`
- before mutation: `d87765f9a212bb7b521aff920abe5196ff5f9e75918a62ebbd69cb8b00bda3b5`
- after `git checkout -- references/review-lifecycle.md`: `d87765f9a212bb7b521aff920abe5196ff5f9e75918a62ebbd69cb8b00bda3b5`

Byte-identical. `git status --porcelain` after restore listed only
` M tests/test_falsifiable_card_contract.py`, the intended change.

### Card status after this round

DoD 1, 2, 3, 5 stay met (untouched). DoD 4 first half is now machine-checked and falsifiable;
DoD 4 second half remains **not met and unmeetable** for the reason above. Card outcome unchanged:
`partial`.

---

## IMPL-41 — Give the lossless check a retention boundary

### The bullet measured unmet

DoD bullet 1: the card's `Read how` must print "a parsed file count strictly below the present file
count and parsed bytes strictly below present bytes — the two sides stop being equal".
(DoD 6, the `finding_guard.py` coverage floor, was recorded `not measured here` — delegated to the
whole-tree sweep, and this round is instructed not to run the coverage floors.)

### Why no repair was made: the card's mechanism was removed by a later verified card

The boundary `IMPL-41` delivered at `fb657b7` no longer exists at my base. It was removed at
`bd95d03`, the delivery of
`docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-8`
("Give the retention boundary a live subject, or remove it"), whose **own source is `IV-18` of the
very verification report this repair round consumes**. That card was closed **`verified`** in
`docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md:78`.

Measured at my base, not quoted:

- `grep -c RETENTION_PART references/finding_guard.py` → **0**
- `find docs -type d -name archive` → **no output**
- The card's own `Read how`, run verbatim once from the repository root, exit 0:
  `parsed 843 of 843 files; 19532038 of 19532038 bytes` — still at parity.

The removal's reason is measured and is pinned by a test that performs the move the card's option
(a) required: `tests/test_finding_guard.py:2824`
`test_moving_a_committed_artifact_under_archive_is_refused` shows a committed `git mv` of a
committed artifact is refused by this module's own immutability guard, so the only artifact that
could ever be deferred is one born under `archive/`, which no route produces.
`tests/test_finding_guard.py:2792` `test_the_retention_boundary_is_gone_and_nothing_is_deferred`
asserts `RETENTION_PART` and `_admit_deferred` are absent and keeps them absent.

Option (b) of the card's decision (defer to an integrity comparison without a full parse) cannot be
taken either: DoD 3 and DoD 4 require the open ref set and every downstream ref to be unchanged,
which requires the graph, which requires the parse. The parse is the cost the bullet asks to remove.

**Re-adding the boundary to satisfy DoD 1 would revert a later independently verified card and
redden `test_the_retention_boundary_is_gone_and_nothing_is_deferred`.** No mutation probe was
therefore run for this card: there is no change to falsify. **Reported not met, with the reason.**

### Card status after this round

Unchanged and unrepairable on this lineage: DoD 1 is superseded by
`merged-review-v6-impl-guide-20260903-2234.md#IMPL-8`, verified. The correct closure for
`IMPL-41` is an operator decision (its own `Decision needed` field, answered `(c)` in effect by the
v6 removal), not repair work.

---

## Gates run at the final tree state — each once

| Gate | Result |
|---|---|
| `python3 -m unittest tests.test_falsifiable_card_contract` | exit 0, `Ran 95 tests in 1.421s`, `OK` |
| `python3 references/finding_guard.py check --root . --base HEAD` | exit 0 — `ok (959 findings, 921 cards, 145 open); 843 artifacts in scope, 843 Git-visible, 0 changed since the base` |
| `python3 references/finding_guard.py open --root .` | exit 0, 150 lines |
| `python3 -m ruff format --check .` | exit 0, `192 files already formatted` |
| `python3 -m ruff check .` | exit 0, `All checks passed!` |
| `python3 -m mypy` | exit 0, `Success: no issues found in 17 source files` |

`tools/concurrent_test_run.py` and the coverage floors were not run, per this round's instruction.
The two known-red modules at base (`tests.test_report_content_contract`,
`tests.test_gate_reader_scope_contract`) were not touched and no baseline was widened.
