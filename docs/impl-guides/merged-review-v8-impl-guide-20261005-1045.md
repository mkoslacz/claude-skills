# Implementation guide — merged review v8: the published gate, newest-model selection and the delivery follow-ups

**Toolkit version:** 15.4.1
**Source:** `docs/audits/merged-review-v8.md`, `docs/impl-guides/latest-changes-review-20261004-0902-verify-report-20261004-1951.md`, `docs/audits/tests-review-report-v2.md`, `docs/audits/operator-findings-20261005-0917-delivery-followups.md`
**Generated:** 2026-10-05T10:45:11
**Severity filter:** low
**Start profile:** default
**Acceptance sweep:** none

The first path is the presentation-only projection this guide was planned from; it is never a lifecycle or effect source. The three paths after it are the original reports it projects, in its own order. Every card binds to an original `path#ID`, never to a projection row. Guide base: `57caa9ae25351efc40fb546f9938a6d3e621647c` (branch `codex/round12-toolkit-repairs`, tree clean); `335f458c..57caa9ae` changes only `docs/`.

## Subject history and triage

**Step 1.6 — triage.** All nine source findings clear the `low` filter, and each becomes exactly one card. None is proposed for rejection, `landed` or discharge, so no `## Finding decisions` row and no operator-decisions report is owed. `docs/impl-guides/latest-changes-review-20261004-0902-verify-report-20261004-1951.md#IV-01` is carried by its original ref; the later verification-chain head `docs/impl-guides/latest-changes-review-20261004-0902-verify-report-20261005-0240.md` (`## Carried target IVs`, Card `holistic`) is carry evidence only. That head's own `Next: /impl-guide …-0240.md low` was never executed and is superseded by the operator's routing decision below (B-04 of the OP source). `python3 references/finding_guard.py open --root .` at `57caa9ae` prints `open findings: 54 / 1260`; no other open finding shares a subject with these nine (Step 1.10 adds no further `**Source:**` ref).

**Step 1.7 — attempted cycles, per subject.** An attempted cycle is one in which a card for the subject was written, executed and given an outcome while the subject stayed open.

| Subject (card) | Prior cycle | What it changed | What it emitted about the subject | Card and recorded outcome |
|---|---|---|---|---|
| IV-01 — the OP-16 replay module is red (IMPL-7) | `26943a53` (2026-10-01), direct commit | added the committed-lifecycle-corpus rule to `round_close.py observe` for non-zero iterations; the module last changed at `d5e99e77` (2026-09-27) and passed in the committed 2026-09-27 and 2026-09-28 suite logs | nothing | none — not attempted (direct commit, no card) |
| IV-01 | `latest-changes-review-20261004-0902` round 1 (`…-impl-report-20261004-1455.md`, `…-verify-report-20261004-1951.md`) | 38 paths including `tools/*.py` and `tests/*.py` (not paperwork) | Deviations prose: red at `4223b4ad` on the floor and at `a6da29e5` on `observe`, plus a reverted, uncarded `gpt-6-astra` trial; the verifier then emitted IV-01 | none — not attempted (prose and an uncarded trial) |
| IV-01 | `operator-findings-20261004-2047-protected-payload-script-path-impl-guide-20261004-2052.md#IMPL-1` and `latest-changes-review-20261004-0902-impl-guide-20261004-0953.md#IMPL-10` (repair) | `tools/context_packet.py`; `tools/protected_runtime_record.py`, `tools/protected_codex.py` — other subjects | carried IV-01 as a baseline failure and by its original ref | not attempted for this subject |
| OP-06 — Codex selection bound to exact `gpt-6-*` IDs (IMPL-5) | `8f36ee47` (2026-09-22), `eca0ba84` (2026-09-24), `71540cc2` (2026-10-04), all direct hand edits | the exact routing IDs and the Claude calibration | `71540cc2`'s message: "A durable newest-version policy is a follow-up delivery" | none — not attempted |
| OP-06 | `…-0953.md#IMPL-8` and `#IMPL-11`, `verified` in `…-verify-report-20261004-1951.md` (IMPL-8 again in `…-0240.md`) | the Codex judgment ladder — a different subject; converged | nothing | not attempted for this subject |
| OP-01 — exact-string tier honouring and pair validation (IMPL-1) | `latest-changes-review-20261004-0902` round 1, integration commit `71540cc2` | moved the advisory Claude column to Sonnet 5.5 and Fable 5.1 by hand and updated the readers that pin it | Deviations 1: "The newest-model-version policy is a separate follow-up delivery" | none — not attempted (operator-directed integration commit) |
| OP-02 — exact-membership protected floor (IMPL-2) | `…-0953.md#IMPL-8` (`verified`), `#IMPL-10` (`partial` at `…-1951`, `verified` at `…-0240`), `#IMPL-11` (`verified`) | built the exact-membership ladder for LCR-01/03/08/09/16/23/24; converged | newer-version admission was never named | not attempted for this subject |
| OP-03 — protected launch passes the listed ID (IMPL-3) | `…-0953.md#IMPL-6` and `#IMPL-11`, both `verified`; `064975c3` (2026-10-03) direct commit for the canonical-ID `final` rung arguments | the selector reader and rung command; converged | nothing | not attempted |
| OP-05 — `--launch-context` undocumented (IMPL-4) | `…-0953.md#IMPL-10` repair (`4182e2f2`, `verified` at `…-0240`) | added the producer flag | the missing documentation as a Deviation (`…-impl-report-20261005-0137.md`) and verifier Notes | none for the documentation — not attempted |
| OP-04 — no code-owned slot for gate answers in writer briefs (IMPL-6) | `ee103dad` (2026-09-26) and `18bdbcfb` (2026-09-27), direct commits | generated-bytes admission; the `## Repair feedback` slot | nothing | none — not attempted |
| OP-04 | IMPL-10 repair round (`4182e2f2`, `782cac22`, `b71cdedd`) | product and test files of another subject | Deviations 3: the 29,198 B hand-inserted brief section | the round's card was another subject — not attempted |
| CR-01 — report-content sweep cost (IMPL-8) | `operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md#IMPL-05`, `merged-review-v6-impl-guide-20260903-2234.md#IMPL-15`/`#IMPL-22`, `operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-5` | `settled_report_paths`, staged-selector gate scope, the `paths_added_before` memo, the `_2` shard split; all `verified` — converged cycles | `…-1951` recorded the 1,800 s kill as "a gate-cost observation … not carded here" | not attempted (converged cycles count zero; the later growth is this cycle's attempt) |
| CR-02 — runner bound and job count (IMPL-9) | `operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-09`, `merged-review-v7-impl-guide-20260904-1216.md#IMPL-5`, `operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-19`, round-12 `#IMPL-5`; all `verified` | created the runner, its timing log, `cpu_seconds`, the module split — converged | the `--jobs 6 --timeout 3600` envelope as a recorded deviation (`…-impl-report-20261005-0137.md`) | not attempted |

**Attempted count: 0 for every subject**, so the non-convergence gate does not fire and no ratification is recorded.

**Step 1.8 — paperwork run: 0 for every subject.** The most recent prior cycle naming each subject changed tool, test or product files. The 2026-10-05 intake commits (`3c5f31ec` specification, `cf6c9814` OP report, `57caa9ae` merged projection) are this cycle's own planning input; counting them as a cycle would make the run 1 for IV-01 and OP-06, still below the gate.

## Operator decisions (2026-10-05)

| Decision | Answer | Where this guide applies it |
|---|---|---|
| Routing (B-04 of the OP source) | One guide and one delivery for all nine refs, `IV-01` included | this guide; `## Handoff` Scope |
| Gate envelope on this host until CR-02 lands | `python3 tools/concurrent_test_run.py --depth full --jobs 6 --timeout 3600` | every card's Test baseline; the Full lane cells; integration runs before IMPL-9 lands |
| Newest-model rule | Covers Claude and Codex; a release needs no toolkit edit | IMPL-1, IMPL-2, IMPL-3, IMPL-5 (B-05 bullets with not-yet-released identifiers) |
| Floors | The judgment floor is never lowered, and IV-01's test is never exempted | IMPL-2, IMPL-3, IMPL-5, IMPL-7, IMPL-9 |
| `G-GRANTS` | A — keep the 12 exact Codex grants and `codex_grant_models()`; a newly selected Codex ID is launched after a permission approval or a four-line settings edit | IMPL-5 |
| `G-RUNG` | (b) — `rung` also hands the family alias in `arguments` for a `final` route on a `model,effort` call, `resolved` keeping the canonical pair | IMPL-3 |
| `G-ADVISORY-NOTE` | (b) if wave 1's measured growth stays within delivery's 687 B; otherwise (a) with the contradiction recorded as a deviation | IMPL-3 |
| `G-TERMINAL-LAUNCH` | (a) — the terminal owner's own launch stays out; recorded as a candidate finding | IMPL-3 |
| `G-OBSERVE` | A — resolved in the fixture (commit the copied ledger before `observe --iter 6`); the product rule is unchanged | IMPL-7 |
| `G-CEILING` | (i-b), only if the measured growth exceeds the room: a measured re-floor committed alone right after wave 1's cherry-picks | integration |
| `G-JOBS` | physical cores with a fallback that never exceeds the logical count; `--jobs` still overrides | IMPL-9 |
| `G-COMMAND` | (a) — the published command and the dispatcher argv stay byte-identical | IMPL-9 |
| `G-ACCEPT` | (b) — structural readings plus the round's whole-tree `Final tests:` run with the published command, no `TIMEOUT: killed after` line, load recorded | IMPL-9 |
| `G-MEASURE-OWNER` | (b) — the orchestrator measures serially, all agents idle, under `tools/host_gate_lock.py run --` | IMPL-8, IMPL-9 |
| `G-CAUSE-SCOPE` | (a) — narrow; a measured cause outside Files is recorded as a deviation and re-planned | IMPL-9 |
| `G-SHARDS` | (a) — all four shard paths declared as New files, each created only where a split resolves the measured cause | IMPL-9 |
| Agent 1 tier | `high` for the whole kept bundle IMPL-1..IMPL-6 (IMPL-1 is architectural; IMPL-2..IMPL-6 pay the uplift) | Execution plan wave 1 |

## Operator gates (answered 2026-10-05, before commit)

The operator answered every gate below in this session before the guide was committed: each takes its recommendation, and `G-GRANTS` takes A; the answers are the `## Operator decisions (2026-10-05)` rows above. No card waits on a decision. The table keeps the questions as asked. Each gate below was open at guide time. A card that waits on one carries `**Decision needed:**`. **Answer them before this guide is committed wherever possible.** IMPL-6 creates the code-owned decisions slot in writer briefs, so it does not exist while this round runs, and `validate_writer_call` refuses a hand-inserted brief section (OP-04, E-24/E-25). An answer given before commit is folded into its card's text and recorded in the decisions table above by the planning owner; a widening answer (`G-GRANTS` B, `G-COMMAND` b, `G-CAUSE-SCOPE` b, `G-OBSERVE` B) also widens that card's Scope and agent line before commit.

| Gate | Card | Question | Options | Recommendation | Consequence |
|---|---|---|---|---|---|
| `G-GRANTS` | IMPL-5 | How is a newly selected same-line Codex ID launched under the 12 exact `.claude/settings.json` grants (`:74-85`) that `tests/test_lightweight_contract.py` pins to `codex_grant_models()`? (the OP source's G-DECISION, Codex permission grants, guide time) | A: keep the exact grants and `codex_grant_models()`; each release needs a permission approval or a four-line settings edit per new ID. B: widen to model patterns — a permission-surface change that contradicts the pinned sandbox-order rule and the "wildcard grant … is refused" clause (`references/runtime-execution.md:631`). C: keep exact grants and add a regeneration command (still a per-release edit). | A | A: IMPL-5 stays two files and no mandatory-path bytes; a new ID can stall at a permission prompt until approved. B: `.claude/settings.json`, `tests/test_lightweight_contract.py` (a Gate reader), and probably `references/runtime-execution.md` plus `tests/test_runtime_execution_contract.py` join IMPL-5, and the permission surface widens. |
| `G-RUNG` | IMPL-3 | Does OP-03 reach the code-owned rung? `resolve_cardless_rung` hands a `final` route on a `model,effort` call `arguments.model` = the canonical ID (`tools/launch_preconditions.py:2533`, from direct commit `064975c3`), and the contract routes the protected verifier through `rung` (`references/runtime-execution.md:814-827`). | (a) change only the contract sentence and preflight admission; (b) also make `rung` hand the family alias in `arguments` for that route, `resolved` keeping the canonical pair. | (b) | (a): an orchestrator following the contract's own cardless rule keeps launching the listed ID, so OP-03's production leg stays unowned (Step 3). (b): IMPL-3 changes `tools/launch_preconditions.py` and two pinned rung tests; every cardless `final` launch on a `model,effort` call then passes the alias, not only the protected verifier. |
| `G-ADVISORY-NOTE` | IMPL-3 | Does IMPL-3 reword the advisory note at `references/runtime-execution.md:868-869` ("Use its ID below or pin `ANTHROPIC_DEFAULT_OPUS_MODEL`; check the opus alias and native record against it")? | (a) leave it; (b) reword it near byte-neutrally, outside the parsed table rows and with no backticked `claude-*` ID | (b) if the wave-1 measured growth stays within delivery's 687 B; otherwise (a) with the contradiction recorded as a deviation | (b) spends bytes of the shared 687 B. (a) leaves two contradictory instructions in one mandatory-path file. |
| `G-TERMINAL-LAUNCH` | IMPL-3 | Does OP-03 also cover the terminal owner's own protected Claude launch (`_resolved_pair` → `_claude_argv '--model <canonical>'`, `round_evidence.launch_pair`, exact `native_pair != pair` at `tools/terminal_owner.py:1542`)? OP-03's Area does not name it. | (a) keep it out and record it as a candidate finding; (b) widen IMPL-3 to launch it by alias | (a) | (a): after a release the terminal owner keeps launching the listed ID (its exact floor is satisfied, so it is not blocked). (b): a scope change that also loosens the `DECLARED_MODEL_IS_AN_ALIAS` path OP-01 keeps. |
| `G-OBSERVE` | IMPL-7 | Where is IV-01's second cause resolved? With the floor fixed, the module is expected to reach `observe: an observation is read only from a lifecycle corpus identical to HEAD`, because the fixture writes a copied ledger under `docs/plumbrule/impl-guides/` and observes it before committing it (`tests/test_asystent_historical_op16.py:441-502`; rule from `26943a53`). | A: in the fixture — commit the copy before `observe --iter 6`. B: in the product — let `observe` admit its own uncommitted `--ledger` (weakens `_require_committed_lifecycle_corpus`). (Leaving it out is excluded: IV-01 requires the whole module green and "the fix must name and resolve that cause too".) | A | A: IMPL-7 stays one test file. B: `tools/round_close.py` and its test modules join IMPL-7 and a lifecycle guard is loosened. |
| `G-CEILING` | integration (wave 1 close, wave 4) | If the measured growth of `references/runtime-execution.md` (IMPL-3, IMPL-4) takes the delivery maximum past 238,181 B (687 B of real room under the 1.10 floor), how is it handled? (the OP source's G-DECISION, delivery ceiling, guide time). The source asks for the re-floor "in its own commit before the growing commits", but the last round measured that `round_close.py integrate` refuses any commit between a wave base and its cherry-picks (`docs/impl-guides/latest-changes-review-20261004-0902-impl-report-20261004-1455.md`, Deviations 1). | (i-a) approve a re-floor committed alone before wave 1 launches, sized from the cards' declared growth (literally before the growth, but an estimate); (i-b) approve a measured re-floor committed alone immediately after wave 1's cherry-picks, before any other commit, with pass one of the re-record run through `context_budget_rerecord.apply(root, since=<wave-1 base>, allow_pending_provenance=True)` as the last round recorded; (ii) trim the added prose to fit; (iii) stop at wave 1's close for a fresh decision | (i-b), only if the measurement exceeds the room | (i-a): satisfies the source's ordering but may over- or under-size the ceiling. (i-b): one extra integration commit and the recorded pass-one route; meaning is not trimmed. (ii): risks dropping a required clause of OP-03/OP-05. (iii): the round pauses at wave 1's close. |
| `G-JOBS` | IMPL-9 | What does `default_jobs()` return? | keep `os.cpu_count()` (12 here); physical cores (6 here) with a fallback that never exceeds the logical count; a declared cap | physical cores, with `--jobs` still overriding | keep: the 12-job run at `323cd245` killed three modules. physical: platform code plus a fallback. cap: a host-specific literal. Treating the job count as the whole remedy, without the per-module cut or split, narrows CR-02 and needs an explicit answer. |
| `G-COMMAND` | IMPL-9 | Does the published gate command (CLAUDE.md, AGENTS.md, README.md) and the dispatcher's `python-integration` argv change? | (a) no — decided defaults live in the runner; (b) publish flags in all copies, the workflow, `_PYTHON_BLOCK` and their pins; (c) publish the interim envelope (raises the bound, so CR-02 never closes) | (a) | (a): no document or dispatcher bytes move, and CR-02's verbatim reading keeps measuring the published gate. (b): `CLAUDE.md`, `AGENTS.md`, `README.md`, `.github/workflows/tests.yml`, `tools/lifecycle_gate_dispatch.py` and `tests/test_falsifiable_card_contract.py` (a Gate reader) join IMPL-9. |
| `G-ACCEPT` | IMPL-9 | CR-02 names no acceptance threshold. Which reading accepts IMPL-9? | (a) structural readings only; (b) (a) plus the round's whole-tree `Final tests:` run with the published command as `G-COMMAND` leaves it and `ASYSTENT_REPRO_ROOT` set, printing no `TIMEOUT: killed after` line, with load recorded; (c) a per-module seconds ceiling (forbidden by impl-guide) | (b) | (a) can verify IMPL-9 while the published gate still times out. (b) stays load-sensitive, so a failure is read with its load before it is called a regression. |
| `G-MEASURE-OWNER` | IMPL-9 (and IMPL-8's evidence run) | Who runs the per-test measurements, and when? | (a) the writer in its sandbox during wave 3; (b) the orchestrator or operator, serially, all agents idle, under `tools/host_gate_lock.py run --`; (c) reuse the host-local timing log | (b) | (a) risks the host freeze and may lack the Asystent clone. (b) costs about an hour of serial host time. (c) has per-module rows only and cannot name a per-test cause. |
| `G-CAUSE-SCOPE` | IMPL-9 | Is a measured cause outside IMPL-9's Files in scope (shared fixture modules such as `launch_fixture`, `codex_runtime_fixture`, or production code)? | (a) narrow — cut or split within Files, record any outside cause as a deviation; (b) add the named fixture modules now; (c) production-code speed too | (a) | (a) may leave a module near the bound until a later card; a split by `TestCase` stays available. (b) widens ownership onto files sibling cards change. (c) collides with every OP card's production files. |
| `G-SHARDS` | IMPL-9 | How does IMPL-9 declare `_2` shards whose need only its own measurement decides? | (a) declare all four shard paths as New files, each created only where a split resolves the measured cause; (b) declare none and re-plan any split; (c) split IMPL-9 into a measurement card and a later cut card | (a) | (a) keeps one card; a declared New file that is never created must not be read as a defect. (b) costs a round per split. (c) adds a card and a round but makes the cut card's Files exact. |

## Requirement trace

| Card | Sources | Production caller and owner | Observable | Integration owner |
|---|---|---|---|---|
| IMPL-1 | `OP-01` | `wave_driver.py prepare` (declares the canonical ID, hands the harness the alias) → `tier_honouring.py check` → `compare`; `prepare --operator-pair` → `_operator_pair`/`_pair_rungs`; `launch_preconditions.py rung` → `resolve_cardless_rung` → `_calibrated_rungs`. Owner: IMPL-1 (Agent 1). | OP-01's reading flips `newer_same_family`, `wave1_shape`, `operator_pair_newer`, `cardless_newer`; its controls keep their values | orchestrator (wave 1 `tier_honouring.py check`; wave 4 whole-tree run) |
| IMPL-2 | `OP-02` | `protected_runtime_record.py --preflight` → `preflight_launch` → `_admit_judgment_pair`; `produce_record` → `_require_judgment_floor`; terminal collect → `_launched_pair_allowed`. Owner: IMPL-2, through IMPL-1's reader. | OP-02's reading flips `newer_opus`, `newer_fable`, `next_major_opus` to `(1, 1, 1)` | orchestrator |
| IMPL-3 | `OP-03` | protected verifier launch instruction (`references/runtime-execution.md`) → `rung` (under `G-RUNG` b) → Workflow `agent()` with the alias → `--preflight` → `_admit_judgment_pair`; native record → `produce_record` → `_require_judgment_floor`. Owner: IMPL-3. | OP-03's reading flips `opus_alias`, `fable_alias` to 1; a recorded protected launch shows an alias selector admitted with a canonical native model (independent verifier) | orchestrator; independent verifier for the live launch |
| IMPL-4 | `OP-05` | the documented producer invocations in `references/runtime-execution.md` `### Protected dispatch payload` and `impl-verify/SKILL.md` `## FRESH SESSION REQUIREMENT` → `protected_runtime_record.py --launch-context`. Owner: IMPL-4. | OP-05's reading prints `2 / 2` | orchestrator (context re-record) |
| IMPL-5 | `OP-06` | `codex_wave.py`, `codex_native.py`, `round_evidence.py` (`:2301`, `:2850`), `wave_driver.py` (`:939`), the probe and cardless rungs, `protected_codex.protected_pair` and `terminal_owner._launch_floor_pairs` → `resolve_codex_pair`/`judgment_pairs_at_or_above`. Owner: IMPL-5; callers unchanged. | OP-06's reading flips `newer_sol`, `newer_sol_native`, `newer_luna`, `newer_astra`, `protected_floor`; its controls keep their values | orchestrator |
| IMPL-6 | `OP-04` | `wave_driver.py prepare --decisions` → `render_brief` → `writer_dispatch` → `round_evidence.py declare` → `validate_writer_call`; `codex_wave.py --decisions` → `_read_prompts`; `prepare --native-capabilities` → `start-native`. Owner: IMPL-6. | OP-04's reading prints `in=0`, `out` refused by name, a token count ≥ 1 | orchestrator |
| IMPL-7 | `IV-01` | `tests/test_asystent_historical_op16.py` → `protected_codex.launch` → `protected_pair` (floor) → `codex_thread.main`; then `round_close.py observe`. Owner: IMPL-7 (fixture only). | IV-01's reading prints `Ran 2 tests` / `OK` | orchestrator (whole-tree run with `ASYSTENT_REPRO_ROOT`) |
| IMPL-8 | `CR-01` | the published gate and the `markdown-report-reader` staged gate → `tests.test_report_content_contract_2`'s three sweeps → `direct_protected_admission_corpus_errors` / `bound_dispatch_report_errors`. Owner: IMPL-8. | the counting reading prints `corpus_derivations: 1`, `admission_validations: 2`; CR-01's reading recorded as evidence | orchestrator (quiet-host evidence run, wave 4) |
| IMPL-9 | `CR-02` | `python3 tools/concurrent_test_run.py` (published gate) and the dispatcher's `python-integration` gate → `default_jobs`, `MODULE_TIMEOUT_SECONDS`, the four named modules. Owner: IMPL-9. | the `G-ACCEPT` reading; CR-02's reading recorded as evidence | orchestrator (`Final tests:` run, wave 4) |

## Cards

### IMPL-1: One Claude family/version reader for tier honouring and the launch-pair validators

**Source:** docs/audits/operator-findings-20261005-0917-delivery-followups.md#OP-01
**Severity/Priority:** medium
**Workstream:** A — Model selection, protected admission and writer briefs
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** 4700 tests across 94 modules; `python3 tools/concurrent_test_run.py --depth full --jobs 6 --timeout 3600`; measured at `335f458cb62e5719d43dea87c67ccecff495f94b` with ASYSTENT_REPRO_ROOT on a frozen asystent-2 clone at 97efea1a, exit 1 — the only failing record is IV-01's tests.test_asystent_historical_op16 test. Modules: unmeasured.

#### Context

Tier reason: this card's own triage names an architectural change. It creates the shared Claude family/version reader that IMPL-2 and IMPL-3 call and must not re-implement (`## New Patterns This Guide Introduces`). No recorded failed attempt exists; the shared mechanism alone selects `high`.

Agreement between a declared and a launched model is exact string equality today: `tools/tier_honouring.py:964` `compare` marks a mismatch when `(declared.model, declared.effort) != (record.model, record.effort)`. `wave_driver.prepare` declares the advisory column's canonical ID but hands the harness the alias (`harness_alias`, `tools/wave_driver.py:466`), so when the alias resolves to a newer model of the same family the wave gate exits 1 — the reading's `wave1_shape` key reproduces it. The pair validators place only exactly listed models: `_pair_rungs` (`tools/wave_driver.py:1660`), `_operator_pair` (`:1681`) and the cardless rung's `_calibrated_rungs` (`tools/launch_preconditions.py:2346`). `advisory_model_takes_no_effort` (`tools/launch_preconditions.py:2126`) matches the model exactly. The Claude ID grammar has three unshared parsers: `_claude_arm`'s `-\d{8}` snapshot rule (`tools/launch_preconditions.py:451`), `harness_alias`'s line token, and `CANONICAL_CLAUDE_MODEL_ID` in `tools/round_evidence.py:2231`, whose optional minor group swallows a dated tail — the `older_dated_snapshot` control below.

Scope derivation: the source's Area cell names `tier_honouring`, `wave_driver` and `launch_preconditions`, so all three tool paths are owned. Test modules that name these tool paths but assert prose or fixtures rather than their bytes are not owned and stay green at integration: `tests/test_continuous_mode_contract.py`, `tests/test_codex_wave.py` (owned by IMPL-6), `tests/test_runtime_execution_contract.py`, `tests/test_skill_behaviour.py` and `tests/test_report_content_contract.py`. `round_evidence.py`'s `DECLARED_MODEL_IS_AN_ALIAS` regex is out of scope by the source's own Execution preview; it is a boolean shape check that orders no version. `round_evidence.writer_launch_pair` also calls `advisory_model_takes_no_effort` (`tools/round_evidence.py:2497-2500`), so a newer effortless Haiku becomes admissible there with no edit to that file.

#### Reading at guide time

`python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from datetime import datetime,UTC;from tools import tier_honouring as t,wave_driver as w,launch_preconditions as lp;P=[t.PlanAgent('Agent A',1,('IMPL-1',),'standard','default','standard')];D=lambda m:t.Declaration(None,datetime(2026,10,4,10,tzinfo=UTC),(t.DeclaredResolution('Agent A','a.jsonl','claude-code','standard','default',m,'xhigh',None),),'claude-code');L=lambda m:t.LaunchRecord(Path('a.jsonl'),'claude-code',('IMPL-1',),None,m,'xhigh','2026-10-04T10:05:00Z');v=lambda d,l:t.compare(P,[L(l)],D(d)).exit_code;C=lp.advisory_claude_column(lp.RUNTIME_EXECUTION_CONTRACT.read_text());r=lambda m:len(lp._calibrated_rungs(C,t.PROFILE_WORDS,m,'xhigh'));exec('def op(s):\n try: return w._operator_pair(s,Path.cwd())[:2]\n except w.WaveDriverError: return 0');print({'newer_same_family':v('claude-sonnet-5-5','claude-sonnet-5-6'),'wave1_shape':v('claude-sonnet-5','claude-sonnet-5-5'),'equal':v('claude-sonnet-5-5','claude-sonnet-5-5'),'older_same_family':v('claude-sonnet-5-5','claude-sonnet-5'),'older_dated_snapshot':v('claude-sonnet-4-6','claude-sonnet-4-20250514'),'other_family':v('claude-sonnet-5-5','claude-opus-5-5'),'operator_pair_newer':op('claude-sonnet-5-6:xhigh=r'),'operator_pair_older':op('claude-sonnet-5:xhigh=r'),'cardless_listed':r('claude-sonnet-5-5'),'cardless_newer':r('claude-sonnet-5-6'),'cardless_older':r('claude-sonnet-5')})"` — run from the toolkit root. Boundary: in-process calls of the real `compare`, `_operator_pair` and `_calibrated_rungs` on synthetic plan, declaration and launch records; the `tier_honouring.py check` CLI reaches the same `compare`. Negative controls executed at emission, which must keep their values: `older_same_family` (declared `claude-sonnet-5-5`, launched `claude-sonnet-5`) → 1, `other_family` → 1, `older_dated_snapshot` (declared `claude-sonnet-4-6`, launched `claude-sonnet-4-20250514`) → 1, `operator_pair_older` → 0, `cardless_older` → 0.

Value at emission: At `335f458c`: `{'newer_same_family': 1, 'wave1_shape': 1, 'equal': 0, 'older_same_family': 1, 'older_dated_snapshot': 1, 'other_family': 1, 'operator_pair_newer': 0, 'operator_pair_older': 0, 'cardless_listed': 1, 'cardless_newer': 0, 'cardless_older': 0}`. Target: `newer_same_family` 0, `wave1_shape` 0 and `equal` 0; `older_same_family`, `older_dated_snapshot` and `other_family` 1; `operator_pair_newer` `('claude-sonnet-5-6', 'xhigh')`, `operator_pair_older` 0; `cardless_newer` equal to `cardless_listed` (1), `cardless_older` 0.

Owned paths this reading executes in process: `tools/tier_honouring.py` (`compare`), `tools/wave_driver.py` (`_operator_pair`) and `tools/launch_preconditions.py` (`advisory_claude_column`, `_calibrated_rungs`). Re-run by the planning owner at `57caa9ae`: identical to the value at emission. Key check: `newer_same_family`, `wave1_shape`, `operator_pair_newer` and `cardless_newer` move under the steps below; `older_same_family`, `older_dated_snapshot`, `other_family`, `operator_pair_older` and `cardless_older` are the source's declared negative controls and keep their values.

#### What to do

1. Add one Claude family/version reader in `tools/launch_preconditions.py`, beside `advisory_claude_column`.
   - Grammar: `claude-<line>-<major>[-<minor>][-<YYYYMMDD>]`. Family: the `<line>` token, lowercase letters only. Version: `(major, minor)` compared as integers; a missing minor orders as 0.
   - An 8-digit final component is always the dated snapshot (`_claude_arm`'s rule), never a minor, and it does not order versions.
   - Anything else parses as no identity: an alias, `claude-3-5-sonnet-…`, a Codex ID, a suffixed ID.
   - Expose the parse and one "at or above" predicate (same family, version ≥ the listed minimum). Make `harness_alias` derive its token from this reader rather than a second split.
2. Make every Claude agreement site read a listed or declared model as its family minimum through that predicate: `tier_honouring.compare` (`:964`); `_pair_rungs` and `_operator_pair` in `tools/wave_driver.py`; `_calibrated_rungs` and `advisory_model_takes_no_effort` in `tools/launch_preconditions.py`. At every site:
   - effort equality stays required;
   - an exactly equal pair still agrees on any runtime, so Codex rows and fixture models are untouched;
   - a string outside the grammar agrees only when exactly equal;
   - a newer launch of an arm the table marks effortless (Haiku) agrees only with no recorded effort.
3. Document in `judgment_pairs_at_or_above`'s docstring that its Claude pairs are listed family minimums read through the reader, so IMPL-2 and IMPL-3 apply the predicate without a second parser.
4. Keep unchanged: the entry points and signatures the reading calls; `_collapse_mismatches`/`_colliding` on launched pairs; declarations, which keep the listed canonical ID; and `round_evidence.py`'s alias refusal. Add no model list, alias table or catalogue.

Follow the pattern in: `_claude_arm` (`tools/launch_preconditions.py:451`) and `advisory_claude_column`'s one-parser comment (`:411-416`).

#### Scope
- Files: `tools/launch_preconditions.py`, `tools/tier_honouring.py`, `tools/wave_driver.py`, `tests/test_launch_preconditions.py`, `tests/test_tier_honouring.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-01's reading prints its target: `newer_same_family` 0, `wave1_shape` 0 and `equal` 0; `older_same_family`, `older_dated_snapshot` and `other_family` 1; `operator_pair_newer` `('claude-sonnet-5-6', 'xhigh')` and `operator_pair_older` 0; `cardless_newer` equal to `cardless_listed` (1) and `cardless_older` 0.
- [ ] A launched model of the declared family agrees at an equal or newer version **and with the declared effort**; an older version, another family, another effort, or a string outside the canonical grammar still mismatches. Known counterexample: declared `claude-sonnet-4-6`, launched `claude-sonnet-4-20250514` is a MISMATCH — the 8-digit tail is a snapshot, not minor 20250514.
- [ ] Both operator-pair validators and the cardless rung place a newer same-family pair where its listed minimum is placed: `_pair_rungs(toolkit, 'claude-opus-5-6', 'max') == _pair_rungs(toolkit, 'claude-opus-5-5', 'max')` (test).
- [ ] B-05: a not-yet-released identifier (`claude-sonnet-5-6`, `claude-opus-6`) agrees and is placed with no edit to any file, fixture or table (tests use those identifiers).
- [ ] One reader serves every caller: a mutation that turns the reader's version comparison into equality reddens at least one test in each of `tests/test_tier_honouring.py`, `tests/test_wave_driver.py` and `tests/test_launch_preconditions.py`; this card's diff adds no second snapshot rule or version split.
- [ ] No model list, alias table or catalogue is added, and `round_evidence.writer_launch_pair` still raises `DECLARED_MODEL_IS_AN_ALIAS` for `sonnet`.
- [ ] `tests.test_tier_honouring`, `tests.test_wave_driver`, `tests.test_launch_preconditions`, `tests.test_codex_wave` and `tests.test_codex_native_flow` stay green in the integrated whole-tree run (Codex rows use exactly equal pairs).
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes (envelope `python3 tools/concurrent_test_run.py --depth full --jobs 6 --timeout 3600` until IMPL-9 lands)

#### Edge cases
- An exactly equal pair agrees even when neither string parses (`gpt-6-sol`/`ultra` against itself), so no Codex honouring row flips.
- `claude-opus-6` is at or above `claude-opus-5-5` (missing minor orders as 0); `claude-sonnet-5` is below `claude-sonnet-5-5`; `claude-opus-5-10` is above `claude-opus-5-9` (integer, not string, order).
- Declared `claude-haiku-4-5-20251001` with no effort agrees with launched `claude-haiku-4-6` with no effort; launched `claude-haiku-4-6`/`low` mismatches; launched `claude-haiku-4`/no effort reads `half-pair`.
- `_operator_pair` refuses by name and returns nothing for `sonnet:xhigh=r` (alias), `claude-sonnet-5:xhigh=r` (older) and `claude-sonnet-5-6:max=r` (an effort no Sonnet arm lists).
- `claude-sonnet-5-5[1m]` and `claude-3-5-sonnet-20241022` parse as no identity, so they mismatch any declared model they do not equal exactly.

#### Test scenarios
- **Unit:** the reader parses `claude-sonnet-4-20250514` as `('sonnet', (4, 0), '20250514')` and returns no identity for `sonnet`, `gpt-6-sol` and `claude-3-5-sonnet-20241022`; `compare` over the reading's six declared-to-launched pairs returns exit codes `0,0,0,1,1,1` in the reading's order; `_calibrated_rungs` over the live column returns `['standard/default']` for `claude-sonnet-5-6`/`xhigh` and `[]` for `claude-sonnet-5`/`xhigh`.
- **Integration:** on a wave1-shaped record set declaring `claude-sonnet-5-5`/`xhigh` and launching `claude-sonnet-5-6`/`xhigh`, `python3 tools/tier_honouring.py check` exits 0 with `agree=2 mismatch=0`, and exits 1 with launched `claude-sonnet-5`/`xhigh`; `wave_driver.py prepare --operator-pair claude-sonnet-5-6:xhigh=REASON` declares `claude-sonnet-5-6` and hands the harness `sonnet`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2, IMPL-3, IMPL-5, IMPL-6, IMPL-7, IMPL-9 — IMPL-2 and IMPL-3 call this reader; IMPL-5 and IMPL-6 share its files; IMPL-7 and IMPL-9 execute or measure code it rewrites.

### IMPL-2: Admit a newer same-family Claude pair at the protected judgment floor

**Source:** docs/audits/operator-findings-20261005-0917-delivery-followups.md#OP-02
**Severity/Priority:** medium
**Workstream:** A — Model selection, protected admission and writer briefs
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** 4700 tests across 94 modules; `python3 tools/concurrent_test_run.py --depth full --jobs 6 --timeout 3600`; measured at `335f458cb62e5719d43dea87c67ccecff495f94b` with ASYSTENT_REPRO_ROOT on a frozen asystent-2 clone at 97efea1a, exit 1 — the only failing record is IV-01's tests.test_asystent_historical_op16 test. Modules: unmeasured.

#### Context

Tier: `standard` on its own merits; carried at `high` because Agent 1 is a knowingly kept bundle (`## Execution plan`, wave 1), and this card pays the uplift.

The protected judgment floor admits a Claude pair only by exact membership in `judgment_pairs_at_or_above`'s list (`tools/launch_preconditions.py:643`), at three sites: new admission `_require_judgment_floor` (`tools/protected_runtime_record.py:2112`, membership at `:2177`), preflight `_admit_judgment_pair` (`:900`, membership at `:987`) and the terminal owner's retained read `_launched_pair_allowed` (`tools/terminal_owner.py:658`). A newer Opus or Fable at a listed effort is refused at all three as below the floor, so the first protected launch after a release blocks protected verification until someone edits the table. Within each listed pair the effort belongs to its arm: measured by the planning owner at `57caa9ae`, `judgment_pairs_at_or_above('claude-code', ('high', 'default'), …)` returns `[('claude-opus-5-5', 'max'), ('claude-fable-5-1', 'xhigh'), ('claude-fable-5-1', 'high')]`.

Scope derivation: the Area cell names `protected_runtime_record` and `terminal_owner`; both tool paths are owned. This card's tests for `_launched_pair_allowed` live in `tests/test_protected_runtime_record.py`, not in `tests/test_terminal_owner.py`: that module imports `tests/test_round_close.py` at module scope, which IMPL-9 owns in wave 3, so owning it here would be a relation-1 import edge an earlier wave cannot satisfy (`cross_owner_import_relation_defects`). No existing row of `tests/test_terminal_owner.py` changes its expected value under the family-minimum predicate (`test_a_retained_owner_is_read_at_its_original_floor`'s Claude rows stay `True`/`False` as written). Modules that name `tools/protected_runtime_record.py` without asserting its bytes — `tests/test_asystent_historical_op16.py` (IMPL-7), `tests/test_full_measurements_contract.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_report_content_contract_2.py` (IMPL-8) — are not owned. The Codex site `protected_codex.protected_pair` is not edited (OP-02's Required outcome; OP-06 is IMPL-5).

#### Reading at guide time

`python3 -c "import sys;sys.path.insert(0,'.');from types import SimpleNamespace as S;from tools import protected_runtime_record as p,terminal_owner as o;C,R,Q,M,E,X='claude-code','runtime','parameters','model','effort','execution_runtime';T=lambda m,e:int(o._launched_pair_allowed({X:C},S(terminal_package_context=S(start_profile='default')),(m,e)));exec('def adm(m,e):\n try:\n  p._require_judgment_floor(C,m,e,{});a=1\n except p.ProtectedAdmissionError: a=0\n try:\n  p._admit_judgment_pair({R:C,Q:{M:m,E:e}},{X:C});b=1\n except (p.JudgmentRefusal,p.ProtectedAdmissionError): b=0\n return (a,b,T(m,e))');print({k:adm(*v) for k,v in {'listed':('claude-opus-5-5','max'),'newer_opus':('claude-opus-5-6','max'),'newer_fable':('claude-fable-5-2','high'),'next_major_opus':('claude-opus-6','max'),'older_opus':('claude-opus-5','max'),'family_not_on_floor':('claude-sonnet-5-6','xhigh'),'effort_not_listed':('claude-opus-5-6','low')}.items()})"` — run from the toolkit root. Boundary: in-process calls with an empty launch context (runtime floor) and synthetic call and terminal metadata; `protected_runtime_record.py --preflight`, `produce_record` and the terminal owner reach these same functions. Negative controls executed at emission, which must stay `(0, 0, 0)`: `older_opus` (`claude-opus-5/max`), `family_not_on_floor` (`claude-sonnet-5-6/xhigh`) and `effort_not_listed` (`claude-opus-5-6/low`).

Value at emission: At `335f458c`: `{'listed': (1, 1, 1), 'newer_opus': (0, 0, 0), 'newer_fable': (0, 0, 0), 'next_major_opus': (0, 0, 0), 'older_opus': (0, 0, 0), 'family_not_on_floor': (0, 0, 0), 'effort_not_listed': (0, 0, 0)}`. Target: `listed`, `newer_opus`, `newer_fable` and `next_major_opus` `(1, 1, 1)`; `older_opus`, `family_not_on_floor` and `effort_not_listed` `(0, 0, 0)`.

Owned paths this reading executes in process: `tools/protected_runtime_record.py` (`_require_judgment_floor`, `_admit_judgment_pair`) and `tools/terminal_owner.py` (`_launched_pair_allowed`). Re-run by the planning owner at `57caa9ae`: identical. Key check: `newer_opus`, `newer_fable` and `next_major_opus` move; `listed` stays `(1, 1, 1)`; `older_opus`, `family_not_on_floor` and `effort_not_listed` are the declared negative controls and stay `(0, 0, 0)`.

#### What to do

1. For `claude-code` only, replace exact membership with IMPL-1's predicate at `_admit_judgment_pair`, `_require_judgment_floor` and `_launched_pair_allowed`: a canonical pair is admitted when some listed `(model, effort)` pair at or above the floor has the pair's family, a listed version at or below the pair's version, and an effort equal to the pair's effort. One arm's effort never admits another family.
2. Make `_admit_judgment_pair`'s refusal coordinate (`:992-994`) read the same predicate: a floor-family pair at an unlisted effort reports `accepted_effort`; any other pair reports `accepted_model`.
3. Word the Claude refusal messages so each listed pair reads as a family minimum. The Codex branch keeps exact membership and its refusal text byte-for-byte.
4. Leave unchanged: `JUDGMENT_LADDER`, the floor's tier/profile mapping, `_judgment_floor`, `protected_codex.protected_pair`, the envelope-pair equality checks (`:940`, `:2146-2150`), and `tools/launch_preconditions.py` (IMPL-1's file).

Follow the pattern in: the existing `allowed` derivation at each site; only the membership test changes.

#### Scope
- Files: `tools/protected_runtime_record.py`, `tools/terminal_owner.py`, `tests/test_protected_runtime_record.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-02's reading prints its target: `listed`, `newer_opus`, `newer_fable` and `next_major_opus` `(1, 1, 1)`; `older_opus`, `family_not_on_floor` and `effort_not_listed` `(0, 0, 0)`.
- [ ] At the three Claude sites a canonical pair is admitted only when its model has the family of a floor-listed arm, an equal or newer version, **and an effort that arm lists**; an older version, a family not on the floor, or an unlisted effort stays refused, and the three sites share IMPL-1's reader with no parse of their own.
- [ ] The floor is not lowered and its tier/profile mapping is unchanged. Known counterexample (test): under a launch context judged `high` (floor `high/default`), `claude-opus-5-6`/`xhigh` is refused although `xhigh` is listed for Fable at that floor.
- [ ] Codex pairs are unchanged: `tools/protected_codex.py` is byte-unchanged by this card, and a Codex `gpt-6-sol`/`ultra` new admission at `high/promoted` still refuses with today's exact message `… expected one of gpt-6-astra/ultra` (`tests/test_protected_runtime_record.py:1322-1325`).
- [ ] B-05: `claude-opus-5-6`, `claude-fable-5-2` and `claude-opus-6` are admitted at all three sites with no toolkit edit (tests use those identifiers).
- [ ] `tests/test_terminal_owner.py` is byte-unchanged by this card; `tests.test_protected_runtime_record` and `tests.test_terminal_owner` stay green in the integrated whole-tree run.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes

#### Edge cases
- A retained owner launched on `claude-fable-5`/`xhigh` still reads `False` in `_launched_pair_allowed`: `(5, 0)` is below Fable's listed `(5, 1)`.
- `claude-opus-5-6`/`low` refuses with coordinate `accepted_effort`; `claude-sonnet-5-6`/`xhigh` refuses with `accepted_model`.
- An envelope naming `claude-opus-5-5`/`max` still refuses a native `claude-opus-5-6`/`max` at new admission as "differs from its launch envelope pair"; the envelope check stays exact.
- `accepted-model` on Claude stays unjudged as before (`tests/test_protected_runtime_record.py:1316`); the alias case is IMPL-3's.

#### Test scenarios
- **Unit** (`tests/test_protected_runtime_record.py`): at the runtime floor the three functions admit `claude-opus-5-6`/`max`, `claude-fable-5-2`/`high` and `claude-opus-6`/`max` and refuse `claude-opus-5`/`max`, `claude-sonnet-5-6`/`xhigh` and `claude-opus-5-6`/`low`; with a `required_reasoning_tier: high` context they refuse `claude-opus-5-6`/`xhigh` and admit `claude-fable-5-2`/`xhigh`.
- **Integration:** `python3 tools/protected_runtime_record.py --runtime claude --native <claude-opus-5-6/max record> --state <state> --launch-context <high-judged context>` exits 0; the same command with a `claude-opus-5-6`/`xhigh` record exits 1, naming the `high/default` floor in family-minimum form.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-3, IMPL-6, IMPL-7, IMPL-8, IMPL-9 — IMPL-3 extends these sites; IMPL-6's, IMPL-7's and IMPL-8's tests import `tools/protected_runtime_record.py`; IMPL-9 measures modules that execute it.

### IMPL-3: Let the protected Claude launch pass the family alias and floor the native canonical ID

**Source:** docs/audits/operator-findings-20261005-0917-delivery-followups.md#OP-03
**Severity/Priority:** medium
**Workstream:** A — Model selection, protected admission and writer briefs
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_runtime_execution_contract.py`, `tests/test_goal_loop_contract.py`
**Test baseline:** 4700 tests across 94 modules; `python3 tools/concurrent_test_run.py --depth full --jobs 6 --timeout 3600`; measured at `335f458cb62e5719d43dea87c67ccecff495f94b` with ASYSTENT_REPRO_ROOT on a frozen asystent-2 clone at 97efea1a, exit 1 — the only failing record is IV-01's tests.test_asystent_historical_op16 test. Modules: unmeasured.

#### Context
**Operator decisions (2026-10-05):** `G-RUNG` (b) — `rung` also hands the family alias; `G-ADVISORY-NOTE` (b) if wave 1's measured growth fits delivery's 687 B, else (a) with a recorded deviation; `G-TERMINAL-LAUNCH` (a) — the terminal owner's own launch stays out and is recorded as a candidate finding.


Tier: `standard` on its own merits; carried at `high` in Agent 1's kept bundle, paying the uplift.

Preflight's `_admit_judgment_pair` (`tools/protected_runtime_record.py:900-995`) admits only the table's exact canonical ID as the call's model selector and refuses the family alias the harness resolves to the newest model, so the protected inventory passes `claude-opus-5-5` to Workflow `agent()` and judgment keeps running the superseded model after a release. The code-owned rung reproduces it: `resolve_cardless_rung` hands a `final` route on a `model,effort` call `arguments.model = arm.model`, the canonical ID (`tools/launch_preconditions.py:2533`), and the contract tells orchestrators to resolve every cardless agent, the protected verifier included, through `rung` (`references/runtime-execution.md:814-827`). New admission returns early for a Claude model not starting with `claude-` (`:2151-2152`); measured by the planning owner at `57caa9ae`, `_require_judgment_floor('claude-code', 'opus', 'max', {})` returns `None` — the bypass the source's Execution preview forbids for an alias-selected call. The protected verifier launch instruction is `references/runtime-execution.md:427-432`.

Scope derivation: the Area cell names `protected_runtime_record` and `references/runtime-execution.md`; both are owned. `tests/test_runtime_execution_contract.py` pins the `:427-432` sentences and `tests/test_goal_loop_contract.py` pins `## Protected independent admission` fragments, so both are owned and are this card's Gate readers. `tools/launch_preconditions.py` and `tests/test_launch_preconditions.py` are owned for `G-RUNG`'s recommended answer and change only under it (the second pins the rung value at `:1280` and `:1304`). Modules left unowned because they assert other sections or only comments: `tests/test_full_measurements_contract.py` (`### Code-owned capability preflight`, kept byte-identical), `tests/test_round_close.py:6106` (slices up to that heading, kept), `tests/test_skill_behaviour.py` (integration re-record), and the carrier sweeps named in the DoD. The documented CLAUDE.md conventions bullet "leaving a non-`claude-*` Claude identifier unjudged" becomes slightly broad after step 2 (family tokens are refused); the CLAUDE.md bullet is out of scope (P6), so the implementation report states the narrowing.

#### Reading at guide time

`python3 -c "import sys;sys.path.insert(0,'.');from tools import protected_runtime_record as p;C,R,Q,M,E,X='claude-code','runtime','parameters','model','effort','execution_runtime';exec('def pre(m,e):\n try:\n  p._admit_judgment_pair({R:C,Q:{M:m,E:e}},{X:C});return 1\n except (p.JudgmentRefusal,p.ProtectedAdmissionError): return 0');print({k:pre(*v) for k,v in {'canonical_listed':('claude-opus-5-5','max'),'opus_alias':('opus','max'),'fable_alias':('fable','xhigh'),'alias_not_on_floor':('sonnet','xhigh'),'alias_unlisted_effort':('opus','low'),'unknown_alias':('mythos','xhigh')}.items()})"` — run from the toolkit root. Boundary: an in-process call with a synthetic launch call and context at the runtime floor and no envelope; `protected_runtime_record.py --preflight` reaches it through `preflight_launch`. Negative controls executed at emission, which must stay 0: `alias_not_on_floor` (`sonnet`/`xhigh`), `alias_unlisted_effort` (`opus`/`low`) and `unknown_alias` (`mythos`/`xhigh`).

Value at emission: At `335f458c`: `{'canonical_listed': 1, 'opus_alias': 0, 'fable_alias': 0, 'alias_not_on_floor': 0, 'alias_unlisted_effort': 0, 'unknown_alias': 0}`. Target: `canonical_listed`, `opus_alias` and `fable_alias` 1; `alias_not_on_floor`, `alias_unlisted_effort` and `unknown_alias` 0.

Owned path this reading executes in process: `tools/protected_runtime_record.py` (`_admit_judgment_pair`). Re-run by the planning owner at `57caa9ae`: identical. Key check: `opus_alias` and `fable_alias` move; `canonical_listed` stays 1; `alias_not_on_floor`, `alias_unlisted_effort` and `unknown_alias` are the declared negative controls and stay 0.

#### What to do

1. In `_admit_judgment_pair`, for `claude-code` only, admit a model selector equal to the family token of a floor-listed arm at an effort that arm lists. Read the token from IMPL-1's reader, never a typed alias list. An alias of a family not on the floor, an unlisted effort, an unknown token or a differently cased token stays refused.
2. In `_require_judgment_floor`, keep new admission flooring the native record's canonical ID under IMPL-2's predicate, and narrow the early return at `:2151-2152` so a native model equal to a floor family token (`opus`) is refused as non-canonical evidence instead of passing unjudged. Any other non-`claude-*` string stays unjudged as documented.
3. Add one sentence to `references/runtime-execution.md` beside the `:427` launch instruction: the Claude protected launch passes the family alias plus an explicit effort, the listed version is the family minimum, and admission floors the native record's canonical ID. The sentence names no `claude-*` ID and no model/effort pair (E-54), and no `protected_runtime_record.py` with `--state`, `--dispatch-calls` or `--native`, which would move IMPL-4's count. Under `G-ADVISORY-NOTE` (b), reword `:868-869` near byte-neutrally so it no longer says to use the ID.
4. Under `G-RUNG` (b): make `resolve_cardless_rung` hand the family alias in `arguments.model` for a `final` route on a `model,effort` call, `resolved` keeping the canonical pair, and update the two tests that pin the canonical value.
5. Leave unchanged: writers (they already launch by alias), `round_evidence.py`'s alias refusal for declared models, the terminal owner's own launch (unless `G-TERMINAL-LAUNCH` is answered (b)), and the advisory table rows that `advisory_claude_column` and `_advisory_codex_routes` parse.

Follow the pattern in: `_admit_judgment_pair`'s existing `allowed` derivation, and `ROUND_DELIVERY_CONTRACT_CLAUSES`' collapsed-substring readers for the contract sentence.

#### Scope
- Files: `tools/protected_runtime_record.py`, `tools/launch_preconditions.py`, `references/runtime-execution.md`, `tests/test_protected_runtime_record.py`, `tests/test_launch_preconditions.py`, `tests/test_runtime_execution_contract.py`, `tests/test_goal_loop_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-03's reading prints its target: `canonical_listed`, `opus_alias` and `fable_alias` 1; `alias_not_on_floor`, `alias_unlisted_effort` and `unknown_alias` 0.
- [ ] Preflight admits a model selector equal to the family token of a floor-listed arm **at an effort that arm lists**, and new admission then floors the native record's canonical ID under IMPL-2's predicate. Integration test: preflight is `ready` for `opus`/`max`; `produce_record` then admits native `claude-opus-5-6`/`max` under the same launch context and refuses native `claude-opus-5`/`max`.
- [ ] The early return is not a bypass: native model `opus`/`max` on `claude-code` raises `ProtectedAdmissionError`, while `accepted-model` stays unjudged.
- [ ] The protected verifier launch instruction names the family alias plus an explicit effort as the Claude selector and hardcodes no model/effort pair; `advisory_claude_column(text)`, `_advisory_codex_routes(text)` and `codex_grant_models()` return the same values before and after this card, the `### Delegated Codex CLI calibration` section is byte-identical, and no added line contains a backticked `claude-`/`gpt-` token or the text `Luna at`.
- [ ] Under `G-RUNG` (b): `python3 tools/launch_preconditions.py rung --task-class "semantic review" --selectors model,effort` prints `arguments` `{"model": "opus", "effort": "xhigh"}` and `resolved` `{"model": "claude-opus-5-5", "effort": "xhigh"}`, and `preflight_launch` admits that `arguments` pair. Under (a): `tools/launch_preconditions.py` and `tests/test_launch_preconditions.py` are unchanged by this card.
- [ ] B-05: once IMPL-2 has landed, a release such as `claude-opus-5-6` runs and is admitted with no toolkit change.
- [ ] Corpus-sweep obligation (live carrier scan `active_instruction_markdown(tracked_markdown_records())` lists `references/runtime-execution.md`): `tests.test_runtime_execution_contract` (one-home, probe-route, managed-route and clone-route sweeps), `tests.test_lightweight_contract`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract` and `tests.test_review_cycle_change_brief_contract` stay green; any new sentence telling the reader to run, use or invoke `tools/protected_runtime_record.py` writes `<resolved-toolkit>/tools/…`, so `tests.test_lifecycle_gate_dispatch`'s recipe sweep keeps its residue.
- [ ] This card's own net growth of `references/runtime-execution.md` is recorded in the implementation report for the wave-1 context check.
- [ ] `tests.test_protected_runtime_record`, `tests.test_runtime_execution_contract`, `tests.test_goal_loop_contract` and `tests.test_full_measurements_contract` stay green in the integrated whole-tree run.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes

#### Edge cases
- `Opus`/`max` (capitalised) is refused: the token must equal the reader's lowercase family.
- An envelope naming `claude-opus-5-5`/`max` with a call selecting `opus`/`max` refuses "differs from envelope pair"; nothing translates an alias, and an alias-selected launch context names no envelope model.
- `sonnet`/`xhigh` stays refused at every judgment floor: Sonnet is listed only at `standard/default`, which `JUDGMENT_LADDER` excludes.
- A client that resolves `opus` below the listed minimum is refused by name at new admission as an older version — fail-closed, never a silent downgrade.
- Not testable in-suite, and why: a recorded protected Claude launch showing an alias selector admitted with a canonical native model needs a live harness launch; the independent verifier reads it when its own launch runs on Claude.

#### Test scenarios
- **Unit:** `_admit_judgment_pair` with `opus`/`max` and `fable`/`xhigh` at the runtime floor returns without raising; `sonnet`/`xhigh`, `opus`/`low`, `mythos`/`xhigh` and `Opus`/`max` raise `JudgmentRefusal`; `_require_judgment_floor('claude-code', 'opus', 'max', {})` raises `ProtectedAdmissionError`.
- **Integration:** `preflight_launch` over an inventory whose selected call carries `{"model": "opus", "effort": "max"}` returns `status: ready`; `produce_record` with native `claude-opus-5-6`/`max` returns a record whose `verifier_resolved_model` is `claude-opus-5-6`; a contract reader in `tests/test_runtime_execution_contract.py`, declared `@assertion_subject(PROSE_CONTRACT_SUBJECT)`, reddens when the alias sentence is deleted.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2
- Blocks: IMPL-4, IMPL-5, IMPL-6, IMPL-7, IMPL-8, IMPL-9 — IMPL-4 shares `references/runtime-execution.md` and counts its paragraphs; IMPL-5 and IMPL-6 read that file's final text; IMPL-7 and IMPL-8 execute `tools/protected_runtime_record.py`; IMPL-9 measures modules that do.

### IMPL-4: Name `--launch-context` at every documented protected-admission producer invocation

**Source:** docs/audits/operator-findings-20261005-0917-delivery-followups.md#OP-05
**Severity/Priority:** medium
**Workstream:** A — Model selection, protected admission and writer briefs
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_runtime_execution_contract.py`, `tests/test_goal_loop_contract.py`
**Test baseline:** 4700 tests across 94 modules; `python3 tools/concurrent_test_run.py --depth full --jobs 6 --timeout 3600`; measured at `335f458cb62e5719d43dea87c67ccecff495f94b` with ASYSTENT_REPRO_ROOT on a frozen asystent-2 clone at 97efea1a, exit 1 — the only failing record is IV-01's tests.test_asystent_historical_op16 test. Modules: unmeasured.

#### Context

Tier: `standard` on its own merits (documentation, but verification-related admission, so never below `standard`); carried at `high` in Agent 1's kept bundle, paying the uplift. It runs after IMPL-3 in the same agent because both edit `references/runtime-execution.md` and this card's reading counts paragraphs IMPL-3's sentence sits beside.

IMPL-10 of the previous round added the producer's `--launch-context` flag (`4182e2f2`; `tools/protected_runtime_record.py:2497-2503`). Two documented producer invocations omit it: the `references/runtime-execution.md` `### Protected dispatch payload` paragraph (`:315-343`, whose sentence at `:338` names `tools/protected_runtime_record.py --dispatch-calls <calls.json>`) and `impl-verify/SKILL.md` `## FRESH SESSION REQUIREMENT` (`:70-77`, ending "…`protected_runtime_record.py --state`; no writer row or verifier coordinate is hand-authored."). Without the flag the CLI floors a new admission against an empty context: a Claude pair meets only the runtime floor `standard/promoted`, and impl-verify's bare `--state` form on Codex exits 1 with "new Codex admission names no catalogue". `ROUND_DELIVERY_CONTRACT_CLAUSES` (`tests/test_runtime_execution_contract.py:826-842`) pins the impl-verify clause as a whitespace-collapsed substring; no test pins the `:338` sentence.

Scope derivation: the Area cell names both files; both are owned. `tests/test_runtime_execution_contract.py` (the impl-verify clause and the `FRESH SESSION` section at `:7337-7339`) and `tests/test_goal_loop_contract.py` (both files' protected-admission fragments) assert bytes of the edited sections and are owned. Left unowned because they assert other sections, a fixed commit or a fixture string: `tests/test_artifact_roots.py`, `tests/test_full_measurements_contract.py`, `tests/test_lightweight_contract.py` (impl-verify `:449`), `tests/test_report_content_contract.py:9705`, `tests/test_report_content_contract_2.py:5903` (`git show` at a fixed boundary) and `tests/test_skill_behaviour.py` (integration re-record). Producer code (P7), the preflight `execution_context` example (P5), the CLAUDE.md bullet (P6) and `references/judgment-routing.md` are out of scope by the source.

#### Reading at guide time

`python3 -c "import re;R=[p for f,hs in (('references/runtime-execution.md',('### Code-owned capability preflight','### Protected dispatch payload','### Direct protected-admission record')),('impl-verify/SKILL.md',('## FRESH SESSION REQUIREMENT',))) for t in [open(f).read()] for h in hs for p in re.split(r'\n#{2,3} ',t.split('\n'+h+'\n',1)[1],maxsplit=1)[0].split('\n\n') if 'protected_runtime_record.py' in p and any(re.search('--'+k+r'\b',p) for k in ('state','dispatch-calls','native'))];print(sum('--launch-context' in p for p in R),'/',len(R))"` — run from the toolkit root; a renamed or removed heading raises IndexError (fail-closed); proxy: a substring `--launch-context` inside each blank-line-delimited paragraph of the four named sections that names protected_runtime_record.py together with --state, --dispatch-calls or --native, with the sections cut at heading text; negative control: a copy adding protected_runtime_record.py --state <s> --launch-context <ctx.json> only under `## Orchestrating runtime and execution runtime` (runtime-execution.md) and `## MUTATION-PROBE WORKSPACE` (impl-verify/SKILL.md) → 0 / 2; positive control: a copy adding --launch-context <launch-context.json> to both counted paragraphs → 2 / 2; all three executed at emission

Value at emission: `0 / 2` (exit 0) at `335f458c`. The counted paragraphs are `runtime-execution.md` L315-343 and `impl-verify/SKILL.md` L70-77. Target: `m / n` with `m == n` and `n >= 2`.

Re-run by the planning owner at `57caa9ae`: `0 / 2`. Key check: `m` moves to `n`; `n` stays at least 2.

#### What to do

1. In `references/runtime-execution.md` `### Protected dispatch payload`, make the `:338` producer sentence name `--launch-context <launch-context.json>` (the same launch context `context_packet.py protected-payload --context` reads), and say that without the flag a Claude pair meets only the runtime floor and that a Codex run needs the flag or a `--dispatch-calls` row carrying `catalogue`. Keep it in the same paragraph; name the executable `<resolved-toolkit>/tools/protected_runtime_record.py` whenever the sentence carries an execution verb.
2. In `impl-verify/SKILL.md` `## FRESH SESSION REQUIREMENT`, append one sentence after the pinned "…is hand-authored." clause, inside the same paragraph, naming the full new-admission producer form with `--launch-context`. Do not edit inside the pinned clause; if you must, update `ROUND_DELIVERY_CONTRACT_CLAUSES` in this card.
3. Hardcode no model/effort pair and no `claude-*`/`gpt-*` ID (E-54); confine this card's edit of `references/runtime-execution.md` to the `### Protected dispatch payload` section.
4. Add a contract reader in `tests/test_runtime_execution_contract.py`, declared `@assertion_subject(PROSE_CONTRACT_SUBJECT)`, asserting that each producer-invocation paragraph of the four named sections names `--launch-context` and reddening by section name when the flag is removed from either paragraph.

Follow the pattern in: `ROUND_DELIVERY_CONTRACT_CLAUSES`' collapsed-substring reading.

#### Scope
- Files: `references/runtime-execution.md`, `impl-verify/SKILL.md`, `tests/test_runtime_execution_contract.py`, `tests/test_goal_loop_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-05's reading prints `m / n` with `m == n` and `n >= 2` (expected `2 / 2`); its negative-control copy still prints `0 / 2` and its positive control `2 / 2`.
- [ ] Every producer-invocation paragraph in the four named sections names `--launch-context` **and the launch context it takes**, without hardcoding model/effort pairs. Counted cases: both units (the runtime-execution paragraph and the impl-verify paragraph) name it; two producer forms inside one paragraph (`--dispatch-calls`, and `--state` with `--native`) count once and are both covered; a paragraph naming the flag twice counts once (dedup control); the `--preflight` and `--validate` forms owe no flag (excluded input); the source's negative control is the known counterexample.
- [ ] The runtime-execution sentence states that without the flag a Claude pair meets only the runtime floor, and that a Codex run needs the flag or a `--dispatch-calls` row carrying `catalogue`.
- [ ] `ROUND_DELIVERY_CONTRACT_CLAUSES`' impl-verify clause still matches unchanged, unless this card updates the pin itself.
- [ ] This card's diff of `references/runtime-execution.md` touches only `### Protected dispatch payload`; the advisory table rows and `### Delegated Codex CLI calibration` are byte-identical, so IMPL-1's, IMPL-2's and IMPL-5's readings read unchanged inputs; no added line contains `Luna at` or a backticked `claude-`/`gpt-` token.
- [ ] Corpus-sweep obligation (live carrier scan lists both files): `tests.test_lightweight_contract` (including the skill-file sweeps over `impl-verify/SKILL.md`), `tests.test_runtime_execution_contract`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract` and `tests.test_review_cycle_change_brief_contract` stay green; `tests.test_lifecycle_gate_dispatch`'s tracked-recipe sweep gains no unresolved `tools/protected_runtime_record.py` recipe.
- [ ] This card's own net growth of both files is recorded in the implementation report; `start-impl/SKILL.md` gains 0 bytes; `python3 tools/skill_payload_budget.py` exits 0.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes

#### Edge cases
- The appended impl-verify sentence sits in the same blank-line-delimited paragraph as the pinned clause, so `n` stays 2; a new paragraph would raise `n` to 3 and must then also name the flag.
- No heading in the four sections is renamed: the reading raises `IndexError` on a renamed heading (fail-closed), and `tests/test_round_close.py:6106` slices at `### Code-owned capability preflight`.
- The added text carries no legacy-form `docs/audits/` or `docs/impl-guides/` path, so the legacy-path fingerprint of `impl-verify/SKILL.md` is unchanged.
- An execution verb before a backticked `tools/protected_runtime_record.py` makes a recipe, which must carry `<resolved-toolkit>/`.

#### Test scenarios
- **Unit:** the new contract reader returns no defect on the edited tree; on an in-memory copy with `--launch-context` deleted from the impl-verify paragraph it returns a defect naming `## FRESH SESSION REQUIREMENT`.
- **Integration:** OP-05's reading prints `2 / 2` on the integrated tree; the documented impl-verify producer form on a Codex fixture with a launch context carrying `catalogue` no longer exits 1 with "names no catalogue" (existing producer tests, `tests/test_protected_runtime_record.py:1313-1466`).

#### Dependencies
- Blocked by: IMPL-3
- Blocks: IMPL-5, IMPL-6, IMPL-7, IMPL-9 — IMPL-5's and IMPL-6's tests and IMPL-7's module read `references/runtime-execution.md`'s final text; IMPL-9 measures modules that read it.

### IMPL-5: Select the newest same-line Codex model the live catalogue offers, through one reader

**Source:** docs/audits/operator-findings-20261005-0917-delivery-followups.md#OP-06
**Severity/Priority:** medium
**Workstream:** A — Model selection, protected admission and writer briefs
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** 4700 tests across 94 modules; `python3 tools/concurrent_test_run.py --depth full --jobs 6 --timeout 3600`; measured at `335f458cb62e5719d43dea87c67ccecff495f94b` with ASYSTENT_REPRO_ROOT on a frozen asystent-2 clone at 97efea1a, exit 1 — the only failing record is IV-01's tests.test_asystent_historical_op16 test. Modules: unmeasured.

#### Context
**Operator decision (2026-10-05):** `G-GRANTS` A — the 12 exact Codex grants and `codex_grant_models()` stay; this card does not edit `.claude/settings.json`.


Tier: `standard` on its own merits; carried at `high` in Agent 1's kept bundle, paying the uplift. It runs after IMPL-3 and IMPL-4 in the same agent because its reading and its binding read `references/runtime-execution.md`, which they rewrite.

Every Codex model choice goes through `resolve_codex_pair` (`tools/launch_preconditions.py:560-640`). It picks the advisory arm's model from `_advisory_codex_routes` (`:347`); `_calibration_model_id` (`:326-344`) binds each display name (Sol, Luna, Astra) to the one backticked `gpt-6-*` identifier in the delegated calibration text (`references/runtime-execution.md:885`), restricted to the `gpt-6` family prefix and an equal last token. It then accepts only the catalogue row equal to that string — on the CLI `model/list` at `:624` and on native capabilities at `:602`. `judgment_pairs_at_or_above` (`:643`) builds each Codex rung as the one pair this resolver returns, so `protected_codex.protected_pair` and `terminal_owner._launch_floor_pairs` inherit the binding. `codex_grant_models()` (`:533-557`) returns the catalogue default plus the table's IDs, the source of the 12 exact grants. `codex_preflight` (`:796-825`) validates availability of an already-resolved pair and is not a second selection.

Trap the planning owner measured at `57caa9ae`: `lp._calibration_model_ids(lp.RUNTIME_EXECUTION_CONTRACT.read_text())` prints `('gpt-6-astra', 'gpt-5.6-sol', 'gpt-5.6-terra', 'gpt-5.6-luna', 'gpt-5.5', 'gpt-5.4-mini', 'gpt-5.3-codex-spark', 'gpt-6-sol', 'gpt-6-luna')`, because the historical catalogue sentence sits in the same section. Dropping the `gpt-6` family restriction from the minimum binding would bind Terra to `gpt-5.6-terra` (so `unknown_line` would read `gpt-7-terra`) and give Sol and Luna two candidate minimums each. Selection may cross families (`gpt-7-astra`); the binding of the minimum may not.

Scope derivation: the Area cell names `tools/launch_preconditions.py`, `tools/protected_codex.py` and `tools/terminal_owner.py`. Only the first changes: the other two reach the reader through `judgment_pairs_at_or_above` and take its choice unchanged, and the Recommendation says "every caller inherits it from that one reader". They are named in this card's Scope and owned by Agent 1's line so that a needed change there is visible, never a silent widening; a change to either is a plan deviation to raise. `tests/test_launch_preconditions.py` is the behaviour home; `tests/test_skill_behaviour.py` asserts only that the contract cites the tool. The delegated calibration's "The current target identifiers are …" sentence is not reworded: it is the binding's input, `DELEGATED_CATALOGUE_CLAUSES` pins it (`tests/test_runtime_execution_contract.py:681-693`), and the source says OP-06 "needs no contract prose for its acceptance". Because the protected floor's ladder is unchanged and each Codex rung is the one pair `resolve_codex_pair` returns, the floor admits only the newest offered Astra-line ID.

#### Reading at guide time

``python3 -c "import sys;sys.path.insert(0,'.');from tools import launch_preconditions as lp;T=lp.RUNTIME_EXECUTION_CONTRACT.read_text();U=T.replace('Luna at','Terra at');V='cli';L=['gpt-6-astra','gpt-6-sol','gpt-6-luna','gpt-reserve','gpt-5.6-sol','gpt-5.6-terra','gpt-5.6-luna','gpt-5.5','codex-auto-review'];K=lambda ids:{'data':[{'model':m,'supportedReasoningEfforts':[{'reasoningEffort':'high'}]} for m in ids],'nextCursor':None};N=lambda ids:{'schema':'codex-native-capabilities-v1','models':{m:['high'] for m in ids}};exec('def r(t,p,c,x=T,tr=V):\n try:\n  m,e=lp.resolve_codex_pair(t,p,c,transport=tr,contract=x);return m\n except lp.DelegatedPairUnresolved: return 0');F=lambda ids:sorted(m for m,e in lp.judgment_pairs_at_or_above('codex',('high','promoted'),T,catalogue=K(ids)));print({'live_sol':r('high','default',K(L)),'newer_sol':r('high','default',K(L+['gpt-6.1-sol'])),'newer_sol_native':r('high','default',N(L+['gpt-6.1-sol']),tr='native'),'newer_luna':r('standard','default',K(L+['gpt-6.1-luna'])),'newer_astra':r('high','promoted',K(L+['gpt-7-astra'])),'older_only':r('high','default',K(['gpt-5.6-sol','gpt-5.6-luna','gpt-5.5'])),'other_line_only':r('high','default',K(['gpt-7-terra','gpt-reserve','codex-auto-review'])),'variant_suffix':r('high','default',K(L+['gpt-7-sol-mini'])),'unknown_line':r('economy','default',K(L+['gpt-7-terra']),U),'protected_floor':F(L+['gpt-6.1-sol','gpt-7-astra'])})"`` — run from the toolkit root. Boundary: in-process calls of the real `resolve_codex_pair` and `judgment_pairs_at_or_above` against the shipped `references/runtime-execution.md`; `unknown_line` renames the table's Luna arms to Terra in memory, a line the calibration lists no identifier for, and resolves the `economy` route. `tools/codex_wave.py`, `tools/codex_native.py`, `round_evidence.py`, the probe and cardless rungs, `protected_codex.protected_pair` and the terminal owner reach these same functions. Negative controls executed at emission, which must keep their values: `live_sol` → `gpt-6-sol` (with `gpt-5.6-sol` offered beside it), `older_only` → 0, `other_line_only` → 0, `variant_suffix` (`gpt-7-sol-mini` offered) → `gpt-6-sol`, `unknown_line` → 0, and `protected_floor` lists no ID outside the Astra line.

Value at emission: At `335f458c`: `{'live_sol': 'gpt-6-sol', 'newer_sol': 'gpt-6-sol', 'newer_sol_native': 'gpt-6-sol', 'newer_luna': 'gpt-6-luna', 'newer_astra': 'gpt-6-astra', 'older_only': 0, 'other_line_only': 0, 'variant_suffix': 'gpt-6-sol', 'unknown_line': 0, 'protected_floor': ['gpt-6-astra']}`. Target: `newer_sol` and `newer_sol_native` `gpt-6.1-sol`, `newer_luna` `gpt-6.1-luna` and `newer_astra` `gpt-7-astra`; `live_sol` and `variant_suffix` `gpt-6-sol`; `older_only`, `other_line_only` and `unknown_line` 0; `protected_floor` contains `gpt-7-astra` and lists no ID outside the Astra line.

Owned path this reading executes in process: `tools/launch_preconditions.py` (`resolve_codex_pair`, `judgment_pairs_at_or_above`). Re-run by the planning owner at `57caa9ae`: identical. Key check: `newer_sol`, `newer_sol_native`, `newer_luna`, `newer_astra` and `protected_floor` move; `live_sol`, `older_only`, `other_line_only`, `variant_suffix` and `unknown_line` are the source's declared negative controls and keep their values.

#### What to do

1. Add one Codex line/version reader in `tools/launch_preconditions.py`, beside `_calibration_model_id` and separate from IMPL-1's Claude reader. An identifier is `gpt-<version>-<line>` with a dotted numeric version and exactly one line token; the version orders numerically by component. The identifier the delegated calibration binds to each display name becomes that line's minimum, and the minimum binding keeps today's `gpt-6` family restriction (see the trap above).
2. In `resolve_codex_pair`, on the CLI `model/list` and on the native capabilities catalogue alike, select the highest-version catalogue identifier of the routed line at or above that minimum; read its strongest accepted effort exactly as today; keep the named `DelegatedPairUnresolved` refusal when none qualifies. Never select an older version, another line, an identifier outside the grammar (`gpt-7-sol-mini`, `gpt-reserve`), a line the calibration lists no identifier for, or an identifier the catalogue does not offer.
3. Leave every caller unchanged. Leave `JUDGMENT_LADDER`, the independent-judgment table, `resolve_judgment_route` and the tier/profile ladder untouched, so high/promoted still admits only the Astra line. `codex_preflight` stays the exact availability check of the resolved pair, and `codex_grant_models()` keeps returning the table's calibrated identifiers.
4. Touch `.claude/settings.json` only as the `G-GRANTS` answer directs (under A, not at all). Do not reword the delegated calibration's "current target identifiers" sentence.
5. Add tests in `tests/test_launch_preconditions.py` for every reading key, including the declared controls, on both transports and through `judgment_pairs_at_or_above`.

Follow the pattern in: `_calibration_model_id`'s family/suffix binding for the grammar, and `judgment_pairs_at_or_above`'s single-ladder rule for the floor. Add no model list, alias table or catalogue copy.

#### Scope
- Files: `tools/launch_preconditions.py`, `tests/test_launch_preconditions.py`
- New files: none
- Dependencies: none
- Named by the source and left unchanged (owned by Agent 1's line, see Context): `tools/protected_codex.py`, `tools/terminal_owner.py`

#### Definition of Done
- [ ] OP-06's reading prints: `newer_sol` and `newer_sol_native` `gpt-6.1-sol`, `newer_luna` `gpt-6.1-luna` and `newer_astra` `gpt-7-astra`; `live_sol` and `variant_suffix` `gpt-6-sol`; `older_only`, `other_line_only` and `unknown_line` 0; `protected_floor` contains `gpt-7-astra` and lists no ID outside the Astra line.
- [ ] Each of the following is a test that the resolver never selects, on both transports: an older version; another line; an identifier outside the grammar (`gpt-7-sol-mini`, `gpt-reserve`); a line the calibration lists no identifier for; an identifier the catalogue does not offer. When no catalogue identifier qualifies, the refusal stays a named `DelegatedPairUnresolved`.
- [ ] The version orders numerically by component: a catalogue offering `gpt-6.9-sol` and `gpt-6.10-sol` selects `gpt-6.10-sol`, and `gpt-5.6-sol` < `gpt-6-sol` < `gpt-6.1-sol` < `gpt-7-sol` (test).
- [ ] Every caller inherits the choice from one reader: under `G-GRANTS` A, this card changes no `tools/*.py` other than `tools/launch_preconditions.py`, and the reading's CLI and native keys both move.
- [ ] The protected Codex judgment floor is not lowered: high/promoted admits only the Astra line, and a Sol-line pair at any version is refused by `protected_pair` (test). `python3 -c "import sys;sys.path.insert(0,'.');from tools import launch_preconditions as lp;print(lp.resolve_judgment_route('codex','high','default'), lp.JUDGMENT_LADDER)"` printed `('high', 'promoted') (('standard', 'promoted'), ('high', 'default'), ('high', 'promoted'))` at `57caa9ae` and prints the same after this card.
- [ ] `python3 -c "import sys;sys.path.insert(0,'.');from tools import launch_preconditions as lp;print(lp.codex_grant_models())"` printed `('gpt-6-astra', 'gpt-6-sol', 'gpt-6-luna')` at `57caa9ae` and prints the same after this card under `G-GRANTS` A.
- [ ] This card adds no model list, alias table or catalogue copy to the toolkit.
- [ ] `tests.test_launch_preconditions`, `tests.test_codex_wave`, `tests.test_codex_native_flow`, `tests.test_round_evidence`, `tests.test_terminal_owner`, `tests.test_protected_codex_flow` and `tests.test_lightweight_contract` stay green in the integrated whole-tree run; IV-01's test turns green through IMPL-7's own repair, never through a lower Codex floor.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes

#### Edge cases
- `gpt-5.6-sol` offered beside `gpt-6-sol` resolves `gpt-6-sol` (`live_sol`); `gpt-7-sol-mini` offered beside `gpt-6-sol` resolves `gpt-6-sol` (`variant_suffix`, a further token after the line).
- A catalogue offering only `gpt-5.6-sol`, `gpt-5.6-luna` and `gpt-5.5` refuses a `high`/`default` route with a named error (`older_only`), never a fallback to an older Sol.
- A table whose Luna arms are renamed to Terra refuses the `economy` route even when `gpt-7-terra` is offered (`unknown_line`), although the historical catalogue sentence names `gpt-5.6-terra`.
- On native transport, the selected identifier's effort is the last entry of its native effort list, exactly as today (`newer_sol_native`).
- `codex_preflight` refuses a supplied identifier the catalogue does not offer with `DELEGATED_MODEL_UNREACHABLE`; it never substitutes the newest offered ID.
- With `gpt-6-astra` and `gpt-7-astra` both offered, the protected floor admits `gpt-7-astra` only, so an explicit protected launch pinned to `gpt-6-astra` is refused; a launch whose pair is derived through the floor (IMPL-7) is unaffected.
- A retained terminal owner launched at `gpt-6-astra` is still read at its original floor over its retained catalogue (`test_a_retained_owner_is_read_at_its_original_floor` stays green).

#### Test scenarios
- **Unit** (`tests/test_launch_preconditions.py`): one test per reading key, including the declared controls, each building a synthetic CLI `model/list` and native catalogue from today's nine IDs plus one added ID and asserting the exact selected identifier or the named refusal; one test for the component-numeric order (`6.9` vs `6.10`); one test that `judgment_pairs_at_or_above('codex', ('high', 'promoted'), …)` lists only Astra-line IDs when `gpt-6.1-sol` and `gpt-7-astra` are both offered.
- **Integration:** `resolve_codex_pair` reads the shipped `references/runtime-execution.md` and selects `gpt-6.1-sol` for `high`/`default` from a catalogue that offers it; the callers' modules (`tests.test_codex_wave`, `tests.test_codex_native_flow`, `tests.test_round_evidence`, `tests.test_terminal_owner`, `tests.test_protected_codex_flow`) are read green in the integrated run.

#### Dependencies
- Blocked by: IMPL-1, IMPL-3, IMPL-4
- Blocks: IMPL-6, IMPL-7, IMPL-9 — IMPL-6's `tests/test_codex_wave.py` imports `tools/launch_preconditions.py` and `tests/test_launch_preconditions.py`; IMPL-7's floor pair is defined through this resolver; IMPL-9 measures modules that execute it.

### IMPL-6: Render operator decisions and approved criteria into generated writer briefs through one code-owned slot

**Source:** docs/audits/operator-findings-20261005-0917-delivery-followups.md#OP-04
**Severity/Priority:** medium
**Workstream:** A — Model selection, protected admission and writer briefs
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** 4700 tests across 94 modules; `python3 tools/concurrent_test_run.py --depth full --jobs 6 --timeout 3600`; measured at `335f458cb62e5719d43dea87c67ccecff495f94b` with ASYSTENT_REPRO_ROOT on a frozen asystent-2 clone at 97efea1a, exit 1 — the only failing record is IV-01's tests.test_asystent_historical_op16 test. Modules: unmeasured.

#### Context

Tier: `standard` on its own merits (no other card depends on the slot this round); carried at `high` in Agent 1's kept bundle, paying the uplift. It runs last in Agent 1: it shares `tools/wave_driver.py` and `tests/test_wave_driver.py` with IMPL-1, and its `tests/test_codex_wave.py` imports `tools/launch_preconditions.py`, `tools/protected_runtime_record.py` and `tools/tier_honouring.py`, which IMPL-1, IMPL-2, IMPL-3 and IMPL-5 rewrite.

`start-impl/SKILL.md:191-199` requires a wave to launch with the planning owner's approved criteria and the operator gate's answers, and `:239` requires "Use generated `writer_dispatch` unchanged", so the generated brief is the only legal carrier — and it has no slot. `render_brief` (`tools/wave_driver.py:629-784`) and `prepare` (`:846-1187`, parser `:1560-1600`) take no decisions input. `validate_writer_call` (`:523-626`) re-renders the brief, refuses any byte difference and any `writer_dispatch` key set other than `{base, brief, test_scope}` (`:535-540`); it runs inside `round_evidence.py declare` (`tools/round_evidence.py:2947-2972`) and `codex_wave._read_prompts` (`tools/codex_wave.py:292-334`). `tools/codex_wave.py` (parser `:1330-1389`) has no such input either. The precedent is the code-rendered `## Repair feedback` section (`tools/wave_driver.py:702-712`) plus `prepare`'s existing JSON launch inputs (E-34).

Scope derivation: the Area cell names `tools/wave_driver.py`, `tools/codex_wave.py` and `tools/round_evidence.py`. `round_evidence.py` is named in this Scope and owned by Agent 1's line but left unchanged: `declare` already passes the whole call, `writer_dispatch` included, to `validate_writer_call`, so it admits decision-bearing bytes with no edit; editing it would pull in its ten naming test modules, among them IMPL-7's. `tests/test_inner_redispatch.py` (the `#### Hunt dispatch` labels) and `tests/test_round_close.py` (the ledger-init sentence at `references/execution-cost-controls.md:29-31`) assert bytes of that reference outside `## Writer test scope`, the only section this card edits, so they are not owned and stay green at integration; `tests/test_round_close.py` is IMPL-9's file. `references/execution-cost-controls.md` is reached by no context-budget family, so no recorded figure moves.

#### Reading at guide time

`d=$(mktemp -d); G=docs/impl-guides/latest-changes-review-20261004-0902-impl-guide-20261004-0953.md; B=323cd2458c77247e2c0a5604ea6c8535ce5bdcfd; printf '{"IMPL-10":["I1: A (probe-7f3a)"]}' >"$d/in.json"; printf '{"IMPL-9":["I1: A (probe-7f3a)"]}' >"$d/out.json"; python3 tools/wave_driver.py prepare "$G" 2 "$B" --cards IMPL-10 --records-root "$d" --run-id in --decisions "$d/in.json" >/dev/null; echo "in=$?"; python3 tools/wave_driver.py prepare "$G" 2 "$B" --cards IMPL-10 --records-root "$d" --run-id out --decisions "$d/out.json" >/dev/null; echo "out=$?"; grep -c probe-7f3a "$d/in/briefs/agent1-workstream-C.brief.txt"` — run from the toolkit root; proxy: a substring count of the fixture's unique token probe-7f3a anywhere in the generated brief, while the two exit statuses are exact; negative control: the brief that prepare renders for the same guide, wave, base and --cards IMPL-10 without --decisions → 0 (executed at emission at 335f458c: exit 0, brief sha256 4d8690d0…, count 0)

Value at emission: At `335f458c`: `in=2` and `out=2`, each with `wave_driver.py: error: unrecognized arguments: --decisions <path>`. No `in` brief is written, so `grep` exits 2 (file absent). Target: `in=0`; `out` non-zero, with a named refusal of `IMPL-9` as outside the selected cards and no brief written; and a count of at least 1.

Classification: manual reading — the cell starts with `d=$(mktemp -d)`; the independent verifier runs it from the toolkit root and reads the three printed lines and the `out` run's stderr. Owned path it executes: `tools/wave_driver.py`. Key check: `in` and the token count move. `out` does not move by itself — `main()` returns 2 for every `WaveDriverError` (`tools/wave_driver.py:1773-1780`), and argparse's refusal at emission was also 2 — so the DoD adds a reading this card does move: the `out` run's refusal text and the absence of its brief.

#### What to do

1. In `tools/wave_driver.py`, add one reader for a decisions input: a JSON object mapping a card ID to an ordered, non-empty list of non-empty one-line strings (A-06; operator decisions and approved criteria share the shape). Refuse a malformed input by name as `WAVE_DRIVER_DECISIONS`; refuse a key outside the wave, naming it as outside wave N; refuse a key in the wave but outside `--cards`, naming it as outside the selected cards. Check the wave first, and refuse in `prepare` before anything is written under `--records-root` (before the `run_dir`/`briefs` creation at `:968-970`). `codex_wave.py` calls this same reader.
2. Give `render_brief` an optional decisions argument that renders one code-owned section after `## Repair feedback` (when present) and before `## Your cards`: only the receiving agent's own selected cards' lines, verbatim, each attributed to its card, under one fixed precedence sentence (the lines refine the card and never narrow it — a line never removes a DoD bullet, a test or an owned file). An agent with no line gets today's bytes. Follow the `## Repair feedback` insertion at `:702-712`.
3. Make `prepare` take `--decisions PATH`: copy the validated bytes into the run directory, and give each decision-bearing call's `writer_dispatch` an optional `decisions` member `{path, sha256}` naming that copy. `prepare` computes the brief digest once (`:1002-1006`); `declare` re-renders the decision-bearing bytes with no post-render edit.
4. Make `validate_writer_call` admit exactly `{base, brief, test_scope}`, or that set plus a well-formed `decisions` member: read the named file, refuse a SHA-256 mismatch by name, and re-render with its lines. Every other key set and byte difference stays refused, a hand-inserted section included.
5. Give `tools/codex_wave.py` the same `--decisions PATH`, threaded through `prepare_wave` into `_read_prompts`, the call's `writer_dispatch` (`:492-500`) and the launch context; refuse an out-of-selection key before any worktree, record or declaration is written.
6. Prove the native route through `prepare --native-capabilities` with a test; `start_native` (`round_evidence.py:3038-3056`) hashes whatever brief was declared.
7. In `references/execution-cost-controls.md` `## Writer test scope`, name the optional decisions member beside "(base, brief path, test scope)" and state that gate answers and approved criteria reach a writer only through `--decisions`, never inserted by hand. Add no byte to `start-impl/SKILL.md` (47,993 B against the 48,000 B target) or to `references/runtime-execution.md`; `references/worker-execution-protocol.md:107` already cites this section.

#### Scope
- Files: `tools/wave_driver.py`, `tools/codex_wave.py`, `tests/test_wave_driver.py`, `tests/test_codex_wave.py`, `tests/test_codex_native_flow.py`, `references/execution-cost-controls.md`
- New files: none
- Dependencies: none
- Named by the source and left unchanged (owned by Agent 1's line, see Context): `tools/round_evidence.py`

#### Definition of Done
- [ ] OP-04's reading, run from the toolkit root at the result, prints `in=0`, `out=` non-zero and a `probe-7f3a` count of at least 1; its declared negative control (the same prepare without `--decisions`) still counts 0.
- [ ] The `out` refusal is named and writes no brief: from the toolkit root, `d=$(mktemp -d); G=docs/impl-guides/latest-changes-review-20261004-0902-impl-guide-20261004-0953.md; B=323cd2458c77247e2c0a5604ea6c8535ce5bdcfd; for k in IMPL-9 IMPL-1; do printf '{"%s":["I1: A (probe-7f3a)"]}' "$k" >"$d/$k.json"; python3 tools/wave_driver.py prepare "$G" 2 "$B" --cards IMPL-10 --records-root "$d" --run-id "$k" --decisions "$d/$k.json" >/dev/null 2>"$d/$k.err"; echo "$k exit=$? named=$(grep -c "WAVE_DRIVER_DECISIONS.*$k" "$d/$k.err") argparse=$(grep -c 'unrecognized arguments' "$d/$k.err") brief=$(ls "$d/$k/briefs" 2>/dev/null | wc -l | tr -d ' ')"; done` prints, for both keys, a non-zero exit with `named=1 argparse=0 brief=0`; the IMPL-9 refusal says "outside the selected cards" and the IMPL-1 refusal "outside wave 2". Proxy: substring counts on stderr plus a directory listing. Negative control executed by the planning owner at `57caa9ae`: `IMPL-9 exit=2 named=0 argparse=1 brief=0` and `IMPL-1 exit=2 named=0 argparse=1 brief=0`.
- [ ] A render without decisions stays byte-identical: the no-decision render and admission tests this card does not own (`tests/test_launch_preconditions.py`, `tests/test_asystent_round14_flow.py`, `tests/test_skill_behaviour.py:7313-7350`, `tests/test_codex_thread.py`) pass unedited; no existing assertion's expected value in `tests/test_wave_driver.py`, `tests/test_codex_wave.py` or `tests/test_codex_native_flow.py` is rewritten; a new test pins that an agent none of whose selected cards has a line gets the no-decisions bytes and a `writer_dispatch` key set of exactly `{base, brief, test_scope}`.
- [ ] Each agent is rendered only its own selected cards' lines, in one section between `## Repair feedback` (when present) and `## Your cards`, under one fixed precedence sentence: in a two-agent wave with lines for both, each brief counts its own token once and the other agent's zero times, and the decisions heading occurs exactly once.
- [ ] `prepare` computes the brief digest once and the three launch files agree: for a decision-bearing agent, `sha256(brief bytes)` appears once in each of `calls.json`, `launch-input.json` and `launch.workflow.js`, and no other digest of that brief appears.
- [ ] `declare` admits the exact decision-bearing bytes with no post-render edit: a test runs the real `round_evidence.py declare` (not a patched `_run`) over `prepare`'s calls and gets exit 0.
- [ ] A hand-inserted section stays refused: an added `## Operator decisions` line before `## Your cards` in a no-decision brief is refused by both `validate_writer_call` and `codex_wave._read_prompts` with `WRITER_TEST_SCOPE`.
- [ ] Mutation control: a decision-bearing brief is refused when its call lacks the `decisions` member (so a validator that drops decisions from the re-render reddens a named test), when the member names a file whose SHA-256 differs, and when the key set has any other extra member.
- [ ] `tools/codex_wave.py --decisions PATH` uses the same reader: the decision-bearing brief is admitted with the flag and refused without it, and an out-of-selection key is refused by name before any worktree or record directory exists.
- [ ] The native route is covered through `prepare`: a `--native-capabilities` prepare with decisions renders the section and `round_evidence.py start-native` admits its brief (test in `tests/test_codex_native_flow.py`).
- [ ] `references/execution-cost-controls.md` `## Writer test scope` names the optional decisions member and the `--decisions`-only route; this card's diff of that file touches only `## Writer test scope`; it adds no byte to `start-impl/SKILL.md` or `references/runtime-execution.md`; `tools/round_evidence.py` is byte-unchanged; `python3 tools/skill_payload_budget.py` exits 0.
- [ ] Corpus-sweep obligation (live carrier scan lists `references/execution-cost-controls.md`): `tests.test_lightweight_contract`, `tests.test_runtime_execution_contract`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract` and `tests.test_review_cycle_change_brief_contract` stay green; any `tools/<module>.py` recipe the new sentence adds carries `<resolved-toolkit>/`, so `tests.test_lifecycle_gate_dispatch`'s recipe sweep stays green; `tests.test_inner_redispatch` and `tests.test_round_close` stay green at integration.
- [ ] A new test that reads generated brief text and asserts a literal compares exact values with `assertEqual` or declares `@assertion_subject(PROSE_CONTRACT_SUBJECT)`, keeping `ProseAssertionSubjectTests` green.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes

#### Edge cases
- A key naming a card of the wave outside `--cards` is refused as outside the selected cards; a key naming a card outside the wave is refused as outside wave N (wave check first); both leave no file under `--records-root/<run-id>`.
- A whole-wave prepare (no `--cards`) accepts a key for any card of the wave and renders it only in its owning agent's brief.
- Each of these is refused by name before any brief is written: a non-object JSON document; a non-list or empty-list value; a non-string, empty or whitespace-only line; a line containing a newline; a key spelled differently from the guide's card ID (`impl-10`).
- With `--verification`, the order is `## Repair feedback`, then the decisions section, then `## Your cards`.
- A decisions file changed after `prepare` (digest mismatch) is refused at `declare` and at `codex_wave` rather than re-rendered silently.
- Not testable here, and why: `close --next` forwarding decisions is out of scope by the source (A-08); a wave that needs decisions is re-prepared under a new run id.

#### Test scenarios
- **Unit:** `render_brief(..., decisions={"IMPL-2": ["x"]})` for the agent owning IMPL-2 yields one decisions heading after `## Repair feedback` and before `## Your cards`, line `x` verbatim and the precedence sentence; the same call for an agent not owning IMPL-2 equals the no-decisions render byte for byte. `validate_writer_call` refuses a decision-bearing brief with its `decisions` member removed, one whose member names a file with a different SHA-256, a key set with an unknown member, and a no-decision brief with an inserted `## Operator decisions` line.
- **Integration:** `prepare --cards IMPL-2 --decisions` naming IMPL-1 of the same wave exits 2 with `WAVE_DRIVER_DECISIONS` naming IMPL-1 and writes no brief; naming IMPL-2 runs the real `declare` to exit 0 with one brief digest across the three launch files; `codex_wave` `prepare_wave(..., decisions=...)` admits the decision-bearing prompt and refuses it without the input; a native `prepare --native-capabilities --decisions` followed by `round_evidence.py start-native` exits 0.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5
- Blocks: IMPL-7, IMPL-9 — IMPL-7's module reaches `tools/wave_driver.py` through `launch_fixture`; IMPL-9 measures modules that execute it.

### IMPL-7: Launch the OP-16 fixture's fresh verification at the floor-resolved Codex pair and resolve what it reaches next

**Source:** docs/impl-guides/latest-changes-review-20261004-0902-verify-report-20261004-1951.md#IV-01
**Severity/Priority:** ⚠️ med.
**Workstream:** B — OP-16 historical replay fixture
**Wave:** 2
**Reasoning tier:** standard
**Requires:** `ASYSTENT_REPRO_ROOT` naming a frozen `git clone --shared` of `/Users/botmateusz/workspaces/asystent-2` detached at `97efea1a5a16af98385c38d33724f4c8d01eca32`, for every run of `tests.test_asystent_historical_op16` (writer, integration, verifier)
**Test baseline:** 4700 tests across 94 modules; `python3 tools/concurrent_test_run.py --depth full --jobs 6 --timeout 3600`; measured at `335f458cb62e5719d43dea87c67ccecff495f94b` with ASYSTENT_REPRO_ROOT on a frozen asystent-2 clone at 97efea1a, exit 1 — the only failing record is IV-01's tests.test_asystent_historical_op16 test. Modules: unmeasured.

#### Context
**Operator decision (2026-10-05):** `G-OBSERVE` A — the `observe` corpus refusal is resolved in the fixture by committing the copied ledger before `observe --iter 6`; `tools/round_close.py` is unchanged.


`test_exact_legacy_closure_acquires_fresh_bound_proof_without_new_implementation` is the only failing record of every committed whole-tree run since IV-01 was emitted. It has two causes, the second hidden behind the first.

1. **The floor refusal (measured by the source).** The fixture puts `"model": "gpt-6-sol"`, `"effort": "ultra"` into the protected request envelope (`tests/test_asystent_historical_op16.py:216-217`) and passes `--model gpt-6-sol --effort ultra` to `codex_thread.main` (`:306-309`). `protected_codex.launch` → `protected_pair` (`tools/protected_codex.py:232-276`) floors a `high`/`default` verification at the Codex judgment route and admits only the pairs `judgment_pairs_at_or_above` builds over the fixture runtime's live `model/list` (`tests/test_codex_runtime.py:42`: `gpt-6-sol`, `gpt-6-luna`, `gpt-6-astra`), which is the Astra line only, so `gpt-6-sol`/`ultra` is refused with `PROTECTED_REASONING_FLOOR` and `codex_thread.main` returns 1 at `:327`.
2. **The `observe` refusal behind it (code reading, not yet measured on this tree).** `docs/impl-guides/latest-changes-review-20261004-0902-impl-report-20261004-1455.md:238` records a failure at `a6da29e5` "on an environmental `observe` corpus refusal" and a reverted `gpt-6-astra` trial that "only exposes that same environmental refusal". The fixture writes a copy of the ledger under `docs/plumbrule/impl-guides/` (`:441-445`), runs `tools/round_close.py observe --iter 6` against it (`:446-486`) and commits the copy only afterwards (`:490-502`). Since `26943a53` (2026-10-01, an ancestor of `a6da29e5`), `observe` calls `_require_committed_lifecycle_corpus` for any non-zero iteration (`tools/round_close.py:1098-1101`, rule at `:3177-3221`), which refuses every uncommitted `.md` under the guard's `ARTIFACT_PATHSPECS` (`references/finding_guard.py:88-93` include `docs/plumbrule/impl-guides`). The "environmental" label is therefore probably a deterministic write-then-observe ordering in the fixture; step 3 measures it before acting.

The source requires the whole module green (2 of 2) with the judgment floor unchanged — "never by lowering the judgment floor or exempting the test" — and "the fix must name and resolve that cause too". Without `ASYSTENT_REPRO_ROOT` the module skips green in a checkout outside `~/workspaces/claude/`; inside that tree it reads the live repository (`tests/test_asystent_round14_flow.py:28-30`).

Scope derivation: the source's `Location` is `tests/test_asystent_historical_op16.py:327` (an IV table has no Area cell). No other test module imports or asserts this module's bytes. Read but owned by Agent 1 (wave 1): `tools/launch_preconditions.py`, `tests/test_launch_preconditions.py`, `tools/protected_runtime_record.py`, `tools/wave_driver.py`, `tools/tier_honouring.py`, `tools/round_evidence.py`. Read and owned by no card: `tools/round_close.py`, `tools/protected_codex.py`, `tools/codex_thread.py`, `tools/context_packet.py`, `tests/test_codex_runtime.py`.

#### Reading at guide time

From the toolkit repository root run `d="$(mktemp -d)" && git clone --shared --quiet /Users/botmateusz/workspaces/asystent-2 "$d/asystent" && git -C "$d/asystent" checkout --quiet --detach 97efea1a5a16af98385c38d33724f4c8d01eca32 && ASYSTENT_REPRO_ROOT="$d/asystent" python3 -m unittest tests.test_asystent_historical_op16` and read the unittest summary and its stderr.

Value at emission: `Ran 2 tests in 60.517s` / `FAILED (failures=1)`, stderr `delegated thread blocked: PROTECTED_REASONING_FLOOR: requested owner is below the required calibrated pair`

Not re-run at guide time (the planning pass runs no test module). Key check: the summary and the stderr both move.

#### What to do

1. Put the fixture's fresh verification launch on the pair the shipped floor resolves for its own envelope and live catalogue; never type a model or effort that a recalibration or a newer offered Astra-line ID would leave below the floor. Either supply no pair, so that `protected_pair`'s `supplied is None` branch (`tools/protected_codex.py:259-260`) resolves one, or compute the pair once through that same floor and pass it in both the envelope (`:216-217`) and argv (`:306-309`). Keep the pre-generated prompt and payload binding (`:239-242`) consistent with what `protected_dispatch_prompt` checks at launch.
2. Assert that the native record's `accepted_model`/`accepted_effort` (read at `:339-347`) equal the pair the floor itself resolves over the launch's live catalogue (the rewritten launch context's `catalogue` path). Compute that floor pair from a metadata copy whose envelope names no pair, or through `resolve_codex_pair` at the floor `resolve_judgment_route` derives — never from the envelope's own pair, which `protected_pair` would echo back and make the assertion vacuous.
3. Run the module against the frozen clone with step 1 applied and record verbatim the first failure it then reaches; name its cause in the implementation report (file, line and the commit that introduced the rule). The code reading predicts the `observe` corpus refusal naming the uncommitted copied ledger.
4. Resolve that cause per the `G-OBSERVE` answer and keep the product rule under A: commit the copied ledger before `observe`, as production does between observations; the snapshot commit at `:490-502` keeps its role. Keep every assertion of the module, including `left == []`, one entered ref, the `BOUND` refusal, the closure-bytes check and the source-root HEAD/status checks.
5. Repeat steps 3–4 for any later failure until the module reads `Ran 2 tests` / `OK` with no skip, naming each failure and its cause.
6. Stop and raise an operator gate when a cause lies in product code beyond the `G-OBSERVE` answer — `tools/round_close.py`, `tools/protected_codex.py`, the floor or `JUDGMENT_LADDER` in `tools/launch_preconditions.py` — or when the only fix would drop or weaken an assertion, skip the module or unset `ASYSTENT_REPRO_ROOT`. This card's own writes stay inside its Scope.

Follow the pattern in: `protected_pair`'s own resolution branch, and the observation fixtures that commit a ledger before a non-zero observation (`tests/test_observation_targets.py:82`, `tests/test_round_close.py:374`).

#### Scope
- Files: `tests/test_asystent_historical_op16.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] IV-01's reading, run verbatim from the toolkit root against the clone pinned at `97efea1a5a16af98385c38d33724f4c8d01eca32`, prints `Ran 2 tests` and `OK` with no `skipped=`, no failure and no error, and its stderr no longer carries `PROTECTED_REASONING_FLOOR`.
- [ ] The floor is unchanged: `python3 -c "import sys;sys.path.insert(0,'.');from tools import launch_preconditions as lp;print(lp.resolve_judgment_route('codex','high','default'), lp.JUDGMENT_LADDER)"` printed `('high', 'promoted') (('standard', 'promoted'), ('high', 'default'), ('high', 'promoted'))` at `57caa9ae` and prints the same after this card, and this card changes no path outside `tests/test_asystent_historical_op16.py` (under `G-OBSERVE` A).
- [ ] The test asserts that the launched pair equals the floor-resolved pair over the launch's live catalogue (step 2), and a typed pair other than that one reddens it.
- [ ] No assertion of the module is removed or weakened: the number of `self.assert*` call sites in `tests/test_asystent_historical_op16.py` is not lower than at this card's base.
- [ ] The implementation report names verbatim every refusal the module reached after the floor fix, with its cause (file:line and introducing commit) and its resolution; `observe` still runs at `--iter 6` against a committed lifecycle corpus, and `_require_committed_lifecycle_corpus` is unchanged (under `G-OBSERVE` A).
- [ ] The integrated whole-tree run with `ASYSTENT_REPRO_ROOT` on the frozen clone has a `Failing records:` set that contains no test of `tests.test_asystent_historical_op16`, in particular not `tests.test_asystent_historical_op16.AsystentHistoricalOP16Tests.test_exact_legacy_closure_acquires_fresh_bound_proof_without_new_implementation`, and the run prints no `TIMEOUT: killed after` line for this module.
- [ ] Existing tests pass
- [ ] New tests cover the change (the pair assertion of step 2)
- [ ] Local gate block passes

#### Edge cases
- Restoring `gpt-6-sol`/`ultra` at `:216-217` and `:306-309` reddens the module with `PROTECTED_REASONING_FLOOR: requested owner is below the required calibrated pair`.
- Moving the ledger commit back after `observe` reddens the module with the `observe: an observation is read only from a lifecycle corpus identical to HEAD` refusal, so the second cause is resolved by order, not by a product change.
- Committing the copied ledger before `observe` leaves `observed_value["left"] == []` and `len(observed_value["entered"]) == 1` unchanged, because the copy carries no finding row.
- A run without `ASYSTENT_REPRO_ROOT` in a worktree outside `~/workspaces/claude/` reads `OK (skipped=2)`, which is not acceptance.
- The source repository's HEAD and porcelain status are equal before and after the module (`:637-641`), and the closure bytes are unchanged (`:440`).
- With IMPL-5 landed, a fixture runtime `model/list` that also offers a newer Astra-line ID (`gpt-7-astra`, through `CODEX_FIXTURE_PAGES`) makes the fixture launch that ID with no edit to this module.

#### Test scenarios
- **Unit:** not separately testable, and why: the module is an end-to-end replay over real Asystent history; its unit pieces (`protected_pair`, `observe`'s corpus rule) are covered by `tests/test_protected_codex_flow.py`, `tests/test_observation_targets.py` and `tests/test_round_close.py`, which this card does not change.
- **Integration:** `python3 -m unittest tests.test_asystent_historical_op16` with `ASYSTENT_REPRO_ROOT` on the frozen clone reads `Ran 2 tests` / `OK`; restoring the typed `gpt-6-sol` pair turns it red on `PROTECTED_REASONING_FLOOR`; moving the ledger commit back after `observe` turns it red on the corpus refusal.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6
- Blocks: IMPL-9 — IMPL-9's acceptance reads the whole-tree run this module is part of.

### IMPL-8: Derive the pre-admission legacy set once and validate each post-rule verification report once across the three admission sweeps

**Source:** docs/audits/tests-review-report-v2.md#CR-01
**Severity/Priority:** critical
**Workstream:** C — Report-reader sweep cost
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_report_content_contract.py`, `tests/test_report_content_contract_2.py`
**Test baseline:** 4700 tests across 94 modules; `python3 tools/concurrent_test_run.py --depth full --jobs 6 --timeout 3600`; measured at `335f458cb62e5719d43dea87c67ccecff495f94b` with ASYSTENT_REPRO_ROOT on a frozen asystent-2 clone at 97efea1a, exit 1 — the only failing record is IV-01's tests.test_asystent_historical_op16 test. Modules: unmeasured.

#### Context

The source finding: three sweep tests carry 538.9 of 627.6 s of `tests.test_report_content_contract_2` run alone, and the work is reports × reports. `DirectProtectedAdmissionInVerificationReportsTests.test_every_post_rule_verification_report_has_one_valid_direct_record` (corpus-sweep, `tests/test_report_content_contract_2.py:2324`) and `test_the_recorded_admission_exception_still_names_a_live_defect` (whole-tree, `:2340`) each call `direct_protected_admission_corpus_errors(record, text)` (`:2115`) once per post-rule report; `BoundDispatchReportTests.test_new_verification_reports_bind_the_actual_dispatch` (corpus-sweep, `:3756`) reaches the same call through `bound_dispatch_report_errors` (`:2141`). Each call runs `pre_admission_coordinate_report_errors` (`:2093`) → `pre_admission_coordinate_report_corpus()` (`:2060`) → `tracked_report_corpus(PRE_ADMISSION_COORDINATE_RULE_COMMIT, role=VERIFICATION_REPORT_ROLE)`, which re-reads the index and re-parses every `-verify-report-` to produce one unchanging legacy set, and then `protected_runtime_record.validate_record` (`:1764`). The counting reading in the DoD reproduces this structurally at `57caa9ae`. The operator's decision is recorded in `2276808f`'s message: "cut that cost, keeping every assertion (CR-01)".

Two inputs sit outside the Repair's literal key (merged-review v8 merge notes): the staged subject, which `tracked_report_corpus` reads from `LIFECYCLE_GATE_STAGED_PATHS` through `staged_subject_paths()` and uses to narrow both halves when `root` is `ROOT` (`tests/test_report_content_contract.py:951-963`); and the corpus `PreAdmissionBlockedVerificationReportsTests.test_coordinate_boundary_is_derived_and_legacy_report_remains_valid` injects through `globals()["tracked_report_corpus"]` (`_2:3371-3417`). The Repair's own purpose clause — "a staged subject or a fixture repository never reads a stale answer" — requires both, so the key carries them (a Recommendation proposes a mechanism, never a narrower target). Callers mutate what they receive, so every caller gets an independent value. This module is a staged gate reader (`GateId.REPORT_READER` runs it beside `tests.test_report_content_contract`), so a red edit blocks every staged role. `validate_record`'s own per-call cost is routed by the source elsewhere and is not this card's work.

Scope derivation: the source's Location names only `tests/test_report_content_contract_2.py`. `tests/test_report_content_contract.py` reads its bytes (`ArtifactNamedSymbolResolutionTests._SHARD_PATH`, a declared corpus sweep, `:7722-7757`) and its attributes (the re-export block, `:7532-7560`). `tests/test_report_preflight.py` runs the bound-dispatch sweep in a subprocess over a fixture root with `LIFECYCLE_GATE_TARGET_ROOT` and `LIFECYCLE_GATE_STAGED_PATHS` (`:795-829`) — the behaviour the memo must keep — so it is owned fail-closed. Named and not owned: `tests/test_lifecycle_gate_dispatch.py` (gate argv census, no module renamed), `tests/test_finding_guard_2.py` and `tests/test_runtime_execution_contract.py` (import `pre_admission_blocked_report_errors`, `verification_admission_report_errors` and `guide_floor_coverage_errors`, all kept byte-identical).

#### Reading at guide time

`python3 -m coverage run --branch -m unittest --durations 0 tests.test_report_content_contract_2`

Value at emission: `Ran 178 tests in 627.584s`, `OK`, with `test_the_recorded_admission_exception_still_names_a_live_defect` 259.962 s, `test_every_post_rule_verification_report_has_one_valid_direct_record` 231.944 s and `test_new_verification_reports_bind_the_actual_dispatch` 46.984 s, at one-minute load 3.1–3.6 with nothing else running (2026-10-04 18:42Z). The verbatim re-run at 20:04Z overlapped another full gate and read `Ran 178 tests in 2767.767s` (1,410.976 / 706.238 / 375.422 s), so compare only at quiet-host load. The repair's scratch prototype read the three tests at 98.6 + 17.7 + 17.5 s.

Not re-run at guide time (the planning pass runs no test module). This is a wall-clock reading: it is recorded as evidence under quiet-host conditions and is never a DoD threshold; the DoD reads the structural counting reading below, which this card moves.

#### What to do

1. In `tests/test_report_content_contract_2.py`, memoise the pre-admission legacy-set derivation `pre_admission_coordinate_report_errors` needs, so one process derives it once rather than once per report. Key it on the exact state it reads: the resolved root, `HEAD` and the `git ls-files --stage` snapshot (the Repair's key), plus the staged-subject value `staged_subject_paths()` returns when the root is `ROOT` and the identity of the module's current `tracked_report_corpus` global. Bypass the memo when `HEAD` does not resolve; never memoise a raised `SkipTest`.
2. Memoise each report's admission result (`direct_protected_admission_corpus_errors`: admission-form errors plus `report_commit_error`) on the same state plus the record path and its exact text, so the second and third sweeps reuse the first sweep's per-report result; `bound_dispatch_report_errors` keeps adding its own v2-binding check on top. Hand every caller an independent value.
3. Keep every module-level name a committed reading uses (`pre_admission_coordinate_report_corpus`, `pre_admission_coordinate_report_errors`, `direct_protected_admission_corpus_errors`, `direct_protected_admission_report_corpus`, `bound_dispatch_report_corpus`, `bound_dispatch_report_errors`, `tracked_report_corpus`, `DIRECT_PROTECTED_ADMISSION_REPORT_RULE_COMMIT`, `PRE_ADMISSION_COORDINATE_RULE_COMMIT`, `VERIFICATION_REPORT_ROLE`), and keep the three sweeps reaching their per-report work through `direct_protected_admission_corpus_errors` / `bound_dispatch_report_errors`. Change no assertion, no `gate_scope` declaration, and nothing in the runner, the dispatcher or `tools/protected_runtime_record.py`.
4. Add `gate_scope`-declared tests for the memo's freshness and isolation (Edge cases), comparing exact values, never prose presence.

Follow the pattern in: `_paths_added_at_head` / `paths_added_before` (`tests/test_report_content_contract.py:615-669`) and `_indexed_text_snapshot` / `indexed_report_inventory` (`:807-829`).

#### Scope
- Files: `tests/test_report_content_contract_2.py`, `tests/test_report_content_contract.py`, `tests/test_report_preflight.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Once per process, once per report: from the repository root, `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_report_content_contract_2 as M;R=M.ROOT.resolve();post,_=M.bound_dispatch_report_corpus(root=R);sub=post[:2];d=[0];t=M.tracked_report_corpus;M.tracked_report_corpus=lambda b,**k:(d.__setitem__(0,d[0]+(b==M.PRE_ADMISSION_COORDINATE_RULE_COMMIT)),t(b,**k))[1];v=[0];P=M.protected_runtime_record;g=P.validate_record;P.validate_record=lambda *a,**k:(v.__setitem__(0,v[0]+1),g(*a,**k))[1];[M.direct_protected_admission_corpus_errors(r,x) for r,x in sub];[M.direct_protected_admission_corpus_errors(r,x) for r,x in sub];[M.bound_dispatch_report_errors(r,x,root=R) for r,x in sub];print({'reports':len(sub),'corpus_derivations':d[0],'admission_validations':v[0]})"` prints `{'reports': 2, 'corpus_derivations': 1, 'admission_validations': 2}` at the result. Executed by the planning owner at `57caa9ae`: `{'reports': 2, 'corpus_derivations': 6, 'admission_validations': 6}`; negative control: the same reading at this card's base, re-executed at verification, prints 6 and 6. `corpus_derivations: 0` is a defect (the derivation stopped reading the module's `tracked_report_corpus` global, masking injection).
- [ ] The key covers the exact state read — root, `HEAD` and the `git ls-files --stage` snapshot plus the staged subject and the injected corpus: `test_coordinate_boundary_is_derived_and_legacy_report_remains_valid` passes unchanged, and a new test shows that in one process with one root/HEAD/index, two `LIFECYCLE_GATE_STAGED_PATHS` values return the second value's answer, equal to an uncached computation.
- [ ] "Every assertion stays as it is": every class-qualified test name of the module at this card's base is present at its result with the same `gate_scope` declaration, and the three sweep tests' bodies are byte-identical to base.
- [ ] "and so do the bound, the job count and the gate's scope": this card's diff names neither `tools/concurrent_test_run.py` nor `tools/lifecycle_gate_dispatch.py` and changes no byte of `tools/protected_runtime_record.py`; `guide_floor_coverage_errors`, `pre_admission_blocked_report_errors` and `verification_admission_report_errors` keep their bytes.
- [ ] The committed derivation-count reading in `docs/audits/tests-review-report-v2.md` (subject 3, Command cell) still exits 0.
- [ ] Gate reader: `python3 -m unittest tests.test_report_content_contract tests.test_report_content_contract_2` exits 0, and the staged-role gate over this round's own report (`markdown-report-reader`) exits 0.
- [ ] Corpus-sweep obligation: `tests.test_report_content_contract.ArtifactNamedSymbolResolutionTests` (declared corpus sweep, reads this module's text) passes; `tests.test_gate_reader_scope_contract` (declarations of reader modules) stays green.
- [ ] `python3 -m unittest tests.test_report_preflight` exits 0, including `test_publication_reader_accepts_exact_staged_paths_in_both_roots`.
- [ ] Evidence only, never a threshold: the orchestrator records CR-01's `Read how` output at the integrated result, alone on the host under `tools/host_gate_lock.py run --`, with one-minute load before and after (owner per `G-MEASURE-OWNER`); no bullet compares it with a seconds figure.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes (envelope until IMPL-9 lands)

#### Edge cases
- One process, one root/HEAD/index: the same report validated under staged subject A, then B, returns B's answer; a memo keyed only on root, HEAD and the index snapshot returns A's and fails the new test.
- With `globals()["tracked_report_corpus"]` replaced, `pre_admission_coordinate_report_corpus()` returns the synthetic `(post, pre)` and the synthetic record gets the missing-coordinate defect, never the cached real legacy set.
- A fixture repository (`root` other than `ROOT`; the `history.root` fixtures at `_2:2405-2440`) never receives the real corpus's legacy set or admission result.
- Re-staging edited bytes at the same path, or committing in a fixture repository between two calls, makes the second call recompute: `committed-report context not established` and `a staged report must name its clean HEAD as the result commit` still appear where they do today.
- A caller that appends to a returned error list does not change what the next caller receives for that report.
- With `HEAD` unresolvable the memo is bypassed and the answer equals the uncached computation; a `SkipTest` raised inside the derivation is not memoised.
- Not testable as a unit, and why: the wall-clock gain under host load — the same module read 627.6 s and 2,767.8 s on one host at one commit — so it is recorded as evidence only.

#### Test scenarios
- **Unit:** the counting reading over two reports and three sweep calls prints `corpus_derivations: 1` and `admission_validations: 2`, and 6 and 6 with the memo removed; a staged-subject switch, a root switch, a HEAD move and a re-staged blob each make the second call equal a fresh uncached computation, and a key without the staged subject fails the first; appending to the first returned list leaves the second call's result equal to the first call's original value.
- **Integration:** `tests.test_report_preflight`'s publication reader runs the bound-dispatch sweep in a subprocess over a fixture root and staged path and reports `Ran 1 test` with no `skipped`; the `markdown-report-reader` staged gate over this round's report exits 0.

#### Dependencies
- Blocked by: IMPL-2, IMPL-3
- Blocks: IMPL-9 — IMPL-9 runs after every byte-changing card and reads the whole-tree run this module is part of.

### IMPL-9: Make the published gate's verdict stop depending on host load for the four named modules

**Source:** docs/audits/tests-review-report-v2.md#CR-02
**Severity/Priority:** critical
**Workstream:** D — Gate host reproducibility
**Wave:** 3
**Reasoning tier:** standard
**Requires:** an exclusive host for the per-test measurement (no other gate, agent or session's gate running; `tools/host_gate_lock.py run --`) and `ASYSTENT_REPRO_ROOT` on a frozen asystent-2 clone detached at `97efea1a5a16af98385c38d33724f4c8d01eca32`
**Test baseline:** 4700 tests across 94 modules; `python3 tools/concurrent_test_run.py --depth full --jobs 6 --timeout 3600`; measured at `335f458cb62e5719d43dea87c67ccecff495f94b` with ASYSTENT_REPRO_ROOT on a frozen asystent-2 clone at 97efea1a, exit 1 — the only failing record is IV-01's tests.test_asystent_historical_op16 test. Modules: unmeasured.

#### Context
**Operator decisions (2026-10-05):** `G-JOBS` physical cores with a non-oversubscribing fallback; `G-COMMAND` (a) published command and dispatcher argv unchanged; `G-ACCEPT` (b); `G-MEASURE-OWNER` (b) the orchestrator measures serially under `tools/host_gate_lock.py run --` with all agents idle; `G-CAUSE-SCOPE` (a); `G-SHARDS` (a).


The source finding: the runner kills any module at `MODULE_TIMEOUT_SECONDS = 1800.0` (`tools/concurrent_test_run.py:74`) and runs `default_jobs()` = `os.cpu_count() or 1` (`:444-447`) modules at once — 12 on the reviewed 6-physical-core host — with no per-module declaration, so the verdict moves with host speed and load. Besides `tests.test_report_content_contract_2` (IMPL-8), four modules sit at or over the bound under the default jobs: `tests.test_terminal_owner`, `tests.test_round_close_outcome_recovery`, `tests.test_asystent_round18_flow` and `tests.test_round_close`. Repair, verbatim: "Measure each named module per test with the runner's own flag (`python3 -m coverage run --branch -m unittest --durations 0 <module>`, alone on a quiet host, load recorded beside it). Then cut or split each by its measured cause, keeping every assertion. The global bound is not raised and the gate is not narrowed. Planning is left to the guide." The global bound therefore stays `1800.0`.

The published command carries no flags in three byte-identical document copies (`tests/test_version_consistency.py` binds them), and the dispatcher's `python-integration` block starts `(python, tools/concurrent_test_run.py)` with no flags (`tools/lifecycle_gate_dispatch.py:768-775`), pinned by `tests/test_lifecycle_gate_dispatch.py:919-924`. The operator's interim envelope (2026-10-05) is `--jobs 6 --timeout 3600`; its `--timeout 3600` raises the bound the Repair keeps for the published gate, so the envelope ends with this card. Under a 3,600 s bound a one-member failing set does not by itself show that each module stayed under 1,800 s. A killed module prints `TIMEOUT: killed after …` and returns `-1` (`:320-321`) but emits no `FAIL:`/`ERROR:` record, so `failing_record_block` (`:462-483`) omits it; the `Failing records:` block alone cannot show a timeout. The runner keeps `--timing-log` and must not gain `--durations` (`tests/test_tests_review_contract.py:816-822`). `tests/test_asystent_round18_flow.py` skips green without the Asystent repository (`:41-43`, `:167-169`). Split precedent: round-12 `IMPL-5` (`d0dd64c3`) split two modules into `_2` shards; its `IV-02` found committed references orphaned by moving symbols without re-export, repaired by `IMPL-53`.

Scope derivation: the source's Location names `tools/concurrent_test_run.py` and the four modules. `tests/outcome_recovery_fixture.py` is the fixture `tests/test_round_close_outcome_recovery.py` builds on. Test modules that read the runner's bytes or execute it are owned: `tests/test_concurrent_test_run.py`, `tests/test_gate_depth.py`, `tests/test_host_gate_lock.py`, `tests/test_gate_scope.py`, `tests/test_tests_review_contract.py`, `tests/test_version_consistency.py`, `tests/test_lifecycle_gate_dispatch.py`. Importers of the four modules (14 from `tests.test_round_close`, 5 from `tests.test_terminal_owner`) and the two other importers of the fixture are not owned: a split re-exports, so their bytes do not change. Under `G-COMMAND` (b), `CLAUDE.md`, `AGENTS.md`, `README.md`, `.github/workflows/tests.yml`, `tools/lifecycle_gate_dispatch.py` and `tests/test_falsifiable_card_contract.py` must join this card before the guide is committed.

#### Reading at guide time

`R=$(mktemp -d); git clone -q --shared ~/workspaces/asystent-2 "$R/asystent-2"; git -C "$R/asystent-2" checkout -q --detach 97efea1a5a16af98385c38d33724f4c8d01eca32; ASYSTENT_REPRO_ROOT="$R/asystent-2" python3 tools/concurrent_test_run.py --timing-log "$R/t.jsonl"; python3 -c "import json,sys;rows=[json.loads(l) for l in open(sys.argv[1])];[print(round(r['seconds'],1),round(r['cpu_seconds'] or 0,1),r['returncode'],r['module']) for r in sorted(rows,key=lambda r:-r['seconds'])[:5]]" "$R/t.jsonl"`

Value at emission: `1800.1 1119.0 -1 tests.test_report_content_contract_2`; `1800.1 1242.0 -1 tests.test_terminal_owner`; `1800.0 1746.5 -1 tests.test_round_close_outcome_recovery`; `1612.9 1524.4 0 tests.test_asystent_round18_flow`; `1425.5 1049.2 0 tests.test_round_close` (run 19:15–20:03Z at `323cd245`, one-minute load up to 347.7; gate summary `Ran 4452 tests in 2894.3s across 94 modules (4 failed)`)

Not re-run at guide time (the planning pass runs no test suite). This is a wall-clock reading: it is recorded as evidence with its load, never a DoD threshold.

#### What to do

1. After the `G-*` answers and after every other card has integrated, measure each of the four named modules per test with the runner's own flag — `python3 -m coverage run --branch -m unittest --durations 0 <module>` — alone on the host, under `tools/host_gate_lock.py run --`, with `ASYSTENT_REPRO_ROOT` on the frozen clone and one-minute load recorded at start and end (owner per `G-MEASURE-OWNER`).
2. Name each module's measured cause from those durations (deviants at ≥ 10 × p90, the 80% set) and cut or split it, keeping every assertion: a repeated derivation gets a key-exact memo (IMPL-8's pattern); a module whose cost is many independent classes is split by `TestCase` into its `_2` sibling with names, `gate_scope` and `test_level` unchanged (round-12 `IMPL-5`), re-exporting every moved name another module imports or a committed artifact names (`IMPL-53`). A cause outside Files follows `G-CAUSE-SCOPE` and is recorded under `## Deviations from plan`, never silently widened.
3. Apply the `G-JOBS` answer in `default_jobs()` and its docstring; `--jobs N` still overrides and `--jobs 0` is still refused.
4. Keep `MODULE_TIMEOUT_SECONDS` at `1800.0`.
5. Apply the `G-COMMAND` answer; under (a) the published command and the dispatcher argv stay byte-identical.
6. Record in the implementation report the per-test tables with load, each named cause and its cut or split, the structural readings at base and result, and CR-02's `Read how` output at the result with load.

#### Scope
- Files: `tools/concurrent_test_run.py`, `tests/test_concurrent_test_run.py`, `tests/test_terminal_owner.py`, `tests/test_round_close_outcome_recovery.py`, `tests/test_asystent_round18_flow.py`, `tests/test_round_close.py`, `tests/outcome_recovery_fixture.py`, `tests/test_gate_depth.py`, `tests/test_host_gate_lock.py`, `tests/test_gate_scope.py`, `tests/test_tests_review_contract.py`, `tests/test_version_consistency.py`, `tests/test_lifecycle_gate_dispatch.py`
- New files: `tests/test_terminal_owner_2.py`, `tests/test_round_close_outcome_recovery_2.py`, `tests/test_asystent_round18_flow_2.py`, `tests/test_round_close_2.py`
- Dependencies: none

#### Definition of Done
- [ ] Per test, alone, load beside it (evidence): for each of the four modules the implementation report carries the `--durations 0` output — `Ran N tests in S`, deviants, the 80% set — with one-minute load at start and end; a round18 measurement that reports `skipped` is not a measurement.
- [ ] Cut or split by measured cause, "keeping every assertion": each module's named cause is recorded with its cut or split, and `python3 -c "import ast,hashlib,pathlib,sys;sys.path.insert(0,'.');from tools import concurrent_test_run as R;from tools.gate_depth import modules_for_depth as D;root=pathlib.Path('.').resolve();full=set(D('full',root));base=['tests.test_terminal_owner','tests.test_round_close_outcome_recovery','tests.test_asystent_round18_flow','tests.test_round_close'];mods=base+[m+'_2' for m in base if (root/(m.replace('.','/')+'_2.py')).exists()];trees={m:ast.parse((root/(m.replace('.','/')+'.py')).read_text(encoding='utf-8')) for m in mods};names=sorted(f'{c.name}.{f.name}' for t in trees.values() for c in ast.walk(t) if isinstance(c,ast.ClassDef) for f in c.body if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef)) and f.name.startswith('test'));asserts=sum(1 for t in trees.values() for n in ast.walk(t) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr.startswith('assert'));print({'bound':R.MODULE_TIMEOUT_SECONDS,'all_selected_at_full':all(m in full for m in mods),'modules':len(mods),'test_methods':len(names),'test_names_sha256':hashlib.sha256('\n'.join(names).encode()).hexdigest()[:16],'assert_call_sites':asserts})"` prints at the result the same `test_methods` and `test_names_sha256` as at this card's own base, `assert_call_sites` not lower, and `all_selected_at_full: True`. Executed by the planning owner at `57caa9ae`: `{'bound': 1800.0, 'all_selected_at_full': True, 'modules': 4, 'test_methods': 298, 'test_names_sha256': 'f3e457aa8a112c0e', 'assert_call_sites': 1079}` — the comparison is this card's base versus its result.
- [ ] "The global bound is not raised": `bound` above stays `1800.0`.
- [ ] "the gate is not narrowed": every module selected at `--depth full` at this card's base is selected at its result, every new `_2` shard is selected at `full`, and no test of the four modules gains a skip condition or a shallower depth declaration.
- [ ] `G-JOBS` is code, not prose: `default_jobs()` returns the decided rule, proven by unit tests in `tests/test_concurrent_test_run.py` that patch the host reading; `--jobs N` still wins and `--jobs 0` still exits 2 naming `--jobs 0`.
- [ ] `G-COMMAND` holds: `python3 -m unittest tests.test_version_consistency tests.test_lifecycle_gate_dispatch` exits 0 — under (a) with the three document blocks and `_PYTHON_BLOCK[0].argv` byte-identical to base.
- [ ] The runner keeps `--timing-log` and gains no `--durations`: `python3 -m unittest tests.test_tests_review_contract` exits 0.
- [ ] Moved names still resolve: `python3 -c "import subprocess,importlib,sys;sys.path.insert(0,'.');out=subprocess.run(['git','grep','-h','-o','-E',r'tests\.test_(round_close|terminal_owner|round_close_outcome_recovery|asystent_round18_flow)\.[A-Za-z_][A-Za-z0-9_]*','--','docs/audits/*.md','docs/impl-guides/*.md'],capture_output=True,text=True).stdout.split();refs=sorted(set(out));bad=[r for r in refs if not hasattr(importlib.import_module(r.rsplit('.',1)[0]),r.rsplit('.',1)[1])];print({'refs':len(refs),'unresolved':bad})"` prints `'unresolved': []` (the `refs` value is informational and not compared; at `57caa9ae` it printed `{'refs': 5, 'unresolved': []}`), and every module importing from a split module still imports.
- [ ] A declared New file that the measurement shows is not needed is not created, and the implementation report says so per path (under `G-SHARDS` (a)).
- [ ] Acceptance per `G-ACCEPT` (recommended (b)): the round's whole-tree `Final tests:` run uses the published command as `G-COMMAND` leaves it — not the interim envelope — with `ASYSTENT_REPRO_ROOT` set; the report records its exit status, its `(N failed)` count, every `TIMEOUT: killed after` line it printed (none expected) and one-minute load. No bullet compares a seconds figure.
- [ ] Evidence: CR-02's `Read how` is executed once at the result with load recorded and reported verbatim.
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Local gate block passes

#### Edge cases
- A module killed at the bound prints `TIMEOUT: killed after` and counts in `(N failed)` but has no `FAIL:`/`ERROR:` record, so `Failing records:` omits it; the acceptance reading reads the TIMEOUT lines and the failed count, never the block alone.
- `--jobs N` on the command line wins over the decided default; `--jobs 0` is refused with exit 2.
- Under "physical cores", a host whose physical count cannot be read falls back to the stated rule, never silently to a larger job count.
- A split moves a `TestCase` with its class name, method names, `gate_scope` and `test_level` unchanged; a moved test that reddens is a split defect, not a product finding.
- `from tests.test_round_close import git`, `from tests import test_terminal_owner` and the five committed `tests.test_round_close.*` / `tests.test_terminal_owner.*` references resolve after a split.
- Without `ASYSTENT_REPRO_ROOT` the round18 module skips green; a measurement or acceptance run counts only when it reports `Ran 3 tests` for that module with no skip.
- No module moves to `fast`/`wave`, and no test gains a skip or exemption — IV-01's test is never exempted (operator, 2026-10-05).
- Not testable, and why: whether a given host load kills a module is host state, so each run is recorded with its load as evidence.

#### Test scenarios
- **Unit:** `default_jobs()` under patched host readings returns the decided rule (for example 12 logical / 6 physical → 6 under "physical cores"), and restoring `os.cpu_count()` fails that test; the census reading is equal at base and result, and a split that renames a class changes `test_names_sha256` and fails; a moved name not re-exported leaves `unresolved` non-empty.
- **Integration:** `python3 -m unittest tests.test_concurrent_test_run tests.test_gate_depth tests.test_host_gate_lock tests.test_gate_scope tests.test_tests_review_contract tests.test_version_consistency tests.test_lifecycle_gate_dispatch` exits 0; when `tests/outcome_recovery_fixture.py` changes, `tests.test_outcome_measurement_recovery` and `tests.test_outcome_measurement_recovery_refusals` also exit 0; the `Final tests:` run of `G-ACCEPT` names no killed module.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7, IMPL-8
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Claude family/version reader: `claude-<line>-<major>[-<minor>][-<YYYYMMDD>]`, a listed ID read as its family minimum, one "at or above" predicate | IMPL-1 | `tools/launch_preconditions.py` | IMPL-1 (tier honouring, operator pair, cardless rung), IMPL-2 (three protected sites), IMPL-3 (alias selector token) |
| Codex line/version reader: `gpt-<version>-<line>`, newest offered same-line ID at or above the calibrated minimum | IMPL-5 | `tools/launch_preconditions.py` | every caller of `resolve_codex_pair` and the protected Codex floor (IMPL-5); IMPL-7's floor-derived pair |
| Code-owned decisions slot in generated writer briefs (`--decisions`, `writer_dispatch.decisions`) | IMPL-6 | `tools/wave_driver.py`, `tools/codex_wave.py` | IMPL-6; every later round's gate answers and approved criteria |
| Key-exact process memo of the pre-admission legacy set and per-report admission result | IMPL-8 | `tests/test_report_content_contract_2.py` | IMPL-8's three sweeps; IMPL-9 reuses the pattern for a repeated derivation |

**Note:** Cards that CREATE patterns are implemented BEFORE cards that USE them: IMPL-1 precedes IMPL-2 and IMPL-3 in Agent 1; IMPL-5 precedes IMPL-7 by wave; IMPL-8 precedes IMPL-9 by wave.

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range. Every agent runs only its cards' named modules and classes, never the whole suite; the orchestrator runs the integrated whole-tree gate once, and no two test runners overlap on this host (one runner per parallel workflow). Every run of `tests.test_asystent_historical_op16`, `tests.test_asystent_round18_flow` or the whole tree sets `ASYSTENT_REPRO_ROOT` to a frozen `git clone --shared` of asystent-2 detached at `97efea1a5a16af98385c38d33724f4c8d01eca32`. Answer the open operator gates before this guide is committed (`## Open operator gates`).

### Guide execution wave 1
- Relation forced by: a card's test reads a file it does not own — module-scope import cycles that no ordered placement satisfies (`cross_owner_import_relation_defects`): `tests/test_tier_honouring.py` (IMPL-1) imports `tools/protected_runtime_record.py` (IMPL-2, IMPL-3) while `tests/test_protected_runtime_record.py` (IMPL-2, IMPL-3) imports `tools/launch_preconditions.py` (IMPL-1, IMPL-3, IMPL-5); `tests/test_launch_preconditions.py` (IMPL-1, IMPL-3, IMPL-5) imports `tools/wave_driver.py` (IMPL-1, IMPL-6) while `tests/test_codex_wave.py` (IMPL-6) imports `tools/launch_preconditions.py`, `tools/protected_runtime_record.py` and `tools/tier_honouring.py`. Also file ownership — the six cards share `tools/launch_preconditions.py`, `tools/wave_driver.py`, `tools/protected_runtime_record.py`, `references/runtime-execution.md` and their tests — so they run in one agent, in the order IMPL-1 → IMPL-6, and IMPL-4, IMPL-5 and IMPL-6 read `references/runtime-execution.md`'s final text after IMPL-3.
- **Agent 1 — Workstream A: Model selection, protected admission and writer briefs** — IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6 — files: `tools/launch_preconditions.py`, `tools/tier_honouring.py`, `tools/wave_driver.py`, `tools/codex_wave.py`, `tools/protected_runtime_record.py`, `tools/terminal_owner.py`, `tools/protected_codex.py`, `tools/round_evidence.py`, `references/runtime-execution.md`, `references/execution-cost-controls.md`, `impl-verify/SKILL.md`, `tests/test_launch_preconditions.py`, `tests/test_tier_honouring.py`, `tests/test_wave_driver.py`, `tests/test_codex_wave.py`, `tests/test_codex_native_flow.py`, `tests/test_protected_runtime_record.py`, `tests/test_runtime_execution_contract.py`, `tests/test_goal_loop_contract.py` — complexity: XL — reasoning: high (resolved from high+standard; IMPL-1 carries high by its architectural triage; IMPL-2, IMPL-3, IMPL-4, IMPL-5 and IMPL-6 pay the uplift)
- Mixed bundle kept: Agent 1 resolves to `high`; IMPL-2, IMPL-3, IMPL-4, IMPL-5 and IMPL-6 pay the uplift. For IMPL-2, IMPL-3, IMPL-5 and IMPL-6 a tier split is not available at all: the import cycles above refuse every ordered placement of IMPL-1 apart from IMPL-2/IMPL-3 and of IMPL-6 apart from IMPL-1/IMPL-5. IMPL-4 could sit in wave 2 at no extra boundary only by declaring the wave-1 readings of `references/runtime-execution.md` (IMPL-1, IMPL-2, IMPL-5) independent of its bytes; relation 1 puts a writer no later than its readers, so it stays in Agent 1, after IMPL-3 and before IMPL-5. `tools/protected_codex.py` and `tools/round_evidence.py` are owned only because IMPL-5's and IMPL-6's source Area cells name them; neither card changes them.
- Wave close: measure the delivery and review maxima on Agent 1's result with the `tests.test_skill_behaviour` helpers (`invocation_files`/`invocation_bytes` over `references/runtime-execution.md` and `impl-verify/SKILL.md`, read against the 1.10 floor, never the one-liner's raw headroom). If delivery exceeds 238,181 B (687 B of real room over 237,494 B) or review exceeds 194,545 B (3,825 B of room over 190,720 B), apply the `G-CEILING` answer — under (i-b) the measured re-floor (fixture ceiling plus the CLAUDE.md ledger figures) is the first commit after the cherry-picks, alone; otherwise record "no re-floor owed" with the measured figures. `impl-verify`'s invocation (234,112 B) stays admissible while the combined growth of both files is ≤ 4,069 B. This is the only wave that grows a mandatory-path file.

### Guide execution wave 2 (parallel; after wave 1)
- Relation forced by: a card's test reads a file it does not own — `tests/test_asystent_historical_op16.py` (IMPL-7) imports `tests/test_launch_preconditions.py` and `tools/protected_runtime_record.py` and executes `tools/launch_preconditions.py`, `tools/wave_driver.py`, `tools/tier_honouring.py`, `tools/round_evidence.py` and `references/runtime-execution.md`, all rewritten or owned in wave 1; `tests/test_report_content_contract_2.py` (IMPL-8) imports `tools/protected_runtime_record.py` (IMPL-2, IMPL-3), whose `validate_record` every sweep runs. IMPL-7 and IMPL-8 share no file and neither reads the other's.
- **Agent 2 — Workstream B: OP-16 historical replay fixture** — IMPL-7 — requires: Workstream A — files: `tests/test_asystent_historical_op16.py` — complexity: M — reasoning: standard
- **Agent 3 — Workstream C: Report-reader sweep cost** — IMPL-8 — requires: Workstream A — files: `tests/test_report_content_contract_2.py`, `tests/test_report_content_contract.py`, `tests/test_report_preflight.py` — complexity: M — reasoning: standard

### Guide execution wave 3 (after wave 2)
- Relation forced by: records a measurement over another card's bytes — IMPL-9 measures per-test durations of four modules whose code, fixtures and imported test modules every earlier card rewrites, so it runs after every byte-changing sibling, alone (its `Requires:` exclusive host). File ownership also separates it: it owns `tests/test_round_close.py` and `tests/test_terminal_owner.py`, which wave 1 deliberately leaves unowned.
- **Agent 4 — Workstream D: Gate host reproducibility** — IMPL-9 — requires: Workstream A, Workstream B, Workstream C — files: `tools/concurrent_test_run.py`, `tests/test_concurrent_test_run.py`, `tests/test_terminal_owner.py`, `tests/test_round_close_outcome_recovery.py`, `tests/test_asystent_round18_flow.py`, `tests/test_round_close.py`, `tests/outcome_recovery_fixture.py`, `tests/test_gate_depth.py`, `tests/test_host_gate_lock.py`, `tests/test_gate_scope.py`, `tests/test_tests_review_contract.py`, `tests/test_version_consistency.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_terminal_owner_2.py`, `tests/test_round_close_outcome_recovery_2.py`, `tests/test_asystent_round18_flow_2.py`, `tests/test_round_close_2.py` — complexity: L — reasoning: standard

### Guide execution wave 4 (sequential) — Integration
- Relation forced by: dependency — integration follows every card
- 1. Re-floor first: confirm the context-ceiling state wave 1's close left — the committed `G-CEILING` re-floor, or the recorded "no re-floor owed" figures — before any re-record pass; the fixture is never hand-edited beyond an operator-decided ceiling.
- 2. Two-pass context-budget re-record: with the mandatory-path inputs committed, run `python3 tools/context_budget_rerecord.py apply --advance-provenance` (or, after an (i-b) re-floor, the recorded pass-one call), commit its outputs (`tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py`, `CLAUDE.md`) as their own commit, repeat the same command, then `python3 tools/context_budget_rerecord.py check`; `headroom_rule_defects` in `tests/test_skill_behaviour.py` then reports no defect. Until this step lands, `tests.test_skill_behaviour` reads stale recorded figures after wave 1's growth: integrate waves 2 and 3 through `round_close.py integrate` as the last round did, and do not read a red `tests.test_skill_behaviour` before this step as a regression (CLAUDE.md: under `--execute --then-commit` keep mandatory-path files byte-neutral, otherwise the two passes are separate commits).
- 3. Evidence runs, serially and alone under `tools/host_gate_lock.py run --` (owner per `G-MEASURE-OWNER`): CR-01's `Read how` at the integrated result with one-minute load before and after.
- 4. The integrated whole-tree run once, with `ASYSTENT_REPRO_ROOT` set: until IMPL-9 lands, the Full lane envelope; the round's `Final tests:` acceptance for IMPL-9 follows `G-ACCEPT` (recommended: the published command as `G-COMMAND` leaves it). Record the exit status, the `(N failed)` count, every `TIMEOUT: killed after` line and the `Failing records:` block, and diff that block against the previous integration commit's block before trusting a count. Then the published quality block (coverage floors, `finding_guard.py check`, `skill_payload_budget.py`, ruff, mypy, shellcheck).

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 1 | 6 | XL | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py --depth full --jobs 6 --timeout 3600 — operator decision 2026-10-05 for this host until CR-02 lands` |
| 2 | 2 | 2 | M | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py --depth full --jobs 6 --timeout 3600 — operator decision 2026-10-05 for this host until CR-02 lands` |
| 3 | 1 | 1 | L | standard | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py --depth full --jobs 6 --timeout 3600 — operator decision 2026-10-05 for this host until CR-02 lands` |
| 4 | 1 sequential | integration | M | standard | default | wave 3 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py --depth full --jobs 6 --timeout 3600 — operator decision 2026-10-05 for this host until CR-02 lands` |

## Handoff
- Source: `docs/audits/merged-review-v8.md`, `docs/impl-guides/latest-changes-review-20261004-0902-verify-report-20261004-1951.md`, `docs/audits/tests-review-report-v2.md`, `docs/audits/operator-findings-20261005-0917-delivery-followups.md`
- Scope: `docs/impl-guides/latest-changes-review-20261004-0902-verify-report-20261004-1951.md#IV-01`, `docs/audits/tests-review-report-v2.md#CR-01`, `docs/audits/tests-review-report-v2.md#CR-02`, `docs/audits/operator-findings-20261005-0917-delivery-followups.md#OP-01`, `docs/audits/operator-findings-20261005-0917-delivery-followups.md#OP-02`, `docs/audits/operator-findings-20261005-0917-delivery-followups.md#OP-03`, `docs/audits/operator-findings-20261005-0917-delivery-followups.md#OP-04`, `docs/audits/operator-findings-20261005-0917-delivery-followups.md#OP-05`, `docs/audits/operator-findings-20261005-0917-delivery-followups.md#OP-06`
- State: `planned`
- Evidence: `57caa9ae25351efc40fb546f9938a6d3e621647c` (guide base, tree clean; `335f458c..57caa9ae` changes only `docs/`); consolidated whole-tree gate at `335f458cb62e5719d43dea87c67ccecff495f94b`: `python3 tools/concurrent_test_run.py --depth full --jobs 6 --timeout 3600` with `ASYSTENT_REPRO_ROOT` on a frozen asystent-2 clone at `97efea1a`, `Ran 4700 tests in 3044.6s across 94 modules (1 failed)`, the one failure being IV-01's `tests.test_asystent_historical_op16.AsystentHistoricalOP16Tests.test_exact_legacy_closure_acquires_fresh_bound_proof_without_new_implementation` (as reported by the orchestrating session; provenance in `docs/audits/merged-review-v8.md` `## Merge notes`); the OP-01, OP-02, OP-03, OP-05 and OP-06 readings re-run verbatim at `57caa9ae` print their values at emission.
- Next: `/start-impl docs/impl-guides/merged-review-v8-impl-guide-20261005-1045.md`
