# Pragmatic Review — v71

## Review moment
- **Date:** 2026-11-07 08:37:30
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 1f09dc68933d189345aa98c2330154cdd4da0c49 — chore: session wrap-up — allowlist the delivery commands used each release [session-wrap-up]
- **Scope:** one subject: `tools/wave_driver.py` `no_writer_commit`'s owner rule, as a consumer met it. Consumer `nop-parity-session2` reported it on 2026-11-07 for repository `/Users/botmateusz/workspaces/szallas-apps-master/worktrees/nop-figma-parity-20261102`, guide `docs/impl-guides/operator-findings-20261106-2240-nop-per-fold-95-impl-guide-20261106-2350.md`, wave 9 (`IMPL-09`). Code read: `no_writer_commit` and its caller in `close`; `tools/round_evidence.py` `card_scope_paths`; the `WAVE_DRIVER_RERUN` refusal in `close`; `tests/test_wave_driver.py` `NoWriterCommitTests`. Evidence read as data: the consumer's `g3-w9/launch-input.json`, `g3-w9/close-round/capture-agent-9.json` and `steps.json`, and the guide at the consumer's HEAD `5fa1d7d728e6ebd1021b29fa3c3704a8264a52fd`. Every probe ran in a fresh `git clone --shared` copy under the review's own `work/` directory. v57 (the `--final`-only stop) is a separate review and is not repeated here
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.7

## Summary

The `--final` no-writer-commit stop exists to save a final gate, report and verification on a wave whose file-owning writers delivered nothing (OP-07 of the 2026-10-13 overhead-cuts source; narrowed to `--final` by v57). It decides who owns files by asking whether a card's `#### Scope` names any path at all, so a directory counts as a file. The consumer's last wave is one orchestrator-owned reading card, `IMPL-09`. Its Scope is ``Files: `docs/impl-guides/` ``, the directory its implementation report lands in. Its agent returned `complete` with zero produced entries, as the card intends. So `close-round 9 g3-w9 --final` ends `wave 9: blocked — no writer commit` (R1, R2). The two other routes are correctly refused: `WAVE_DRIVER_RERUN` refuses re-closing wave 8 as final, and a dispatch already reserved refuses re-preparing wave 9. So the round has no legal path to its report or verification. CR-01 narrows the owner rule to file paths: a Scope entry that ends in `/` names no file. The change is +2/−1 in one function, plus one add-only test.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 8 | ❌ crit. | `tools/wave_driver.py` `no_writer_commit`: `owners` admits an agent when `any(card_scope_paths(<card body>) for card in agent["cards"])`, so any Scope path counts, a directory included. Caller: `close`'s `blocked = inputs.final and no_writer_commit(...) and not delegated_writers`. Test home: `tests/test_wave_driver.py` `NoWriterCommitTests` | **A consumer round with no legal close.** The consumer's wave 9 carries only `IMPL-09`, a live side-by-side reading. The card says it is "**not a writer step**". Its owner is the orchestrator's integration step, and its Scope is ``Files: `docs/impl-guides/` `` (R1). The agent's capture reads `agent: Agent 9`, `committed: true`, `terminal_state: complete`, `produced_entries: {}` (R2). Replaying the predicate on those exact inputs returns `True` at `1f09dc68` and `False` with the fix (R3). `close-round 9 g3-w9 --final` therefore ends `blocked`, with no gate, collection, report or verification. The handover says to re-plan the wave with the operator. Both fallbacks are refused by guards that are right to refuse: `close-round 8 … --final` gets `WAVE_DRIVER_RERUN: HEAD contains g3-w9`, and re-preparing wave 9 gets `INNER_REDISPATCH: dispatch already reserved` (consumer report). Across 2,089 guide cards, 158 Scopes name a directory. In 27 cards every Scope entry is a directory: 8 in this repository and 19 in the consumer's (R4) | **Only the stop's coverage of a directory-only writer.** If a card whose Scope names only directories (for example the consumer's `IMPL-15`: `app/lib/`, `app/test/figma_parity/`, …) commits nothing on a `--final` wave, that wave now runs its final gate and readings instead of stopping. The card then reaches `launch-verify` and the verifier with no commit behind it, where an `implemented` claim fails as it does for any card. That is the cost OP-07 saved, not a correctness guarantee. v57 already recorded that a non-final wave reaches verification this way. Unchanged: a wave with a file-path owner that committed nothing still stops. A declared loss and one committing sibling still lift the stop. A file-owning sibling still decides when a directory-only sibling shares the wave (new test, second reading). The three existing `NoWriterCommitTests` pass with the fix (R5) | OP-07, `docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md` (B-07): "a wave that produced no writer commit ends `blocked`, with no gate, report or verification … a measure-only card's zero-byte capture does not count as a missing commit". v57 CR-01 narrowed it to `--final`. Neither record names a directory, and the function's own docstring says "A measure-only card names no file in its `#### Scope`". So the guard is kept and only its owner reading is narrowed to what its record says | In `no_writer_commit`'s `owners`, count only Scope entries that do not end in `/`: `any(not path.endswith("/") for card in … for path in card_scope_paths(…))`. Add one test, `test_a_card_whose_scope_names_only_a_directory_is_no_owner`, to `NoWriterCommitTests` |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v71.md#CR-01` | Exit status of a test the repair adds: `NoWriterCommitTests.test_a_card_whose_scope_names_only_a_directory_is_no_owner`. It asserts by `assertEqual` that `(no_writer_commit(<both cards' Files = docs/impl-guides/>), no_writer_commit(<only IMPL-1's Files = docs/impl-guides/>))` over two zero-byte captures is `(False, True)` | From the repository root: `python3 -m unittest tests.test_wave_driver.NoWriterCommitTests.test_a_card_whose_scope_names_only_a_directory_is_no_owner` (exact structural reading: the test's exit status). Revert probe: with `tools/wave_driver.py` at `1f09dc68`, the same test reads `FAIL`, `Tuples differ: (False, True) != (True, True)` | At `1f09dc68` the test is absent. With the test added and `tools/wave_driver.py` at that commit: `FAILED (failures=1)`, `(False, True) != (True, True)` (R5). With `fix.patch`: the class `Ran 4 tests … OK` (R5). Production replay over the consumer's own wave-9 inputs: `True` at `1f09dc68`, `False` with the fix (R3) |

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The `--final` no-writer-commit stop itself | One predicate, one step | Recorded failure and decision (OP-07, v57). CR-01 narrows who counts as an owner and keeps the stop | OP-07, v57 |
| `WAVE_DRIVER_RERUN` refusing `close-round 8 --final` after wave 9 was prepared | One branch | Its own text names the risk it guards: a rerun would capture the later wave's commits as this wave's. Once CR-01 lands, the consumer closes wave 9 itself, and wave 8 never needs a re-close | `close` integrate step |
| `INNER_REDISPATCH: dispatch already reserved` on re-preparing wave 9 | One refusal | The committed reservation is the ledger's own record of the attempt. Re-preparing would mint a second dispatch for one wave | consumer report |
| A `--measure-only IMPL-09=REASON` flag on `close-round` (the consumer's second proposal) | A new flag and its plumbing | Not proposed. It adds surface where narrowing an existing reading suffices | — |

## Additive recommendations found and dropped

- `prepare` skipping the launch for a card that the plan says belongs to the orchestrator and "launches no delegated writer". The plan has an Agent line for it, so the launch is what the plan says. Skipping it would be a new reading of plan prose.
- Reading a card body's "integration owner" wording, or a reading-only DoD, as measure-only (the consumer's first proposal). It is prose-keyed and adds a second owner rule beside the Scope one.
- `CLAUDE_MODEL_EVIDENCE_STALE` after a two-hour operator wait. It is already named by `claude_models.py refresh` (16.12.6, v66), and the consumer recovered with that refresh.

## Readings

- **R1** — `git -C <consumer> show 5fa1d7d7:<guide>`, section `### IMPL-09`: "This card is **not a writer step**. Its owner is the orchestrator's integration step, after waves 1–8 are integrated." `#### Scope`: ``- Files: `docs/impl-guides/` ``, `- New files: none in git (the images stay outside git)`. The execution plan's wave 9 reads: "**Agent 9 — Workstream F: live check (integration owner — the orchestrator, not a delegated writer)** — IMPL-09 — files: `docs/impl-guides/`".
- **R2** — `g3-w9/close-round/capture-agent-9.json` (SHA-256 prefix `766919bbfc52014a`): `{'agent': 'Agent 9', 'produced_entries': {}, 'committed': True, 'terminal_state': 'complete', 'declared_loss': None}`. `g3-w9/launch-input.json` (SHA-256 prefix `8b4a4d8277eb2049`): agents `[('Agent 9', ['IMPL-9'])]`, cards `['IMPL-09']`.
- **R3** — `wave_driver.no_writer_commit(json.load(launch-input.json), [capture-agent-9.json], <guide at 5fa1d7d7>)`, run from this branch at `1f09dc68`: `True`. Run from the review's clone with `fix.patch` applied: `False`.
- **R4** — `card_sections`/`card_scope_paths` over every non-report Markdown file under `docs/impl-guides/` and `docs/plumbrule/impl-guides/` in both repositories: 2,089 cards, 158 with at least one directory entry. Cards whose entries are all directories: 8 here (1 since 2026-10-13, `IMPL-6` of the `…-20261020-1434-…-impl-guide-20261020-1519.md` guide, ``docs/audits/``) and 19 in the consumer's (4 since 2026-10-13: `IMPL-15` of the `…-20261102-1400-…` guide, `IMPL-5` of both `…-20261106-1932-…` guides, and `IMPL-9` of this guide).
- **R5** — the review's clone at `1f09dc68` with `fix.patch` (+2/−1 in `tools/wave_driver.py`, +18 added lines in `tests/test_wave_driver.py`). With `tools/wave_driver.py` reverted: `FAILED (failures=1)`, `AssertionError: Tuples differ: (False, True) != (True, True)`. With the fix: `python3 -m unittest tests.test_wave_driver.NoWriterCommitTests` gives `Ran 4 tests … OK`. `ruff format` and `ruff check` over both files are clean.

## Open operator questions

- **Q1 (admission and placement).** Admit CR-01 into a 16.12.8 patch release as an inline repair (G-64 and the inline-repair authorization)? The repair fits the bound: one file +2/−1 and an add-only test file. No cycle of this repository is in flight. The consumer holds its round open at wave 9. After the release, it reruns `close-round 9 g3-w9 --final` with its original arguments.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `1f09dc68933d189345aa98c2330154cdd4da0c49`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v71.md low`
