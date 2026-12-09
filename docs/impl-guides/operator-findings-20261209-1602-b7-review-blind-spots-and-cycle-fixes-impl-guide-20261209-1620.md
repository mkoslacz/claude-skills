# Implementation guide — Package B-7: cross-stack code-review blind spots (`review_evidence.py` suffixes, a lifecycle-free census with a `catch-all` trigger, the `review_facts.py` facts packet, the checklist and open-class rules wired into both full reviews), prospective consumer proxy enforcement (`R7`), cycle-scoped dispatch holders and a lawful sibling-retain route (`R5`, `R6`), a `LANE`-bound `reach-new`, fresh native-writer evidence in `run-wave`, and a complete coordinator and planner recipe (OP-01..OP-10)

**Toolkit version:** 16.12.81
**Source:** `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md`
**Generated:** 2026-12-09 16:20:00
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes-impl-guide-20261209-1620-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes-impl-guide-20261209-1620.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261209-1620.md`
**Acceptance sweep:** none

## Subject history and triage

- **Lineage.** The source is the operator's Package B-7 of 2026-12-09, promoted from the committed specification `docs/specs/b7-review-blind-spots-and-cycle-fixes-20261209-1602.md` (E-01) with every decision final (`G-DECISION` cleared). One line per prior cycle that named a subject; every prior ref below is closed (absent from `finding_guard.py open` at the planning base, where 88 of 2,053 findings are open and ten of them are this source's):
  - OP-01 (the languages `tools/review_evidence.py` measures): no guide carded its suffix sets — not attempted.
  - OP-02 (the flat-directory census): `docs/audits/operator-findings-20261128-2007-flat-role-directories.md#OP-01` and `#OP-02` (IMPL-1 and IMPL-2 of `docs/impl-guides/operator-findings-20261128-2007-flat-role-directories-impl-guide-20261128-2010.md`) created `tools/layout_census.py`, and `docs/audits/operator-findings-20261208-2208-b4-cycle-speedup-and-review-quality.md#OP-05` (IMPL-5 of `docs/impl-guides/operator-findings-20261208-2208-b4-cycle-speedup-and-review-quality-impl-guide-20261208-2225.md`) set `SIZE_TRIGGER_FILES = 15` and the cross-stack role words; both cycles closed what they named — converged. No guide carded excluding lifecycle documents or a catch-all trigger: not attempted.
  - OP-03, OP-04 and OP-05 (a mechanical facts packet, the checklist's blind spots, and their wiring into the two full reviews): no guide carded them — not attempted.
  - OP-06 (proxy readings): `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-07` (IMPL-4 of `docs/impl-guides/operator-findings-20260907-2340-round-16-package-impl-guide-20260908-0007.md`) introduced the proxy declaration rule as this repository's staged reader, and every later card that touched that reader closed — converged. No guide carded enforcing it where a consumer's staged gate narrows to the lossless guard: not attempted. The four consumer sightings (E-08) are consumer-cycle observations, never toolkit attempts.
  - OP-07 (the dispatch holder and the sibling retain route): `docs/audits/pragmatic-review-report-v65.md#CR-01` (IMPL-1 of `docs/impl-guides/pragmatic-review-report-v65-impl-guide-20261105-1015.md`) shaped the `dispatch already reserved` refusal, and `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447.md#IMPL-3` moved the holder loop verbatim into `tools/attempt_identity.py` — both converged. No guide carded scoping it to the reserving cycle or rerouting a sibling's retain refusal: not attempted.
  - OP-08 (`test_reach`'s `new` half): `docs/audits/pragmatic-review-report-v166.md#CR-03` (IMPL-7 of `docs/impl-guides/pragmatic-review-report-v166-impl-guide-20261204-2310.md`) made `gate_depth.test_reach` the one reach owner with its two layout halves — converged. The B-6 cycle met the base-red `reach-new` closes and carded nothing for them: not attempted.
  - OP-09 (`run-wave`'s native writers and `collect`'s spec read): `run_wave` came from `docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md#IMPL-1`, whose cycle closed its findings — converged; both defects are fresh findings of a later review: not attempted.
  - OP-10 (the coordinator recipe): `docs/audits/operator-findings-20261208-2208-b4-cycle-speedup-and-review-quality.md#OP-01` (IMPL-1 of the B-4 guide named above) wrote `## Pre-close sequence` — converged. No guide carded completing it or a planner pre-flight section: not attempted.

  No subject reaches three attempted cycles, and none has two attempted cycles that each ended with a fresh finding, so the convergence gate does not fire.
- **Paperwork gate.** Every prior cycle above changed a tool or test file, so no subject has a paperwork run: zero.
- **Triage.** All ten findings clear the `low` floor (eight high, two medium) and each becomes one card, IMPL-n for OP-0n and IMPL-10 for OP-10. No rejection, `landed` row or recurrence `Source` ref is proposed — no source row is marked persisting and no direct commit carries any finding's work — and no card needs an operator decision: every boundary is decided in the source (B-01..B-11) and the operator's run instruction. One source term has no code behind it and is recorded rather than decided: OP-10's `package-preflight --before-ledger` names a flag `tools/round_close.py` does not parse (base item 8), so IMPL-10 documents the identity-only form the parser admits before `ledger-init` and adds no flag.

## Planning base and evidence

- **Base.** `4408a0d078cbc46b8884e65e07e74345df5c5567` on `claude/b7-code-review-blind-spots-20261209`, `version.txt` `16.12.81`. It is the source's read commit `390fa961948c80408ec9af18edc467a1586869c8` plus the source report alone (`git diff --name-only 390fa961 4408a0d0` names that one file), on top of `7937c4b0` (`v16.12.81`).
- **Environment.** Every reading ran from the repository root through `tools/plumbrule-env`: `PYTHONPATH` and `VIRTUAL_ENV` unset, `/Users/botmateusz/.claude/skills-runtime/bin` then `/opt/homebrew/bin` first on `PATH`, each command under `/bin/sh -c` as the close's `readings` step runs it. The coordinator's baseline log is `.plumbrule/tmp.noindex/evidence/b7-20261209/planning-base-full.out`; every planning probe ran in a scratch directory outside the repository and left the tree clean.
- **Source cells.** Each card copies its finding's `Read how` and `Value at emission` cells byte for byte. SHA-256 of each command followed by one newline: OP-01 `2d1e649b59dfef9448a2b320e48838118b8c0561fb75908658887c5af0058f53`, OP-02 `10123e2b3d40702dedee0b253fe27dca7ca4190e8799d8597906730906f21ecd`, OP-03 `92076a63dd3ad94f0c4a8eddcbca3ab2ec0f40d33fc5486b6de2506915d39a90`, OP-04 `2008ceface75942c2316d171dad1fbd1460ba3ebede8ddb42f1b5da0fa2a7613`, OP-05 `805c09d721b9f3e582e9d4827e1d049ccf8e65666ffab2a237354f429ef6be85`, OP-06 `897b4e4858ad36096df8eff919e8fd5a327042df6072db99822d29500594be42`, OP-07 `1c96412179175436d15c50799673e98291813a0f18ce2842e73707162f3dc270`, OP-08 `e705656ad4b58976df39a78125309883fa2c192f88bd337c65ede55c56ace1d9`, OP-09 `1d5498b77cc86b97e886c5489b403852983239ad526208379040093ff09a21d5`, OP-10 `4047cff10890cedad4e5ddd0b050c8b562703025801db5a49309f353ab27087c`.

### What the base reads

1. **The ten source readings** each exit 0 at the base and print their value at emission unchanged: OP-01 `False False False`, OP-02 `False False True`, OP-03 `False False`, OP-04 `False False False`, OP-05 `False False True`, OP-06 `False False False`, OP-07 `False False True`, OP-08 `True False False`, OP-09 `False False`, OP-10 `False False`.
2. **Every reading can reach its target with the requested repair, traced rather than assumed.** OP-01's third key calls `source_metrics` on a `.zsh` path, which takes the C-family grammar (a leading `#` is code there) until `.zsh` joins `HASH_COMMENT_SUFFIXES`. OP-02's `docs/plumbrule/impl-guides` entry exists only because no prefix is excluded, `Sources/App/Core` is a leaf holding ten files, and `lib/views` stays under fifteen while `lib` holds no direct file. OP-03's synthetic repository carries a `V3` stem, `import SwiftUI` under `Core`, a six-parameter Swift function nested four deep with a `Bool` parameter, an `OrphanHelper` no test names and a `scripts/` file, and it is staged, so `git ls-files` lists it. OP-04, OP-05 and OP-10 read inline code spans and headings a documentation edit adds. OP-06's report is untracked in a fresh repository, where `draft_errors` (strict without a root) returns `[]` and `finding_guard.py check` prints `finding guard: ok (1 findings, 0 cards, 1 open); 1 artifacts in scope, 0 Git-visible, 1 changed since the base` and exits 0, so a prospective rule reaches it in both places; the test module's own `proxy_reading_defects` already names that row with the whitespace-delimited word `proxy` both keys split on. OP-07's runs fit `dispatch_holders`' existing `(path, calls)` input, which the third key already reads. OP-08 needs only `LANE`, which `tests/artifact_layout.py` declares as `frozenset({...})` with `test_wave_driver` in it and `test_review_cycle_phase_contract` out of it. OP-09's run exits 0 at the base and renders the injected native writer first, with `expires` equal to the prepare-time `staleAt` — exactly the 3,600,000 ms short of the refreshed catalogue that the reading adds — so refreshing that writer's evidence moves its first key alone, and `collect` raises `AttributeError` on the list, which a mapping check turns into `ValueError`. No source reading is defective.
3. **The cards' own readings at the base.** IMPL-1 `FAILED (errors=1)` (new tests), `48 0`, `[]`, `[0]`; IMPL-2 `FAILED (errors=1)`, `15 None []`, `9 0`, `[]`, `[0]`; IMPL-3 `FAILED (errors=1)`, `2 [] True True` (the script is absent, exit 2), `2 True True True`, the stdlib reading exits 1 (`FileNotFoundError`), `OK`, `[]`; IMPL-4 `[0]`, `True 1`, `[]`; IMPL-5 `FAILED (errors=1)`, `OK`, `redo-code-review True True True 214000`, `0 0 True 4324000 48000`, `[0, 0, 0, 0, 0, 0, 0, 0] 0`, `135 0`; IMPL-6 `['proxy_declaration_defect', 'proxy_reading_defects', 'proxy_reading_reasons'] False`, `False False`, `FAILED (errors=1)` twice, `718 0`, `[]`, `[0, 0]`; IMPL-7 `FAILED (errors=1)`, `FAILED (errors=2)`, `OK`, `226 0`, `[]`, `[0, 0]`; IMPL-8 `FAILED (errors=1)`, `OK`, `False False`, `23 0`, `[]`, `[0]`; IMPL-9 `FAILED (errors=1)`, `99 0`, `[]`, `[0]`; IMPL-10 `[] False`, `False [five helper names] []`, `[]`, `296 0`. Each `FAILED (errors=n)` names a test class that does not exist yet.
4. **Context budgets, derived by running CLAUDE.md's family one-liner on every Markdown file a card edits.** `references/review-areas.md` and `redo-code-review/SKILL.md` print `(19674, 'review')`: both sit on `redo-code-review`'s mandatory path, the `review` maximum at 194,326 B under a 214,000 B ceiling. `extended-code-review/SKILL.md` prints `(96332, 'review')` (extended-code-review, 117,668 B, not the maximum); `references/finding-class.md` prints `(244090, 'delivery')` (toolkit-repair only); `review-cycle/SKILL.md` reaches review-cycle alone (215,832 B, under the delivery maximum impl-verify at 240,376 B); `references/canonical-layout.md` and `references/execution-cost-controls.md` print `[]`. The fixture records family maxima only (`measured_max_bytes`, the receipt, `tests/test_skill_behaviour.py`'s history and `CLAUDE.md`'s figure sentence), so only IMPL-4 and IMPL-5 move recorded figures. `headroom_rule_defects` needs 214,000 B at or above the maximum × 1.10 rounded up to the next 1,000 B, so the `review` maximum may reach 194,545 B; its `headroom_acknowledgement` is valid only under 10 % headroom, so the maximum must stay at or above 192,601 B. The two files' combined net change on that path is therefore −1,725 B to +219 B, inside which `close-round --final`'s `context` step re-records with no ceiling change; outside it the step refuses. Measured feasibility, in scratch copies never committed: a draft carrying every rule of OP-04 (1) by folding the bullets they supersede grew `references/review-areas.md` by +93 B and turned OP-04's first key `True`; one replacing `redo-code-review`'s `layout_census.py` sentence by the facts invocation grew it by +69 B and turned OP-05's second key `True`; a plain additive draft of OP-04 (1) alone grew +404 B, over the window.
5. **Skill and code budgets.** `python3 tools/skill_payload_budget.py` exits 0 with no `headroom:` line; the largest skill is `impl-verify` at 46,173 B, which no card edits, and the warning keys on that skill alone (`HEADROOM_FLOOR_BYTES` 500). Orchestration code, every `*.py` under `tools/` and `references/`, measures 4,288,783 B against the 4,324,000 B cap: 35,217 B of room. IMPL-6 moves 8,718 B of reader code from a test module into `tools/report_preflight.py`, which then counts toward the cap.
6. **Readers of these files that record values (relation 3), derived by running each.** The context-budget figures move only for IMPL-4 and IMPL-5 (item 4). tests.test_continuous_mode_contract's `test_every_shipped_tool_is_claimed_by_a_step` needs every `tools/*.py` named in `review-cycle/SKILL.md`'s step table, and refuses a row naming a file that does not exist, so the new tool and its row land together (IMPL-3). tests.test_lifecycle_path_census counts a `.read_text()`/`.read_bytes()`/`open` of a `root / <name>` join in a `tools/*.py` function as a raw sink to classify in `NOT_LIFECYCLE` (IMPL-3). `tests/artifact_layout.py`'s lane census places every test module that imports a lifecycle-reader tool, spells a lifecycle path and builds a Git fixture; at the base `unplaced_modules` prints `[]`, tests.test_attempt_identity is one Git fixture from entering it, tests.test_workflow_codex one lifecycle-path spelling from it, a tool naming `lifecycle_paths`, `_canonical_artifact_path` or `canonical_ref` becomes a reader, and no card owns `tests/artifact_layout.py`, so every test-adding card keeps the census at `[]`. tests.test_refusal_route_census needs every `raise` in `tools/wave_driver.py` to end with the `tools/refusal_route.py` tail; `tests/refusal_routes_wave_driver.py` classifies nothing IMPL-7 adds. Every pinned `WAVE_DRIVER_RETAIN` message in tests.test_wave_driver and tests.test_direct_runner_e2e is a main-run or standalone `retain` refusal, none a `--with-run` sibling's, so IMPL-7's reroute moves no pinned text and owes no `Pinned text:` line. tests.test_lightweight_contract's `test_redo_citations_stay_off_the_mandatory_path` keeps `references/finding-class.md` and `references/canonical-layout.md` off `redo-code-review`'s mandatory path, and its `ProseAssertionSubjectTests` counts a test that reads text and asserts a literal with `assertIn` as a prose assertion. tests.test_round_close, tests.test_inner_redispatch, tests.test_runtime_execution_contract and tests.test_writer_checks pin sentences of `references/execution-cost-controls.md` outside `## Pre-close sequence`, which no test pins. tests.test_wave_driver_2's `AttemptOwnerRoutingTests` pins `dispatch_holders`' record-free behaviour against the base loop.
7. **What wave 1's own close selects.** `gate_depth.test_reach` over the eight `tools/` and `references/` Python files wave 1 changes — and identically over those plus its eleven test modules — selects 140 modules in `default` — tests.test_skill_behaviour and tests.test_context_budget_rerecord among them — and 70 in `new`, 60 of those outside `LANE`. A non-final close has no `context` step, and `close-round` imports `tools/gate_depth.py` before it integrates the writers (CLAUDE.md, Gotchas), so wave 1's close runs the base `test_reach`.
8. **The documented pre-ledger command refuses.** `python3 tools/round_close.py package-preflight --root . --facts <facts.json>` exits 1 with `package-preflight: full draft check needs --root, --ledger and --stages together`: the parser admits `--facts` alone (identity only, `package-identity-preflight-v1`) or all four of `--root`, `--facts`, `--ledger` and `--stages` (the full replay), and `ledger-init --root --facts` sits between them. `--collection` is a `wave_driver.py close-round` option ("an earlier wave collection to carry into this wave's final handover") and also `launch-verify`'s and `launch-outcome`'s; `--target-subset` is `round_close.py observe`'s; `--outcome-accounting` belongs to `observe` and `resume`. No `package-facts` subcommand exists: the facts are the JSON file `--facts` names, read by `_package_facts` and `_package_bootstrap` in `tools/round_close.py`.
9. **Committed source reports with undeclared proxies.** The test module's `proxy_reading_defects` names at least one row in 61 committed `docs/audits/operator-findings-*.md` reports, every one active at HEAD, `docs/audits/operator-findings-20260908-1112-round-21-package.md` (seven rows) among them; a retroactive rule would refuse all 61.
10. **Whole-tree baseline.** The coordinator's run of `tools/plumbrule-env python3 tools/concurrent_test_run.py` at the base printed `Ran 6976 tests in 520.9s across 191 modules (0 failed)`, an empty `Failing records:` set and `LANE modules=11 differential=0 held=0 stale=0 flaky=0`, exit 0. Its seconds size the run and are never a threshold.

## Triage notes

Decisions this guide relies on, never restated as new decisions:
- **B-01..B-10** fix each finding's requested outcome and acceptance.
- **B-11 and the operator's run instruction**: everything stays in this worktree on `claude/b7-code-review-blind-spots-20261209`; no merge to `main`, no `./install.sh`, no `version.txt`, `CHANGELOG.md` or `CLAUDE.md` `- Version:` edit, no push. No card reads or writes `claude-skills-b6`, `shortcuts_cheatsheet`, `ab-test-diagnosis*`, Guardian's parked worktrees, `P2`, or Claude Code model and effort routing (`tools/claude_models.py`, the Claude table of `references/runtime-execution.md`). `ORCHESTRATION_CODE_CAP_BYTES` (4,324,000 B), `TARGET_BYTES` (48,000 B) and every context-budget ceiling stay as they are ("zero cap increases"). Every `SKILL.md` stays at or under 48,000 B with no `headroom:` line, and no test is deleted. `tools/review_facts.py` is stateless, stdlib-only, read-only and at most 12,000 B; `redo-code-review` keeps its zero-prior-audit isolation; `layout_census` keeps `{"flat": [...]}` and `SIZE_TRIGGER_FILES = 15`; OP-06's rule is prospective through `_active_at_head` with `references/finding_guard.py` at or above 91 %; `dispatch_holders` stays backward compatible with `record=None` and tests.test_refusal_route_census green; OP-08 runs in wave 1. A writer never runs `rm -rf` on an unguarded shell variable: literal paths, `${VAR:?}` or `shutil.rmtree`.
- **G-426** (blocker mode) and **G-435** (consumer repositories are read only): no card or test reads, copies or changes a consumer repository.

Choices this guide makes:
1. **One card per finding**, IMPL-n for OP-0n and IMPL-10 for OP-10, so each card's guide-time reading prints keys that card moves.
2. **Three waves, nine agents** (`## Execution plan`): the six Python fixes in parallel, then IMPL-3 beside IMPL-10, then IMPL-4 followed by IMPL-5 in one agent.
3. **OP-04 and OP-05 run last, in one agent.** The source's packing lists them among the file-disjoint findings, and they are, but three readings move them out of wave 1: a non-final close has no `context` step while wave 1's reach selects tests.test_skill_behaviour (base item 7), so a review-figure change in wave 1 would redden that wave's own close; OP-05 wires the tool OP-03 creates (wave 2) and tests the rules OP-04 writes; and the two share one +219 B window (base item 4), which one writer can fit and two concurrent writers could each spend. The operator's explicit placements hold: OP-08 in wave 1, OP-03 and OP-10 in wave 2, OP-03 after OP-02.
4. **OP-10's synchronization is the final close's.** The operator's "OP-10 can finalize any context-budget sync after OP-04/OP-05" is met by `close-round --final`'s `context` step, which runs after OP-04 and OP-05 and is the one owner of that re-record (impl-guide Step 4); `references/execution-cost-controls.md` itself moves no figure (base item 4), so IMPL-10's three synchronization files stay byte-unchanged in its own commits.
5. **No `--before-ledger` flag.** IMPL-10 documents `package-preflight --facts <facts.json>` as the pre-ledger check and names the source's term for it (base item 8); adding a flag is outside OP-10's `Area`.
6. **The proxy reader moves and is reached lazily.** `references/finding_guard.py` runs as a script with only `references/` on `sys.path`, and `tools/report_preflight.py` loads the guard through `tools/lifecycle_paths.py`; IMPL-6 therefore imports the moved reader inside the guard's new check, after making the toolkit root importable, and only when a candidate exists. No copy of the reader lives anywhere but `tools/report_preflight.py`.
7. **The cycle record is the reservation's own.** `inner_redispatch.reserved_at` returns `request["record"]` only once `_relative` admits it as an exact repository-relative Markdown path, so the value `_unspent_reservation` passes equals what every call of that cycle stores in `execution_budget.record`.
8. **Fresh evidence for native writers only at render.** IMPL-9 refreshes the copy it renders; the launch input on disk stays as `prepare` wrote it.
9. **A code budget per file** (`## Code budget`), read once at the integration commit by IMPL-5.
10. **The lane census holds.** `tools/layout_census.py` and `tools/review_facts.py` stay stdlib-only and name no lifecycle-reader mark, and no new test makes a module enter `tests/artifact_layout.py`'s population (base item 6).
11. **Tiers.** IMPL-1, IMPL-2 and IMPL-8 are `economy`: two files each, an exact DoD, revert-checkable tests and no design decision left. The rest are `standard`. None is `high`: no subject has a failed or partial attempt, and no card names an architectural change other cards' mechanisms depend on — the facts packet is a stateless read-only CLI IMPL-5 only invokes.
12. **No consumer and no `docs/` history is touched**, and no card re-records context figures.

## Open at planning

- **The review family's +219 B window** (base item 4) is the plan's main risk. IMPL-4 takes at most +150 B and IMPL-5 the remainder, one agent writing both, and IMPL-5's window reading is the measurement of record. If every requested rule cannot be carried inside it, the card reports the overflow as a deviation and stops: raising the `review` ceiling is an operator decision this package's "zero cap increases" forecloses, and moving existing mandatory-path text off the path is not requested by any finding.
- **Wave 1's close and `reach-new`** (base item 7). That close runs the base `test_reach`, so it may meet the B-6-measured base-red non-lane modules under `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new` before IMPL-8's fix is loaded; how that close proceeds is the coordinator's call at the close. Wave 2's close, a new process on the integrated tree, runs IMPL-8's `LANE`-bound selection, as the operator's placement intends.
- **Context figures.** IMPL-4's and IMPL-5's edits move the `review` maximum; no writer runs `python3 tools/context_budget_rerecord.py apply`, and a writer's tests.test_skill_behaviour, tests.test_context_budget_rerecord or tests.test_version_consistency failure that names only recorded figures is expected until `close-round --final`'s `context` and `commit` steps re-record and commit them (the fixture, `tests/test_skill_behaviour.py`'s recorded history and `CLAUDE.md`'s figure sentence, never its `- Version:` line); the final close admits its own context commits.
- **The orchestration-code cap.** `## Code budget` allows 31,200 B of the 35,217 B of room; IMPL-5's readings run once at the integration commit, and a breach is repaired by trimming the round's own code, never by raising the cap.
- **Coverage floors.** A floor read below its threshold at the final integration is a gate failure for the round's repair; no floor is lowered. `tools/*` (83 %) and `references/finding_guard.py` (91 %) count only code exercised in-process.
- **Blocker mode** (`G-426`). Before each wave, the final close or the verifier, check whether a hotfix is in flight; while one is, start none of them.
- **No release step.** `version.txt`, `CHANGELOG.md`, the `CLAUDE.md` `- Version:` line, merge to `main`, `./install.sh` and push stay with the operator (B-11).

**Outside this guide's scope, named so their absence is not read as completion:** every other open ref of the open set at emission (78 of 88); raising any ceiling, cap or `TARGET_BYTES`; a `--before-ledger` flag; changing `consumer_core_plan`; widening `LANE` beyond `G-421-Q3`'s eleven modules; rewriting review areas 18–24 or weakening an existing gate; retroactively refusing committed source reports; altering direct-runner stage roles or legacy three-stage receipts; rewriting `_approximate_metrics` into full parsers; changing unrelated `tools/wave_driver.py` commands.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-01` | IMPL-1 extends the suffix sets `review_evidence.py measure` and the report gate's `## Diff review evidence` read | `OP-01`'s reading; IMPL-1's tests | Orchestrator integration owner |
| `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-02` | IMPL-2 changes `layout_census.census`, which both full reviews pipe `git ls-files` into and IMPL-3's `layout` section calls | `OP-02`'s reading; IMPL-2's tests | Orchestrator integration owner |
| `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-03` | IMPL-3 creates `review_facts.py`, which IMPL-5's preparation step runs once per full review | `OP-03`'s reading; IMPL-3's tests | Orchestrator integration owner |
| `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-04` | IMPL-4 edits the checklist the three code reviews read and the two conditional references | `OP-04`'s reading; IMPL-5's contract tests | Orchestrator integration owner, with the final close's `context` step |
| `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-05` | IMPL-5 edits both full reviews' preparation | `OP-05`'s reading; IMPL-5's tests and window, budget and cap readings | Orchestrator integration owner, with the final close's `context` step |
| `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-06` | IMPL-6 adds the rule to `draft_errors` (`round_close.py preflight` and every report publication) and to `guard_changes` (`finding_guard.py check`, the lossless gate a consumer's narrowed staged gate keeps) | `OP-06`'s reading; IMPL-6's tests | Orchestrator integration owner |
| `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-07` | IMPL-7 changes `dispatch_holders`, which `_unspent_reservation` calls in every `wave_driver.py prepare`, and `close_round`'s retain step | `OP-07`'s reading; IMPL-7's tests | Orchestrator integration owner |
| `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-08` | IMPL-8 changes `test_reach`, which every non-final `close-round` and writer test scope calls | `OP-08`'s reading; IMPL-8's tests; wave 2's own close | Orchestrator integration owner |
| `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-09` | IMPL-9 changes `run_wave` (the coordinator's `executor_runner`) and `collect` (the integrator brief's first command) | `OP-09`'s reading; IMPL-9's tests | Orchestrator integration owner |
| `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-10` | IMPL-10 edits the section `review-cycle/SKILL.md` sends every round's coordinator to | `OP-10`'s reading; IMPL-10's parse and helper readings | Orchestrator integration owner |

## Code budget

| File | Card and its share | Ceiling of growth over the planning base |
|---|---|---|
| `tools/review_evidence.py` | IMPL-1 | 400 B |
| `tools/layout_census.py` | IMPL-2 | 1,500 B |
| `tools/review_facts.py` | IMPL-3 (new) | 12,000 B (B-03) |
| `tools/report_preflight.py` | IMPL-6, the 8,718 B moved plus the draft rule | 10,500 B |
| `references/finding_guard.py` | IMPL-6 | 2,000 B |
| `tools/attempt_identity.py` | IMPL-7 | 800 B |
| `tools/wave_driver.py` | IMPL-7 | 1,500 B |
| `tools/gate_depth.py` | IMPL-8 | 1,500 B |
| `tools/workflow_codex.py` | IMPL-9 | 1,000 B |
| Total orchestration code | | 31,200 B: at most 4,319,983 B, at least 4,017 B under the 4,324,000 B cap |

Reuse is the budget's premise: `_approximate_metrics`, `layout_census.census`, `review_evidence.SOURCE_SUFFIXES`, `_active_at_head`, `_committed_history`, `untail`, `next_step`, `_driver`, `claude_models.require_pair` and `render_workflow` are called, never copied. Test modules do not count.

## Cards

### IMPL-1: `tools/review_evidence.py` measures Swift, Kotlin, Dart, Objective-C, C#, Scala, Elixir and shell-family sources and reads `#` as a comment in `.bash`, `.zsh`, `.ex` and `.exs`

**Source:** `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — cross-stack source suffixes
**Wave:** 1
**Reasoning tier:** economy
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,976 tests across 191 modules, 0 failed, `tools/plumbrule-env python3 tools/concurrent_test_run.py`, measured at `4408a0d078cbc46b8884e65e07e74345df5c5567` (the planning base) on this host by the coordinator; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines, retained only to size the run. modules: tests.test_review_evidence 8.7 s

#### Context

`review_evidence.py measure` and the report gate's `## Diff review evidence` measure only paths whose suffix is in `SOURCE_SUFFIXES`, so all 37 `.swift` files of `shortcuts_cheatsheet` v6 were skipped, and `source_metrics` reads a `.zsh` or `.ex` file's `#` lines with the C-family grammar, as code (E-02). Both sets are frozensets near the top of the module, and `_approximate_metrics` already implements both comment grammars.

#### Reading at guide time

`docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-01` — Read how: `python3 -c "import sys;sys.path.insert(0,'.');from tools import review_evidence as R;need={'.swift','.kt','.kts','.dart','.m','.mm','.cs','.scala','.ex','.exs','.bash','.zsh'};hneed={'.bash','.zsh','.ex','.exs'};zm=R.source_metrics(b'# why\necho 1\n','scripts/run.zsh');print(need.issubset(R.SOURCE_SUFFIXES),hneed.issubset(R.HASH_COMMENT_SUFFIXES),zm.get('comment_lines')==1 and zm.get('code_lines')==1)"` — from the toolkit root

Value at emission: `False False False` at `390fa961`; target: `True True True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It prints whether `tools/review_evidence.py`'s `SOURCE_SUFFIXES` holds all twelve requested suffixes, whether its `HASH_COMMENT_SUFFIXES` holds `.bash`, `.zsh`, `.ex` and `.exs`, and whether `source_metrics` measures a two-line `.zsh` payload as one comment line and one code line. Re-run at the planning base it prints the value at emission.

#### What to do

1. In `tools/review_evidence.py`, add `.swift`, `.kt`, `.kts`, `.dart`, `.m`, `.mm`, `.cs`, `.scala`, `.ex`, `.exs`, `.bash` and `.zsh` to `SOURCE_SUFFIXES`, and `.bash`, `.zsh`, `.ex` and `.exs` to `HASH_COMMENT_SUFFIXES`. Nothing else in the module changes: the C-family suffixes take `_approximate_metrics`' existing `//` and `/* … */` grammar, the hash suffixes its leading-`#` grammar, and the `parser` label stays `line-prefix-approximation`.
2. Add `CrossStackSourceSuffixTests` to `tests/test_review_evidence.py`: through `source_metrics`, `.swift`, `.dart` and `.kt` payloads count `//` lines and a `/* … */` span as comments and a quoted `/*` as code; `.zsh` and `.ex` payloads count a leading `#` as a comment and an `echo "#x"` line as code; and through `measure` on a temporary Git repository built as the module's existing `measure` tests build one, a changed `.swift` file and a changed `.zsh` file each appear in the measured rows with their metrics. Compare exact values (`assertEqual`); build no fixture that spells a lifecycle path (base item 6).

Reuse: `grep -n "^SOURCE_SUFFIXES\|^HASH_COMMENT_SUFFIXES\|^def source_metrics\|^def _approximate_metrics\|^def measure" tools/review_evidence.py` → the two sets and their readers; `grep -n "def test.*measure\|line-prefix-approximation" tests/test_review_evidence.py` → the fixtures to build on.

#### Scope
- Files: `tools/review_evidence.py`, `tests/test_review_evidence.py`
- New files: none
- Dependencies: none
- `OP-01`'s `Area` names both files. IMPL-3 imports the extended `SOURCE_SUFFIXES` in wave 2; nothing else reads the sets' membership.
- Whole-tree readers this change reaches, run by name: tests.test_review_evidence, tests.test_report_preflight, tests.test_report_content_contract, tests.test_implementation_authorship.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from tools import review_evidence as R;need={'.swift','.kt','.kts','.dart','.m','.mm','.cs','.scala','.ex','.exs','.bash','.zsh'};hneed={'.bash','.zsh','.ex','.exs'};zm=R.source_metrics(b'# why\necho 1\n','scripts/run.zsh');print(need.issubset(R.SOURCE_SUFFIXES),hneed.issubset(R.HASH_COMMENT_SUFFIXES),zm.get('comment_lines')==1 and zm.get('code_lines')==1)"` prints `True True True` at the round's result commit; the planning base prints `False False False`.
- [ ] **New tests.** reading: `python3 -m unittest tests.test_review_evidence.CrossStackSourceSuffixTests 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=1)`.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='4408a0d078cbc46b8884e65e07e74345df5c5567';fs=['tests/test_review_evidence.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `48 0` at the round's result commit, as at the planning base.
- [ ] **Lane census unchanged.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests import artifact_layout as A;print(A.unplaced_modules(Path('.')))"` prints `[]` at the round's result commit, as at the planning base.
- [ ] **Inside its budget.** reading: `python3 -c "import pathlib as P,subprocess as S;B='4408a0d078cbc46b8884e65e07e74345df5c5567';fs=('tools/review_evidence.py',);print([len(P.Path(f).read_bytes())-len(S.run(['git','show',B+':'+f],capture_output=True,check=True).stdout) for f in fs])"` prints one integer of at most 400 at the round's result commit; the planning base prints `[0]`.
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`) passes in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- An uppercase `.SWIFT` path is measured: membership is read on the lowercased suffix.
- A `.zsh` line `echo "#x"` is code: only a leading `#` opens a hash comment.
- A `.kt` line holding `"/*"` inside a string stays code: the C-family grammar is quote-aware.
- A `.txt` path is still skipped by `measure`.

#### Test scenarios
- **Unit:** removing `.zsh` from `HASH_COMMENT_SUFFIXES` reddens the `.zsh` comment assertion and OP-01's third key; removing `.swift` from `SOURCE_SUFFIXES` reddens the `measure` row assertion and OP-01's first key.
- **Integration:** a temporary repository whose diff changes one `.swift` and one `.zsh` file yields `measure` rows for both, each labelled `line-prefix-approximation`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-3

### IMPL-2: `tools/layout_census.py` leaves Plumbrule's lifecycle documents out of the census and flags a leaf catch-all directory of ten or more files `catch-all`, keeping `SIZE_TRIGGER_FILES = 15` and the `{"flat": [...]}` shape

**Source:** `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-02`
**Severity/Priority:** high
**Workstream:** B — lifecycle-free census and catch-all trigger
**Wave:** 1
**Reasoning tier:** economy
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,976 tests across 191 modules, 0 failed, `tools/plumbrule-env python3 tools/concurrent_test_run.py`, measured at `4408a0d078cbc46b8884e65e07e74345df5c5567` (the planning base) on this host by the coordinator; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines, retained only to size the run. modules: tests.test_layout_census 0.4 s

#### Context

The census reads every tracked path, so on `shortcuts_cheatsheet` it flagged four Plumbrule `docs/` directories as flat role directories, and its only size rule is fifteen direct files, so `Core/`, `Utils/` or `Shared/` dumping grounds of ten to fourteen files pass silently (E-03). The source fixes the prefix list, the basename set and the ten-file trigger; IMPL-3's `layout` section and IMPL-4's `catch-all` text build on both.

#### Reading at guide time

`docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-02` — Read how: `python3 -c "import sys;sys.path.insert(0,'.');from tools import layout_census as L;docs=L.census(['docs/plumbrule/impl-guides/g'+str(i)+'.md' for i in range(16)])['flat']==[];ca=L.census(['Sources/App/Core/Mod'+str(i)+'.swift' for i in range(10)])['flat'];ca_ok=any(e.get('directory')=='Sources/App/Core' and {'catch-all'}.issubset(set(e.get('triggers',[]))) for e in ca);ctrl=L.census(['lib/views/v'+str(i)+'_view.dart' for i in range(14)])['flat']==[];print(docs,ca_ok,ctrl)"` — from the toolkit root

Value at emission: `False False True` at `390fa961`; target: `True True True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It prints whether `tools/layout_census.py`'s `census` returns `{"flat": []}` for sixteen files under `docs/plumbrule/impl-guides`, whether ten files in `Sources/App/Core` produce an entry for that directory whose `triggers` include `catch-all`, and whether fourteen files in `lib/views` stay clean. Re-run at the planning base it prints the value at emission.

#### What to do

1. In `tools/layout_census.py`, hold the six lifecycle prefixes the source names (`docs/plumbrule/`, `docs/cycle-state/`, `docs/audits/`, `docs/impl-guides/`, `docs/specs/`, `docs/learnings/`) in one module constant and drop paths under them in `census` before the directory map is built, so they neither count as files nor make a parent a directory with subdirectories. Keep the module stdlib-only and name no lifecycle-reader mark: `tools/lifecycle_paths.py` would load `references/finding_guard.py` and its third-party parser, and a tool naming it counts as a lifecycle reader in the lane census (base item 6).
2. Add `CATCH_ALL_DIRS` and `CATCH_ALL_TRIGGER_FILES = 10` exactly as the source spells them, and append `"catch-all"` to a directory's `triggers` when it is a leaf (not in `directories_with_subdirectories`) whose lowercased basename is in `CATCH_ALL_DIRS` and which holds at least ten direct files. `SIZE_TRIGGER_FILES = 15`, the key rule and their order stay as they are, a directory meeting several rules lists each trigger, and the result keeps exactly `{"flat": [...]}` with the same five keys per entry.
3. Add `LifecycleDocAndCatchAllTests` to `tests/test_layout_census.py`: sixteen files under each of the six prefixes return `{"flat": []}`, while sixteen under `docs/guides/` still flag `size`; ten files in `Sources/App/Core` flag `catch-all` and nine do not; ten files in `Utils` beside a `Utils/sub/` file do not; fourteen in `lib/views` stay clean; a fifteen-file `shared` leaf lists both `size` and `catch-all`; the script-mode CLI prints the same results. Every existing test stays byte-unchanged.

Reuse: `grep -n "^SIZE_TRIGGER_FILES\|^def census\|directories_with_subdirectories\|^def main" tools/layout_census.py` → the rule sites; `grep -n "def entry\|def test_script_mode" tests/test_layout_census.py` → the expected-entry helper and the subprocess pattern.

#### Scope
- Files: `tools/layout_census.py`, `tests/test_layout_census.py`
- New files: none
- Dependencies: none
- `OP-02`'s `Area` names both files.
- Whole-tree readers this change reaches, run by name: tests.test_layout_census, tests.test_artifact_layout.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from tools import layout_census as L;docs=L.census(['docs/plumbrule/impl-guides/g'+str(i)+'.md' for i in range(16)])['flat']==[];ca=L.census(['Sources/App/Core/Mod'+str(i)+'.swift' for i in range(10)])['flat'];ca_ok=any(e.get('directory')=='Sources/App/Core' and {'catch-all'}.issubset(set(e.get('triggers',[]))) for e in ca);ctrl=L.census(['lib/views/v'+str(i)+'_view.dart' for i in range(14)])['flat']==[];print(docs,ca_ok,ctrl)"` prints `True True True` at the round's result commit; the planning base prints `False False True`.
- [ ] **New tests.** reading: `python3 -m unittest tests.test_layout_census.LifecycleDocAndCatchAllTests 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=1)`.
- [ ] **Constants.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from tools import layout_census as L;print(L.SIZE_TRIGGER_FILES,getattr(L,'CATCH_ALL_TRIGGER_FILES',None),sorted(getattr(L,'CATCH_ALL_DIRS',())))"` prints `15 10 ['common', 'core', 'helper', 'helpers', 'lib', 'misc', 'shared', 'util', 'utils']` at the round's result commit; the planning base prints `15 None []`.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='4408a0d078cbc46b8884e65e07e74345df5c5567';fs=['tests/test_layout_census.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `9 0` at the round's result commit, as at the planning base.
- [ ] **Lane census unchanged.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests import artifact_layout as A;print(A.unplaced_modules(Path('.')))"` prints `[]` at the round's result commit, as at the planning base.
- [ ] **Inside its budget.** reading: `python3 -c "import pathlib as P,subprocess as S;B='4408a0d078cbc46b8884e65e07e74345df5c5567';fs=('tools/layout_census.py',);print([len(P.Path(f).read_bytes())-len(S.run(['git','show',B+':'+f],capture_output=True,check=True).stdout) for f in fs])"` prints one integer of at most 1500 at the round's result commit; the planning base prints `[0]`.
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`) passes in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes, every assertion of tests.test_layout_census unchanged; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- `docs/plumbrule.md` is still counted: each prefix ends with `/`.
- A file nested deeper under `docs/specs/` is excluded too.
- A ten-file `core` directory with a `core/sub/` child is not `catch-all`: it is not a leaf.
- `Common` and `COMMON` both match: the basename is lowercased.

#### Test scenarios
- **Unit:** removing the prefix filter reddens the sixteen-file `docs/plumbrule/impl-guides` case and OP-02's first key; setting `CATCH_ALL_TRIGGER_FILES` to nine reddens the nine-file negative case.
- **Integration:** lifecycle paths piped through the CLI in script mode, with the repository root filtered out of `PYTHONPATH`, print `{"flat": []}`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-3, IMPL-4

### IMPL-3: `tools/review_facts.py --root <repo>` prints one deterministic, stateless, stdlib-only JSON facts packet — `layout`, `file_sizes`, `naming_smells`, `readability_outliers`, `layer_imports`, `conditional_and_scripts`, `module_test_map` — in at most 12,000 B, and a round step claims it

**Source:** `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-03`
**Severity/Priority:** high
**Workstream:** G — review facts packet
**Wave:** 2
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,976 tests across 191 modules, 0 failed, `tools/plumbrule-env python3 tools/concurrent_test_run.py`, measured at `4408a0d078cbc46b8884e65e07e74345df5c5567` (the planning base) on this host by the coordinator; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines, retained only to size the run. modules: tests.test_continuous_mode_contract 1.0 s, tests.test_lifecycle_path_census 1.9 s; tests.test_review_facts unmeasured

#### Context

Clusters C1–C4 spent 269 ad-hoc tool calls on `wc`, `awk` and `grep` and still missed `*V3Tests.swift`, test monoliths, 821–954-line god files, nesting and parameter outliers, UI-in-core imports, orphan scripts and two untested modules (E-04); no tool computes those facts. IMPL-2 (wave 1) supplies the `layout` section and IMPL-1 (wave 1) the source suffixes. Every shipped tool must be claimed by a row of `review-cycle/SKILL.md`'s `## Which tool performs each step of a round`, and a raw `root / <name>` read in a tool is a sink its census classifies (base item 6), so both land here.

#### Reading at guide time

`docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-03` — Read how: `python3 -c "import json,pathlib as P,subprocess as S,sys,tempfile as T;tool=P.Path('tools/review_facts.py');ok_sz=tool.is_file() and tool.stat().st_size<=12000;ok_run=False;N=chr(10);td=T.TemporaryDirectory();d=P.Path(td.name);p_big=d/'Sources/Core/BigCore.swift';p_orp=d/'Sources/Core/OrphanHelper.swift';p_tst=d/'Tests/AppTests/ConfigV3Tests.swift';p_scr=d/'scripts/unused.sh';big=N.join(['import SwiftUI','func complex(a:Int,b:Int,c:Int,d:Int,e:Int,f:Bool){',' if a>0 {','  if b>0 {','   if c>0 {','    if d>0 {','     print(e)','    }','   }','  }',' }','}']+['let x'+str(i)+'=1' for i in range(510)])+N;orp='struct OrphanHelper{}'+N;tst=N.join(['let b=BigCore()']+['// t' for _ in range(810)])+N;scr='#!/bin/sh'+N+'echo hi'+N;g1=['git','init','-q'];g2=['git','add','.'];fr='--root';keys={'layout','file_sizes','naming_smells','readability_outliers','layer_imports','conditional_and_scripts','module_test_map'};kn='naming_smells';kl='layer_imports';km='module_test_map';kz='zero_test_mentions';kr='readability_outliers';ks='conditional_and_scripts';exec(N.join(['if ok_sz:',' S.run(g1,cwd=d,check=True)',' [p.parent.mkdir(parents=True,exist_ok=True) for p in (p_big,p_orp,p_tst,p_scr)]',' p_big.write_text(big);p_orp.write_text(orp);p_tst.write_text(tst);p_scr.write_text(scr)',' S.run(g2,cwd=d,check=True)',' r=S.run([sys.executable,str(tool.resolve()),fr,str(d)],capture_output=True,text=True)',' data=json.loads(r.stdout) if r.returncode==0 else {}',' ok_run=keys.issubset(set(data)) and bool(data.get(kn)) and bool(data.get(kl)) and bool(data.get(kr)) and bool(data.get(ks)) and bool(data.get(km,{}).get(kz))']));td.cleanup();print(ok_sz,ok_run)"` — from the toolkit root

Value at emission: `False False` at `390fa961`; target: `True True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It prints whether `tools/review_facts.py` exists at no more than 12,000 B, and whether, run as a script on a staged synthetic repository, it exits 0 and prints JSON carrying all seven section keys with non-empty `naming_smells`, `layer_imports`, `readability_outliers` and `conditional_and_scripts` and a non-empty `module_test_map` `zero_test_mentions`. The first key gates the second: with no file the second is never computed. Re-run at the planning base it prints the value at emission.

#### What to do

1. Create `tools/review_facts.py`, a module and CLI `python3 tools/review_facts.py --root <repo>` that lists tracked files with `git -C <root> ls-files -z`, reads only those files, writes nothing (no cache, registry, sidecar or temporary file) and prints one JSON object with sorted keys and stable list order, holding exactly the seven sections the source defines:
   - `layout`: `layout_census.census` over the tracked paths.
   - `file_sizes`: production source files over 500 lines with `lines`, `band` (`"500-1000"` or `">1000"`) and approximate `types` and `members` counts, and test files over 800 lines.
   - `naming_smells`: production and test files whose stem carries one of the source's tokens (`CR\d+`, `IV\d+`, `OP\d+`, `EFF\d+`, `V\d+`, `Phase\d+`, `Round\d+`, `Sprint\d+`, `PR\d+`, `Fix\d+`, `Bug\d+`, `Ticket\d+`, `Regression`, `Misc`) at a CamelCase or separator boundary, so `ConfigV3Tests` matches and `Overview` does not.
   - `readability_outliers`: functions and methods over 50 lines, with `max_nesting` above 3 or with `param_count` above 5, and boolean flag parameters, each row naming path, line, name and the measured values; a declarative UI builder (a SwiftUI `body`, a Flutter `build`, a component returning JSX) is marked as one rather than reported for its nesting.
   - `layer_imports`: the source's UI and presentation imports (`SwiftUI`, `AppKit`, `UIKit`, `react`, `vue`, `svelte`, `package:flutter/material`, `package:flutter/widgets`, `tkinter`, `PyQt5`, `PyQt6`, `PySide6`) in files under a `core`, `domain`, `service` or `model` directory, any case and depth.
   - `conditional_and_scripts`: each source file's counts of `#if `, `#[cfg(` and `//go:build`, and every tracked file under `scripts/` with its inbound reference count across tracked non-documentation files.
   - `module_test_map`: an object over every tracked production source file with its test-file mention counts by stem and by declared type names, carrying the key `zero_test_mentions` that lists the files no test mentions.
   Classify source and test files once, from `tools/review_evidence.py`'s `SOURCE_SUFFIXES` (stdlib-only) and test-path rules. Documentation, lifecycle documents and prior audit reports are never opened, which is what keeps `redo-code-review`'s zero-prior-audit isolation true (B-05). Import only the standard library plus `tools.layout_census` and `tools.review_evidence`, behind the module-level `if __package__ in {None, ""}: sys.path.insert(0, str(Path(__file__).resolve().parents[1]))` the script-mode CLIs carry (CLAUDE.md); spell none of `lifecycle_paths`, `_canonical_artifact_path` or `canonical_ref`, since a tool spelling one counts as a lifecycle reader in the lane census (base item 6). The file stays at or under 12,000 B.
2. In `review-cycle/SKILL.md`'s step table, add the row for the step that runs the packet — a full code review's mechanical facts — naming `<resolved-toolkit>/tools/review_facts.py`; that skill is not its family's maximum (base item 4) and stays under 48,000 B.
3. In `tests/test_lifecycle_path_census.py`'s `NOT_LIFECYCLE`, classify each raw sink the new module adds as `tools/review_facts.py:<function>` with its reason (it reads a tracked source file, never a lifecycle artifact); no key may name a function that holds no sink.
4. Create `tests/test_review_facts.py` over synthetic repositories built with `git init` and `git add` (no commit needed): each smell token and a non-smell stem; a 501-line and a 1,001-line source and an 801-line test; nesting 4 against 3, six parameters against five, a `Bool` and a `bool` flag, and a declarative builder; UI imports inside and outside a core directory; each conditional directive; a referenced and an orphan script; a tested and an untested module; a prior audit under `docs/audits/` that never appears in the output; byte-identical output on a second run with the file listing unchanged; and the CLI as a real subprocess with the repository root filtered out of `PYTHONPATH`. Tests import the module in-process too, so `tools/*` stays at or above 83 %. Compare exact values, never literals over read text (`ProseAssertionSubjectTests`).

Reuse: `grep -n "^def census\|^def main" tools/layout_census.py` → the census; `grep -n "^SOURCE_SUFFIXES" tools/review_evidence.py` → the suffix set; `grep -n "__package__ in" tools/*.py` → the script-mode pattern; `grep -n "Which tool performs each step" review-cycle/SKILL.md` → the step table; `grep -n "^NOT_LIFECYCLE" tests/test_lifecycle_path_census.py` → the sink table; `grep -n "def test_script_mode" tests/test_layout_census.py` → the subprocess pattern.

#### Scope
- Files: `review-cycle/SKILL.md`, `tests/test_lifecycle_path_census.py`
- New files: `tools/review_facts.py`, `tests/test_review_facts.py`
- Dependencies: none
- `OP-03`'s `Area` names the two new files. `review-cycle/SKILL.md` is owned for the step row tests.test_continuous_mode_contract requires of every shipped tool, and `tests/test_lifecycle_path_census.py` for the sink classification its census requires (base item 6). `tools/layout_census.py` and `tools/review_evidence.py` are imported, never changed here.
- Whole-tree readers this change reaches, run by name: tests.test_review_facts, tests.test_continuous_mode_contract, tests.test_lifecycle_path_census, tests.test_artifact_layout, tests.test_skill_payload_budget, tests.test_lightweight_contract.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import json,pathlib as P,subprocess as S,sys,tempfile as T;tool=P.Path('tools/review_facts.py');ok_sz=tool.is_file() and tool.stat().st_size<=12000;ok_run=False;N=chr(10);td=T.TemporaryDirectory();d=P.Path(td.name);p_big=d/'Sources/Core/BigCore.swift';p_orp=d/'Sources/Core/OrphanHelper.swift';p_tst=d/'Tests/AppTests/ConfigV3Tests.swift';p_scr=d/'scripts/unused.sh';big=N.join(['import SwiftUI','func complex(a:Int,b:Int,c:Int,d:Int,e:Int,f:Bool){',' if a>0 {','  if b>0 {','   if c>0 {','    if d>0 {','     print(e)','    }','   }','  }',' }','}']+['let x'+str(i)+'=1' for i in range(510)])+N;orp='struct OrphanHelper{}'+N;tst=N.join(['let b=BigCore()']+['// t' for _ in range(810)])+N;scr='#!/bin/sh'+N+'echo hi'+N;g1=['git','init','-q'];g2=['git','add','.'];fr='--root';keys={'layout','file_sizes','naming_smells','readability_outliers','layer_imports','conditional_and_scripts','module_test_map'};kn='naming_smells';kl='layer_imports';km='module_test_map';kz='zero_test_mentions';kr='readability_outliers';ks='conditional_and_scripts';exec(N.join(['if ok_sz:',' S.run(g1,cwd=d,check=True)',' [p.parent.mkdir(parents=True,exist_ok=True) for p in (p_big,p_orp,p_tst,p_scr)]',' p_big.write_text(big);p_orp.write_text(orp);p_tst.write_text(tst);p_scr.write_text(scr)',' S.run(g2,cwd=d,check=True)',' r=S.run([sys.executable,str(tool.resolve()),fr,str(d)],capture_output=True,text=True)',' data=json.loads(r.stdout) if r.returncode==0 else {}',' ok_run=keys.issubset(set(data)) and bool(data.get(kn)) and bool(data.get(kl)) and bool(data.get(kr)) and bool(data.get(ks)) and bool(data.get(km,{}).get(kz))']));td.cleanup();print(ok_sz,ok_run)"` prints `True True` at the round's result commit; the planning base prints `False False`.
- [ ] **New tests.** reading: `python3 -m unittest tests.test_review_facts 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=1)`.
- [ ] **Facts on this repository.** reading: `python3 -c "import json,subprocess as S,sys;st=lambda:S.run(['git','status','--porcelain','--untracked-files=all'],capture_output=True,text=True).stdout;b=st();r=[S.run([sys.executable,'tools/review_facts.py','--root','.'],capture_output=True,text=True) for _ in (0,1)];d=json.loads(r[0].stdout) if r[0].returncode==0 else {};print(r[0].returncode,sorted(d),r[0].stdout==r[1].stdout,st()==b)"` prints `0 ['conditional_and_scripts', 'file_sizes', 'layer_imports', 'layout', 'module_test_map', 'naming_smells', 'readability_outliers'] True True` at the round's result commit; the planning base prints `2 [] True True`.
- [ ] **Isolation and statelessness.** reading: `python3 -c "import pathlib as P,subprocess as S,sys,tempfile as T;td=T.TemporaryDirectory();d=P.Path(td.name);N=chr(10);S.run(['git','init','-q'],cwd=d,check=True);a=d/'docs/audits/code-review-report-v1.md';s=d/'scripts/tool.sh';m=d/'src/app.py';[p.parent.mkdir(parents=True,exist_ok=True) for p in (a,s,m)];a.write_text('PRIORAUDITMARKER scripts/tool.sh'+N);s.write_text('echo 1'+N);m.write_text('x = 1'+N);S.run(['git','add','.'],cwd=d,check=True);f=lambda:sorted(str(q) for q in d.rglob('*') if '.git' not in q.parts);b=f();r=S.run([sys.executable,str(P.Path('tools/review_facts.py').resolve()),'--root',str(d)],capture_output=True,text=True);o=r.stdout;k=f()==b;td.cleanup();print(r.returncode,'PRIORAUDITMARKER' not in o,'code-review-report' not in o,k)"` prints `0 True True True` at the round's result commit; the planning base prints `2 True True True`.
- [ ] **Stdlib only.** reading: `python3 -c "import ast,sys;t=ast.parse(open('tools/review_facts.py',encoding='utf-8').read());m={(n.module or '').split('.')[0] for n in ast.walk(t) if isinstance(n,ast.ImportFrom)}|{a.name.split('.')[0] for n in ast.walk(t) if isinstance(n,ast.Import) for a in n.names};print(sorted(m-set(sys.stdlib_module_names)-{'__future__','tools'}))"` prints `[]` at the round's result commit; at the planning base it exits 1 with `FileNotFoundError`, the file being absent.
- [ ] **Claimed and classified.** reading: `python3 -m unittest tests.test_continuous_mode_contract tests.test_lifecycle_path_census 2>&1 | tail -1` prints `OK` at the round's result commit, as at the planning base.
- [ ] **Lane census unchanged.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests import artifact_layout as A;print(A.unplaced_modules(Path('.')))"` prints `[]` at the round's result commit, as at the planning base.
- [ ] **Inside its budget.** judgment: `tools/review_facts.py` is at most 12,000 B (OP-03's reading's first key) and this card grows `review-cycle/SKILL.md` by at most 200 B.
- [ ] **Coverage.** judgment: the run of record's `tools/*` floor (83 %) holds with the new module counted.
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`), tests.test_finding_guard (`FindingGuardTests.test_no_line_a_reader_is_shown_is_quoted`, `FindingGuardTests.test_both_parsers_read_every_tracked_document_identically`, `FindingGuardTests.test_no_quoted_range_overlaps_or_runs_past_the_document`, `FindingGuardTests.test_every_tracked_artifact_agrees_with_the_rendered_document`), tests.test_gate_reader_scope_contract (`ContractTextTests.test_the_rule_has_exactly_one_home`) and tests.test_review_cycle_change_brief_contract (`ReviewCycleChangeBriefContractTests.test_the_source_report_template_has_exactly_one_non_docs_owner`) pass in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A path `git ls-files` lists but the work tree lacks is skipped, never an error.
- A source file that is not UTF-8 is read with replacement characters, never a crash.
- A repository with no tracked file prints all seven keys with empty values and exits 0.
- A `--root` outside Git exits non-zero with one line on stderr and nothing on stdout.
- A production file whose stem a test file names counts that mention, and one no test names is in `zero_test_mentions`.

#### Test scenarios
- **Unit:** dropping the `V\d+` token reddens the `ConfigV3Tests` case and OP-03's `naming_smells` key; counting a `docs/` file in `conditional_and_scripts` reddens the prior-audit isolation case.
- **Integration:** OP-03's synthetic repository through the real CLI prints all seven keys with non-empty `naming_smells`, `layer_imports`, `readability_outliers`, `conditional_and_scripts` and `zero_test_mentions`.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2
- Blocks: IMPL-4, IMPL-5

### IMPL-4: `references/review-areas.md`, `references/canonical-layout.md` and `references/finding-class.md` carry the blind-spot rules — complexity outliers and dead-code tools, `whole-repo coverage` and `zero_test_mentions`, resource cleanup and persistence migration, dependency audits, the two-signal cohesion rule and test monoliths, `catch-all`, process-named files and UI-in-core imports, and `## Open-class sweeps` — inside the review family's context window

**Source:** `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-04`
**Severity/Priority:** high
**Workstream:** I — review checklist rules and wiring
**Wave:** 3
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,976 tests across 191 modules, 0 failed, `tools/plumbrule-env python3 tools/concurrent_test_run.py`, measured at `4408a0d078cbc46b8884e65e07e74345df5c5567` (the planning base) on this host by the coordinator; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines, retained only to size the run. modules: tests.test_skill_behaviour 12.3 s, tests.test_lightweight_contract 18.2 s, tests.test_falsifiable_card_contract 7.2 s

#### Context

The shared checklist drops 500–1000-line god files into prose, accepts `0/0` diff coverage on a clean commit, and has no cognitive-complexity, dead-code-tool, resource-lifecycle, persistence-migration or dependency-audit check; `canonical-layout.md` names no catch-all, process-named or UI-in-core smell; `finding-class.md` admits a closed hand-enumerated `for t in A B C` as a `Class:` sweep (E-05). `references/review-areas.md` is on `redo-code-review`'s mandatory path, the `review` maximum, whose remaining window this card shares with IMPL-5 (base item 4); the other two references are on no review skill's mandatory path, and `test_redo_citations_stay_off_the_mandatory_path` keeps them there. This card runs first in the last wave's one agent, after IMPL-3 ships the section names its bullets cite.

#### Reading at guide time

`docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-04` — Read how: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;md=MarkdownIt();C=lambda p:{c.content for t in md.parse(P.Path(p).read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};H=lambda p:{toks[i+1].content.strip() for toks in [md.parse(P.Path(p).read_text(encoding='utf-8'))] for i,t in enumerate(toks) if t.type=='heading_open' and i+1<len(toks)};ra=C('references/review-areas.md');cl=C('references/canonical-layout.md');fc=H('references/finding-class.md');print({'max_nesting','zero_test_mentions','whole-repo coverage'}.issubset(ra),{'catch-all'}.issubset(cl),{'Open-class sweeps'}.issubset(fc))"` — from the toolkit root

Value at emission: `False False False` at `390fa961`; target: `True True True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It prints whether `references/review-areas.md` holds inline code spans whose content is exactly `max_nesting`, `zero_test_mentions` and `whole-repo coverage`, whether `references/canonical-layout.md` holds one exactly `catch-all`, and whether `references/finding-class.md` has a heading exactly `Open-class sweeps`. Re-run at the planning base it prints the value at emission.

#### What to do

1. In `references/review-areas.md`, put each rule of OP-04 (1) in the area it names: cognitive complexity (`max_nesting` above 3, `param_count` above 5, boolean flag parameters, catch-all names) and locally installed dead-code tools (`ruff`, `vulture`, `knip`, `periphery`, `deadcode`) in areas 1 and 9; `whole-repo coverage` (the per-file bottom ten business-logic files, when a local coverage tool exists) beside diff coverage, `zero_test_mentions` from `tools/review_facts.py`, and test naming and monoliths (over 800–1000 lines) in areas 4 and 17; observer, subscription, timer and resource cleanup with retain cycles, and backward-compatible persisted data with its migration, in areas 7, 14 and 15; installed dependency-audit tools in area 13; and in area 16 the two-signal cohesion rule (over 1000 lines always; 500–1000 lines with two or more responsibilities or a type of 20 or more members, included or justified as indivisible), test monoliths and uncompiled conditional build targets or flags. Write each as a terse bullet naming the facts section it acts on, and fold into it the bullets it supersedes instead of appending beside them — area 16's `wc -l`, 20-export and 50-line bullets, area 9's nesting and boolean-flag bullets, area 4's hand-made untested-module comparison (`zero_test_mentions` computes it; keep the `untested-module inventory` label `extended-code-review` cites) and area 13's `npm/pip audit` clause. `max_nesting`, `zero_test_mentions` and `whole-repo coverage` are each an inline code span with exactly that content. Keep the 24 area headings, the canonical cluster split, the code-lens routing text and areas 18–24 as they are, and keep the file's net growth at or under +150 B (a draft carrying every rule measured +93 B, base item 4). Rule text that does not fit goes to `references/canonical-layout.md`, never to a new reference.
2. In `references/canonical-layout.md`, document the `catch-all` trigger (a leaf `core`, `utils`, `common`, `shared`, `helpers` or `misc` directory, `lib` included, with ten or more direct files, as `tools/layout_census.py` reports it), process-artifact file names (`CR*`, `*V3*`, `Phase*`, `Fix*`, `Regression*`, as `naming_smells` reports them) across production and test trees, and UI-in-core imports across layers (`layer_imports`), with `catch-all` as an inline code span. Cite it from `references/review-areas.md` only in a sentence that keeps it off the mandatory path.
3. In `references/finding-class.md`, add `## Open-class sweeps`: a `Class:` sweep scans dynamically — a pattern, an AST walk or a tool's output over the whole repository — never a closed hand-enumerated list (`for t in A B C`), and closed enumeration is reserved for `Class: singular` or an explicit per-exception clause. Keep the `First found by:` clause `tools/report_preflight.py`'s `finding_classes` enforces and every sentence tests.test_falsifiable_card_contract pins.

Reuse: `grep -n "^### \|^## " references/review-areas.md references/canonical-layout.md references/finding-class.md` → the sections; `grep -n "REDO_CITED\|def test_redo_citations_stay_off_the_mandatory_path" tests/test_lightweight_contract.py` → the off-path rule; `grep -n "finding-class.md" tests/test_falsifiable_card_contract.py` → the pinned sentences; CLAUDE.md's family one-liner (`## Gotchas`) → the live window after each edit.

#### Scope
- Files: `references/review-areas.md`, `references/canonical-layout.md`, `references/finding-class.md`
- New files: none
- Dependencies: none
- `OP-04`'s `Area` names the three references. `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` and `CLAUDE.md`'s figure sentence are re-recorded by the final close's `context` step, never by this card.
- Whole-tree readers this change reaches, run by name: tests.test_skill_behaviour, tests.test_lightweight_contract, tests.test_falsifiable_card_contract, tests.test_goal_loop_contract, tests.test_delivery_flow_e2e, tests.test_report_preflight, tests.test_context_budget_rerecord.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;md=MarkdownIt();C=lambda p:{c.content for t in md.parse(P.Path(p).read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};H=lambda p:{toks[i+1].content.strip() for toks in [md.parse(P.Path(p).read_text(encoding='utf-8'))] for i,t in enumerate(toks) if t.type=='heading_open' and i+1<len(toks)};ra=C('references/review-areas.md');cl=C('references/canonical-layout.md');fc=H('references/finding-class.md');print({'max_nesting','zero_test_mentions','whole-repo coverage'}.issubset(ra),{'catch-all'}.issubset(cl),{'Open-class sweeps'}.issubset(fc))"` prints `True True True` at the round's result commit; the planning base prints `False False False`.
- [ ] **Its share of the window.** reading: `python3 -c "import pathlib as P,subprocess as S;B='4408a0d078cbc46b8884e65e07e74345df5c5567';fs=('references/review-areas.md',);print([len(P.Path(f).read_bytes())-len(S.run(['git','show',B+':'+f],capture_output=True,check=True).stdout) for f in fs])"` prints one integer of at most 150 at the round's result commit; the planning base prints `[0]`.
- [ ] **Structure kept.** reading: `python3 -c "import re,pathlib as P;t=P.Path('references/review-areas.md').read_text(encoding='utf-8');print([int(x) for x in re.findall(r'(?m)^### (\d+)\. ',t)]==list(range(1,25)),t.count('## Canonical cluster split'))"` prints `True 1` at the round's result commit, as at the planning base.
- [ ] **Off the mandatory path.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests.test_skill_behaviour import invocation_files as F;f={Path(p).resolve() for p in ('references/canonical-layout.md','references/finding-class.md','references/execution-cost-controls.md')};print(sorted(p.name for p in set(F('redo-code-review'))&f))"` prints `[]` at the round's result commit, as at the planning base.
- [ ] **Context figures re-recorded by the close.** judgment: no writer runs `python3 tools/context_budget_rerecord.py apply`; a writer's failure of tests.test_skill_behaviour, tests.test_context_budget_rerecord or tests.test_version_consistency that names only recorded context figures is expected before `close-round --final`'s `context` step.
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`), tests.test_finding_guard (`FindingGuardTests.test_no_line_a_reader_is_shown_is_quoted`, `FindingGuardTests.test_both_parsers_read_every_tracked_document_identically`, `FindingGuardTests.test_no_quoted_range_overlaps_or_runs_past_the_document`, `FindingGuardTests.test_every_tracked_artifact_agrees_with_the_rendered_document`), tests.test_gate_reader_scope_contract (`ContractTextTests.test_the_rule_has_exactly_one_home`) and tests.test_review_cycle_change_brief_contract (`ReviewCycleChangeBriefContractTests.test_the_source_report_template_has_exactly_one_non_docs_owner`) pass in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- Area 16 names both signals and the indivisibility justification; removing either signal reddens IMPL-5's contract reading of this file.
- `references/canonical-layout.md`'s catch-all threshold equals `tools/layout_census.py`'s `CATCH_ALL_TRIGGER_FILES`, ten.
- `## Open-class sweeps` keeps `Class: singular` admissible.
- Not testable, and why: how a reviewer applies a bullet is an agent's judgment, read only through the text IMPL-5's contract tests check.

#### Test scenarios
- **Unit:** removing the `whole-repo coverage` span reddens OP-04's first key; growing `references/review-areas.md` past +150 B reddens the window-share reading.
- **Integration:** with IMPL-5's edit, `redo-code-review`'s live mandatory path stays between 192,601 B and 194,545 B and the final close's `context` step re-records it.

#### Dependencies
- Blocked by: IMPL-2, IMPL-3
- Blocks: IMPL-5

### IMPL-5: `extended-code-review` and `redo-code-review` run `tools/review_facts.py` once in preparation and hand each cluster its sections, `redo-code-review` keeps its zero-prior-audit isolation, contract tests read the wiring and IMPL-4's rules, and the round's window, budgets and caps hold

**Source:** `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-05`
**Severity/Priority:** medium
**Workstream:** I — review checklist rules and wiring
**Wave:** 3
**Reasoning tier:** standard
**Gate reader:** `tests/test_lightweight_contract.py`
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,976 tests across 191 modules, 0 failed, `tools/plumbrule-env python3 tools/concurrent_test_run.py`, measured at `4408a0d078cbc46b8884e65e07e74345df5c5567` (the planning base) on this host by the coordinator; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines, retained only to size the run. modules: tests.test_lightweight_contract 18.2 s, tests.test_skill_behaviour 12.3 s, tests.test_skill_payload_budget 0.4 s

#### Context

Neither full review runs a facts packet (E-06). Both already pipe `git ls-files` into `layout_census.py` during preparation, and the packet's `layout` section is that census over the same tracked list. `redo-code-review/SKILL.md` is on its own mandatory path, the `review` maximum, so its growth takes what IMPL-4 left of the window (base item 4). This card ends the round: its readings measure every card's Python and the integrated context window.

#### Reading at guide time

`docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-05` — Read how: `python3 -c "import pathlib as P,subprocess as S,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;md=MarkdownIt();W=lambda p:{w for t in md.parse(P.Path(p).read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline' for w in c.content.split('/') for w in w.split()};b=S.run([sys.executable,'tools/skill_payload_budget.py'],capture_output=True,text=True);print({'review_facts.py'}.issubset(W('extended-code-review/SKILL.md')),{'review_facts.py'}.issubset(W('redo-code-review/SKILL.md')),b.returncode==0)"` — from the toolkit root

Value at emission: `False False True` at `390fa961`; target: `True True True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It prints whether `extended-code-review/SKILL.md` and `redo-code-review/SKILL.md` each hold an inline code span with `review_facts.py` as one of its words once split on `/` and on whitespace, and whether `tools/skill_payload_budget.py` exits 0. Re-run at the planning base it prints the value at emission.

#### What to do

1. In `extended-code-review/SKILL.md` (the convention-fit preparation) and `redo-code-review/SKILL.md` (Step 2), run `python3 <resolved-toolkit>/tools/review_facts.py --root .` once during mechanical preparation, alongside `tools/review_route_plan.py`, as one inline code span. Area 2 records the packet's `layout` section, so the facts run replaces the bare `layout_census.py` pipe rather than running beside it, and each cluster brief carries its own sections — `layout`, `file_sizes`, `naming_smells`, `readability_outliers`, `layer_imports`, `conditional_and_scripts`, `module_test_map` — as mechanical evidence that never replaces the checklist. In `redo-code-review`, say the packet reads the current tree only, never a prior audit, consistent with Step 1's isolation, and add no mandatory citation of any reference. Keep `redo-code-review/SKILL.md`'s growth inside what IMPL-4 left (a draft replacing the pipe sentence measured +69 B).
2. Add `ReviewFactsWiringContractTests` to `tests/test_lightweight_contract.py`, declared `@gate_scope(WHOLE_TREE_SCOPE)`, reading code spans and headings with the module's `_code_spans_and_headings` as `CodeReviewRootCauseContractTests` does: both skills name `review_facts.py` in a code span; the sections `redo-code-review` names equal the keys `tools/review_facts.py` prints for an empty synthetic repository (derived from the tool, never a written list); `references/review-areas.md` carries the spans `max_nesting`, `zero_test_mentions` and `whole-repo coverage`, `references/canonical-layout.md` the span `catch-all`, and `references/finding-class.md` the heading `Open-class sweeps`; and each requirement reddens its own reading when removed, as `test_each_requirement_reddens_its_own_reading_when_removed` does. Compare exact values; add no census that pins English prose.

Reuse: `grep -n "layout_census.py\|review_route_plan.py\|### Step 1\|### Step 2" redo-code-review/SKILL.md extended-code-review/SKILL.md` → the preparation sentences; `grep -n "class CodeReviewRootCauseContractTests\|def _code_spans_and_headings\|def test_each_requirement_reddens_its_own_reading_when_removed" tests/test_lightweight_contract.py` → the reading pattern; CLAUDE.md's family one-liner → the live window.

#### Scope
- Files: `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none
- `OP-05`'s `Area` names the two skills and `tests/test_lightweight_contract.py`. The context figures this card moves are re-recorded by the final close's `context` step.
- Whole-tree readers this change reaches, run by name: tests.test_lightweight_contract, tests.test_skill_behaviour, tests.test_skill_payload_budget, tests.test_artifact_roots, tests.test_falsifiable_card_contract, tests.test_durable_projection, tests.test_lifecycle_gate_dispatch, tests.test_context_budget_rerecord, tests.test_version_consistency.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import pathlib as P,subprocess as S,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;md=MarkdownIt();W=lambda p:{w for t in md.parse(P.Path(p).read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline' for w in c.content.split('/') for w in w.split()};b=S.run([sys.executable,'tools/skill_payload_budget.py'],capture_output=True,text=True);print({'review_facts.py'}.issubset(W('extended-code-review/SKILL.md')),{'review_facts.py'}.issubset(W('redo-code-review/SKILL.md')),b.returncode==0)"` prints `True True True` at the round's result commit; the planning base prints `False False True`.
- [ ] **New tests.** reading: `python3 -m unittest tests.test_lightweight_contract.ReviewFactsWiringContractTests 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=1)`.
- [ ] **Isolation and off-path citations kept.** reading: `python3 -m unittest tests.test_lightweight_contract.CodeReviewRootCauseContractTests 2>&1 | tail -1` prints `OK` at the round's result commit, as at the planning base.
- [ ] **The review window.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes as B,load_fixture as L,headroom_rule_floor as R;b=L('context-budget.json');x=b['headroom_rule_fraction'];F=L('families.json')['families'];c=b['families']['review']['ceiling_bytes'];m=max((B(s),s) for s in F['review']['skills']);print(m[1],192601<=m[0]<=194545,R(m[0],x)<=c,(c-m[0])/c<x,c)"` prints `redo-code-review True True True 214000` at the round's result commit, as at the planning base.
- [ ] **Budgets and caps.** reading: `python3 -c "import subprocess as S,sys;sys.path.insert(0,'.');from pathlib import Path;from tools import skill_payload_budget as b;r=S.run([sys.executable,'tools/skill_payload_budget.py'],capture_output=True,text=True);n=b.measure_orchestration_code(Path('.'));print(r.returncode,sum(1 for l in (r.stdout+r.stderr).splitlines() if l.startswith('headroom:')),n<=4324000,b.ORCHESTRATION_CODE_CAP_BYTES,b.TARGET_BYTES)"` prints `0 0 True 4324000 48000` at the round's result commit, as at the planning base.
- [ ] **The round's code inside its budget.** reading: `python3 -c "import pathlib as P,subprocess as S;B='4408a0d078cbc46b8884e65e07e74345df5c5567';fs=('tools/review_evidence.py','tools/layout_census.py','tools/report_preflight.py','references/finding_guard.py','tools/attempt_identity.py','tools/wave_driver.py','tools/gate_depth.py','tools/workflow_codex.py');n=P.Path('tools/review_facts.py');print([len(P.Path(f).read_bytes())-len(S.run(['git','show',B+':'+f],capture_output=True,check=True).stdout) for f in fs],len(n.read_bytes()) if n.is_file() else 0)"` prints eight integers each within its file's ceiling in `## Code budget` and then an integer of at most 12000 at the round's result commit; the planning base prints `[0, 0, 0, 0, 0, 0, 0, 0] 0`.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='4408a0d078cbc46b8884e65e07e74345df5c5567';fs=['tests/test_lightweight_contract.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `135 0` at the round's result commit, as at the planning base.
- [ ] **Context figures re-recorded by the close.** judgment: no writer runs `python3 tools/context_budget_rerecord.py apply`; after `close-round --final`'s `context` step, `python3 tools/context_budget_rerecord.py check` prints `context budget: check OK; 0 files changed` with every ceiling unchanged.
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`), tests.test_finding_guard (`FindingGuardTests.test_no_line_a_reader_is_shown_is_quoted`, `FindingGuardTests.test_both_parsers_read_every_tracked_document_identically`, `FindingGuardTests.test_no_quoted_range_overlaps_or_runs_past_the_document`, `FindingGuardTests.test_every_tracked_artifact_agrees_with_the_rendered_document`), tests.test_gate_reader_scope_contract (`ContractTextTests.test_the_rule_has_exactly_one_home`) and tests.test_review_cycle_change_brief_contract (`ReviewCycleChangeBriefContractTests.test_the_source_report_template_has_exactly_one_non_docs_owner`) pass in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner, with `python3 tools/skill_payload_budget.py` exiting 0 and printing no `headroom:` line.

#### Edge cases
- Deleting the facts span from either skill reddens that skill's key of OP-05's reading and the new contract test.
- A section named in `redo-code-review` that the tool does not print reddens the derived-keys test.
- `references/canonical-layout.md` and `references/finding-class.md` stay off `redo-code-review`'s mandatory path.
- Not testable, and why: whether a coordinator hands each cluster the right sections is an agent's act, read only through the skill text the contract tests check.

#### Test scenarios
- **Unit:** removing `zero_test_mentions` from `references/review-areas.md` reddens the contract test's checklist case by that name.
- **Integration:** the window reading over the integrated tree keeps `redo-code-review` the `review` maximum inside 192,601–194,545 B.

#### Dependencies
- Blocked by: IMPL-3, IMPL-4
- Blocks: nothing

### IMPL-6: `tools/report_preflight.py` hosts the proxy readers the falsifiability tests re-export, and both `draft_errors` for a new source report and `finding_guard.py check` refuse an undeclared proxy reading prospectively

**Source:** `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-06`
**Severity/Priority:** high
**Workstream:** D — prospective proxy enforcement
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_falsifiable_card_contract.py`, `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,976 tests across 191 modules, 0 failed, `tools/plumbrule-env python3 tools/concurrent_test_run.py`, measured at `4408a0d078cbc46b8884e65e07e74345df5c5567` (the planning base) on this host by the coordinator; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines, retained only to size the run. modules: tests.test_report_preflight 48.5 s, tests.test_finding_guard 42.1 s, tests.test_finding_guard_2 38.6 s, tests.test_falsifiable_card_contract 7.2 s

#### Context

`consumer_core_plan` narrows a consumer's staged lifecycle gates to `GateId.LOSSLESS`, and the only proxy reader lives in `tests/test_falsifiable_card_contract.py`, so a consumer source report with an undeclared `grep` reading passes its commit and locks the cycle hours later at closing `/outcome-review` (`R7`, the fourth sighting, E-08). Base item 9 counts 61 committed source reports with such rows, so the rule must skip history: `draft_errors` already scopes its prospective rules by `_guard()._committed_history(root, artifact_path)` (strict without a root), and `finding_guard.py` scopes `_effect_cell_count_errors` and `_repair_invocation_errors` by `_active_at_head`.

#### Reading at guide time

`docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-06` — Read how: `python3 -c "import pathlib as P,subprocess as S,sys,tempfile as T;sys.path.insert(0,'.');from tools import report_preflight as RP;N=chr(10);B=chr(124);Q=chr(96);has_fn=callable(getattr(RP,'proxy_reading_defects',None));bad=N.join(['# Operator findings','','## Findings','',B+' ID '+B+' Severity '+B+' Area '+B+' Finding '+B,B+'---'+B+'---'+B+'---'+B+'---'+B,B+' OP-01 '+B+' high '+B+' app '+B+' Gap '+B,'','## Expected effects','',B+' Finding '+B+' Observable '+B+' Read how '+B+' Value at emission '+B,B+'---'+B+'---'+B+'---'+B+'---'+B,B+' '+Q+'docs/audits/op.md#OP-01'+Q+' '+B+' x '+B+' '+Q+'grep -rn foo src'+Q+' '+B+' 1; target: 0 '+B,'','## Handoff','- Source: operator','- Scope: '+Q+'OP-01'+Q,'- State: '+Q+'reviewed'+Q,'- Evidence: '+Q+'abc'+Q,'- Next: '+Q+'/impl-guide docs/audits/op.md'+Q,'']);errs=RP.draft_errors(bad,artifact_path='docs/audits/op.md',role='source');pref_catches=any(any(w=='proxy' for w in e.split()) for e in errs);td=T.TemporaryDirectory();d=P.Path(td.name);S.run(['git','init','-q'],cwd=d,check=True);S.run(['git','config','user.email','t@e.com'],cwd=d,check=True);S.run(['git','config','user.name','T'],cwd=d,check=True);(d/'README.md').write_text('hi'+N,encoding='utf-8');S.run(['git','add','README.md'],cwd=d,check=True);S.run(['git','commit','-q','-m','init'],cwd=d,check=True);(d/'docs/audits').mkdir(parents=True);(d/'docs/audits/op.md').write_text(bad,encoding='utf-8');fg=S.run([sys.executable,'references/finding_guard.py','check','--root',str(d),'--base','HEAD'],capture_output=True,text=True);fg_catches=fg.returncode!=0 and any(w=='proxy' for w in (fg.stdout+' '+fg.stderr).split());td.cleanup();print(has_fn,pref_catches,fg_catches)"` — from the toolkit root

Value at emission: `False False False` at `390fa961`; target: `True True True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It prints whether `tools/report_preflight.py` exports a callable `proxy_reading_defects`, whether `draft_errors` (role `source`, no root, so strict) returns an error carrying the whitespace-delimited word `proxy` for a new report whose only reading is `grep -rn foo src`, and whether `references/finding_guard.py check` in a fresh repository holding that report untracked exits non-zero with the word `proxy` in its output. Re-run at the planning base it prints the value at emission.

#### What to do

1. Move `proxy_reading_reasons`, `proxy_declaration_defect` and `proxy_reading_defects` into `tools/report_preflight.py` with what they call — `PROXY_COMMAND_HEADS`, `PROXY_SUBSTRING_METHODS`, `PROXY_ORDINAL_METHODS`, `PROXY_DECLARATION`, `_dash_c_payload`, `expected_effect_rows`, `read_how_command` with `READ_HOW_COMMAND_HEADS` and `INLINE_CODE_SPAN`, and `fenced_line_indices` with `FENCE_OPENER` — unchanged in behaviour, and re-export every moved name from `tests/test_falsifiable_card_contract.py` through one import, so its tests, its `mock.patch(f"{__name__}.proxy_reading_defects", …)` sites and its other users keep their names. No copy stays behind.
2. In `draft_errors`, when `role == "source"` and `artifact.findings`, add `proxy_reading_defects(text)` unless the report is committed history (`root is not None and _guard()._committed_history(root, artifact_path) is True`, the idiom the function already uses: a Git error string is an error, never history, and no root is strict).
3. In `references/finding_guard.py`, add `_proxy_reading_errors(root, changed, current, prefix)` beside `_effect_cell_count_errors` and call it from `guard_changes` as that one is called: for each changed, active artifact with expected-effect rows, read its text, and when `proxy_reading_defects` refuses, skip it if `_active_at_head(root, prefix, path)` is true, report an error string as an error, and otherwise report each defect with the path. Reach `proxy_reading_defects` through one import inside that function — none at module level, because `tools/report_preflight.py` loads this guard through `tools/lifecycle_paths.py` — after making the toolkit root (`Path(__file__).resolve().parents[1]`) importable, because `python3 references/finding_guard.py check` runs with `references/` alone on `sys.path`; import only when a candidate exists.
4. Add `ProspectiveProxyReadingTests` to `tests/test_report_preflight.py` and `ProspectiveProxyReadingGuardTests` to `tests/test_finding_guard.py`, each `@gate_scope(WHOLE_TREE_SCOPE)` (synthetic fixtures): an undeclared `grep` row in a new source report is refused with the word `proxy`; a declared `proxy: …; negative control: … → …` row and an exact structural reading are admitted; the same text at a committed path is admitted (a `root` for `draft_errors`, a commit for the guard); a completed Handoff-less stub is read as new; a non-source role is untouched by the draft rule. Drive the guard in-process with `run_guard_in_process` so `references/finding_guard.py` stays at or above 91 %, and once as a real subprocess with the repository root filtered out of `PYTHONPATH`, proving the script-mode import.

Reuse: `grep -n "^def _effect_cell_count_errors\|^def _repair_invocation_errors\|^def _active_at_head\|^def guard_changes" references/finding_guard.py` → the prospective pattern and its call site; `grep -n "^def draft_errors\|_committed_history" tools/report_preflight.py` → the draft idiom; `grep -n "^PROXY_\|^def proxy_\|^def _dash_c_payload\|^def expected_effect_rows\|^def read_how_command\|^def fenced_line_indices\|^FENCE_OPENER\|^READ_HOW_COMMAND_HEADS\|^INLINE_CODE_SPAN" tests/test_falsifiable_card_contract.py` → what moves; `grep -n "def run_guard_in_process\|def run_guard" tests/test_finding_guard.py` → both harnesses.

#### Scope
- Files: `tools/report_preflight.py`, `references/finding_guard.py`, `tests/test_falsifiable_card_contract.py`, `tests/test_report_preflight.py`, `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`
- New files: none
- Dependencies: none
- `OP-06`'s `Area` names the first five; `tests/test_finding_guard_2.py` is the `_2` shard of `tests/test_finding_guard.py`, owned with it, and changes only if a moved name it uses needs re-pointing. `consumer_core_plan` in `tools/lifecycle_gate_dispatch.py` stays as it is.
- Whole-tree readers this change reaches, run by name: tests.test_report_preflight, tests.test_finding_guard, tests.test_finding_guard_2, tests.test_falsifiable_card_contract, tests.test_report_content_contract, tests.test_report_content_contract_2, tests.test_report_content_contract_3, tests.test_lifecycle_gate_dispatch, tests.test_refusal_route_census, tests.test_dependency_contract, tests.test_artifact_layout.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import pathlib as P,subprocess as S,sys,tempfile as T;sys.path.insert(0,'.');from tools import report_preflight as RP;N=chr(10);B=chr(124);Q=chr(96);has_fn=callable(getattr(RP,'proxy_reading_defects',None));bad=N.join(['# Operator findings','','## Findings','',B+' ID '+B+' Severity '+B+' Area '+B+' Finding '+B,B+'---'+B+'---'+B+'---'+B+'---'+B,B+' OP-01 '+B+' high '+B+' app '+B+' Gap '+B,'','## Expected effects','',B+' Finding '+B+' Observable '+B+' Read how '+B+' Value at emission '+B,B+'---'+B+'---'+B+'---'+B+'---'+B,B+' '+Q+'docs/audits/op.md#OP-01'+Q+' '+B+' x '+B+' '+Q+'grep -rn foo src'+Q+' '+B+' 1; target: 0 '+B,'','## Handoff','- Source: operator','- Scope: '+Q+'OP-01'+Q,'- State: '+Q+'reviewed'+Q,'- Evidence: '+Q+'abc'+Q,'- Next: '+Q+'/impl-guide docs/audits/op.md'+Q,'']);errs=RP.draft_errors(bad,artifact_path='docs/audits/op.md',role='source');pref_catches=any(any(w=='proxy' for w in e.split()) for e in errs);td=T.TemporaryDirectory();d=P.Path(td.name);S.run(['git','init','-q'],cwd=d,check=True);S.run(['git','config','user.email','t@e.com'],cwd=d,check=True);S.run(['git','config','user.name','T'],cwd=d,check=True);(d/'README.md').write_text('hi'+N,encoding='utf-8');S.run(['git','add','README.md'],cwd=d,check=True);S.run(['git','commit','-q','-m','init'],cwd=d,check=True);(d/'docs/audits').mkdir(parents=True);(d/'docs/audits/op.md').write_text(bad,encoding='utf-8');fg=S.run([sys.executable,'references/finding_guard.py','check','--root',str(d),'--base','HEAD'],capture_output=True,text=True);fg_catches=fg.returncode!=0 and any(w=='proxy' for w in (fg.stdout+' '+fg.stderr).split());td.cleanup();print(has_fn,pref_catches,fg_catches)"` prints `True True True` at the round's result commit; the planning base prints `False False False`.
- [ ] **Moved, not copied.** reading: `python3 -c "import ast,sys;sys.path.insert(0,'.');from tests import test_falsifiable_card_contract as F;from tools import report_preflight as R;n=('proxy_reading_reasons','proxy_declaration_defect','proxy_reading_defects');t=ast.parse(open('tests/test_falsifiable_card_contract.py',encoding='utf-8').read());d={x.name for x in t.body if isinstance(x,ast.FunctionDef)};print(sorted(set(n)&d),all(getattr(F,k) is getattr(R,k,None) for k in n))"` prints `[] True` at the round's result commit; the planning base prints `['proxy_declaration_defect', 'proxy_reading_defects', 'proxy_reading_reasons'] False`.
- [ ] **History exempt.** reading: `python3 -c "import sys,pathlib as P;sys.path.insert(0,'.');from tools import report_preflight as RP;p='docs/audits/operator-findings-20260908-1112-round-21-package.md';t=P.Path(p).read_text(encoding='utf-8');w=lambda es:any(x=='proxy' for e in es for x in e.split());print(w(RP.draft_errors(t,artifact_path=p,role='source')),w(RP.draft_errors(t,artifact_path=p,role='source',root=P.Path('.'))))"` prints `True False` at the round's result commit; the planning base prints `False False`.
- [ ] **New draft tests.** reading: `python3 -m unittest tests.test_report_preflight.ProspectiveProxyReadingTests 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=1)`.
- [ ] **New guard tests.** reading: `python3 -m unittest tests.test_finding_guard.ProspectiveProxyReadingGuardTests 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=1)`.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='4408a0d078cbc46b8884e65e07e74345df5c5567';fs=['tests/test_falsifiable_card_contract.py','tests/test_report_preflight.py','tests/test_finding_guard.py','tests/test_finding_guard_2.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `718 0` at the round's result commit, as at the planning base.
- [ ] **Lane census unchanged.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests import artifact_layout as A;print(A.unplaced_modules(Path('.')))"` prints `[]` at the round's result commit, as at the planning base.
- [ ] **Inside its budget.** reading: `python3 -c "import pathlib as P,subprocess as S;B='4408a0d078cbc46b8884e65e07e74345df5c5567';fs=('tools/report_preflight.py','references/finding_guard.py');print([len(P.Path(f).read_bytes())-len(S.run(['git','show',B+':'+f],capture_output=True,check=True).stdout) for f in fs])"` prints two integers, the first at most 10500 and the second at most 2000, at the round's result commit; the planning base prints `[0, 0]`.
- [ ] **The guard over this repository.** reading: `python3 references/finding_guard.py check --root . --base HEAD` exits 0 at the round's result commit, as at the planning base: the 61 committed reports of base item 9 stay admitted.
- [ ] **Coverage.** judgment: the run of record's `references/finding_guard.py` floor (91 %) and `tools/*` floor (83 %) hold.
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`) passes in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- An outcome report's `Value now` table is no emission: `expected_effect_rows` skips it, so the rule never reaches it.
- A source report with expected-effect rows and no finding rows is not read by the draft rule.
- A Handoff-less stub committed earlier and completed now is read as new, because `_active_at_head` reads it inactive.
- A Git that never answers yields an error naming the path, never an admission.
- A guard run whose changed set holds no candidate imports nothing from `tools/`.

#### Test scenarios
- **Unit:** scoping the guard's skip by presence at HEAD instead of `_active_at_head` reddens the completed-stub case; dropping the root insertion reddens the subprocess case with `ModuleNotFoundError`.
- **Integration:** OP-06's synthetic consumer repository refuses the undeclared `grep` report at `check` with `proxy` in its output and admits it once the row declares its proxy and negative control.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-7: `attempt_identity.dispatch_holders` scopes a holder to the reserving cycle's ledger record (`R5`), and `close-round --with-run` reroutes a sibling's retain refusal to `close-round` with repeated `--workflow-dir` (`R6`)

**Source:** `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-07`
**Severity/Priority:** high
**Workstream:** E — cycle-scoped holders and the sibling retain route
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,976 tests across 191 modules, 0 failed, `tools/plumbrule-env python3 tools/concurrent_test_run.py`, measured at `4408a0d078cbc46b8884e65e07e74345df5c5567` (the planning base) on this host by the coordinator; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines, retained only to size the run. modules: tests.test_attempt_identity 0.8 s, tests.test_wave_driver_2 309.0 s, tests.test_refusal_route_census 6.1 s

#### Context

`_unspent_reservation` collects every `calls.json` under the records root and asks `dispatch_holders` which runs carry the request's dispatch label; labels like `attempt1-wave1` repeat across cycles, so about twenty earlier cycles' runs refused a new cycle with `INNER_REDISPATCH: dispatch already reserved` (`R5`, E-09). Every call's `execution_budget` already stores the reserving `record`, and `reserved_at` returns that record (choice 7). Separately, `close_round`'s retain step retains each `--with-run` sibling from the close's own `--workflow-dir` list, and a refusal there surfaces the standalone `retain` route, a dead end mid-close (`R6`).

#### Reading at guide time

`docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-07` — Read how: `python3 -c "import inspect,pathlib as P,sys;sys.path.insert(0,'.');from tools import attempt_identity as AI;sig=inspect.signature(AI.dispatch_holders).parameters;has_rec=sig.get('record') is not None;disp='attempt1-wave1';old_rec='docs/cycle-state/old-ledger.md';cur_rec='docs/cycle-state/cur-ledger.md';p_old=P.Path('old/calls.json');p_cur=P.Path('cur/calls.json');runs=[(p_old,[{'execution_budget':{'dispatch':disp,'record':old_rec}}]),(p_cur,[{'execution_budget':{'dispatch':disp,'record':cur_rec}}])];scoped=False;legacy=list(AI.dispatch_holders(runs,disp))==[p_old,p_cur];N=chr(10);exec(N.join(['if has_rec:',' scoped=list(AI.dispatch_holders(runs,disp,record=cur_rec))==[p_cur]']));print(has_rec,scoped,legacy)"` — from the toolkit root

Value at emission: `False False True` at `390fa961`; target: `True True True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It prints whether `tools/attempt_identity.py`'s `dispatch_holders` takes a `record` parameter, whether with `record` it returns only the run whose call carries the current cycle's record for a dispatch label both runs carry, and whether without it it still returns both runs in order. Re-run at the planning base it prints the value at emission.

#### What to do

1. In `tools/attempt_identity.py`, give `dispatch_holders` the keyword-only `record: object = None`. With `record` `None` the behaviour is byte-for-byte today's (`AttemptOwnerRoutingTests` stays unchanged and green). With a record, a run holds the dispatch only when one of its calls carries `execution_budget.dispatch == dispatch` with an `execution_budget.record` equal to `record`, missing or malformed (fail-closed); unreadable or malformed calls still hold every dispatch, and the function stays lazy.
2. In `tools/wave_driver.py::_unspent_reservation`, pass the `record` that `inner_redispatch.reserved_at` returned as `record=record`, so another cycle's runs never hold this cycle's dispatch while a second prepare of the same cycle's dispatch still refuses.
3. In `tools/wave_driver.py::close_round`'s retain step, when a sibling's `retain_workflow_records` raises `WaveDriverError`, raise one with its exact detail (split from its tail with `tools/refusal_route.py`'s `untail`) and a tail naming `close-round` for this wave and run with repeated `--workflow-dir <main Workflow directory> --workflow-dir <sibling Workflow directory>` and the sibling's `--with-run`, built with `_driver` and `next_step`. The main run's own retain refusal and the standalone `retain` command keep their exact text (base item 6), and the new raise spells no `python3 tools/…` recipe.
4. Add `CycleScopedDispatchHolderTests` to `tests/test_attempt_identity.py` over plain data, with no Git fixture (base item 6): another cycle's record does not hold the dispatch, the same record does, a missing or malformed record holds it, and `record=None` keeps legacy order. In `tests/test_wave_driver_2.py` add `CycleScopedReservationTests` (an older cycle's run under the records root does not refuse a new cycle's prepare; a same-cycle second prepare still refuses `INNER_REDISPATCH`) and `SiblingRetainRouteTests` (a sibling whose transcripts live in another Workflow directory makes `close-round --with-run` fail with the retain detail and a `Next:` naming `close-round` with both `--workflow-dir` values; the main run's refusal keeps its own route).

Reuse: `grep -n "^def dispatch_holders" tools/attempt_identity.py` → the holder; `grep -n "^def _unspent_reservation\|retain_workflow_records(records_root / sibling\|sibling_kept = {" tools/wave_driver.py` → both call sites; `grep -n "^def untail\|^def next_step" tools/refusal_route.py` → the tail helpers; `grep -n "class AttemptOwnerRoutingTests\|def test_close_round_retains_each_sibling_run_from_its_workflow_dir" tests/test_wave_driver_2.py` → the kept behaviour and the sibling fixture.

#### Scope
- Files: `tools/attempt_identity.py`, `tools/wave_driver.py`, `tests/test_attempt_identity.py`, `tests/test_wave_driver_2.py`, `tests/test_refusal_route_census.py`
- New files: none
- Dependencies: none
- `OP-07`'s `Area` names all five. `tests/test_refusal_route_census.py` is owned so its census stays green and changes only if a classification is truly owed; `tests/refusal_routes_wave_driver.py` needs none (base item 6).
- Whole-tree readers this change reaches, run by name: tests.test_attempt_identity, tests.test_wave_driver, tests.test_wave_driver_2, tests.test_wave_driver_routes, tests.test_refusal_route_census, tests.test_inner_redispatch, tests.test_with_run_chain_e2e, tests.test_with_run_chain_e2e_2, tests.test_attempt_identity_chain_e2e, tests.test_lifecycle_path_census, tests.test_delivery_flow_e2e.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import inspect,pathlib as P,sys;sys.path.insert(0,'.');from tools import attempt_identity as AI;sig=inspect.signature(AI.dispatch_holders).parameters;has_rec=sig.get('record') is not None;disp='attempt1-wave1';old_rec='docs/cycle-state/old-ledger.md';cur_rec='docs/cycle-state/cur-ledger.md';p_old=P.Path('old/calls.json');p_cur=P.Path('cur/calls.json');runs=[(p_old,[{'execution_budget':{'dispatch':disp,'record':old_rec}}]),(p_cur,[{'execution_budget':{'dispatch':disp,'record':cur_rec}}])];scoped=False;legacy=list(AI.dispatch_holders(runs,disp))==[p_old,p_cur];N=chr(10);exec(N.join(['if has_rec:',' scoped=list(AI.dispatch_holders(runs,disp,record=cur_rec))==[p_cur]']));print(has_rec,scoped,legacy)"` prints `True True True` at the round's result commit; the planning base prints `False False True`.
- [ ] **New holder tests.** reading: `python3 -m unittest tests.test_attempt_identity.CycleScopedDispatchHolderTests 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=1)`.
- [ ] **New driver tests.** reading: `python3 -m unittest tests.test_wave_driver_2.SiblingRetainRouteTests tests.test_wave_driver_2.CycleScopedReservationTests 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=2)`.
- [ ] **Legacy holder and routes kept.** reading: `python3 -m unittest tests.test_wave_driver_2.AttemptOwnerRoutingTests tests.test_refusal_route_census 2>&1 | tail -1` prints `OK` at the round's result commit, as at the planning base.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='4408a0d078cbc46b8884e65e07e74345df5c5567';fs=['tests/test_attempt_identity.py','tests/test_wave_driver_2.py','tests/test_refusal_route_census.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `226 0` at the round's result commit, as at the planning base.
- [ ] **Lane census unchanged.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests import artifact_layout as A;print(A.unplaced_modules(Path('.')))"` prints `[]` at the round's result commit, as at the planning base.
- [ ] **Inside its budget.** reading: `python3 -c "import pathlib as P,subprocess as S;B='4408a0d078cbc46b8884e65e07e74345df5c5567';fs=('tools/attempt_identity.py','tools/wave_driver.py');print([len(P.Path(f).read_bytes())-len(S.run(['git','show',B+':'+f],capture_output=True,check=True).stdout) for f in fs])"` prints two integers, the first at most 800 and the second at most 1500, at the round's result commit; the planning base prints `[0, 0]`.
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`) passes in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes, the pinned `WAVE_DRIVER_RETAIN` messages unchanged; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A call whose `execution_budget` is not a mapping holds every dispatch, with or without a record.
- A run with one call under another cycle's record and one with no record holds the dispatch: fail-closed wins.
- With a record and no call carrying the dispatch, the run holds nothing.
- A close with no `--with-run` sibling keeps today's retain refusal text.

#### Test scenarios
- **Unit:** dropping the record comparison reddens the cross-cycle case and OP-07's second key; treating a missing record as free reddens the fail-closed case.
- **Integration:** a records root holding an older cycle's `attempt1-wave1` run and a new cycle's reservation prepares wave 1 without `INNER_REDISPATCH`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-8: `gate_depth.test_reach` restricts `new` to `tests/artifact_layout.py`'s `LANE` when it is declared, keeping the subtraction fallback for a layout that declares no `LANE`

**Source:** `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-08`
**Severity/Priority:** high
**Workstream:** C — `LANE`-bound reach
**Wave:** 1
**Reasoning tier:** economy
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,976 tests across 191 modules, 0 failed, `tools/plumbrule-env python3 tools/concurrent_test_run.py`, measured at `4408a0d078cbc46b8884e65e07e74345df5c5567` (the planning base) on this host by the coordinator; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines, retained only to size the run. modules: tests.test_gate_depth 9.1 s, tests.test_artifact_layout 19.6 s, tests.test_reach_census 4.6 s

#### Context

`test_reach` builds `new` as `default` minus `NOT_IN_LANE` and `tests.test_artifact_layout`, so a non-final `close-round` runs non-lane modules under `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new`, thirteen of which fail at any base (B-6, E-10); for wave 1's own diff it selects 70 modules, 60 outside `LANE` (base item 7). The module reads `tests/artifact_layout.py` as syntax and never imports it.

#### Reading at guide time

`docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-08` — Read how: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from tools import gate_depth as GD;from tests import artifact_layout as AL;nw=set(GD.test_reach(P.Path('.'),('tools/wave_driver.py',))['new']);lane={'tests.'+s for s in AL.LANE};print({'tests.test_wave_driver'}.issubset(nw),not {'tests.test_review_cycle_phase_contract'}.issubset(nw),nw.issubset(lane))"` — from the toolkit root

Value at emission: `True False False` at `390fa961`; target: `True True True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It prints whether `tools/gate_depth.py`'s `test_reach` on `tools/wave_driver.py` keeps `tests.test_wave_driver` in `new`, leaves the non-lane `tests.test_review_cycle_phase_contract` out of it, and keeps `new` a subset of `tests.artifact_layout.LANE`. Re-run at the planning base it prints the value at emission.

#### What to do

1. In `tools/gate_depth.py::test_reach`, read `LANE` in the same AST walk that reads `NOT_IN_LANE` — an `Assign` or `AnnAssign` whose value is a set literal, or a `frozenset(...)` or `set(...)` call over one set, list or tuple literal of string constants — and, when it is declared, return `new` as `sorted((set(default) & lane_modules) - excluded)` with `lane_modules` the `tests.`-prefixed stems; when no `LANE` is read (no file, unparsable source, or a layout declaring only `NOT_IN_LANE`), keep `sorted(set(default) - excluded)`. Update the docstring to say so.
2. Add `LaneIntersectionReachTests` to `tests/test_gate_depth.py`: on `ROOT`, `test_reach(ROOT, ('tools/wave_driver.py',))['new']` is a subset of `LANE`, keeps `tests.test_wave_driver` and leaves out `tests.test_review_cycle_phase_contract`; synthetic layouts declaring `LANE = frozenset({...})`, a plain set literal and an annotated assignment each restrict `new`; one declaring only `NOT_IN_LANE` keeps the fallback, as `test_new_layout_reads_not_in_lane_as_syntax_and_excludes_the_selector` (unchanged) already asserts; a layout that raises at import is still read as syntax.

Reuse: `grep -n "^def test_reach\|NOT_IN_LANE\|excluded" tools/gate_depth.py` → the walk to extend; `grep -n "^LANE\|^NOT_IN_LANE" tests/artifact_layout.py` → the declarations; `grep -n "class TestReachTests" tests/test_gate_depth.py` → the fixtures to build on.

#### Scope
- Files: `tools/gate_depth.py`, `tests/test_gate_depth.py`
- New files: none
- Dependencies: none
- `OP-08`'s `Area` names both files. `tests/artifact_layout.py` is read, never changed: `LANE` stays `G-421-Q3`'s eleven modules.
- Whole-tree readers this change reaches, run by name: tests.test_gate_depth, tests.test_artifact_layout, tests.test_reach_census, tests.test_wave_driver, tests.test_wave_driver_2, tests.test_concurrent_test_run, tests.test_lifecycle_gate_dispatch.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from tools import gate_depth as GD;from tests import artifact_layout as AL;nw=set(GD.test_reach(P.Path('.'),('tools/wave_driver.py',))['new']);lane={'tests.'+s for s in AL.LANE};print({'tests.test_wave_driver'}.issubset(nw),not {'tests.test_review_cycle_phase_contract'}.issubset(nw),nw.issubset(lane))"` prints `True True True` at the round's result commit; the planning base prints `True False False`.
- [ ] **New tests.** reading: `python3 -m unittest tests.test_gate_depth.LaneIntersectionReachTests 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=1)`.
- [ ] **Fallback kept.** reading: `python3 -m unittest tests.test_gate_depth.TestReachTests 2>&1 | tail -1` prints `OK` at the round's result commit, as at the planning base.
- [ ] **Wave 1's own diff.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tools import gate_depth as G;from tests import artifact_layout as A;p=('tools/review_evidence.py','tools/layout_census.py','tools/report_preflight.py','references/finding_guard.py','tools/attempt_identity.py','tools/wave_driver.py','tools/gate_depth.py','tools/workflow_codex.py');r=G.test_reach(Path('.'),p);n=set(r['new']);print(n<={'tests.'+s for s in A.LANE},n==set(r['default'])&{'tests.'+s for s in A.LANE}-{'tests.test_artifact_layout'})"` prints `True True` at the round's result commit; the planning base prints `False False`.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='4408a0d078cbc46b8884e65e07e74345df5c5567';fs=['tests/test_gate_depth.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `23 0` at the round's result commit, as at the planning base.
- [ ] **Lane census unchanged.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests import artifact_layout as A;print(A.unplaced_modules(Path('.')))"` prints `[]` at the round's result commit, as at the planning base.
- [ ] **Inside its budget.** reading: `python3 -c "import pathlib as P,subprocess as S;B='4408a0d078cbc46b8884e65e07e74345df5c5567';fs=('tools/gate_depth.py',);print([len(P.Path(f).read_bytes())-len(S.run(['git','show',B+':'+f],capture_output=True,check=True).stdout) for f in fs])"` prints one integer of at most 1500 at the round's result commit; the planning base prints `[0]`.
- [ ] **The source's acceptance modules.** judgment: tests.test_artifact_layout and tests.test_reach_census pass in the round's integrated whole-tree run.
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`) passes in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A declared empty `LANE` restricts `new` to nothing.
- A `LANE` call over a name rather than a literal is not read, and the fallback applies.
- `default` is identical with or without `LANE`.
- `tests.test_artifact_layout` stays out of `new` in both branches.

#### Test scenarios
- **Unit:** reverting to subtraction reddens the `ROOT` subset assertion and OP-08's third key; reading `LANE` only from a bare set reddens the `frozenset` layout.
- **Integration:** over wave 1's eight Python paths, `new` equals `default` intersected with `LANE`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-9: `run_wave` renders every native writer with the evidence it captured at render, and `collect` refuses a non-object JSON spec with `ValueError`

**Source:** `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-09`
**Severity/Priority:** high
**Workstream:** F — native writer evidence and the spec guard
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,976 tests across 191 modules, 0 failed, `tools/plumbrule-env python3 tools/concurrent_test_run.py`, measured at `4408a0d078cbc46b8884e65e07e74345df5c5567` (the planning base) on this host by the coordinator; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines, retained only to size the run. modules: tests.test_workflow_codex 147.6 s, tests.test_direct_runner_e2e 82.8 s

#### Context

`run_wave` captures Claude model evidence when it renders and refreshes the delegated stages, but copies `launch["agents"]`' native writer entries verbatim, so a mixed wave rendered after an executor outlived the evidence window throws `CLAUDE_MODEL_EVIDENCE_STALE` at launch (E-11); base item 2 measured OP-09's native writer rendering the prepare-time expiry. `collect` calls `spec.get(...)` on whatever `json.loads` returns.

#### Reading at guide time

`docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-09` — Read how: `python3 -c "import json,pathlib as P,sys;sys.path.insert(0,'.');from tests import test_workflow_codex as TW;from tools import workflow_codex as WC;c=TW.DirectRunnerTests('test_run_wave_help_exits_zero_in_script_mode');c.setUp();N=chr(10);k_li='launch_input';k_ls='launch_script';k_rd='run_dir';k_ag='agents';k_st='stages';k_mo='model';k_ef='effort';k_me='model_evidence';k_ex='expires';k_fa='fetchedAt';k_sa='staleAt';m1='const PIPELINES = ';m2=';'+N+'const ';exec(N.join(['try:',' p=c.direct();li=P.Path(p[k_li]);data=json.loads(li.read_text())',' cat=json.loads(c.claude_catalogue.read_text());new_sa=cat[k_sa]+3600000',' c.claude_catalogue.write_text(json.dumps({**cat,k_fa:cat[k_fa]+1000,k_sa:new_sa}))',' st0=data[k_ag][0][k_st][0]',' nat=dict(label=k_ag,model=st0[k_mo],effort=st0[k_ef],prompt=k_ag,model_evidence=st0[k_me],cards=[])',' data[k_ag].insert(0,nat);li.write_text(json.dumps(data))',' code,res=c.run_wave(p);js=P.Path(res[k_ls]).read_text()',' _,_,rest=js.partition(m1);raw,_,_=rest.partition(m2);pip=json.loads(raw)',' refreshed=code==0 and pip[0][0][k_ex]==new_sa',' bad=P.Path(p[k_rd])/(k_ag+WC.SPEC_SUFFIX);bad.write_text(json.dumps([]))',' bad_ve=False',' try:','  WC.collect(bad)',' except ValueError:','  bad_ve=True',' except AttributeError:','  bad_ve=False',' print(refreshed,bad_ve)','finally:',' c.doCleanups()']));"` — from the toolkit root

Value at emission: `False False` at `390fa961`; target: `True True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It prints whether `tools/workflow_codex.py`'s `run_wave`, over a direct run whose launch input gains a native writer carrying prepare-time evidence and whose Claude catalogue is then refreshed one hour later, exits 0 and renders that writer first with the fresh catalogue's `staleAt` as its `expires`, and whether `collect` raises `ValueError` on a spec file holding a JSON list. It constructs `tests/test_workflow_codex.py`'s `DirectRunnerTests` by its `test_run_wave_help_exits_zero_in_script_mode` method and calls its `direct`, `run_wave` and `claude_catalogue`. Re-run at the planning base it prints the value at emission.

#### What to do

1. In `tools/workflow_codex.py::run_wave`, before `render_workflow`, validate each native writer entry (one without `workflow_executor`) with `claude_models.require_pair(agent["model"], agent["effort"], evidence)` against the freshly captured `evidence`, and render a copy whose `model_evidence` is that evidence; the launch input on disk stays as `prepare` wrote it. A pair the fresh evidence does not admit refuses with `require_pair`'s own error before any script is written, and the guard stays in place.
2. In `collect`, refuse a spec that does not decode or is not a mapping (`isinstance(spec, Mapping)`) with `ValueError("DELEGATED_EXECUTOR_INPUT: unknown executor input")`, the message the next check already raises.
3. Add `MixedWaveEvidenceTests` to `tests/test_workflow_codex.py` on `DirectRunnerTests`' fixture: a launch input carrying a native writer with evidence older than the catalogue renders that writer with the fresher `expires`; a native writer whose model the fresh catalogue does not admit refuses; a JSON list, a JSON string and undecodable bytes each make `collect` raise `ValueError`. Keep `DirectRunnerTests.test_run_wave_help_exits_zero_in_script_mode`, `direct`, `run_wave` and `claude_catalogue` as they are, because OP-09's reading constructs that test case and calls them, and spell no lifecycle path in the new tests (base item 6).

Reuse: `grep -n "^def run_wave\|^def collect\|^def render_workflow\|claude_models.capture\|require_pair" tools/workflow_codex.py` → the render and the read; `grep -n "class DirectRunnerTests\|def direct\|def run_wave\|claude_catalogue" tests/test_workflow_codex.py` → the fixture.

#### Scope
- Files: `tools/workflow_codex.py`, `tests/test_workflow_codex.py`
- New files: none
- Dependencies: none
- `OP-09`'s `Area` names both files. `tools/claude_models.py` and the Claude table of `references/runtime-execution.md` stay untouched (B-11); direct-runner stage roles and legacy three-stage receipts are out of scope.
- Whole-tree readers this change reaches, run by name: tests.test_workflow_codex, tests.test_direct_runner_e2e, tests.test_workflow_codex_reports, tests.test_delegated_pipeline_integrity, tests.test_wave_driver, tests.test_delivery_flow_e2e, tests.test_lifecycle_path_census.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import json,pathlib as P,sys;sys.path.insert(0,'.');from tests import test_workflow_codex as TW;from tools import workflow_codex as WC;c=TW.DirectRunnerTests('test_run_wave_help_exits_zero_in_script_mode');c.setUp();N=chr(10);k_li='launch_input';k_ls='launch_script';k_rd='run_dir';k_ag='agents';k_st='stages';k_mo='model';k_ef='effort';k_me='model_evidence';k_ex='expires';k_fa='fetchedAt';k_sa='staleAt';m1='const PIPELINES = ';m2=';'+N+'const ';exec(N.join(['try:',' p=c.direct();li=P.Path(p[k_li]);data=json.loads(li.read_text())',' cat=json.loads(c.claude_catalogue.read_text());new_sa=cat[k_sa]+3600000',' c.claude_catalogue.write_text(json.dumps({**cat,k_fa:cat[k_fa]+1000,k_sa:new_sa}))',' st0=data[k_ag][0][k_st][0]',' nat=dict(label=k_ag,model=st0[k_mo],effort=st0[k_ef],prompt=k_ag,model_evidence=st0[k_me],cards=[])',' data[k_ag].insert(0,nat);li.write_text(json.dumps(data))',' code,res=c.run_wave(p);js=P.Path(res[k_ls]).read_text()',' _,_,rest=js.partition(m1);raw,_,_=rest.partition(m2);pip=json.loads(raw)',' refreshed=code==0 and pip[0][0][k_ex]==new_sa',' bad=P.Path(p[k_rd])/(k_ag+WC.SPEC_SUFFIX);bad.write_text(json.dumps([]))',' bad_ve=False',' try:','  WC.collect(bad)',' except ValueError:','  bad_ve=True',' except AttributeError:','  bad_ve=False',' print(refreshed,bad_ve)','finally:',' c.doCleanups()']));"` prints `True True` at the round's result commit; the planning base prints `False False`.
- [ ] **New tests.** reading: `python3 -m unittest tests.test_workflow_codex.MixedWaveEvidenceTests 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=1)`.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='4408a0d078cbc46b8884e65e07e74345df5c5567';fs=['tests/test_workflow_codex.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `99 0` at the round's result commit, as at the planning base.
- [ ] **Lane census unchanged.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests import artifact_layout as A;print(A.unplaced_modules(Path('.')))"` prints `[]` at the round's result commit, as at the planning base.
- [ ] **Inside its budget.** reading: `python3 -c "import pathlib as P,subprocess as S;B='4408a0d078cbc46b8884e65e07e74345df5c5567';fs=('tools/workflow_codex.py',);print([len(P.Path(f).read_bytes())-len(S.run(['git','show',B+':'+f],capture_output=True,check=True).stdout) for f in fs])"` prints one integer of at most 1000 at the round's result commit; the planning base prints `[0]`.
- [ ] **The source's acceptance modules.** judgment: tests.test_workflow_codex and tests.test_direct_runner_e2e pass in the round's integrated whole-tree run.
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`) passes in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A run with no native writer renders exactly as at the base.
- The delegated stages' refreshed evidence is unchanged by this card.
- `collect` on a spec with a relay file keeps its historical path.
- The launch input's bytes on disk are unchanged by a `run_wave` render.

#### Test scenarios
- **Unit:** dropping the refresh reddens the fresher-`expires` assertion and OP-09's first key; removing the mapping check reddens the list case with `AttributeError`.
- **Integration:** a mixed wave through `run_wave` exits 0 and its rendered `PIPELINES` lead with the native writer at the catalogue's `staleAt`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-10: `references/execution-cost-controls.md`'s `## Pre-close sequence` shows the facts JSON, the identity-only `package-preflight` before `ledger-init` and the full one after, `--collection` on a multi-wave final close and `--outcome-accounting` and `--target-subset` after an EFF, and a `## Planner pre-flight checks` section names the guide readers and bars swallowed reading errors

**Source:** `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-10`
**Severity/Priority:** medium
**Workstream:** H — coordinator and planner recipe
**Wave:** 2
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,976 tests across 191 modules, 0 failed, `tools/plumbrule-env python3 tools/concurrent_test_run.py`, measured at `4408a0d078cbc46b8884e65e07e74345df5c5567` (the planning base) on this host by the coordinator; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines, retained only to size the run. modules: tests.test_skill_behaviour 12.3 s, tests.test_runtime_execution_contract 9.5 s, tests.test_round_close 96.9 s, tests.test_inner_redispatch 50.6 s

#### Context

B-6's coordinator read another checkout 181 times and met 47 argument-shape refusals, and its planner spent 54 minutes reverse-engineering `tests/test_runtime_execution_contract.py` (E-12). The section's own step 1 is a refusal today (base item 8). The file is on no mandatory path (base item 4), so the synchronization OP-10 (3) makes conditional does not trigger for it; the review-family figures IMPL-4 and IMPL-5 move are the final close's to re-record (choice 4).

#### Reading at guide time

`docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-10` — Read how: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;md=MarkdownIt();p='references/execution-cost-controls.md';toks=md.parse(P.Path(p).read_text(encoding='utf-8'));C={c.content for t in toks if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};W={w for s in C for w in s.split()};H={toks[i+1].content.strip() for i,t in enumerate(toks) if t.type=='heading_open' and i+1<len(toks)};print({'--collection','--outcome-accounting','--target-subset'}.issubset(W),{'Planner pre-flight checks'}.issubset(H))"` — from the toolkit root

Value at emission: `False False` at `390fa961`; target: `True True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It prints whether `references/execution-cost-controls.md` holds inline code spans whose whitespace-split words include `--collection`, `--outcome-accounting` and `--target-subset`, and whether it has a heading exactly `Planner pre-flight checks`. Re-run at the planning base it prints the value at emission.

#### What to do

1. In `## Pre-close sequence`: (a) before step 1, show the minimal facts JSON that `--facts` names — `pointers`, `terminal_context`, `target_cards`, `target_findings`, `attempted_cards` and the keys `_package_facts` and `_package_bootstrap` read — derived from `tools/round_close.py` and the facts fixtures of `tests/test_round_close.py`; (b) make step 1 the identity-only `round_close.py package-preflight --facts <facts.json>` with no `--root`, say it is the source's "`--before-ledger`" check and that no such flag exists, keep `ledger-init` as step 2, and add the full check `round_close.py package-preflight --root <target-repository> --facts <facts.json> --ledger <ledger> --stages <stages>` after it; (c) show a multi-wave final close carrying each earlier wave's collection with repeated `--collection <earlier wave's collect.json>`; (d) after an emitted EFF, show `round_close.py observe` with `--outcome-accounting <accounting.json>` and `--target-subset <ref>`, and `resume` with `--outcome-accounting`. Every command a fenced block shows is one its parser accepts as written.
2. Add `## Planner pre-flight checks`: name `newest_guide_subjects`, `reading_at_guide_time_scope_defects`, `required_removal_paths`, `card_required_modification_path_defects` and `guide_card_plan_assignments` of `tests/test_runtime_execution_contract.py`, each as an inline code span holding the bare name and nothing else (the helper reading below matches whole spans), with one command a planner runs over a draft guide before staging it; and say that a source `Read how` command never swallows `TypeError` or `ValueError` with a bare `except Exception:`, because a swallowed error prints the value at emission whatever the tree holds.
3. Keep every sentence a test pins byte-intact: tests.test_round_close's `ledger-init` stop sentence, tests.test_inner_redispatch's `#### Hunt dispatch` labels, the clauses tests.test_runtime_execution_contract reads and tests.test_writer_checks' `Writer test scope` section.
4. Run CLAUDE.md's family one-liner on `references/execution-cost-controls.md` at this card's commit. It prints `[]` at the base, so `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` and `CLAUDE.md` stay byte-unchanged in this card's commits; only a family printed there would make OP-10 (3)'s synchronization due, inside every ceiling.

Reuse: `grep -n "^## Pre-close sequence\|^## \|package-preflight\|ledger-init" references/execution-cost-controls.md` → the section; `grep -n "^def _package_facts\|^def _package_bootstrap\|add_parser(\"observe\")\|--target-subset\|--outcome-accounting" tools/round_close.py` → the facts and flags; `grep -n "\"--collection\"" tools/wave_driver.py` → the close option; `grep -n "^def newest_guide_subjects\|^def reading_at_guide_time_scope_defects\|^def required_removal_paths\|^def card_required_modification_path_defects\|^def guide_card_plan_assignments" tests/test_runtime_execution_contract.py` → the helpers.

#### Scope
- Files: `references/execution-cost-controls.md`, `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py`, `CLAUDE.md`
- New files: none
- Dependencies: none
- `OP-10`'s `Area` names all four; the last three are owned for OP-10 (3)'s conditional synchronization only and stay byte-unchanged in this card's commits (step 4). `CLAUDE.md`'s `- Version:` line is never touched (B-11).
- Whole-tree readers this change reaches, run by name: tests.test_round_close, tests.test_inner_redispatch, tests.test_runtime_execution_contract, tests.test_writer_checks, tests.test_skill_behaviour, tests.test_version_consistency.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;md=MarkdownIt();p='references/execution-cost-controls.md';toks=md.parse(P.Path(p).read_text(encoding='utf-8'));C={c.content for t in toks if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};W={w for s in C for w in s.split()};H={toks[i+1].content.strip() for i,t in enumerate(toks) if t.type=='heading_open' and i+1<len(toks)};print({'--collection','--outcome-accounting','--target-subset'}.issubset(W),{'Planner pre-flight checks'}.issubset(H))"` prints `True True` at the round's result commit; the planning base prints `False False`.
- [ ] **Every shown command parses.** reading: `python3 -c "import re,subprocess as S,sys,pathlib as P;t=P.Path('references/execution-cost-controls.md').read_text(encoding='utf-8');s=t.split('## Pre-close sequence',1)[1].split(chr(10)+'## ',1)[0];c=re.findall(r'(?m)^python3 <resolved-toolkit>/(tools/[a-z_]+[.]py) ([a-z][a-z-]*)(.*)',s);h={(f,u):S.run([sys.executable,f,u,'--help'],capture_output=True,text=True).stdout for f,u,_ in c};pp=[set(re.findall(r'--[a-z-]+',r)) for f,u,r in c if u=='package-preflight'];print(sorted({f+' '+u+' '+x for f,u,r in c for x in re.findall(r'--[a-z-]+',r) if x not in h[(f,u)]}),{'--facts'} in pp and {'--root','--facts','--ledger','--stages'} in pp and all(x in ({'--facts'},{'--root','--facts','--ledger','--stages'}) for x in pp))"` prints `[] True` at the round's result commit; the planning base prints `[] False`.
- [ ] **The planner helpers named and real.** reading: `python3 -c "import ast,re,pathlib as P;t=P.Path('references/execution-cost-controls.md').read_text(encoding='utf-8');h=t.split('## Planner pre-flight checks',1);s=h[1].split(chr(10)+'## ',1)[0] if len(h)==2 else '';n={x for x in re.findall(r'[a-z_]+',' '.join(re.findall(chr(96)+'([a-z_]+)'+chr(96),s))) if '_' in x};d={f.name for f in ast.parse(P.Path('tests/test_runtime_execution_contract.py').read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef)};w={'newest_guide_subjects','reading_at_guide_time_scope_defects','required_removal_paths','card_required_modification_path_defects','guide_card_plan_assignments'};print(len(h)==2,sorted(w-n),sorted(w-d))"` prints `True [] []` at the round's result commit; the planning base prints `False ['card_required_modification_path_defects', 'guide_card_plan_assignments', 'newest_guide_subjects', 'reading_at_guide_time_scope_defects', 'required_removal_paths'] []`.
- [ ] **On no mandatory path.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_files,invocation_bytes,load_fixture;t=__import__('pathlib').Path(sys.argv[1]).resolve();f=load_fixture('families.json')['families'];b=load_fixture('context-budget.json')['families'];c=sorted((b[n]['ceiling_bytes']-max(invocation_bytes(s) for s in p['skills'] if t in invocation_files(s)),n) for n,p in f.items() if any(t in invocation_files(s) for s in p['skills']));print(c[0] if c else [])" references/execution-cost-controls.md` prints `[]` at the round's result commit, as at the planning base.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='4408a0d078cbc46b8884e65e07e74345df5c5567';fs=['tests/test_skill_behaviour.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `296 0` at the round's result commit, as at the planning base.
- [ ] **Synchronization files untouched by this card.** judgment: this card's commits change none of `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` and `CLAUDE.md`.
- [ ] **Pinned sentences kept.** judgment: tests.test_round_close, tests.test_inner_redispatch, tests.test_runtime_execution_contract and tests.test_writer_checks pass in the round's integrated whole-tree run.
- [ ] **Payload unmoved.** judgment: this card adds no `SKILL.md` or Python byte, so `python3 tools/skill_payload_budget.py` (IMPL-5's "Budgets and caps" reading) is unmoved by it.
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`), tests.test_finding_guard (`FindingGuardTests.test_no_line_a_reader_is_shown_is_quoted`, `FindingGuardTests.test_both_parsers_read_every_tracked_document_identically`, `FindingGuardTests.test_no_quoted_range_overlaps_or_runs_past_the_document`, `FindingGuardTests.test_every_tracked_artifact_agrees_with_the_rendered_document`), tests.test_gate_reader_scope_contract (`ContractTextTests.test_the_rule_has_exactly_one_home`) and tests.test_review_cycle_change_brief_contract (`ReviewCycleChangeBriefContractTests.test_the_source_report_template_has_exactly_one_non_docs_owner`) pass in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- Step 1 copied verbatim before any ledger exists prints `package-identity-preflight-v1` instead of a refusal.
- The full check placed before `ledger-init` would fail on the missing ledger, and the text says so.
- A single-wave final close carries no `--collection`.
- A reading that swallows its own `TypeError` is named in the planner section as a defect of the finding.

#### Test scenarios
- **Unit:** deleting `--target-subset` from the observe command reddens OP-10's first key; putting `--root` back on step 1 reddens the parse reading's second key.
- **Integration:** the identity-only command, run on `tests/test_round_close.py`'s facts fixture, prints `package-identity-preflight-v1`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| A stateless mechanical facts packet a code review runs once in preparation | IMPL-3 | `tools/review_facts.py` | IMPL-5 (both full reviews), IMPL-4's checklist bullets |
| A test-hosted reader moved into a tool and re-exported, reached lazily by the guard | IMPL-6 | `tools/report_preflight.py`, `references/finding_guard.py` | draft preflight, `finding_guard.py check`, tests.test_falsifiable_card_contract |
| A dispatch holder scoped to its reserving ledger record | IMPL-7 | `tools/attempt_identity.py` (`dispatch_holders(..., record=)`) | `_unspent_reservation` |
| A reach `new` half bound to the declared `LANE` | IMPL-8 | `tools/gate_depth.py` (`test_reach`) | every non-final close's `reach-new`, writer test scopes |

IMPL-3 creates the facts packet in wave 2, before IMPL-4 cites its sections and IMPL-5 wires it in wave 3; IMPL-6, IMPL-7 and IMPL-8 create and use their patterns inside one card each.

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round, and a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range. Each agent runs its cards at one tier; tier is an agent property and adds no wave boundary.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: cross-stack source suffixes** — IMPL-1 — files: `tools/review_evidence.py`, `tests/test_review_evidence.py` — complexity: S — reasoning: economy
- **Agent 2 — Workstream B: lifecycle-free census and catch-all trigger** — IMPL-2 — files: `tools/layout_census.py`, `tests/test_layout_census.py` — complexity: S — reasoning: economy
- **Agent 3 — Workstream C: LANE-bound reach** — IMPL-8 — files: `tools/gate_depth.py`, `tests/test_gate_depth.py` — complexity: S — reasoning: economy
- **Agent 4 — Workstream D: prospective proxy enforcement** — IMPL-6 — files: `tools/report_preflight.py`, `references/finding_guard.py`, `tests/test_falsifiable_card_contract.py`, `tests/test_report_preflight.py`, `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py` — complexity: M — reasoning: standard
- **Agent 5 — Workstream E: cycle-scoped holders and the sibling retain route** — IMPL-7 — files: `tools/attempt_identity.py`, `tools/wave_driver.py`, `tests/test_attempt_identity.py`, `tests/test_wave_driver_2.py`, `tests/test_refusal_route_census.py` — complexity: M — reasoning: standard
- **Agent 6 — Workstream F: native writer evidence and the spec guard** — IMPL-9 — files: `tools/workflow_codex.py`, `tests/test_workflow_codex.py` — complexity: S — reasoning: standard

### Guide execution wave 2 (parallel; after wave 1)
- Relation forced by: dependency — IMPL-3's `layout` section calls IMPL-2's `layout_census.census` with its lifecycle-document exclusion and `catch-all` trigger, and its source classification reads the `SOURCE_SUFFIXES` IMPL-1 extends
- **Agent 7 — Workstream G: review facts packet** — IMPL-3 — files: `tools/review_facts.py`, `tests/test_review_facts.py`, `review-cycle/SKILL.md`, `tests/test_lifecycle_path_census.py` — complexity: L — reasoning: standard
- **Agent 8 — Workstream H: coordinator and planner recipe** — IMPL-10 — files: `references/execution-cost-controls.md`, `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py`, `CLAUDE.md` — complexity: S — reasoning: standard

### Guide execution wave 3 (after wave 2)
- Relation forced by: dependency — IMPL-5 wires IMPL-3's tool and its contract tests read IMPL-4's rules, and IMPL-4's bullets cite IMPL-3's sections and IMPL-2's trigger; records a measurement over another card's bytes — IMPL-5's budget and cap readings measure the Python waves 1 and 2 grow, and its window reading measures the `references/review-areas.md` bytes IMPL-4 grows, so IMPL-5 ends IMPL-4's sequence in one agent, and `close-round --final`'s `context` step, the only re-record of the review figures both move, follows this wave
- **Agent 9 — Workstream I: review checklist rules and wiring** — IMPL-4, IMPL-5 — files: `references/review-areas.md`, `references/canonical-layout.md`, `references/finding-class.md`, `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, `tests/test_lightweight_contract.py` — complexity: M — reasoning: standard

**Wave relations, derived pair by pair.** File ownership: each wave's file sets are disjoint, `tests/test_finding_guard_2.py` sits with its base module in Agent 4, `tests/test_wave_driver_2.py` is Agent 5's alone in wave 1, and no path is owned in two waves. Dependencies, declared on both sides: IMPL-3 is blocked by IMPL-1 and IMPL-2; IMPL-4 by IMPL-2 and IMPL-3; IMPL-5 by IMPL-3 and IMPL-4; IMPL-6, IMPL-7, IMPL-8, IMPL-9 and IMPL-10 by nothing. Relation 1 (a measurement over a sibling's bytes): IMPL-5's code, cap and payload readings measure every card's Python and its window reading measures IMPL-4's reference, so IMPL-5 runs last, after IMPL-4 in the same agent; every other card's budget reading measures its own files; IMPL-10 measures nothing another card writes. Relation 2 (extending a sibling's artifact): no card creates a lifecycle artifact, and IMPL-5 only invokes the tool IMPL-3 creates. Relation 3 (a value recorded elsewhere), derived by running each reader (base items 4 and 6): the `review` figures move for IMPL-4 and IMPL-5 only and are re-recorded once by the final close, so both run in the final wave; the step table and `NOT_LIFECYCLE` move for IMPL-3 only, which owns both; the lane census, the refusal-route tables and the pinned `WAVE_DRIVER_RETAIN` and `execution-cost-controls.md` sentences move for no card; the orchestration-code total moves for every Python card and is read once by IMPL-5. Relation 4 (a post-removal subject): no card removes a path. Claims: no two cards' Definitions of Done are mutually unsatisfiable — IMPL-4's +150 B share and IMPL-5's window are one budget measured in order by one writer, and IMPL-8's narrower `new` changes no other card's reading. IMPL-10 has no relation to any card and runs in wave 2 by the operator's packing, beside IMPL-3. Wave 1's close runs the base `test_reach` and wave 2's close the integrated one (base item 7), which is why the operator placed IMPL-8 in wave 1.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 6 | 6 | M | economy, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-b7` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 2 | 2 | L | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-b7` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 2 | M | standard | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills-b7` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

The lane cells are this repository's declaration (`references/gate-depth.md`, `tools/gate_depth.py`): no gate point defaults to a shallower depth, and no recall comparison has admitted a `fast` or `wave` selection, so both read `full`.

**Worker targeted commands.** A worker runs its cards' own readings, each in its own invocation and each test module in its own process, plus the modules its Scope names by name and `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` over its files.

**Not in a worker:** the whole suite; `python3 tools/context_budget_rerecord.py apply` in any form; a change to the orchestration-code cap, `TARGET_BYTES` or any context-budget ceiling; `./install.sh`; any change to `version.txt`, `CHANGELOG.md` or the `CLAUDE.md` `- Version:` line; any other repository, the consumers and Guardian's worktrees included; `rm -rf` on an unguarded shell variable; any push or remote call.

**Environment.** Run every reading from the repository root through `tools/plumbrule-env` (or with `PYTHONPATH` and `VIRTUAL_ENV` unset and `/Users/botmateusz/.claude/skills-runtime/bin` then `/opt/homebrew/bin` first on `PATH`), so `python3` is the skills-runtime interpreter, `shellcheck` resolves, and `node` is the host default.

**Runs and integration.** The coordinator names the records root, run IDs and writer flags at `prepare`; this guide fixes none. Each wave closes through `close-round` before the next wave's `prepare`, so wave 2 prepares on wave 1's integrated code and wave 3 on wave 2's. The final integration owns, in order: integrating wave 3's writer; `close-round --final`'s `context` step, which re-records the `review` figures IMPL-4 and IMPL-5 move; `python3 tools/context_budget_rerecord.py check` and `python3 tools/skill_payload_budget.py` over the integrated tree, with every cap and ceiling unchanged; the round's integrated whole-tree run, once, at the final integration commit, under the host gate lock on a quiet host with the host's default `node`; and `CLAUDE.md`'s published quality block. The protected verifier launches with explicit model and effort after `protected_runtime_record.py --preflight` reads `ready`. At the closing verification-chain head, the owner of the source report re-runs the ten readings, and Business-verify reads the Goal doc's BC-1 to BC-13.

## Handoff
- Source: `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md`
- Scope: `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-01`, `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-02`, `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-03`, `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-04`, `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-05`, `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-06`, `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-07`, `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-08`, `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-09`, `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-10`
- State: `planned`
- Evidence: `uncommitted`; planned at `4408a0d078cbc46b8884e65e07e74345df5c5567`, where every planning reading ran
- Next: `/start-impl docs/impl-guides/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes-impl-guide-20261209-1620.md`
