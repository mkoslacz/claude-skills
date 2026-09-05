# R8-gate-dispatch-recipes — repair round 1

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`
- Verification consumed: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md`
- Base: `51ef0356816d40529305eb813971adf33ca52c94`
- Card: `IMPL-61`

## IMPL-61 — Measure the planted-lookalike half of installed-toolkit gate resolution

### The bullet that was unmet

DoD 4: *"Every recipe in tracked skills and references that names a toolkit-internal executable for
a foreign target resolves it from the installed toolkit, asserted by a derived sweep."*

The verification (`…-2044.md` line 129 and the `IMPL-61` section) recorded the sweep as genuinely
derived but `UNRESOLVED_TOOLKIT_RECIPES` as freezing **ten** still-unresolved recipes as expected
residue instead of zero. `IV-37` added the second half: the sweep was line-local, so a soft-wrapped
recipe escaped it.

DoD 1, 2, 3, 5, 6 were measured `MET` and were not re-done.

### Residue re-measured at my base, not trusted from the report

The `IV-37` widening (line window → sentence window, `preceding_sentence`) had already landed at
`51ef035`, together with the per-row disclosure map. Re-measured at my base with the real reader:

```
python3 -c "from tests.test_lifecycle_gate_dispatch import * ..."   → 10 rows
```

Ten, unchanged by the widening — the widening fixed the false-negative class, not the count. Exact
rows at base:

| carrier | module |
|---|---|
| `ingest-learnings/SKILL.md` | `references/finding_guard.py` |
| `ingest-learnings/SKILL.md` | `references/learning_report_guard.py` |
| `operator-brief/SKILL.md` | `references/finding_guard.py` |
| `outcome-review/SKILL.md` | `tools/skill_payload_budget.py` |
| `progress-status/SKILL.md` | `references/finding_guard.py` |
| `references/baseline-allowlist.md` | `tools/probe_runner.py` |
| `references/review-areas.md` | `tools/skill_payload_budget.py` |
| `references/review-lifecycle.md` | `tools/skill_payload_budget.py` |
| `references/worker-execution-protocol.md` | `tools/concurrent_test_run.py` |
| `start-impl/SKILL.md` | `tools/concurrent_test_run.py` |

### What I found reading the ten carriers, and what I changed

Reading each row against its carrier's own bytes showed the frozen map was not just too large — it
was **wrong about three of its rows**, and the previous round's revisit conditions told a future
reader to make an incorrect edit.

1. **`outcome-review/SKILL.md` (in my card's file set) — a real defect, fixed.** Two `Read how`
   cells in the skill's worked-example tables (lines 371, 403) spelled
   `` `python3 tools/skill_payload_budget.py` ``. A `Read how` is re-run by a third party against a
   target (CLAUDE.md's `landed` contract says exactly that), so an unresolved one teaches the very
   defect `OP-13` is about, and the previous round's `ILLUSTRATIVE_CELL` label ("not an instruction
   to the reader") was the wrong reading. Both now read
   `` `python3 <resolved-toolkit>/tools/skill_payload_budget.py --root <target-repository>` `` —
   executable from the installed toolkit, root pointed at the target, which is the card's step 4
   verbatim. Row deleted from the residue map. **Residue 10 → 9.**

2. **Three rows must NOT be prefixed, and were labelled as if they must be.** They carried
   `OPEN_WORK` / `ILLUSTRATIVE_CELL`, whose revisit condition reads "revisit when a card prefixes
   the recipe with `<resolved-toolkit>/`". Prefixing them would be a regression:
   - `start-impl/SKILL.md:259` — ``Here that is `python3 tools/concurrent_test_run.py --depth
     full`; in a target repository it is that repository's own whole-tree command.`` The sentence
     explicitly contrasts this repository's command with the target's.
   - `references/worker-execution-protocol.md:236-240` — "the recall admission … has been run
     against this toolkit … each run `python3 tools/concurrent_test_run.py --depth full`".
   - `references/baseline-allowlist.md:130` — `` `python3 tools/probe_runner.py*` `` is an
     allowlist **glob**, asserted by
     `AllowlistContractTests.test_active_agent_permission_files_reject_direct_probe_runner_approvals`;
     prefixing it would stop it matching the literal invocation it must refuse.

   These three are now a separate class, `MUST_NOT_RESOLVE`, and — this is the point — the class is
   **checked, not asserted**. `MUST_NOT_RESOLVE_EVIDENCE` cites the exact carrier bytes that make
   each recipe self-scoped, and the new
   `test_every_must_not_resolve_row_cites_its_scoping_evidence` re-reads them against the carrier
   and requires the two dicts to name the same rows. Edit the scoping text away and the row fails by
   name as open work instead of sitting behind an unchecked label.

3. **`references/review-lifecycle.md` and `references/review-areas.md` reclassified to
   `OPEN_WORK`.** `review-lifecycle.md:294` is the same `Read how` cell shape I just fixed in
   `outcome-review`; `review-areas.md:187` ("**Skill-driven repositories:** run `python3
   tools/skill_payload_budget.py`") is an instruction applied to the *reviewed* repository. Calling
   them illustrative was inconsistent with fixing the identical cell one file over. `ILLUSTRATIVE_CELL`
   now has no members and is deleted.

### Files changed

- `outcome-review/SKILL.md` (card scope)
- `tests/test_lifecycle_gate_dispatch.py` (card scope)
- `tests/fixtures/skill-behaviour/context-budget.json` — mechanical consequence only: the +92 B on
  `outcome-review/SKILL.md` moved the recorded `mandated_delivery_round` figures, which
  `tests.test_skill_behaviour` re-measures live. `mandatory_path_bytes` 608174 → 608266,
  `distinct_bytes` 303700 → 303792. Not a judgement, not a ceiling — that record is explicitly
  bounded by nothing.

### Mutations applied, and the measured reddened set

Every set below is what actually ran, not a prediction. Restores are byte-verified.

| # | Mutation | Measured reddened set |
|---|---|---|
| M1 | `outcome-review/SKILL.md`: both cells back to `` `python3 tools/skill_payload_budget.py` `` | `tests.test_lifecycle_gate_dispatch` → `FAILED (failures=1)`: `InstalledToolkitRecipeSweepTests.test_tracked_recipes_resolve_toolkit_executables_from_the_toolkit`. `tests.test_skill_behaviour` → `FAILED (failures=1)`: `ContextCostTests.test_the_recorded_mandated_delivery_round_matches_a_live_remeasure`. Both modules otherwise green (42 and 261 tests ran). |
| M2 | `MUST_NOT_RESOLVE_EVIDENCE`: `"…has been run\nagainst this toolkit"` → `"…was run\nagainst this toolkit"` (a string no longer present in the carrier) | `tests.test_lifecycle_gate_dispatch` → `FAILED (failures=1)`: `test_every_must_not_resolve_row_cites_its_scoping_evidence (carrier='references/worker-execution-protocol.md', module='tools/concurrent_test_run.py')` — the subTest names the row. |
| M3 | Residue map: `("start-impl/SKILL.md", "tools/concurrent_test_run.py")` reclassified `MUST_NOT_RESOLVE` → `OPEN_WORK`, evidence dict untouched | `tests.test_lifecycle_gate_dispatch` → `FAILED (failures=1)`: `test_every_must_not_resolve_row_cites_its_scoping_evidence` (the class/evidence set-equality line). |

No mutation reddened zero tests.

### Restore proof

- After M1: `git diff --stat -- outcome-review/SKILL.md` = `1 file changed, 2 insertions(+), 2 deletions(-)`
  (my own change only), `shasum -a 256 outcome-review/SKILL.md` =
  `b03fce571afacd4ed2aa325f5136add256f5cbe525f8241ee7bb3331ed57bf20`.
- After M2 and M3: `tests/test_lifecycle_gate_dispatch.py` restored from a pre-mutation copy,
  `shasum -a 256` = `acd37d0295f4a386f73780bd542bb0a8364d9e5be71defdf89203bc5fc7bc3a4`, module green
  (`Ran 42 tests … OK`), `grep -c "was run"` = 0.
- `git status --porcelain` empty at the end (post-commit).

### Gates run once each, at the delivered tree state

| Gate | Result |
|---|---|
| `python3 -m unittest tests.test_lifecycle_gate_dispatch` | `Ran 42 tests … OK` |
| `python3 -m unittest tests.test_foreign_repo_gate tests.test_outcome_review_achieved_contract` | `Ran 51 tests … OK` |
| `python3 -m unittest tests.test_skill_behaviour tests.test_version_consistency` | `Ran 294 tests … OK` |
| `python3 -m unittest tests.test_falsifiable_card_contract tests.test_goal_loop_contract tests.test_prototype_delivery_handoff_contract tests.test_lightweight_contract` | `Ran 225 tests … OK` |
| `python3 -m unittest tests.test_runtime_execution_contract tests.test_review_cycle_phase_contract tests.test_finding_guard` | `Ran 670 tests … OK` |
| `python3 references/finding_guard.py check --root . --base HEAD` | exit 0 — `ok (959 findings, 921 cards, 145 open)` |
| `python3 tools/skill_payload_budget.py` | exit 0 (`outcome-review 31241 B ok`, target 37000 B) |
| `python3 -m ruff format --check .` | exit 0 — 192 files already formatted |
| `python3 -m ruff check .` | exit 0 — All checks passed |
| `python3 -m mypy` | exit 0 — no issues in 17 source files |

`tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract` are known-red at
this base against immutable artifacts of the previous round; they were not run and no baseline was
widened.

### DoD 5 re-read (the card's own `Read how`), at the delivered tree

```
{'target_relative_recipes': 0,
 'resolved_toolkit_recipes': 3,
 'planned_argv': ['/usr/local/opt/python@3.14/bin/python3.14',
                  '<worktree>/references/finding_guard.py', 'check',
                  '--root', '<worktree>', '--base', 'HEAD'],
 'planned_cwd': 'toolkit'}
```

Value at emission was target-relative `3`, resolved-toolkit `0`, planned guard target-relative.

## DoD 4 is NOT fully met, and this is why

Residue is **9**, not 0.

- **3 of the 9 cannot go to zero.** `start-impl/SKILL.md`, `references/worker-execution-protocol.md`
  and `references/baseline-allowlist.md` are not foreign-target recipes at all; a
  `<resolved-toolkit>/` prefix would be wrong there. DoD 4's own quantifier is over recipes "for a
  foreign target", so these fall outside it — but the sweep is carrier-scoped (the card's edge case
  drew the self-targeted boundary at `README.md`/`AGENTS.md`, i.e. at the file, not at the recipe),
  so it reports them and they must stay frozen. What I could fix is the honesty of that freeze, and
  I did: the class is now correct and its claim is measured against the carrier's bytes.
- **6 of the 9 are genuine open work in files outside my declared file set.** My set is `IMPL-61`'s
  own `#### Scope` (`tests/test_lifecycle_gate_dispatch.py`, `tests/test_foreign_repo_gate.py`,
  `impl-verify/SKILL.md`, `outcome-review/SKILL.md`, `redo-code-review/SKILL.md`), and this wave's
  disjointness was computed from it. Each is one line:

  | carrier | line | edit |
  |---|---|---|
  | `ingest-learnings/SKILL.md` | 44 | `python3 <resolved-toolkit>/references/learning_report_guard.py check --root . --corpus --json` |
  | `ingest-learnings/SKILL.md` | 113, 173, 259 | `python3 <resolved-toolkit>/references/finding_guard.py …` (3 sites, one row) |
  | `operator-brief/SKILL.md` | 130 | `python3 <resolved-toolkit>/references/finding_guard.py check --root . --base HEAD` |
  | `progress-status/SKILL.md` | 45, 48 | `python3 <resolved-toolkit>/references/finding_guard.py check --root {root} --base HEAD` |
  | `references/review-areas.md` | 187 | `python3 <resolved-toolkit>/tools/skill_payload_budget.py` |
  | `references/review-lifecycle.md` | 294 | same `Read how` shape I fixed in `outcome-review` |

  Each carries `OPEN_WORK` in the residue map with the revisit condition that deletes the row the
  moment the prefix lands, and `test_every_frozen_residue_row_is_named_and_still_live` re-reads all
  of them against their carriers every run. A follow-up card owning those six files closes DoD 4.
