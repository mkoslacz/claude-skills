# Implementation guide — 16.12.13: the shared plan reader reads one operator-bound, immutable agent line as the cards it names, so the spa-24 round can reach a protected verification (pragmatic review v83)

**Toolkit version:** 16.12.12
**Source:** `docs/audits/pragmatic-review-report-v83.md`
**Generated:** 2026-11-13 22:48 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261113-2219.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the 16.12.13 delivery. It covers one source, `docs/audits/pragmatic-review-report-v83.md`, and its one finding, `CR-01` (❌ crit.).

`docs/audits/operator-decisions-20261113-2216-v83-scope-and-v81-v82-outcomes.md#G-228` sets the scope: one guide over v83, with `CR-01` built as proposed and keyed by the agent entry's SHA-256 alone (v83 Q2). It is delivered, verified and released as 16.12.13, and the consumer may use it later with gap collections for its newer commits. `…-v83-scope-and-v81-v82-outcomes.md#G-229` closes the v81 and v82 closing outcomes without an outcome, and this guide plans neither. The register is committed at `b041ce5a`, the planning base.

The package stamp `2219` is the coordinator's run identity, shared with the parent cycle plan, which the coordinator writes after this guide. It is not a clock reading. This planner wrote this guide on 2026-11-13 from 22:20 CET.

The severity filter is `low`, the floor the coordinator set for this package. `CR-01` clears it and gets one card: IMPL-1 plans v83 `CR-01`.

`python3 references/finding_guard.py open --root .` at the planning base lists 57 refs of 1,751 findings. `CR-01` is one of them, `unplanned` with `no guide`. None of the other 56 is a recurrence of its subject. Each of the 56 rows was read from its own report, with its expected-effects row. Each was matched case-insensitively against the subject's keywords: `read_plan`, `agent_card_list`, `card list`, `agent line`, `cards=()`, `in this order`, `judgment_tier_fields`, `exactly one reasoning tier`, `nonempty execution scope`, `outside wave`, `outside the guide plan`, `unadmitted`, `bound_agent`, `immutable guide`, `plan-admission`, `plan_admission`, `unreadable`, `tier_honouring`, `_agent_entries_by_wave` and `strand`. Three rows matched, and none is on this subject:
- `strand` matched `docs/audits/code-review-report-v13.md#CR-11`, two dead helpers in the managed probe's workspace code, and `docs/impl-guides/stranded-work-recovery-verify-report-20260902-2052.md#IV-02`, the accuracy of an evidence cell;
- `agent line` matched `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-04`, `collect`'s ownership boundary for a writer no agent names.

Before it became a card, the subject's lineage was walked through two sources: the finding rows in `docs/audits/` and `docs/impl-guides/` that name its mechanism, open or closed, and `git log -S` on the reader and on each refusal text under `tools/`. The subject is a committed guide whose agent line yields no card list, which the one shared plan reader then reads as no cards. No subject cycle was attempted, so the convergence gate does not fire. No prior cycle was a paperwork cycle, because each one changed `tools/` or `tests/`, so the paperwork gate does not fire either:
- `docs/audits/operator-findings-20260907-1910-round-15-package.md#OP-02` (2026-09-07) named admission refusals that arrive after the guide is immutable, in the ownership class. It was carded as `docs/impl-guides/operator-findings-20260907-1910-round-15-package-impl-guide-20260907-1925.md#IMPL-10` and closed by `…-impl-guide-20260907-1925-verify-report-20260907-2145.md`: converged, and it never named a card list. Attempted cycles: 0.
- `docs/audits/pragmatic-review-report-v48.md#CR-01` (2026-11-03) made `judgment_tier_fields` read a card's judged tier from its agent line through `tier.read_plan`. That is the read behind v83's sixth refusal. It was carded as `docs/impl-guides/pragmatic-review-report-v48-impl-guide-20261103-1910.md#IMPL-1` and closed `verified` by `…-impl-guide-20261103-1910-verify-report-20261103-2258.md`: converged, and it named no unreadable line. Attempted cycles: 0.
- `docs/audits/pragmatic-review-report-v81.md#CR-01` (2026-11-13) made `plan_admission` refuse an unreadable card list while the guide is editable. It was repaired inline in `c3c6573b` and closed `landed` by `docs/audits/operator-decisions-20261113-1754-v81-landed.md#G-226`. No card was written for it, so it was not attempted. It closed the finding it named, prospectively, and it declined to widen the grammar. Attempted cycles: 0.
- `git log -S` names one commit for each text. `AGENT_CARD_LIST = ` is `707cd527` (2026-09-04), the merged-review-v7 guide's `IMPL-1`, which created the reader. `card subset names cards outside wave` is `047dc954` (2026-09-06). `card coverage needs a nonempty` and `required cards are outside the guide plan` are `288cd96e` (2026-09-21, round 12). `needs exactly one reasoning tier` is `50b38e82` (2026-10-15, an `IMPL-6`). `act Cards differ from the named agent` is `a3f5eb3a` (2026-11-03), the unadmitted-writer recovery's `IMPL-1`. `plan line reads cards` is `c3c6573b` (v81). Each added a reader, or a refusal for a line nobody had bound, and none records a decision to strand a committed plan. Not attempted.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row. The decisions it relies on are listed in `## Triage notes`. No card waits for an operator decision.

Mateusz's standing direction is "Bez efektu produkcyjnego nie ma zmiany". IMPL-1's Definition of Done therefore ends in a production effect. v83 `CR-01`'s own reading runs the shared plan reader over the consumer's committed guide blob, and it prints the four bound cards where the planning base prints `()`. Beside it, `judgment_tier_fields` over the same blob returns one judged tier for all nine of the consumer's attempted cards, where the planning base refuses at `IMPL-3`. That is the refusal that stops `launch-verify` for the whole round. Both readings read the consumer's repository, which this planner's brief forbids touching, so the integration owner runs them (`## Open at planning`).

IMPL-1's new test fails against the planning base, so reverting the fix turns it red.

Planning base and evidence:
- The planning base is `b041ce5a4624d80ec88d65a5e854f0555c52003e`, the G-228 and G-229 register commit. Every planning reading ran there, in clones under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c27-next-20261112/plan/`:
  - `clone` is the staged-gate clone, left in place.
  - `probe` is a second clone of the same base. Its working tree holds the prototype plus this guide's two changes to it: `git diff --numstat` there reads `37 0 tests/test_tier_honouring.py` and `19 1 tools/tier_honouring.py`, and the diff's SHA-256 is `38c5f375fdb7773b4d11c5fb695fa9021a322a9054d0f402068e77037ce5e50d`. It is planning evidence, not a deliverable.
  - The planning scripts are under `plan/measure/`: `effect.py` (SHA-256 `77125fe8973f7b935aa2fe65a2238376e5a1f9f062e7b54a90c80772443ca9b9`), `judgment.py` (`c8e746a9bcd8b7f22a2b216a690fee583561e1a274aa183ac61d96d92a010b05`), `corpus.py` (`9595a6acb5028083c55fe5cd34f00284a516a342cdfd94e695cbce35b8039f6d`), `whoreads.py` (`e97fa4973f15ca90ed7e59f713c34042edfe7b1a5d95e25ce66c86dbeafaf722`) and `sweeps.py` (`d118ecee7dc2538559d780b652f44ed857416359ffb6bcfb0e3d627f767c46ab`). IMPL-1 records each reading they gave, with its command, so a verifier can re-run it.
  - The toolkit read `16.12.12` from `version.txt`, and that is the version recorded above.
- The reviewer's tree matches the planning base where the card reads it. v83 measured at `eff0d369`, and `git diff --quiet eff0d369 b041ce5a -- tools tests references` exits 0. Since `eff0d369`, only the 16.12.12 release (`CHANGELOG.md`, `CLAUDE.md`, `version.txt`), the v83 report and the register were added.
- The prototype is evidence for planning, not a deliverable. It is `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c27-next-20261112/v83/fix.patch`, SHA-256 `a82b2dee0fcc2634111c96fbe1c8d1ef75724606ae23bab1fe43f7df8b7730bb`, with `tools/tier_honouring.py` +17/−1 and `tests/test_tier_honouring.py` +30/−0. `git apply --check` exits 0 for it at the planning base. The SHA-256 of each file beside it:
  - `test.log`: `3f2cefdd5c37d5aef459c40c62c46098d4a391f60310a0ecb18d9928e410f532`;
  - `repro.log`: `fac7d21d07bf28c4177c6e1c0555c217589fa0519754d2728cdb54e034cf576d`;
  - `fixed/lv2.out`: `c32f1b98032d5d8b3e6b5eb6963ff7e97c826d29c151360a1f7e45dba6739980`;
  - `sim/sweep.txt`: `8f92f46ffa87ee9e31e283db11ea6f8218008f336276973313106c698763aabb`.
  The card keeps the prototype's code form and test and adds what `## Triage notes` lists.
- The consumer evidence is the v83 reviewer's, retained beside its patch and read here as data. `v83/consumer/` is the working tree of the reviewer's private clone of the consumer. Its copy of the spa-24 guide, `docs/plumbrule/impl-guides/operator-findings-20261113-1553-mr1-review-fixes-impl-guide-20261113-1600.md`, hashes in Python, with no `git` run there, to the git blob `52c7c1dd617a6a03c199269643c3709e7bedd0ec`. v83 Q2 names that blob as the guide at `ff85a2605f`. The copy is 38,576 bytes, SHA-256 `be6d4efe6ad0c7880fffef9047d52c12a59f46ed6db77ead4edc0826b1ae6cb6`.
- The whole-tree baseline is the 16.12.12 release gate, `Ran 5999 tests in 3442.4s across 124 modules (0 failed)`, run by `python3 tools/concurrent_test_run.py` at `eff0d369be2ee551fba77bbc88faf677fe62bca6`, as the coordinator's brief records it. `~/.local/state/plumbrule/gate-timings.jsonl` holds 124 module rows at that commit, 5,999 tests in all, none exiting non-zero.
  - From `eff0d369` to the planning base no path under `tests/`, `tools/` or `references/` and no `SKILL.md` changed.
  - `python3 tools/round_evidence.py gate-reuse --root . --measured eff0d369be2ee551fba77bbc88faf677fe62bca6 --head b041ce5a4624d80ec88d65a5e854f0555c52003e` exits 1 with `"reusable": false` and 5 changed gate inputs: `CHANGELOG.md`, `CLAUDE.md`, `version.txt` and the two lifecycle reports. So no run is reused at the planning base. The baseline sizes the run, and the round's own integrated whole-tree run, at its result commit, is its measurement.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261113-2216-v83-scope-and-v81-v82-outcomes.md#G-228`: build v83 `CR-01` as proposed, keyed by the agent entry's SHA-256 alone (v83 Q2), in one guide over v83, delivered, verified and released as 16.12.13. The consumer may use it later with gap collections for its newer commits. It rests on Mateusz's answers of 2026-11-13, "Build CR-01 (Recommended)" and, over consumer session spa-24's relay, "Build CR-01 anyway".
- `…-v83-scope-and-v81-v82-outcomes.md#G-229`: the v81 and v82 closing outcomes are waived, as v74's was. This guide plans neither. The note below on v81's moved reading relies on it.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline. `high` stays native Claude, and protected roles stay under the delegated capability floor.

The source's operator questions, and what answers each:
- v83 Q1 and Q2 are G-228: the table is built, and its key is the entry digest alone. No guide blob is pinned, so `read_plan`'s signature and its 18 call sites stay as they are.
- v83 Q3 asks whether the consumer keeps `ff85a2605f` reachable until the closing outcome reads `CR-01`. That is the consumer's act on its own repository, and this guide changes nothing in the consumer. If the commit becomes unreachable, the closing outcome's reading exits non-zero. That is recorded, not repaired here.
- v83 Q4 is the reviewer's note on its own process: one `git status` ran in the consumer's checkout. No card reads it.

Choices the source left to the planner, taken here and not operator decisions:
- **The comment names G-228.** The prototype's comment names `CR-01` and "the operator decision that admits" it, written before G-228 existed. IMPL-1's comment names `docs/audits/operator-decisions-20261113-2216-v83-scope-and-v81-v82-outcomes.md#G-228` beside `CR-01`. It also says that an entry is added only by a new operator decision.
- **The test pins the whole table.** The prototype compares the bound literal's digest with the table's first key, so a second entry added without a decision would still pass. IMPL-1's test compares the whole mapping with the one bound entry. In the probe clone a planted second entry fails it (mutation 1 under IMPL-1's reading). An addition therefore reaches the tree only together with a test change and, by the comment, a decision.
- **Tier.** IMPL-1 is `standard`.
  - It is not `economy`. It changes the one plan reader that 18 call sites in 8 modules read, under an operator decision. Its new test must also pass the whole-tree censuses that parse every test module, which a writer who did not run them failed at the 16.12.10 close. That is cross-module judgment.
  - Under X-10, `economy` and `standard` both run on Codex Luna at its strongest accepted effort, so this choice changes no launch.
  - It is not `high`. No card on this subject recorded `failed` or `partial`, and a data table consulted in one fallback branch is no contract rewrite. ❌ severity selects no tier.
- **One agent, one wave.** IMPL-1 is the only card, and its two files are one component.
- **The four wave relations, derived.** With one card, no pair exists for relations 1, 2 and 4. For relation 3, no value recorded elsewhere moves:
  - The context-budget one-liner, in its list form, prints `[]` for both Scope files.
  - With the planned bytes applied in the probe clone, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`.
  - `python3 tools/skill_payload_budget.py` prints exactly the planning base's output (`diff` exits 0).
  - No fixture pins the size or digest of either Scope file. `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json` names `tools/tier_honouring.py` only inside a committed guide's defect text.
- **Scope floor, derived.** The source's Location cell names `tools/tier_honouring.py` and the test home `tests/test_tier_honouring.py`. Its Area cell is the number 6, which names no path. `git grep` over tracked `tests/*.py` finds `tier_honouring.py` in four more modules, and none asserts the module's bytes, so none joins the Scope:
  - `tests/test_continuous_mode_contract.py` and `tests/test_runtime_execution_contract.py` assert `references/` text that names the path;
  - `tests/test_wave_driver.py` and `tests/test_wave_driver_2.py` assert a tool name in recorded argv.
  `tests/test_delegated_routing.py`, `tests/test_workflow_codex.py` and `tests/test_wave_driver.py` import `native_records` from the test module, and IMPL-1 leaves that helper and the module's other helpers unchanged.
- **Whole-tree readers, measured.** The 16.12.10 close failed on whole-tree reader classes its writer had not run (`docs/audits/operator-decisions-20261111-1300-161210-integration-repair.md#G-216`). So the classes that read IMPL-1's two files were measured in the probe clone, with `plan/measure/whoreads.py`. Each candidate test ran under an audit hook that records every `open` of either file after the test's modules are imported, and class fixtures were attributed to themselves. A read made by a child process is not observed, and an import does not count as a read.
  - The source of `tools/tier_honouring.py` is read by `tests.test_tier_honouring.MatrixFreedomTests`, `tests.test_finding_prefix_census.FindingPrefixCensusTests`, `tests.test_finding_guard.AttemptedCardSubsetHistoryTests.test_every_reader_of_the_attempted_contract_is_enumerated` and `tests.test_round_evidence.ReceiptRoleCensusTests` (its `setUpClass`).
  - The source of `tests/test_tier_honouring.py` is read by `ReceiptRoleCensusTests` again, and by `tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean`, `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`, `tests.test_falsifiable_card_contract.LifecycleGlobSelectorSweepTests.test_no_tracked_test_module_offends`, `tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests.test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths`, `tests.test_probe_runner.NodeTestInventoryTests.test_the_python_inventory_is_byte_identical_to_the_pre_node_algorithm` and `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`.
  - `tests.test_round_close.MechanicalReportDraftTests`, the other class the 16.12.10 close tripped on, reads neither file and calls `read_plan` 0 times in-process (12 tests, `OK`).
- **Corpus sweep, derived.** The census covered the `corpus-sweep` declarations and each sweep's tracked-path enumeration in the eleven reader modules `GATE_COMMANDS` runs, at the planning base (`plan/measure/sweeps.py`). It finds one sweep whose subject holds a Scope file: `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`, which reads `tracked_records("tests/*.py")`. The other `tests/*.py` and `tools/*.py` enumerations in those modules belong to `whole-tree` tests, listed above. Neither Scope file is a module a gate command runs as a whole `markdown-*` reader, so IMPL-1 carries no `**Gate reader:**` row.
- **v81's landed reading moves for this one guide, as v83 states.** With IMPL-1, `plan-admission --wave 2` on the consumer's committed guide reads the bound cards and exits 0 with `"refusals":[]`. That is consistent with `prepare`, and v83's `## Priced and kept` records it. G-226's `landed` row recorded exit `1` for that same reading at `c3c6573b`. G-229 waives v81's closing outcome, so no outcome of this cycle re-reads that row, and every unbound unreadable line keeps v81's refusal.
- **No consumer reading at planning.** This planner's brief forbids touching `/Users/botmateusz/workspaces/szallas-apps-master`, so the cell's command was not run as written. Its expression ran over the bytes of the same blob, read from the reviewer's retained working tree and identified by blob id (`plan/measure/effect.py`). `## Open at planning` gives the integration owner's route to the committed blob.

Source assumptions carried into the card:
- IMPL-1: the consumer's guide at `ff85a2605f` stays committed and reachable. Its blob stays `52c7c1dd617a6a03c199269643c3709e7bedd0ec`, whose Agent 3 entry has the SHA-256 `b0f53c66d7ef87a76cac4c9570d81f71118766cc7e40131fc72dbcb005424880`. The blob cannot change while the commit exists, and the commit's reachability is v83 Q3, the consumer's.

## Open at planning

- The coordinator commits this package, and prepares its wave, only with no other wave, close-round or protected owner in flight. No commit lands between the wave's cut and its close. If a commit changes either Scope file before the wave is prepared, the writer starts from the then-current HEAD and re-runs the card's reading before editing.
- The parent cycle plan `docs/impl-guides/review-cycle-delivery-20261113-2219.md` and this package's live ledger are the coordinator's, written after this guide (`round_close.py ledger-init`). Neither exists at the planning base.
- X-10 binds the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925`. This planning run's environment carries that same session id (`CLAUDE_CODE_SESSION_ID`). A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act from the operator, or runs the agent natively at its tier. The plan below is otherwise unchanged.
- If the integrator stage commits nothing, `close-round` refuses at the agent's capture step. The integration owner then commits the workstream's bytes through `--commit-index` and records it as a deviation.
- The production-effect readings read the consumer. The integration owner, and later the closing outcome owner, read the committed blob through `C`, a fresh `git clone --shared --no-checkout /Users/botmateusz/workspaces/szallas-apps-master/spa/spacz_web_corp` under this package's evidence root.
  - They run v83 `CR-01`'s own command, and IMPL-1's judgment reading, with the cell's `git -C` path set to `C` and nothing else changed. `git show` of the cell's commit and path reads the same blob either way.
  - They record `git -C "$C" rev-parse ff85a2605f1aa455135433a08cf39bdd04372b8b:docs/plumbrule/impl-guides/operator-findings-20261113-1553-mr1-review-fixes-impl-guide-20261113-1600.md`, which must print `52c7c1dd617a6a03c199269643c3709e7bedd0ec`.
  - The clone checks out no file, so neither `cfg/app.ini` nor `cfg/sync.ini` is read, and nothing is written in the consumer.
  - The consumer's newer commits on `spa-mobile-api-reads` do not matter, because the reading names its commit.
- `ff85a2605f` must stay reachable in the consumer until the closing outcome reads `CR-01` (v83 Q3, the consumer's act). The coordinator tells consumer session spa-24 when 16.12.13 is released (G-228).
- Four modules of the whole-tree gate ran between 762 s and 1,033 s at the baseline (`tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_report_content_contract_3` and `tests.test_terminal_owner`), against the 1,800 s module bound. A timeout under load is no card's failure. The gate owner reruns the whole-tree gate on a quiet host, and records the timeout beside the rerun.
- `CLAUDE.md`'s current-state lines, `version.txt` (16.12.13) and `CHANGELOG.md` change at the release step, after IMPL-1 is verified and `CLAUDE.md`'s readers run (G-228).
- This round's own `close-round --final` has no earlier collection, so it runs no `operator-acts` step. Its full-gate record is no reading of `CR-01`'s effect either way; the consumer reading is.
- There is one closing outcome, for the one root.

Outside this guide's scope, and named so their absence is not read as completion:
- the 56 other refs `finding_guard.py open` lists at the planning base;
- every `## Priced and kept` row of v83: the seven refusals themselves, `judgment_tier_fields` reading every attempted card, v81's guide-time refusal in `plan_admission`, `capture --unadmitted` (G-157), and the consumer's immutable guide `ff85a2605f` and implementation report `4fe903475f`;
- every dropped additive recommendation of v83: a consumer-side decision row read by the plan reader, widening `AGENT_CARD_LIST`, narrowing `judgment_tier_fields` to `--cards`, and an `admitted-state --probe` warning;
- the consumer's own continuation: collecting its waves 2 and 3, `launch-verify` for its round 1, and its closing outcome (G-228: "the consumer may use it later with gap collections for its newer commits");
- the v81 and v82 closing outcomes (G-229).

So IMPL-1 changes no file but its two Scope files. In particular it changes none of these: `tools/round_evidence.py`, `tools/wave_driver.py`, `tools/codex_wave.py`, `tools/delegated_routing.py`, `tools/inner_redispatch.py`, `tools/reader_adjudications.py`, `tools/round_close.py`, `tools/report_preflight.py`, `tests/test_runtime_execution_contract.py`, any `references/` file, any `SKILL.md`, `CLAUDE.md`, anything under `tests/fixtures/`, `version.txt` and `CHANGELOG.md`.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v83.md#CR-01` | `tools/tier_honouring.py` `read_plan`, the one plan reader, owned by IMPL-1, Agent 1. Its 18 call sites in 8 modules inherit the reading, and none changes: `tools/wave_driver.py` `read_wave_agents` (`prepare`), `read_decisions`, `judgment_tier_fields` (`launch-verify`) and `launch_outcome`; `tools/round_evidence.py` `ownership_diagnosis`, `plan_admission`, `effective_repair_guide`, `repair_feasibility`, `declare`, `_capture_unadmitted`, `generate_round` (`collect`) and `admission_cards` (`admitted-state`); `tools/codex_wave.py` `read_wave_agents`; `tools/delegated_routing.py` `override_proof`; `tools/inner_redispatch.py` `admit`; `tools/reader_adjudications.py` `historical_measurement_corrections`; `tools/round_close.py` `package_surfaces`; `tools/tier_honouring.py` `main` | v83 `CR-01` reading, IMPL-1's judgment reading and its three reading leads | Orchestrator integration owner |

Every leg of the finding is code, from the committed guide's bytes to the reader every refusal reads. Two legs are not code:
- the consumer installing 16.12.13 and continuing its own round 1 from its records (G-228), which is the consumer's act;
- the consumer keeping `ff85a2605f` reachable (v83 Q3), which is also the consumer's.

IMPL-1's Edge cases names both.

## Cards

### IMPL-1: `read_plan` reads one operator-bound, unreadable agent entry as the cards its decision binds to the entry's digest, and every other unreadable entry as none

**Source:** `docs/audits/pragmatic-review-report-v83.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** A — the plan reader's bound-entry table, one owner of `tools/tier_honouring.py`
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5999 tests in 3442.4s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `eff0d369be2ee551fba77bbc88faf677fe62bca6`, the 16.12.12 release gate. No path under `tests/`, `tools/` or `references/` changed from that commit to the planning base `b041ce5a`, but the later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_tier_honouring` 17.1 s (89 tests), `tests.test_round_evidence` 397.4 s (228 tests), `tests.test_finding_guard` 344.7 s (180 tests), `tests.test_lightweight_contract` 59.4 s (132 tests), `tests.test_probe_runner` 52.1 s (169 tests), `tests.test_falsifiable_card_contract` 36.0 s (216 tests), `tests.test_gate_reader_scope_contract` 15.4 s (25 tests), `tests.test_finding_prefix_census` 10.0 s (1 test), `tests.test_version_consistency` 1.5 s (32 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

`tools/tier_honouring.py` `read_plan` is the one reader of a guide's execution plan. `_agent_entries_by_wave` yields each `- **Agent …` entry, and `read_plan` takes that entry's cards from `AGENT_CARD_LIST`. The pattern reads only `IMPL-a, IMPL-b` between the bold name's `** — ` and the next ` — `. When it finds nothing, the entry reads `cards=()`.

The consumer guide `spacz_web_corp` `ff85a2605f` is committed and immutable: `docs/plumbrule/impl-guides/operator-findings-20261113-1553-mr1-review-fixes-impl-guide-20261113-1600.md`. Its wave-2 Agent 3 entry writes `— IMPL-4, IMPL-5, IMPL-3, IMPL-6 (in this order) —`. Toolkit 16.12.11's `plan-admission` admitted that line while the guide was editable. v81 made `plan-admission` refuse the class from 16.12.12 on, but only prospectively. Every reader of the plan therefore reads the committed line as no cards. v83 lists the seven routes that then refuse:
- `collect`;
- `collect` with a card subset;
- the integration-only collection;
- `admitted-state`;
- `capture --unadmitted`;
- `launch-verify`, and `launch-outcome`, through `judgment_tier_fields`;
- a successor guide.

`judgment_tier_fields` reads every attempted card, so `launch-verify` refuses the consumer's whole round of nine cards, not only the four that line names.

`CR-01` conditions the refusal instead of paying it at seven sites. A code-owned table maps the SHA-256 of one exact entry to the cards that entry names, in plan order. `read_plan` consults the table only where `AGENT_CARD_LIST` finds no list. Its one entry is the consumer's Agent 3 line, bound by G-228. No reader gains a flag, an overlay or a grammar, and no committed artifact changes. The precedent for an exact, operator-approved identity exception held in code is `HISTORICAL_PATH_COMPONENT_EXCEPTION` in `tests/test_lightweight_contract.py`.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v83.md#CR-01` — Read how: From the toolkit root under measurement: `python3 -c "import subprocess,sys;sys.path.insert(0,'.');from tools import tier_honouring as t,wave_driver as w;g=subprocess.run(['git','-C','/Users/botmateusz/workspaces/szallas-apps-master/spa/spacz_web_corp','show','ff85a2605f1aa455135433a08cf39bdd04372b8b:docs/plumbrule/impl-guides/operator-findings-20261113-1553-mr1-review-fixes-impl-guide-20261113-1600.md'],capture_output=True,check=True,text=True).stdout;print([(a.name,a.wave,a.cards) for a in t.read_plan(w.plan_reading_text(g)) if a.wave==2])"`. It prints the whole list of tuples. This is an exact structural reading, not a substring match

Value at emission: `[('Agent 3', 2, ())]` at `eff0d369`. With `fix.patch` applied it prints `[('Agent 3', 2, ('IMPL-4', 'IMPL-5', 'IMPL-3', 'IMPL-6'))]`

The cell's own line leads with prose, so `close-round --final` records it as a manual row and runs nothing. It reads the consumer's repository, so the integration owner runs it through a no-checkout shared clone (`## Open at planning`). These three leads carry the tests that pin the card, and the final close runs all three:

`tests/test_tier_honouring.py` — From the repository root run `python3 -m unittest tests.test_tier_honouring.PlanReadingTests.test_only_an_exactly_bound_unreadable_line_reads_its_bound_cards`. This is an exact structural reading: the exit status of the test that pins the whole bound table, the bound entry's four cards in plan order, its one-byte negative control and the readable-line control.

`tools/tier_honouring.py` — From the repository root run `python3 -m unittest tests.test_tier_honouring.PlanReadingTests tests.test_tier_honouring.MatrixFreedomTests`. This is an exact structural reading: the exit status of the plan reader's own class, and of the source scan that refuses a vendor, effort or runtime name anywhere in the module, the new comment included.

`tests/test_round_evidence.py` — From the repository root run `python3 -m unittest tests.test_round_evidence.RoundEvidenceTests.test_the_dry_run_refuses_an_agent_line_prepare_cannot_read`. This is an exact structural reading: the exit status of v81's test, which pins that `plan-admission` still refuses an unreadable line nobody bound.

Re-run at the planning base `b041ce5a`:
- The cell's command was not run by this planner, because it reads `/Users/botmateusz/workspaces/szallas-apps-master`, which this planner's brief forbids touching. Its expression was run from the planning base's toolkit root over the retained bytes of blob `52c7c1dd617a6a03c199269643c3709e7bedd0ec`, with `python3 plan/measure/effect.py <retained guide>`. It prints `[('Agent 3', 2, ())]`, the cell's value at emission. The Agent 3 entry's SHA-256 is `b0f53c66d7ef87a76cac4c9570d81f71118766cc7e40131fc72dbcb005424880`, read through `plan_reading_text` and through the raw guide alike.
- The judgment reading over the same bytes (`plan/measure/judgment.py`): `judgment_tier_fields(g, ["IMPL-1", …, "IMPL-9"])` raises `WAVE_DRIVER_JUDGMENT: IMPL-3 needs exactly one reasoning tier`.
- `python3 tools/round_evidence.py plan-admission --guide <retained guide> --wave 2` exits 1 with v81's refusal, `round evidence blocked: wave 2: Agent 3's plan line reads cards [] and tier 'high', which prepare and declare refuse; …`.
- The leads:
  - the first errors at the planning base, where the test does not exist yet;
  - with this card's test over the planning base's `tools/tier_honouring.py`, the first reads `FAILED (errors=1)`, `AttributeError: module 'tools.tier_honouring' has no attribute 'BOUND_AGENT_LINES'`;
  - the second reads `Ran 12 tests`, `OK`;
  - the third reads `Ran 1 test`, `OK`.

With the planned bytes in the probe clone:
- the cell's expression over the same retained bytes prints `[('Agent 3', 2, ('IMPL-4', 'IMPL-5', 'IMPL-3', 'IMPL-6'))]`;
- the judgment reading prints `{'reasoning_tier': 'high', 'required_reasoning_tier': 'high'}`;
- `plan-admission --wave 2` exits 0 with `{"agents":["Agent 3"],"refusals":[],"schema":"guide-plan-admission-v1","wave":2}`;
- the three leads read `OK` (`Ran 1 test`, `Ran 13 tests`, `Ran 1 test`);
- `python3 plan/measure/corpus.py` reads every guide-shaped tracked Markdown file under `docs/`, 121 at planning. None of them gives a different `read_plan` result between the planned table and a cleared one;
- mutation 1 adds a second table entry, `"0" * 64` → `("IMPL-9",)`. It fails the first lead with an `AssertionError` on the whole-table comparison;
- mutation 2 consults the table before `AGENT_CARD_LIST`. It fails the first lead with `Tuples differ: ('IMPL-9',) != ('IMPL-1',)`;
- both mutations were restored, and the first lead reads `OK` again.

Planning checks, run under the published gate's interpreter in the probe clone, one class or test at a time, each `OK`:
- `tests.test_tier_honouring.PlanReadingTests` (`Ran 8 tests`), `MatrixFreedomTests` (`Ran 5 tests`) and `UnassignedAndRefusalTests` (`Ran 22 tests`);
- `tests.test_round_evidence.RoundEvidenceTests.test_the_dry_run_refuses_an_agent_line_prepare_cannot_read`;
- the whole-tree readers `## Triage notes` lists, 19 tests in all: `ReceiptRoleCensusTests` (`Ran 6 tests`), `FindingPrefixCensusTests`, `MatrixFreedomTests` and the seven single tests;
- `python3 -m ruff format --check` and `python3 -m ruff check` over both Scope files, and `python3 -m mypy`: `Success: no issues found in 50 source files`.

#### What to do

1. In `tools/tier_honouring.py`, add `BOUND_AGENT_LINES` beside `AGENT_CARD_LIST`. It maps the SHA-256 hex digest of one exact agent entry, as `_agent_entries_by_wave` yields it, to the cards that line names, in plan order. It holds one entry: `b0f53c66d7ef87a76cac4c9570d81f71118766cc7e40131fc72dbcb005424880` → `("IMPL-4", "IMPL-5", "IMPL-3", "IMPL-6")`. Keep it a plain `dict`, because the test patches it. Its comment names:
   - the binding decision `docs/audits/operator-decisions-20261113-2216-v83-scope-and-v81-v82-outcomes.md#G-228` and the finding `docs/audits/pragmatic-review-report-v83.md#CR-01`;
   - the line it binds: `spacz_web_corp` `ff85a2605f`, the `operator-findings-20261113-1553-mr1-review-fixes` guide, Agent 3;
   - that the key is the digest alone, and that an entry is added only by a new operator decision.
2. In `read_plan`, read the cards from `BOUND_AGENT_LINES.get(hashlib.sha256(entry.encode()).hexdigest(), ())`, but only where `AGENT_CARD_LIST.search(entry)` finds no list. A line whose own list reads never consults the table. Add `import hashlib`. Add no other import, and change nothing else in the module.
3. In `tests/test_tier_honouring.py`, add the prototype's `test_only_an_exactly_bound_unreadable_line_reads_its_bound_cards` to `PlanReadingTests`, with its name, its bound literal and its three controls.
   - Its first assertion compares the literal's digest with `next(iter(TIER.BOUND_AGENT_LINES))`. Replace it with one that compares the whole `TIER.BOUND_AGENT_LINES` to `{<the literal's digest>: ("IMPL-4", "IMPL-5", "IMPL-3", "IMPL-6")}`.
   - The test reads no repository file and calls no lifecycle reader on the live root. That keeps it out of the report-reader and prose-assertion classes of the whole-tree censuses.
4. Leave these unchanged:
   - `read_plan`'s signature, `AGENT_CARD_LIST`, `_agent_entries_by_wave`, and the tier and profile reading;
   - `plan_admission`'s v81 refusal and every caller of `read_plan`;
   - `native_records` and the test module's other helpers.
   Add no CLI flag, overlay, register reader or grammar. Edit no committed lifecycle artifact.

Follow the pattern in: `HISTORICAL_PATH_COMPONENT_EXCEPTION` in `tests/test_lightweight_contract.py`, an exact identity exception bound to one operator approval. The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c27-next-20261112/v83/fix.patch` (SHA-256 `a82b2dee0fcc2634111c96fbe1c8d1ef75724606ae23bab1fe43f7df8b7730bb`) carries steps 1 to 3 in its two hunks. It is evidence. The steps above are what the card delivers: step 1's comment and step 3's first assertion differ from it, and a writer that cannot read it follows the steps.

`MatrixFreedomTests` reads the whole module source, and these fail it:
- the substrings `claude` and `codex`, case-folded, so an absolute path under `workspaces/claude` fails too;
- the words `low`, `medium`, `minimal`, `xhigh`, `xlow` and `verylow`;
- the name of any vendor model family;
- a tier word used as a mapping key.
Write the comment with repository-relative references only.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_round_evidence`, `tests.test_finding_guard`, `tests.test_lightweight_contract`, `tests.test_falsifiable_card_contract` or `tests.test_probe_runner` whole. Run the named classes and tests.

#### Scope
- Files: `tools/tier_honouring.py`, `tests/test_tier_honouring.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `tools/tier_honouring.py` defines `BOUND_AGENT_LINES` with exactly one entry. The key is `b0f53c66d7ef87a76cac4c9570d81f71118766cc7e40131fc72dbcb005424880`, the SHA-256 of the consumer's exact Agent 3 entry as `_agent_entries_by_wave` yields it. The value is `("IMPL-4", "IMPL-5", "IMPL-3", "IMPL-6")`, its cards in plan order. The key is the digest alone (G-228): no guide path, blob or commit is part of it, and `read_plan`'s signature is unchanged. The table's comment names `docs/audits/operator-decisions-20261113-2216-v83-scope-and-v81-v82-outcomes.md#G-228` and `docs/audits/pragmatic-review-report-v83.md#CR-01`.
- [ ] `read_plan` consults the table only for an entry whose own card list `AGENT_CARD_LIST` does not find, and every unbound entry of that kind still reads `()`. `hashlib` is the only import added. `AGENT_CARD_LIST`, `_agent_entries_by_wave`, and the tier and profile reading are unchanged.
- [ ] `PlanReadingTests.test_only_an_exactly_bound_unreadable_line_reads_its_bound_cards` exists and passes, asserting four claims: the whole table equals the one bound entry; the bound literal reads its four cards in plan order; the same literal with `(in this order!)` reads `()`; and a readable line whose digest is patched into the table still reads its own card. With the planning base's `tools/tier_honouring.py` it errors with `AttributeError: module 'tools.tier_honouring' has no attribute 'BOUND_AGENT_LINES'`.
- [ ] Unchanged tests pass by name: the other seven `PlanReadingTests`, `MatrixFreedomTests` (5 tests), `UnassignedAndRefusalTests` (22 tests) and `tests.test_round_evidence.RoundEvidenceTests.test_the_dry_run_refuses_an_agent_line_prepare_cannot_read`.
- [ ] The whole-tree readers measured to read a Scope file pass: `tests.test_round_evidence.ReceiptRoleCensusTests` (6 tests), `tests.test_finding_prefix_census.FindingPrefixCensusTests`, `tests.test_finding_guard.AttemptedCardSubsetHistoryTests.test_every_reader_of_the_attempted_contract_is_enumerated`, `tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean`, `tests.test_falsifiable_card_contract.LifecycleGlobSelectorSweepTests.test_no_tracked_test_module_offends`, `tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests.test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths`, `tests.test_probe_runner.NodeTestInventoryTests.test_the_python_inventory_is_byte_identical_to_the_pre_node_algorithm` and `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`.
- [ ] The corpus sweep whose live subject holds a Scope file passes at the round's result commit: `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`. At the planning base, the census of the `corpus-sweep` declarations in the eleven `GATE_COMMANDS` reader modules derives it as the one sweep whose enumeration (`tests/*.py`) reaches a Scope file.
- [ ] The round changes no file outside the two Scope files. No committed lifecycle artifact is edited, the consumer's guide included, and no CLI flag, overlay or grammar is added.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: from a clean clone of the round's result commit as the toolkit root, with `C` a fresh `git clone --shared --no-checkout` of `/Users/botmateusz/workspaces/szallas-apps-master/spa/spacz_web_corp` (`## Open at planning`), the integration owner runs v83 `CR-01`'s own Read how with the cell's `git -C` path set to `C`, and it prints exactly `[('Agent 3', 2, ('IMPL-4', 'IMPL-5', 'IMPL-3', 'IMPL-6'))]`, where the planning base prints `[('Agent 3', 2, ())]`, the cell's value at emission. The same owner runs `python3 -c "import subprocess,sys;sys.path.insert(0,'.');from tools import wave_driver as w;g=subprocess.run(['git','-C','<C>','show','ff85a2605f1aa455135433a08cf39bdd04372b8b:docs/plumbrule/impl-guides/operator-findings-20261113-1553-mr1-review-fixes-impl-guide-20261113-1600.md'],capture_output=True,check=True,text=True).stdout;print(w.judgment_tier_fields(g,['IMPL-%d'%n for n in range(1,10)]))"` with `<C>` set to `C`, and it prints exactly `{'reasoning_tier': 'high', 'required_reasoning_tier': 'high'}`, where the planning base raises `WaveDriverError` with `WAVE_DRIVER_JUDGMENT: IMPL-3 needs exactly one reasoning tier`. The implementation report records both printed lines, their exit statuses, the toolkit commit, and `git -C "$C" rev-parse` of the cell's blob, which is `52c7c1dd617a6a03c199269643c3709e7bedd0ec`.

#### Edge cases
- The bound entry hashes the same through `plan_reading_text` and through the raw guide, so `prepare`, `launch-verify`, `launch-outcome` and every `round_evidence.py` reader read the same four cards. The planning reading records `b0f53c66…` on both paths.
- An entry one byte away from the bound one still reads `()`, so `prepare`, `declare` and v81's `plan-admission` refusal stand for it. The new test's negative control checks this, and v81's test passes unchanged.
- A readable line never consults the table, even when its digest is bound. The new test's third control checks this, and planning mutation 2 fails it.
- An entry added to the table without a test change turns the new test red, as planning mutation 1 shows.
- No tracked guide of this repository reads differently. At planning, `corpus.py` found no tracked guide-shaped file under `docs/` whose `read_plan` result differs with the table cleared.
- After this card, `plan-admission --wave 2` admits the consumer's committed guide with `"refusals":[]`, consistent with `prepare`. That moves the reading G-226's `landed` row recorded for this one guide, and under G-229 no closing outcome re-reads it. The planning reading records exit 0 with the planned bytes and exit 1 at the base.
- `judgment_tier_fields` reads one judged tier for the consumer's nine attempted cards, so `launch-verify` no longer refuses that round before its admission steps. The production-effect bullet's second reading checks this.
- Not testable here, and why: whether the consumer collects its wave 2 from its retained captures and launches its protected verification after installing 16.12.13. That is the consumer's act (G-228), on records this toolkit does not hold. v83's `fixed/lv2.out` records such a `launch-verify` ending in status `ok` with the prototype.
- Not testable here, and why: whether `ff85a2605f` stays reachable in the consumer until the closing outcome reads `CR-01` (v83 Q3). That is the consumer's.

#### Test scenarios
- **Unit:** `read_plan(guide_text(wave(2, bound)))[0].cards` is `("IMPL-4", "IMPL-5", "IMPL-3", "IMPL-6")` for the consumer's exact line, `()` for the same line with `(in this order!)`, and `("IMPL-1",)` for a readable `IMPL-1` line whose digest is patched into the table with the value `("IMPL-9",)`; `TIER.BOUND_AGENT_LINES` equals the one bound entry. With the planning base's module, the test raises `AttributeError`.
- **Integration:** over the consumer's committed blob, `read_plan(plan_reading_text(g))` for wave 2 is `[('Agent 3', 2, ('IMPL-4', 'IMPL-5', 'IMPL-3', 'IMPL-6'))]`. `judgment_tier_fields(g, IMPL-1 … IMPL-9)` returns `{'reasoning_tier': 'high', 'required_reasoning_tier': 'high'}`. At the planning base the first reads `()`, and the second raises `WAVE_DRIVER_JUDGMENT: IMPL-3 needs exactly one reasoning tier`.
- **Integration:** `round_evidence.py plan-admission --wave 2` over the same blob exits 0 with `"refusals":[]`, where the planning base exits 1 with v81's refusal.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| An operator-bound exact-identity exception in the plan reader: the digest of one immutable agent entry, mapped to the cards a decision approves, read only where the entry's own card list does not read | IMPL-1 | `tools/tier_honouring.py` `BOUND_AGENT_LINES` | IMPL-1 |

Its precedent is `HISTORICAL_PATH_COMPONENT_EXCEPTION` in `tests/test_lightweight_contract.py`. The table grows only by a new operator decision, together with a change to IMPL-1's test.

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and its one agent is delegated. Agent 1 runs through the Claude Workflow delegated pipeline on Codex Luna (the newest release the live catalogue offers) at its strongest accepted effort, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. It is `standard`, and its integrator and fix stages run at that tier. No card needs an operator answer before the wave is prepared. No commit lands between the wave's cut and its close.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: the plan reader's bound-entry table, one owner of `tools/tier_honouring.py`** — IMPL-1 — files: `tools/tier_honouring.py`, `tests/test_tier_honouring.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands are the card's own reading leads plus its own tests. Run a test class or method by name. Never run the whole suite, and never run a module of several hundred seconds whole. Concretely, for IMPL-1:
- `tests.test_tier_honouring` whole, the card's own module (89 tests at the baseline);
- `tests.test_round_evidence.RoundEvidenceTests.test_the_dry_run_refuses_an_agent_line_prepare_cannot_read` by name;
- `tests.test_round_evidence.ReceiptRoleCensusTests` and `tests.test_finding_prefix_census.FindingPrefixCensusTests` as classes;
- the other whole-tree readers by name:
  - `tests.test_finding_guard.AttemptedCardSubsetHistoryTests.test_every_reader_of_the_attempted_contract_is_enumerated`;
  - `tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean`;
  - `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`;
  - `tests.test_falsifiable_card_contract.LifecycleGlobSelectorSweepTests.test_no_tracked_test_module_offends`;
  - `tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests.test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths`;
  - `tests.test_probe_runner.NodeTestInventoryTests.test_the_python_inventory_is_byte_identical_to_the_pre_node_algorithm`;
  - `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`;
- then `python3 -m ruff format --check` and `python3 -m ruff check` over both Scope files, and `python3 -m mypy`.
Never run the cell's command in a writer sandbox, because it reads the consumer.

Run every reading once, serially, from a clean `git clone --shared` of the result under this project's work root, never in the primary checkout. Run them under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset), with `/usr/local/opt/node@22/bin` and `/usr/local/bin` on `PATH`. If a sandbox cannot run one, it is a pending check, and the final close runs it.

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c27-next-20261112`. Its `records.noindex` exists, empty, at planning.
  - Every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c27-next-20261112/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code`. `## Open at planning` names the refusal under another session.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The root is closed once, with `evidence_retention.py close`, after this package reaches `cycle_complete` and its closing outcome is committed. Run no `evidence_retention.py prune --apply` or `sweep --apply` over it before then, because the retained consumer copy under `v83/` is this guide's planning evidence.
- Wave 1. The delegated run `c27-161213-w1` is prepared with `--cards IMPL-1` and closed by `close-round 1 c27-161213-w1 --final`, under the integration owner that `close-round` records. If the integrator stage commits nothing, follow `## Open at planning`.
- Consumer readings. After the writer is integrated, the integration owner runs IMPL-1's two production-effect readings. The toolkit root is a clean clone of the round's final integration commit, and `C` is as `## Open at planning` describes. The implementation report records each printed line, its exit status and the blob id `C` reads.
- Context re-record. None is owed, because relation 3 derived no moved value. Both Scope files print `[]` in the context-budget one-liner. With the planned bytes applied, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`.
  - After the writer is integrated, the integration owner runs that command once.
  - If it prints anything other than `0 files changed`, that is a deviation. The integration owner then re-records before the whole-tree gate, by CLAUDE.md's two-pass route, each pass its own commit. First, `python3 tools/context_budget_rerecord.py apply --advance-provenance` at a clean HEAD writes the interim outputs, which are committed. Then a second `apply --advance-provenance` advances the provenance, which is committed too.
- Whole-tree gate. The orchestrator runs the integrated whole-tree gate once, at the round's final integration commit, under the host lock and on a quiet host (`## Open at planning`). It runs with `/usr/local/opt/node@22/bin` first on `PATH` and with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c27-next-20261112/asystent-frozen-9118d6c0`, the frozen Asystent clone at `9118d6c`.
- Final readings. `close-round --final` runs IMPL-1's three reading leads in its clean clone. The source cell's own line leads with prose and is recorded as a manual row beside them.
- Report kit. Run this round's `round_close.py report-kit` from this repository at the round's final integration commit.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`.
- Release step. Under G-228 the coordinator releases 16.12.13 after IMPL-1 is verified. `CLAUDE.md`'s current-state lines, `version.txt` and `CHANGELOG.md` change at the release, after `CLAUDE.md`'s readers run.
- Closing outcome, at the closing verification-chain head. The owner of `docs/audits/pragmatic-review-report-v83.md` re-runs `CR-01`'s reading through its own fresh `C` (BC-1). It records the judgment reading beside the verdict (BC-2).

## Handoff
- Source: `docs/audits/pragmatic-review-report-v83.md`
- Scope: `docs/audits/pragmatic-review-report-v83.md#CR-01`
- State: `planned`
- Evidence: `uncommitted`; planned at `b041ce5a4624d80ec88d65a5e854f0555c52003e`, where every planning reading ran. Its staged gate and plan admission ran in a shared clone of it
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v83-impl-guide-20261113-2219.md`
