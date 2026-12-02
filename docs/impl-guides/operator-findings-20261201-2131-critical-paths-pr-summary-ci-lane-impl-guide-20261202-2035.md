# Implementation guide — the PR/Jira change summary's placeholder refusal by the skeleton's own token record: `summary_skeleton` records every token it writes, `summary_refusals` refuses each recorded token left in place, and the angle-bracket pattern goes (OP-05)

**Toolkit version:** 16.12.65
**Source:** `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md`
**Generated:** 2026-12-02 20:35 CET
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261202-2035.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans one finding of one root, `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-05`, as one card, IMPL-1, in one agent and one wave. It is a new package by Mateusz's decision `G-438-Q1` (`docs/audits/operator-decisions-20261202-2020-g423-stall-and-consumer-defect-route.md`): "a new one-card cycle on OP-05 whose criterion is exactly the tokens `summary_skeleton` emitted, recorded by the skeleton and refused while still present". The root's other six findings were verified and closed by the G-423 package. `python3 references/finding_guard.py open --root .` at the planning base prints `open findings: 61 / 1945`, and `OP-05` is the root's only open ref (`verification open`, held `partial` by three verifications; `plan/runs/open-base.txt`). Each open ref's own finding row was matched against the subject's words (placeholder, `summary_refusals`, `summary_skeleton`, `render_summary`, `pr_export`, pr-export, change summary, Jira, QA depth, angle); only `OP-05` matches (`plan/runs/lineage-open.txt`), so the card carries no extra recurrence Source.

The subject's lineage, walked before the card was written:
- **pr-export itself.** `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md#OP-03` built the clean export branch (16.12.36) and closed `achieved`. It wrote no PR body and is no attempt on this subject.
- **G-423 round 1.** The first guide `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261201-2136.md#IMPL-5` was executed (implementation report `…-impl-report-20261202-1442.md`, result `633e27ac`). What it changed: `tools/pr_export.py` (`summary_skeleton`, `summary_refusals`, `render_summary`, the `summary` subcommand), `tests/test_pr_export.py`, `references/change-summary.md`, `pr-export/SKILL.md`. Outcome recorded: `partial` (`…-verify-report-20261202-1533.md`): the placeholder rule read only `where`, and the write-keyword clause had no killing test.
- **G-423 repair attempt 2.** The same card (`…-impl-report-20261202-1830.md`, fix `e6ba3554`) changed `tools/pr_export.py` and `tests/test_pr_export.py`. Outcome recorded: `partial` (`…-verify-report-20261202-1853.md`): it refused every `<…>` substring in seven cells, so real shell, XML and SQL values were refused.
- **G-423 repair attempt 3.** The same card (`…-impl-report-20261202-1941.md`, fix `a10e2f16`) changed `tools/pr_export.py` and `tests/test_pr_export.py`. Outcome recorded: `partial` (`…-verify-report-20261202-1957.md`): it refused only lowercase, whitespace-bounded tokens and URL query values, so 21 of 28 placeholder shapes passed, and it rewrote three planted refusal inputs to fit. The cycle then stalled (K=2, `f6156034`), and 16.12.65 released the attempt-3 code by `G-438-Q2`.

**Convergence gate.** One attempted cycle, G-423, carried this subject, in three executed rounds, each with a recorded `partial`; each round changed a tool and a test, so none is a paperwork cycle and the paperwork gate does not fire. Counting each executed round as an attempt gives 3, which fires the convergence gate; Mateusz answered exactly that question after the stall with `G-438-Q1`, so this guide records it as `ratified at attempted=3`. The gate fires again only when an attempt under this package takes the count to 4.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row. **One card needs a decision** (`## Open at planning`), because three binding inputs cannot all hold literally; the card is written for the recommended answer, with the alternative's deltas stated in place.

## Planning base and evidence

- **Base.** The planning base is `bb56dc1803728e212b93eb64a1a15134a89cb1ab` (release 16.12.65). `version.txt` reads `16.12.65`.
- **Trees,** all `git clone --shared` clones under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/op05/`, all at the planning base:
  - `pclone`: the staged gate and plan admission ran there over this guide and its Goal doc, staged. It is left in place.
  - `pbase`: every base reading, the open set and the context packet.
  - `pstand`: the planner's stand-in for the recommended answer, `plan/standin.py` applied to `tools/pr_export.py` (`plan/standin.patch`, SHA-256 `9438016f0e2db7a33602b29ba7092d894301c584796ddb12f07fc9c59cda1d11`) plus a paragraph in `references/change-summary.md`. Stand-ins are planning evidence only; the writer may word and build everything differently.
  - `pctl`: the negative controls, restored after each run.
- **How the readings ran.** `plan/` below is this planner's folder, `…/op05/plan/`. Every command runs from the tree's root under the skills-runtime venv interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3` (Python 3.14.10) first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset (`scripts/env.sh`) and `PYTHONDONTWRITEBYTECODE=1`. `plan/extract_reading.py` extracts `OP-05`'s `Read how` command from the committed source into `plan/op05-read-how.cmd` (SHA-256 `41c868efb36b03c7bca4cea2ecc6787abfc68289e3e229b53bc6889ddd95d997`), run through `/bin/sh -c`. `plan/cells.py` copies the `Read how` and `Value at emission` cells into this guide byte for byte. `plan/shapes.py` plants every inherited counterexample into the tests' own `filled_summary()` and prints which `summary_refusals` refuses; with `--record` each placeholder case carries the record naming its token, and each real value carries the record `summary_skeleton` writes for a card, a diff and a record with a clickable, a `(cron)` and a `(partner)` entry point. Logs are in `plan/runs/`.
- **What the base reads.**
  1. `OP-05`'s reading prints nothing at the planning base (exit 0). At `72beb502`, before IMPL-5, it prints its three lines (`plan/runs/ctl-pre-impl5.out`). The reading cannot tell attempt 3 from its predecessors, as `…-verify-report-20261202-1957.md` notes.
  2. `plan/shapes.py` at the base (`plan/runs/base-shapes.out`): 13 of the 34 planted placeholder values are refused, and 21 pass, exactly the 21 shapes `…-verify-report-20261202-1957.md` lists; all 8 real values pass. `plan/shapes.py --record` exits 1 at the base with `KeyError: 'placeholders'`, because the skeleton records nothing (`plan/runs/base-shapes-record.out`).
  3. `tests.test_pr_export` passes: `Ran 36 tests`, OK (`plan/runs/base-test-pr-export.out`).
  4. The `CLAUDE.md` context one-liner prints `[]` for `tools/pr_export.py`, `references/change-summary.md` and `pr-export/SKILL.md`: none is on any family's mandatory path, so no context figure moves. They are 35,134 B, 3,984 B and 3,259 B; `tests/test_pr_export.py` is 54,100 B.
  5. The context packet: `python3 tools/context_packet.py build --root . --commit bb56dc1803728e212b93eb64a1a15134a89cb1ab --request docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-05` exits 0 and `verify` with the same request exits 0; its `full_read_paths` is the source report, which this planner read in full beside the three verification reports, the first guide's IMPL-5 card, the decision register and the code.
- **What the stand-in showed** (`pstand`, the recommended answer):
  1. `OP-05`'s reading prints nothing.
  2. `plan/shapes.py --record` (`plan/runs/stand-shapes-record.out`): all 34 placeholder values are refused under their records, and all 8 real values pass under the skeleton's own record.
  3. `plan/shapes.py` with no record (`plan/runs/stand-shapes-unrecorded.out`): the 9 placeholder values carrying `<id>` in any case are refused, the other 25 pass, and of the real values only the XML body with an `<id>` element is refused, the decision's named cost.
  4. **The FILL rule reads the record.** The first stand-in left `_fill_marker_paths` reading the whole summary, so the new `placeholders` list, which holds the skeleton's `{{FILL: …}}` markers, made every skeleton-derived summary refused for ever: `['summary.placeholders[0] still contains an unfilled FILL marker']` on a completely filled summary. The FILL rule must skip the record (What to do step 2).
  5. `tests.test_pr_export` on the stand-in: 9 failures, all in the two placeholder tests: the 8 subtests of `test_no_required_row_and_final_angle_placeholder_are_refused` (their summaries carry no record and expect the old message) and the XML subtest of `test_shell_xml_and_sql_angle_values_are_not_placeholders` (no record, so the fallback's `<id>` applies) (`plan/runs/stand-test-pr-export.out`). Both tests are rewritten by this card with every planted value kept.
  6. Short claims (`plan/runs/stand-claims.out`): with the record `['<id>']`, `/reservation?id=42` passes and `/reservation?id=<ID>` is refused; a record that is a string, not a list, is refused; the skeleton's slot text `{{STAGING: a confirmed test value}}` left in place is refused; a recorded token in an Optional row's `where` is refused.
  7. The readers of the card's files pass on the stand-in, with the reference paragraph in place: `Ran 69 tests`, OK, over `LightweightContractTests`, `DocumentedReportTemplateTests`, `RepeatableArtifactTests`, `ObservableProhibitionContractTests`, `HandoffTemplateContractTests`, `LifecycleFixtureRoleTests`, `ProseAssertionSubjectTests`, `tests.test_skill_behaviour.CriticalPathToolInclusionPinTests`, `tests.test_finding_prefix_census`, `tests.test_lifecycle_path_census.LifecycleSinkCensusTests` and `tests.test_artifact_roots.ArtifactRootWriterContractTests` (`plan/runs/stand-readers.out`). `ruff check` and `mypy` pass on the stand-in's `tools/pr_export.py`.
- **Negative controls** (each restored after its run):
  - the stand-in without `<id>` in the fallback (option C) → `OP-05`'s reading prints `tools/pr_export.py` (`plan/runs/ctl-no-id-fallback.out`);
  - `pr-export/SKILL.md` spelling `summary refusals` (the verifiers' planted sibling) → it prints `pr-export/SKILL.md` (`plan/runs/ctl-skill-sibling.out`).
- **Whole-tree baseline.** `Ran 6477 tests in 722.7s across 163 modules (0 failed)`: `python3 tools/concurrent_test_run.py`, the 16.12.65 release gate at `ac83fe0d087a945a6fe96ba6f4a0c1573eb563ef` on this host. Its 163 timing records in `~/.local/state/plumbrule/gate-timings.jsonl` are at `jobs` 18 and `depth` `full`, total 6,477 tests, every `returncode` 0. The only later commit, `bb56dc18`, is the release (`version.txt`, `CHANGELOG.md`, `CLAUDE.md`, `docs/current-state-history.md`), a gate input, so no run is reused; the round's own integrated whole-tree run is its measurement, and the card adds tests, so the count rises.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261202-2020-g423-stall-and-consumer-defect-route.md`: `G-438-Q1` (this package and its criterion), `G-438-Q2` (16.12.65 shipped attempt 3), `G-437` (the coordinator's attempt-3 criterion, superseded here by `G-438-Q1`), and `G-435-Q1` to `Q4`, which concern consumer-defect fixes and do not bind a toolkit-internal reader repair.
- `docs/audits/operator-decisions-20261201-2135-g423-source-defaults.md` `G-428-Q7`: pr-export owns the summary, generation over procedure, and the toolkit writes no Jira issue.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation is delegated to Codex Luna; `high` stays with Claude.
- `docs/plumbrule/repo-conventions.md` does not exist. No module is created.
- The planner was launched by a stage brief and does not read the vault; the cycle coordinator owns memory.

**The criterion and how this card applies it (`G-438-Q1`).** A summary placeholder is exactly a token `summary_skeleton` wrote. The skeleton records every token it writes, verbatim, in the summary's `placeholders` list, and `summary_refusals` refuses each recorded token while it is still present anywhere in a displayed row cell. No regular expression over angle brackets decides anything.
- **Replaced versus left in place.** The recorded token set is the oracle. A token is left in place while a displayed cell still contains it, compared after case folding both sides (so `<ID>` is `<id>` left in place) and with no other normalisation: no word boundary, no surrounding character and no position is read. It is replaced once no displayed cell contains it. A value the session wrote is a real value, angle brackets included, unless it contains a recorded token; whether it is the right value is the operator's judgment, as `references/change-summary.md` already says.
- **Collision: the skeleton must write tokens that cannot collide with real values, and it does.** Its tokens stay the reserved forms it already writes: its `{{FILL: …}}` markers and its two default slot texts, `{{STAGING: a confirmed test value}}` and `{{VAULT: the test account or secret location}}`. No shell, XML, SQL or HTTP value contains them. It never writes a `<…>` token. The reason: a membership oracle reads no context, so a token that can occur inside a real value refuses that real value, and the session has no way out but to rewrite a correct request; `…-verify-report-20261202-1853.md`'s partner request `<booking><id>42</id></booking>` is exactly such a value for `<id>`. Collision-free tokens are what let every real value pass in every summary the skeleton produces.
- **Consequence, stated so a verifier can hold the card to it.** In a skeleton-produced summary a `<…>` value the session wrote, such as `/reservation/<invoice id>`, passes unless the record names it: under `G-438-Q1` it is not a skeleton token. The 28 inherited shapes are refused exactly when their token is recorded, and the card plants that record in their tests; `summary_refusals` takes the record as part of its input.

**Deviations from the source, with reasons.**
1. **The placeholder refusal's meaning.** The source refuses "a Required row presenting a `<…>` placeholder as final". By `G-438-Q1` a placeholder is now a recorded skeleton token, in any row cell, Required or Optional; the attempt-3 rule's Optional `where`-only check goes with the pattern.
2. **The OP-05 reading's hand-built summaries** carry no record. This card's decision decides what they are checked against (`## Open at planning`).
3. **`pr-export/SKILL.md` is in `OP-05`'s Area cell and outside this card's Scope.** Its one line already names the trigger, the `summary` command, `summary_refusals` and `--body-file`, and the reading's first key reads exactly that; this card changes none of those, and a byte added to it would be read by `PrExportSkillAndToolTextTests` for nothing.
4. **The two placeholder tests are rewritten, and no planted value is.** Every input of `test_no_required_row_and_final_angle_placeholder_are_refused` and `test_shell_xml_and_sql_angle_values_are_not_placeholders` stays byte for byte; each summary gains the record its case needs, and the expected refusal names the token. That is `G-438-Q1`'s change of criterion, not a narrowing to fit a pattern, and `…-verify-report-20261202-1957.md`'s three round-2 inputs come back as cases of their own.

**Choices the sources left to the planner, taken here and not operator decisions:**
1. **One wave, one agent, `high`, native.** The card repeats IMPL-5, which recorded `partial` three times, so it is `high` by the tier rule, and `X-10` keeps `high` with Claude: the agent runs natively, with no executor choice.
2. **The four wave relations:** there is one card, so no pair exists. Relation 3, derived by running the readers that hold values over the card's files: no `SKILL.md` or mandatory-path file changes, so no context figure moves (`[]` from the one-liner for all three files); `REFERENCE_CITATION_EXEMPTIONS["change-summary.md"]` still names `tools/pr_export.py summary`, which still prints the reference; `CriticalPathToolInclusionPinTests` still finds `references/change-summary.md` in `tools/pr_export.py`; the lifecycle sink census gains no read site; `test_pr_export` stays in `tests/artifact_layout.py`'s `NOT_IN_LANE`.
3. **Scope floor, derived.** `OP-05`'s Area names `pr-export/SKILL.md` (left out, deviation 3), `references/change-summary.md`, `tools/pr_export.py` and `tests/test_pr_export.py`. The tracked `tests/*.py` naming a scoped path are `tests/test_pr_export.py`, `tests/test_skill_behaviour.py`, `tests/test_lightweight_contract.py`, `tests/test_finding_prefix_census.py`, `tests/test_lifecycle_path_census.py` and `tests/artifact_layout.py`; none asserts a byte this card moves, so they are readers named in the Definition of Done, not Scope.
4. **No gate reader.** `GATE_COMMANDS` runs no scoped module as a whole `markdown-*` reader.
5. **Whole-tree readers, named.** The Definition of Done names the reader classes the stand-in ran. New tests compare exact values with `assertEqual`; a text-presence assertion on `references/change-summary.md` declares `PROSE_CONTRACT_SUBJECT`.

Source assumptions carried into the card: `A-03` (production usage reaches a session only through an operator query) and `A-04` (stand-ins are evidence only).

## Open at planning

- **IMPL-1's decision.** The coordinator answers it before wave 1 is prepared, in a decision register, and passes the answer to Agent 1 through `prepare --decisions`. The card is written for answer A. Answer B changes the steps and bullets the card marks `(B: …)`. Answer C cannot be carded by this guide, because the reading it keeps as acceptance would never reach its target: C ends this package for a re-emitted finding or a measurement correction of the reading.
- **The round bound** is 5, the coordinator's; the parent plan's `**Budget decision:**` carries it.
- **No context re-record and no `SKILL.md` change.** If a writer finds a reason to touch `pr-export/SKILL.md` or any mandatory-path file, that is a deviation it reports, not a change it makes.
- **Integrator rows for `tests.test_lightweight_contract`** use the bare command form the reader admits, `python3 -m unittest tests.test_lightweight_contract`.
- **A toolkit defect the card exposes** stops it `blocked`, naming the defect. The card repairs nothing outside its Scope.
- **The P1 targeted gate.** The commit stages `references/change-summary.md`, a non-`.py` path outside `docs/`, so the integration owner's gated commit runs every test module. Writers never commit.
- **The release step.** `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change once, to 16.12.66, after the card is verified (`G-162`, `G-175`). No skill is added, so `./install.sh` links nothing new.
- **Evidence retention.** Run no `evidence_retention.py prune --apply` or `sweep --apply` over `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116` until the closing outcome is committed: its `op05/` folder holds this guide's evidence, the stand-in and the controls the verifier may re-run.

Outside this guide's scope, and named so their absence is not read as completion: the other 60 refs `finding_guard.py open` lists at the planning base; a Jira writer and PR comments (the specification's P1 and P2); the summary's other refusals (class, usage, depth, slots, row kinds), byte-unchanged since the first guide verified them; any consumer repository, which nothing here reads.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-05` | pr-export runs `python3 <resolved-toolkit>/tools/pr_export.py summary`; `_summary_from_repository` → `summary_skeleton` prints the skeleton with its `placeholders` record; the session fills the JSON, keeping the record; `summary --filled` → `render_summary` → `summary_refusals` refuses each recorded token left in place, or writes the body for `gh pr create … --body-file`. IMPL-1, Agent 1 | `OP-05`'s reading; the card's exact-value tests | Orchestrator integration owner |

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| A generated skeleton records the exact tokens it wrote, and its reader refuses those tokens, and only those, while they are still present | IMPL-1 | `tools/pr_export.py` `summary_skeleton`, `summary_refusals` | pr-export; any later generator with a fail-closed reader |

## Cards

### IMPL-1: the placeholder refusal by the skeleton's own token record — `summary_skeleton` records every token it writes in `placeholders`; `summary_refusals` refuses each recorded token left in any row cell, in any case, and nothing else as a placeholder; the angle-bracket pattern is removed; `references/change-summary.md` says so

**Source:** `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-05`
**Severity/Priority:** medium
**Workstream:** A — the placeholder token record
**Wave:** 1
**Reasoning tier:** high
**Decision needed:** The OP-05 reading builds its summaries by hand, so they carry no skeleton record, yet it requires `/reservation?id=<id>` refused in one of them, beside a complete summary that passes. `G-438-Q1` makes a placeholder exactly a token the skeleton wrote; the skeleton writes only collision-free reserved tokens (this card's choice); and the brief requires both the reading kept verbatim and the real values passing. No oracle meets all three literally for a summary without a record. **What is a summary without a `placeholders` record checked against?** **A (recommended):** one closed constant, the skeleton's two default slot texts plus `<id>`, the one token the inherited acceptance reading plants; exact membership after case folding, no pattern. Cost: in a summary the skeleton did not produce, a real value containing `<id>` is refused, such as the XML body `<booking><id>42</id></booking>`; every skeleton-produced summary is checked against its own record only, and all 8 real values pass there. The reading stays verbatim and prints nothing (stand-in, `plan/runs/stand-shapes-unrecorded.out`). Purity cost: for a summary with no record, `<id>` is refused although no skeleton wrote it. **B:** the skeleton writes `<…>` tokens itself, its slot defaults becoming `{{STAGING: <id>}}` and `{{VAULT: <account>}}` and its `select` template `SELECT <columns> FROM <table> WHERE id = <id>`, and a summary without a record is checked against that whole fixed vocabulary. This is pure `G-438-Q1`, the reading stays verbatim, and a session that copies `<id>` out of a template is caught. Cost: every summary with a slot row records `<id>`, so a partner request with an XML `<id>` element is refused in exactly the partner rows that carry slots. **C:** no fallback; a summary without a record is checked only by the existing FILL and slot rules. This is pure `G-438-Q1` with no collision anywhere. Cost: the reading's `/reservation?id=<id>` case passes, so the reading prints `tools/pr_export.py` (measured, `plan/runs/ctl-no-id-fallback.out`) and `OP-05` cannot close on it; this guide cannot card C. Under every answer a `<…>` value the session wrote that no record names passes in a skeleton-produced summary; that is `G-438-Q1`'s own consequence.
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6477 tests in 722.7s across 163 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `ac83fe0d087a945a6fe96ba6f4a0c1573eb563ef` on this host by the 16.12.65 release gate. The release commit `bb56dc18` after it is a gate input, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_pr_export` 9.2 s (36 tests), `tests.test_lightweight_contract` 14.2 s (130 tests), `tests.test_skill_behaviour` 10.4 s (296 tests), `tests.test_artifact_layout` 11.8 s (20 tests), `tests.test_finding_prefix_census` 2.3 s (1 tests), `tests.test_lifecycle_path_census` 1.4 s (8 tests), `tests.test_artifact_roots` 1.3 s (3 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

`summary_refusals` (`tools/pr_export.py`) decides what a placeholder is by a pattern. At the planning base it is attempt 3's `SUMMARY_PLACEHOLDER`: a lowercase, whitespace-bounded `<…>` token, or a URL query value. Three attempts guessed: attempt 1 read only `where`, attempt 2 refused every `<…>` substring, attempt 3 refused only lowercase whitespace-bounded tokens. Each verification found the guess wrong in one direction (`…-verify-report-20261202-1533.md`, `…-1853.md`, `…-1957.md`). At the base, 21 of the 34 inherited placeholder values pass (`plan/shapes.py`, `plan/runs/base-shapes.out`). Mateusz ended the guessing with `G-438-Q1`: a placeholder is exactly a token the skeleton wrote, recorded by the skeleton and refused while present. The criterion, as this card applies it, the collision decision and the consequence are written out in `## Triage notes`. The card's one decision is the oracle for a summary that carries no record.

`summary_skeleton` already writes its own tokens in reserved forms: `{{FILL: …}}` markers in the QA depth fields and in every Required row cell, and, for a non-clickable entry point, `{{STAGING: a confirmed test value}}`, `{{VAULT: the test account or secret location}}` and an empty `select`. The FILL rule (`_fill_marker_paths`) refuses any `{{FILL:` left anywhere in the summary. The skeleton records nothing today, so a session that leaves the default slot texts unchanged passes. `render_summary` renders only what `summary_refusals` admits. The `summary` subcommand prints the skeleton as JSON and then `references/change-summary.md`, and `summary --filled` reads the JSON the session filled, so a `placeholders` list the skeleton writes reaches `--filled` unchanged unless the session edits it (`test_subcommands_build_validate_and_write_a_real_body` fills a `copy.deepcopy` of the printed skeleton).

#### Reading at guide time

`docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-05` — Read how: `python3 -c "import sys;from pathlib import Path;sys.path.insert(0,'.');exec('def C(f,*a):\n try:\n  return f(*a)\n except Exception:\n  return None');P=__import__('tools.pr_export',fromlist=['x']);SR=getattr(P,'summary_refusals',None);RS=getattr(P,'render_summary',None);SK=getattr(P,'summary_skeleton',None);J='## For the Jira task';D=chr(8212);Z=lambda a,w='/export?from={date}',**k:dict(role='accountant',where=w,action=a,expected='the file downloads',**k);S=dict(touches=['invoice (risk high) from IMPL-1'],qa_depth={'class':'C','why':'adds a required parameter','usage':'active','usage_source':'operator query answered 2026-12-01','depth':'full'},required=[Z('export without the parameter')],optional=[Z('export with every parameter')]);O=C(RS,S) if RS else None;GD='### IMPL-1: Refuse an export without its parameter\n\n**Critical business path:** invoice; class: C '+D+' adds a parameter; risk: high; callers: app/export.py:88 (form); narrowing: no\n';DF='--- a/app/export.py\n+++ b/app/export.py\n@@ -1,1 +1,2 @@\n def export(request):\n+    require(request, valuta)\n';X=C(SK,[GD],DF) if SK else None;ok=lambda r:r==[];bad=lambda r:isinstance(r,list) and len(r)>0;K=Path('pr-export/SKILL.md').read_text(encoding='utf-8');[print(p) for p,c in (('pr-export/SKILL.md','summary_refusals' not in K or '--body-file' not in K),('references/change-summary.md',not Path('references/change-summary.md').is_file()),('tools/pr_export.py',not (SR and ok(C(SR,S)) and isinstance(O,str) and O.count(J)==1 and 'Developer prep:' in O and 'export without the parameter' in O.split(J)[1] and 'export with every parameter' not in O.split(J)[1] and bad(C(SR,dict(S,required=[Z('export one reservation','/reservation?id=<id>')]))) and bad(C(SR,dict(S,required=[Z('send a crafted payload',kind='attack')]))) and bad(C(SR,dict(S,qa_depth=dict(S['qa_depth'],depth='smoke')))) and bad(C(SR,dict(S,required=[Z('call the partner endpoint','{{STAGING: a confirmed reservation id}}')]))) and isinstance(X,dict) and 'invoice' in str(X.get('touches')) and 'app/export.py' in X.get('class_inputs',{}) and bad(C(SR,X))))) if c]"` — from the toolkit root. The functions are called on five synthetic summaries and on the skeleton rendered from one synthetic card and one synthetic diff. Proxy: substring tests of `pr-export/SKILL.md`, and a count, an ordinal split and substring tests of the rendered body and skeleton, stand in for "the skill names its reader and passes a body file", "the Jira section carries the Required rows only" and "the skeleton carries the card and the diff"; negative control: a stand-in `pr-export/SKILL.md` passing `--body` → still prints `pr-export/SKILL.md`; a stand-in `render_summary` copying Optional rows into the Jira section, a `summary_refusals` admitting an `attack` row, or a `summary_skeleton` collecting no class inputs → prints `tools/pr_export.py` (E-14); unreached: {`references/change-summary.md`}. Positive control: the probe stand-ins → no output (E-14)

Value at emission: 3 instances: `pr-export/SKILL.md`, `references/change-summary.md`, `tools/pr_export.py`; target: 0

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. Re-run at the planning base `bb56dc18`, it prints nothing (exit 0): attempt 3 already meets it, and it cannot tell that attempt from its predecessors. At `72beb502`, before IMPL-5, it prints the three lines. The card keeps it at nothing, and the reading still measures the card's own change: its `tools/pr_export.py` key holds only while the `/reservation?id=<id>` row without a record is refused, so a stand-in without answer A's `<id>` prints `tools/pr_export.py` (`plan/runs/ctl-no-id-fallback.out`). Its `pr-export/SKILL.md` and `references/change-summary.md` keys are at target and stay there: the card changes no byte of the skill and keeps the reference. Neither is a control. The card's own movement is read by the exact-value tests in its Definition of Done, which the reading cannot see.

#### What to do

1. **Record in `summary_skeleton`.** Return one more key, `placeholders`: every token the skeleton wrote, verbatim, in writing order and without repeats. That means every `{{FILL: …}}` marker in `qa_depth` and in each Required row, and each default slot text. Write the slot texts and the row cells through module constants, so the record and the cells cannot drift apart. The skeleton writes no `<…>` token (`(B: …)` below). `render_summary` renders nothing from `placeholders`.
2. **Oracle in `summary_refusals`.**
   - Delete `SUMMARY_PLACEHOLDER` and every use of it.
   - Read the token set from `summary["placeholders"]` when present. If it is not a list of non-empty strings, refuse it once, by name, and check no token.
   - When absent, read it from one module constant, the decision's answer. Under A that is the two default slot texts and `<id>`.
   - For every Required and Optional row and each of its seven cells (`role`, `where`, `action`, `expected`, `staging`, `vault`, `select`), refuse each token that the cell contains after both are case-folded. Give one refusal per row, cell and token, naming all three.
   - A token starting `{{FILL:` is left to the FILL rule, so a FILL marker yields exactly one refusal.
   - Make `_fill_marker_paths` skip the `placeholders` list: it holds the skeleton's own FILL markers, and reading it makes every skeleton-derived summary refused for ever (stand-in item 4).
   - Change no other refusal: class, usage, depth, Required count, required cells, row kind and the slot `SELECT` rules stay byte-equivalent.
3. **`references/change-summary.md`.**
   - Say what `placeholders` is.
   - Say that the session keeps it as written.
   - Say that a recorded token still present in any row cell, in any letter case, is refused, and that a value the session writes itself is a real value the operator checks, whatever its brackets.
   - Say what a summary without the list is checked against.
   - Replace "unfinished entry points" in the refusal sentence with the recorded-placeholder refusal.
   - Every command it names keeps `<resolved-toolkit>/`.
4. **`tests/test_pr_export.py`.**
   - Replace the two placeholder tests with exact-value tests over the cases below. Keep every planted value of the current tests byte for byte; only the record and the expected refusal change.
   - Extend the skeleton tests with the exact `placeholders` list.
   - Extend the subcommand test so the printed skeleton carries `placeholders`, the filled copy keeps it, `--filled` exits 0 and the body equals `render_summary(filled)`.
   - The cases are exact values. Each **placeholder case** is planted into `filled_summary()` at the row named, with `placeholders` naming its token, and must yield exactly one refusal naming the row, the cell and that token. The 28 shapes of `…-verify-report-20261202-1957.md` (21 listed under its Edge cases and 7 it measured still refused), in the same form, are:
     1. Required[0] `role` `<role>` — `<role>`
     2. Required[0] `role` `<QA tester>` — `<QA tester>`
     3. Required[0] `role` `<Accountant>` — `<Accountant>`
     4. Required[1] `where` `/reservation?id=<id>` — `<id>`
     5. Required[1] `where` `/reservation?id=<ID>` — `<ID>`
     6. Required[1] `where` `/reservation/<id>` — `<id>`
     7. Required[1] `where` `/reservation/<id>/export` — `<id>`
     8. Required[1] `where` `https://staging.example/invoices/<invoice id>` — `<invoice id>`
     9. Required[1] `where` `invoice <reservation id>` — `<reservation id>`
     10. Required[1] `where` `<reservation id>` — `<reservation id>`
     11. Required[1] `action` `GET /export?reservation=<reservation id>` — `<reservation id>`
     12. Required[1] `action` `POST /api/invoices/<id>/send` — `<id>`
     13. Required[1] `action` `open invoice <invoice id>.` — `<invoice id>`
     14. Required[1] `action` `open invoice (<invoice id>)` — `<invoice id>`
     15. Required[1] `action` `curl -d '{"id": "<id>"}' https://staging.example/x` — `<id>`
     16. Required[1] `action` `run for <invoice_id>` — `<invoice_id>`
     17. Required[1] `action` `run for <invoiceId>` — `<invoiceId>`
     18. Required[1] `action` `run for <invoice 2>` — `<invoice 2>`
     19. Required[1] `expected` `status <code>` — `<code>`
     20. Required[1] `expected` `status <code>,` — `<code>`
     21. Required[1] `expected` `Status: <HTTP code>` — `<HTTP code>`
     22. Required[1] `staging` `{{STAGING: <id>}}` — `<id>`
     23. Required[1] `staging` `{{STAGING: <confirmed invoice id>}}` — `<confirmed invoice id>`
     24. Required[1] `vault` `{{VAULT: <account>}}` — `<account>`
     25. Required[1] `vault` `{{VAULT: <QA invoice account>}}` — `<QA invoice account>`
     26. Required[1] `select` `SELECT id FROM invoices WHERE id = <id>` — `<id>`
     27. Required[1] `select` `SELECT id FROM invoices WHERE id=<id>` — `<id>`
     28. Required[1] `select` `SELECT id FROM invoices WHERE number = '<invoice number>'` — `<invoice number>`

     The current test's own inputs stay as cases too:
     29. Required[0] `role` `<qa tester>` — `<qa tester>`
     30. Required[1] `where` `invoice for <reservation id>` — `<reservation id>`
     31. Required[1] `action` `run for <invoice id>` — `<invoice id>`
     32. Required[1] `staging` `{{STAGING: confirmed test invoice id}} <confirmed invoice id>` — `<confirmed invoice id>`
     33. Required[1] `vault` `{{VAULT: qa invoice account}} <qa invoice account>` — `<qa invoice account>`
     34. Required[1] `select` `SELECT id FROM invoices WHERE id = <invoice id>` — `<invoice id>`

     Cases 2, 23 and 25 are the three round-2 inputs attempt 3 rewrote, restored.
   - Each **real value** is planted into Required[1] of `filled_summary()` carrying the `placeholders` list `summary_skeleton` writes for a card, a diff and a record whose path has a clickable entry point, a `(cron)` and a `(partner)` one. Each must yield `[]`:
     1. `action` `php cron/export.php < staging-input.csv > /tmp/export.log`;
     2. `action` `curl -X POST https://staging.example/partner/booking -d '<booking><id>42</id></booking>'`;
     3. `action` `sort < in.csv > out.csv`;
     4. `action` `curl -X POST https://staging.example/partner/booking -H 'Content-Type: application/json' -d '{"id": 42}'` (the JSON body `…-1853.md` names, its exact value chosen here);
     5. `expected` `HTTP 200 with body <status>ok</status>`;
     6. `expected` `the total is < 100 PLN and > 0 PLN`;
     7. `select` `SELECT id FROM invoices WHERE amount < 100 AND total > 0`;
     8. `select` `SELECT id FROM invoices WHERE amount<100 AND total>0`.
   - **Without a record (A):**
     - placeholder cases 4, 5, 6, 7, 12, 15, 22, 26 and 27, the nine carrying `<id>` in any case, are each refused naming `<id>`;
     - the other 25 placeholder cases yield `[]`;
     - real value 2 is refused naming `<id>` (the decision's cost, asserted so it stays visible);
     - the other 7 real values yield `[]`;
     - each default slot text left in its cell is refused naming it.
   - `(B: the skeleton's tokens and the fallback are B's vocabulary instead; real value 2 is asserted refused under the record of a skeleton with a slot row, and passes under the record of one without.)`

Reuse:
- `_fill_marker_paths`, `_summary_rows` and the existing row loop in `summary_refusals`;
- `filled_summary()`, `synthetic_repository()` and `script_environment()` in `tests/test_pr_export.py`;
- the planner's evidence-only `plan/shapes.py` and `plan/standin.patch`.

`grep -n "SUMMARY_PLACEHOLDER" tools/pr_export.py` hits today and must not after the card.

#### Scope
- Files: `tools/pr_export.py`, `tests/test_pr_export.py`, `references/change-summary.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-05`'s reading prints nothing at the round's result commit, where `72beb502` prints its three lines.
- [ ] `grep -n "SUMMARY_PLACEHOLDER" tools/pr_export.py` prints nothing, and `summary_refusals` decides a placeholder only by membership in the token set, after case folding.
- [ ] Each of the 34 placeholder cases yields exactly one refusal naming its row, its cell and its token, under the record naming that token. Cases 2, 23 and 25 are the restored round-2 inputs.
- [ ] Each of the 8 real values yields `[]` under the skeleton's own record.
- [ ] Without a record (A), exactly the nine `<id>` cases and real value 2 are refused, each naming `<id>`; the other 25 cases and 7 values yield `[]`; and each default slot text left in place is refused. `(B: as What to do states.)`
- [ ] Replaced versus left in place: with the record `['<id>']`, a `where` of `/reservation?id=42` yields `[]`, and `/reservation?id=<ID>` yields one refusal naming `<id>`. A token present twice in one cell yields one refusal, and two recorded tokens in one cell yield two.
- [ ] A recorded token in an Optional row's cell is refused the same way, and a `placeholders` value that is not a list of non-empty strings yields one refusal naming the record.
- [ ] `summary_skeleton` on the subcommand test's planted card, diff and `(cron)` record returns a `placeholders` list equal, as an exact list, to the `{{FILL: …}}` markers and slot texts it wrote, in order and without repeats; it writes no `<…>` token (A).
- [ ] A completely filled summary that keeps the skeleton's record yields `[]`: the FILL rule does not read `placeholders`. As a real subprocess, `summary --filled` exits 2 on the printed skeleton unfilled, and exits 0 on it filled with the record kept, writing a body equal to `render_summary`'s output, in which no `placeholders` text appears.
- [ ] Every other refusal of `summary_refusals` keeps its current test and message, and its test still passes: class, usage, depth, Required count, required cells, row kind, and the slot `SELECT` rule with its `FOR UPDATE` case.
- [ ] `references/change-summary.md` states the record, the left-in-place rule with case folding, that a session-written value is a real value the operator checks, and the check for a summary without the record. No `SKILL.md` contains `references/change-summary.md`.
- [ ] The readers of the card's files pass at the round's result commit:
  - `tests.test_pr_export`, whole;
  - `tests.test_skill_behaviour.CriticalPathToolInclusionPinTests`;
  - `tests.test_finding_prefix_census`;
  - `tests.test_lifecycle_path_census.LifecycleSinkCensusTests`;
  - `tests.test_artifact_roots.ArtifactRootWriterContractTests`;
  - `tests.test_artifact_layout`, with `tests.artifact_layout.unplaced_modules(Path('.'))` returning `[]`.
- [ ] The corpus sweeps whose live carriers hold the card's files pass: `tests.test_lightweight_contract`'s `LightweightContractTests`, `DocumentedReportTemplateTests`, `RepeatableArtifactTests`, `ObservableProhibitionContractTests`, `HandoffTemplateContractTests`, `LifecycleFixtureRoleTests` and `ProseAssertionSubjectTests`.
- [ ] The new tests compare exact values with `assertEqual`; a text-presence assertion on `references/change-summary.md` declares `PROSE_CONTRACT_SUBJECT`.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] The `CLAUDE.md` context one-liner still prints `[]` for `tools/pr_export.py` and `references/change-summary.md`, and `pr-export/SKILL.md` is byte-unchanged from the planning base.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A summary carrying a record is checked against its record only: real value 2 passes in it even though it contains `<id>`.
- A recorded token whose letters changed case is still the token: `/reservation?id=<ID>` is refused under the record `['<id>']`.
- A recorded `{{FILL: …}}` marker left in a cell yields exactly the existing FILL refusal, not a second one.
- A session that deletes the `placeholders` list falls back to the closed constant. This is not testable as a refusal, and why: a summary whose record was trimmed cannot be told from one the skeleton wrote with fewer tokens. The FILL rule still refuses every `{{FILL:` regardless, and the reference tells the session to keep the list.
- `cat <input> to the log`, refused at both attempt-3 commits, now passes in every summary whose record does not name `<input>`: under `G-438-Q1` it is a session value.
- The skeleton over a guide whose cards all say `none` and a diff with one changed file still records the FILL markers of its one fallback row.

#### Test scenarios
- **Unit:** each of the 34 placeholder cases under its record → `[f"{section}[{row}].{cell} … {token!r}"]`, exactly one entry naming row, cell and token; removing the case folding reddens `/reservation?id=<ID>` under the record `['<id>']` and case 5 without a record; restoring attempt 2's catch-all `<[^>]+>` reddens real values 1, 2, 3, 5, 6, 7 and 8.
- **Unit:** the 8 real values under the skeleton's own record → `[]`; without a record, real value 2 → one `<id>` refusal and the rest `[]`.
- **Unit:** `summary_skeleton`'s `placeholders` equals its written FILL markers and slot texts exactly; dropping the record exclusion from the FILL rule turns a completely filled summary's `[]` into a FILL refusal on `summary.placeholders[0]`.
- **Integration:** `python3 tools/pr_export.py summary …`, then `summary --filled` on the unfilled skeleton (exit 2) and on the filled copy that keeps the record (exit 0, body equal to `render_summary`), run as subprocesses without the repository root on `PYTHONPATH`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1's one agent runs natively on Claude at `high`, because the card repeats a card that recorded `partial` and `X-10` keeps `high` with Claude; `prepare` passes no executor choice. IMPL-1's decision is answered before wave 1 is prepared. One card in one agent leaves no ordered wave pair and no shared agent, so no relation line is owed.

### Guide execution wave 1 (sequential)
- **Agent 1 — Workstream A: the placeholder token record** — IMPL-1 — files: `tools/pr_export.py`, `tests/test_pr_export.py`, `references/change-summary.md` — complexity: M — reasoning: high

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | M | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands are the card's own reading plus the tests that read its files, run by module, class or method name and never as the whole suite:
- `OP-05`'s cell, in its own invocation;
- `tests.test_pr_export`, whole;
- `plan/shapes.py` and `plan/shapes.py --record` from `…/op05/plan/`, read-only, as a cross-check of the new tests (the tests are the deliverable, not the script);
- the reader classes and corpus sweep classes of the Definition of Done, by class name;
- the `CLAUDE.md` context one-liner over `tools/pr_export.py` and `references/change-summary.md`;
- `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy`.

Not in a worker: the whole suite; `tests.test_skill_behaviour`, `tests.test_lightweight_contract` and `tests.test_runtime_execution_contract`, each whole; `python3 tools/context_budget_rerecord.py apply` in any form; `./install.sh`, any other repository, a real `claude` or `codex`, and any push or remote call. The whole-tree gate runs them.

Run every reading from the repository root under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset, as `scripts/env.sh` sets them.

Runs and integration:
- **Records root.** Every `prepare` and `close-round` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex`. Run `tools/claude_models.py refresh` before `prepare`, `report-kit` and `launch-verify`.
- **Before wave 1.** The coordinator records IMPL-1's decision and passes it through `prepare --decisions`.
- **Wave 1.** The run `c30-op05-w1` is prepared with `--cards IMPL-1` and closed by `close-round 1 c30-op05-w1 --final`, under the integration owner `close-round` records.
- **Whole-tree gate.** The final close's `full-gate` is the round's integrated whole-tree run, once, at the round's final integration commit, the layout-differential lane included, under the host gate lock on a quiet host, with `/usr/local/opt/node@22/bin` first on `PATH`.
- **Final reading.** `close-round --final` runs `OP-05`'s command in its clean clone.
- **Report kit.** Run `round_close.py report-kit` at the round's final integration commit, with `--output-dir /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/report-kit-op05` and the run directory `records.noindex/c30-op05-w1`.
- **Before the verifier.** With no wave, gate or protected owner in flight, the protected verifier launches with explicit model and effort after `protected_runtime_record.py --preflight` reads `ready`. It re-runs the negative controls in its own scratch clone, and may re-run the planner's `plan/` readings, read-only. Its `IV-` rows carry `Class:` and the `First found by:` clause.
- **Release step.** Under `G-162` and `G-175` the coordinator releases 16.12.66 once, after the card is verified.
- **Closing outcome,** at the closing verification-chain head: the owner of `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md` re-runs `OP-05`'s reading with its controls; business-verify then reads the Goal doc's BC-1 to BC-5.

## Handoff
- Source: `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md`
- Scope: `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-05`
- State: `planned`
- Evidence: `uncommitted`; planned at `bb56dc1803728e212b93eb64a1a15134a89cb1ab`, where every planning reading ran. Its staged gate and plan admission ran in a shared clone of it
- Next: `/start-impl docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md`
