*plumbrule v12.0.1*

# Workstream report — round 7, wave 1, Agent 3, Workstream D

Returned verbatim by the delegated writer on the **Claude harness** (`D-14`: the Codex account's usage limit, `F-25`; Workflow run `wf_b78ed3cd-e1c`, agent `a3f36054d008df09d`, declared `opus`/`xhigh` for tier `high`), one worktree each; its bytes are the producing commit `55a3c8f`, cherry-picked onto `main`. Its claims were re-measured by the orchestrator before the commit.

```text
Workstream D: the guard's table cells — complete
Base: `ad535d725f7b1cf7d554490ba93410717676c511` observed; clean-ancestor recovery ran `git merge --ff-only 222bc2c80559ababc3633dceca5b92a2a6e578ab`, new HEAD `222bc2c80559ababc3633dceca5b92a2a6e578ab`
Commit: not committed — orchestrator integrates

IMPL-11: OK
  Root cause/Fix: `_parse_effects` refused only `< 4` cells and empty cells, so a literal bar splitting a four-column row into eight passed; it now records the reader's cell count and `_effect_cell_count_errors` (new, beside `_silent_downgrades`, called from `guard_changes`) refuses it by name for any artifact **absent from the HEAD commit** — the still-editable ones — leaving the committed corpus read as it stands.
  Reading re-run: `{'parse_effects_refuses_a_row_whose_cell_count_is_not_four': True, 'control_function_found': True}`
  DoD: 6/6 | Tests: 3 new | Files: `references/finding_guard.py`, `tests/test_finding_guard.py`, `references/review-lifecycle.md`
IMPL-13: OK
  Root cause/Fix: `_parse_decisions` refused a one-ref `Convergence evidence` cell before any graph reading; it now admits 1 or 2 and `_one_card_discharge` (new, beside `_discharge_errors`) re-derives from the graph that the finding has exactly one planning card and that card's recorded outcome is `partial`, refusing every other shape by name.
  Reading re-run: `{'discharge_admits_a_one_card_finding_whose_card_cannot_converge': True, 'rubric_names_the_sole_planning_card_case': True, 'control_function_found': True}`
  DoD: 6/6 | Tests: 5 new, 1 rewritten | Files: `references/finding_guard.py`, `tests/test_finding_guard.py`, `references/review-lifecycle.md`

Gates (each run once at the final tree, own exit status):
- `python3 -m unittest tests.test_finding_guard` (run under `coverage run --branch`, `COVERAGE_FILE` in scratch): exit **0** — `Ran 294 tests in 202.050s` / `OK`
- `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91`: exit **0** — `1562 stmts, 100 miss, 670 branch, 81 brpart, 92%` (this module's shard alone; the combined dataset is the orchestrator's)
- `python3 -m ruff format --check .`: exit **0** — `209 files already formatted`
- `python3 -m ruff check .`: exit **0** — `All checks passed!`
- `python3 -m mypy`: exit **0** — `Success: no issues found in 23 source files`
- `python3 references/finding_guard.py check --root . --base HEAD`: exit **0** — `ok (1041 findings, 987 cards, 196 open); 914 artifacts in scope, 914 Git-visible, 0 changed since the base`
- `python3 references/finding_guard.py check --root . --base 1f99533^`: exit **0** — `... 2 changed since the base` (the regression probe below)
- `tools/skill_payload_budget.py`: not run — no `*/SKILL.md` changed.
- Extra single pass, admissible because my change reaches it: `python3 -m unittest tests.test_lightweight_contract` exit **0** (`Ran 92 tests`) — it is the only other caller of `guard_changes`.

Changed paths: `references/finding_guard.py`, `references/review-lifecycle.md`, `tests/test_finding_guard.py`

Card walk (mutate → run → restore; digest-verified, baseline reddened: none):
| bullet | payload | predicted | observed | verdict |
|---|---|---|---|---|
| IMPL-11 scenario: fixture row → refusal naming ref and `8 cells` | `if len(cells) > 4:` → `> 400` | wide_refused | wide_refused | match |
| IMPL-11 scenario: four-cell row → accepted (control half) | `if len(cells) > 4:` → `>= 4` | wide_refused | wide_refused | match |
| IMPL-11 edge: scoped by absence from HEAD, not by `--base` | `if committed.returncode == 0:` → `… and False` | scope_head | scope_head | match |
| IMPL-11 edge: a bar inside a code span still splits the row | direct reading, not a mutation | — | 9 raw bars, 4 of them inside code spans, 8 rendered cells, cell 3 = `prior to)[^.]{0,80}(launch` | match |
| IMPL-13 scenario: two cards → refusal naming the second card | `if planning != [card_ref]:` → `… and False` | second_card, unplanned | second_card, unplanned | match |
| IMPL-13 scenario: sole card `failed` → refusal | `if recorded != {"partial"}:` → `… and False` | not_partial | not_partial | match |
| IMPL-13 scenario: one card `partial` + one-ref row → `[]` | `if recorded != {"partial"}:` → `!= {"blocked"}` | sole_ok, not_partial | sole_ok, not_partial | match |
| IMPL-13: a ref no guide defines refused before any graph reading | `if card_ref not in cards:` → `… and False` | undefined | undefined | match |
| IMPL-13 edge: the card writes no decision row | operator act, no mechanism | — | — | cited, not covered |
| IMPL-13 edge: this guide's `IMPL-1` also cites `…-2115.md#OP-01` | direct graph reading at HEAD | — | that finding has **two** planning cards today (`…-2155.md#IMPL-1`, `…-0421.md#IMPL-1`), so it does not qualify now; the mechanism is general | match |

Final source digest matched the baseline after every probe.

Terminal state: complete
Workspace closeout:
```
 M references/finding_guard.py
 M references/review-lifecycle.md
 M tests/test_finding_guard.py
```

Deviations:
1. **IMPL-13, "latest recorded outcome is `partial`" is implemented as an unordered set reading.** The guide and `OP-13` both say *latest*, but the module has no ordering — `analyze` unions outcomes across reports by design, and Git supplies order only in `guard_changes`. Two readings competed: order by the recording report's minute stamp, or read the recorded set. I took the set, because the measured subject forces the question and the module already answers it elsewhere: `…-2155.md#IMPL-1` carries `not checked` (`…-2248` report) **and** `partial` (`…-0040` report). `_one_card_discharge` therefore subtracts `not checked` as the declared abstention (the same reading `_silent_downgrades` takes of it) and requires what remains to be exactly `{partial}`. That admits the measured shape and fails closed on a `failed`-then-`partial` history, where "latest" would have admitted. Recorded in the helper's docstring.
2. **The prospective scope is absence from the HEAD commit, not membership of `changed`.** The card says "scoped to rows in artifacts added after this card's commit, exactly as the proxy rule is". I first scoped it to `changed` (the `_silent_downgrades` shape) and **measured that this was wrong**: `check --base 1f99533^` refused `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-07` — this round's own committed, immutable source report — for a six-cell row, while `--base HEAD` passed the same tree. `changed` is relative to the caller's base, so any base older than a committed report puts it back in scope. The rule now asks `git cat-file -e HEAD:<path>` once per artifact that actually recorded a malformed row, which is base-independent. `test_the_scope_is_absence_from_head_and_not_the_callers_base` pins it; the new `_git` call site is routed and swept by `test_every_git_call_site_is_isinstance_checked`, and `_git`'s own call-site enumeration was extended to name it.
3. **A wide row still registers its subject in `artifact.effects`.** Dropping it would trade one silent defect for a `## Expected effects` completeness error on the same immutable file. Pinned by `test_a_committed_row_with_extra_cells_is_read_exactly_as_it_stands`.
4. **`test_a_discharge_naming_one_card_is_refused` was rewritten, not deleted**, as `test_a_discharge_naming_three_cards_is_refused`: its one-ref case is exactly the shape `IMPL-13` makes admissible, and that case is now covered by the four graph-derived refusal tests. The three-ref case keeps the parser refusal, with the reworded message.
5. **Two sentences of the rubric were corrected for consistency, both inside the bullets the cards named**: `references/review-lifecycle.md` said `Convergence evidence` names "exactly two exact card refs", which the sentence I was told to add directly contradicts — "exactly" is dropped. `_parse_decisions`' docstring carried the same claim and now names `_one_card_discharge`.

Notes for the orchestrator (not blockers):
- This is a **new refusal on the round's own later artifacts**: any implementation or verification report this round writes that carries an `## Expected effects` row with a raw or `\|`-escaped bar in a cell is now refused by the staged-role gate before it is committed. `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-07` already carries such a row (6 cells) and is exempt only because it is committed at HEAD.
- Measured corpus context, recorded in the helper's docstring: 63 committed reports carry 172 such rows under the guard's own `_cells`; 34 of them survive even an escape-aware split. All are immutable and all stay out of scope.

Blocked: No card blocker
```
