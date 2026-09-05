# R7-impl-guide-handoff — repair round 1

Worktree: `/Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_9c42ab6d-952-7`
Base: `51ef0356816d40529305eb813971adf33ca52c94` (fast-forwarded; protocol digest
`6fd63521267bdbe200cae6a17a6f247cfd70d93ce79d5376533c9d20dd89b05b` verified after the ff)
Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-45`
Verification: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md`

## IMPL-45 — Refuse a prototype comment dump at intake

### The bullet that was unmet

DoD-5: "`impl-guide/SKILL.md` is at or below 33,000 B and `python3 tools/skill_payload_budget.py`
exits 0." Measured `partial` at `16aa807`: the file was 33,212 B. The verifier's stated reason was
not the tool (it exited 0) but the card's own What-to-do step 4 — "pay for the addition in the same
file" — which the delivering round did not do: it raised the global `TARGET_BYTES` instead
(33,000 -> 37,000 at `18ede85`).

DoD-1..4 and DoD-6 were `verified` and are untouched by this repair.

### What the two halves of the bullet are worth at this base

**The literal "33,000 B" half is superseded, not repairable.** `docs/audits/operator-decisions-20260903-0839.md#OP-01`
is a `landed` decision, operator-confirmed, delivery commit `18ede8501051bc4cf1333aa3988a125d5ec6338d`,
that raised the target to 37,000 B; its own `Next` cell commissions this re-implementation of
`IMPL-45` as an ordinary card of the open round. At `51ef035` the file is 36,029 B, of which this
card's share is exactly 210 B (`git show 2beb0de~1:impl-guide/SKILL.md | wc -c` = 32,994;
`git show 2beb0de:impl-guide/SKILL.md | wc -c` = 33,204). Reaching 33,000 B now means deleting
3,029 B, i.e. 2,819 B of *other* cards' verified content. That is demolition, not repair, and it
would revert a landed operator decision. I did not attempt it, and I report DoD-5 as
**met in its enforced half, superseded in its literal figure** — not as "complete".

**The payment half is repairable, and I made it.** That is the verifier's actual complaint.

### What I changed

`impl-guide/SKILL.md` — removed four `## GUIDELINES` bullets that restate normative text already
carried elsewhere in the same file:

- `- **Direction > code.** Point to files and patterns, not code.` (63 B) — restates `## GOVERNING PRINCIPLE`
- `- **Small fix = short card.**` (30 B) — restates Step 3's proportionality rule
- `- **Workstreams must be TRULY independent.** Same file = same workstream.` (74 B) — restates Step 4 item 1
- `- **DoD must be verifiable.** ...` (97 B) — restates the DoD-reading rules after the card-format block

Total **-264 B**, against the card's own **+210 B** addition: the addition is paid for in the same
file, with 54 B to spare. The `## GUIDELINES` heading is kept — `tests/test_runtime_execution_contract.py:7377`
uses it as a relocation anchor — as is the one bullet (`Estimate complexity, not time.`) that is not
duplicated elsewhere. Each removed string was grepped repo-wide first
(`grep -rn -F ... --include='*.md' --include='*.py' --include='*.json' .`): four hits, all inside
`impl-guide/SKILL.md` itself. No `description:`, no fixture score, threshold, allowance or
`known_limit` note was touched, so DoD-3 and DoD-4 stand.

`tests/fixtures/skill-behaviour/context-budget.json` — two derived integers re-recorded (see the
out-of-scope note below).

**Measured:** `impl-guide/SKILL.md` 36,029 B -> **35,765 B**. `python3 tools/skill_payload_budget.py`
exit **0** before and exit **0** after; the `impl-guide` row reads `36029 B  ok` -> `35765 B  ok`.

### Out-of-scope file I had to touch, and why the integrator must re-derive it

`impl-guide` is the first skill of `review-cycle`'s `### delivery` chain, so its bytes are inside
`mandated_delivery_round()`'s live sum in `tests/test_skill_behaviour.py`. Any in-file payment is
therefore a measurement another ledger reads by **exact equality** — the very hazard `impl-guide`'s
own Step 4 relation 2 describes. The card's declared Scope names only `impl-guide/SKILL.md` and
`tests/test_prototype_delivery_handoff_contract.py`, so **step 4 of this card is not satisfiable
inside its own declared Scope**. That is a defect of the card, and it is why the operator decision's
`Next` cell lists the `context-budget.json` re-record as a separate step of the round.

I re-recorded only the two integers, from the module's own derivation function, never by hand:

- `mandated_delivery_round.mandatory_path_bytes` 608174 -> **607910**
- `mandated_delivery_round.distinct_bytes` 303700 -> **303436**

Both deltas are exactly -264 B. The prose (`no_ceiling_applies`) carries no byte figure and is
unchanged. **These values are correct for this worktree alone.** Any sibling in this wave that also
moves a delivery-chain skill's bytes makes them stale; the integrator must re-derive after
integrating everything, with:

```text
python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import mandated_delivery_round;print(mandated_delivery_round())"
```

The gate fails loudly on a stale figure rather than shipping one silently, so a merge conflict or a
skipped re-derivation is visible, not silent.

## Mutations applied, and the sets they actually reddened

Every set below is a **measured** run, not a prediction.

### M1 — the reader that owns DoD-5's enforced half

`tools/skill_payload_budget.py` is the live reader for "at or below the target and exits 0". To
prove it is not a dead assertion, `impl-guide/SKILL.md` was padded with 1,236 bytes
(35,765 -> 37,001 B, one byte over the enforced 37,000 target).

- **Reddened:** `python3 tools/skill_payload_budget.py` exit **0 -> 1**, emitting
  `target breach: impl-guide measures 37001 B; shrink it to 37000 B or add a reviewed TARGET_EXEMPTIONS entry`
  and flipping the `impl-guide` row from `ok` to `over-target`. Diff against the clean run is exactly
  those three lines (the breach line, the row, and the `total:` figure).
- **Restored byte-identically:** sha256 `15c03c69ef5ed350478c1b2a7b142c46b5833a6e39acd1b2d07a9d53efe9eeed`
  before the mutation and after the restore, `wc -c` 35,765 both times.

### M2 — the ledger re-record

The stale-figure mutation is the pre-record state itself: the trim was applied and the fixture was
left at its old values, and the suite was run in that state.

- **Reddened (measured, 1 of 966 tests):**
  `tests.test_skill_behaviour.ContextCostTests.test_the_recorded_mandated_delivery_round_matches_a_live_remeasure`,
  naming both defects verbatim — `mandated_delivery_round.mandatory_path_bytes: recorded 608174,
  live 607910` and `mandated_delivery_round.distinct_bytes: recorded 303700, live 303436`.
- After the two-integer re-record the same 966 tests are green.

### M3 — DoD-3 re-measured, not assumed

The card's four-brief matcher was run at the repaired tree, then the committed `HEAD` copy of
`impl-guide/SKILL.md` was swapped back in, the matcher re-run, and the repaired copy restored.

- **`diff` of the two outputs is empty** — the four `OP-05` rankings and scores are byte-identical
  (`EN impl-guide 2.5854545454545454 / design-prototype 1.623916083916084`; `PL_no_diac
  design-prototype 1.0` ties `learn-project 1.0`; `PL_diac design-prototype 2.0, review-cycle 1.25`;
  `bare_PL design-prototype 2.0`). Structurally expected — `rank_skills` consumes only
  `frontmatter_description` — and measured anyway.
- File hash after restore: `15c03c69ef5ed350478c1b2a7b142c46b5833a6e39acd1b2d07a9d53efe9eeed`,
  matching the pre-swap hash.

## Gates run (once each, at the repaired tree state)

| Gate | Result |
|---|---|
| `python3 -m unittest tests.test_prototype_delivery_handoff_contract tests.test_skill_payload_budget` | `Ran 39 tests` **OK**, exit 0 |
| `python3 -m unittest` x 10 modules that read `impl-guide/SKILL.md` (skill_behaviour, runtime_execution, lightweight, goal_loop, naming_ceiling, falsifiable_card, operator_intake_research, review_cycle_change_brief, review_cycle_phase, tests_review) | `Ran 966 tests in 103.540s` **OK**, exit 0 |
| `python3 tools/skill_payload_budget.py` | exit 0, `impl-guide 35765 B ok` |
| `python3 references/finding_guard.py check --root . --base HEAD` | `ok (959 findings, 921 cards, 145 open)`, exit 0 |

Not run, deliberately: `tools/concurrent_test_run.py` and the coverage floors (instructed not to);
`ruff format/check` and `mypy` (no `.py` file changed, so their inputs did not move — the protocol's
"do not re-run a gate whose inputs have not moved" applies); `tests.test_report_content_contract` and
`tests.test_gate_reader_scope_contract` (known-red at base, not mine, baselines untouched). The four
strings I removed appear in no report, reference, tool or test, so the report corpus cannot have
moved.

## Honest status

- DoD-5 **payment**: closed and measured.
- DoD-5 **literal 33,000 B ceiling**: not met and not meetable at this base without reverting a
  landed operator decision and deleting other verified cards' content. Reported, not papered over.

## Commit

`bdab2f3e0657de823266f1e7b551a1175f6c5f5a` on branch `worktree-wf_9c42ab6d-952-7` (`git cat-file -e` resolves).
`git status --porcelain` is empty.
