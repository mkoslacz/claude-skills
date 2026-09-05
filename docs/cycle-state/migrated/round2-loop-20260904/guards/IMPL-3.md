# IMPL-3 — Derive the wave relation from what a card's tests and DoD actually touch

- Guide: `docs/impl-guides/operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md#IMPL-3`
- Source: `docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md#OP-03`
- Base: `4796eebabaff2905514bee9297adf986d84c6d56`
- Result commit: `583df54bd95b0ad36c9fba00e52ad32bdb82a760`
- Worktree: `/Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_d08f2af2-b6b-1`
- `git status --porcelain`: empty after commit.

## What changed

`impl-guide/SKILL.md` Step 4 now carries a **fourth** relation, and its intro says where the
fourth is derived from (`— and, for the fourth, from what this repository binds to those paths:`):

> 4. **A card's edit moves a value recorded elsewhere** — this repository binds recorded byte counts,
>    fixtures and baselines to the files they measure, so the paths its tests actually touch
>    beyond its declared list are that card's too, and two cards forced to rewrite one recorded
>    value take an **ordered wave**. Derive it by running the reader that writes the value; no
>    card's prose names it.

`tests/test_runtime_execution_contract.py`: `step_four_relation_reading` gains
`binds_a_recorded_measurement` = `count(r"bind[^.]{0,90}measure") + count(r"actually touch[^.]{0,60}declared")`;
`STEP_FOUR_BOUND_MEASUREMENT_SENTENCE` pins the sentence; new test
`test_the_bound_measurement_sentence_is_load_bearing`.

`tests/fixtures/skill-behaviour/context-budget.json`: `mandated_delivery_round.mandatory_path_bytes`
608002 → 608478 and `.distinct_bytes` 303528 → 304004. **Deviation, and the card's own thesis** —
see "This card is its own replay" below.

## DoD, one bullet at a time — every reading measured, none predicted

### 1. Source `Read how`, re-run verbatim

Before (base `4796eeb`, matching `Value at emission`):
`{'declares_files_line': 2, 'tests_actually_touch': 0}`
After: `{'declares_files_line': 2, 'tests_actually_touch': 1}` at first wrap, then **2** after
reflowing the bullet so `beyond its declared` is contiguous and both sub-patterns match
independently. Recorded value: **`{'declares_files_line': 2, 'tests_actually_touch': 2}`**.

### 2. Deleting the new sentence drives the key to zero and reddens named tests — MEASURED

Mutation: the five-line bullet 4 removed from `impl-guide/SKILL.md`, nothing else touched.

- Reading under mutation: `{'declares_files_line': 2, 'tests_actually_touch': 0}`.
- `python3 -m unittest tests.test_runtime_execution_contract` → `Ran 205 tests` / `FAILED (failures=2)`.
- Measured reddened set (both FAIL, neither SKIP):
  - `WaveAxisRelationTests.test_step_four_names_three_derivable_wave_relations`
    (subTest `relation='binds_a_recorded_measurement'`, `AssertionError: 0 not greater than 0`,
    reading `{... 'binds_a_recorded_measurement': 0 ...}`)
  - `WaveAxisRelationTests.test_the_bound_measurement_sentence_is_load_bearing`
    (`assertIn(STEP_FOUR_BOUND_MEASUREMENT_SENTENCE, planner)`)
- Restored byte-identically: sha256 `18c04c4381b6ea69a506436b4b2729ffd68e6429b0ea6688277af2c275133ffd`
  before and after the mutation; the reading returns to `tests_actually_touch: 2`.

Scope of that measurement: the one module, run once. Not extrapolated to other modules.

### 3. Payload budget

`python3 tools/skill_payload_budget.py` → **exit 0**; `impl-guide 36241 B ok` against
`TARGET_BYTES` 37,000 (35,765 B at base, **+476 B**, **759 B of headroom left** for IMPL-2).

The gate was proved alive at this file rather than assumed: padding `impl-guide/SKILL.md` to
37,042 B made it **exit 1** —
`target breach: impl-guide measures 37042 B; shrink it to 37000 B or add a reviewed TARGET_EXEMPTIONS entry`
— then restored to the same sha256 above.

### 4. The worked replay — IMPL-45 / IMPL-61, the whole point of the card

Applied to the two cards' `#### Scope` `- Files:` lines verbatim, deriving the bound paths by
running the readers that WRITE the recorded values (`invocation_files()` behind
`test_the_recorded_family_maximum_matches_a_live_remeasure` and `mandated_delivery_round()`), never
by matching prose:

```
IMPL-45 declared    : impl-guide/SKILL.md, tests/test_prototype_delivery_handoff_contract.py
IMPL-45 bound (new) : tests/fixtures/skill-behaviour/context-budget.json
        via         : families.delivery, mandated_delivery_round
IMPL-61 declared    : impl-verify/SKILL.md, outcome-review/SKILL.md, redo-code-review/SKILL.md,
                      tests/test_foreign_repo_gate.py, tests/test_lifecycle_gate_dispatch.py
IMPL-61 bound (new) : tests/fixtures/skill-behaviour/context-budget.json
        via         : families.delivery, families.review, mandated_delivery_round

OLD derivation, shared paths: none  -> DISJOINT -> one wave   (the failure)
NEW derivation, shared paths: tests/fixtures/skill-behaviour/context-budget.json
```

**The clause that names it** is relation 4's "this repository binds recorded byte counts, fixtures
and baselines to the files they measure, so the paths its tests actually touch beyond its declared
list are that card's too" — reached through both cards' `SKILL.md` files, which sit on a mandatory
invocation path whose measured maximum and delivery-round total that fixture records.

The binding is a live reader, not a structural story — measured on **both** halves of the pair:

- IMPL-45's half: this card's own +476 B to `impl-guide/SKILL.md` moved the recorded figures
  608002/303528 → live 608478/304004 and reddened
  `ContextCostTests.test_the_recorded_mandated_delivery_round_matches_a_live_remeasure`.
- IMPL-61's half: appending 64 bytes to `impl-verify/SKILL.md` moved 608478/304004 → live
  608542/304068 and reddened the same test. Restored byte-identically, sha256
  `a5bf477eba31fae79b5987d63e697d6f7cda5d78c83f326bf0de0dadd6c179f6` before and after.

### 5. Existing tests pass; Ruff, mypy, lossless guard green

- `python3 -m unittest tests.test_runtime_execution_contract` → `Ran 205 tests` / `OK`
- `python3 -m unittest tests.test_skill_behaviour` → `Ran 261 tests` / `OK`
- `python3 -m ruff format --check .` → `192 files already formatted`, exit 0
- `python3 -m ruff check .` → `All checks passed!`, exit 0
- `python3 -m mypy` → `Success: no issues found in 17 source files`, exit 0
- `python3 references/finding_guard.py check --root . --base HEAD` → exit 0,
  `ok (967 findings, 924 cards, 149 open); 848 artifacts in scope, 848 Git-visible, 0 changed since the base`

Not run, per instruction: the whole suite and the coverage floors. The two known-red modules
(`tests.test_report_content_contract`, `tests.test_gate_reader_scope_contract`) were not touched and
no baseline was widened.

## Deviation, stated plainly — this card is its own replay

`tests/fixtures/skill-behaviour/context-budget.json` is **not** in IMPL-3's declared `- Files:`, and
I wrote it. Refusing would have left `tests.test_skill_behaviour` red at HEAD over a module that is
not in the operator's known-red baseline — widening red to protect a declaration the card itself
exists to prove incomplete. Under the new relation 4, that fixture **is** IMPL-3's path: the card's
own edit forces its recorded value to move, and the reader that writes the value says so by name.
IMPL-3's own card is the fourth measured instance of the failure it fixes.

Consequence for the wave that follows: **IMPL-2 also edits `impl-guide/SKILL.md`**, so under
relation 4 it shares this exact fixture with IMPL-3 and must re-record 608478/304004 to whatever its
own byte change produces. IMPL-2 is already ordered after IMPL-3 (wave 3 vs wave 2), which is the
ordered wave relation 4 requires — but it must not be run concurrently with any other card that
moves a mandatory-path skill file's bytes.
