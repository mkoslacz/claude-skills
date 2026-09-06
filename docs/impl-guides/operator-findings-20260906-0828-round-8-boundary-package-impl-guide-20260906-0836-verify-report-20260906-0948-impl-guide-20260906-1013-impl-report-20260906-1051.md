*plumbrule v12.0.1*

# Implementation Report — the round-9 target-IV replan: the sweep reads single selections whatever they filter by, and a guide-time reading's control key reads outside the card

**Delivery round:** 9 of 50 (`D-12`)
**Source:** `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md`, `none`

## Summary
- **Source guide:** `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md`
- **Source report:** `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-1`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-2` — initial/full attempt of the direct target-IV replan guide, admitted by `accept_target_iv_guide` then `begin_implementation_attempt` after replaying round 8 and recording `O(8)` with the two IVs' entering accounting (`delivery_round=9`, bound 50 under `D-12`; `scratchpad/round9/admission.txt`).
- **Worker terminal receipts:** one `worker-terminal-receipt-v1` per writer. Wave 1 (one writer on the Claude harness, `D-14`): `ae2adc194552e4504` (Agent 1, `IMPL-1`/`IMPL-2`, `claude-sonnet-5`/`xhigh`) → producing commit `a899ae5` in its own worktree, cherry-picked onto `main` as `W1` `8b741ec126718309ead9a09450b5a5c6b9ea71dd` (3 paths); integration → `I1` `d385ed7d2d880d0d32ea368d5ee23945c5dd8507` (3 paths); two receipts.
- **Integration writer:** `python3 tools/round_evidence.py capture --root . --expected-base <last W of the wave> --integration-owner orchestrator:integration`, taken after the wave's integration commit: base `8b741ec…` observed `d385ed7…`.
- **Ownership result:** the writer changed exactly its 3 declared paths, read from the worktree and the capture, never from the runtime's claim; the integration writer's 3 paths (the context-budget fixture, the worker report, the stage register) are the context-budget re-record and the round's registers, overlapping the writer's `tests/test_skill_behaviour.py` only through the structurally marked `--integration-owner` capture that the re-record is.
- **Wave gate exit status:** wave 1: 0
- **Wave gate detail:** Wave 1 — `tools/worker_terminal_record.py --workspace-mode isolated` over one writer capture (the Claude transcript as the native record) and one integration capture (base `8b741ec`), base `4759a90`, head `d385ed7…`, **two** receipts; `tier_honouring.py report --runtime claude` one `agree` row (`claude-sonnet-5`/`xhigh`, `standard`, declared by canonical identifier). Re-measured by the orchestrator in the worktree before the producing commit: the `IV-01` reading `False`/`0` and the `IV-02` reading `True`/`True`; `tests.test_falsifiable_card_contract` `OK` (128 tests); `skill_payload_budget.py` exit 0 (`impl-guide` 41,229 B); ruff/mypy clean; the diff exactly the three declared paths (+330 −34). Verdict of record the whole-tree at `I1`, the round's final tree, under **Final tests** below.
- **Installation:** `tracked 31; agent 31` — `./install.sh` exit 0 at `I1` (`62 link(s) across 2 agent(s)`); one `*/SKILL.md` file changed this round: `impl-guide` (`IMPL-2`); no skill added or renamed.
- **Result commit:** `d385ed7d2d880d0d32ea368d5ee23945c5dd8507` — `I1`, the round's final tree: one writer commit and one integration commit on `4759a90` (`W1` `8b741ec`, `I1` `d385ed7`).
- **Runtime and workspace mode:** **the Claude harness, by `D-14`**: the Codex route was re-tested through `tools/codex_wave.py` before the wave (2026-09-06T08:14Z, 1 of 1 `usageLimitExceeded`; the account resets 2026-09-07 06:04); the writer ran as a Workflow subagent in its own worktree (`isolation: 'worktree'`), the orchestrator integrated serially. `tools/codex_wave.py close` stays unexercised outside its fixture (ask 6 of the round-8 specification survives).
- **Reasoning tier applied:** under `D-15` both cards are `standard`: wave 1 declared `claude-sonnet-5`/`xhigh` for Agent 1 (`IMPL-1`/`IMPL-2`); `tools/tier_honouring.py report --runtime claude` → `agree`, no `high` card in the round.
- **Agent bases:** wave 1 (Agent 1) cut by the harness from a stale ref and recovered with `git merge --ff-only 4759a90…` (the stage-row commit), reported as its HEAD before work and re-measured before capture.
- **Cost vector:** tokens from the Workflow tool's own usage lines: wave 1 — 306,286 subagent tokens, 101 tool uses, 23.6 min wall clock for one agent carrying two cards (the Codex re-test cost one failed turn). Round total: the same figures — one wave, one writer. **Prompt/context bytes:** the wave-1 brief 38,401 B, beginning with the full-prefix (25,659 B). Money: `unavailable`.
- **Final tests:** 2976 (+9 new against the guide's recorded baseline of 2967 at `3afe70d`), measured at `d385ed7d2d880d0d32ea368d5ee23945c5dd8507` — `Ran 2976 tests in 587.7s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`; the run's `Failing records:` block names exactly the two operator-reserved modules with the record set identical to round 8's `I2`.
- **Branch coverage (changed files):** read from the combined whole-tree dataset at the result commit `d385ed7`: 93% / 85% / 88% / 87% / 98% against floors 91 / 83 / 83 / 85 / 95, every one exit 0.
- **Source-integrity evidence:** worktrees beyond the primary checkout **48** (`git worktree list | wc -l` minus one; the one dirty worktree `wf_8f9858f7-ce4-1` is a round-4 agent's, untouched): the round-9 writer worktree under `.claude/worktrees/wf_*` sits clean at its producing commit (`a899ae5`) with `git status --porcelain` empty; the Codex worktree the `D-14` re-test cut was removed clean before any byte. `impl-save/*` tags **0** (`git tag -l 'impl-save/*' | wc -l`). `worktree-wf_*` branches **91** (`git branch --list 'worktree-wf_*' | wc -l`) — the harness adds one per agent worktree. The delegated writer committed nothing: the producing commit was made by the orchestrator from the writer's bytes and cherry-picked, tree-equal, onto `main`.
- **Final post-join global audit:** `python3 references/finding_guard.py check --root . --base HEAD` at `I1` → exit 0 — `finding guard: ok (1049 findings, 994 cards, 175 open); 924 artifacts in scope, 924 Git-visible, 0 changed since the base`; `tools/skill_payload_budget.py` exit 0 (`impl-guide` 41,229 B; largest `design-prototype` 43,942 B under its recorded exemption); `tools/context_budget_rerecord.py check` → `OK; 0 files changed`; `ruff format --check` (209 files), `ruff check`, `mypy` (23 source files) and `shellcheck --severity=error` clean.
- **Total cards:** 2 | ✅ 2 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-1` | implemented | Producing commit `a899ae5` (`W1` `8b741ec`; Agent 1, `standard` → `claude-sonnet-5`/`xhigh`). Reading re-run by the orchestrator in the worktree: `{'sweep_admits_a_single_selection_lifecycle_glob': False, 'live_single_selection_sites': 0}` (was `True`, `2`), the declared negative control unchanged. `lifecycle_glob_selector_offenders`' third arm now climbs the AST from the glob call through transparent wrappers (`sorted`, `list`, `tuple`, `set`, a comprehension's `for`) to its first real consumption — `next(...)`, a single-index subscript, a one-element unpacking — and flags it whatever the pattern filters by; a `for` loop stays a corpus sweep; the two `tests/test_skill_behaviour.py` sites read an exact `GUIDE_FILENAME`. Five new tests, one rewritten (suffix filtering no longer exempts a single selection); `tests.test_falsifiable_card_contract` `OK` (128 tests). DoD 5/5. |
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-2` | implemented | Producing commit `a899ae5` (`W1`). Reading re-run: `{'impl_guide_requires_a_control_key_the_repair_cannot_move': True, 'a_reader_flags_a_control_key_the_repair_moves': True}` (both `False` at emission), control unchanged. `control_key_scope_defects` flags a `control`-named key that echoes another key's expression verbatim or by one comparison-polarity step (`in`/`not in`, `is`/`is not`, `==`/`!=`) — the exact shape of round 8's two defects: run over the committed round-8 guide it names `IMPL-2:control_alias_pair_today` and `IMPL-5:control_glob_present_today` and nothing else; over this guide's cells nothing; `impl-guide/SKILL.md`'s reading template carries the rule (41,229 B, exit 0). The card's literal rule — a key naming a path the `- Files:` line declares — was measured first and flagged all five round-8 cards, because every control legitimately reads a file the card also changes (writer deviation 1); the echo rule is what separates the two defects from the three sound controls. Four new tests. DoD 6/6. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| 1 | `IMPL-1` | `tests.test_falsifiable_card_contract` (the widened arm, the live census), `tests.test_skill_behaviour` (the two exact-path sites) | the sweep admitted a single-selection lifecycle glob that filtered by neither suffix → a wildcard glob whose result is consumed by a single selection is an offender whatever it filters by; the two live sites read exact paths | `W1` `8b741ec`; reading `True`/`2` → `False`/`0`; the round-8 verifier's exact source line is now an offender, a `for` over every match is not |
| 2 | `IMPL-2` | `tests.test_falsifiable_card_contract` (the control-key reader over the round-8 fixture cells and this guide's cells) | no rule and no reader for a reading key named control that the card's own repair moves → one `impl-guide/SKILL.md` sentence and a reader that names card and key | `W1`; reading `False`/`False` → `True`/`True`; the round-8 guide's two cells named, the three sound controls and this guide's cells clean |

## Probe results

No card named a mutation probe, so this table has zero rows and claims nothing.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Architectural changes

- The lifecycle-glob sweep now has three arms: a wildcard glob naming exactly one report suffix, a wildcard glob whose result is consumed by a single selection whatever it filters by, and the corpus-sweep exemption for a call whose every match is read.
- A guide-time reading's `control` key is a rule with a reader: the key reads outside the card's declared scope, and a key whose expression names a declared path or symbol is a defect named by card and key — read over staged and committed post-rule guides, with the round-8 guide as the flagged fixture.
- No new state store anywhere.

## Warnings

1. `IMPL-2`'s reader implements the defect's measured shape (an echo or one-step negation of another key's expression), not the card's literal wording (a path the card declares it changes): the literal rule flagged every round-8 control, sound ones included. The verifier reads whether the echo rule is the rule `IV-02` asked for; the rule's sentence in `impl-guide/SKILL.md` states the intent (a control reads outside the card's own scope) and the reader states the measured shape.
2. The sweep's third arm reads consumption shape from the AST of each test module's text; an unrecognised consumption stays a corpus sweep by design, so a novel single-selection idiom would pass until named.

## CLAUDE.md Changes Made

The integration writer re-recorded the context-budget fixture at `I1` for `impl-guide/SKILL.md`'s growth (40,693 → 41,229 B); the `CLAUDE.md` figures sentence was unchanged by the re-record (the family maxima did not move). No other `CLAUDE.md` change.

## Deviations from plan

1. **`IMPL-2`'s detection shape** — the literal rule was implemented, measured against the committed round-8 guide, and replaced by the echo/negation rule that reproduces exactly the two defects (writer deviation 1, recorded with its measurement).
2. **`IMPL-1` rewrote one existing test** (`test_excluding_both_suffixes_is_admitted` → `…_no_longer_exempts_a_single_selection`) because suffix filtering no longer exempts a single selection, and updated one assertion's message text.
3. **The context-budget re-record ran at `I1`** for the one mandatory-path file the wave grew.

## Failed / skipped cards

None — 2 of 2 cards implemented.

## Follow-up

- `D-14`: return to Codex when the account limit resets (2026-09-07 06:04); the first Codex-closed wave closes through `tools/codex_wave.py close`.
- `EFF-01` of the round-7 outcome review: the proposed `landed` decision row waits for the operator.
- If a later reading wants the literal path-based control rule as well, it needs a way to separate a control that reads a different fact about a changed file from one that echoes the observable; the measurement that showed five false positives is in the worker report.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md`
- Scope: `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-1`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-2`
- State: `implemented`
- Evidence: `d385ed7d2d880d0d32ea368d5ee23945c5dd8507`; `python3 tools/concurrent_test_run.py` → `Ran 2976 tests in 587.7s across 59 modules (2 failed)`, both operator-reserved; five coverage floors exit 0; the wave gate exit 0 with generated receipts; `tools/tier_honouring.py report` `agree`
- Next: `/impl-verify docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-impl-report-20260906-1051.md`
