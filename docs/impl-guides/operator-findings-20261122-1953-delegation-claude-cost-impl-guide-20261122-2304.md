# Implementation guide — 16.12.26, second package: the delegated pipeline's Claude cost (operator findings 1953, OP-01 to OP-05) and close-round's own context re-record commit (pragmatic review v104 CR-02)

**Toolkit version:** 16.12.25
**Source:** `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md`, `docs/audits/pragmatic-review-report-v104.md`
**Generated:** 2026-11-23 00:37 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261122-1953-delegation-claude-cost-impl-guide-20261122-2304-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261122-1953-delegation-claude-cost-impl-guide-20261122-2304.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261122-2304.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the second package of 16.12.26. It has two ordered roots and six cards:
- `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md`, the first root. Its five findings are carded as IMPL-1 to IMPL-5 (`OP-01` to `OP-05`). The source is Mateusz's 2026-11-22 list of the delegated pipeline's Claude-side costs (its E-01 and E-02) and his `D2-A` answer to v104's first open question (E-27).
- `docs/audits/pragmatic-review-report-v104.md`, the second root. Only `CR-02` is carded here, as IMPL-6.

`docs/audits/operator-decisions-20261122-2300-v104-routes.md#G-275` routes v104 `CR-02` into this guide: one card, verified and measured with the delegation findings, released in 16.12.26. `#G-276` makes v104's first open question `OP-05`'s sentence and its one context re-record. `#G-277` builds no closure route for a committed pre-admission-blocked verification, and this guide plans none. The floor is `low`, so every finding clears the severity filter. The operator's delivery constraint (`B-09`) is one release for this package, v102's package and v103.

The package stamp `2304` is this planning run's identity: the run started at 23:04 CET on 2026-11-22. The coordinator writes the parent cycle plan under the same stamp after this guide. The planner wrote this guide and its Goal doc off-tree and ran the staged gate and plan admission in a shared clone (`## Planning base and evidence`).

`python3 references/finding_guard.py open --root .` at the planning base lists 64 refs of 1,798 findings. The five `OP` refs of the first root, v104 `CR-01` and `CR-02`, and v103 `CR-01` are among them, all `unplanned`. None of the other 56 is a recurrence of a subject here. Each open ref's own finding row and expected-effects row was matched against the six subjects' keywords: `CLAUDE.md`, `release histor`, `Current state`, `first turn`, `cache write`, `integrator`, `REMEASUREMENT`, `re-measure`, `control row`, `reading row`, `launch.workflow.js`, `interrupted`, `usage limit`, `reattach`, `usage`, `cache_read`, `transcript`, `CODEX-USAGE`, `baseline`, `launch-verify`, `accepted_model`, `FRESH SESSION`, `context step`, `re-record`, `nothing is staged` and `unstaged`. The rows that matched name other subjects:
- `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-02`: a reattaching launcher record at honouring, an accepted trade.
- `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-39` and `#IV-40`: a stale skill count and a stale citation in `CLAUDE.md`, not its size.
- `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-08`: worker terminal records.
- `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-04`, `docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md#OP-01`, `docs/impl-guides/operator-findings-20261006-1112-probe-external-temporary-storage-verify-report-20261006-1940.md#IV-01` and `docs/audits/outcome-review-operator-findings-20260908-2230-round-25-package-20260910-0746.md#EFF-01`: collection ownership and probe storage.
- `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-01` and seven `IV` rows of the v11, v12 and round-23 verifications: vault retrieval, guards and dangling pointers.

Before each finding became a card, its subject's lineage was walked through every finding row in `docs/audits/` and `docs/impl-guides/` that names it. The convergence gate fires for no subject, because no attempted cycle failed to land:
- **`OP-01`, the size of `CLAUDE.md`.** Earlier findings on `CLAUDE.md` were about accuracy, not size: `docs/audits/code-review-report-v12.md#CR-38`, `docs/audits/code-review-report-v14.md#CR-04`, `docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-08` and `docs/audits/latest-changes-review-20261004-0902.md#LCR-25`. None names its per-agent cost. Attempted count 0.
- **`OP-02`, the integrator's readings.** The integrator stage comes from brief row B-10 of `docs/audits/operator-findings-20261008-2231-routing-binding-repair.md`. Later rounds removed its reviewer stage (`docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md#OP-08`). They also gave its table row forms (`docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-16`, `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-05` and `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-21`). Each of those converged, and none weighed the integrator's readings against close-round's. Attempted count 0.
- **`OP-03`, a run's status and the rerun route.** No earlier finding names either. The adjacent `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md#OP-03` (a reattaching launcher's session at honouring) was verified, and its accepted trade is the open `EFF-02` above. Attempted count 0.
- **`OP-04`, a usage reader.** The adjacent subject, a delegation cost baseline, was carded once and closed: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-10`, carded by `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md`. Its spend question, `docs/audits/operator-findings-20260904-0055-open-operator-decisions.md#OP-02`, was closed `rejected` by the operator. No finding named a transcript usage reader. Attempted count 0.
- **`OP-05`, the launch route in `impl-verify`.** `docs/audits/operator-findings-20261005-0917-delivery-followups.md#OP-05` added `--launch-context` to the section's producer invocations and converged; `ProtectedLaunchDocumentationTests` pins it. No finding named `launch-verify` or `accepted_model` there. Attempted count 0.
- **v104 `CR-02`, the context step's unstaged write.** Earlier context-step findings converged: `docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md#OP-04` (a consumer repository without a budget) and `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-08` (the step skipped without a fixture). The v102 guide measured the unstaged write and worked around it by hand; no guide carded it. Attempted count 0.

The paperwork gate does not fire either: no subject had an earlier cycle at all.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row. No card waits for an operator decision.

Mateusz's standing direction is "Bez efektu produkcyjnego nie ma zmiany". Each card's Definition of Done therefore ends in its production reading:
- IMPL-1: the real `CLAUDE.md` is smaller and keeps its ten sections.
- IMPL-2: the real integrator brief that `stages` renders owes no reading or control row.
- IMPL-3: the status read names both workstreams of the retained run `c30-v102-w1` `result ready`.
- IMPL-4: the reader reproduces, from this session's own transcripts, the three medians and the native-versus-delegated comparison.
- IMPL-5: the real `## FRESH SESSION REQUIREMENT` names the route and the stop.
- IMPL-6: the real close commits a re-record the context step wrote.

The cost effect of IMPL-1 and IMPL-2 sits in future runs' transcripts. The source names it an observation for the closing outcome, not a gate: the first-turn cache write of the second launcher of a parallel pair (57,705 and 58,034 tokens in run `c30-v102-w1`), in a run launched by a session started after the release, and the integrator output median against 14,431. IMPL-4's reader reads both.

## Planning base and evidence

- The planning base is `1195950f7ccf43f1c975575d2cb4958e1ca81421`, the commit of G-275 to G-277. The first root was measured at `51b90d90`. `git diff --stat 51b90d90 1195950f` over every Scope file of this guide (`CLAUDE.md`, `tools/workflow_codex.py`, `references/implementation-report-authorship.md`, `tests/test_integrator_brief_rows.py`, `tests/test_delegated_pipeline_integrity.py`, `tests/test_workflow_codex.py`, `review-cycle/SKILL.md`, `impl-verify/SKILL.md`, `tools/wave_driver.py` and `tests/test_wave_driver.py`) is empty. v104 was measured at `fc4d3dad`, whose `tools/wave_driver.py` and `tests/test_wave_driver.py` equal the planning base's.
- Every planning reading ran at the planning base in shared clones under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/dlgplan/`:
  - `rbase`, at the planning base, ran each reading's base value.
  - `rplan` held the planner's stand-in for every card, committed as `71835f50`. A stray census output file sits in that commit; nothing reads it. The two-pass context re-record followed (`d7b94b95`, `10c973bb`), then IMPL-4's step-table row (one more commit). Uncommitted adjustments stood in for IMPL-3's per-workstream output, IMPL-4's function names and IMPL-6's reuse of `context_rerecord_targets()`.
  - The stand-in is planning evidence, not a deliverable. Its sources:
    - `measure/planned.diff` (SHA-256 `9b9949a54d3ec2bb8181aaa3ce01671c83956f31ec90f78998af4a964e46ec67`), the source report's stand-in for `OP-02` to `OP-04`;
    - `../v104/fix.patch` (`2c2dbdc399f94a24f13f3feff380eac0d4ce4b9d8538218fbf055f0cb40fd6b4`), its `tools/wave_driver.py` and `tests/test_wave_driver.py` hunks only;
    - `standin-op01-op05.py` (`17097d78723b5f6699ad4fd603016ba175991b79167539d39ad8924d887a0d04`);
    - `standin-op03-op04-api.py` (`76e049c8237cb89979c741c75042963cf27d19a1bad832ad81bbb5d7864173de`);
    - `standin-cr02-reuse.py` (`0564e8716bf7f36d7f6c48216ba9fae7c13a814a080efd75afb3d0215fe87a9a`);
    - `mutate-cr02.py` (`1553c8e6c1caf5d883fe947c1792434e41b7467396442ac1308279fb10c22551`), IMPL-6's two mutations, each restored;
    - `standin-cr02-stub.py` (`f938fef4725dfe5e5be63a9c066911c3e646cfbfad426e2a57d064e055baff04`), the never-staging stub weighed and not planned, reverted after its reading.
  - `pclone`, at the planning base, ran the staged gate and plan admission over this guide and its Goal doc, staged. It is left in place.
  - The source cells ran verbatim through `plan-readings.py` (`81f6e0a8dc87d6f70ff005e4b546545d9e266c6fff06df9187743e1510b5e3c8`), which reads them from the committed reports with the repository's own `expected_effect_rows`. The reader census ran through `census.py` (`570d81b34a168b88e1860ff1d22279d9c7b8712c292cd227eb8d3145641d2b80`): an audit hook records each `open` of a Scope file while a named test runs. A read made by a child process is not observed.
  - `rbase` and `rplan` are planning scratch, and nothing in this package reads them. The cards cite the stand-in scripts, `planned.diff` and `fix.patch` as evidence a writer may read and need not.
- The toolkit read `16.12.25` from `version.txt`, and that is the version recorded above.
- The whole-tree baseline is the 16.12.26 round-1 close, `Ran 6044 tests in 3526.2s across 124 modules (0 failed)`, run by `python3 tools/concurrent_test_run.py` at `fc4d3dadbfd5cc48230a7197edefd49e5219a842`. `~/.local/state/plumbrule/gate-timings.jsonl` holds 124 module rows at that commit, 6,044 tests in all, each with return code 0. `python3 tools/round_evidence.py gate-reuse --root . --measured fc4d3dad… --head 1195950f…` prints `"reusable":false` with seven changed gate inputs, all lifecycle Markdown under `docs/audits/` and `docs/cycle-state/`. So no run is reused, and the round's own integrated whole-tree run is its measurement.
- After the planning base the coordinator committed three things, none touching a Scope file of this guide:
  - v103 `CR-01`'s inline repair, `b3e8ccba` (`outcome-review/SKILL.md` +3/−3, byte-neutral, and `tests/test_round_close_outcome_resume.py`);
  - v104 `CR-01`'s, `170e9649` (`tools/round_evidence.py` +3 and `tests/test_round_evidence.py` +49);
  - their `landed` rows, G-278 and G-279, in `8a489c75`.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261122-2300-v104-routes.md#G-275`: v104 `CR-02` is one card of this guide, verified and measured with it, released in 16.12.26. Scope: that finding only.
- `docs/audits/operator-decisions-20261122-2300-v104-routes.md#G-276`: v104's first open question becomes `OP-05`, the sentence and its one context re-record.
- `docs/audits/operator-decisions-20261122-2300-v104-routes.md#G-277`: no closure route for a committed pre-admission-blocked verification; no toolkit work.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline. `high` stays native Claude, and protected roles stay under the delegated capability floor.
- `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162`: the coordinator releases 16.12.1 and later patch versions without asking again. `docs/audits/operator-decisions-20261104-1045-v54-joins-16124.md#G-175`: findings admitted together are planned in one guide and released as one version.
- `docs/plumbrule/repo-conventions.md` does not exist in this repository, whose toolkit history predates that inventory. IMPL-4 creates a module; its Context says why no existing tool suffices.

**Deliberately not carded here, and named so the absence is not read as completion.** `docs/audits/pragmatic-review-report-v104.md#CR-01` (❌ crit.) is open at the planning base. Its fix fits `references/inline-repair.md`'s bound (v104: three added lines in one file), and the coordinator repaired it inline while this guide was planned (`170e9649`). A `landed` row committed after the planning base, G-279 in `8a489c75`, closes it. No card plans it, and no Scope here counts its bytes.

The rest of v104 stays as v104 left it. Its second open question is answered by G-277. Its dropped additive recommendation, a retained `delegated_children` list, stays dropped. The first root's open operator question, `C-01` (`B-03`'s longer launcher wait against the five-minute prompt cache), owes no finding: the source records it under `## Considered and excluded`, and no card waits for it. Its other excluded items (P2, P3, P4's full form, the paid paired comparison and B-06's comparison run) are not carded here either.

Choices the sources left to the planner, taken here and not operator decisions:
- **`OP-01`'s move set is named, bullet by bullet.** "Release history and long narrative move out …, and its rules, structure and gates stay" (`B-01`), and changing a rule is out of scope. So a bullet moves only when it is history: no sentence of it states a rule, a gate or a property of the tree that kept text does not already state.
  - The 16 bold release headlines move. `CHANGELOG.md` records each of their releases (A-04).
  - Five more `## Current state` bullets move, each a record of a completed repair or measurement:
    - the asystent-2 repair, a consumer's state on 2026-09-20;
    - the `rejected`/`landed` stripping, a latent fix;
    - "CI is red on every push": its rule is `## Quality gates`' "permanent release gate" paragraph, which also carries the workflow-scoped `gh api` reading;
    - the retention boundary's removal, which the code and its named reader enforce;
    - the two prospective readers: the staged-role gate that catches a new violation is the Conventions rule.
  - The other 38 bullets each state a rule, a gate or a behaviour of the tree that agents act on, so they stay verbatim. Examples: the host gate lock, the chain-head rule, full-gate reuse, the round bound, the context ledger and the checkout-estimator dispositions. A mixed bullet, a rule with its measured history, stays whole. Splitting it would re-wrap a rule's lines.
  - Outside `## Current state`, no paragraph is pure history. `## Lifecycle`'s `landed` paragraph, `## Quality gates`' billing and `SKILL.md`-target paragraphs and the Conventions bullets each pair a rule with its measured reason, so they stay.
  - The moved bullets go, verbatim and in order, into a new `docs/current-state-history.md`. `CHANGELOG.md` holds release notes per version and `docs/pipeline-notes.md` holds operational gotchas, so neither is the home of `CLAUDE.md`'s own narrative. The one relative link among them, `](docs/diagnostics/20260920-1728-asystent-cycle-repair.md)`, is re-rooted to resolve from `docs/`.
- **`OP-02` changes the integrator only.** The fix stage's brief stays byte-identical. It runs only after a failure: one of the 40 delegated stage transcripts measured (2,054 output tokens, E-10). The source puts its start condition out of scope, and it keeps the control row form for its own rows. The reference changes in four places: `### Delegated workstream report fields` item 4, `### Draft and sign`'s "integrator readings", the integrator paragraph and its row requirement. Each clause `RuntimeExecutionContractTests.test_on_demand_reference_carries_authorship_and_workflow_details` pins stays. The seeded-defect test runs `wave_driver.final_readings`, the function both final closes record readings with, in the fast `tests/test_delegated_pipeline_integrity.py`. A full close-round fixture would add minutes for the same assertion, and `tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_records_nonzero_reading_output` already pins that those rows reach `required-readings.json`.
- **`OP-03`'s status read covers the whole run.** "For each workstream of a prepared run" means one call over the run directory. The status read follows `threads`: `--spec <any workstream spec>` reads every `<prefix>.launch.json` beside it and prints one `<prefix>: <state>` line per workstream. A failure state carries `: <reason>` after its plain words.
- **`OP-04`'s reader has a named API** (`read_agent`, `read_workflows`, `codex_usage`) and a `writer` role for native `Agent N — Workstream …` labels, so its leads run at guide time. The coordinator's native-versus-delegated measurement (`compare/result.md`, SHA-256 `3c3d730f72f70059c855e42adef2ecac461aedd039bf609fc0170c739bba86fe`) "feeds its baseline" (B-06). So the card's second production reading reproduces that table from the same transcripts. Both readings were run on the stand-in and print the recorded figures exactly.
- **`OP-04` adds one step-table row, measured as relation 3.** With the stand-in's new `tools/delegation_usage.py`, `tests.test_continuous_mode_contract.StepOwnershipTests` fails twice: `tools/delegation_usage.py: no step of a round names it`. Every shipped tool needs a step in `review-cycle/SKILL.md` `## Which tool performs each step of a round`. So that file joins IMPL-4's Scope. One stand-in row (+104 B, 47,724 B) clears both tests, and `python3 tools/context_budget_rerecord.py check --root .` still prints `context budget: check OK; 0 files changed`, because `review-cycle`'s invocation is 75,179 B under the delivery ceiling and is no family maximum. `python3 tools/skill_payload_budget.py` exits 0.
- **`OP-05`'s sentence has a byte bound, 168 B.** `impl-verify` is the delivery family's maximum, 239,832 B against a 264,000 B ceiling. The ceiling clears the 1.10 floor up to a maximum of 240,000 B. Past that a raise is owed, which `--advance-provenance` cannot ratify. The stand-in adds 147 B.
- **IMPL-6 reads the re-record's outputs from `round_evidence.context_rerecord_targets()`, not the prototype's new path list.** `references/review-lifecycle.md` derives the integration boundary's third source from that function "instead of listing them here". A second hard-coded list of the same three paths is the duplication `impl-verify`'s convention-fit step turns into an `IV`. IMPL-6 keeps the prototype's stub mode, which is the source's own "stub mode and one test". A stub that never stages was measured too: it fails `test_the_inventory_is_the_admitted_diff_the_gate_parser_reads`, whose fixture would then have to track a re-record output at its base.
- **Tiers.** Every card is `standard`. None is `high`: no card on these subjects recorded `failed` or `partial`, and none is a contract rewrite across modules.
  - IMPL-5 edits the verification skill's own instruction, which never goes below `standard`.
  - IMPL-1 meets `economy`'s file and Definition-of-Done conditions, but its subject is the binding instruction file fifteen reader classes pin. Under X-10, `economy` and `standard` resolve the same Codex executor pair, so `economy` would only lower its integrator stage. When uncertain, `standard`.
  - ⚠️ severity selects no tier.
- **One wave, five agents.** File ownership groups IMPL-2 and IMPL-3, which both change `tools/workflow_codex.py` and `references/implementation-report-authorship.md`, into one agent. Each other card is its own component and its own agent. No pair is ordered by a relation, so all five run in wave 1.
- **The four wave relations, derived.**
  - Relation 1: only IMPL-5's Definition of Done states a byte or headroom figure: `impl-verify`'s invocation and the delivery headroom. It is measured over `impl-verify`'s mandatory path, and no other card changes a file on it. The context-budget one-liner of `CLAUDE.md`, in its list form, prints `[]` for every other Scope file. For `review-cycle/SKILL.md`, whose skill is not the maximum, it prints `[(75283, 'delivery')]` at the planning base and `[(75179, 'delivery')]` with the stand-in row. IMPL-1's bytes are its own file's.
  - Relation 2: IMPL-1 creates `docs/current-state-history.md` and IMPL-4 creates `tools/delegation_usage.py` and `tests/test_delegation_usage.py`. No sibling extends them.
  - Relation 3, derived by running the readers that write the values. With every card's stand-in bytes committed, `python3 tools/context_budget_rerecord.py check --root .` exits 1 naming only IMPL-5's figures: `delivery.measured_max_bytes: recorded 239832, live 239979`, `delivery: receipt does not equal live maximum`, `mandated_delivery_round.mandatory_path_bytes: recorded 877908, live 878055` and `mandated_delivery_round.distinct_bytes: recorded 432079, live 432226`. Under `impl-guide/SKILL.md` Step 4 the context-budget re-record is the integration writer's step, so it orders no card.
  - Relation 3, continued. The re-record rewrites one `CLAUDE.md` sentence, the delivery figure in the V3 cut-over bullet. IMPL-1 keeps that bullet byte-identical, so no card rewrites the recorded value and IMPL-1 and IMPL-5 are not ordered. On the stand-in the re-record rewrote that sentence in place in the `CLAUDE.md` IMPL-1 had already shortened.
  - Relation 3, continued. IMPL-4's step-table row (above) is the one value outside the re-record. No other fixture records a value of the Scope files: `skill_payload_budget.py` exits 0 before and after, with `impl-guide` (47,889 B) still the largest skill.
  - Relation 4: no card removes a path. IMPL-1 moves text, and no card's subject exists only after it.
- **No claim conflicts.** IMPL-2 claims the rendered integrator brief owes no reading or control row. IMPL-3 claims a status read and one documented route, in other functions of the same two files, with the same agent running both. IMPL-6 claims only its close steps, IMPL-1 only `CLAUDE.md`'s history, IMPL-5 only one `impl-verify` sentence, and IMPL-4 only a new reader and its row. No change makes another card's observable false.
- **Scope floor, derived.** Each Area cell's tracked paths are covered or named here:
  - `OP-01`'s Area names `CLAUDE.md` (IMPL-1).
  - `OP-02`'s names `tools/workflow_codex.py`, `references/implementation-report-authorship.md` (IMPL-2) and `tools/wave_driver.py` `final_readings`. That last one is left out with its reason: close-round's readings are out of scope by the source's own Execution preview, and IMPL-2 only calls them in its test. IMPL-6 owns `tools/wave_driver.py`.
  - `OP-03`'s names `tools/workflow_codex.py`, `tests/test_workflow_codex.py` and `references/implementation-report-authorship.md` (IMPL-3).
  - `OP-04`'s names a usage reader under `tools/` and `tests/test_delegation_usage.py` (IMPL-4), and `tools/workflow_codex.py`'s `CODEX-USAGE` line. That last one is left out with its reason: the reader reads the published `.out` line and changes no publisher.
  - `OP-05`'s names `impl-verify/SKILL.md` (IMPL-5) and the delivery figures of `tests/fixtures/skill-behaviour/context-budget.json` and `CLAUDE.md`. Those two are left out with their reason: they are the integration owner's re-record outputs, never a card's.
  - v104 `CR-02`'s Area is the number 2. Its Location names `tools/wave_driver.py` and `tests/test_wave_driver.py` (IMPL-6).
  - The test modules whose pinned text a card's bytes change join that card's Scope: `tests/test_integrator_brief_rows.py` and `tests/test_delegated_pipeline_integrity.py` (IMPL-2, measured failing on the stand-in) and `review-cycle/SKILL.md` (IMPL-4, above).
- **Gate reader.** No Scope names a module that `GATE_COMMANDS` runs as a whole `markdown-*` reader, so no card carries `**Gate reader:**`.
- **Whole-tree readers, measured.** The 16.12.10 close failed on whole-tree reader classes its writer had not run (`docs/audits/operator-decisions-20261111-1300-161210-integration-repair.md#G-216`). So the readers of each Scope file were measured on the stand-in with `census.py`, and each card's Definition of Done names the ones that opened its files. The candidates came from two sources: a static scan of every `tests/test*.py` for the Scope paths and the module constants and helpers that name them, transitively; and the v102 guide's census of the tool and test-module sweeps. Every test named in a Definition of Done passed on the stand-in, except the two pins IMPL-2 updates and the step-ownership pair IMPL-4's row satisfies, as each card says. A test that reaches a Scope file only through a child process is a behaviour test this census cannot observe, and the whole-tree gate runs it.
- **Corpus sweeps, derived.** All 101 declared `corpus-sweep` tests of the eleven `GATE_COMMANDS` reader modules ran under `LIFECYCLE_GATE_STAGED_PATHS` set to the Scope files, with the audit hook. The ones that opened a card's file are named in its Definition of Done, and all passed:
  - 15 opened `CLAUDE.md` and 2 the new history file;
  - 27 opened `impl-verify/SKILL.md`, and the same 27 `review-cycle/SKILL.md` in their own run;
  - 16 opened `references/implementation-report-authorship.md`;
  - one opened each test module: `LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`.
- **Self-application, derived.** Each card that changes the delivery machinery this round uses:
  - **IMPL-2 does not change this round's own integrators.** `wave_driver.py prepare` renders the stage briefs from the toolkit at the round base, binds their digests in `calls.json`, and `round_evidence.py declare` checks them with that same toolkit (`workflow_codex.validate_stages`). Close re-renders nothing. So this round's integrators still re-run readings and controls, and their tables read as before. A repair round's `prepare`, after IMPL-2 is integrated, renders the new brief. `workflow_codex.py resume` re-renders from the current toolkit and would refuse `DELEGATED_RESUME_ROUTE` for this run's integrator after IMPL-2's bytes land in the checkout. Close-round integrates only after every stage has returned, so normal flow never needs it. IMPL-3's rerun route reads the retained briefs and is unaffected.
  - **IMPL-6 does not change this round's first final close.** `close_round` runs `close` in its own process, which loaded `tools/wave_driver.py` before the `integrate` step put IMPL-6's bytes on disk. The context step would also refuse anyway: IMPL-5 moves the delivery maximum, and plain `apply` refuses that with IV-02 before writing anything. Measured on the stand-in: `measured_at_commit does not name the current HEAD; refusing to move measured_max_bytes while leaving that provenance line stale (IV-02) — advance it to the wave head first`, exit 2. So this round re-records by the two-pass route (`## Execution plan`). IMPL-6's production effect is a later final close whose cards move a figure but no maximum.
  - **IMPL-1 does not change this round's subagents.** Every subagent loads the coordinating session's copy of `CLAUDE.md` (C-05).
  - **IMPL-3's route already works at the base.** The markers make a rerun of `launch.workflow.js` re-attach (E-18), so this round can use it if a Claude stage is interrupted, before IMPL-3 lands.
- **The context re-record route, measured.** On the stand-in, committed:
  - plain `apply` refuses IV-02 (exit 2) and writes nothing;
  - `apply --advance-provenance` prints `context budget: interim outputs written; provenance is not verified`. It changes `CLAUDE.md` (+1/−1, the delivery figure), `tests/fixtures/skill-behaviour/context-budget.json` (+8/−8) and `tests/test_skill_behaviour.py` (+3/−3, `FLOW_SPEED_CONTEXT_REMEASUREMENT_HISTORY`'s delivery entry);
  - once those are committed, the same command prints `context budget: provenance verified; 1 files changed`, the fixture +2/−2;
  - once that is committed, it prints `context budget: provenance verified; 0 files changed`. `check` then prints `context budget: check OK; 0 files changed` and plain `apply` `context budget: apply OK; 0 files changed`;
  - two output commits land, not v102's one, because a maximum moved. `tests.test_skill_behaviour.ContextCostTests` (46 tests), `VersionConsistencyTests.test_the_context_ledger_agrees_with_the_budget_fixture` and the `tests.test_context_budget_rerecord` tests that read `CLAUDE.md` pass afterwards.
- **No consumer repository is read or changed.** Every reading runs in this repository, on its retained run records and on this session's own transcripts.

Source assumptions carried into the cards:
- A-03: a writer may word the planned lines differently from the stand-in. Each reading keys on what its finding pins, so wording that keeps the pins reads the same.
- A-05: `OP-02`'s reading builds a minimal agent and spec and calls `stages` by keyword. IMPL-2 keeps `stages`'s signature and stage order, so the reading runs at the result commit.
- C-05: a smaller `CLAUDE.md` reaches only the subagents of a session that loaded it.

## Open at planning

- The coordinator writes the parent cycle plan `docs/impl-guides/review-cycle-direct-change-20261122-2304.md` and this package's live ledger after this guide (`round_close.py ledger-init`). Neither exists at the planning base.
- The coordinator's inline repairs of v103 `CR-01` (`b3e8ccba`) and v104 `CR-01` (`170e9649`) landed after the planning base, closed `landed` by G-278 and G-279 (`8a489c75`). They touch no Scope file. If any commit changes a Scope file before the wave is prepared, each writer starts from the then-current HEAD and re-runs its card's readings before editing.
- The coordinator commits this package, and prepares its wave, only with no other wave, close-round or protected owner in flight. No commit lands between the wave's cut and its close, except the integration owner's two re-record commits inside it (`## Execution plan`).
- X-10 binds the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925`, and this planning run's environment carries that session id (`CLAUDE_CODE_SESSION_ID`). A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act from the operator, or runs the agents natively at their tier.
- If an integrator stage commits nothing, `close-round` refuses at that agent's capture step. The integration owner then commits the workstream's bytes through `--commit-index` and records it as a deviation.
- This round's first `close-round 1 c30-dlg-w1 --final` is expected to stop at `close:context` with the IV-02 refusal, before anything is written. That stop is planned, not a defect; the second run follows the two-pass re-record (`## Execution plan`).
- IMPL-3's and IMPL-4's production readings read retained evidence outside the repository, read only. They need it to still exist when the final close and the closing outcome run:
  - the run directory `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-v102-w1/`;
  - this session's Workflow transcripts, `/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-overhead-cuts/04987605-2793-42c9-8947-388e1b544925/subagents/workflows/` (114 workflow directories at planning; the selections are bounded by start time, so later runs do not move them).
  Run no `evidence_retention.py prune --apply` or `sweep --apply` over `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116` until both closing outcomes are committed. Its `dlgplan/`, `v104/`, `compare/` and `records.noindex/c30-v102-w1/` directories are this guide's planning evidence.
- At the baseline the slowest modules of the whole-tree gate ran `tests.test_report_content_contract_2` 1149.4 s, `tests.test_report_content_contract_3` 1096.5 s, `tests.test_report_content_contract` 1076.1 s, `tests.test_delivery_flow_e2e_2` 744.5 s and `tests.test_wave_driver_2` 541.1 s, against the 1,800 s module bound. A timeout under load is no card's failure. The gate owner reruns the whole-tree gate on a quiet host and records the timeout beside the rerun.
- Disk is tight on this host: 12 GiB were free at planning. Every test and reading builds its repositories under a temporary directory it deletes.
- `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change at the one 16.12.26 release step, after every card is verified and `CLAUDE.md`'s readers run. After IMPL-1 the release narrative has its home in `docs/current-state-history.md`, so the release step adds its own history there and in `CHANGELOG.md`, not in `CLAUDE.md`. Otherwise the file regrows.
- There are two closing outcomes, in root order. The first is for `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md` (`OP-01` to `OP-05`), the second for `docs/audits/pragmatic-review-report-v104.md` (`CR-02`, and v104 `CR-01`'s `landed` row, which the root's closing outcome re-reads as its own inline repair).
- The first root's open operator question `C-01` (`B-03`) stays with the coordinator. Nothing here waits for it.

Outside this guide's scope, and named so their absence is not read as completion:
- the other 56 refs `finding_guard.py open` lists at the planning base, and v103 `CR-01` and v104 `CR-01`, which the coordinator repaired inline and closed `landed` (G-278, G-279);
- the first root's excluded items (B-03, P2, P3, P4's full form, the paid paired comparison), G-277's question and v104's dropped `delegated_children` list;
- close-round's readings, the verifier's procedure, the fix stage's start condition and host-side integration without Sonnet (`OP-02`'s out-of-scope cell);
- `wait`, `launch`, `resume` and the markers (`OP-03`'s), and prices and committing any transcript (`OP-04`'s);
- the refusal itself, `wave_driver.py launch-verify`, `tools/protected_runtime_record.py` and any ceiling raise (`OP-05`'s);
- the two-pass `--advance-provenance` route for a moved maximum, which stays the answer there (v104 Question 5);
- the global `CLAUDE.md`, `MEMORY.md`, the skill listing and `AGENTS.md`.

So the round changes no file but the cards' Scope files and the integration owner's re-record outputs: `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` and `CLAUDE.md`'s one delivery sentence. In particular it changes none of these: `tools/context_budget_rerecord.py`, `tools/round_evidence.py` (outside v104 `CR-01`'s inline repair), `tools/round_close.py`, `tools/protected_runtime_record.py`, `tools/lifecycle_gate_dispatch.py`, `references/runtime-execution.md`, `references/review-lifecycle.md`, `start-impl/SKILL.md`, `AGENTS.md`, `README.md`, `version.txt` and `CHANGELOG.md`.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md#OP-01` | The harness loads `CLAUDE.md` into every Workflow subagent's first message; `tools/context_budget_rerecord.py` rewrites its ledger sentence. IMPL-1, Agent 1 | `OP-01`'s reading; IMPL-1's move lead | Orchestrator integration owner |
| `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md#OP-02` | `wave_driver.py prepare` → `workflow_codex.stages` renders the integrator brief → the integrator stage writes `<prefix>.integration.md`; `close-round --final` → `wave_driver.final_readings` records the card readings; the verifier re-measures. IMPL-2, Agent 2 | `OP-02`'s reading; IMPL-2's seeded-defect lead | Orchestrator integration owner |
| `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md#OP-03` | An operator or the coordinator runs `workflow_codex.py status --spec <spec>` → `status` reads the run's markers; the documented route reruns `launch.workflow.js`. IMPL-3, Agent 2 | `OP-03`'s reading; IMPL-3's `c30-v102-w1` status lead | Orchestrator integration owner |
| `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md#OP-04` | The closing outcome or an operator runs `tools/delegation_usage.py` over a Workflow directory and run directories. IMPL-4, Agent 3 | `OP-04`'s reading; IMPL-4's medians and comparison leads | Orchestrator integration owner |
| `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md#OP-05` | The session that launches a verifier reads `impl-verify/SKILL.md` `## FRESH SESSION REQUIREMENT`. IMPL-5, Agent 4 | `OP-05`'s reading; IMPL-5's binding-family lead | Orchestrator integration owner, who also re-records the context figures |
| `docs/audits/pragmatic-review-report-v104.md#CR-02` | `wave_driver.py close-round --final` → `close`: `context` stages the re-record's outputs → `commit` lands them through `lifecycle_gate_dispatch.py --commit-index` → `collect` reads a clean root. IMPL-6, Agent 5 | `CR-02`'s reading; IMPL-6's class and reuse leads | Orchestrator integration owner |

Every leg of `OP-02` to `OP-04` and `CR-02` is code, from its entry to its observable. `OP-01`'s and `OP-05`'s legs are instruction text read by the harness or by a session. Their observables are the text itself, read by the source's commands and by the readers each card names. One leg is not code: the cost effect of `OP-01` and `OP-02` in a later session's transcripts, which the closing outcome observes with IMPL-4's reader and which gates nothing.

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| `CLAUDE.md` keeps standing rules only; release narrative lives in a `docs/` history file | IMPL-1 | `docs/current-state-history.md` | IMPL-1; the 16.12.26 release step |
| A run-level status read over every workstream of a delegated run directory | IMPL-3 | `tools/workflow_codex.py` `status` | IMPL-3; an interrupted run's recovery |
| A transcript usage reader that counts each assistant message once by `message.id` | IMPL-4 | `tools/delegation_usage.py` | IMPL-4; the closing outcome's cost observation |

No card uses another card's pattern, so none orders the plan.

## Cards

### IMPL-1: `CLAUDE.md` moves its release history and five history bullets into `docs/current-state-history.md`

**Source:** `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — `CLAUDE.md`'s release history out
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6044 tests in 3526.2s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fc4d3dadbfd5cc48230a7197edefd49e5219a842`, the 16.12.26 round-1 close. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_version_consistency` 1.7 s (32 tests), `tests.test_binding_behaviour_claim_contract` 5.7 s (12 tests), `tests.test_skill_behaviour` 43.8 s (296 tests), `tests.test_lightweight_contract` 90.2 s (132 tests), `tests.test_runtime_execution_contract` 205.1 s (342 tests), `tests.test_tests_review_contract` 2.1 s (83 tests), `tests.test_context_budget_rerecord` 113.1 s (28 tests), `tests.test_lifecycle_gate_dispatch` 446.5 s (120 tests), `tests.test_finding_guard` 474.7 s (180 tests), `tests.test_falsifiable_card_contract` 47.2 s (217 tests), `tests.test_goal_loop_contract` 137.6 s (38 tests), `tests.test_review_cycle_change_brief_contract` 2.3 s (44 tests), `tests.test_gate_reader_scope_contract` 13.6 s (25 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

Every Workflow subagent loads the project `CLAUDE.md` in its first message, 134 of 134 measured (E-04). The source's reading below sizes the file and its `## Current state` section at the planning base. Sixteen of that section's bullets are bold release headlines whose releases `CHANGELOG.md` records (A-04). Five more record a completed repair or measurement whose standing rule kept text or the code already holds (`## Triage notes`). The other 38 bullets, the dispositions list and every other section state rules, gates and behaviour agents act on, and they stay: "its rules, structure and gates stay". The 21 history bullets move, verbatim and in order, into a new `docs/current-state-history.md` behind one pointer bullet. No existing file is their home: `CHANGELOG.md` holds per-version release notes and `docs/pipeline-notes.md` operational gotchas.

#### Reading at guide time

`docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md#OP-01` — Read how: `python3 -c "L=open('CLAUDE.md',encoding='utf-8').read().split(chr(10));h=[i for i,l in enumerate(L) if l[:3]=='## '];c=[i for i in h if L[i]=='## Current state'];e=[i for i in h if c and i>c[0]];print(len(open('CLAUDE.md','rb').read()),sum(len(l.encode())+1 for l in L[c[0]:(e+[len(L)])[0]]) if c else 0,[L[i] for i in h])"` — from the toolkit root; an exact structural reading of the file's size and of its ATX level-2 headings, read line by line

Value at emission: `101339 55501 ['## Purpose', '## Structure', '## Lifecycle', '## Skill map', '## Design prototype boundary', '## Shared memory', '## Conventions', '## Quality gates', '## Current state', '## Gotchas']` at `51b90d90`. With the planner's stand-in bytes (E-22), which move the 16 release-headline bullets out of `## Current state` behind one pointer line, it prints `77913 32075` and the same ten headings, and the 75 reader tests of E-06 pass. Both runs were executed for this report

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. This lead carries the rest of the card, and the final close runs it:

`CLAUDE.md` — From the repository root run `python3 -c "import re,subprocess as s;B='1195950f7ccf43f1c975575d2cb4958e1ca81421';o=s.run(['git','show',B+':CLAUDE.md'],capture_output=True,text=True,check=True).stdout;n=open('CLAUDE.md',encoding='utf-8').read();h=open('docs/current-state-history.md',encoding='utf-8').read();u=lambda t:[b.strip(chr(10)) for b in re.split(r'\n(?=- |\n|#)',t) if b.startswith('- ')];c=o.split('\n## Current state\n',1)[1].split('\n## ',1)[0];m=[b.replace('](','](docs/') for b in u(h)];d=lambda t:re.sub(r'[0-9]','0',t);print(len(m),sum(b not in o for b in m),sum(b in n for b in m),sum(b not in m and d(b) not in d(n) for b in u(c)))"`. It prints four keys. The first is how many bullets the history file holds. The second is how many of them are not verbatim in the planning base's `CLAUDE.md`, reading the history file's links back from `docs/`. The third is how many are still in `CLAUDE.md`. The fourth is how many base `## Current state` bullets are neither moved nor still in `CLAUDE.md`, with digits masked so the integration owner's re-record of one figure reads as unchanged. proxy: each moved bullet's text as a substring of the base and the new `CLAUDE.md`, and each kept bullet's digit-masked text as a substring of the new `CLAUDE.md`; negative control: the stand-in result with `CLAUDE.md` checked out from the planning base and the history file kept → `21 0 21 0`, which moves the third key.

Re-run at the planning base `1195950f`:
- the cell's command prints `101339 55501` and the ten headings above, exit 0;
- the lead exits 1: `FileNotFoundError: [Errno 2] No such file or directory: 'docs/current-state-history.md'`.

With the planned bytes (the stand-in, `standin-op01-op05.py`, after the integration owner's re-record):
- the cell's command prints `74045 28207` and the same ten headings;
- the lead prints `21 0 0 0`, and its negative control `21 0 21 0`;
- every `CLAUDE.md` reader named in the Definition of Done passes, and `python3 tools/context_budget_rerecord.py check --root .` names no figure this card moves.

#### What to do

1. Create `docs/current-state-history.md`:
   - a level-1 title;
   - one short paragraph saying it holds the release notes and delivery history that `CLAUDE.md` `## Current state` carried until 16.12.26, and that `CHANGELOG.md` records every release;
   - then the moved bullets, verbatim and in their original order. The paragraph is no bullet, so the file's bullets are exactly the moved ones.
   - Re-root the one relative link among them so it resolves from `docs/` (`](docs/diagnostics/20260920-1728-asystent-cycle-repair.md)` becomes `](diagnostics/20260920-1728-asystent-cycle-repair.md)`). Change no other byte of a moved bullet.
2. Take these 21 bullets, whole and with their continuation lines, out of `CLAUDE.md` `## Current state`, and put them in that file. Each is named by its lead:
   - the 16 release headlines: `- **16.12.0:`, `- **16.11.0:`, `- **16.10.0:`, `- **16.9.0:`, `- **Effort calibration**`, `- **Consumer delivery gaps**`, `- **Delivery speed and quality**`, `- **Delivery close and Codex parity**`, `- **SPA consumer delivery gaps**`, `- **Codex rollout compression and recovery**`, `- **Delegation, readiness and cost**`, `- **Self-closing delivery and consumer routes**`, `- **EFF decision closure and refused workstream**`, `- **End-to-end delivery-flow gate and evidence retention**`, `- **Consumer routes and pipeline cuts**` and `- **Delivery overhead cuts**`;
   - the five history bullets: `- The asystent-2 repair aligns dirty-card-first instructions`, ``- A `rejected`/`landed` row conflicting with a planned card is now **stripped**``, `- **CI is red on every push and has been since at least 2026-08-07**`, ``- The retention boundary is **removed** from `references/finding_guard.py` `` and ``- `tests/test_report_content_contract.py` and `tests/test_gate_reader_scope_contract.py` are``.
3. Where the first of them stood, right after the `- Version:` line, put one pointer bullet: ``- The release notes and delivery history this section carried until 16.12.26 are in`` followed by ``  `docs/current-state-history.md`; `CHANGELOG.md` records every release.``.
4. Keep every other byte of `CLAUDE.md`. That includes:
   - the `- Version:` line;
   - the 38 kept bullets, among them the V3 cut-over bullet with its context-ledger sentence and raise commit `3d8e8bf`, which `tests.test_version_consistency` reads and `tools/context_budget_rerecord.py` rewrites;
   - `### Checkout estimator dispositions` and its eight claims;
   - every other section and its ten level-2 headings.
5. Leave these as they are: `AGENTS.md`, `README.md`, `CHANGELOG.md`, `version.txt`, every `SKILL.md`, every reference, every test, and `tests/fixtures/skill-behaviour/context-budget.json`. The context re-record IMPL-5 owes rewrites one `CLAUDE.md` sentence, and it is the integration owner's step, not this card's. Change no rule, gate or heading, and add no test.

Reuse: the section and its leads, which the step reads in place:
- `grep -n '^## Current state$' CLAUDE.md` → hit, line 512;
- `grep -c '^- \*\*' CLAUDE.md` → hit;
- `ls docs/*.md` → `docs/pipeline-notes.md` and `docs/tech-debt.md`, neither of which holds release history. So the file is new.

The stand-in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/dlgplan/standin-op01-op05.py` (SHA-256 `17097d78723b5f6699ad4fd603016ba175991b79167539d39ad8924d887a0d04`) carries this move and pointer, and its `impl_verify` half is IMPL-5's. It is evidence; a writer that cannot read it follows the steps.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_version_consistency`, `tests.test_skill_behaviour`, `tests.test_lightweight_contract`, `tests.test_runtime_execution_contract`, `tests.test_finding_guard`, `tests.test_lifecycle_gate_dispatch` or `tests.test_context_budget_rerecord` whole. Run the named classes and tests.

#### Scope
- Files: `CLAUDE.md`
- New files: `docs/current-state-history.md`
- Dependencies: none

#### Definition of Done
- [ ] `OP-01`'s reading prints, at the round's result commit, a `CLAUDE.md` size of at most 74,400 B, a `## Current state` size of at most 28,600 B, and the same ten level-2 headings in the same order. The planning base prints `101339 55501`, and the stand-in `74045 28207`.
- [ ] The lead prints `21 0 0 0` at the round's result commit: 21 bullets in the history file, each verbatim from the planning base's `CLAUDE.md`, none still in `CLAUDE.md`, and no kept bullet changed but a digit. Its negative control prints `21 0 21 0`, and at the planning base the lead exits 1.
- [ ] `docs/current-state-history.md`'s bullets are exactly the 21 of step 2, in their planning-base order. Its one re-rooted link resolves: `docs/diagnostics/20260920-1728-asystent-cycle-repair.md` is a tracked file.
- [ ] The `CLAUDE.md` readers measured to read the file pass at the round's result commit:
  - `tests.test_version_consistency.VersionConsistencyTests` (32 tests);
  - `tests.test_binding_behaviour_claim_contract.BindingBehaviourClaimTests` (9 tests);
  - `tests.test_skill_behaviour`: `ContextBudgetGotchaTests`, `NamingCellGotchaTests`, `ByteLiteralCaseTests`, `ContextCostTests.test_claude_context_budget_gotcha_derives_the_live_binding_pair` and `ContextCostTests.test_wrong_literal_or_live_derivation_reddens_the_gotcha_guard`;
  - `tests.test_lightweight_contract`: `ReportStagingBulletTests`, and `LightweightContractTests`'s `test_every_reference_is_cited_by_an_active_instruction`, `test_coverage_floor_inventory_is_derived_not_published` and `test_coverage_floor_inventory_check_is_not_vacuous`;
  - `tests.test_runtime_execution_contract`: `TaskClassRoutingPolicyTests.test_top_level_entrypoints_are_neutral_pointers_not_routing_tables` and `RuntimeExecutionContractTests.test_the_two_measuring_runs_rule_now_lives_in_exactly_one_binding_file`;
  - `tests.test_tests_review_contract.InstallationTests`;
  - `tests.test_lifecycle_gate_dispatch.VersionCopyReaderTests`;
  - `tests.test_context_budget_rerecord.ContextBudgetRerecordTests`'s `test_growth_passes_all_existing_readers_and_accumulates_from_since`, `test_check_names_each_stale_field_and_never_writes` and `test_missing_ledger_refuses_before_any_write`.
- [ ] The corpus sweeps whose live subject holds `CLAUDE.md` or `docs/current-state-history.md` pass at the round's result commit:
  - `tests.test_finding_guard.FindingGuardTests.test_both_parsers_read_every_tracked_document_identically`;
  - `tests.test_falsifiable_card_contract`: `CoverageFloorLimitTests` (3 tests) and `ExecutableReadHowTests.test_every_committed_command_shaped_reading_parses`;
  - `tests.test_goal_loop_contract.GoalConditionLengthContractTests.test_the_char_bound_has_exactly_one_home`;
  - `tests.test_lightweight_contract`: `LightweightContractTests.test_every_reference_is_cited_by_an_active_instruction`, `RepeatableArtifactTests.test_no_active_instruction_mints_a_name_from_its_predecessor` and `RepeatableArtifactTests.test_no_active_instruction_names_a_fixed_output_path`;
  - `tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests.test_the_source_report_template_has_exactly_one_non_docs_owner`;
  - `tests.test_runtime_execution_contract`: `ExecutionPlanTierTests`'s `test_the_effort_rule_has_exactly_one_home` and `test_the_uplift_rule_has_exactly_one_home`, and `ManagedProbeWorkspaceContractTests`'s three active-instruction tests;
  - `tests.test_gate_reader_scope_contract.ContractTextTests.test_the_rule_has_exactly_one_home`.
- [ ] After the integration owner's re-record, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. `CLAUDE.md`'s delivery sentence is the one the re-record wrote. The card itself moves no recorded figure: the context-budget one-liner of `CLAUDE.md`, in its list form, prints `[]` for both of its files.
- [ ] The card changes no file outside its two Scope files: `AGENTS.md`, `README.md`, `CHANGELOG.md` and `version.txt` are byte-identical to the planning base, and no committed lifecycle artifact is edited.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- No reader pins a moved line: every `CLAUDE.md` reader the census found passes on the stand-in, with the 21 bullets gone.
- `tests.test_version_consistency`'s context ledger and the re-record's `render_ledger` both find the V3 cut-over bullet under `## Current state`, because it stays. On the stand-in the re-record rewrote its delivery figure in place, and the ledger reader passed.
- A test name documented only in a moved bullet (`test_the_retention_boundary_is_gone_and_nothing_is_deferred`) leaves `INSTRUCTION_DOCS`' subject and still resolves to a defined test. `VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test` passes on the stand-in.
- A reference cited only by a moved bullet would fail `test_every_reference_is_cited_by_an_active_instruction`. None is, and the test passes on the stand-in.
- Not testable here, and why: the first-turn cache write of a later subagent. It needs a session started after the release (C-05), and the closing outcome observes it with IMPL-4's reader.

#### Test scenarios
- **Unit:** the lead prints `21 0 0 0` at the result commit and `21 0 21 0` with the planning base's `CLAUDE.md` restored.
- **Integration:** the readers and corpus sweeps of the Definition of Done pass over the moved text. After the integration owner's re-record, `context_budget_rerecord.py check` reads `CLAUDE.md`'s ledger sentence as current.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: The delegated integrator commits each card and runs its targeted tests only; readings stay with close-round and the verifier

**Source:** `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md#OP-02`
**Severity/Priority:** medium
**Workstream:** B — the integrator brief and the run status
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6044 tests in 3526.2s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fc4d3dadbfd5cc48230a7197edefd49e5219a842`, the 16.12.26 round-1 close. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_integrator_brief_rows` 18.1 s (4 tests), `tests.test_delegated_pipeline_integrity` 10.0 s (32 tests), `tests.test_workflow_codex` 279.0 s (66 tests), `tests.test_workflow_codex_reports` 16.4 s (18 tests), `tests.test_wave_driver_2` 541.1 s (109 tests), `tests.test_runtime_execution_contract` 205.1 s (342 tests), `tests.test_round_evidence` 491.3 s (229 tests), `tests.test_concurrent_test_run` 6.5 s (54 tests), `tests.test_finding_guard` 474.7 s (180 tests), `tests.test_finding_prefix_census` 8.9 s (1 test), `tests.test_protected_runtime_record` 35.3 s (79 tests), `tests.test_falsifiable_card_contract` 47.2 s (217 tests), `tests.test_gate_reader_scope_contract` 13.6 s (25 tests), `tests.test_lifecycle_gate_dispatch` 446.5 s (120 tests), `tests.test_lightweight_contract` 90.2 s (132 tests), `tests.test_probe_runner` 60.5 s (169 tests), `tests.test_version_consistency` 1.7 s (32 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

The Sonnet integrator is the largest Claude-side cost of delegation: it wrote 73.4 % of the delegated stages' output (E-10). Its brief, which `tools/workflow_codex.py` `stages` renders, owes each card a `test` and a `reading` row and a `control` row for a negative control, and `REMEASUREMENT=FAIL` on any failing reading (E-07). The source's reading below lists those four sentences. `close-round --final` runs each card's guide-time readings in a clean clone and records each result (`wave_driver.final_readings`, E-08), and the verifier re-measures every card. No tool reads a `reading` or `control` row back: `_close_agent` reads the integration table only for the corpus-sweep `test` row. The change removes the integrator's reading and control obligations and the reading half of its `REMEASUREMENT` line. The per-card commits, the `Executed-by`/`Fixed-by` trailers, the `test`, `no-test-owed` and `measure-only` rows, the corpus-sweep row and the fix stage stay. One new test seeds a defect in a delegated card's reading and shows close-round's recorded reading carries it. This round's own integrators keep the old brief (`## Triage notes`, self-application).

#### Reading at guide time

`docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md#OP-02` — Read how: `python3 -c "import shutil,sys,tempfile,types;sys.path.insert(0,'.');from pathlib import Path;from tools import evidence_retention as e,workflow_codex as w,claude_models as c;c.resolve=lambda m,f,v:(m,f);d=Path(tempfile.mkdtemp(dir=e.provision_kind(Path('.'),'scratch')));p=d/'codex-A';n=types.SimpleNamespace;s=dict(prefix=str(p),worktree=str(d/'w'),base='HEAD',brief_source=str(d/'g'),stdin=str(p)+'.brief.txt',guide='g.md',interpreter='python3',cards=['IMPL-1'],model='m',effort='e',install_command='none');a=n(workstream='A',label='L',files=(),plan=n(assigned_tier='standard',start_profile='default',cards=('IMPL-1',),name='N'));r=w.stages(agent=a,spec=s,spec_path=Path(str(p)+'.launch.json'),model_evidence={},toolkit=Path('.').resolve());t=Path(r[1]['brief']).read_text(encoding='utf-8');shutil.rmtree(d);q=chr(96)+'reading'+chr(96);print([' '.join(x.split()[:8]) for x in t.split('. ') if q in x])"` — from the toolkit root; proxy: the sentences of the rendered integrator brief that contain the backticked word `reading`, found with `str.split` and `in`; negative control: the same command with `r[0]` (the launcher stage brief) in place of `r[1]` → `[]`, exit 0, at the head and with the stand-in bytes

Value at emission: `` ['Re-run each check the executor return lists under', "Each card's rows of Kind `test` or `no-test-owed`", 'A `control` row records a negative control as', 'A card with no test of its own'] `` at `51b90d90`: the re-run instruction, the per-card row kinds, the control row and the documentation card's required `reading` row. With the stand-in bytes it prints `[]`. Both runs and the control were executed for this report

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. This lead carries the rest of the card, and the final close runs it:

`tests/test_delegated_pipeline_integrity.py` — From the repository root run `python3 -c "import sys,unittest;sys.path.insert(0,'.');r=unittest.TextTestRunner(stream=open('/dev/null','w')).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_delegated_pipeline_integrity.SeededReadingDefectTests'));print(r.testsRun,len(r.failures),len(r.errors))"`. This is an exact structural reading of unittest's own result for the seeded-defect test class of step 3.

Re-run at the planning base `1195950f`:
- the cell's command prints the four sentences above, exit 0, and its negative control prints `[]`;
- the lead prints `1 0 1`: the class is absent, so the loader's one failed test counts as an error;
- `python3 -m unittest tests.test_integrator_brief_rows tests.test_delegated_pipeline_integrity.StageBriefTests` passes; both pin the old sentences.

With the planned bytes (the stand-in's `tools/workflow_codex.py` hunks from `measure/planned.diff`):
- the cell's command prints `[]`, and its negative control `[]`;
- `tests.test_integrator_brief_rows.IntegratorBriefRowsTests.test_no_test_guidance_is_only_in_integrator_brief` and `tests.test_delegated_pipeline_integrity.StageBriefTests.test_integrator_and_fix_briefs_bind_every_command_to_worktree` fail on the old pins, as E-23 measured for the first. Step 3 updates both;
- the lead was not run with planned bytes: the class is this card's.

#### What to do

1. In `tools/workflow_codex.py` `stages`, change the integrator branch only:
   - The re-run sentence: the integrator re-runs each test the executor return lists under `Pending integration checks` at its card's commit, as a `test` row. It runs no card reading and no negative control, and the brief names their owners: `close-round --final`, which runs each card's guide-time readings, and the independent verifier, which re-measures every card.
   - The per-card rows: `test` or `no-test-owed` rows only, each with its command or reason, real exit, observation and full commit IDs.
   - The integrator brief no longer carries the `control` row sentence; the fix brief keeps it.
   - The documentation-card sentence ends at its reason, without "its `reading` row stays required".
   - The `REMEASUREMENT` line: `REMEASUREMENT=FAIL` if any re-run test exited non-zero or missed its card's expectation, else `REMEASUREMENT=PASS`. An executor-declared `FAILED` card or `blocked` state still starts the fix stage.
   - Keep these: the stage order (launcher, integrator, fix), `stages`'s keyword signature (A-05), the commit route and its worktree checks, the trailers, the owned-files section, the record-only rows, the corpus-sweep row, and every byte of the launcher and fix briefs.
2. In `references/implementation-report-authorship.md`, say the same:
   - `### Delegated workstream report fields` item 4 becomes the integrator table with its fresh per-card tests and resulting commit.
   - `### Draft and sign`'s "integrator readings" becomes close-round's recorded readings, the `required-readings.json` the signer already receives.
   - The integrator paragraph: the fresh integrator runs every card's targeted tests and commits the executor's bytes per card. Every card needs its own `test` or `no-test-owed` row. Card readings belong to `close-round --final`, which records them, and to the verifier, which re-measures them. The `control` row form stays only for the fix stage's own rows, and its `REMEASUREMENT` line reads tests.
   - Keep every clause `tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_on_demand_reference_carries_authorship_and_workflow_details` pins, among them `Measured at`, "An unchanged worktree result is `DELEGATED_NO_DELIVERY` and cannot be closed as delivered." and `close.json`.
3. Tests:
   - `tests/test_integrator_brief_rows.py`: `NO_TEST_SENTENCE` follows the new documentation-card sentence. The integrator still carries it exactly once, and the launcher and fix briefs never.
   - `tests/test_delegated_pipeline_integrity.py` `StageBriefTests.test_integrator_and_fix_briefs_bind_every_command_to_worktree`: the `| Card | control | <exact command>` and "never fails remeasurement" assertions bind the fix stage only. The integrator asserts the new re-run sentence, keeps its `writer_checks.py` and executor-declared-`FAILED` assertions, and asserts with `assertEqual` that no sentence of its brief names the backticked `reading` kind, `[]`.
   - Add `SeededReadingDefectTests` to `tests/test_delegated_pipeline_integrity.py`. One test seeds a defect in a delegated card's reading:
     - In a temporary directory, write a minimal guide whose card `IMPL-1` carries a `#### Reading at guide time` lead reading a delivered file, and the delivered file with a seeded defect.
     - Render the integrator brief with `stages` and assert it owes that card no reading row.
     - Run `wave_driver.final_readings` over the directory for `IMPL-1`, and assert with `assertEqual` that the recorded row's result carries the defective value, its non-zero exit appended. The same reading over the clean file records the expected value.
     - Declare `@assertion_subject(PROSE_CONTRACT_SUBJECT)` wherever an assertion reads brief text, as the module's other brief tests do.
4. Leave these as they are: `_close_agent`, `close_receipts`, `completed`, `render_workflow`, `collect`, the fix stage's brief, `tools/wave_driver.py` (`final_readings` and `guide_readings` are only called), `impl-verify/SKILL.md` and every other test module. Add no reading or control requirement anywhere else.

Reuse: the four sentences step 1 edits in place, and the helpers the new test calls:
- `grep -n 'Re-run each check the executor return lists\|control_row = \|its .reading. row stays required\|if any re-run test or reading exited' tools/workflow_codex.py` → hit, lines 925, 877, 935 and 940;
- `grep -n '^def final_readings\|^def guide_readings\|^READING_LEAD' tools/wave_driver.py` → hit, lines 4587, 4529 and 4002;
- `grep -n '^NO_TEST_SENTENCE' tests/test_integrator_brief_rows.py` → hit, line 12;
- `grep -n 'class StageBriefTests' tests/test_delegated_pipeline_integrity.py` → hit, line 797.

The source's stand-in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/dlgplan/measure/planned.diff` (SHA-256 `9b9949a54d3ec2bb8181aaa3ce01671c83956f31ec90f78998af4a964e46ec67`) carries step 1's first three bullets in its first two `tools/workflow_codex.py` hunks. It is evidence. Steps 2 and 3 are this guide's.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_workflow_codex`, `tests.test_wave_driver*`, `tests.test_runtime_execution_contract`, `tests.test_round_evidence`, `tests.test_finding_guard`, `tests.test_lifecycle_gate_dispatch`, `tests.test_lightweight_contract` or `tests.test_probe_runner` whole. Run the named classes and tests.

#### Scope
- Files: `tools/workflow_codex.py`, `references/implementation-report-authorship.md`, `tests/test_integrator_brief_rows.py`, `tests/test_delegated_pipeline_integrity.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-02`'s reading prints `[]` at the round's result commit, and its negative control prints `[]`. The planning base prints the four sentences.
- [ ] The rendered integrator brief still requires one commit per card through `--commit-index`, the `Executed-by`/`Fixed-by` trailers, `test` and `no-test-owed` rows, the record-only rows and the corpus-sweep row. Its `REMEASUREMENT` line names tests only. The launcher and fix briefs `stages` renders for one fixed agent and spec are byte-identical to the planning base's for the same inputs.
- [ ] `stages` keeps its keyword signature and stage order, so `OP-02`'s reading runs unchanged (A-05).
- [ ] The lead prints `<n> 0 0` with `n` equal to `SeededReadingDefectTests`' test count, at least one; the planning base prints `1 0 1`. The test asserts the defect with `assertEqual` on the recorded row's result. With `final_readings`' non-zero-exit suffix removed it fails, and with the delivered file clean it records the expected value.
- [ ] `tests.test_integrator_brief_rows` (4 tests) and `tests.test_delegated_pipeline_integrity.StageBriefTests` pass with the updated pins, and `tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_records_nonzero_reading_output` still passes.
- [ ] `references/implementation-report-authorship.md` names the integrator's targeted tests, close-round's recorded readings and the verifier as this step's owners, and no integrator `reading` or `control` row. `tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_on_demand_reference_carries_authorship_and_workflow_details` and `tests.test_runtime_execution_contract.ReportReadingsInstructionTests` pass.
- [ ] The whole-tree readers measured to read a Scope file pass at the round's result commit:
  - `tests.test_round_evidence.ReceiptRoleCensusTests` (6 tests);
  - `tests.test_concurrent_test_run.TimingLogTests.test_nothing_in_the_repository_reads_the_timing_log_back`;
  - `tests.test_finding_guard.AttemptedCardSubsetHistoryTests.test_every_reader_of_the_attempted_contract_is_enumerated`;
  - `tests.test_finding_prefix_census.FindingPrefixCensusTests`;
  - `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_every_producer_call_site_is_classified_new_or_replay`;
  - `tests.test_falsifiable_card_contract.LifecycleGlobSelectorSweepTests.test_no_tracked_test_module_offends`;
  - `tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests.test_the_live_tree_declares_no_whole_tree_sweep_over_tracked_paths`;
  - `tests.test_lifecycle_gate_dispatch.CycleStateHookTests`'s `test_the_targeted_selection_reaches_the_reader_each_measured_fix_broke` and `test_the_targeted_selection_follows_a_staged_module_through_two_test_modules`;
  - `tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean`;
  - `tests.test_probe_runner.NodeTestInventoryTests.test_the_python_inventory_is_byte_identical_to_the_pre_node_algorithm`;
  - `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`.
- [ ] The corpus sweeps whose live subject holds a Scope file pass at the round's result commit:
  - for `references/implementation-report-authorship.md`, the same sweeps IMPL-1 names for `CLAUDE.md`, and also `tests.test_lightweight_contract.LightweightContractTests.test_every_reference_citation_inside_a_reference_resolves`;
  - for the two test modules, `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` pass over the four Scope files, and `python3 -m mypy` passes.
- [ ] The card changes no file outside its four Scope files. `tools/wave_driver.py`, `impl-verify/SKILL.md` and `tests/test_wave_driver_2.py` are byte-identical to the planning base, and no committed lifecycle artifact is edited.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A documentation card still gets exactly one `no-test-owed` row from the integrator, whose cell names the card DoD's reason, and no `reading` row: `test_no_test_guidance_is_only_in_integrator_brief` pins the new sentence once in the integrator brief.
- A workstream delivering a `tests/` path still owes its corpus-sweep `test` row at its final commit, and close still refuses its absence. `_close_agent` is unchanged.
- An executor-declared `FAILED` card or `blocked` state still starts the fix stage with no failing test row. `render_workflow`'s start condition is unchanged.
- A seeded defect a test would not reach is still recorded by close-round's reading of that card and re-measured by the verifier: the seeded-defect test.
- Not testable here, and why: the integrator's output tokens in a later run. The closing outcome observes them with IMPL-4's reader against E-10's 14,431, as an observation, not a gate.

#### Test scenarios
- **Unit:** the rendered integrator brief has no sentence naming the backticked `reading` kind, and the fix brief still carries the control row form.
- **Unit:** `final_readings` over a seeded-defect file records the defective value with its non-zero exit, and over the clean file the expected value.
- **Integration:** `OP-02`'s reading prints `[]` from the toolkit root, and `test_close_round_final_records_nonzero_reading_output` shows those rows reaching `required-readings.json`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: `workflow_codex.py status` names each workstream's state, and the reference documents the rerun route

**Source:** `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md#OP-03`
**Severity/Priority:** low
**Workstream:** B — the integrator brief and the run status
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6044 tests in 3526.2s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fc4d3dadbfd5cc48230a7197edefd49e5219a842`, the 16.12.26 round-1 close. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_workflow_codex` 279.0 s (66 tests), `tests.test_workflow_codex_reports` 16.4 s (18 tests), `tests.test_runtime_execution_contract` 205.1 s (342 tests), `tests.test_round_evidence` 491.3 s (229 tests), `tests.test_concurrent_test_run` 6.5 s (54 tests), `tests.test_finding_prefix_census` 8.9 s (1 test), `tests.test_protected_runtime_record` 35.3 s (79 tests), `tests.test_lightweight_contract` 90.2 s (132 tests), `tests.test_version_consistency` 1.7 s (32 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

An interrupted delegated run is already safe from a second executor start. Only the wrapper writes `.started`; the launcher's block skips the launch while `.started` or `.done` exists; and `wait` prints `CODEX-EXIT=NOT-COMPLETED` for a wrapper that died without `.done` (E-17). The rerun of run `c30-v102-w1` after the weekly limit started no second executor (E-18). The coordinator resumed the same Workflow run there, `resumeFromRunId` in that run's `notes.md`. What is missing is a reading of where a run stands and a named way back. The CLI offers `run`, `wait`, `collect`, `launch`, `rebind`, `resume` and `threads`, and no reference names `launch.workflow.js` (E-17). The change adds a read-only `status` command over the run's markers and one documented route; `resume` keeps its purpose (C-04).

#### Reading at guide time

`docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md#OP-03` — Read how: `python3 -c "import sys,unittest;sys.path.insert(0,'.');r=unittest.TextTestRunner(stream=open('/dev/null','w')).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_workflow_codex.WorkflowStatusTests'));t=open('references/implementation-report-authorship.md',encoding='utf-8').read();print(r.testsRun,len(r.failures),len(r.errors),len([p for p in t.split(chr(10)*2) if 'launch.workflow.js' in p]))"` — from the toolkit root; proxy: the paragraphs, split at blank lines, that contain the substring `launch.workflow.js`; negative control: the same command with `references/runtime-execution.md` in place of `references/implementation-report-authorship.md` → `1 0 1 0` at the head and `1 0 0 0` with the stand-in bytes, exit 0; the control reaches the paragraph count only

Value at emission: `1 0 1 0` at `51b90d90`: the class is absent, so the loader's one failed test counts as an error, and no paragraph names the route. With the stand-in bytes it prints `1 0 0 1`. Both runs and the control were executed for this report

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. This lead carries the rest of the card, and the final close runs it:

`tools/workflow_codex.py` — From the repository root run `python3 -c "import subprocess as s,sys;r=s.run([sys.executable,'tools/workflow_codex.py','status','--spec','/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-v102-w1/codex-A.launch.json'],capture_output=True,text=True);print(r.returncode,r.stdout.splitlines())"`. This is the production effect on the retained run `c30-v102-w1`, read only: the CLI runs as a real subprocess in script mode, and the reading prints its exit status and stdout lines.

Re-run at the planning base `1195950f`:
- the cell's command prints `1 0 1 0`, and its negative control `1 0 1 0`;
- the lead prints `2 []`: argparse refuses the unknown command `status`.

With the planned bytes (the stand-in's `status` from `measure/planned.diff`, read per workstream by `standin-op03-op04-api.py`):
- the cell's command prints `1 0 0 1`, and its negative control `1 0 0 0`;
- the lead prints `0 ['codex-A: result ready', 'codex-B: result ready']`.

#### What to do

1. In `tools/workflow_codex.py`, add a `status` command beside `wait` and `threads`, and add it to `main`'s command choices.
   - `status --spec <any workstream spec of a run>` reads every `<prefix>.launch.json` in that spec's run directory, in name order.
   - It prints one line per workstream: `<prefix name>: <state>`. The state is exactly one of `Luna still running`, `result ready`, `executor stopped before publishing` or `state cannot be established`, and the last two are followed by `: <reason>`.
   - It reads the markers only:
     - `.done` whose `.out` digest matches, read through `_published`, is `result ready`;
     - `.done` with a mismatched or unreadable receipt is `state cannot be established`;
     - `.started` whose recorded wrapper is alive (`_wrapper_gone` returns `None`) is `Luna still running`;
     - `.started` whose wrapper is gone is `executor stopped before publishing`;
     - no `.started` is `state cannot be established` (A-02).
   - It writes nothing, starts nothing, and exits 0.
2. In `tests/test_workflow_codex.py`, add `WorkflowStatusTests`, placed before the module's `if __name__ == "__main__":` block:
   - one workstream per state, with `.started` naming the test's own live PID, a reaped child's PID, and none, and a `.done` with a matching and a mismatched digest;
   - two workstreams in one run directory, read in one call, printing two lines in name order;
   - the CLI run as a real subprocess, printing the same lines.
   Each asserts with `assertEqual`.
3. In `references/implementation-report-authorship.md` `### Wait, resume and attribution`, add one paragraph documenting the recovery route. An interrupted delegated run, a Claude stage stopped while its executor runs or after it published, is recovered by rerunning the same prepared `launch.workflow.js`; the `.started` and `.done` markers make each launcher re-attach to its executor instead of starting a second one. `workflow_codex.py status --spec <spec>` names each workstream's state first. `workflow_codex.py resume` keeps its own purpose, re-rendering stages from fresh model evidence. This is the one paragraph of the file naming `launch.workflow.js`.
4. Leave these as they are: `wait`, `launch`, `launch_wrapper`, `resume_workflow`, `threads`, `_wrapper_gone`, `_published` and the markers (`OP-03`'s out-of-scope cell). A rerun from a session other than the one X-10 binds is outside this route: `retain`'s second `--workflow-dir` and the cycle's executor act already govern it.

Reuse: the marker readers status calls, and its neighbours:
- `grep -n '^def _wrapper_gone\|^def _published\|^def threads\|^def completion_prefix\|^SPEC_SUFFIX' tools/workflow_codex.py` → hit, lines 1931, 1807, 1988, 61 and 31;
- `grep -n 'choices=("run", "wait", "collect", "launch", "rebind", "resume", "threads")' tools/workflow_codex.py` → hit, line 2054;
- the test home's fixtures: `grep -n '^class ToolchainRulesCommandTests\|^if __name__' tests/test_workflow_codex.py` → hit, lines 2369 and 2444.

The source's stand-in `measure/planned.diff` (SHA-256 `9b9949a54d3ec2bb8181aaa3ce01671c83956f31ec90f78998af4a964e46ec67`) carries a one-workstream `status`, its `main` branch, one test and the reference paragraph. It is evidence. The per-workstream output of step 1 and the tests of step 2 are this guide's.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_workflow_codex`, `tests.test_round_evidence`, `tests.test_runtime_execution_contract` or `tests.test_lightweight_contract` whole. Run the named classes and tests.

#### Scope
- Files: `tools/workflow_codex.py`, `tests/test_workflow_codex.py`, `references/implementation-report-authorship.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-03`'s reading prints `<n> 0 0 1` at the round's result commit, with `n` equal to `WorkflowStatusTests`' test count, at least three: one per state group, the two-workstream run and the CLI. Its negative control prints `<n> 0 0 0`. The planning base prints `1 0 1 0`.
- [ ] The lead prints `0 ['codex-A: result ready', 'codex-B: result ready']` at the round's result commit, where the planning base prints `2 []`. The implementation report records the printed line and the toolkit commit.
- [ ] `status` writes no file and starts no process. `WorkflowStatusTests` asserts the run directory's file list before and after a call with `assertEqual`.
- [ ] `tests.test_workflow_codex_reports`'s `threads` CLI tests and `tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_on_demand_reference_carries_authorship_and_workflow_details` pass.
- [ ] The whole-tree readers measured to read a Scope file pass at the round's result commit: the census readers IMPL-2 names for `tools/workflow_codex.py` and the test modules.
- [ ] The corpus sweeps whose live subject holds a Scope file pass: those IMPL-2 names for `references/implementation-report-authorship.md`, and `LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` pass over the three Scope files, and `python3 -m mypy` passes.
- [ ] The card changes no file outside its three Scope files, and no committed lifecycle artifact is edited.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A run whose two workstreams sit in different states prints one line each, in name order, never the first one only: the two-workstream test.
- A `.done` whose digest does not match its `.out` reads `state cannot be established`, never `result ready`: the mismatched-digest case.
- A workstream whose launcher never copied its brief has neither marker and reads `state cannot be established` (A-02).
- A recorded PID reused by an unrelated live process reads `Luna still running`, as `wait` already does. Not testable here, and why: the PID cannot be made to recycle in a test, and `_wrapper_gone` is unchanged.

#### Test scenarios
- **Unit:** each marker combination maps to its one state, with the two failure states carrying a reason.
- **Integration:** the CLI as a subprocess over a two-workstream fixture prints two lines, and the lead over `c30-v102-w1` prints both `result ready`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-4: A usage reader counts each Workflow transcript message once and adds each run's Codex usage

**Source:** `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md#OP-04`
**Severity/Priority:** low
**Workstream:** C — the delegation usage reader
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6044 tests in 3526.2s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fc4d3dadbfd5cc48230a7197edefd49e5219a842`, the 16.12.26 round-1 close. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_continuous_mode_contract` 2.7 s (62 tests), `tests.test_review_cycle_change_brief_contract` 2.3 s (44 tests), `tests.test_guide_me_contract` 0.9 s (13 tests), `tests.test_full_measurements_contract` 2.0 s (17 tests), `tests.test_tests_review_contract` 2.1 s (83 tests), `tests.test_skill_payload_budget` 1.0 s (31 tests), `tests.test_skill_behaviour` 43.8 s (296 tests), `tests.test_round_evidence` 491.3 s (229 tests), `tests.test_concurrent_test_run` 6.5 s (54 tests), `tests.test_finding_guard` 474.7 s (180 tests), `tests.test_finding_prefix_census` 8.9 s (1 test), `tests.test_protected_runtime_record` 35.3 s (79 tests), `tests.test_lightweight_contract` 90.2 s (132 tests), `tests.test_runtime_execution_contract` 205.1 s (342 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

No toolkit code reads Claude usage from transcripts, and `references/runtime-execution.md` records that no delegation cost baseline exists (E-20). A hand reading double-counts. The harness writes one transcript line per content block and repeats the message's whole `usage` on each, so summing lines reads the medians 1.69 to 2.05 times too high (E-10). No existing tool reads transcripts for usage: `git grep cache_read_input_tokens -- tools references` is empty. `durable_projection.py` reads only a report's embedded cost receipt, and `claude_models.py record-probes` reads model and effort, not tokens. So the reader is a new module. It also needs one row in `review-cycle/SKILL.md`'s step table, because every shipped tool needs a step (`## Triage notes`, relation 3). The source names three medians as its acceptance. The coordinator's native-versus-delegated measurement of IMPL-1 of the v102 guide (`compare/result.md`) feeds the baseline (B-06), so the reader reproduces it too.

#### Reading at guide time

`docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md#OP-04` — Read how: `python3 -c "import sys,unittest;sys.path.insert(0,'.');r=unittest.TextTestRunner(stream=open('/dev/null','w')).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_delegation_usage.DelegationUsageTests'));print(r.testsRun,len(r.failures),len(r.errors))"` — from the toolkit root; an exact structural reading of unittest's own result

Value at emission: `1 0 1` at `51b90d90`: the module is absent, so the loader's one failed test counts as an error. With the stand-in bytes it prints `1 0 0`, and the stand-in reader prints the three medians over E-10's selections, 4,570.5, 14,431 and 42,643. Both runs were executed for this report

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. These two leads carry the rest of the card, and the final close runs each:

`tools/delegation_usage.py` — From the repository root run `python3 -c "import statistics as m,sys;sys.path.insert(0,'.');from pathlib import Path;from tools.delegation_usage import read_workflows;a=read_workflows(Path('/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-overhead-cuts/04987605-2793-42c9-8947-388e1b544925/subagents/workflows'));o=lambda r:r['usage']['output_tokens'];print(m.median([o(r) for r in a if r['role']=='launcher' and r['started']<'2026-11-22T18:51']),m.median([o(r) for r in a if r['role']=='integrator' and r['model']=='claude-sonnet-5-5' and r['started']<'2026-11-22']),m.median([o(r) for r in a if r['role']=='writer' and r['model']=='claude-opus-5-5' and r['started']<'2026-11-22T19:41']))"`. This is the source's acceptance, read only from this session's transcripts. It prints the output-token medians over E-10's three selections (C-06): launchers started before 2026-11-22T18:51Z, `claude-sonnet-5-5` integrators started before 2026-11-22, and the `claude-opus-5-5` native writers started before E-10's second reading at 19:41Z. The time bounds keep the selections fixed while the session's transcript directory grows: the two writers started on 2026-11-15.

`tools/delegation_usage.py` — From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tools.delegation_usage import read_workflows,codex_usage;a={r['agent']:r for r in read_workflows(Path('/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-overhead-cuts/04987605-2793-42c9-8947-388e1b544925/subagents/workflows'))};u=lambda r:(r['messages'],r['usage']['cache_creation_input_tokens'],r['usage']['cache_read_input_tokens'],r['usage']['output_tokens']);c=codex_usage(Path('/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-v102-w1'))['codex-A'];print([u(a[k]) for k in ('agent-ac692dcc647cb7d40','agent-ae9200afd53579b18','agent-a0044fc0236cc1522','agent-a6e05f9fc73750043')],(c['input_tokens'],c['cached_input_tokens'],c['output_tokens'],c['reasoning_output_tokens']))"`. This is the comparison. It prints messages, cache writes, cache reads and output for four agents, then executor A's Codex input, cached input, output and reasoning output from `codex-A.out`'s `CODEX-USAGE` line. The agents are launcher A's first and resumed runs and integrator A in `wf_c17ecb9d-5df`, and the native writer in `wf_5afcad15-bf5`.

Re-run at the planning base `1195950f`:
- the cell's command prints `1 0 1`;
- both leads exit 1: `ModuleNotFoundError: No module named 'tools.delegation_usage'`.

With the planned bytes (the source's stand-in reader from `measure/planned.diff`, with `read_workflows` and `codex_usage` from `standin-op03-op04-api.py`):
- the cell's command prints `1 0 0`;
- the medians lead prints `4570.5 14431.0 42643.0`;
- the comparison lead prints `[(7, 83881, 411499, 1936), (4, 86482, 245711, 4068), (13, 180057, 1160455, 8089), (41, 363508, 5708307, 34845)] (20836079, 20516992, 124107, 93674)`. That is `compare/result.md`'s table exactly;
- without IMPL-4's step-table row, `tests.test_continuous_mode_contract.StepOwnershipTests` fails twice on `tools/delegation_usage.py: no step of a round names it`. With the row it passes.

#### What to do

1. Create `tools/delegation_usage.py`, a read-only reader that calls no model and writes nothing except an explicit output file:
   - `read_agent(transcript: Path) -> dict[str, Any]` counts each assistant message once by `message.id`, the first line carrying the id. It returns `messages`, `started` (the first timestamp) and `usage`, the sums of `input_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens` and `output_tokens`. A non-assistant line, or an assistant line with no `message.id`, is no message.
   - `read_workflows(root: Path) -> list[dict[str, Any]]` reads every `wf_*/agent-*.jsonl` with its `.meta.json`. Each row is `read_agent`'s record for that transcript, with `messages`, `started` and `usage`, plus `workflow`, `agent` (the transcript's stem), `description`, `model` and `role`, the role read from the description: `launcher` for `impl:<workstream>:<tier>:codex-…`, `integrator` for `integrator:…`, `fix` for `fix:…`, `writer` for `Agent <n> — Workstream …`, else `other`.
   - `codex_usage(run_dir: Path) -> dict[str, dict[str, int]]` reads each `<prefix>.out`'s `CODEX-USAGE=` usage, keyed by prefix name. A receipt whose usage is `unavailable` is absent.
   - A CLI, `python3 tools/delegation_usage.py <workflows dir> [--run-dir DIR …] [--role R] [--model M] [--started-before ISO] [--json OUT]`, prints per-agent rows, per-role medians and totals of the four Claude fields, and each run's Codex usage.
   - It imports only the standard library. If it ever imports `tools.`, `CLAUDE.md`'s script-mode guard applies. It passes `mypy --strict`, the repository's mypy configuration.
2. Create `tests/test_delegation_usage.py` with `DelegationUsageTests` over synthetic transcripts written to a temporary directory:
   - two assistant messages with distinct ids in one transcript count 2, summed per field;
   - one id repeated on three lines counts once, where summing lines would triple it;
   - two transcripts of one workflow stay two agents;
   - a `user` line carrying a `usage` and an assistant line without an id add nothing;
   - each role prefix maps to its role, and an unknown description to `other`;
   - `codex_usage` reads a `CODEX-USAGE` line and treats `unavailable` as absent;
   - the CLI runs as a real subprocess and prints per-role medians.
   Each asserts with `assertEqual`.
3. In `review-cycle/SKILL.md` `## Which tool performs each step of a round`, add one row naming `<resolved-toolkit>/tools/delegation_usage.py`, for example "read a run's per-role Claude and Codex token usage". The stand-in row is 104 B; keep the file under the 48,000 B target.
4. Leave these as they are:
   - `tools/workflow_codex.py`, the `CODEX-USAGE` publisher, which is read and never changed;
   - `references/runtime-execution.md` `### Delegation cost baseline`, because the comparison is recorded separately (B-06);
   - every transcript and run record, none of which is committed or copied into the repository.
   Add no price or cost estimate.

Reuse: none for the reading itself, and the step table in place:
- `git grep -n 'cache_read_input_tokens\|cache_creation_input_tokens' -- tools references` → none (exit 1). The only `message["id"]` reads under `tools/`, in `tools/codex_runtime.py`, are JSON-RPC request ids, not transcript messages;
- `grep -n '^## Which tool performs each step of a round' review-cycle/SKILL.md` → hit, line 415;
- `grep -n 'durable_projection.py' review-cycle/SKILL.md` → hit, line 449, the row the stand-in's follows.

The stand-in reader in `measure/planned.diff` (SHA-256 `9b9949a54d3ec2bb8181aaa3ce01671c83956f31ec90f78998af4a964e46ec67`) and `standin-op03-op04-api.py` (`76e049c8237cb89979c741c75042963cf27d19a1bad832ad81bbb5d7864173de`) are evidence: untyped, unformatted and with one test. Steps 1 to 3 are this guide's.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_skill_behaviour`, `tests.test_round_evidence`, `tests.test_finding_guard`, `tests.test_lightweight_contract` or `tests.test_runtime_execution_contract` whole. Run the named classes and tests.

#### Scope
- Files: `review-cycle/SKILL.md`
- New files: `tools/delegation_usage.py`, `tests/test_delegation_usage.py`
- Dependencies: none

#### Definition of Done
- [ ] `OP-04`'s reading prints `<n> 0 0` at the round's result commit, with `n` equal to `DelegationUsageTests`' test count, at least seven, one per claim of step 2. The planning base prints `1 0 1`.
- [ ] The medians lead prints `4570.5 14431.0 42643.0` at the round's result commit, the coordinator's medians from the same transcripts. The planning base exits 1.
- [ ] The comparison lead prints `[(7, 83881, 411499, 1936), (4, 86482, 245711, 4068), (13, 180057, 1160455, 8089), (41, 363508, 5708307, 34845)] (20836079, 20516992, 124107, 93674)`, `compare/result.md`'s figures. The planning base exits 1. The implementation report records both leads' lines and the toolkit commit.
- [ ] `review-cycle/SKILL.md` carries one step-table row naming `tools/delegation_usage.py`, and no other line of it changes. `tests.test_continuous_mode_contract` passes whole (62 tests), its `StepOwnershipTests` included, and `python3 tools/skill_payload_budget.py` exits 0 with `review-cycle` under the 48,000 B target.
- [ ] `python3 tools/context_budget_rerecord.py check --root .` names no figure this card moves. The context-budget one-liner prints `[(<h>, 'delivery')]` for `review-cycle/SKILL.md`, with `h` the planning base's 75,283 less the row's bytes (75,179 with the 104 B stand-in row), and `[]` for the two new files.
- [ ] The whole-tree readers measured to read a Scope file pass at the round's result commit. These are the tool and test-module census readers IMPL-2 names, and the `review-cycle/SKILL.md` readers:
  - `tests.test_continuous_mode_contract`;
  - `tests.test_falsifiable_card_contract.RoutingPolicyProbeContractTests`;
  - `tests.test_full_measurements_contract`;
  - `tests.test_goal_loop_contract`'s `IndependentMeasurementRoutingTests` and `MechanicalTerminalAttestationTests`;
  - `tests.test_guide_me_contract`;
  - `tests.test_lightweight_contract.TriageVerdictDecayContractTests`;
  - `tests.test_report_content_contract_2`'s `ReviewCycleTerminationContractTests` and `SubjectRecurrenceContractTests`;
  - `tests.test_review_cycle_change_brief_contract`;
  - `tests.test_review_cycle_phase_contract.CycleAContinuationDocumentationTests`;
  - `tests.test_round_close.LedgerInitInstructionTests`;
  - `tests.test_skill_behaviour`'s `AgentRecoveryBriefTests`, `PhaseOrderingInstructionsTests`, `ReMeasurementBranchTests`, `ReMeasurementScopeGuardTests`, `ReadOnlyAgentClassTests`, `ReviewCycleSeverityMappingCitationTests`, `RuntimeExecutionBriefTests` and `TerminalBlockOperatorRoutingTests`;
  - `tests.test_tests_review_contract` and `tests.test_skill_payload_budget`.
- [ ] The corpus sweeps whose live subject holds a Scope file pass at the round's result commit: the 27 `SKILL.md` sweeps IMPL-5 names, which opened `review-cycle/SKILL.md` too, and `LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record` for the new test module.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` pass over the two new files, and `python3 -m mypy` passes with `tools/delegation_usage.py` in its scope.
- [ ] The card changes no file outside its three Scope files, and no transcript or run record is added to the repository.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A message whose content the harness split into three lines counts once, and its usage once: the repeated-id test. Summing lines would read it three times, as E-10 measured.
- A transcript that ended on `usage_limit_reached` still reads its messages so far: launcher `agent-ac692dcc647cb7d40` reads 7 messages in the comparison lead.
- The `.meta.json` model may be an alias, like the compare arm's `sonnet`. The reader reports it as written, and the medians select by the canonical model ID, so the alias arm stays out of the Sonnet integrator selection.
- A run whose executor published no usage (`CODEX-USAGE=unavailable`) reads as absent, never as zero.
- Not testable here, and why: the cost effect of IMPL-1 and IMPL-2 on a later session's transcripts, which the closing outcome reads with this reader as an observation, not a gate.

#### Test scenarios
- **Unit:** per-message dedup by `message.id` within one transcript, across lines, and across transcripts; excluded lines add nothing; role mapping; `codex_usage` reading and absence.
- **Integration:** the CLI as a subprocess over a synthetic workflows directory prints per-role medians, and the two leads reproduce the recorded figures from this session's transcripts.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-5: `impl-verify`'s fresh-session section names `wave_driver.py launch-verify` and the `accepted_model` stop

**Source:** `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md#OP-05`
**Severity/Priority:** low
**Workstream:** D — `impl-verify`'s launch route
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6044 tests in 3526.2s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fc4d3dadbfd5cc48230a7197edefd49e5219a842`, the 16.12.26 round-1 close. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_runtime_execution_contract` 205.1 s (342 tests), `tests.test_skill_payload_budget` 1.0 s (31 tests), `tests.test_skill_behaviour` 43.8 s (296 tests), `tests.test_lightweight_contract` 90.2 s (132 tests), `tests.test_falsifiable_card_contract` 47.2 s (217 tests), `tests.test_finding_guard` 474.7 s (180 tests), `tests.test_goal_loop_contract` 137.6 s (38 tests), `tests.test_gate_reader_scope_contract` 13.6 s (25 tests), `tests.test_review_cycle_change_brief_contract` 2.3 s (44 tests), `tests.test_lifecycle_gate_dispatch` 446.5 s (120 tests), `tests.test_artifact_roots` 4.5 s (3 tests), `tests.test_full_measurements_contract` 2.0 s (17 tests), `tests.test_naming_ceiling_contract` 0.8 s (4 tests), `tests.test_version_consistency` 1.7 s (32 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

`impl-verify/SKILL.md` requires a freshly launched sub-agent whose launch call carries explicit model and effort selectors. It names neither the route that assembles that launch, `wave_driver.py launch-verify`, nor where a launch without them ends (E-29). The source's reading below reads both absent at the planning base. A consumer launched `/impl-verify` through a bare `Agent` call and was refused at preflight on `missing_admission_coordinate: accepted_model` (E-28), and the refusal stays by design. The change is one sentence. `impl-verify` is the delivery family's maximum, so the sentence owes one context re-record, which is the integration owner's step, and no ceiling raise if it adds at most 168 B (`## Triage notes`).

#### Reading at guide time

`docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md#OP-05` — Read how: `python3 -c "import sys;sys.path.insert(0,'.');from tests.contract_support import section_body;b=' '.join(section_body(open('impl-verify/SKILL.md',encoding='utf-8').read(),'## FRESH SESSION REQUIREMENT').split());print(len(b),'wave_driver.py launch-verify' in b,'accepted_model' in b)"` — from the toolkit root; proxy: the substrings `wave_driver.py launch-verify` and `accepted_model` in the whitespace-normalised body that the section's own pinning reader cuts; negative control: the same command with `## MUTATION-PROBE WORKSPACE` in place of `## FRESH SESSION REQUIREMENT` → `1711 False False`, exit 0, at the head and with the stand-in bytes

Value at emission: `3347 False False` at `fb3f0332`: the section names neither. With the stand-in bytes (E-30) it prints `3494 True True`. Both runs and the control were executed for this report

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. This lead carries the rest of the card, and the final close runs it:

`impl-verify/SKILL.md` — From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_files,invocation_bytes,load_fixture;t=__import__('pathlib').Path(sys.argv[1]).resolve();f=load_fixture('families.json')['families'];b=load_fixture('context-budget.json')['families'];print(sorted((b[n]['ceiling_bytes']-max(invocation_bytes(s) for s in p['skills'] if t in invocation_files(s)),n) for n,p in f.items() if any(t in invocation_files(s) for s in p['skills'])))" impl-verify/SKILL.md`. This is `CLAUDE.md`'s context-budget one-liner in its list form. It prints the delivery ceiling minus `impl-verify`'s live invocation: 264,000 B minus 239,832 B plus this card's growth.

Re-run at the planning base `1195950f`:
- the cell's command prints `3347 False False`, and its negative control `1711 False False`;
- the lead prints `[(24168, 'delivery')]`;
- `wc -c impl-verify/SKILL.md` reads 46,476 B.

With the planned bytes (the stand-in's two lines, `standin-op01-op05.py`):
- the cell's command prints `3494 True True`, and its negative control `1711 False False`;
- the lead prints `[(24021, 'delivery')]`, and `wc -c` reads 46,623 B, +147 B;
- `tests.test_runtime_execution_contract.RuntimeExecutionContractTests`'s `test_impl_verify_requires_a_launched_verifier_with_explicit_selectors` and `test_every_admission_mandating_skill_requires_a_launched_sub_agent`, and `ProtectedLaunchDocumentationTests` (3 tests), pass;
- `python3 tools/skill_payload_budget.py` exits 0;
- `python3 tools/context_budget_rerecord.py check --root .` exits 1 on the four delivery figures, and passes after the integration owner's two-pass re-record (`## Triage notes`).

#### What to do

1. In `impl-verify/SKILL.md` `## FRESH SESSION REQUIREMENT`, right after the paragraph requiring the freshly launched sub-agent with explicit model and effort selectors, add one sentence: `wave_driver.py launch-verify` assembles that launch, and a bare `Agent(prompt)`, with no explicit `model` and `effort`, stops at preflight on `missing_admission_coordinate: accepted_model`. Add at most 168 B to the file.
2. Keep the section's three `LAUNCHED_ADMISSION_PHRASES` and every bold span byte-identical. Every bold span naming `session` must still name `launch`. Add no producer invocation: a paragraph naming `protected_runtime_record.py` with `--state`, `--dispatch-calls` or `--native` must carry `--launch-context <…>`.
3. This card's bytes owe one context re-record: `delivery.measured_max_bytes`, its receipt and `mandated_delivery_round`'s two figures in `tests/fixtures/skill-behaviour/context-budget.json`, the delivery entry of `tests/test_skill_behaviour.py`, and `CLAUDE.md`'s delivery sentence. The writer does not run it. Under `impl-guide/SKILL.md` Step 4 the context-budget re-record is the integration writer's step, and a delegated writer never commits, so `--advance-provenance` could not read the card's bytes from a commit in its worktree. The integration owner runs it by the two-pass route (`## Execution plan`).
4. Leave these as they are: every other sentence of `impl-verify/SKILL.md`, the refusal, `wave_driver.py launch-verify`, `tools/protected_runtime_record.py`, every ceiling in the fixture, and every file under `tests/`.

Reuse: the paragraph step 1 follows and the readers that pin the section:
- `grep -n '^## FRESH SESSION REQUIREMENT\|^\*\*Run this skill through a freshly launched sub-agent\*\*' impl-verify/SKILL.md` → hit, lines 41 and 45;
- `grep -n '^LAUNCHED_ADMISSION_PHRASES' tests/test_runtime_execution_contract.py` → hit.

The stand-in `standin-op01-op05.py` (SHA-256 `17097d78723b5f6699ad4fd603016ba175991b79167539d39ad8924d887a0d04`) carries the sentence after the section's first paragraph, which E-30 measured. Step 1's placement after the launch paragraph reads the same to every reader that cuts the section.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Do not run `tests.test_skill_behaviour` whole: its `ContextCostTests` stay red on the moved figures until the integration owner's re-record. Never run `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract`, `tests.test_finding_guard`, `tests.test_goal_loop_contract` or `tests.test_falsifiable_card_contract` whole. Run the named classes and tests.

#### Scope
- Files: `impl-verify/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-05`'s reading prints `<n> True True` at the round's result commit, where the planning base prints `3347 False False`. Its negative control prints `1711 False False`.
- [ ] `impl-verify/SKILL.md` grows by at most 168 B over the planning base's 46,476 B. The lead prints `[(<h>, 'delivery')]` with `h` at least 24,000, where the planning base prints `[(24168, 'delivery')]`. `python3 tools/skill_payload_budget.py` exits 0.
- [ ] The section's pinning readers pass: `tests.test_runtime_execution_contract.RuntimeExecutionContractTests`'s `test_impl_verify_requires_a_launched_verifier_with_explicit_selectors` and `test_every_admission_mandating_skill_requires_a_launched_sub_agent`, `tests.test_runtime_execution_contract.ProtectedLaunchDocumentationTests` and `tests.test_lifecycle_gate_dispatch.MarkdownReaderClassClosureTests.test_every_real_reader_passes_the_derived_property`.
- [ ] After the integration owner's re-record commits, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. `tests.test_skill_behaviour.ContextCostTests` (46 tests) and `tests.test_version_consistency.VersionConsistencyTests.test_the_context_ledger_agrees_with_the_budget_fixture` pass in the integrated run. The delivery ceiling stays 264,000 B.
- [ ] The whole-tree readers measured to read `impl-verify/SKILL.md` pass at the round's result commit:
  - `tests.test_artifact_roots`, `tests.test_full_measurements_contract` and `tests.test_naming_ceiling_contract`, each whole;
  - `tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests`;
  - `tests.test_skill_behaviour`'s `ImplVerifyInvocationContractTests`, `RequirementMeaningCasesTests`, `ReferenceClassificationPinTests`, `UntrustedContentWiringTests`, `RuntimeActionConsumerTests` and `ExpectedEffectWiringTests`;
  - `tests.test_runtime_execution_contract`'s `RuntimeExecutionContractTests` and `HarnessConstraintInstructionTests`;
  - `tests.test_lightweight_contract`'s `LightweightContractTests` and `DocumentedTemplateTests`;
  - `tests.test_finding_guard.FindingGuardTests.test_both_delivery_skills_carry_the_same_literal_pipe_rule`;
  - `tests.test_falsifiable_card_contract`'s `IvReachDeclaresItselfTests`, `ProbeConditionedWalkTests`, `ProbePlanCostAndPilotTests` and `IncompletePredictionRuleTests`;
  - `tests.test_lifecycle_gate_dispatch.InstalledToolkitRecipeSweepTests`;
  - `tests.test_skill_payload_budget`.
- [ ] The corpus sweeps whose live subject holds `impl-verify/SKILL.md` pass at the round's result commit:
  - `tests.test_finding_guard.FindingGuardTests.test_both_parsers_read_every_tracked_document_identically`;
  - `tests.test_falsifiable_card_contract`: `CoverageFloorLimitTests` (3 tests) and `TestCommandOutputReadingTests` (3 tests);
  - `tests.test_goal_loop_contract.GoalConditionLengthContractTests.test_the_char_bound_has_exactly_one_home`;
  - `tests.test_lightweight_contract`:
    - `LightweightContractTests`'s `test_active_skills_do_not_reference_removed_runtime`, `test_all_literal_markdown_references_exist`, `test_every_reference_is_cited_by_an_active_instruction`, `test_every_skill_has_frontmatter_and_shared_reference_link` and `test_no_skill_commits_through_a_plain_git_commit`;
    - `DocumentedReportTemplateTests` (2 tests);
    - `ObservableProhibitionContractTests.test_every_expected_effects_author_reaches_all_four_prohibitions`;
    - `HandoffTemplateContractTests.test_every_documented_handoff_template_carries_all_five_fields`;
    - `RepeatableArtifactTests`'s two active-instruction tests;
  - `tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests.test_the_source_report_template_has_exactly_one_non_docs_owner`;
  - `tests.test_runtime_execution_contract`: `RuntimeExecutionContractTests.test_every_admission_mandating_skill_requires_a_launched_sub_agent`, `ExecutionPlanTierTests`'s two one-home tests and `ManagedProbeWorkspaceContractTests`'s three active-instruction tests;
  - `tests.test_gate_reader_scope_contract.ContractTextTests.test_the_rule_has_exactly_one_home`.
- [ ] The card changes no file outside its one Scope file. `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` and `CLAUDE.md` change only by the integration owner's re-record, and no committed lifecycle artifact is edited.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- The section's pinned phrases survive the sentence. The three readers of E-29 pass on the stand-in.
- The sentence names `wave_driver.py launch-verify`, not `protected_runtime_record.py`, so `ProtectedLaunchDocumentationTests`' `--launch-context` rule does not reach it.
- A growth over 168 B makes `impl-verify`'s invocation exceed 240,000 B, where the 264,000 B ceiling no longer clears the 1.10 floor. `--advance-provenance` cannot ratify a ceiling change, so the re-record refuses: the byte bound of step 1.
- Not testable here, and why: whether a launching session now uses `launch-verify`. That reader is a model, and the refusal at preflight still stops a bare launch either way.

#### Test scenarios
- **Unit:** `OP-05`'s reading reads both names in the section's body, and its negative control reads neither in `## MUTATION-PROBE WORKSPACE`.
- **Integration:** before the re-record, `ContextCostTests.test_the_recorded_mandated_delivery_round_matches_a_live_remeasure` fails on `mandated_delivery_round`. After it, the class passes and `check` reads clean.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-6: close-round's `context` step stages its re-record and the commit step lands it

**Source:** `docs/audits/pragmatic-review-report-v104.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** E — close-round's context re-record commit
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6044 tests in 3526.2s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fc4d3dadbfd5cc48230a7197edefd49e5219a842`, the 16.12.26 round-1 close. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_wave_driver` 391.3 s (177 tests), `tests.test_wave_driver_2` 541.1 s (109 tests), `tests.test_round_evidence` 491.3 s (229 tests), `tests.test_concurrent_test_run` 6.5 s (54 tests), `tests.test_finding_guard` 474.7 s (180 tests), `tests.test_finding_prefix_census` 8.9 s (1 test), `tests.test_protected_runtime_record` 35.3 s (79 tests), `tests.test_falsifiable_card_contract` 47.2 s (217 tests), `tests.test_gate_reader_scope_contract` 13.6 s (25 tests), `tests.test_lifecycle_gate_dispatch` 446.5 s (120 tests), `tests.test_lightweight_contract` 90.2 s (132 tests), `tests.test_probe_runner` 60.5 s (169 tests), `tests.test_version_consistency` 1.7 s (32 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

`close`'s `context` step runs a plain `context_budget_rerecord.py apply`, which writes its outputs without staging them. The `commit` step then reads the empty index as "done: nothing is staged, the commit is already in the tree", and `collect` refuses the dirty root. Measured in v104 on run `c30-v102-w1`: `failed_step: close:collect`, recovered by a revert, a two-pass re-record, a `--commit-index` commit and a second close-round. The suite's stub stages what it writes, which is why the inventory test stayed green (v104). The source's reading below runs the regression test the fix adds. The change stages the subset of the re-record's outputs that changed and lets the commit step land them with a generated message. A moved family maximum still fails `context` on IV-02 before anything is written, and keeps the two-pass route. The outputs are read from `round_evidence.context_rerecord_targets()`, the function the integration boundary already derives them from, never from a new list (`## Triage notes`).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v104.md#CR-02` — From the repository root run `python3 -m unittest tests.test_wave_driver.CloseSinglePassTests.test_a_final_close_commits_the_re_record_the_context_step_wrote > /dev/null 2>&1; echo $?`

Value at emission: `1` at `fc4d3dad`. The test does not exist there, and with only `fix.patch`'s tests applied it fails `'' != 'M CLAUDE.md'` (`test.log` Run 1). With `fix.patch`: `0` (Run 2)

The two lines above are the source cell and its value, verbatim, behind the ref and its own `From the repository root run` lead, so `close-round --final` runs the cell's command. These two leads carry the rest of the card, and the final close runs each:

`tests/test_wave_driver.py` — From the repository root run `python3 -c "import sys,unittest;sys.path.insert(0,'.');r=unittest.TextTestRunner(stream=open('/dev/null','w')).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_wave_driver.CloseSinglePassTests'));print(r.testsRun,len(r.failures),len(r.errors))"`. This is an exact structural reading of unittest's own result over the whole class.

`tools/wave_driver.py` — From the repository root run `python3 -c "t=open('tools/wave_driver.py',encoding='utf-8').read();print('context_rerecord_targets()' in t and 'tests/test_skill_behaviour.py' not in t)"`. It prints whether the close reads the re-record's outputs from the one derivation and names no output path of its own. proxy: the substrings `context_rerecord_targets()` and `tests/test_skill_behaviour.py` in the module's text; negative control: the prototype `fix.patch`'s `tools/wave_driver.py`, which lists the outputs → `False`.

Re-run at the planning base `1195950f`:
- the cell's command prints `1`;
- the class lead prints `9 0 0`;
- the reuse lead prints `False`.

With the planned bytes (the prototype's `tools/wave_driver.py` and `tests/test_wave_driver.py` hunks, then `standin-cr02-reuse.py`):
- the cell's command prints `0`;
- the class lead prints `10 0 0`;
- the reuse lead prints `True`, and `False` on the prototype alone.

#### What to do

1. In `tools/wave_driver.py` `close`:
   - The `context` step: after `context_budget_rerecord.py apply` exits 0, stage the outputs that `git diff --name-only` reports changed among the paths `round_evidence.context_rerecord_targets()` returns. Import it lazily, as the module's other `round_evidence` imports are. When anything is staged, write the generated message `chore(context): re-record the context figures wave <N> moved` to a file in the run directory, and remember the staged set.
   - The `commit` step: when no `--message-file` is given and the index holds only the paths the context step staged, commit them through the existing `lifecycle_gate_dispatch.py --commit-index` call with the generated message. Every other branch stays: an empty index still reads "done: nothing is staged, the commit is already in the tree", and staged paths outside that set without a message file still fail naming them.
   - Keep `CLOSE_STEPS`' order, `--skip`, the non-final deferral and the IV-02 failure of `context` unchanged.
2. In `tests/test_wave_driver.py`:
   - the `STUB` for `context_budget_rerecord.py` gains the prototype's mode: with `WAVE_DRIVER_STUB_RERECORD_UNSTAGED=1` it writes without staging, as the real `apply` does;
   - add `CloseSinglePassTests.test_a_final_close_commits_the_re_record_the_context_step_wrote`, the prototype's test. A final close with no `--message-file`, whose stub re-record rewrites a tracked output unstaged, ends `ok` with an empty `git status --porcelain=v1`, and its dispatcher call names the generated message file;
   - keep `test_the_inventory_is_the_admitted_diff_the_gate_parser_reads` and every other test as they are.
3. Leave these as they are: `tools/context_budget_rerecord.py`, `tools/round_evidence.py` (v104 `CR-01`'s inline repair changes its `capture`; this card only calls `context_rerecord_targets()`), `close_round`, and `start-impl/SKILL.md`'s two-pass route.

Reuse: the one derivation of the outputs, and the steps changed in place:
- `grep -n '^def context_rerecord_targets' tools/round_evidence.py` → hit, line 1602, already read by the integration boundary at line 1597;
- `grep -n 'elif name == "context":\|elif name == "commit":\|nothing is staged, the commit is already in the tree' tools/wave_driver.py` → hit, lines 3765, 3773 and 3783;
- `grep -n 'WAVE_DRIVER_STUB_RERECORD_PATH' tests/test_wave_driver.py` → hit, lines 208 and 5189.

The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/v104/fix.patch` (SHA-256 `2c2dbdc399f94a24f13f3feff380eac0d4ce4b9d8538218fbf055f0cb40fd6b4`) carries steps 1 and 2 with a constant path list in place of the derivation. Only its `tools/wave_driver.py` and `tests/test_wave_driver.py` hunks are this card's; its `tools/round_evidence.py` and `tests/test_round_evidence.py` hunks are v104 `CR-01`'s. It is evidence. The derivation of step 1 is this guide's.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Never run `tests.test_wave_driver`, `tests.test_wave_driver_2`, `tests.test_round_evidence`, `tests.test_finding_guard`, `tests.test_lifecycle_gate_dispatch`, `tests.test_lightweight_contract`, `tests.test_probe_runner` or any `tests.test_delivery_flow_e2e*` module whole. Run the named classes and tests.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `CR-02`'s reading prints `0` at the round's result commit, where the planning base prints `1`.
- [ ] The class lead prints `10 0 0`, where the planning base prints `9 0 0`. Two mutations each fail the new test, measured on the stand-in by `mutate-cr02.py`:
  - removing the context step's staging fails it with `AssertionError: '' != 'M CLAUDE.md'`;
  - removing the commit step's generated-message branch fails it with `(0, 'ok') != (1, 'failed')`.
- [ ] The reuse lead prints `True`, where the planning base and the prototype print `False`.
- [ ] A plain `context_budget_rerecord.py apply` refusal (IV-02) still fails the `context` step before anything is staged. The stub's default mode still stages, so every existing `CloseSinglePassTests` test passes unchanged.
- [ ] The whole-tree readers measured to read a Scope file pass at the round's result commit: the tool and test-module census readers IMPL-2 names, with `tests.test_round_evidence.ReceiptRoleCensusTests` among them.
- [ ] The corpus sweep whose live subject holds a Scope file passes at the round's result commit: `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` pass over the two Scope files, and `python3 -m mypy` passes.
- [ ] The card changes no file outside its two Scope files. `tools/context_budget_rerecord.py` and `tools/round_evidence.py` are byte-identical to the planning base apart from v104 `CR-01`'s inline repair, and no committed lifecycle artifact is edited.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A final wave whose cards move a context figure but no family maximum closes in one `close-round` run. The re-record lands as its own commit past the integration head, and `collect` reads a clean root: the new test, and the production effect at the next such close.
- A final wave that moves a family maximum still stops at `context` with the IV-02 refusal, before anything is written, as this round's own first close does. The two-pass route stays its answer.
- A close given `--message-file` commits every staged path with that message, the re-record's included, as before.
- A re-record that changed nothing stages nothing, and the commit step's empty-index branch reads "done" exactly as before.
- Not testable here, and why: the production effect on a real final close. This round's close runs the pre-IMPL-6 code in-process and moves a maximum (`## Triage notes`, self-application), so the first final close whose cards move a figure but no maximum is the observation.

#### Test scenarios
- **Unit:** with the stub writing unstaged, a final close without `--message-file` commits the re-record and leaves an empty porcelain status.
- **Integration:** `CloseSinglePassTests` passes as a class with the stub's default staging mode unchanged.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and its five agents are delegated. They run through the Claude Workflow delegated pipeline on Codex Luna, the newest release the live catalogue offers, at its strongest accepted effort, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. All are `standard`, and each agent's integrator and fix stages run at that tier. No card needs an operator answer before the wave is prepared. No commit lands between the wave's cut and its close, except the integration owner's two re-record commits inside the close.

### Guide execution wave 1 (parallel)
- Relation forced by: file ownership — IMPL-2 and IMPL-3 both change `tools/workflow_codex.py` and `references/implementation-report-authorship.md`, so they share Agent 2; the other four components own disjoint files and share none of the four relations, so each is its own agent and all five run in wave 1
- **Agent 1 — Workstream A: `CLAUDE.md`'s release history out** — IMPL-1 — files: `CLAUDE.md`, `docs/current-state-history.md` — complexity: S — reasoning: standard
- **Agent 2 — Workstream B: the integrator brief and the run status** — IMPL-2, IMPL-3 — files: `tools/workflow_codex.py`, `references/implementation-report-authorship.md`, `tests/test_integrator_brief_rows.py`, `tests/test_delegated_pipeline_integrity.py`, `tests/test_workflow_codex.py` — complexity: M — reasoning: standard
- **Agent 3 — Workstream C: the delegation usage reader** — IMPL-4 — files: `tools/delegation_usage.py`, `tests/test_delegation_usage.py`, `review-cycle/SKILL.md` — complexity: M — reasoning: standard
- **Agent 4 — Workstream D: `impl-verify`'s launch route** — IMPL-5 — files: `impl-verify/SKILL.md` — complexity: S — reasoning: standard
- **Agent 5 — Workstream E: close-round's context re-record commit** — IMPL-6 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 5 | 6 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands are each card's own readings plus its own tests. Run a test class or method by name. Never run the whole suite, and never run a module of several hundred seconds whole. Concretely:
- Agent 1, IMPL-1: the cell's command and the lead of its `#### Reading at guide time`; then its Definition of Done's `CLAUDE.md` readers and corpus sweeps by class or test name. `tests.test_version_consistency.VersionConsistencyTests` and `tests.test_binding_behaviour_claim_contract.BindingBehaviourClaimTests` run as classes.
- Agent 2, IMPL-2 then IMPL-3:
  - IMPL-2: `OP-02`'s reading with its negative control, the seeded-defect lead, `tests.test_integrator_brief_rows` whole, and `tests.test_delegated_pipeline_integrity.StageBriefTests` and `SeededReadingDefectTests`.
  - IMPL-3: `OP-03`'s reading with its negative control, `tests.test_workflow_codex.WorkflowStatusTests` and the `c30-v102-w1` status lead.
  - Then both cards' named whole-tree readers and corpus sweeps, and `tests.test_wave_driver_2.CloseRoundTests.test_close_round_final_records_nonzero_reading_output`.
- Agent 3, IMPL-4: `OP-04`'s reading; `tests.test_delegation_usage`, `tests.test_continuous_mode_contract` and `tests.test_skill_payload_budget` whole; the two leads; then the named readers and corpus sweeps by class or test name.
- Agent 4, IMPL-5: `OP-05`'s reading with its negative control, the binding-family lead, `wc -c impl-verify/SKILL.md`, the section's three pinning readers and `tests.test_skill_payload_budget`; then its named readers and corpus sweeps. Not `tests.test_skill_behaviour.ContextCostTests`: it is red until the re-record, and the final gate runs it.
- Agent 5, IMPL-6: the cell's command, the class lead and the reuse lead; then the named census readers.
- Then, for Agents 2, 3 and 5, `python3 -m ruff format --check` and `python3 -m ruff check` over their files, and `python3 -m mypy`.
- Not in a worker: the whole suite, `tests.test_wave_driver*`, `tests.test_skill_behaviour`, `tests.test_report_content_contract*`, `tests.test_round_evidence`, `tests.test_round_close*`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract`, `tests.test_version_consistency`, `tests.test_project_context_contract`, `tests.test_review_cycle_phase_contract*` and the `tests.test_delivery_flow_e2e*` modules whole. The whole-tree gate runs them.

Run every reading once, serially, from a clean `git clone --shared` of the result under this project's work root, never in the primary checkout. Run them under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset), with `/usr/local/opt/node@22/bin` and `/usr/local/bin` on `PATH`. If a sandbox cannot run one, it is a pending check, and the final close runs it. Disk is tight on this host: every test and reading builds its repositories under a temporary directory it deletes.

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116`.
  - Every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code`. `## Open at planning` names the refusal under another session.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The root is closed once, with `evidence_retention.py close`, after this package reaches `cycle_complete` and both closing outcomes are committed.
- Wave 1. The delegated run `c30-dlg-w1` is prepared with `--cards IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5,IMPL-6` and closed by `close-round 1 c30-dlg-w1 --final`, under the integration owner that `close-round` records. If an integrator stage commits nothing, follow `## Open at planning`. If a Claude stage is interrupted, rerun the same prepared `launch.workflow.js` (the Workflow tool's resume of the same run), as `c30-v102-w1` was recovered.
- Context re-record. It is owed because IMPL-5 moves the delivery maximum (relation 3), and it takes the two-pass route, which this round's own close cannot replace (self-application):
  - The first `close-round 1 c30-dlg-w1 --final` integrates the writers' commits and stops at `close:context`. Plain `apply` refuses on IV-02 and writes nothing.
  - At that clean integrated HEAD, the integration owner runs `python3 tools/context_budget_rerecord.py apply --advance-provenance --root .`. Measured, it writes `CLAUDE.md` (+1/−1), `tests/fixtures/skill-behaviour/context-budget.json` (+8/−8) and `tests/test_skill_behaviour.py` (+3/−3). The integration owner commits those three paths through `lifecycle_gate_dispatch.py --commit-index --message-file <file>`.
  - The same command then prints `context budget: provenance verified; 1 files changed`, the fixture +2/−2. The integration owner commits that path the same way and repeats the command. Measured, the third pass prints `context budget: provenance verified; 0 files changed`, and `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. So two output commits land.
  - The second `close-round 1 c30-dlg-w1 --final` resumes past the integrated head. Its `context` step prints `context budget: apply OK; 0 files changed` and its `commit` step reads "done". It passes `--integration-path <path>` and `--integration-repair <path>=<reason>` for each of the three re-record outputs, as the v102 round's second run did for its one fixture.
  - The integration boundary admits the three outputs as re-record outputs, and no agent line grants them beyond `CLAUDE.md`.
- Whole-tree gate. The second close-round's `full-gate` is the round's integrated whole-tree run, once, at the round's final integration commit, after the re-record, under the host lock and on a quiet host (`## Open at planning`). It runs with `/usr/local/opt/node@22/bin` first on `PATH` and with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/asystent-frozen-9118d6c0`, the frozen Asystent clone at `9118d6c`.
- Final readings. `close-round --final` runs the cards' readings in its clean clone:
  - IMPL-1: `OP-01`'s command and the move lead;
  - IMPL-2: `OP-02`'s command and the seeded-defect lead;
  - IMPL-3: `OP-03`'s command and the `c30-v102-w1` status lead;
  - IMPL-4: `OP-04`'s command and the medians and comparison leads;
  - IMPL-5: `OP-05`'s command and the binding-family lead;
  - IMPL-6: `CR-02`'s command and the class and reuse leads.
- Report kit. Run this round's `round_close.py report-kit` from this repository at the round's final integration commit, with `--output-dir /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/report-kit-dlg` and the run directory `records.noindex/c30-dlg-w1`.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`, with the `--integration-path`/`--integration-repair` pairs the second close-round's handover carries.
- Release step. Under G-162 and G-175 the coordinator releases 16.12.26 once, after every card of this guide and v102's package is verified (B-09). `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change at the release, after `CLAUDE.md`'s readers run. The release's own history goes to `docs/current-state-history.md` and `CHANGELOG.md`.
- Closing outcomes, at the closing verification-chain head, one root at a time in root order:
  - The owner of `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md` re-runs `OP-01` to `OP-05`'s readings with their negative controls. Beside the verdicts it records the lines IMPL-1's, IMPL-3's and IMPL-4's leads printed in the final close, and it observes the cost effect with IMPL-4's reader without gating on it.
  - The owner of `docs/audits/pragmatic-review-report-v104.md` re-runs `CR-02`'s reading and re-reads v104 `CR-01`'s `landed` row. Business-verify then reads the Goal doc's BC-1 to BC-9.

## Handoff
- Source: `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md`, `docs/audits/pragmatic-review-report-v104.md`
- Scope: `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md#OP-01`, `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md#OP-02`, `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md#OP-03`, `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md#OP-04`, `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md#OP-05`, `docs/audits/pragmatic-review-report-v104.md#CR-02`
- State: `planned`
- Evidence: `uncommitted`; planned at `1195950f7ccf43f1c975575d2cb4958e1ca81421`, where every planning reading ran. Its staged gate and plan admission ran in a shared clone of it
- Next: `/start-impl docs/impl-guides/operator-findings-20261122-1953-delegation-claude-cost-impl-guide-20261122-2304.md`
