# Implementation guide — 16.12.19: the convention-fit check in the code-review skills, and wherever else it is owed (operator findings 20261118-1704)

**Toolkit version:** 16.12.18
**Source:** `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md`
**Generated:** 2026-11-18 17:55 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261118-1704.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the 16.12.19 package over one root, `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md`, the `direct-change` source this planner promoted from Mateusz's 2026-11-18 request (its E-01). The stamp `1704` is the coordinator's run identity, shared with the source report and the parent cycle plan; it is not a clock reading. This planner wrote the source report and this guide on 2026-11-18 from 17:05 CET.

The severity filter is `low`, the floor the coordinator set for this package, so every finding of the root is carded:
- `OP-01` (medium), the extended review and the shared reference — IMPL-1;
- `OP-02` (medium), the latest-changes review — IMPL-2;
- `OP-03` (medium), the fresh redo audit — IMPL-3;
- `OP-04` (low), the subtractive review's area 6 — IMPL-4.

The source answers the operator's "and somewhere else?" by measurement: `OP-03` and `OP-04` are the two further skills that owe the check, and its `## Considered and excluded` section lists every other candidate with its reason, among them `start-impl`'s writer protocol, `tests-review` and `kickstart`. This guide cards nothing from that section. It proposes nothing `rejected`, `discharged` or `landed`, writes no decision row, and no card waits for an operator decision.

`python3 references/finding_guard.py open --root .` at the planning base lists 56 open refs of 1,772 findings (`measure/open-at-base.txt`, SHA-256 `443b459349f270c43bd1bc9227929abf553e03f687da4c7d2d08959d640ef31d`); in the staged-gate clone, with the source report committed, the guard reads 1,776 findings and 60 open, the four `OP` rows among them. None of the other 56 is a recurrence of a subject planned here. Each ref's own finding row and expected-effects row were matched, case-insensitively, against the subjects' keywords (`measure/recurrence.py`, SHA-256 `a8d00628d55bab937ac56f7639bf4b1b2cee5e528e5d93f9825348508c27963a`: the v86 planner's convention-fit keywords plus `extended-code-review`, `latest-changes-review`, `redo-code-review`, `pragmatic-review-areas`, `review-areas`, "two mechanisms", "convention drift", "existing patterns", `convention-fit` and "rule of three"). Twelve rows matched (`measure/recurrence.txt`, `ee033aca5fe1fcd0bcfb6d2e965388f4c0c9293ad9b607d7784e4962125a1072`), and none is on these subjects:
- `docs/audits/latest-changes-review-20260816-2146.md#LCR-13`, `#LCR-15` and `#LCR-17` match the skill name through their report's own path; they are the managed probe's registry audit, capacity estimate and signal handler;
- `docs/audits/code-review-report-v13.md#CR-11`, `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-02` and `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-05` match "duplicat" in another sense, and `docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-03` matches "reuse" in vault notes;
- the `code-review-report-v11` verification's `IV-18` names the two code reviews in an agent-launch derivation, and `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md#IV-02` names redo among the skills that save under the bare root;
- the `code-review-report-v11` verification's `IV-23` and `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-39` name `AGENTS.md` as a count or ratchet location, and that report's `IV-40` names a stale `CLAUDE.md` line citation.

Lineage per subject, walked through `git log -S` of each replaced line and the finding rows that name it. No subject has an attempted cycle that failed to land, so the convergence gate does not fire:
- **The check itself.** `docs/impl-guides/pragmatic-review-report-v86-impl-guide-20261115-1059.md#IMPL-5` created `references/convention-fit.md` and `impl-verify` 2f (`bcc430db`), `verified` by `docs/impl-guides/pragmatic-review-report-v86-impl-guide-20261115-1059-verify-report-20261115-2140.md`, and `docs/audits/operator-findings-20261115-1059-convention-fit.md#OP-06` read `achieved` in its closing outcome `docs/audits/outcome-review-operator-findings-20261115-1059-convention-fit-20261116-0719.md`. Converged. Attempted count 0.
- **The planner's half.** `docs/audits/pragmatic-review-report-v86.md#CR-01` (the card's `Reuse:` line) and `docs/audits/pragmatic-review-report-v87.md#CR-01` (Step 2's repository-wide conventions) landed inline and were closed `landed` by `docs/audits/operator-decisions-20261114-1918-v86-cr01-landed.md#G-243` and `docs/audits/operator-decisions-20261115-1052-v87-cr01-landed.md#G-249`. Converged.
- **The review skills' own lines.** `latest-changes-review`'s "Convention drift" bullet dates from `46a54e7e` (2026-03-31), `redo-code-review`'s Step 2 item 3 from `eff64cde` (2026-08-22) and `pragmatic-review`'s area 6 from `ddaec5c2` (2026-08-19). `git grep -l -F` of each line over `docs/audits` and `docs/impl-guides` finds only this package's source report, so no earlier finding named them. Not attempted.

The paperwork gate does not fire: the last cycles on the subject, the v86 package's wave (`bcc430db`) and the inline repairs `b1e33e3b` and `9885b6a0`, each changed a skill or reference file.

Mateusz's standing direction is "Bez efektu produkcyjnego nie ma zmiany". Every card's Definition of Done therefore ends in its finding's own reading, run from a clean clone of the round's result commit. The product effect sits in consumer repositories (the source's A-01): the first extended, redo, latest-changes or pragmatic review published there after the release should carry a convention-fit row for each restated symbol, rebuilt dependency mechanism or departure from the host's conventions. That is an observation for the closing outcome, not a gate.

Planning base and evidence:
- The planning base is `0ccffe98070fc0fd034fa810f1dd7644d8da6c4d`, plus the source report, which the coordinator commits before this guide. Every planning reading ran in `git clone --shared` checkouts under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/cfplan/`:
  - `clone` is the staged-gate clone at the planning base, with the source report committed as `d44da3bc` and this guide and its goal doc staged; it is left in place.
  - `probe` holds the planner's stand-in bytes for every card (`measure/apply_standin.py`, SHA-256 `be508806dbbaba2b0dc32f708dd25fd13bc72a93db5e32cb97c812fc5db3597d`), committed as `e4bf71ff`. Its diff is `measure/planned.diff` (SHA-256 `ed88eb661769f08feafcecde730c747426061be891a9aeae4b13c5480e130935`, five files, `+35/−26`), and `git apply --check` exits 0 for it at the planning base. The stand-in is planning evidence, not a deliverable: each card's `#### What to do` names the bytes it must carry, and a writer may word them its own way.
  - The four source readings and their negative controls were run verbatim through `/bin/sh -c` by `measure/readings.py` (`96f743b376244e8525ce29f595263834de972f55ac219f074879eb9c92659c48`), at the base and with the stand-in bytes, and again from the report's own table by `measure/extracted_readings.py`, which re-extracts each command and found all four verbatim. This guide's four leads are `measure/leads.sh` (SHA-256 `cbb9ff2c2ea427a89508c9cba4faf0de993a0b0565e9c18804363d5927e3f7d2`); their outputs are `measure/leads-base.txt` and `measure/leads-standin.txt` (both `68f84d28a73d39733058fbe3caf01407eda4786a68fb3ba543a7b6837eb8a666`), and the counterfactuals that move each guard are `measure/counterfactuals.py` (`2240ef8d90e63e7f2464b1b5cfee9d73f6a024fe035a19f6e2a27e62b8cd79db`), `measure/counterfactuals.txt` and `measure/leads-counterfactual-redo.txt` (`677ac55429497e5cb38b3216e7d1e0a6808abf3aacfc1a9e2ed3670fbf306424`). Lead B's command is the 1059 report's `OP-06` cell, re-extracted from that report's table and compared byte for byte. The candidate evidence is `measure/candidates.sh` and `measure/candidates-base.txt`; the reader map is `measure/classmap.py` and `measure/classmap.txt`; the sweep listing is `measure/sweeps.py` and `measure/sweeps.out`.
  - The toolkit read `16.12.18` from `version.txt`, and that is the version recorded above.
- The whole-tree baseline is the 16.12.18 release gate, `Ran 6028 tests in 3392.2s across 124 modules (0 failed)`, run by `python3 tools/concurrent_test_run.py` at `fb9ad4de18cbd9203e9f889b876ba0d1d11eedd9`, as the coordinator's brief records it. `~/.local/state/plumbrule/gate-timings.jsonl` holds 124 module rows at that commit, at depth `full`, 6,028 tests in all, each with return code 0.
  - `python3 tools/round_evidence.py gate-reuse --root . --measured fb9ad4de18cbd9203e9f889b876ba0d1d11eedd9 --head 0ccffe98070fc0fd034fa810f1dd7644d8da6c4d` exits 1 with `"reusable": false` and four changed gate inputs: `CHANGELOG.md`, `CLAUDE.md`, `docs/audits/operator-decisions-20261118-1513-coordinator-decisions-ratified.md` and `version.txt` (`measure/gate-reuse-base.txt`). So no run is reused. The baseline sizes the run, and the round's own integrated whole-tree run, at its result commit, is its measurement.

## Triage notes

Decisions and inputs this guide relies on, never restated here as decisions:
- Mateusz's 2026-11-18 request, quoted verbatim in the source report's E-01: the check `impl-verify` gained in 16.12.14 also runs in the extended review and the latest-changes review, and wherever else it is owed. No decision register records it at planning (`## Open at planning`).
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline. `high` stays native Claude, and protected roles stay under the delegated capability floor.
- `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162`: the coordinator releases 16.12.1 and later patch versions without asking again. `docs/audits/operator-decisions-20261104-1045-v54-joins-16124.md#G-175`: findings admitted together are planned in one guide and released as one version.
- `docs/plumbrule/repo-conventions.md` does not exist in this repository, whose toolkit history predates that inventory. No card creates a module.

The source's operator questions: none. Its conflicts C-01 to C-06 are resolved in its own text, and its gates are cleared.

Choices the source left to the planner, taken here and not operator decisions:
- **Four cards, one per finding, in one agent and one wave.** All four change the prose of one component, the convention-fit check in the review skills, so one agent runs them in sequence. IMPL-1 runs first: it rewrites the reference the other three cite, and `IMPL-2`, `IMPL-3` and `IMPL-4` are each `Blocked by` it. They touch disjoint files, so their own order after IMPL-1 is free.
- **Tier.** Every card is `standard`: each is prose with a stated Definition of Done, none repeats a card that recorded `failed` or `partial`, and no triage line names an architectural change. IMPL-1 rewords an existing on-demand reference and adds one paragraph, and the other three only cite it. None is `economy`: IMPL-1's rewrite leaves wording judgment, IMPL-3 must hit an exact byte count, and every card instructs a review judgment.
- **Executor.** Under X-10, Agent 1 is delegated: one Claude Workflow delegated pipeline run on Codex Luna, the newest release the live catalogue offers, at its strongest accepted effort.
- **Where each citation lives** (the source's C-02 and C-03). The extended review gets one paragraph after its ponytail pass, handing C1's brief the reference with the whole project as its subject; C1 is the canonical cluster split's name for the quality, architecture, duplication and tests areas, cited by name and never restated. The redo audit gets the same hand-off as a byte-for-byte replacement of Step 2 item 3. The latest-changes review gets it in Step 5, replacing the module-local "Convention drift" bullet. The subtractive review gets one bullet in area 6 of `references/pragmatic-review-areas.md`, its canonical checklist, which `pragmatic-review/SKILL.md` reads in full. `impl-verify/SKILL.md` keeps 2f as it is.
- **Why not `references/review-areas.md`.** One bullet in area 3 would have reached all three code reviews at once, but the checklist sits on `redo-code-review`'s invocation, the `review` family's maximum: 193,298 B against the 214,000 B ceiling, 1,247 B under the 194,545 B the 1.10 floor allows, and `references/review-areas.md` prints `[(20702, 'review')]` in the context-budget one-liner. Any byte there moves the recorded maximum and owes the two-pass re-record. The Rule of Three clarification the source's C-06 needs goes into the shared reference instead, so the checklist stays byte-identical.
- **The four wave relations, derived.**
  - Relation 1 does not hold. No card's Definition of Done states a byte count, payload size or headroom figure over a path a sibling rewrites. IMPL-3's 19,664 B is its own file. Lead A, the mandatory-path classifier in IMPL-1's Definition of Done, is a classification read at the round's result commit, after every card. The context-budget check is the integration owner's step (`## Execution plan`).
  - Relation 2 does not hold. No card creates an artifact this round. IMPL-2, IMPL-3 and IMPL-4 cite `references/convention-fit.md`, which IMPL-1 rewrites, and extend none of its sections.
  - Relation 3, derived by running the readers that write the values. With every card's planned bytes in the `probe` clone, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed` (`measure/ctx-check-probe.txt`), the same line as at the planning base (`measure/ctx-check-base.txt`). `python3 tools/skill_payload_budget.py` exits 0 at both (`measure/payload-base.txt`, `measure/payload-probe.txt`), and `TARGET_EXEMPTIONS` is empty, so no exemption goes stale. `tests.test_version_consistency` passes with the planned bytes (32 tests, in `measure/readers-probe-2.log`). No recorded value moves, so no context re-record and no ceiling raise is owed. The counterfactual shows what the condition word protects: with the word "When" removed from IMPL-3's stand-in line, lead A prints `['redo-code-review']` and the context check exits 1 with `review.measured_max_bytes: recorded 193298, live 196916` (`measure/leads-counterfactual-redo.txt`), 2,371 B over the 1.10 floor.
  - Relation 4 does not hold: no card removes anything another card measures.
  - No two cards' Definition-of-Done claims conflict.
- **Budgets with the planned bytes** (`measure/payload-probe.txt` and the context-budget one-liner in `probe`): `references/convention-fit.md` 3,017 B to 3,636 B, still `[]`; `extended-code-review/SKILL.md` 13,962 B to 14,107 B and its invocation 115,525 B to 115,670 B; `latest-changes-review/SKILL.md` 14,351 B to 14,431 B and its invocation 100,387 B to 100,467 B; `redo-code-review/SKILL.md` 19,664 B to 19,664 B and its invocation 193,298 B to 193,298 B; `references/pragmatic-review-areas.md` 6,158 B to 6,362 B and `pragmatic-review`'s invocation 70,262 B to 70,466 B. The `review` family's maximum stays `redo-code-review` at 193,298 B, and no `delivery` file changes.
- **Scope floor, derived.** The OP Area cells name `extended-code-review/SKILL.md`, `references/convention-fit.md`, `latest-changes-review/SKILL.md`, `redo-code-review/SKILL.md` and `references/pragmatic-review-areas.md`. Every one is in a Scope. No test, tool or reference pins the bytes these cards replace: `grep -rl -F` of "Convention drift", "evaluation criteria", "Two mechanisms" and "convention-fit" over `tests`, `tools` and `references` (`*.py`, `*.json`) prints nothing (the source's E-17). So no test module joins a prose card's Scope, and no card owes a `**Gate reader:**` row.
- **Whole-tree readers, measured with the planned bytes.** `measure/classmap.py` maps every test class whose source names a Scope file or skill (`measure/classmap.txt`). In `probe`, 123 tests of fifteen `tests.test_skill_behaviour` classes pass (`measure/readers-probe-1.log`, SHA-256 `59e50a034be77a5fbdd43db5e20cb491e292b74f5c13db9cad56b30ac59b1abb`), so do 131 tests of the other classes and modules that name a Scope file (`measure/readers-probe-2.log`, `394f58eccd7969a018490709a81126f4712075fd23404c9ddc7186a8b93359f8`), 8 more of the classes that read `redo-code-review/SKILL.md` (`measure/readers-probe-3.log`, `e156cc17b5c99b2964df09983aadb3adbf36c4deec8b189a5249a2a6203e728a`), and the 20 declared `corpus-sweep` tests whose source names a skill or reference path class (`measure/sweeps.out`, `measure/sweeps-run.log`, `728bfecd5cfda7d6ec3bdcca0ddb22a92ce24624cdb9796ab5129834a4c4b2f8`). Each card's Definition of Done names its own subset by class.
- **The installed skill copy matches this tree.** The `impl-guide` and `operator-brief` skills loaded for this planning run resolve to the primary checkout at `5e44d433` (16.12.18), and `impl-guide/SKILL.md`, `operator-brief/SKILL.md`, `references/goal-loop.md`, `references/impl-guide-areas-01-09.md`, `references/review-lifecycle.md` and `references/operator-intake-research.md` are byte-identical there and at the planning base.

## Open at planning

- The coordinator writes the parent cycle plan `docs/impl-guides/review-cycle-delivery-20261118-1704.md` and this package's live ledger after this guide (`round_close.py ledger-init`). Neither exists at the planning base.
- The coordinator commits the source report first, then this guide and its goal doc, each through the staged-role gate; the gate and plan admission ran in `clone` (`## Execution plan` names the readings).
- Mateusz's 2026-11-18 request reached this planning run through the workflow harness and the coordinator's brief, and the source report quotes it verbatim (E-01). No decision register records it at planning; the coordinator may add a row before committing the package, and nothing in this guide depends on one.
- X-10 binds the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925`. This planning run's environment carries that same session id (`CLAUDE_CODE_SESSION_ID`). A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`; the coordinator then needs a fresh executor act from the operator, or runs Agent 1 natively at `standard`. The plan is otherwise unchanged.
- If the integrator stage commits nothing for Agent 1, `close-round` refuses at the agent's capture step. The integration owner then commits the workstream's bytes through `--commit-index` and records it as a deviation.
- HEAD may move before the wave starts. Agent 1 starts from the then-current HEAD and re-runs its cards' readings before editing; if a Scope file changed since `0ccffe98`, that is a deviation its report records.
- At the baseline the slowest modules of the whole-tree gate ran `tests.test_report_content_contract_2` 1,024.4 s, `tests.test_report_content_contract_3` 999.0 s, `tests.test_report_content_contract` 945.4 s and `tests.test_terminal_owner` 761.4 s, against the 1,800 s module bound. No card adds a test. A timeout under load is no card's failure; the gate owner reruns the whole-tree gate on a quiet host and records the timeout beside the rerun.
- `CLAUDE.md`'s current-state lines, `version.txt` (16.12.19) and `CHANGELOG.md` change at the release step, after the four cards are verified and `CLAUDE.md`'s readers run. No card touches them.
- There is one closing outcome, for the one root.
- About 10 GB of disk is free on this host: every probe, clone and test fixture stays small and is deleted after its reading.

Outside this guide's scope, and named so their absence is not read as completion:
- the other 56 refs `finding_guard.py open` lists at the planning base;
- every candidate the source's `## Considered and excluded` section lists: `impl-verify`, `start-impl`'s writer protocol, `impl-guide`, `tests-review`, `kickstart`, `learn-project`, the bundled ponytail copies, `review-cycle`, the experience lenses and the skills with no code subject;
- `references/review-areas.md`, whose area 3 stays byte-identical (C-03, C-06);
- any tool, scanner or reader that judges convention fit, and any change to a report template, a finding class or triage;
- the consumer repositories, whose product effect is the closing outcome's observation, not a gate.

So the round changes no file but the five Scope files of the four cards. In particular it changes none of these: `impl-verify/SKILL.md`, `references/review-areas.md`, `pragmatic-review/SKILL.md`, `references/worker-execution-protocol.md`, `references/ponytail-*.md`, `CLAUDE.md`, anything under `tests/` and `tools/`, `version.txt` and `CHANGELOG.md`.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md#OP-01` | The extended review's coordinator reads the new paragraph and hands C1's brief `references/convention-fit.md`; the C1 reviewer applies its checks to the whole project, and synthesis records each miss as one `CR-nn` row. IMPL-1, Agent 1 | `OP-01` reading; leads A and B | Orchestrator integration owner |
| `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md#OP-02` | The latest-changes reviewer reads Step 5 and applies the reference to the diff's added code against the whole repository; each miss is one `LCR-nn` row. IMPL-2, Agent 1 | `OP-02` reading; lead A | Orchestrator integration owner |
| `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md#OP-03` | redo's coordinator reads Step 2 item 3 and hands C1's brief the reference with the whole tree as its subject, before Step 4b freezes the fresh finding set. IMPL-3, Agent 1 | `OP-03` reading; leads A and C | Orchestrator integration owner, who also runs lead D |
| `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md#OP-04` | The subtractive reviewer reads area 6 and proposes the restated copy for removal, the existing symbol or declared dependency surviving. IMPL-4, Agent 1 | `OP-04` reading | Orchestrator integration owner |

Every leg is skill text an agent reads; no tool executes it, so each reading reads the text, and the product effect is what the next consumer review shows (the source's A-01). Each card's Edge cases name that leg.

## Cards

### IMPL-1: `references/convention-fit.md` becomes one shared check, and the extended review applies it to the whole project

**Source:** `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — the convention-fit check in the review skills
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6028 tests in 3392.2s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fb9ad4de18cbd9203e9f889b876ba0d1d11eedd9`, the 16.12.18 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_skill_behaviour` 38.7 s (296 tests), `tests.test_durable_projection` 10.1 s (23 tests), `tests.test_review_cycle_change_brief_contract` 2.4 s (44 tests), `tests.test_artifact_roots` 3.7 s (3 tests), `tests.test_skill_payload_budget` 1.0 s (31 tests), `tests.test_lightweight_contract` 69.3 s (132 tests), `tests.test_runtime_execution_contract` 166.3 s (341 tests), `tests.test_gate_reader_scope_contract` 12.9 s (25 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

`OP-01` is the first half of Mateusz's request (the source's B-01): the extended review checks whether code duplicates the repository's existing libraries or mechanisms, or is written in other conventions, as `impl-verify` 2f now does. Today it does not. Its PREPARATION reads `CLAUDE.md` and a manifest only to understand the project, and its checklist's area 3 holds two generic bullets, "Repeated code, logic, configuration" and "Copy-paste vs proper abstraction (Rule of Three applies)". The skill names `references/convention-fit.md`, `AGENTS.md`, `repo-conventions` and "declared dependenc" 0 times each (the source's E-05).

The check already exists once. `references/convention-fit.md` (3,017 B) owns its inputs, its three checks, its recording and four measured cases, and only `impl-verify/SKILL.md:340` cites it. But it opens "Read this file only when `impl-verify` 2f applies: an attempted card adds code", takes "the conventions 2d names" and "the card's new code" as inputs, and records per card. So a code review that cited it would be sent to a step it does not have. This card makes the reference one shared check, whose citing steps keep only their subject and their finding class, and adds the extended review's citation. IMPL-2, IMPL-3 and IMPL-4 cite the same reference afterwards.

What must survive is `impl-verify`'s use of it: 2f's line stays byte-identical, the per-card recording keeps every rule, and the `## Measured cases` rows keep their first and last cells, so the closed `docs/audits/operator-findings-20261115-1059-convention-fit.md#OP-06` reading still prints the same four verdict pairs (lead B).

#### Reading at guide time

`docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md#OP-01` — From the toolkit root: `python3 -c "q='references/convention-fit.md';t=open('extended-code-review/SKILL.md',encoding='utf-8').read();r=open(q,encoding='utf-8').read();print([p for p in t.split('\n\n') if q in p]);print([p for p in r.split('\n\n') if p.startswith('Read this file only when')])"`; proxy: blank-line paragraphs of the skill that contain the reference path as a substring, and blank-line paragraphs of the reference that start with `Read this file only when`, located with `str.split` and `str.startswith`; negative control: the same command with `merge-reviews/SKILL.md` in place of `extended-code-review/SKILL.md` and `references/repo-inventory.md` in place of `references/convention-fit.md` → `[]` and `[]`, exit 0, at the head and with the stand-in bytes

Value at emission: `[]` and then `` ["Read this file only when `impl-verify` 2f applies: an attempted card adds code. It owns the\nper-card convention-fit check. It reuses the conventions sources 2d names and 3a's duplication\n`IV-nn` without restating either; what it adds is the per-card recording and the check against\nexisting code and declared libraries."] `` (two lines) at `0ccffe98`. With the planner's stand-in bytes (E-16) the first line prints the one paragraph of `extended-code-review/SKILL.md` that hands C1 the reference with the whole project as its subject, and the second the reference's opening that names no single consumer: `` ["Read this file only when a step that cites it applies. That step keeps its subject, which is one\nattempted card's new code, a diff's added code or the whole tree, and records each miss as its own\nfinding; this file owns the inputs, the three checks, how a miss is recorded and the measured cases."] ``. Both runs and the control were executed for this report

The two lines above are the source cell and its value, verbatim, behind the ref. Re-run at the planning base `0ccffe98`, the command prints the same two lines, and its negative control prints `[]` and `[]` there and with the planned bytes (`measure/readings-base.txt`, `measure/readings-base-negative.txt`, `measure/readings-standin-negative.txt`). Its two printed values are the keys this card's steps move: step 2 writes the first, and step 1 rewrites the second.

Two leads carry what the card must hold still, each run verbatim from the repository root by `measure/leads.sh`, and the final close runs both. Lead A is an exact structural reading; lead B is the 1059 report's own reading, whose proxy and negative control that report's cell declares:
- Lead A, the mandatory-path classifier the context budget itself uses, printing every skill whose invocation lists the reference: `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_files,skill_files;print(sorted(s for s in skill_files() if 'convention-fit.md' in {p.name for p in invocation_files(s)}))"`. It prints `[]` at the planning base and with every card's planned bytes. With the condition word removed from this card's planned paragraph it prints `['extended-code-review']`, and from IMPL-3's planned line `['redo-code-review']` (`measure/counterfactuals.txt`, SHA-256 `705cffaeb0f63cf054484ca379653ba5e041776c46e02ca997d9f0dff67a3ca1`).
- Lead B, the closed `docs/audits/operator-findings-20261115-1059-convention-fit.md#OP-06` reading, run verbatim from that report's own cell: its second line prints `[('Restated enum value', 'IV-nn'), ('Rebuilt framework component', 'IV-nn'), ('Missing role suffix', 'IV-nn'), ('Reuse control', 'none')]` at the planning base and with the planned bytes, and its first line prints `impl-verify`'s 2f subsection, unchanged. With one verdict cell of the table changed, its second line moves (`measure/counterfactuals.txt`).

#### What to do

1. Rewrite `references/convention-fit.md` as the one shared check:
   - its opening paragraph starts with "Read this file only when" and names no single consumer: the step that cites the file keeps its subject (one attempted card's new code, a diff's added code, or the whole tree) and records each miss as its own finding, and this file owns the inputs, the three checks, the recording and the measured cases;
   - `## Inputs`: the subject's code at the reviewed commit, or in the verified range of a verification's `## Diff review evidence`; the conventions the repository documents, `CLAUDE.md` or `AGENTS.md` and the files they import, and `docs/plumbrule/repo-conventions.md` when the target has it; every dependency manifest and lock file at that commit (`composer.json`, `composer.lock`, `package.json`, its lock file, `pubspec.yaml`, `pubspec.lock`, `pyproject.toml`, …); and, for a card, its `Reuse:` line and the reason its Context gives for a new module;
   - `## Checks`: the three numbered checks keep their names and content, run over every type, constant, enum case, helper, service and module in the subject, reading the repository outside the subject's module first; check 2 starts from the card's `Reuse:` search when the subject is a card, and gains one sentence saying that the Rule of Three decides when new code earns an abstraction, never whether existing code is reused (the source's C-06);
   - `## Recording`: each miss is one finding of the citing skill (`IV-nn`, `LCR-nn` or `CR-nn`) at the severity its owner judges, located at the symbol, its fix naming the existing symbol or dependency with `path:line`; a symbol that misses several checks is one finding, and in a whole tree one kind of miss in one module is one finding listing its symbols; a duplication the citing skill already records (`impl-verify` 3a, a review's area 3) is that finding, and this check cites it; for a card, `impl-verify`'s per-card rules stay as they are: one `**Convention fit:**` line after the card's `**Architecture:**` line, holding `✅` or the card's `IV-nn` ids and each new symbol's `` `search` → hit/none ``, each `IV-nn` with the card as its Source and Type `Convention fit`, and nothing beyond `✅` for reuse; `pragmatic-review` keeps checks 2 and 3 only, each miss a removal candidate whose survivor is the existing symbol or dependency, judged after its recorded justification is read;
   - `## Measured cases`: the table stays byte-identical, header, separator and four rows; the sentence under it says that in a review `IV-nn` stands for that review's own finding, and that a custom `MobileApiClock` is a second finding only when a manifest, a lock file or the host already holds a clock.
   The planner's stand-in, `measure/apply_standin.py` part `op01`, carries one wording that meets every bullet. It is evidence, not a deliverable.
2. In `extended-code-review/SKILL.md`, insert one paragraph directly after the `**Ponytail complexity pass (default):**` paragraph and before `**Pragmatic pillar (optional, off by default):**`. It opens `**Convention fit:**`, and in one sentence carrying a condition word it hands C1's brief `references/convention-fit.md` with the whole project as its subject. Stand-in: `` **Convention fit:** when the project holds code, C1's brief also carries `references/convention-fit.md`, with the whole project as its subject. ``, wrapped as the file's paragraphs are. Change no other byte of the file.
3. Cite no toolkit reference the planning base lacks, and add no `references/` citation to the shared reference itself.
4. Do not re-record the context figures. No recorded value moves (`## Triage notes`), and the integration owner checks that once.

Reuse: the existing reference (`git grep -n 'references/convention-fit.md' -- ':!docs' ':!CHANGELOG.md' ':!CLAUDE.md'` → hit, `impl-verify/SKILL.md:340`), the canonical split's `C1` (`grep -n 'C1. covers areas 1-4' references/review-areas.md` → hit, line 9), and the ponytail pass's hand-off shape (`grep -n 'Ponytail complexity pass (default)' extended-code-review/SKILL.md` → hit, line 61).

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `references/convention-fit.md`, `extended-code-review/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-01`'s reading prints, first, exactly one paragraph of `extended-code-review/SKILL.md`, which cites `references/convention-fit.md` in a sentence carrying a condition word and names C1's brief and the whole project as its subject, and then exactly one paragraph of the reference opening "Read this file only when" that does not name `impl-verify` 2f as its only reader, where the planning base prints `[]` and the old opening. Its negative control prints `[]` and `[]`.
- [ ] Lead A prints `[]` at the round's result commit: the reference is on no skill's mandatory path.
- [ ] Lead B prints, at the round's result commit, the same two lines as at the planning base: `impl-verify`'s 2f subsection, and `[('Restated enum value', 'IV-nn'), ('Rebuilt framework component', 'IV-nn'), ('Missing role suffix', 'IV-nn'), ('Reuse control', 'none')]`.
- [ ] `references/convention-fit.md` carries every bullet of step 1: the subject-neutral opening, the generalised inputs with `AGENTS.md`, its imports, the inventory and the manifests, the three named checks with the Rule of Three sentence, the shared and per-card recording rules, `pragmatic-review`'s checks 2 and 3, and the measured cases with the sentence under them.
- [ ] This card's own commit changes `extended-code-review/SKILL.md` only by adding the one paragraph of step 2.
- [ ] `python3 tools/skill_payload_budget.py` exits 0, `extended-code-review` under the 48,000 B target.
- [ ] These readers pass by name: `tests.test_skill_behaviour.ContextCostTests`, `.ReferenceClassificationPinTests`, `.UntrustedContentWiringTests`, `.AgentBriefBoundaryTests`, `.RuntimeExecutionBriefTests`, `.ReviewClusterCoverageTests`, `.DefaultOptimizationAdmissionTests`, `.ReviewAreaSplitCompletenessTests`, `.SeverityMappingAccuracyTests`, `.SharedRuleWiringTests` and `.FindingVocabularyTests`; `tests.test_durable_projection.AuthoredReviewReceiptTests`; `tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests`; `tests.test_artifact_roots`; `tests.test_skill_payload_budget`.
- [ ] The declared `corpus-sweep` tests that read skill and reference files pass, in `tests.test_lightweight_contract`, `tests.test_runtime_execution_contract`, `tests.test_gate_reader_scope_contract` and `tests.test_review_cycle_change_brief_contract`, by the names `## Execution plan` lists.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: from a clean clone of the round's result commit, `OP-01`'s Read how, run verbatim, prints the two values this Definition of Done's first bullet names, with exit 0, and leads A and B print theirs. The implementation report records the outputs, their exit statuses and the toolkit commit.

#### Edge cases
- The extended paragraph without its condition word puts the reference on `extended-code-review`'s mandatory path, and lead A then prints `['extended-code-review']`.
- A change to any measured-cases row's first or last cell moves lead B's second line, the closed `OP-06` reading of the 1059 report.
- `impl-verify` 2f's line is not touched, so lead B's first line prints the same subsection.
- A reference whose opening still names `impl-verify` 2f as its only reader leaves `OP-01`'s second printed value equal to the planning base's.
- Not testable here, and why: whether a C1 reviewer reaches the reference's verdicts on real consumer code, and whether a whole-tree subject in a large repository stays one finding per kind of miss per module. Both are judgments, read on the first consumer review published after the release (the source's A-01 and A-04).

#### Test scenarios
- **Unit:** `OP-01`'s reading prints one extended paragraph and one subject-neutral opening; at the planning base it prints `[]` and the 2f-only opening, and its control prints `[]` twice.
- **Integration:** lead A prints `[]`; with the paragraph's condition word removed it prints `['extended-code-review']`.
- **Integration:** lead B prints the four verdict pairs; with any measured-cases row's verdict cell changed it prints a different list.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2, IMPL-3, IMPL-4

### IMPL-2: the latest-changes review checks a diff's added code for convention fit against the whole repository, not the changed file

**Source:** `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md#OP-02`
**Severity/Priority:** medium
**Workstream:** A — the convention-fit check in the review skills
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6028 tests in 3392.2s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fb9ad4de18cbd9203e9f889b876ba0d1d11eedd9`, the 16.12.18 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_skill_behaviour` 38.7 s (296 tests), `tests.test_tests_review_contract` 2.2 s (83 tests), `tests.test_goal_loop_contract` 146.2 s (38 tests), `tests.test_artifact_roots` 3.7 s (3 tests), `tests.test_skill_payload_budget` 1.0 s (31 tests), `tests.test_lightweight_contract` 69.3 s (132 tests), `tests.test_runtime_execution_contract` 166.3 s (341 tests), `tests.test_gate_reader_scope_contract` 12.9 s (25 tests), `tests.test_review_cycle_change_brief_contract` 2.4 s (44 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

`OP-02` is the second half of Mateusz's request (the source's B-02). Step 5's "Convention drift — new code doesn't match existing patterns in the file" judges a diff against its own file: the module-local reading `docs/audits/pragmatic-review-report-v87.md#CR-01` removed from the planner, where the Litoralul cards cited only the module's own divergent precedent. Step 1 reads `CLAUDE.md` alone, so `AGENTS.md` and its imports, the inventory and the manifests are never read, and area 3 is selected only for a new file (the source's E-06). This card replaces that bullet with the shared check, its subject the diff's added code. The `CLAUDE.md pattern deviation` bullet beside it stays: it fills the report's `## Pattern Deviations` table.

#### Reading at guide time

`docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md#OP-02` — From the toolkit root: `python3 -c "t=open('latest-changes-review/SKILL.md',encoding='utf-8').read();s=t.index('\n### Step 5: ');e=t.index('\n### Step 6: ',s);print([l for l in t[s:e].split('\n') if l.startswith('- **Convention')])"`; proxy: the Step 5 section between its `### Step 5: ` heading and the next `### Step 6: ` heading, located with `str.index`, and its lines that start with `- **Convention`; negative control: the same command with `redo-code-review/SKILL.md` in place of `latest-changes-review/SKILL.md` (a skill whose Step 5 has no such bullet) → `[]`, exit 0, at the head and with the stand-in bytes

Value at emission: `` ["- **Convention drift** — new code doesn't match existing patterns in the file"] `` at `0ccffe98`. With the stand-in bytes it prints `` ['- **Convention fit** — when the diff adds code, check that code per `references/convention-fit.md` against the whole repository, never the changed file alone'] ``. Both runs and the control were executed for this report

The two lines above are the source cell and its value, verbatim, behind the ref. Re-run at the planning base `0ccffe98`, the command prints the same line, and its negative control prints `[]` there and with the planned bytes. Its one printed value is the key this card's step moves. Lead A, IMPL-1's mandatory-path classifier, must not list `latest-changes-review` at the round's result commit; it prints `[]` at the planning base and with the planned bytes, and `['latest-changes-review']` with the planned bullet's condition word removed (`measure/counterfactuals.txt`).

#### What to do

1. In `latest-changes-review/SKILL.md`'s `### Step 5: Check for common diff-specific issues`, replace the `- **Convention drift**` bullet with one bullet whose line opens `- **Convention fit**`. In one sentence carrying a condition word, it checks the diff's added code per `references/convention-fit.md` against the whole repository, never the changed file alone. Stand-in: `` - **Convention fit** — when the diff adds code, check that code per `references/convention-fit.md` against the whole repository, never the changed file alone ``.
2. Change no other byte of the file: the `CLAUDE.md pattern deviation` bullet, Step 1, the area table, the tests pillar and the `## Pattern Deviations` template stay as they are.

Reuse: the shared reference IMPL-1 rewrites (`git grep -n 'references/convention-fit.md' -- ':!docs' ':!CHANGELOG.md' ':!CLAUDE.md'` → hit), and Step 5's own bullet list (`grep -n '### Step 5: Check for common diff-specific issues' latest-changes-review/SKILL.md` → hit, line 163).

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `latest-changes-review/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-02`'s reading prints exactly one line, opening `- **Convention fit**`, which cites `references/convention-fit.md` in a sentence carrying a condition word, names the diff's added code and the whole repository, and says never the changed file alone, where the planning base prints the "Convention drift" line. Its negative control prints `[]`.
- [ ] Lead A does not list `latest-changes-review` at the round's result commit.
- [ ] This card's own commit changes `latest-changes-review/SKILL.md` only on that one line.
- [ ] `python3 tools/skill_payload_budget.py` exits 0, `latest-changes-review` under the 48,000 B target.
- [ ] These readers pass by name: `tests.test_skill_behaviour.ContextCostTests`, `.HandoffInstructionHomeTests`, `.ReviewClusterCoverageTests`, `.DefaultOptimizationAdmissionTests`, `.SeverityMappingAccuracyTests`, `.ReferenceClassificationPinTests` and `.UntrustedContentWiringTests`; `tests.test_tests_review_contract.TestsLensContainmentTests`; `tests.test_goal_loop_contract.IndependentMeasurementRoutingTests`; `tests.test_lightweight_contract.LightweightContractTests.test_finding_producers_use_stable_rows_and_lossless_check`; `tests.test_artifact_roots`; `tests.test_skill_payload_budget`.
- [ ] The declared `corpus-sweep` tests that read skill and reference files pass, in `tests.test_lightweight_contract`, `tests.test_runtime_execution_contract`, `tests.test_gate_reader_scope_contract` and `tests.test_review_cycle_change_brief_contract`, by the names `## Execution plan` lists.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: from a clean clone of the round's result commit, `OP-02`'s Read how, run verbatim, prints the one line this Definition of Done's first bullet names, with exit 0. The implementation report records the output, its exit status and the toolkit commit.

#### Edge cases
- The new bullet without its condition word puts the reference on `latest-changes-review`'s mandatory path, and lead A then lists it.
- The `CLAUDE.md pattern deviation` bullet still prints in Step 5: the reading's filter `- **Convention` does not match it, and its line stays byte-identical.
- A diff whose only change is a deleted line adds no code, so the bullet's condition does not hold for it.
- Not testable here, and why: whether a reviewer judging a real diff reads the host code outside the changed file. It is a judgment, read on the first consumer latest-changes review published after the release (the source's A-01).

#### Test scenarios
- **Unit:** `OP-02`'s reading prints the one convention-fit line; at the planning base it prints the "Convention drift" line, and its control prints `[]`.
- **Integration:** `tests.test_skill_behaviour.ContextCostTests.test_latest_changes_counts_its_unconditional_review_areas_read` still passes: Step 3's unconditional read of `references/review-areas.md` is untouched.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

### IMPL-3: the fresh redo audit applies the convention-fit check to the whole tree, byte for byte in place of its `CLAUDE.md`-only line

**Source:** `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md#OP-03`
**Severity/Priority:** medium
**Workstream:** A — the convention-fit check in the review skills
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6028 tests in 3392.2s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fb9ad4de18cbd9203e9f889b876ba0d1d11eedd9`, the 16.12.18 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_skill_behaviour` 38.7 s (296 tests), `tests.test_goal_loop_contract` 146.2 s (38 tests), `tests.test_review_cycle_change_brief_contract` 2.4 s (44 tests), `tests.test_runtime_execution_contract` 166.3 s (341 tests), `tests.test_lifecycle_gate_dispatch` 450.2 s (120 tests), `tests.test_context_budget_rerecord` 100.4 s (28 tests), `tests.test_artifact_roots` 3.7 s (3 tests), `tests.test_skill_payload_budget` 1.0 s (31 tests), `tests.test_lightweight_contract` 69.3 s (132 tests), `tests.test_gate_reader_scope_contract` 12.9 s (25 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

`OP-03` answers "and somewhere else?" (the source's B-03 and C-01). redo's fresh audit runs "the same 24-area checklist used by `/extended-code-review`" and judges conventions by `CLAUDE.md` alone, in Step 2 item 3: "Use the current conventions as evaluation criteria: does current code follow what CLAUDE.md prescribes?" Once IMPL-1 lands, an extended audit's convention-fit `CR-nn` row would meet a fresh audit that never runs the check and read `NOT OBSERVED AT THIS REF`, and a Review Cycle `full` route's closing `/redo-code-review` could close its re-audit clean on a check it never ran (the source's E-07).

`redo-code-review`'s invocation is the `review` family's maximum, 193,298 B, and `redo-code-review/SKILL.md` prints `[(20702, 'review')]` in the context-budget one-liner: one added byte moves the recorded maximum and owes the two-pass re-record. So the new line replaces item 3 byte for byte (the source's C-03). Item 3's `CLAUDE.md`-only evaluation is the shared reference's first check, whose inputs add `AGENTS.md` and its imports, the inventory and the manifests, so nothing it asked is lost. With the stand-in line, `redo-code-review/SKILL.md` stays 19,664 B and the context check changes 0 files.

#### Reading at guide time

`docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md#OP-03` — From the toolkit root: `python3 -c "t=open('redo-code-review/SKILL.md',encoding='utf-8').read();s=t.index('\n### Step 2: ');e=t.index('\n### Step 3: ',s);print([l for l in t[s:e].split('\n') if l[:3]=='3. '])"`; proxy: the Step 2 section between its `### Step 2: ` heading and the next `### Step 3: ` heading, located with `str.index`, and its lines whose first three characters are `3. `; negative control: the same command with `latest-changes-review/SKILL.md` in place of `redo-code-review/SKILL.md` (a skill whose Step 2 has no numbered item) → `[]`, exit 0, at the head and with the stand-in bytes

Value at emission: `['3. Use the current conventions as evaluation criteria: does current code follow what CLAUDE.md prescribes?']` at `0ccffe98`. With the stand-in bytes it prints `` ["3. When code exists, C1's brief carries `references/convention-fit.md` with the whole tree as its subject."] ``, and `redo-code-review/SKILL.md` stays 19,664 B. Both runs and the control were executed for this report

The two lines above are the source cell and its value, verbatim, behind the ref. Re-run at the planning base `0ccffe98`, the command prints the same line, and its negative control prints `[]` there and with the planned bytes. Its one printed value is the key this card's step moves.

Two leads carry what the card must hold still, each run verbatim from the repository root by `measure/leads.sh`, and the final close runs both:
- Lead A, IMPL-1's mandatory-path classifier, must not list `redo-code-review`. It prints `[]` at the planning base and with the planned bytes, and `['redo-code-review']` with the word "When" removed from the stand-in line.
- Lead C, the file's byte count: `python3 -c "print(len(open('redo-code-review/SKILL.md','rb').read()))"`. It prints `19664` at the planning base and with the planned bytes, and `19646` with the word "When" removed.

#### What to do

1. In `redo-code-review/SKILL.md`'s `### Step 2: Read project context`, replace item 3 with one line of exactly 106 bytes, the length of the line it replaces. It opens `3. `, carries a condition word, and hands C1's brief `references/convention-fit.md` with the whole tree as its subject. Stand-in, 106 bytes: `` 3. When code exists, C1's brief carries `references/convention-fit.md` with the whole tree as its subject. ``.
2. Change no other byte of the file, so it stays 19,664 B. Items 1 and 2, the fresh-session requirement, Steps 3 to 6, the delta taxonomy and the report template stay as they are.
3. Do not re-record the context figures. The integration owner runs the context check once and expects `0 files changed`.

Reuse: the shared reference IMPL-1 rewrites (`git grep -n 'references/convention-fit.md' -- ':!docs' ':!CHANGELOG.md' ':!CLAUDE.md'` → hit), and the canonical split's `C1` (`grep -n 'C1. covers areas 1-4' references/review-areas.md` → hit, line 9).

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `redo-code-review/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-03`'s reading prints exactly one line, opening `3. `, which carries a condition word, cites `references/convention-fit.md`, gives it to C1's brief and names the whole tree as its subject, where the planning base prints the `CLAUDE.md`-only item. Its negative control prints `[]`.
- [ ] Lead C prints `19664`: the file is byte-neutral.
- [ ] Lead A does not list `redo-code-review` at the round's result commit.
- [ ] This card's own commit changes `redo-code-review/SKILL.md` only on that one line.
- [ ] These readers pass by name: `tests.test_skill_behaviour.RedoFreshFirstTests`, `.ContextCostTests`, `.ContextRemeasureWriterTests`, `.AgentBriefBoundaryTests`, `.RuntimeExecutionBriefTests`, `.ReviewAreaSplitCompletenessTests`, `.ReviewClusterCoverageTests`, `.DefaultOptimizationAdmissionTests`, `.SeverityMappingAccuracyTests`, `.ReferenceClassificationPinTests` and `.UntrustedContentWiringTests`; `tests.test_goal_loop_contract.IndependentMeasurementRoutingTests` and `tests.test_goal_loop_contract.GoalConditionLengthContractTests.test_full_pipeline_condition_carries_the_closing_code_rereview`; `tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests`; `tests.test_runtime_execution_contract.TaskClassRoutingPolicyTests.test_a_top_rung_seeded_defect_miss_stops_at_an_operator_gate`; `tests.test_lifecycle_gate_dispatch.InstalledToolkitRecipeSweepTests.test_the_three_protected_actor_recipes_are_resolved`; `tests.test_context_budget_rerecord.ContextBudgetRerecordTests.test_ceiling_breach_refuses_without_writing` and `.test_existing_acknowledgement_is_not_silently_rewritten`; `tests.test_artifact_roots`; `tests.test_skill_payload_budget`.
- [ ] The declared `corpus-sweep` tests that read skill and reference files pass, in `tests.test_lightweight_contract`, `tests.test_runtime_execution_contract`, `tests.test_gate_reader_scope_contract` and `tests.test_review_cycle_change_brief_contract`, by the names `## Execution plan` lists.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit, and the integration owner's lead D prints `context budget: check OK; 0 files changed` there.
- [ ] Production effect: from a clean clone of the round's result commit, `OP-03`'s Read how, run verbatim, prints the one line this Definition of Done's first bullet names, with exit 0, and lead C prints `19664`. The implementation report records the outputs, their exit statuses and the toolkit commit.

#### Edge cases
- A line one byte longer or shorter than 106 B moves lead C off `19664`, and lead D then reports `review.measured_max_bytes` against the recorded 193,298 B.
- A line without its condition word puts the reference on `redo-code-review`'s mandatory path: lead A lists it, and the invocation takes in the whole reference, live 196,916 B, past the 194,545 B the 1.10 floor allows (`measure/leads-counterfactual-redo.txt`).
- A prior audit's convention-fit row is judged by the same check in the fresh audit, so its status comes from a reading, not from an absent check. Not testable here, and why: the status is a protected synthesis judgment of a real delta audit, read on the first consumer redo review published after the release (the source's A-01).

#### Test scenarios
- **Unit:** `OP-03`'s reading prints the one item-3 line citing the reference; at the planning base it prints the `CLAUDE.md`-only item, and its control prints `[]`.
- **Integration:** lead C prints `19664` and lead D prints `0 files changed`; with the word "When" removed, lead C prints `19646` and lead D exits 1.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

### IMPL-4: the subtractive review's area 6 names a value or mechanism restated beside existing code or a declared dependency

**Source:** `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md#OP-04`
**Severity/Priority:** low
**Workstream:** A — the convention-fit check in the review skills
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6028 tests in 3392.2s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `fb9ad4de18cbd9203e9f889b876ba0d1d11eedd9`, the 16.12.18 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_skill_behaviour` 38.7 s (296 tests), `tests.test_lightweight_contract` 69.3 s (132 tests), `tests.test_runtime_execution_contract` 166.3 s (341 tests), `tests.test_gate_reader_scope_contract` 12.9 s (25 tests), `tests.test_review_cycle_change_brief_contract` 2.4 s (44 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

`OP-04` also answers "and somewhere else?" (the source's B-03 and C-05). Area 6 of the subtractive review, "Two mechanisms, one job", looks for parallel implementations in the tree, and `pragmatic-review`'s inventory never reads a dependency manifest: both files name a manifest and a declared dependency 0 times (the source's E-08). A rate limiter rebuilt beside a declared `symfony/rate-limiter` has its second mechanism in a dependency, outside the tree, and a restated enum value has its survivor elsewhere in the repository. This card adds one bullet to area 6 that finds them through checks 2 and 3 of the shared reference. Its removal shape already fits: name the survivor, migrate the callsites, delete the loser. The lens still adds nothing to the target, and its recorded-justification step still runs first.

#### Reading at guide time

`docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md#OP-04` — From the toolkit root: `python3 -c "t=open('references/pragmatic-review-areas.md',encoding='utf-8').read();s=t.index('\n### 6. ');e=t.index('\n### 7. ',s);print(repr(t[s+1:e]))"`; proxy: the `### 6. ` heading and the next `### 7. ` heading after it, located with `str.index`; negative control: the same command with `references/repo-inventory.md` in place of `references/pragmatic-review-areas.md` (a reference without those headings) → `ValueError: substring not found`, exit 1, at the head and with the stand-in bytes

Value at emission: `'### 6. Two mechanisms, one job\n- Parallel implementations of one behaviour, one of them the intended path\n- A shim, adapter, or compatibility wrapper whose other side is gone\n- A second source of truth kept in sync by hand\n- **Removal shape:** name the survivor, migrate the callsites, delete the loser — in that order\n'` at `0ccffe98`. With the stand-in bytes the same area prints one more bullet before the removal shape, naming a value, helper or mechanism restated beside existing code or a declared dependency that does the job, found by checks 2 and 3 of `references/convention-fit.md`, with the existing one as the survivor; the other four lines are unchanged. Both runs and the control were executed for this report

The two lines above are the source cell and its value, verbatim, behind the ref. Re-run at the planning base `0ccffe98`, the command prints the same area, and its negative control prints `ValueError: substring not found`, exit 1, there and with the planned bytes. Its one printed value is the key this card's step moves.

#### What to do

1. In `references/pragmatic-review-areas.md`'s `### 6. Two mechanisms, one job`, add one bullet after `- A second source of truth kept in sync by hand` and before `- **Removal shape:**`. It names a value, helper or mechanism restated beside existing code or a declared dependency that does the job; in a sentence carrying a condition word, it says checks 2 and 3 of `references/convention-fit.md` find one; and it names the existing one as the survivor. Stand-in, wrapped over two lines: `` - A value, helper or mechanism restated beside existing code or a declared dependency that does the job; `` and `` when checks 2 and 3 of `references/convention-fit.md` find one, the existing one is the survivor ``.
2. Change no other byte of the file: the opening, the admission gate, the three refusals, the other eight areas and area 6's removal shape stay as they are.

Reuse: the shared reference IMPL-1 rewrites (`git grep -n 'references/convention-fit.md' -- ':!docs' ':!CHANGELOG.md' ':!CLAUDE.md'` → hit), and area 6's own removal shape (`grep -n 'Removal shape:\*\* name the survivor' references/pragmatic-review-areas.md` → hit, line 80).

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `references/pragmatic-review-areas.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-04`'s reading prints area 6 with exactly one more bullet before its removal shape, naming a value, helper or mechanism restated beside existing code or a declared dependency that does the job, found by checks 2 and 3 of `references/convention-fit.md`, with the existing one as the survivor; the other four lines of the area print as at the planning base. Its negative control prints `ValueError: substring not found`, exit 1.
- [ ] This card's own commit changes `references/pragmatic-review-areas.md` only by adding that bullet.
- [ ] These readers pass by name: `tests.test_skill_behaviour.ContextCostTests` and `.ReferenceClassificationPinTests`; `tests.test_lightweight_contract.LightweightContractTests.test_every_reference_citation_inside_a_reference_resolves` and `.test_all_literal_markdown_references_exist`.
- [ ] The declared `corpus-sweep` tests that read skill and reference files pass, in `tests.test_lightweight_contract`, `tests.test_runtime_execution_contract`, `tests.test_gate_reader_scope_contract` and `tests.test_review_cycle_change_brief_contract`, by the names `## Execution plan` lists.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: from a clean clone of the round's result commit, `OP-04`'s Read how, run verbatim, prints the area this Definition of Done's first bullet names, with exit 0. The implementation report records the output, its exit status and the toolkit commit.

#### Edge cases
- The bullet cites a reference that exists at the planning base, so `test_every_reference_citation_inside_a_reference_resolves` passes with it.
- The bullet adds no remedy beyond removal: its survivor is the existing symbol or declared dependency, and area 6's removal shape stays byte-identical.
- Not testable here, and why: whether a subtractive reviewer reads a target's manifests before proposing a removal, and whether the module's recorded justification (a host that had no such dependency when it was written) keeps it. Both are judgments, read on the first consumer pragmatic review published after the release (the source's A-01).

#### Test scenarios
- **Unit:** `OP-04`'s reading prints area 6 with the one new bullet; at the planning base it prints the four bullets, and its control raises `ValueError`.
- **Integration:** `tests.test_lightweight_contract.LightweightContractTests.test_every_reference_citation_inside_a_reference_resolves` passes with the new citation inside a reference.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| One check owned by one on-demand reference with no single consumer: each citing step names only its subject (a card, a diff, the whole tree) and its own finding class, cites it with a condition word, and keeps it off every mandatory path | IMPL-1 | `references/convention-fit.md` | `impl-verify` 2f (unchanged), IMPL-1 (`extended-code-review/SKILL.md`), IMPL-2 (`latest-changes-review/SKILL.md`), IMPL-3 (`redo-code-review/SKILL.md`), IMPL-4 (`references/pragmatic-review-areas.md`) |

IMPL-1 creates the pattern and runs first in Agent 1; IMPL-2, IMPL-3 and IMPL-4 use it and are each `Blocked by` IMPL-1.

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and its one agent is delegated. Agent 1 runs through the Claude Workflow delegated pipeline on Codex Luna, the newest release the live catalogue offers, at its strongest accepted effort, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. It is `standard`, and its integrator and fix stages run at that tier. It runs IMPL-1 first, then IMPL-2, IMPL-3 and IMPL-4. No card needs an operator answer before the wave is prepared. No commit lands between the wave's cut and its close.

### Guide execution wave 1
- Relation forced by: dependency — IMPL-2, IMPL-3 and IMPL-4 cite the reference IMPL-1 rewrites, so the four cards share Agent 1 and run in sequence, IMPL-1 first; the agent owns all five Scope files and wave 1 has no second agent
- **Agent 1 — Workstream A: the convention-fit check in the review skills** — IMPL-1, IMPL-2, IMPL-3, IMPL-4 — files: `references/convention-fit.md`, `extended-code-review/SKILL.md`, `latest-changes-review/SKILL.md`, `redo-code-review/SKILL.md`, `references/pragmatic-review-areas.md` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 4 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands are the cards' own readings plus the readers their Definitions of Done name. Run a test class or method by name. Never run the whole suite, and never run a module of several hundred seconds whole. Concretely:
- Agent 1, each card in turn: the card's source command and its negative control, and its leads (IMPL-1: A and B; IMPL-2: A; IMPL-3: A and C), each in its own invocation; then the reader classes its Definition of Done names, in one `python3 -m unittest` invocation per card.
- The declared `corpus-sweep` tests each card owes, once after the last card: `tests.test_lightweight_contract.LightweightContractTests.test_active_skills_do_not_reference_removed_runtime`, `.test_all_literal_markdown_references_exist`, `.test_every_reference_citation_inside_a_reference_resolves`, `.test_every_reference_is_cited_by_an_active_instruction`, `.test_every_skill_has_frontmatter_and_shared_reference_link` and `.test_no_skill_commits_through_a_plain_git_commit`; `tests.test_lightweight_contract.DocumentedReportTemplateTests.test_every_documented_report_template_carries_its_own_handoff`; `tests.test_lightweight_contract.ObservableProhibitionContractTests.test_every_expected_effects_author_reaches_all_four_prohibitions`; `tests.test_lightweight_contract.HandoffTemplateContractTests.test_every_documented_handoff_template_carries_all_five_fields`; `tests.test_lightweight_contract.RepeatableArtifactTests.test_no_active_instruction_mints_a_name_from_its_predecessor`; `tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_every_admission_mandating_skill_requires_a_launched_sub_agent`; `tests.test_runtime_execution_contract.ManagedProbeWorkspaceContractTests.test_active_instructions_expose_no_lower_level_probe_route`; `tests.test_gate_reader_scope_contract.ContractTextTests.test_the_rule_has_exactly_one_home`; `tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests.test_the_source_report_template_has_exactly_one_non_docs_owner`. With the planned bytes, these and six more declared sweeps ran in 81 s (`measure/sweeps-run.log`).
- Not in a worker: `tests.test_skill_behaviour`, `tests.test_lightweight_contract`, `tests.test_runtime_execution_contract`, `tests.test_goal_loop_contract`, `tests.test_lifecycle_gate_dispatch`, `tests.test_context_budget_rerecord`, `tests.test_report_content_contract*`, `tests.test_round_close*` and `tests.test_delivery_flow_e2e*` whole. The whole-tree gate runs them. No card changes a Python file, so no `ruff` or `mypy` run is owed in a worker.

Run every reading once, serially, from a clean `git clone --shared` of the result under this project's work root, never in the primary checkout. Run them under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset), with `/usr/local/opt/node@22/bin` and `/usr/local/bin` on `PATH`. If a sandbox cannot run one, it is a pending check, and the final close runs it. Disk is tight on this host: every reading's clone is deleted after it.

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116`.
  - Every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code`. `## Open at planning` names the refusal under another session.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The root is closed once, with `evidence_retention.py close`, after this package reaches `cycle_complete` and its closing outcome is committed.
- Wave 1. The delegated run `c30-cf-w1` is prepared with `--cards IMPL-1,IMPL-2,IMPL-3,IMPL-4` and closed by `close-round 1 c30-cf-w1 --final`, under the integration owner that `close-round` records. If the integrator stage commits nothing, follow `## Open at planning`.
- Context re-record. None is owed, because relation 3 derived no moved value. With every card's planned bytes, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. This is lead D.
  - After the writer is integrated, the integration owner runs that command once.
  - If it prints anything other than `0 files changed`, that is a deviation. The integration owner then re-records before the whole-tree gate, by CLAUDE.md's two-pass route, each pass its own commit. First, `python3 tools/context_budget_rerecord.py apply --advance-provenance` at a clean HEAD writes the interim outputs, which are committed. Then a second `apply --advance-provenance` advances the provenance, which is committed too.
- Whole-tree gate. The orchestrator runs the integrated whole-tree gate once, at the round's final integration commit, under the host lock and on a quiet host (`## Open at planning`). It runs with `/usr/local/opt/node@22/bin` first on `PATH` and with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/asystent-frozen-9118d6c0`, the frozen Asystent clone at `9118d6c`.
- Final readings. `close-round --final` runs, in its clean clone, the four source commands and their negative controls, and leads A, B, C and D.
- Report kit. Run this round's `round_close.py report-kit` from this repository at the round's final integration commit, with `--output-dir /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/report-kit-cf` and the run directory `records.noindex/c30-cf-w1`.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`.
- Release step. Under G-162 and G-175, the coordinator releases 16.12.19 once, after the four cards are verified. `CLAUDE.md`'s current-state lines, `version.txt` and `CHANGELOG.md` change at the release, after `CLAUDE.md`'s readers run.
- Closing outcome, at the closing verification-chain head: the owner of `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md` re-runs the four readings, and records beside the verdicts the lines leads A to D print at that head (the goal doc's BC-5).

## Handoff
- Source: `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md`
- Scope: `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md#OP-01`, `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md#OP-02`, `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md#OP-03`, `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md#OP-04`
- State: `planned`
- Evidence: `uncommitted`; planned at `0ccffe98070fc0fd034fa810f1dd7644d8da6c4d`, where every planning reading ran. Its staged gate and plan admission ran in a shared clone of it
- Next: `/start-impl docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md`
