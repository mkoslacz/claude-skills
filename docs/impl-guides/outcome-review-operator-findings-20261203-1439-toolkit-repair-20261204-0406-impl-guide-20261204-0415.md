# Implementation guide — the toolkit-repair route, round 4: the four `OP-07` sites that still reproduce — the model refusal names the resolved toolkit, signing refuses a contract its own reader would refuse, the final close refreshes Claude models only on a Claude round, and the reader-visible line keeps code-span text (EFF replan of EFF-01)

**Toolkit version:** 16.12.67
**Source:** `docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md`
**Generated:** 2026-12-04 05:30 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261203-1447.md`
**Acceptance sweep:** none

## Subject history and triage

This is the EFF replacement guide of the Review Cycle `docs/impl-guides/review-cycle-direct-change-20261203-1447.md`, for delivery round 4 of bound 20, in the same Goal package. Its one source is the closing outcome `docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md` (`**Mode:** closing`, closing report `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261204-0205-verify-report-20261204-0405.md`). It measured `OP-01` to `OP-06` of `docs/audits/operator-findings-20261203-1439-toolkit-repair.md` achieved and emitted one finding, which all four cards source:
- `docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md#EFF-01` (⚠️ med., class A against `OP-07`, card `IMPL-19` of the first guide). `OP-07`'s reading prints four of its six measured defect sites at `318c9e5c`: `tools/claude_models.py`, `tools/implementation_authorship.py`, `tools/wave_driver.py` and `references/finding_guard.py`. Its target is 0. IMPL-1 to IMPL-4 each remove one of the four lines, in that order.

The four sites are the open rows `CR-01` to `CR-04` of the pragmatic review `docs/audits/pragmatic-review-report-v164.md`, the first intake `IMPL-19` delivered. `D-01` of `docs/cycle-state/review-cycle-direct-change-20261203-1447-decisions-20261204-0058.md` queued that review's rows outside this cycle. This guide names them in prose only and cites none of them as a ref. An EFF replan's cards may source only the queued EFF refs (`accept_effect_guide` in `references/review-cycle-phase-contract.py`: "effect replan card sources may name only the first queued EFF refs"). A ref to one of those rows also made `resume` count the review as the cycle's own report in the last planning round. Each card fixes its site at its root and sweeps its class as that review states it. The review's class sweep is the card's lead L1.

The invocation was `/impl-guide docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md low --goal`. The outcome report's own Handoff `Next` is the same command without `low` and without `--goal`. `low` is the package's severity floor, which this guide copies anyway. With `--goal` and a Goal package that already exists, Step 7 validates and reuses the Goal doc and its embedded condition. For an EFF re-plan it re-extracts no business criterion and writes no Goal doc (`## Goal package`).

At the guide base `a7371e341bce3fae5d5c2851e835351b39120d28`, public `python3 tools/round_close.py resume --root . --guide docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261204-0205.md --verification docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261204-0205-verify-report-20261204-0405.md --ledger docs/cycle-state/review-cycle-direct-change-20261203-1447-ledger-20261203-1556.md --outcome docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md --outcome-accounting <the coordinator's outcome-accounting.json>` exits 0 (`plan/runs/resume-base.out`). The accounting file is the coordinator's `triv/outcome-accounting.json`, SHA-256 `845a3ca6412d268744e874fb74a0a009582424d14b775c9dcc507bac50704528`. The command prints:
- `phase` `effect plan` and `next_action` `plan the remaining emitted effects; success is not established`;
- `next_attempt` 4, `spent_rounds` 3, `round_bound` 20, `budget_state` `available`, `stop_reason` null and `cycle_complete` false;
- `dirty`, `repair_selection`, `open_target_ivs`, `open_historical_ivs`, `open_below_floor_ivs` and `outcome_pending` empty;
- `effect_pending` exactly one batch: branch origin `docs/audits/operator-findings-20261203-1439-toolkit-repair.md`, source report the outcome above, refs `EFF-01`;
- `open_set_cardinality` 68.

The same command without `--outcome` refuses: `O(3) cardinality/digest does not bind the reconstructed canonical set; the open set changed since O(3)` (`plan/runs/resume-base-plain.err`).

`python3 references/finding_guard.py open --root .` at the guide base reads `open findings: 68 / 1971` (`plan/runs/open-base.txt`). Of this lineage it lists `EFF-01`, `unplanned`, `no guide`. The floor is `low`, so `EFF-01` clears the severity filter. It also lists the seven rows of the v164 review, `unplanned` and outside the cycle. Each open ref's own finding row was matched case-insensitively against `claude_models`, `target-relative`, `python3 tools/`, `resolved-toolkit`, `contract_identity`, `_identity_contract`, `REPORT_CONTRACT_IDENTITY`, `readings`, `refresh`, `antigravity`, ` agy`, `_reader_visible`, `HTML comment`, `code span`, `strikethrough`, `CLAUDE_MODEL_EVIDENCE_REQUIRED` and `CLAUDE_CATALOGUE_EXPIRING` (`plan/open_keyword_match.py`, `plan/runs/open-keyword-match.out`). Besides `EFF-01`, three kinds of row match:
- v164's `CR-01` to `CR-04`, the same four sites. They are the recurrences Step 1 item 10 would add as Sources, which the EFF replan's admission refuses (above);
- the learning-ingest operator findings' `OP-13`, on `target-relative` and `resolved-toolkit`. It names the staged-gate recipes skills and references print, the Markdown carriers `tests/test_lifecycle_gate_dispatch.py` sweeps, which is another subject;
- the delegation-readiness outcome's `EFF-05`, on `readings`. It concerns two reading defects of 2026-10-19, also another subject.

Triage of `EFF-01`, Step 1 item 6:
- Its work has not landed: the reading, re-run at the guide base, prints its value at emission (`## Planning base and evidence`). No `landed` row is proposed, and no rejection, since its four defects are measured and repairable.
- One card carries a decision. IMPL-4's `**Decision needed:**` puts the conflict between `EFF-01`'s fourth site and the Goal doc's BC-8 to the operator. No operator is in this planning conversation, so no row is written. The coordinator answers before wave 1 is prepared (`## Open at planning`).

Attempted cycles on each subject, Step 1 item 7. An attempted cycle wrote a card for the subject, executed it, recorded an outcome, and the subject still did not close; convergence clears the count. The lines come from `git log -S` over each site's own text, the first guide's card list and the source's evidence rows E-14, E-19 and E-23.

| Subject | Earlier cycle that named or touched it | What it changed | Card ref and recorded outcome | Attempted |
|---|---|---|---|---|
| Site 2: the model refusal's printed recipe (`tools/claude_models.py`) | 2026-10-09, `60353364`, and 2026-10-14, `8b19149c` | created `capture`'s `CLAUDE_MODEL_EVIDENCE_REQUIRED` recipe (`refresh`, IMPL-11) and `require_launch_margin`'s (IMPL-12) | not attempted: neither card's subject was the printed path. The 2026-10-09 implementation report left the mismatch as an open item judged outside the card | 0 |
| Site 2 | 2026-11-03, v45's `CR-02` | the wording of `refresh`'s capture-failure message, not the path | converged on its own subject; not this subject | 0 |
| Site 2's class | this cycle's rounds 1 and 2, `ed375a6d`, `6d12ca4a`, `d8c491e4` and `1be2c8d2` | respelled 17 recipes in five other tools and the composer in `tools/wave_driver.py`; `tools/claude_models.py` untouched | not attempted on this site | 0 |
| Site 4: the signing contract identity (`tools/implementation_authorship.py`) | 2026-10-09, `7167b4cb` | created `contract_identity` and `_identity_contract` (IMPL-5 to IMPL-8) | not attempted: IMPL-8's report left it as an open item; G-374 (2026-11-28) recorded the symptom in a decision register, no card | 0 |
| Site 5: the final close's readings refresh (`tools/wave_driver.py`) | 2026-10-23, v7's `CR-04`, `b68d4e33`; 2026-11-29, v137's `CR-01` | added the refresh for the Claude route; isolated the suite from it | each converged on its own subject, before any agy runtime existed | 0 |
| Site 6: masking inside a code span (`references/finding_guard.py`) | 2026-08-04, `0658fd8b`; 2026-08-07, `f93c641d` | created the comment mask and `_reader_visible` | converged on their subjects; code spans were never carded | 0 |
| All four | this cycle, first guide `IMPL-19`, rounds 1 and 2 | the scoped review that filed the four rows, and `/add-to-cycle`'s verdict on it | `partial` in the 2340 report, then `verified` in the 0200 report. That converged and clears the count; `OP-07` closed on conformance, and its effect is this source | 0 |

Every attempted count is 0, so the non-converging gate does not fire. The paperwork gate reads what each prior cycle changed: rounds 1 to 3 of this cycle each changed tool or test files, so no paperwork cycle precedes this round. This round changes tool and test files, so that gate does not fire either.

This guide writes no decision row.

The stamp `0415` is the coordinator's: its planning brief names this basename. The planner's shared clone dates from 04:17 CET; the planner wrote this guide off-tree between 05:20 and 05:45 CET and ran its staged gate, plan admission, `resume` and `repair-preflight` in shared clones.

## Planning base and evidence

- **Base.** The guide base is `a7371e341bce3fae5d5c2851e835351b39120d28` on `claude/delivery-overhead-cuts-20261013`, the commit of the closing outcome. `git diff --name-only 318c9e5c a7371e34` names only the outcome report, so every product and test byte the four sites read is the measured head's. At the base the four source files hash as follows:

  | File | Size | SHA-256 |
  |---|---|---|
  | `tools/claude_models.py` | 23,368 B | `6f34848107912328c7e7226262ad4d4cd5500ef1b7afef49d12c737a50f44c07` |
  | `tools/implementation_authorship.py` | 36,303 B | `f6daec9a5d71cee95dd4da533ee8b1a9daddd74621ace3ba69473c8504f0402b` |
  | `tools/wave_driver.py` | 446,327 B | `e31cad395cd588e5c3d61f51ac09cb31f513db0141db64b89334771c13fedb19` |
  | `references/finding_guard.py` | 283,003 B | `5e94c3bc816dce441c42f024e2e1107e548b9406e7092f0cbabdfb2f489b5f2e` |
- **Trees,** `git clone --shared` clones of this repository under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/treff/`:
  - `pclone`, detached at the guide base. It ran `resume`, the open set, `gate-reuse`, the context packet, every base reading, the reader census, then the staged gate and plan admission over this guide, staged. It is left in place;
  - `pstand`, the guide base plus the uncommitted planning stand-ins `plan/standin.py` (SHA-256 `725d5f861ff9c9e5fac412233c91c29f92078b013fb8ab2ad2da1c2c7736c31c`) writes, one letter per repair: `a` respells the three recipes, `b` makes `contract_identity` call `_identity_contract`, `c` conditions the readings capture and refresh on the round's runtime, `d` masks outside code spans only, `e` removes the agy fixture's fresh catalogue, and `f` adds `EFF-01` to the two `refusal-route` cells' provenance (6 files, +88/−19 lines). They are planning evidence, not deliverables: a writer may read them and need not follow them;
  - `presume`, the guide base plus one planning scratch commit holding this guide's final bytes alone, so that public `resume` and `repair-preflight` could read its admission from committed bytes. That commit is planning evidence, not this guide's commit.
- **How the readings ran.** `plan/` below is this planner's folder in that `treff/` directory. Every command ran through `/bin/sh -c` from the tree's root, sourcing `plan/env.sh`. That puts the skills-runtime venv interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3` (Python 3.14.10) first on `PATH`, unsets `PYTHONPATH`, `VIRTUAL_ENV`, `TMUX` and `TMUX_PANE`, and sets `PYTHONDONTWRITEBYTECODE=1`. It points `PLUMBRULE_HOST_GATE_LOCK` at `treff/private-host-gate.lock` and `TMPDIR` at a scratch directory outside every Git repository. A `TMPDIR` under the primary checkout made `tests.test_delegated_routing` fail 17 of its 26 tests at the base, because its temporary registers resolved into that repository; outside it, all 26 pass. `plan/cells/` holds `EFF-01`'s four Expected-effects cells and v164's seven `Read how` cells, copied byte for byte from the committed reports; the commands are `plan/cells/*.cmd`. `EFF-01`'s command is 1,550 B, SHA-256 `c2db7ea8223ee058a4b65c3819b7ae85693673bbe8f7dcb10ea9771ae3c8197c`.
- **`EFF-01`'s reading,** each run exit 0 with empty stderr:
  - at the guide base it prints its value at emission, the four lines `tools/claude_models.py`, `tools/implementation_authorship.py`, `tools/wave_driver.py`, `references/finding_guard.py`;
  - on `pstand` with `a`, `b`, `c` and `d` it prints nothing, its target;
  - with one stand-in alone it prints the other three: `a` alone drops `tools/claude_models.py`, `b` alone `tools/implementation_authorship.py`, `c` alone `tools/wave_driver.py` and `d` alone `references/finding_guard.py` (`plan/runs/stand-only-*-EFF-01.out`). So each card moves exactly its own key, and no key moves with a sibling's repair.
- **v164's sweeps, each a card's lead L1,** at the guide base and on the full stand-in, each exit 0 with empty stderr:
  - `CR-01`'s prints `tools/claude_models.py:212`, `:213`, `:264`, `tools/wave_driver.py:5111` and `:10457`, then only `tools/wave_driver.py:5111` and `:10459`. The last two are the review's two recorded exceptions; the second moved two lines with stand-in `c`;
  - `CR-02`'s prints `tools/implementation_authorship.py`, then nothing;
  - `CR-03`'s prints `tools/wave_driver.py:7209`, then nothing;
  - `CR-04`'s prints `references/finding_guard.py:230` and `:237`, then nothing.
- **The recipe class at this base.** v164's `CR-01` counted 22 instances at `3bc4f584`: 20 refusal recipes in six tools, plus the two exceptions. Round 2's wave-5 repairs respelled 17 of the 20 as `python3 <resolved-toolkit>/tools/…`, with a `test_every_toolkit_route_names_the_resolved_toolkit` pin in each module: `6d12ca4a` for `tools/inner_redispatch.py`, `tools/report_kit.py` and `tools/report_preflight.py`, `d8c491e4` for `tools/round_evidence.py`, and `1be2c8d2` for `tools/attempt_identity.py`. An AST census over every string constant of `tools/*.py` and `references/*.py` outside docstrings (`plan/recipe_census.py`, SHA-256 `e72e76cd634992df09cf884530d9127f2b03bc4e009c67398356535a2ba97fbf`) finds `python3 tools/<name>.py` in three recipes inside two raises of `tools/claude_models.py`, in the two exceptions of `tools/wave_driver.py`, and in usage docstrings of `tools/git_spawn_census.py`, `tools/probe_runner.py` and `tools/review_route_plan.py`. So the per-file split the brief asked for comes to one file at this base, `tools/claude_models.py`. A wider census, any `tools/<name>.py` without the resolved prefix inside a raise, adds only two descriptive pointers in `tools/launch_preconditions.py`'s rung refusals. Neither prints a `python3` recipe, and v164's sweep does not read them (`## Open at planning`).
- **CR-01's consumer route, at the command line** (`plan/cr01_route.sh`, SHA-256 `d8710a5ac3a2516fd5eb43398a7489a25ba0407432905f91d8434c971c2aea42`). It runs from a consumer root that has no `tools/`, with a stale catalogue under its own `CLAUDE_CONFIG_DIR` and a `claude` stand-in that writes a fresh catalogue. At the base, the printed `python3 tools/claude_models.py refresh` exits 2 (`can't open file`), no `claude` call follows, and capture still refuses. With stand-in `a`, the printed recipe with `<resolved-toolkit>` replaced by the toolkit root exits 0 after one `claude` call, and capture is admitted. The target-relative spelling still exits 2 there (`plan/runs/cr01-route-{base,stand}.out`).
- **CR-03 end to end** (`plan/runs/agy-*.log`). It ran `tests.test_agy_delivery_e2e`'s two chain cells with the fixture's fresh Claude catalogue removed (stand-in `e`):
  - on the base code, `LegacyAgyChainTests.test_agy` fails on `started_binaries()` with exactly `['claude -p --model claude-haiku-5-5 --max-turns 1 Reply with OK.']`, the readings refresh, after the chain reached `cycle_complete` (71.9 s);
  - with `c` and `e`, both cells pass (149.4 s), so no other agy step needs a Claude catalogue;
  - with all six stand-ins, both pass (174.6 s).
- **CR-04 over the whole corpus** (`plan/cr04_corpus.py`, `plan/cr04_graph.py`, `plan/cr04_standin.py`; `plan/runs/cr04-*`). Of the 2,485 tracked Markdown files, 10 show a different reader-visible line under the stand-in, 1 or 2 lines each: `references/review-lifecycle.md` line 206 and nine legacy guides and reports of the code-review v11/v12 lineages and the v11-v12 kept backlog. The guard's whole derived graph is unchanged: every identity-bearing field of all 2,039 artifacts, serialised with and without the stand-in, hashes to the same `6a998ae0118b219b88ec9b5cc8025e6b26c2d9ff1457c076ef9aa254c6ccbb40`, 0 errors. `check --base HEAD` reads `finding guard: ok (1971 findings, 1772 cards, 68 open); 2039 artifacts in scope, 2039 Git-visible, 0 changed since the base` both ways, and `open` prints identical tables.
- **CR-02 on the stand-in.** With `b`, `contract_identity` of the committed contract text records an identity `_identity_contract` admits (`plan/leads/R3.cmd` prints `signed True` and no path, at the base and with `b`). By name, 75 tests pass at the base and with `b`: `tests.test_implementation_authorship` (35), `tests.test_signer_card_keys` (6), `tests.test_delegated_routing` (26) and `tests.test_lifecycle_path_census` (8).
- **Foreign pins of the model refusal's text.** Stand-in `a` reddens exactly three tests, each of which compares the whole message:
  - `tests.test_claude_models.ClaudeModelEvidenceRefreshTests.test_stale_cache_refusal_names_the_refresh_command`;
  - `tests.test_report_route_launch_margin.ReportRouteLaunchMarginTests.test_launch_margin_admits_600_seconds_and_refuses_599`;
  - `tests.test_terminal_owner.TerminalOwnerTests.test_the_claude_terminal_owner_launches_the_newest_enumerated_release`.

  All three pass at the base. `git grep -n "python3 tools/claude_models.py" -- tools tests` prints eleven lines: the three tool lines, and eight test lines. Five of those are the three tests' pinned text (`tests/test_claude_models.py` lines 588 to 589, `tests/test_report_route_launch_margin.py` line 141, `tests/test_terminal_owner.py` lines 988 to 989). The other three are two mocked capture errors in `tests/test_claude_models.py` (lines 477 to 478 and 500), whose assertions do not read them.
- **The reader census.** Not the full suite. `plan/census_candidates.py` (SHA-256 `b0567379e1bbe9d77e6499586824765c3dc4ba2c0b83a372d5451441b17026ba`) listed 924 candidate test ids outside the changed modules: every declared `corpus-sweep` test of the modules `GATE_COMMANDS` runs, every test reaching a source enumeration over `tools/`, `references/` or `tests/`, and every test naming a changed file. `plan/census_run.py` (`c4046f6814f6ab6c054b3563bd9cd811495dee59bfdb5f511c5ccf72db7167d7`) ran each module's candidates in one child under the audit hook of `plan/census_child.py` (`1160a8690890597607221b071e8488fc6b8a322b769cffdddd584d51ab48e976`). The hook records every non-import `open` of a changed file, per test. Of the 922 loadable candidates, 918 pass at the base and 4 skip, and 43 of them read a changed file's bytes; a read made by a grandchild process is not observed. Each card's Scope names the readers of its files by class. The refusal-route census reads `tools/wave_driver.py` too, through `tests.test_refusal_route_census` (a changed module, left out of the candidates) and its four callers, so IMPL-3 names them.
- **The census readers on the full stand-in:** all 43 pass, by name, in one process (40.8 s). `tests.test_refusal_route_census` and the census callers `tests.test_inner_redispatch.RefusalRouteTests`, `tests.test_round_close.RefusalRouteTailTests`, `tests.test_round_evidence.RefusalRouteTests` and `tests.test_wave_driver_routes.WaveDriverRefusalRouteTests` pass, 32 tests. On the full stand-in, by name and in the legacy layout:
  - `tests.test_finding_guard` and `tests.test_finding_guard_2` pass, 371 tests;
  - `tests.test_report_content_contract`, `_2` and `_3` pass, 350 tests, 2 skipped;
  - `tests.test_wave_driver_2.CloseRoundTests` passes, 48 tests;
  - `tests.test_consumer_chain_e2e`'s `ChainCensusTests` and `UnshapedConsumerReportTests` pass, 23 tests;
  - `tests.test_refusal_route_chain_e2e.LegacyRefusalRouteChainTests.test_refusal_route`, the cell IMPL-1 extends, passes unextended (145.0 s).

  In the new layout, each class in its own process, `CloseRoundTests` (48) and every class of `tests.test_finding_guard` and `tests.test_finding_guard_2` (371) pass. Loading ids from three modules into one new-layout process raised `RecursionError` at import, at the base too, so lane readings run one class per process.
- **Budgets,** at the guide base and on the full stand-in. The `CLAUDE.md` context one-liner prints `[]` for each changed source and test file at the base, so no family reads any of them on a mandatory path. `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed` at both. `python3 tools/skill_payload_budget.py` exits 0 at both, with byte-identical output (SHA-256 `ae6097f0fbaac90b6cd47b9601b832e970fc31f3b7501817825babfe5f3aa510`). It warns about `impl-guide` (3 B under the 48,000 B target) at both, and no card touches a `SKILL.md`. `git grep` names no changed module in `tests/fixtures` or `.plumbrule` except three agy transcript fixtures that quote file names in prose. **No mandatory-path byte count and no recorded context figure moves.**
- **The context packet.** `python3 tools/context_packet.py build --root . --commit a7371e341bce3fae5d5c2851e835351b39120d28 --request docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md#EFF-01` exits 2, `decision` `blocked`: `committed artifact is unavailable: operator-findings-20261014-1827-consumer-delivery-gaps.md`, a bare citation in a linked report. `verify` returns the same. So the full reads are the route. This planner read in full: the outcome report, v164, the decision register `docs/audits/operator-decisions-20261203-1440-toolkit-repair-skill.md`, the cycle register holding `D-01`, the ledger, and the previous guide. From the source report it read `OP-07`'s rows and its evidence rows E-14, E-19 and E-23. It also read the rows v164 cites as prior fixes (v7's `CR-04`, v45's `CR-02`, v137's `CR-01`) and the 2026-10-09 `OP-34` rows, and the first guide's card headings.
- **Version.** The toolkit reads `16.12.67` from `version.txt` at the guide base, and that is the version recorded above. The 16.12.68 release is the coordinator's step after every card is verified.
- **Whole-tree baseline.** `Ran 6758 tests in 804.1s across 175 modules (0 failed)`: `python3 tools/concurrent_test_run.py` at `622e6c59d4d65f040924f70260ecead52ab48f4e` on this host, the round-3 final close. `~/.local/state/plumbrule/gate-timings.jsonl` holds its 175 module rows at `jobs` 18, 6,758 tests, every `returncode` 0 (`plan/runs/timings-622e6c59.tsv`). `python3 tools/round_evidence.py gate-reuse --root . --measured 622e6c59d4d65f040924f70260ecead52ab48f4e --head a7371e341bce3fae5d5c2851e835351b39120d28` exits 1 with `"reusable": false`: the outcome report, the ledger and its `open-refs-3.json` evidence are changed gate inputs (`plan/runs/gate-reuse-622e6c59.json`). So no run is reused, and the round's own integrated whole-tree run, at its result commit, is its measurement. The round removes no test, so that count is at least 6,758.
- **This guide's own gates,** run on its final bytes, staged in `pclone`, and `resume`, `repair-preflight` and plan admission in `presume`: `## Open at planning` records the results under "This guide's own gates".

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261203-1440-toolkit-repair-skill.md`, `G-444-D1` to `G-444-D9` and `G-444-P17`:
  - `G-444-D2` routes a defect met while delivering in this repository through `toolkit-repair`'s ten steps, as a consumer report;
  - `G-444-D6` makes the chain cell of a refusal fix run the lawful route the refusal names, with the refused variant as the cell's negative control;
  - `P17` asks that a step committing lifecycle bytes run the same predicate a later step refuses them by, which IMPL-2 applies to signing.
- `docs/audits/operator-decisions-20261202-2020-g423-stall-and-consumer-defect-route.md#G-435-Q1` (D1-A): every consumer-defect fix carries a chain cell running the consumer's shape to `cycle_complete` in both layouts, with no `NO_CHAIN_SHAPE` exemption. Each card carries its D1-A line: IMPL-1 and IMPL-3 carry cells, and IMPL-2 and IMPL-4 state why the existing cells cover them (choice 4 below).
- `docs/audits/operator-decisions-20261201-2135-g423-source-defaults.md`, `G-428-Q13` (nothing moves off a delivery skill's mandatory path) and `G-428-Q15` (rules reach each role by code-owned inclusion and fail-closed readers). No changed file is on a mandatory path (the one-liner prints `[]` for each). IMPL-1's census makes the recipe rule a fail-closed reader.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline, and `high` stays with Claude. Delegated writers run readings with the absolute interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3`. This planning run's environment carries that session id.
- `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162` and `docs/audits/operator-decisions-20261104-1045-v54-joins-16124.md#G-175`: the release authority. This guide plans no release step.
- `docs/audits/operator-decisions-20261111-1300-161210-integration-repair.md#G-216`: the 16.12.10 close failed on whole-tree reader classes its writer had not run, so each card's Scope names every reader the census measured reading its files.
- `D-01` of `docs/cycle-state/review-cycle-direct-change-20261203-1447-decisions-20261204-0058.md` queued v164's rows. This EFF branch delivers the four sites `OP-07`'s reading prints; v164's `CR-05` to `CR-07` stay queued.
- `docs/plumbrule/repo-conventions.md` does not exist in this repository. No card creates a module. Memory was not read: this planning stage runs from a Plumbrule stage brief, and the cycle coordinator owns memory.

**Deviations from the sources, with reasons.** None narrows a requirement:
1. **CR-01's split.** The brief asked to split the 22-instance sweep per file across seven tools, as round 1's sweep was split. At the guide base the class holds three recipes in one file, `tools/claude_models.py`, besides the two exceptions (`## Planning base and evidence`). So one card owns the class, and its census keeps the other files from regressing.
2. **CR-01's pins.** v164 asks for the class sweep as a test over `tools/` and `references/`, and one refusal per module asserted through `refusal_route.untail`. Round 2 delivered a resolved-route pin in each of the five modules it respelled. `tools/claude_models.py` is not one of the refusal census's seven lifecycle files, its two refusals carry no `Next:` tail, and its first names two alternative routes. v164 states that only the printed path changes. So IMPL-1 pins this module with a constant test and the exact text of both refusals, adds the census, and adds no tail.
3. **CR-04's decision.** The fix needs a byte of `references/finding_guard.py`, a file BC-8's `git diff --quiet` lists, and the Goal doc's criteria are immutable. So IMPL-4 carries a `**Decision needed:**` instead of a silent change.

**Choices the sources left to the planner, taken here and not operator decisions:**
1. **One wave, four agents.** The four cards own disjoint files, and no relation forces an order (choice 2). Each runs in its own delegated agent, so a failure in one leaves the others' readings standing.
2. **The four wave relations, derived for each pair:**
   - Relation 1: no Definition of Done states a byte count, payload size or headroom figure over a path a sibling rewrites. IMPL-1's census and lead L1 read the siblings' tool files for one shape, a target-relative `python3 tools/` literal, which no sibling's step writes. They compare files and literals, never line numbers, because IMPL-3 moves `tools/wave_driver.py`'s lines (stand-in `c` moved one exception by two).
   - Relation 2: no card extends an artifact a sibling creates; no card creates one.
   - Relation 3, derived by running the readers that write the values: on the full stand-in, `context_budget_rerecord.py check` prints `0 files changed`, the one-liner prints `[]`, and `skill_payload_budget.py` prints byte-identical output. No fixture binds a changed module. The coverage floors are gate thresholds the integrated run reads, not recorded values. No recorded value moves.
   - Relation 4: no card's subject exists only after a sibling's removal. IMPL-3 removes only its own fixture's catalogue.
   - Claim conflicts: IMPL-1's cells sign through IMPL-2's code, run IMPL-3's readings step on a Claude round, and are read by IMPL-4's guard. IMPL-3's agy cells sign and are read the same way. With all six stand-ins together, both agy cells and the legacy `refusal-route` cell pass, and all 43 census readers pass. No card's claim is false under a sibling's change.
3. **Tier.** All four cards are `standard`, so X-10 sends each agent to Codex Luna. No card repeats a recorded `failed` or `partial` attempt on its subject: every attempted count is 0. None creates a mechanism a sibling depends on, or rewrites a contract across modules. IMPL-4 changes how the one reader-visible representation treats code spans and leaves its contract — which constructs are non-identity — as `references/review-lifecycle.md` states it. Severity selects no tier.
4. **D1-A, card by card.** All four classes carry `First found by: review` in v164, and `G-444-D2` routes them as consumer reports, so each card states its cell:
   - IMPL-1 extends the two `refusal-route` cells, the class `G-444-D6` names: a refusal, then its printed route. No existing cell meets the model refusal: every cell passes a fresh fixture catalogue.
   - IMPL-3 makes the two `agy` cells discriminating. Today they plant a fresh Claude catalogue that hides the defect, and the planner's run shows them failing without it.
   - IMPL-2 and IMPL-4 add no cell, for the reasons each card states: the consumer's shape already runs through the changed code in every cell, in both layouts, to `terminal`. Their refused or changed shape is pinned where a fixture can reach it. These two are planner choices for Mateusz's review (`## Open at planning`), not decisions this guide asks.
5. **Scope floor, derived.** The sources' tables carry no `Area` cell this guide's source is judged by. Each card's files are its site's file, the tests that pin its changed text (found by `git grep` on the old text and confirmed by the stand-in's reddened set), and the cell files of its D1-A line. Tracked `tests/*.py` naming a changed path were found by the census. Those that read the file's bytes are named in each Scope as readers, and none asserts a changed file's bytes so as to join a `Files` line.
6. **Gate reader.** IMPL-4 scopes `tests/test_finding_guard.py`, a module `GATE_COMMANDS` runs in `markdown-finding-reader`, so it carries `**Gate reader:**`. No other card scopes a gate reader module.
7. **No release step.** `version.txt`, `CHANGELOG.md` and `CLAUDE.md` stay as they are. The 16.12.68 release is the coordinator's step under G-162 and G-175, after every card is verified.

## Open at planning

- **IMPL-4's decision** (its `**Decision needed:**`) is answered before wave 1 is prepared.
  - Under A, the card runs as written, and the answer reaches its writer through `prepare --decisions <decisions.json>` as one line for `IMPL-4`.
  - Under B, the coordinator commits neither this guide nor a card. This guide is replaced by a re-plan carrying IMPL-1 to IMPL-3. The closing outcome's successor EFF on `references/finding_guard.py` is then closed as the answer says.

  If the coordinator answers under continuous mode, the answer and its reason go into the cycle's decision register for Mateusz's review, as `G-444-D5` and `P17` were.
- **BC-8 already needs an operator ruling at Business-verify, whatever IMPL-4's answer.** BC-8's "How to verify" requires `wc -c < review-cycle/SKILL.md` to print `47791`. The file reads 47,788 B since `ed375a6d`, round 1's wave-5 integration repair, and at the guide base; it read 47,791 B at `0edd972e` and through `021d3fb1`. No card of this guide touches it. Restoring three bytes to meet a byte count would be the reward-hacking the Goal doc's integrity rule forbids. So the terminal's BC table records BC-8's byte clause against this fact, and the coordinator asks Mateusz for the ruling there. BC-8's `git diff --quiet` clause exits 0 at the guide base; under IMPL-4's option A it exits 1 at the closing head.
- **The EFF first pass** (`references/execution-cost-controls.md`, `references/continuous-mode.md`). After this guide is committed:
  - public `resume`, with this guide as `--guide`, the closing report as `--verification`, the ledger, the outcome as `--outcome` and the coordinator's accounting, reads the admitted EFF replan;
  - `python3 <resolved-toolkit>/tools/round_evidence.py repair-preflight --root . --guide <this guide> --verification docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261204-0205-verify-report-20261204-0405.md --ledger docs/cycle-state/review-cycle-direct-change-20261203-1447-ledger-20261203-1556.md --cards IMPL-1,IMPL-2,IMPL-3,IMPL-4 --outcome docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md --outcome-accounting <the same accounting>` writes the attempt context;
  - `prepare` passes that JSON as `--attempt-context`, and the same file goes to `close-round` and `launch-verify`. `round_evidence.effect_first_pass_admission` refuses an EFF replan's first pass without it.

  The execution budget names `"feedback"` as the outcome report. The implementation report records `Previous verification-chain head` `none` and that outcome report as its `Verification feedback`.
- The coordinator commits this guide and prepares its wave only with no other wave, close-round or protected owner in flight, and no commit lands between the wave's cut and its close. If a commit changes a Scope file before the wave is prepared, each writer starts from the then-current HEAD and re-runs every reading of its card before writing.
- X-10 binds the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925`. A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act from Mateusz, or runs the agents natively at their tier.
- If an integrator stage commits nothing, `close-round` refuses at that agent's capture step. The integration owner then commits the workstream's bytes through `--commit-index --message-file` and records it as a deviation.
- **v164's rows after this round.** No card cites v164's `CR-01` to `CR-04`, so they stay open after their sites are fixed. Once the round's verification is committed, each row's own `Read how` can be re-run at the closing head. Gone is the reading a `landed` row carries (`references/review-lifecycle.md`, `### Re-measuring an aged ref`). Each row would cite the round's integration commit and its own sweep, for Mateusz to confirm through `D-01`'s route. That proposal is the coordinator's, not this guide's. v164's `CR-05`, `CR-06` and `CR-07` stay queued under `D-01`.
- **For Mateusz, not blocking this round: the D1-A statements of IMPL-2 and IMPL-4.**
  - IMPL-2: every cell signs at `report` through the changed `contract_identity`. Its refused shape needs an uncommitted edit of the installed toolkit's own `references/runtime-execution.md`, which a cell cannot make without editing the checkout every test reads. A temporary toolkit repository pins it instead.
  - IMPL-4: every cell reads every artifact through `_reader_visible` in both layouts. The changed shape is a property of the one function's input, pinned by guard tests in both layouts and measured graph-identical over this repository's whole corpus.

  If either needs a cell of its own, that is a scope change for the next guide.
- **Class rows, by this guide's choice.** Each card's lead L1 is its class sweep, v164's own. The implementation report records one `## Class sweeps` row per card with that lead, and the verification one `## Class negative controls` row per card with the control each card names. No reader requires either row for an `EFF-` source.
- **Where tests run.**
  - Run every chain cell as one named test per process, never two modules in one process.
  - Never run `tests.test_refusal_route_chain_e2e`, `tests.test_agy_delivery_e2e`, `tests.test_consumer_chain_e2e` or `tests.test_terminal_owner` whole in a worker; they cost 468.6 s, 386.1 s, 248.4 s and 233.4 s at the baseline.
  - Run a lane class (`tests.test_wave_driver_2`, `tests.test_finding_guard`) in the new layout one class per process: `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new python3 -m unittest <module>.<Class>`.
  - Under host load, a timeout or an error is no card's failure: the gate owner reruns the test on a quiet host and records the load beside the rerun.
- **A delegated sandbox.** The cells start `git`, Python and stand-in children under the sandbox's temporary root. A check the sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure, and the final close runs it.
- **The closing outcome for this branch** is `/outcome-review docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md <closing verification head>`; `EFF-01`'s reading is cheap and runs anywhere at that head. Business-verify then reads the Goal doc's BC-1 to BC-9:
  - BC-3 holds: the two `refusal-route` cells still end at `terminal`;
  - BC-6 holds: `sorted(NO_CHAIN_SHAPE)` keeps its ten keys;
  - BC-8's count floor of 6,627 holds, since this round removes no test;
  - BC-8's other two clauses are the item above;
  - BC-7's `OP-07` reading prints nothing once all four cards land.
- Run no `evidence_retention.py prune --apply` or `sweep --apply` over `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116` until the closing outcome is committed. `treff/` holds this guide's planning evidence and its stand-ins.
- **This guide's own gates.** Run on this guide's final bytes, staged in `pclone`, and committed alone in `presume` for `resume` and `repair-preflight`:
  - `python3 tools/lifecycle_gate_dispatch.py --root . --path docs/impl-guides/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406-impl-guide-20261204-0415.md --execute` exits 0 (`plan/runs/gate-final.log`). It derives the role `guide-goal-plan`, and its lossless check reads `finding guard: ok (1971 findings, 1776 cards, 68 open); 2040 artifacts in scope, 2040 Git-visible, 1 changed since the base`. All seven Markdown readers it selects read `OK`: the finding, falsifiability, goal, lightweight, report, review-cycle and runtime readers, with 21, 129, 18, 79, 338, 37 and 208 tests;
  - `round_close.prospective_replan_errors`, which the runtime reader's `test_every_staged_replan_guide_passes_resumes_own_admission` calls, returns `[]`. It replays target-IV replans only, so this guide's admission reading is public `resume` below;
  - `python3 tools/round_evidence.py plan-admission --root . --guide docs/impl-guides/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406-impl-guide-20261204-0415.md --wave 1` exits 0 with `{"agents":["Agent 1","Agent 2","Agent 3","Agent 4"],"refusals":[],"schema":"guide-plan-admission-v1","wave":1}`. The form `prepare` uses, with `--cards IMPL-1,IMPL-2,IMPL-3,IMPL-4`, prints the same, exit 0, staged in `pclone` and committed in `presume`;
  - `python3 references/finding_guard.py open --root .` with this guide staged still reads `open findings: 68 / 1971`, and lists `EFF-01` `not attempted`, planned by IMPL-1 to IMPL-4;
  - public `resume` in `presume`, with this guide as `--guide`, the closing report as `--verification`, the ledger, the outcome as `--outcome` and the coordinator's accounting, exits 0 (`plan/runs/presume-resume.out`). It prints:
    - `phase` `implement` and `next_action` `admitted EFF replan: first attempt of the new guide`;
    - `next_attempt` 4, `spent_rounds` 3 of `round_bound` 20, and `budget_state` `available`;
    - `repair_selection` empty, `launch_admitted` false and `stop_reason` null;
    - a `guide_chain` that links this guide to the closing report through `source_outcome`, the outcome report, and `source_verification`, the 0405 report;
  - `python3 tools/round_evidence.py repair-preflight`, with the four cards and the same inputs, exits 0 in `presume` (`plan/runs/presume-repair-preflight.json`): `launch_admitted` true, `attempted_cards` IMPL-1 to IMPL-4, `reason` null, `measurement_corrections` empty and `state.phase` `implement`. That scratch commit is planning evidence, not this guide's commit.
  - with this guide committed as the newest guide in `presume`, the eleven modules of the seven Markdown readers pass whole-tree, by name (`plan/runs/presume-whole-*.log`): `tests.test_runtime_execution_contract` 317 tests, `tests.test_gate_reader_scope_contract` 23, `tests.test_falsifiable_card_contract` 241, `tests.test_lightweight_contract` 130, `tests.test_goal_loop_contract` 29, `tests.test_review_cycle_change_brief_contract` 42, `tests.test_finding_guard` 178, `tests.test_finding_guard_2` 193, `tests.test_report_content_contract` 176, `tests.test_report_content_contract_2` 113 and `tests.test_report_content_contract_3` 61.

Outside this guide's scope, and named so their absence is not read as completion:
- the other 67 refs `finding_guard.py open` lists at the guide base, v164's seven rows among them (`## Open at planning` says what follows for `CR-01` to `CR-04`);
- two other second masks of comments, outside v164's sweep:
  - `_unfenced` in `tools/round_close.py`, which blanks HTML comments, code spans included, with its own fence model before reading a document's bold fields;
  - `masked_inline_block` in `tests/test_report_content_contract.py`, which applies the guard's two patterns to an inline block before parsing it, code spans excluded from the text it keeps.
- the two descriptive `tools/…` pointers in `tools/launch_preconditions.py`'s `RUNG_CLASS_CARD` and `RUNG_CLASS_PROTECTED` refusals, which name a tool but print no `python3` recipe and which v164's sweep does not read;
- the staged-gate recipes skills and references print (the learning-ingest `OP-13` subject, swept for Markdown carriers by `tests/test_lifecycle_gate_dispatch.py`), and `.claude/settings.json`'s `Bash(python3 tools/claude_models.py refresh*)` grant, which lets this repository's own session run the tool from its root;
- the 16.12.68 release step (`CLAUDE.md`, `version.txt`, `CHANGELOG.md`, `./install.sh`);
- any byte of `references/review-lifecycle.md`, `references/runtime-execution.md`, a `SKILL.md`, `CLAUDE.md`, any tool or test module outside the four agents' files, any fixture, `version.txt`, `CHANGELOG.md`, the Goal doc or any committed lifecycle artifact.

## Requirement trace

| Card | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| IMPL-1 | `wave_driver.py prepare`, `launch-verify` and `launch-outcome`, `round_close.py report-kit` and `terminal`, and the final close's `readings` step call `claude_models.capture` and `require_launch_margin`. Their refusals reach a consumer's terminal as printed. Agent 1 | `EFF-01`'s first line; lead L1 (the recipe class); lead L2 (the cells' provenance); the two `refusal-route` cells | Orchestrator integration owner, whose final close runs the readings and the whole-tree gate; the verifier runs the census's plant and the cell's revert probe |
| IMPL-2 | `round_close.py report-author --role signer` calls `implementation_authorship.sign`, which records `contract_identity`. Every implementation report's signer, in every chain cell. Agent 2 | `EFF-01`'s second line; lead L1 (the parity sweep) and its committed-text control | Orchestrator integration owner; the verifier runs the altered-contract signing |
| IMPL-3 | `wave_driver.py close-round --final`'s `readings` step, the final close of every round on every runtime. Agent 3 | `EFF-01`'s third line; lead L1 (the runtime-conditioning sweep); lead L2 (the agy fixture's catalogue); the two `agy` cells | Orchestrator integration owner; the verifier runs the agy cell's revert probe |
| IMPL-4 | Every identity parser of `references/finding_guard.py`, and `report_preflight`, `inner_redispatch` and `outcome_measurement_recovery`, read `_reader_visible`; every lifecycle commit's lossless check runs it. Agent 4 | `EFF-01`'s fourth line; lead L1 (the masking sweep) and its plain-`x` control; the corpus graph | Orchestrator integration owner, whose whole-tree run reads the coverage floor of 91; the verifier re-reads the corpus graph |

No leg is outside the cards' bytes or the final close: every observable is a command the final close runs in its clean clone, or a cell the whole-tree gate runs.

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| A whole-tree census of target-relative recipes: every string constant of `tools/*.py` and `references/*.py` outside docstrings that spells `python3 tools/<name>.py` fails the test, except recorded exceptions keyed by file and literal | IMPL-1 | `tests/test_refusal_route_census.py` | IMPL-1; IMPL-2's new `Next:` route; every later refusal recipe |

## Cards

### IMPL-1: `tools/claude_models.py`'s model refusals print `python3 <resolved-toolkit>/tools/claude_models.py …` — the three recipes, a whole-tree census of target-relative recipes with its two recorded exceptions, and the two `refusal-route` cells meeting the model refusal at `prepare` and running its printed recipe from the consumer's root to `terminal`

**Source:** `docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md#EFF-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — the model refusal's recipes
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6758 tests in 804.1s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `622e6c59d4d65f040924f70260ecead52ab48f4e` on this host, the round-3 final close. `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_claude_models` 0.7 s (28 tests), `tests.test_terminal_owner` 233.4 s (47), `tests.test_report_route_launch_margin` 0.8 s (5), `tests.test_refusal_route_census` 3.3 s (19), `tests.test_refusal_route_chain_e2e` 468.6 s (2), `tests.test_consumer_chain_e2e` 248.4 s (28). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

The site is v164's `CR-01`, whose class reads: every recipe a refusal prints names the resolved toolkit path, never a target-relative `tools/` path. `capture` refuses `CLAUDE_MODEL_EVIDENCE_REQUIRED: no fresh cache; run` with two recipes (`tools/claude_models.py` lines 211 to 213), and `require_launch_margin` refuses `CLAUDE_CATALOGUE_EXPIRING … run` with one (line 264). All three spell `python3 tools/claude_models.py …`. A consumer runs a printed route from its own repository, which has no `tools/`. There the printed `refresh` exits 2 and the catalogue stays stale, while the resolved spelling exits 0 and the next capture is admitted (`## Planning base and evidence`, CR-01's consumer route). `references/implementation-report-authorship.md` already names `python3 <resolved-toolkit>/tools/claude_models.py refresh`, and `tools/round_close.py`'s `NEXT_*` constants spell every route that way. Round 2 respelled the class in five other tools; this file is what is left of it, besides the two lines v164 keeps by design in `tools/wave_driver.py`:
- the quality-gate command the final close runs inside its own toolkit clone;
- the `codex_thread` launch-inventory identity string, which `protected_runtime_record` compares as text and never prints as a route.

**D1-A (`G-435-Q1`, `G-444-D2`, `G-444-D6`).** The refusal stays, and its printed route changes. The cell is the class `G-444-D6` names, a refusal followed by the lawful route it prints, so it belongs in the two `refusal-route` cells (`tests/test_refusal_route_chain_e2e.py`, legacy and new). Each meets the model refusal at its first wave's `prepare`, the step the 2026-10-09 `OP-34` recorded it at. It runs the target-relative spelling as the refused variant and the printed recipe from the fixture repository, then reaches `cycle_complete` and `terminal`. No existing cell meets this refusal, since every cell passes a fresh fixture catalogue. `prepare` captures model evidence (`tools/wave_driver.py` line 2507) before it reserves the dispatch (line 2629), so a refused run reserves nothing.

#### Reading at guide time

`docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md#EFF-01` — Read how: `python3 -c "import ast,sys;from pathlib import Path;sys.path.insert(0,'.');exec('def C(f,*a):\n try:\n  f(*a)\n except Exception as e:\n  return str(e)');from tools import inner_redispatch as i,claude_models as m,implementation_authorship as a;from references import finding_guard as g;exec('def K():\n a._identity_contract(a.contract_identity(chr(120)))');n=i.cycle_identity_error('repair',8,5,9) or '';e=C(m.capture,Path('/nonexistent/plumbrule-catalogue.json')) or '';Y=lambda p:ast.parse(Path(p).read_text(encoding='utf-8'));d=any(isinstance(x,ast.Raise) and isinstance(x.exc,ast.Call) and x.exc.args and all(s in ast.unparse(x.exc.args[0]) for s in ('integrate/dirty','other bytes afterwards')) for x in ast.walk(Y('tools/round_close.py')));r=[ast.unparse(x) for x in ast.walk(Y('tools/wave_driver.py')) if isinstance(x,ast.If) and isinstance(x.test,ast.Compare) and isinstance(x.test.left,ast.Name) and x.test.left.id=='name' and any(getattr(c,'value',None)=='readings' for c in x.test.comparators)];q=chr(96)+'<'+'!-- x --'+'>'+chr(96);s,v,_=g._reader_visible('a '+q+' b');[print(p) for p,c in (('tools/inner_redispatch.py',not ('5' in n and '6' in n)),('tools/claude_models.py','python3 tools/claude_models.py' in e),('tools/round_close.py',d),('tools/implementation_authorship.py',C(a.contract_identity,chr(120)) is None and C(K) is not None),('tools/wave_driver.py',any('refresh(' in b.split('elif ')[0] and not any(w in b.split('elif ')[0] for w in ('runtime','antigravity')) for b in r)),('references/finding_guard.py',v[0]!=s[0])) if c]"` — from the toolkit root; the contract and masking values are exact (whether a call raises; whether the visible line equals its source); proxy: substrings of the cycle refusal, the model refusal, the `integrate/dirty` message and the `readings` branch source; negative control: `tools/inner_redispatch.py` restored to its bytes at `9402f37a2313f21ad2af5b51eb45fad0d68515f4` in a clone at `318c9e5c88797439525d7f30fec4095b74d76867` → `tools/inner_redispatch.py` printed before the other four lines (executed at emission)

Value at emission: 4 instances: `tools/claude_models.py`, `tools/implementation_authorship.py`, `tools/wave_driver.py`, `references/finding_guard.py`; target: 0

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the command. This card's key is its first line, `tools/claude_models.py`, whose condition reads whether `capture` of a missing catalogue refuses with the target-relative spelling. The other three lines belong to IMPL-2, IMPL-3 and IMPL-4. Re-run at the guide base it prints all four, and with stand-in `a` alone it prints the other three. Two leads read what that key does not reach. Each stands on its own line, so the final close runs it too:

`tools/claude_models.py` — From the repository root run `python3 -c "import re,pathlib as P;[print(f'{p}:{n}') for d in ('tools','references') for p in sorted(P.Path(d).glob('*.py')) for n,l in enumerate(p.read_text(encoding='utf-8').splitlines(),1) if re.match(r'^[^#]*[^ #a-z]python3 tools/[a-z_]+[.]py',l)]"`. Lead L1 is v164's class sweep for this site, verbatim. Proxy: a non-comment source line where `python3 tools/<name>.py` directly follows a quote, a backtick or another non-space, non-letter character, the way a string literal starts a recipe. Negative control: the usage docstring line of `tools/git_spawn_census.py` → not printed (executed at the base).

`tests/test_consumer_chain_e2e.py` — From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_consumer_chain_e2e import CHAIN_MATRIX as C;e='outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md'+chr(35)+'EFF-01';print(sorted((c.layout,any(p.endswith(e) for p in c.provenance)) for c in C if c.shape=='refusal-route'))"`. Lead L2 reads, for each `refusal-route` cell, whether its provenance names this source finding. Proxy: a suffix match of each provenance entry. Negative control: the same command with `EFF-02` in place of `EFF-01` → `[('legacy', False), ('new', False)]` at the base and on the stand-in.

At the guide base, L1 prints `tools/claude_models.py:212`, `tools/claude_models.py:213`, `tools/claude_models.py:264`, `tools/wave_driver.py:5111` and `tools/wave_driver.py:10457`, and L2 prints `[('legacy', False), ('new', False)]`. On the full stand-in, L1 prints `tools/wave_driver.py:5111` and `tools/wave_driver.py:10459`, and L2 prints `[('legacy', True), ('new', True)]`.

#### What to do

1. **The recipes.** In `tools/claude_models.py`, spell the three recipes `python3 <resolved-toolkit>/tools/claude_models.py refresh` and `python3 <resolved-toolkit>/tools/claude_models.py record-probes --workflow-dir <dir>`, the spelling of `tools/round_close.py`'s `NEXT_*` constants. Name each command once as a module constant, as round 2 did for `report_kit`'s `*_COMMAND` constants, and compose both messages from the constants. Each refusal keeps its code, its condition and every other word; only the printed path changes. Add no `Next:` tail (`## Triage notes`, deviation 2).
2. **The pinned text.** Update the three tests that compare a whole message: `tests.test_claude_models.ClaudeModelEvidenceRefreshTests.test_stale_cache_refusal_names_the_refresh_command`, `tests.test_report_route_launch_margin.ReportRouteLaunchMarginTests.test_launch_margin_admits_600_seconds_and_refuses_599` and `tests.test_terminal_owner.TerminalOwnerTests.test_the_claude_terminal_owner_launches_the_newest_enumerated_release`. Update the two mocked capture errors in `tests/test_claude_models.py` that model the message, in `test_a_refresh_without_a_fresh_catalogue_does_not_ask_for_another_refresh` and `test_refresh_cli_reports_the_fixed_post_capture_refusal`, so no test models the retired recipe.
3. **The module pin.** In `tests/test_claude_models.py`, add a test that every recipe constant of the module starts `python3 <resolved-toolkit>/tools/claude_models.py `, round 2's `test_every_toolkit_route_names_the_resolved_toolkit` shape.
4. **The class census.** In `tests/test_refusal_route_census.py`, add a whole-tree census of target-relative recipes. It returns, as `path:line`, every string constant of `tools/*.py` and `references/*.py`, outside module, class and function docstrings, that spells `python3 tools/<name>.py`. A recorded exception is kept out by its file and its literal, never its line, each with its reason. There are exactly two exceptions: the quality-gate command of `tools/wave_driver.py`, which the final close runs inside its own toolkit clone, and `tools/wave_driver.py`'s `codex_thread` launch-inventory identity string. An exception whose literal no longer occurs in its file fails by name. A test asserts `[]` over the live tree with `assertEqual`. Another plants, in a temporary tree, a `"python3 tools/x.py run"` literal (returned), a resolved `f"python3 {ROOT}/tools/x.py run"`, an indented docstring usage line and a comment (none returned). Those are v164's R2 controls.
5. **The cell.** Extend `RefusalRouteChainCell` in `tests/test_refusal_route_chain_e2e.py`, so both cells do the following before the ordinary `prepare` of their first wave:
   - give the cell a `CLAUDE_CONFIG_DIR` of its own, set for its steps and restored afterwards, as `AgyDeliveryFixture` restores its environment. The suite's directory is shared by every test of the process, so a catalogue the cell refreshes there would admit the sibling cell's `prepare` at once. Plant in its `cache/model-catalog` directory a stale catalogue from `tests.claude_model_fixture`, its `staleAt` already past. A catalogue still inside the 600 s launch margin makes `refresh` wait for it;
   - run that `prepare` once without `--claude-catalogue`. Expect exit 2 and, after `wave driver: `, exactly the new `CLAUDE_MODEL_EVIDENCE_REQUIRED` text;
   - negative control, the refused variant: run `python3 tools/claude_models.py refresh` with the fixture repository as working directory. It exits non-zero and writes no catalogue, and the same `prepare` still refuses;
   - the lawful route: take the printed `refresh` recipe, replace `<resolved-toolkit>` with the toolkit root, and run it with the fixture repository as working directory and a `claude` stand-in first on that one subprocess's `PATH`, ahead of the suite's refusing stand-in. The stand-in writes a fresh fixture catalogue into the cell's directory and exits 0 (`plan/cr01_route.sh` has the shape). The recipe exits 0 after one stand-in call;
   - the same `prepare` without `--claude-catalogue` is then admitted, and the cell continues exactly as today to `cycle_complete` and `terminal`.

   The detour must not change the cell's cycle accounting: the wave-2 refusal still names cycle 1 or 2, and the next wave reserves cycle 1.
6. **The provenance.** Add `EFF-01`'s identity, through `identity()` as the existing entries are, to both `refusal-route` cells' provenance in `CHAIN_MATRIX` (`tests/test_consumer_chain_e2e.py`) and to `PROVENANCE` in `tests/test_refusal_route_chain_e2e.py`. Add no cell, no `NO_CHAIN_SHAPE` key and no `NO_CHAIN_SHAPE_REPORTS` entry.
7. Leave `.claude/settings.json`, `references/implementation-report-authorship.md`, `tools/wave_driver.py`'s `_tool` composer and every other tool untouched.

Reuse:
- `grep -n "CLAUDE_MODEL_EVIDENCE_REQUIRED: no fresh cache" tools/claude_models.py` → hit, line 211, the first refusal;
- `grep -n "def require_launch_margin" tools/claude_models.py` → hit, line 257;
- `grep -n "def test_every_toolkit_route_names_the_resolved_toolkit" tests/test_report_kit.py` → hit, the module-pin shape;
- `grep -n "^class RefusalRouteChainCell" tests/test_refusal_route_chain_e2e.py` → hit, line 35, and its `prepare` at line 92;
- `grep -n "^PROVENANCE" tests/test_refusal_route_chain_e2e.py` → hit, line 20;
- `grep -n "^def cache" tests/claude_model_fixture.py` → hit, the catalogue fixture;
- `grep -n "^class RefusalRouteCensusTests" tests/test_refusal_route_census.py` → hit, line 988, beside which the census goes.

Run the source command and each lead in its own invocation. A sandbox that refuses a reading leaves it a pending check through `tools/writer_checks.py`, never a card failure; the final close runs it. Run every reading with `/Users/botmateusz/.claude/skills-runtime/bin` first on `PATH`, so each `python3` the readings start is that interpreter.

#### Scope
- Files: `tools/claude_models.py`, `tests/test_claude_models.py`, `tests/test_terminal_owner.py`, `tests/test_report_route_launch_margin.py`, `tests/test_refusal_route_census.py`, `tests/test_refusal_route_chain_e2e.py`, `tests/test_consumer_chain_e2e.py`
- New files: none
- Dependencies: none
- Whole-tree readers this change reaches, run by name at integration:
  - readers of `tools/claude_models.py`'s bytes: `tests.test_attempt_identity_census.AttemptIdentityCensusTests`, `tests.test_finding_prefix_census.FindingPrefixCensusTests`, `tests.test_lifecycle_path_census.LifecycleSinkCensusTests`, `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_every_producer_call_site_is_classified_new_or_replay`, `tests.test_source_field_census.SourceFieldCensusTests`, `tests.test_source_field_census.PhysicalOpenCensusTests` and `tests.test_concurrent_test_run.TimingLogTests.test_nothing_in_the_repository_reads_the_timing_log_back`;
  - readers of the changed test modules' bytes:
    - `tests.test_falsifiable_card_contract.LifecycleGlobSelectorSweepTests.test_no_tracked_test_module_offends`;
    - `tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests.test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths`;
    - `tests.test_lifecycle_gate_dispatch.CycleStateHookTests`' `test_a_staged_guard_selects_the_suite_that_loads_it_by_path`, `test_a_staged_hyphenated_reference_selects_its_loaders_and_their_importers`, `test_the_targeted_selection_follows_a_staged_module_through_two_test_modules` and `test_the_targeted_selection_reaches_the_reader_each_measured_fix_broke`;
    - `tests.test_lifecycle_gate_dispatch.TargetedGateModuleSelectionTests`' `test_a_python_only_staged_set_keeps_the_import_reach` and `test_each_measured_miss_runs_the_test_its_release_gate_failed`;
    - `tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean`;
    - `tests.test_probe_runner.InProcessCommandLineTests`, `tests.test_probe_runner.MeasuredFailureTests` and `tests.test_probe_runner.NodeTestInventoryTests.test_the_python_inventory_is_byte_identical_to_the_pre_node_algorithm`;
    - `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`;
  - the census module's callers: `tests.test_inner_redispatch.RefusalRouteTests`, `tests.test_round_close.RefusalRouteTailTests`, `tests.test_round_evidence.RefusalRouteTests` and `tests.test_wave_driver_routes.WaveDriverRefusalRouteTests`;
  - the matrix's readers: `tests.test_consumer_chain_e2e.ChainCensusTests` and `tests.test_consumer_chain_e2e.UnshapedConsumerReportTests`;
  - the corpus sweep whose live subject holds the test modules: `tests.test_lightweight_contract.LifecycleFixtureRoleTests`.

#### Definition of Done
- [ ] **The source key.** `EFF-01`'s command no longer prints `tools/claude_models.py` at the round's result commit, where the guide base prints it.
- [ ] **The class.** Lead L1 prints exactly two lines at the result commit, both `tools/wave_driver.py:<line>`, at the quality-gate command and at the `codex_thread` launch-inventory string, where the guide base prints those two and `tools/claude_models.py:212`, `:213` and `:264`. Compare files and literals, never line numbers.
- [ ] **The census.** It returns `[]` over the result commit's tree. In its temporary tree it returns the planted literal alone. With one `"python3 tools/claude_models.py refresh"` literal restored to `tools/claude_models.py` in a managed probe worktree, it returns that line.
- [ ] **The recipes.** Both refusals read `… python3 <resolved-toolkit>/tools/claude_models.py refresh …`, the first also `python3 <resolved-toolkit>/tools/claude_models.py record-probes --workflow-dir <dir>`. Their codes, conditions and remaining words are unchanged. `git grep -n "python3 tools/claude_models.py" -- tools tests` prints nothing at the result commit, where the guide base prints eleven lines.
- [ ] **The pins.** The three named tests compare the new whole text with `assertEqual`. The module pin passes, and fails when a constant is respelled target-relative.
- [ ] **The cells.** Both `refusal-route` cells pass at the result commit, one per process: `tests.test_refusal_route_chain_e2e.LegacyRefusalRouteChainTests.test_refusal_route` and `tests.test_refusal_route_chain_e2e.NewRefusalRouteChainTests.test_refusal_route`. Each asserts, with `assertEqual`:
  - the refused `prepare`'s exit status and text;
  - the refused variant's non-zero exit and the still-refused `prepare`;
  - the printed recipe's exit 0 with one stand-in call;
  - the admitted `prepare`.

  Lead L2 prints `[('legacy', True), ('new', True)]`, where the guide base prints `[('legacy', False), ('new', False)]`.
- [ ] **The cell discriminates.** With `tools/claude_models.py` restored to the guide base's bytes in a managed probe worktree, `LegacyRefusalRouteChainTests.test_refusal_route` fails at the printed-recipe step, because the printed recipe is target-relative and exits non-zero from the fixture repository.
- [ ] **Nothing else moves.**
  - `sorted(NO_CHAIN_SHAPE)` keeps its ten keys, so `test_frozen_no_chain_shape_keys_match_the_ten_existing_reasons` passes (BC-6);
  - `CHAIN_MATRIX` keeps its two `refusal-route` cells ending at `terminal` (BC-3);
  - the refusal-route census reads `[]`, and its seven tables are unchanged with `COMPLETE = True`.
- [ ] The whole-tree readers named in Scope pass at the round's result commit, each run by class or test name, and so does `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`.
- [ ] No recorded figure moves: `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed` at the round's result commit, the `CLAUDE.md` context one-liner prints `[]` for each changed file, and `python3 tools/skill_payload_budget.py` exits 0.
- [ ] **Assertion style.** New checks compare exact values with `assertEqual`, never a substring of read text.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` over the seven files exit 0, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A stale or missing catalogue still refuses with `CLAUDE_MODEL_EVIDENCE_REQUIRED`, and a short validity window with `CLAUDE_CATALOGUE_EXPIRING`. Codes and conditions are unchanged, so every `assertRaisesRegex` on a code still passes.
- `refresh`'s own capture-failure message stays the fixed text v45's `CR-02` gave it: `test_refresh_cli_reports_the_fixed_post_capture_refusal` passes with its assertion unchanged.
- A usage docstring that spells `python3 tools/<name>.py` stays outside the census: those of `tools/git_spawn_census.py`, `tools/probe_runner.py` and `tools/review_route_plan.py` are not returned.
- A recipe composed from `TOOLKIT_ROOT`, as `tools/wave_driver.py`'s `_tool` composes it, stays outside the census.
- An exception whose literal is edited away fails the census by name instead of exempting nothing.
- The cell's catalogue is already stale. A catalogue inside the margin would make `refresh` sleep up to 600 s, so the cell never plants one.
- The refused `prepare` reserves nothing: the cell's ledger rows and its wave-2 cycle refusal are the same as without the detour.

#### Test scenarios
- **Unit:** a temporary tree holding `"python3 tools/x.py run"` makes the census return that line, and one holding only a resolved, a docstring and a commented spelling returns `[]`. A module constant respelled `python3 tools/claude_models.py refresh` fails the module pin.
- **Integration:** both `refusal-route` cells meet the model refusal, the target-relative spelling stays refused, the printed recipe run from the fixture repository restores a fresh catalogue, and the chain reaches `cycle_complete` and `terminal` in both layouts.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: signing refuses a contract its own reader would refuse — `contract_identity` judges the identity it is about to record with `_identity_contract`, and refuses at signing, before any report is written, with `REPORT_CONTRACT_IDENTITY` and a `Next:` naming the commit of the toolkit's contract, then the signer

**Source:** `docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md#EFF-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — the signing contract identity
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6758 tests in 804.1s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `622e6c59d4d65f040924f70260ecead52ab48f4e` on this host, the round-3 final close. `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_implementation_authorship` 18.2 s (35 tests), `tests.test_signer_card_keys` 0.7 s (6), `tests.test_delegated_routing` 0.8 s (26), `tests.test_lifecycle_path_census` 1.5 s (8), `tests.test_round_close` 142.3 s (190). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

The site is v164's `CR-02`, whose class reads: a signing step records only a contract identity its own later reader admits. `sign` (`tools/implementation_authorship.py`) reads the contract it judges with `routes.read_runtime_contract()`, the toolkit's working-tree `references/runtime-execution.md`. It records `contract_identity(contract)` (line 300), `{"toolkit_commit": HEAD, "runtime_execution_sha256": digest(contract)}`, for whatever text it is handed. `_identity_contract` (line 310) later reads `git show {commit}:references/runtime-execution.md` and refuses `REPORT_CONTRACT_IDENTITY: the recorded digest differs …`. So a report signed while the toolkit's contract is uncommitted refuses at every later read, after the immutable commit. This is the item's third occurrence: the 2026-10-09 IMPL-8 note, G-374 (2026-11-28) and this session. `P17`'s mirrored form is the repair: the step that commits runs the predicate the later step refuses by. The signer is reached by `round_close.py report-author --role signer`, which every chain cell's `report` step runs.

**D1-A (`G-435-Q1`, `G-444-D2`).** The existing cells cover it. Every chain cell's `report` step runs `round_close.py report-author --role signer` in the cell's subprocess, so the changed `contract_identity` judges every report the cells sign, in both layouts, to `cycle_complete` and `terminal`. That is the consumer's own shape: a consumer signs against an installed toolkit. The refused shape needs the installed toolkit's own `references/runtime-execution.md` uncommitted. A cell can create that only by editing the toolkit checkout every other test reads, since `routes.TOOLKIT_ROOT` is that checkout. So it is pinned below in a temporary toolkit repository, with its lawful route.

#### Reading at guide time

`docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md#EFF-01` — Read how: `python3 -c "import ast,sys;from pathlib import Path;sys.path.insert(0,'.');exec('def C(f,*a):\n try:\n  f(*a)\n except Exception as e:\n  return str(e)');from tools import inner_redispatch as i,claude_models as m,implementation_authorship as a;from references import finding_guard as g;exec('def K():\n a._identity_contract(a.contract_identity(chr(120)))');n=i.cycle_identity_error('repair',8,5,9) or '';e=C(m.capture,Path('/nonexistent/plumbrule-catalogue.json')) or '';Y=lambda p:ast.parse(Path(p).read_text(encoding='utf-8'));d=any(isinstance(x,ast.Raise) and isinstance(x.exc,ast.Call) and x.exc.args and all(s in ast.unparse(x.exc.args[0]) for s in ('integrate/dirty','other bytes afterwards')) for x in ast.walk(Y('tools/round_close.py')));r=[ast.unparse(x) for x in ast.walk(Y('tools/wave_driver.py')) if isinstance(x,ast.If) and isinstance(x.test,ast.Compare) and isinstance(x.test.left,ast.Name) and x.test.left.id=='name' and any(getattr(c,'value',None)=='readings' for c in x.test.comparators)];q=chr(96)+'<'+'!-- x --'+'>'+chr(96);s,v,_=g._reader_visible('a '+q+' b');[print(p) for p,c in (('tools/inner_redispatch.py',not ('5' in n and '6' in n)),('tools/claude_models.py','python3 tools/claude_models.py' in e),('tools/round_close.py',d),('tools/implementation_authorship.py',C(a.contract_identity,chr(120)) is None and C(K) is not None),('tools/wave_driver.py',any('refresh(' in b.split('elif ')[0] and not any(w in b.split('elif ')[0] for w in ('runtime','antigravity')) for b in r)),('references/finding_guard.py',v[0]!=s[0])) if c]"` — from the toolkit root; the contract and masking values are exact (whether a call raises; whether the visible line equals its source); proxy: substrings of the cycle refusal, the model refusal, the `integrate/dirty` message and the `readings` branch source; negative control: `tools/inner_redispatch.py` restored to its bytes at `9402f37a2313f21ad2af5b51eb45fad0d68515f4` in a clone at `318c9e5c88797439525d7f30fec4095b74d76867` → `tools/inner_redispatch.py` printed before the other four lines (executed at emission)

Value at emission: 4 instances: `tools/claude_models.py`, `tools/implementation_authorship.py`, `tools/wave_driver.py`, `references/finding_guard.py`; target: 0

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the command. This card's key is its second line, `tools/implementation_authorship.py`, whose condition is exact: `contract_identity` of a text that is not the committed contract does not raise, and `_identity_contract` of what it recorded does. Re-run at the guide base it prints all four lines, and with stand-in `b` alone it prints the other three. One lead reads the class:

`tools/implementation_authorship.py` — From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');exec('def C(f,*a):\n try:\n  return 0,f(*a)\n except Exception as e:\n  return 1,e');from tools import implementation_authorship as a;s,i=C(a.contract_identity,'x');[print(p) for p in ['tools/implementation_authorship.py'][:s==0 and C(a._identity_contract,i)[0]==1]]"`. Lead L1 is v164's class sweep for this site, verbatim. Exact reading: whether each of the two calls raises, for a contract text that differs from the committed one. Its control is the same reading with the committed `references/runtime-execution.md` text in place of `'x'`, which prints nothing (`plan/leads/R3.cmd`, at the base and with stand-in `b`).

At the guide base L1 prints `tools/implementation_authorship.py`; with stand-in `b` it prints nothing.

#### What to do

1. **The mirror.** In `contract_identity`, judge the identity it is about to return with `_identity_contract`, the reader's own predicate rather than a copy of it. When that refuses, raise `AuthorshipError` at signing, before `sign` embeds anything. The message starts `REPORT_CONTRACT_IDENTITY:` and says that the toolkit's `references/runtime-execution.md` differs from the commit the identity would record. It ends with the `Next:` tail `refusal_route.next_step` composes: commit that file in the toolkit, then sign again, with the signer route spelled as `tools/round_close.py`'s `NEXT_REPORT_SIGNER` (`python3 <resolved-toolkit>/tools/round_close.py report-author --role signer …`). `tools/round_close.py` imports this module, so spell the route here as a module constant, or import it lazily inside the function.
2. `_identity_contract` stays exactly as strict, and the change adds no second `git show`. Reusing `_identity_contract` keeps `tests.test_lifecycle_path_census` without a new raw sink, since its `NOT_LIFECYCLE` table already classifies `_identity_contract`.
3. **The tests,** in `tests/test_implementation_authorship.py`:
   - `sign` with `routes.read_runtime_contract` patched to an altered contract text, and `contract_identity` not patched, raises `AuthorshipError`. Compare its whole message with `assertEqual`, `REPORT_CONTRACT_IDENTITY:` through the `Next:` tail. No signed report results;
   - the committed text signs, and the identity it records is one `_identity_contract` admits (R3's control, as a test);
   - the lawful route: in a temporary Git repository standing for the toolkit (`routes.TOOLKIT_ROOT` patched), an uncommitted `references/runtime-execution.md` refuses, and after it is committed the same text signs.
4. The helpers that patch `contract_identity` (`signed_authorship`, `sign_alone`) stay as they are.

Reuse:
- `grep -n "def contract_identity" tools/implementation_authorship.py` → hit, line 300;
- `grep -n "def _identity_contract" tools/implementation_authorship.py` → hit, line 310;
- `grep -n '"contract": contract_identity(contract)' tools/implementation_authorship.py` → hit, line 894, its one caller;
- `grep -n "^NEXT_REPORT_SIGNER" tools/round_close.py` → hit, line 179, the route's spelling;
- `grep -n "def _committed_contract_identity" tests/test_implementation_authorship.py` → hit, line 86, the committed-identity helper.

Run the source command and lead L1 each in its own invocation. A sandbox that refuses a reading leaves it a pending check through `tools/writer_checks.py`; the final close runs it.

#### Scope
- Files: `tools/implementation_authorship.py`, `tests/test_implementation_authorship.py`
- New files: none
- Dependencies: none
- Whole-tree readers this change reaches, run by name at integration:
  - the signer's callers: `tests.test_signer_card_keys`, `tests.test_delegated_routing` and `tests.test_round_close.RoundCloseReportTests`;
  - readers of `tools/implementation_authorship.py`'s bytes: `tests.test_lifecycle_path_census.LifecycleSinkCensusTests`, `tests.test_attempt_identity_census.AttemptIdentityCensusTests`, `tests.test_finding_prefix_census.FindingPrefixCensusTests`, `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_every_producer_call_site_is_classified_new_or_replay`, `tests.test_source_field_census.SourceFieldCensusTests`, `tests.test_source_field_census.PhysicalOpenCensusTests` and `tests.test_concurrent_test_run.TimingLogTests.test_nothing_in_the_repository_reads_the_timing_log_back`;
  - readers of the test module's bytes: the readers IMPL-1's second reader bullet names, the same for every test module;
  - the corpus sweep whose live subject holds the module: `tests.test_lightweight_contract.LifecycleFixtureRoleTests`.

#### Definition of Done
- [ ] **The source key.** `EFF-01`'s command no longer prints `tools/implementation_authorship.py` at the round's result commit, where the guide base prints it.
- [ ] **The class.** Lead L1 prints nothing at the result commit, where the guide base prints `tools/implementation_authorship.py`. Its control, with the committed contract text, still prints nothing.
- [ ] **The refusal, at signing.** With an altered contract, `sign` raises before any report text is returned, and the message ends with a `Next:` route naming the commit of the toolkit's contract and then `python3 <resolved-toolkit>/tools/round_close.py report-author --role signer`.
- [ ] **The admitted half.** With the committed contract, signing records an identity `_identity_contract` admits, and `tests.test_signer_card_keys` and `tests.test_round_close.RoundCloseReportTests` pass unchanged.
- [ ] **The lawful route.** In the temporary toolkit repository, the uncommitted contract refuses, and the committed one signs.
- [ ] `_identity_contract` is unchanged, and `tests.test_lifecycle_path_census.LifecycleSinkCensusTests.test_whole_tree_has_no_untyped_or_unclassified_lifecycle_sink` passes with `NOT_LIFECYCLE` unchanged.
- [ ] The whole-tree readers named in Scope pass at the round's result commit, each run by class or test name, and so does `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`.
- [ ] No recorded figure moves: `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, the `CLAUDE.md` context one-liner prints `[]` for both files, and `python3 tools/skill_payload_budget.py` exits 0.
- [ ] **Assertion style.** New checks compare exact values with `assertEqual`.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` over the two files exit 0, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A toolkit with no commit still refuses with `REPORT_CONTRACT_IDENTITY: the toolkit at … has no commit`, as at the base.
- The committed contract signs and records exactly the identity it recorded at the base: same `toolkit_commit`, same digest.
- A consumer-signed report is still judged by its recorded identity (`test_a_consumer_signed_report_is_judged_by_its_recorded_contract_identity` passes unchanged).
- A malformed or digest-altered recorded identity is still refused by `_identity_contract` with its own messages, unchanged.
- Signing in a toolkit whose contract has an uncommitted edit now refuses at signing. A writer whose card changes `references/runtime-execution.md` must commit it before any test that signs. No card of this guide changes that file.

#### Test scenarios
- **Unit:** an altered contract text makes `sign` raise `REPORT_CONTRACT_IDENTITY` with the `Next:` tail and return nothing. The committed text signs, and `_identity_contract` admits the recorded identity.
- **Integration:** in a temporary toolkit repository, an uncommitted contract refuses, a commit follows, and the same signing passes. Every chain cell's `report` step signs through the change in the whole-tree gate.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: the final close's `readings` step refreshes Claude models only on a Claude round — the capture and the refresh are conditioned on the round's declared runtime, an agy round starts no `claude`, and both `agy` cells drop the fresh catalogue that hid the defect

**Source:** `docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md#EFF-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** C — the final close's readings refresh
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6758 tests in 804.1s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `622e6c59d4d65f040924f70260ecead52ab48f4e` on this host, the round-3 final close. `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_wave_driver_2` 237.2 s (124 tests), `tests.test_agy_delivery_e2e` 386.1 s (4), `tests.test_refusal_route_census` 3.3 s (19), `tests.test_admission_parity_census` 0.8 s (3), `tests.test_attempt_identity_census` 9.8 s (10), `tests.test_skill_behaviour` 11.3 s (296). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

The site is v164's `CR-03`, whose class reads: a close step that calls a runtime-specific tool is conditioned on that runtime. The final close's `readings` branch of `close_round` (`tools/wave_driver.py`, `elif name == "readings":` at line 7209) runs `claude_models.require_launch_margin(claude_models.capture())`. When that refuses, it calls `claude_models.refresh()` under `suppress`, whatever the round's runtime. `refresh` can wait up to the 600 s launch margin, then makes one paid headless `claude -p` call. Under the agy runtime (16.12.64) no Claude launch follows the readings. v7's `CR-04` added the refresh for the Claude route, and v137's `CR-01` kept it while isolating the suite. Neither weighs a non-Claude runtime. The agy fixture works around exactly this. `AgyDeliveryFixture.setUpClass` plants a fresh Claude catalogue because "close-round's final `readings` step reads the Claude catalogue under CLAUDE_CONFIG_DIR on every runtime and refreshes a stale one with a headless `claude -p` call" (`tests/test_agy_delivery_e2e.py` lines 577 to 584). The planner's run without that plant: the legacy agy cell fails on `started_binaries()` with exactly the refresh's `claude -p` line, and with the readings conditioned both cells pass (`## Planning base and evidence`). The round's runtime is already in the launch declaration `close_round` reads:
- an agy run records `orchestrator_runtime` `antigravity` beside its `agy` mapping, which `agy_run` reads;
- a delegated run records its `--orchestrator-runtime` in `executor_context`;
- a native Claude run records none, and is a Claude Code round.

**D1-A (`G-435-Q1`, `G-444-D2`).** The existing `agy` cells are the chain cells. They are `CHAIN_MATRIX`'s `legacy/agy` and `new/agy`, `tests.test_agy_delivery_e2e`'s `LegacyAgyChainTests.test_agy` and `NewAgyChainTests.test_agy`. They run an agy-declared round through `close-round --final` to `cycle_complete` and `terminal`, and assert `started_binaries() == []` through a logging `claude` shim. Today their planted catalogue makes them pass whether or not the step is conditioned. This card removes the plant, so the two cells become the discriminating cells, both layouts.

#### Reading at guide time

`docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md#EFF-01` — Read how: `python3 -c "import ast,sys;from pathlib import Path;sys.path.insert(0,'.');exec('def C(f,*a):\n try:\n  f(*a)\n except Exception as e:\n  return str(e)');from tools import inner_redispatch as i,claude_models as m,implementation_authorship as a;from references import finding_guard as g;exec('def K():\n a._identity_contract(a.contract_identity(chr(120)))');n=i.cycle_identity_error('repair',8,5,9) or '';e=C(m.capture,Path('/nonexistent/plumbrule-catalogue.json')) or '';Y=lambda p:ast.parse(Path(p).read_text(encoding='utf-8'));d=any(isinstance(x,ast.Raise) and isinstance(x.exc,ast.Call) and x.exc.args and all(s in ast.unparse(x.exc.args[0]) for s in ('integrate/dirty','other bytes afterwards')) for x in ast.walk(Y('tools/round_close.py')));r=[ast.unparse(x) for x in ast.walk(Y('tools/wave_driver.py')) if isinstance(x,ast.If) and isinstance(x.test,ast.Compare) and isinstance(x.test.left,ast.Name) and x.test.left.id=='name' and any(getattr(c,'value',None)=='readings' for c in x.test.comparators)];q=chr(96)+'<'+'!-- x --'+'>'+chr(96);s,v,_=g._reader_visible('a '+q+' b');[print(p) for p,c in (('tools/inner_redispatch.py',not ('5' in n and '6' in n)),('tools/claude_models.py','python3 tools/claude_models.py' in e),('tools/round_close.py',d),('tools/implementation_authorship.py',C(a.contract_identity,chr(120)) is None and C(K) is not None),('tools/wave_driver.py',any('refresh(' in b.split('elif ')[0] and not any(w in b.split('elif ')[0] for w in ('runtime','antigravity')) for b in r)),('references/finding_guard.py',v[0]!=s[0])) if c]"` — from the toolkit root; the contract and masking values are exact (whether a call raises; whether the visible line equals its source); proxy: substrings of the cycle refusal, the model refusal, the `integrate/dirty` message and the `readings` branch source; negative control: `tools/inner_redispatch.py` restored to its bytes at `9402f37a2313f21ad2af5b51eb45fad0d68515f4` in a clone at `318c9e5c88797439525d7f30fec4095b74d76867` → `tools/inner_redispatch.py` printed before the other four lines (executed at emission)

Value at emission: 4 instances: `tools/claude_models.py`, `tools/implementation_authorship.py`, `tools/wave_driver.py`, `references/finding_guard.py`; target: 0

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the command. This card's key is its third line, `tools/wave_driver.py`. Its condition is a proxy: the `readings` branch's source up to its first `elif ` holds `refresh(` and neither `runtime` nor `antigravity`. Re-run at the guide base it prints all four lines, and with stand-in `c` alone it prints the other three. Two leads read the class and the cell:

`tools/wave_driver.py` — From the repository root run `python3 -c "import ast,pathlib as P;[print(f'{p}:{n.lineno}') for p in sorted(P.Path('tools').glob('*.py')) for n in ast.walk(ast.parse(p.read_text(encoding='utf-8'))) if isinstance(n,ast.If) and 'claude_models.refresh(' in (b:=ast.unparse(ast.Module(n.body,[]))) and not any(w in b+ast.unparse(n.test) for w in ('runtime','antigravity'))]"`. Lead L1 is v164's class sweep for this site, verbatim. Proxy: an `if` whose body source contains the call text `claude_models.refresh(` and whose body and test sources contain neither `runtime` nor `antigravity`. Negative control: stand-in `c`, the refresh nested under a condition over a value named `runtime` → nothing printed (executed by the planner, and by v164 on its scratch copy `cr03`).

`tests/test_agy_delivery_e2e.py` — From the repository root run `python3 -c "import ast;from pathlib import Path;t=ast.parse(Path('tests/test_agy_delivery_e2e.py').read_text(encoding='utf-8'));print(sum(1 for n in ast.walk(t) if isinstance(n,ast.Call) and getattr(n.func,'id',None)=='write_cache'))"`. Lead L2 counts the agy fixture's `write_cache` calls, the fresh catalogue that hid the defect. Exact reading: a count of calls by name in the module's syntax tree.

At the guide base, L1 prints `tools/wave_driver.py:7209` and L2 prints `1`. On the full stand-in, L1 prints nothing and L2 prints `0`.

#### What to do

1. **The condition.** In `close_round`'s `readings` branch, run the catalogue capture, the margin check and the refresh only when the round's declared runtime is Claude Code (`LAUNCH_RUNTIME`). Derive that runtime from the launch declaration `close_round` already reads: `orchestrator_runtime` where it carries one, the agy run's at top level or a delegated run's in `executor_context`, and Claude Code otherwise. Write the condition over that value, under a name that says it is the runtime. The source reading and lead L1 are proxies that read the branch for `runtime` or `antigravity`, so a condition written only over `agy_run` would leave both printing.
2. A non-Claude round still runs its readings, and the step's detail names the skipped refresh and the runtime. A Claude round keeps v7's `CR-04` capture, margin wait and refresh exactly as today, with its detail unchanged.
3. **The unit pin.** In `tests/test_wave_driver_2.py` `CloseRoundTests`, beside `test_close_round_readings_attempt_one_model_refresh_after_margin_refusal`, add a test. A final close of a run declared with `orchestrator_runtime` `antigravity` calls neither `claude_models.capture` nor `claude_models.refresh`, compared as call counts with `assertEqual`, and its readings still run. The existing Claude-route test passes unchanged.
4. **The cells.** In `tests/test_agy_delivery_e2e.py`, delete `AgyDeliveryFixture.setUpClass`'s fresh-catalogue plant: the comment and the `write_cache(...)` call under `CLAUDE_CONFIG_DIR`, lines 577 to 584. Delete the `write_cache` import that leaves unused. Both agy cells then run their final close with no fresh Claude catalogue and keep asserting `started_binaries() == []`.
5. Add no raise. If one is needed, its message ends with the `tools/refusal_route.py` tail, as the refusal census requires of every raise in this file.

Reuse:
- `grep -n 'elif name == "readings":' tools/wave_driver.py` → hit, line 7209;
- `grep -n "agy_run = isinstance" tools/wave_driver.py` → hit, line 6898;
- `grep -n '"orchestrator_runtime": orchestrator_runtime' tools/wave_driver.py` → hit, line 2115, the delegated record;
- `grep -n "^LAUNCH_RUNTIME" tools/wave_driver.py` → hit, line 185;
- `grep -n "def test_close_round_readings_attempt_one_model_refresh_after_margin_refusal" tests/test_wave_driver_2.py` → hit, line 1274;
- `grep -n "write_cache(" tests/test_agy_delivery_e2e.py` → hit, line 580, the plant.

Run the source command and each lead in its own invocation. A sandbox that refuses a reading leaves it a pending check through `tools/writer_checks.py`; the final close runs it.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_agy_delivery_e2e.py`
- New files: none
- Dependencies: none
- Whole-tree readers this change reaches, run by name at integration:
  - the refusal-route census, which reads `tools/wave_driver.py` as one of its seven files: `tests.test_refusal_route_census`, whole, and its callers `tests.test_inner_redispatch.RefusalRouteTests`, `tests.test_round_close.RefusalRouteTailTests`, `tests.test_round_evidence.RefusalRouteTests` and `tests.test_wave_driver_routes.WaveDriverRefusalRouteTests`;
  - other readers of `tools/wave_driver.py`'s bytes: `tests.test_admission_parity_census.AdmissionParityCensusTests`, `tests.test_attempt_identity_census.AttemptIdentityCensusTests`, `tests.test_skill_behaviour.CriticalPathToolInclusionPinTests`, `tests.test_finding_prefix_census.FindingPrefixCensusTests`, `tests.test_lifecycle_path_census.LifecycleSinkCensusTests`, `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_every_producer_call_site_is_classified_new_or_replay`, `tests.test_source_field_census.SourceFieldCensusTests`, `tests.test_source_field_census.PhysicalOpenCensusTests` and `tests.test_concurrent_test_run.TimingLogTests.test_nothing_in_the_repository_reads_the_timing_log_back`;
  - readers of the two test modules' bytes: the readers IMPL-1's second reader bullet names, the same for every test module;
  - the lane: `tests.test_wave_driver_2.CloseRoundTests` in both layouts, one process each;
  - the corpus sweep whose live subject holds the test modules: `tests.test_lightweight_contract.LifecycleFixtureRoleTests`.

#### Definition of Done
- [ ] **The source key.** `EFF-01`'s command no longer prints `tools/wave_driver.py` at the round's result commit, where the guide base prints it.
- [ ] **The class.** Lead L1 prints nothing at the result commit, where the guide base prints `tools/wave_driver.py:7209`.
- [ ] **The cells.** Lead L2 prints `0` at the result commit, where the guide base prints `1`. `tests.test_agy_delivery_e2e.LegacyAgyChainTests.test_agy` and `tests.test_agy_delivery_e2e.NewAgyChainTests.test_agy` pass, one per process, with `started_binaries() == []`.
- [ ] **The cells discriminate.** With the `readings` branch restored to the guide base's lines in a managed probe worktree and the plant still removed, `LegacyAgyChainTests.test_agy` fails on `started_binaries()`, naming `claude -p --model claude-haiku-5-5 --max-turns 1 Reply with OK.` (the planner measured exactly this list on the base code).
- [ ] **The Claude route.** `test_close_round_readings_attempt_one_model_refresh_after_margin_refusal` passes unchanged, and the new antigravity test passes. `tests.test_wave_driver_2.CloseRoundTests` passes in the legacy and the new layout, one process each.
- [ ] **The census.** `tests.test_refusal_route_census` passes whole at the result commit. `tests/refusal_routes_wave_driver.py` is unchanged and still declares `COMPLETE = True`.
- [ ] The whole-tree readers named in Scope pass at the round's result commit, each run by class or test name, and so does `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`.
- [ ] No recorded figure moves: `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, the `CLAUDE.md` context one-liner prints `[]` for each changed file, and `python3 tools/skill_payload_budget.py` exits 0.
- [ ] **Assertion style.** New checks compare exact values with `assertEqual`.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` over the three files exit 0, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A native Claude round whose catalogue refuses still calls `refresh` once and ignores its refusal: the existing test's `assert_called_once_with()` holds.
- A delegated round whose `executor_context` names `claude-code`, the X-10 pipeline this round runs under, is a Claude round and keeps the refresh, because its verifier is a Claude launch.
- An agy round with no Claude catalogue anywhere starts no `claude` and still writes its required readings: the agy cells reach `cycle_complete`.
- `--skip readings=REASON` still skips the whole step with its reason, on every runtime (`test_close_round_final_skip_readings_records_reason` passes).
- A declaration naming an unknown runtime is not a Claude round, and starts no `claude`.

#### Test scenarios
- **Unit:** an antigravity-declared final close calls `capture` 0 times and `refresh` 0 times and still writes its readings; a Claude round with a refusing capture calls `refresh` once.
- **Integration:** both agy cells, with no planted catalogue, reach `cycle_complete` and `terminal` with no `claude` start logged. Without the condition, the legacy cell logs one `claude -p` call and fails.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-4: the reader-visible line keeps code-span text — `_reader_visible` masks an HTML comment or a strikethrough only outside an inline code span, every position unchanged, in the one representation every identity parser reads

**Source:** `docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md#EFF-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** D — code-span text in the reader-visible line
**Wave:** 1
**Reasoning tier:** standard
**Decision needed:** BC-8 of the Goal doc requires `git diff --quiet 0edd972e5c7f35846134ccc9488b48c1b11164a1 HEAD -- impl-guide/SKILL.md impl-verify/SKILL.md references/runtime-execution.md references/review-lifecycle.md references/finding_guard.py` to exit 0 at the closing head, and the Goal doc's criteria are immutable for the whole loop. `EFF-01`'s fourth site is `_reader_visible` in `references/finding_guard.py`, so repairing it makes that command exit 1. Which does round 4 do: (A) repair `_reader_visible` as this card plans, with the operator recording that BC-8's `references/finding_guard.py` clause is met by this card's independently verified change, or (B) leave the site for a later cycle, so this guide is replaced by a re-plan carrying IMPL-1 to IMPL-3, and the closing outcome's successor EFF on `references/finding_guard.py` is closed by an operator `rejected` row whose Revisit when is BC-8 no longer binding the file? The facts, measured in `## Planning base and evidence`. (1) At the guide base the BC-8 command exits 0. (2) BC-8's other clause, `wc -c < review-cycle/SKILL.md` printing `47791`, already fails: the file reads 47,788 B since `ed375a6d`. So BC-8 needs an operator ruling at Business-verify under either answer. (3) The stand-in repair leaves the guard's whole derived graph over the 2,039 lifecycle artifacts byte-identical: 1,971 findings, 1,772 cards, 68 open, 0 errors. Only 10 of 2,485 tracked Markdown files show a different reader-visible line, 1 or 2 lines each, none identity-bearing. (4) No changed file is on a mandatory path, and the card leaves `references/review-lifecycle.md`, the BC-8 file that states the masking rule, byte-unchanged. **A (recommended):** repair now. `OP-07`'s reading then prints nothing, BC-7 and the cycle's effect land in this cycle, and BC-8's ruling covers both clauses at once. Cost: one delegated `standard` agent inside round 4, and the BC-8 ruling at Business-verify. **B:** leave `_reader_visible` as it is. Cost: no byte of the guard, but `OP-07`'s effect cannot land in this cycle; one re-plan, one more closing outcome and one decision report, and v164's `CR-04` stays open.
**Gate reader:** `tests/test_finding_guard.py`
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6758 tests in 804.1s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `622e6c59d4d65f040924f70260ecead52ab48f4e` on this host, the round-3 final close. `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_finding_guard` 44.2 s (178 tests), `tests.test_finding_guard_2` 42.6 s (193), `tests.test_report_content_contract` 30.5 s (176), `tests.test_report_content_contract_2` 22.6 s (113), `tests.test_skill_behaviour` 11.3 s (296), `tests.test_source_field_census` 18.5 s (24). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

The site is v164's `CR-04`, whose class reads: identity masking follows CommonMark's inline structure, masking nothing inside a code span. `_reader_visible` (`references/finding_guard.py` line 842) joins the non-quoted lines and blanks every match of `HTML_COMMENT` (line 230) and `STRIKETHROUGH` (line 237) across them, inside inline code spans too. CommonMark renders both as literal text inside a code span. So a row quoting either construct in backticks loses those bytes from the line every identity parser reads. Both patterns span lines (`re.DOTALL`), so a comment opener in one code span and a closer in a later one blank every line between them, live rows included. `CLAUDE.md` makes `_reader_visible` lifecycle identity's one reader-visible representation: CommonMark first identifies quoted blocks, then this function masks comments and strikethrough without moving source-line positions, and no call site keeps a second stripper. The repair keeps that rule and changes which spans the one function masks. Across this repository's corpus it changes 10 files' visible lines and no identity.

**D1-A (`G-435-Q1`, `G-444-D2`).** The existing cells cover it. The class is `First found by: review` with no consumer hit recorded. Every one of the 18 layout/shape cells reads every lifecycle artifact it writes through `_reader_visible`, at every lossless check, `resume` and `observe`, in both layouts, to `terminal`. That pins that the change moves no identity a chain reads. The changed shape, a construct inside a code span, is a property of the one function's input rather than of a chain step. So it is pinned at the function, by the guard tests in both layouts, and over this repository's 2,485 tracked Markdown files by the corpus reading.

#### Reading at guide time

`docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md#EFF-01` — Read how: `python3 -c "import ast,sys;from pathlib import Path;sys.path.insert(0,'.');exec('def C(f,*a):\n try:\n  f(*a)\n except Exception as e:\n  return str(e)');from tools import inner_redispatch as i,claude_models as m,implementation_authorship as a;from references import finding_guard as g;exec('def K():\n a._identity_contract(a.contract_identity(chr(120)))');n=i.cycle_identity_error('repair',8,5,9) or '';e=C(m.capture,Path('/nonexistent/plumbrule-catalogue.json')) or '';Y=lambda p:ast.parse(Path(p).read_text(encoding='utf-8'));d=any(isinstance(x,ast.Raise) and isinstance(x.exc,ast.Call) and x.exc.args and all(s in ast.unparse(x.exc.args[0]) for s in ('integrate/dirty','other bytes afterwards')) for x in ast.walk(Y('tools/round_close.py')));r=[ast.unparse(x) for x in ast.walk(Y('tools/wave_driver.py')) if isinstance(x,ast.If) and isinstance(x.test,ast.Compare) and isinstance(x.test.left,ast.Name) and x.test.left.id=='name' and any(getattr(c,'value',None)=='readings' for c in x.test.comparators)];q=chr(96)+'<'+'!-- x --'+'>'+chr(96);s,v,_=g._reader_visible('a '+q+' b');[print(p) for p,c in (('tools/inner_redispatch.py',not ('5' in n and '6' in n)),('tools/claude_models.py','python3 tools/claude_models.py' in e),('tools/round_close.py',d),('tools/implementation_authorship.py',C(a.contract_identity,chr(120)) is None and C(K) is not None),('tools/wave_driver.py',any('refresh(' in b.split('elif ')[0] and not any(w in b.split('elif ')[0] for w in ('runtime','antigravity')) for b in r)),('references/finding_guard.py',v[0]!=s[0])) if c]"` — from the toolkit root; the contract and masking values are exact (whether a call raises; whether the visible line equals its source); proxy: substrings of the cycle refusal, the model refusal, the `integrate/dirty` message and the `readings` branch source; negative control: `tools/inner_redispatch.py` restored to its bytes at `9402f37a2313f21ad2af5b51eb45fad0d68515f4` in a clone at `318c9e5c88797439525d7f30fec4095b74d76867` → `tools/inner_redispatch.py` printed before the other four lines (executed at emission)

Value at emission: 4 instances: `tools/claude_models.py`, `tools/implementation_authorship.py`, `tools/wave_driver.py`, `references/finding_guard.py`; target: 0

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the command. This card's key is its fourth line, `references/finding_guard.py`, whose condition is exact: whether the reader-visible line of a backticked comment equals its source line. Re-run at the guide base it prints all four lines, and with stand-in `d` alone it prints the other three. One lead reads the class, both constructs:

`references/finding_guard.py` — From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');from references import finding_guard as g;[print(f'references/finding_guard.py:{n}') for k,t in (('HTML_COMMENT','<'+'!-- x --'+'>'),('STRIKETHROUGH','~'*2+'x'+'~'*2)) for n,l in enumerate(open('references/finding_guard.py',encoding='utf-8'),1) if l.startswith(k+' =') and (lambda s,v:v[0]!=s[0])(*g._reader_visible('a '+chr(96)+t+chr(96)+' b')[:2])]"`. Lead L1 is v164's class sweep for this site, verbatim. Exact for the masking: whether the visible line equals its source. Proxy: the definition line starting `HTML_COMMENT =` or `STRIKETHROUGH =` locates each instance, so the two constants keep their names (step 2) or the sweep would read nothing. Negative control: the same reading over a code span holding a plain `x` → nothing printed (`plan/leads/R5.cmd`, at the base and with stand-in `d`).

At the guide base L1 prints `references/finding_guard.py:230` and `references/finding_guard.py:237`; with stand-in `d` it prints nothing.

#### What to do

1. **The masking.** In `_reader_visible`, blank a comment or a strikethrough span only where CommonMark's inline structure makes it one, and never inside an inline code span. A code span is a backtick run and the next run of the same length inside the same paragraph. Follow CommonMark's left-to-right precedence:
   - a code span that opens first holds a later comment opener or tilde pair literally;
   - a comment that opens first holds later backticks;
   - a strikethrough pairs only delimiters outside code spans and comments.

   Keep every position, one character per character with newlines kept, and the `len(visible) == len(source)` assertion. Keep reading the block pass `_read_markdown` already made: no second document parse, line model or stripper. v164 proposed markdown-it's inline tokens (`html_inline`, `s_open` to `s_close`). Any mechanism within these constraints is admissible; the planner's stand-in `d` (`plan/standin.py`) is a left-to-right scan.
2. **Names stay.** Keep `HTML_COMMENT`, `STRIKETHROUGH` and `_mask_reader_invisible` by name and pattern. `masked_inline_block` in `tests/test_report_content_contract.py` applies them, and lead L1 locates its instances by their definition lines. State the code-span rule in `_reader_visible`'s docstring. Change no byte of `references/review-lifecycle.md` (a mandatory-path file, and one of BC-8's files). Its rule names what is stripped, and a code span's text is neither a comment nor a strikethrough to CommonMark.
3. **The tests,** in `tests/test_finding_guard.py` beside `test_reader_visible_masking_preserves_every_source_line`, each built by concatenation so no test source line carries the construct literally:
   - a finding row whose cell quotes a comment inside a code span keeps every byte, its visible line equal to its source;
   - a two-tilde pair inside a code span stays visible;
   - a comment opener in one code span and a closer in a code span on a later line blank nothing, and a live card heading between them stays visible;
   - a comment and a strikethrough outside code spans are still blanked, positions unchanged;
   - a card ref hidden in a comment outside a code span still licenses no downgrade (the existing `test_an_inline_hidden_*` tests pass).

   Compare whole visible lines with `assertEqual`.
4. Measure the corpus before and after on the agent's base and result commits: `python3 references/finding_guard.py check --root . --base HEAD` and `python3 references/finding_guard.py open --root .`. The planner's `plan/cr04_graph.py` compares the whole derived graph and may be re-run.

Reuse:
- `grep -n "^def _reader_visible" references/finding_guard.py` → hit, line 842;
- `grep -n "^HTML_COMMENT = \|^STRIKETHROUGH = " references/finding_guard.py` → hits, lines 230 and 237;
- `grep -n "^def _mask_reader_invisible" references/finding_guard.py` → hit, line 837;
- `grep -n "^def _read_markdown" references/finding_guard.py` → hit, line 779, the block pass;
- `grep -n "def test_reader_visible_masking_preserves_every_source_line" tests/test_finding_guard.py` → hit, line 5361;
- `grep -n "^def masked_inline_block" tests/test_report_content_contract.py` → hit, line 4656, the patterns' reader outside the guard.

Run the source command and lead L1 each in its own invocation. A sandbox that refuses a reading leaves it a pending check through `tools/writer_checks.py`; the final close runs it.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`
- New files: none
- Dependencies: none
- Whole-tree readers this change reaches, run by name at integration:
  - the gate readers: `tests.test_finding_guard` and `tests.test_finding_guard_2`, in both layouts, one class per process; and `tests.test_report_content_contract`, `tests.test_report_content_contract_2` and `tests.test_report_content_contract_3`, whose readers consume `_reader_visible`;
  - readers of `references/finding_guard.py`'s bytes: `tests.test_attempt_identity_census.AttemptIdentityCensusTests`, `tests.test_dependency_contract.InstallInstructionTests`, `tests.test_finding_prefix_census.FindingPrefixCensusTests`, `tests.test_lightweight_contract.LightweightContractTests.test_committed_artifact_repair_quotes_match_the_guard`, `tests.test_probe_runner.CommandLineTests.test_validate_only_reports_the_measured_refusals_without_running`, `tests.test_probe_runner.InProcessCommandLineTests`, `tests.test_probe_runner.MeasuredFailureTests`, `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_every_producer_call_site_is_classified_new_or_replay`, `tests.test_report_content_contract_2.CycleCostAndProjectionTests.test_the_projection_stays_presentation_only_for_the_lifecycle_guard`, `tests.test_runtime_execution_contract.OptimizationShadowContractTests.test_the_two_surviving_observer_splitters_are_still_named`, `tests.test_skill_behaviour.DowngradeVocabularyTests`, `tests.test_skill_behaviour.FindingVocabularyTests`, `tests.test_skill_behaviour.NamingCellGotchaTests`, `tests.test_source_field_census.SourceFieldCensusTests`, `tests.test_source_field_census.PhysicalOpenCensusTests` and `tests.test_concurrent_test_run.TimingLogTests.test_nothing_in_the_repository_reads_the_timing_log_back`;
  - readers of the test module's bytes: the readers IMPL-1's second reader bullet names, the same for every test module;
  - the corpus sweep whose live subject holds the test module: `tests.test_lightweight_contract.LifecycleFixtureRoleTests`.

#### Definition of Done
- [ ] **The source key.** `EFF-01`'s command no longer prints `references/finding_guard.py` at the round's result commit, where the guide base prints it.
- [ ] **The class.** Lead L1 prints nothing at the result commit, where the guide base prints `references/finding_guard.py:230` and `:237`. Its plain-`x` control prints nothing at both. `HTML_COMMENT` and `STRIKETHROUGH` keep their names and patterns, so L1 reads both instances.
- [ ] **The corpus.** At the agent's result commit, `python3 references/finding_guard.py check --root . --base HEAD` and `python3 references/finding_guard.py open --root .` print the same lines as at the agent's base. The derived graph is unchanged.
- [ ] **The positions.** For every case of the new tests and `test_reader_visible_masking_preserves_every_source_line`, the visible array has the source's length, and every blanked character is a space or a kept newline.
- [ ] **Outside code spans, unchanged.** A comment and a strikethrough outside code spans are blanked as at the base. `test_an_inline_hidden_verification_closes_nothing_but_a_visible_ref_beside_it_does`, `test_an_inline_hidden_decision_closes_nothing_but_a_visible_ref_beside_it_does` and `test_a_struck_decision_ref_closes_nothing_but_a_visible_ref_beside_it_does` pass unchanged, as does `test_tilde_fence_literals_do_not_mask_a_card_between_them`.
- [ ] **The gate readers.** `tests.test_finding_guard` and `tests.test_finding_guard_2` pass in the legacy and the new layout, each class in its own process. `tests.test_report_content_contract`, `_2` and `_3` pass by name.
- [ ] **Coverage.** The round's whole-tree run reads `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` exit 0. The new branches are covered by the new tests.
- [ ] The whole-tree readers named in Scope pass at the round's result commit, each run by class or test name, and so does `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`.
- [ ] No recorded figure moves: `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, the `CLAUDE.md` context one-liner prints `[]` for both files, and `python3 tools/skill_payload_budget.py` exits 0. `git diff --name-only a7371e341bce3fae5d5c2851e835351b39120d28 <result commit> -- references/review-lifecycle.md` prints nothing.
- [ ] **Assertion style.** New checks compare exact values with `assertEqual`.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` over the two files exit 0, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A comment that opens before a backtick holds the backticks: a card ref inside such a comment, between two backticks, stays hidden.
- An unmatched backtick run is literal text and protects nothing: a comment after a lone backtick is still blanked.
- A code span ends at the first run of its own length, so a longer or shorter run inside it never closes it.
- A blank line ends the paragraph: a backtick run with no closer before it is literal, and the text after the blank line is read on its own.
- A fence or an indented code block stays quoted, as `_read_markdown` already decides, and masking never sees it.
- A run of three or more tildes is never a strikethrough delimiter, inside or outside a code span (the existing fence-literal test).
- The 10 files whose visible lines change keep every identity: the corpus graph is byte-identical.

#### Test scenarios
- **Unit:** each of the five planted documents in What to do step 3 yields the visible lines stated there. An implementation that masks inside code spans fails the first three, and one that masks nothing fails the fourth.
- **Integration:** `check --base HEAD` and `open` over the agent's tree read the same lines before and after. The gate readers pass in both layouts.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Goal package

The Goal package is reused, not written:
- the Goal doc, `docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447-goal.md` (19,269 B, SHA-256 `778887f5386639cb3678a784f26bac17c37423c2a34519cf8d45776b340d15d7`);
- the parent plan (30,314 B, SHA-256 `7fe7691df882abcc484ff504b7edf60cddbec1b952bb7ae8c52061087aa2ab5b`).

Both carry the same five values as the first guide, the previous guide, the closing report and its implementation report: Goal doc, First guide, Parent cycle, Severity floor `low` and Start profile `default`, with Round bound 20 and 3 rounds spent. This guide copies them. The Goal doc's embedded condition is 3,956 characters (4,009 B), SHA-256 `be3ea8e5723c0eade85b9fb455b48c28f9023bbf2872f7efcd905f649041916a`, the same bytes as the parent plan's text block. The parent `run` keeps driving that condition through the direct phase driver. It is not re-emitted here, and its `--runtime-profile` suffix stays empty, because the Start profile is `default`.

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round, round 4 of this cycle; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and its four agents are delegated. Each runs through the Claude Workflow delegated pipeline on Codex Luna, the newest release the live catalogue offers, at its strongest accepted effort, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. Each is `standard`, and its integrator and fix stages run at that tier. No relation forces the four cards into a shared agent or an order (`## Triage notes`, choices 1 and 2). IMPL-4's decision is answered before the wave is prepared. No commit lands between the wave's cut and its close.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: the model refusal's recipes** — IMPL-1 — files: `tools/claude_models.py`, `tests/test_claude_models.py`, `tests/test_terminal_owner.py`, `tests/test_report_route_launch_margin.py`, `tests/test_refusal_route_census.py`, `tests/test_refusal_route_chain_e2e.py`, `tests/test_consumer_chain_e2e.py` — complexity: L — reasoning: standard
- **Agent 2 — Workstream B: the signing contract identity** — IMPL-2 — files: `tools/implementation_authorship.py`, `tests/test_implementation_authorship.py` — complexity: S — reasoning: standard
- **Agent 3 — Workstream C: the final close's readings refresh** — IMPL-3 — files: `tools/wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_agy_delivery_e2e.py` — complexity: M — reasoning: standard
- **Agent 4 — Workstream D: code-span text in the reader-visible line** — IMPL-4 — files: `references/finding_guard.py`, `tests/test_finding_guard.py` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 4 | 4 | L | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands are each card's own readings plus the tests that reach or read its files. Run a test by its full name, each chain cell in its own process, and never two modules in one process:
- Agent 1:
  - the source command and leads L1 and L2, each in its own invocation;
  - `tests.test_claude_models` and `tests.test_report_route_launch_margin` by name;
  - the one `tests.test_terminal_owner` test step 2 names, and `tests.test_refusal_route_census` by name;
  - each `refusal-route` cell by name, one per process;
  - then the readers its Scope names.
- Agent 2: the source command and lead L1, `tests.test_implementation_authorship`, `tests.test_signer_card_keys`, `tests.test_delegated_routing` and `tests.test_round_close.RoundCloseReportTests` by name, then the readers its Scope names.
- Agent 3:
  - the source command and leads L1 and L2;
  - `tests.test_wave_driver_2.CloseRoundTests` in each layout, one process each;
  - each agy cell by name, one per process;
  - `tests.test_refusal_route_census` and its callers by name;
  - then the readers its Scope names.
- Agent 4:
  - the source command and lead L1;
  - every class of `tests.test_finding_guard` and `tests.test_finding_guard_2` in each layout, one process per class;
  - `tests.test_report_content_contract`, `_2` and `_3` by name;
  - the corpus `check` and `open` of step 4;
  - then the readers its Scope names.
- Every agent: `python3 -m ruff format --check` and `python3 -m ruff check` over its files, `python3 -m mypy`, `python3 tools/context_budget_rerecord.py check --root .`, the `CLAUDE.md` context one-liner for each changed file, and `python3 tools/skill_payload_budget.py`.

Not in a worker: the whole suite; `tests.test_refusal_route_chain_e2e`, `tests.test_agy_delivery_e2e`, `tests.test_consumer_chain_e2e`, `tests.test_terminal_owner*`, `tests.test_wave_driver*`, `tests.test_round_close*`, `tests.test_round_evidence*`, `tests.test_lifecycle_gate_dispatch`, `tests.test_inner_redispatch`, `tests.test_skill_behaviour`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract`, `tests.test_probe_runner` and `tests.test_version_consistency`, each whole; `python3 tools/context_budget_rerecord.py apply` in any form; `./install.sh`, any consumer repository, a real `agy`, `claude` or `codex`, any read or write under `~/.gemini`, and any push or remote call. The whole-tree gate runs them.

Run every reading from the repository root under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset, as `scripts/env.sh` sets them, and `TMPDIR` outside any Git repository. If a sandbox cannot run one, it is a pending check, and the final close runs it.

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116`.
  - Every `prepare` and `close-round` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code`. `## Open at planning` names the refusal under another session.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The root is closed once, with `evidence_retention.py close`, after this package reaches `cycle_complete` and its closing outcome is committed.
- **Blocker mode** (`G-426`). Before the wave, the final close or the verifier, check whether a hotfix is in flight; while one is, start none of them.
- **The EFF first pass** (`## Open at planning`): public `resume` reads the admitted EFF replan, and `round_evidence.py repair-preflight` with every card writes the attempt context.
- Wave 1. The delegated run `c30-tr-eff-w1` is prepared with:
  - `--cards IMPL-1,IMPL-2,IMPL-3,IMPL-4`;
  - `--attempt-context` naming the preflight JSON;
  - `--decisions` carrying IMPL-4's answer;
  - `--execution-budget` naming `{"record":"docs/cycle-state/review-cycle-direct-change-20261203-1447-ledger-20261203-1556.md","feedback":"docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md","kind":"planned","cycle":0,"dispatch":"c30-tr-eff-w1"}`.

  It is closed by `close-round 1 c30-tr-eff-w1 --final`, with the same `--attempt-context`, under the integration owner that `close-round` records. If an integrator stage commits nothing, follow `## Open at planning`. If a Claude stage is interrupted, rerun the same prepared `launch.workflow.js`, the Workflow tool's resume of the same run.
- No context re-record. No recorded value moves (`## Triage notes`, choice 2). So the final close's `context` step prints `context budget: apply OK; 0 files changed`, its `commit` step has nothing of its own to land, and one final close suffices. If it prints anything else, that is a deviation, re-recorded by `CLAUDE.md`'s two-pass route before the whole-tree gate.
- Whole-tree gate. The final close's `full-gate` is the round's integrated whole-tree run, once, at the round's final integration commit, with the layout-differential lane included. Its coverage report holds `references/finding_guard.py` at 91 or more and `tools/*` at 83 or more. It runs under the host gate lock on a quiet host, with `/usr/local/opt/node@22/bin` first on `PATH`.
- Final readings. `close-round --final` runs each card's readings in its clean clone: `EFF-01`'s command four times, once per card, IMPL-1's leads L1 and L2, IMPL-2's lead L1, IMPL-3's leads L1 and L2, and IMPL-4's lead L1. Each finishes in seconds.
- Report kit. Run this round's `round_close.py report-kit` from this repository at the round's final integration commit, with the run directory `records.noindex/c30-tr-eff-w1`.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches with explicit model and effort after `protected_runtime_record.py --preflight` reads `ready`, with the same `--attempt-context`. Besides the cards' readings, it runs, read-only and in its own scratch clones or managed probe worktrees:
  - IMPL-1: the census's restored-literal probe, the cell's revert probe, and L1's docstring control;
  - IMPL-2: the altered-contract signing and L1's committed-text control;
  - IMPL-3: the agy cell's revert probe and L1's control;
  - IMPL-4: L1's plain-`x` control, the corpus `check` and `open` at the result commit against the guide base, and the guard's classes in the new layout.

  It may re-run the planner's `plan/` readings and stand-ins. Its `IV-` rows carry `Class:` and the `First found by:` clause.
- Closing outcome, at the closing verification-chain head: `/outcome-review docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md <closing verification head>`. Business-verify then reads the Goal doc's BC-1 to BC-9, with BC-8's ruling (`## Open at planning`).

## Handoff
- Source: `docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md`
- Scope: `docs/audits/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406.md#EFF-01`
- State: `planned`
- Evidence: `uncommitted`; planned at `a7371e341bce3fae5d5c2851e835351b39120d28`, where every planning reading ran. Its staged gate and plan admission ran in a shared clone of it with this guide staged, and `resume` and `repair-preflight` admitted it from a scratch commit in a second clone (`## Open at planning`)
- Next: `/start-impl docs/impl-guides/outcome-review-operator-findings-20261203-1439-toolkit-repair-20261204-0406-impl-guide-20261204-0415.md`
