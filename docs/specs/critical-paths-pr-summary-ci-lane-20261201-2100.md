# Specification — critical business paths, a running-app lane in CI, and a what-to-check summary on every foreign-repository PR and Jira task

**Toolkit version:** 16.12.60
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, read at `89ea8e6f170595ef8441c33a7b7bafb84af4a5c3` (16.12.60)
**Input:**
- **G-423.** Mateusz's decisions under G-423 in `docs/audits/operator-decisions-20261201-1920-ldr-cycle-and-consumer-queue.md`, quoted verbatim: "wlasnie super by przy każdym PR lub zadaniu na jirze było to krótkie streszczenie na co zerknąć i której części systemu to dotyka jak wlasnie skille robia zmiany w "obcym" repo" and "ok tylko niech to nie bedzie lokalny smoke lane tylko zeby dodac do projektu w ci". The register row approves one toolkit cycle over learn-project, impl-guide, impl-verify, outcome-review and pr-export.
- **How it arrived.** Through the coordinator's brief `…/c30-next-20261116/g423/author-brief.md`, which runs in continuous mode, with two consumer files as data: `…/intake/travelio-running-app-lane-20261201.md` and `…/intake/travelio-qa-depth-rule-20261201-r2.md`. Every further open question takes the author's recommended default, recorded as a coordinator default under register **G-428** for Mateusz's review.
- **Mid-run constraint.** The coordinator relayed Mateusz's constraint to keep the PR and QA skills decoupled, so one invocation does not read too much at once. It came with four rules:
  1. on-demand references;
  2. at most a field name or a one-line pointer in the delivery skills, with each family's bytes re-measured;
  3. pr-export as the summary's owner;
  4. the delivery family's load named as a measured cost, with a decoupling proposed but not implemented.
- **Mid-run correction.** The coordinator relayed Mateusz's correction to that constraint: when the delivery family was slimmed before, agents did not open the files the main `SKILL.md` pointed to under its cases, and delivery broke. So "on demand" must never depend on the agent choosing to read a file. Its four rules:
  1. code-owned inclusion by the brief and packet builders;
  2. fail closed on the produced artifact;
  3. generation over procedure;
  4. only a one-line trigger plus the enforcing reader's name in `SKILL.md`.

  `## Context and enforcement` applies them.
- **Mid-run decision.** The coordinator then relayed Mateusz's decision, verbatim: "no spoko, na razie po prostu nie odchidzaj tego delivery bo to strach ze zepsujemy". For now the delivery family is not slimmed, for fear of breaking it. So:
  - the delivery load is recorded as a measured cost only, with no recommendation to act now (G-428-Q13 answered: not now);
  - G-423 moves nothing off a delivery skill's mandatory path;
  - `impl-guide`'s 47 B headroom is met without moving any existing paragraph: first a byte-neutral wording of the field line, then a shorter pointer, and only then a recorded growth against the 48,000 B target, still under the 50,000 B cap;
  - the enforcement rule stays: code-owned inclusion by builders, fail-closed readers on outputs.

**Status:** draft — not a lifecycle artifact; promotion writes the source report `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md`

## What was measured

Every reading ran at `89ea8e6f` in disposable clones under `…/c30-next-20261116/g423/`: `head` for the baseline, `probe` for stand-ins and controls. Scripts and outputs are in `…/g423/readings/`. No consumer repository was read, no full suite ran, and no session was started.

- **The consumer's gap** (data, `travelio-running-app-lane-20261201.md`). Verification never ran the real application, and critical-path regressions reached production after four security cycles of about 116 PRs in a PHP 5.6 ERP:
  - LR-909 (PR #2814) returned 400 on every accounting export, because the browser form has not sent `valuta` since 2018 and no case sent the request without it;
  - a voucher test defined its own `error()` stub and hid a fatal on the real anonymous route;
  - two cards narrowed legitimate behaviour (IMPL-137, IMPL-147) and were settled by editing the earlier test that called the old behaviour legitimate.

  The consumer's local lane (PR #2939: 25 cases, 57 steps, base against branch) then caught three defects the unit tests missed. It also swept 69 open PRs, with 0 regressions and 3 intended differences. The project had no CI, and its token lacked pipeline and runner scopes, so switching CI on is an owner act.
- **The team's QA depth rule** (data, `travelio-qa-depth-rule-20261201-r2.md`):
  - change class A, B or C per changed entry point;
  - usage dormant or active, from an operator-run query, with unknown counting as active;
  - a depth table;
  - a `QA depth` block with Required and Optional tables, of which the Jira task takes the Required rows only;
  - no attack or injection row in a staging or production checklist;
  - rule 4b for entry points a tester cannot click.
- **What the toolkit has today:**
  - `learn-project/SKILL.md` reads CI files and test types and records no business path, running application or lane. The `CLAUDE.md` template's `### Critical Paths` means code coupling, and the repository inventory is one-time.
  - The `impl-guide/SKILL.md` card template has no path, caller, risk or narrowing field; `**Decision needed:**` already fires the decision-needed card gate.
  - `impl-verify/SKILL.md` has no running-app state, and its verdict list starts with `✅ **Implementation complete**`.
  - `outcome-review/SKILL.md` classes `achieved` whatever the reading ran against.
  - `pr-export/SKILL.md` prints `gh pr create --base <base> --head <branch>` with no body. Nothing writes a PR description, and `git grep -i -e jira -e atlassian -- ':!docs'` finds 0 files.
- **The builders that already put code-owned text in front of an agent:**
  - `tools/wave_driver.py prepare` → `render_brief` renders each writer's brief and adds `## Operator decisions and approved criteria` for that agent's own cards only.
  - `tools/context_packet.py build_packet` is the planner's packet.
  - `tools/context_packet.py protected_payload` assembles every protected verifier and outcome prompt that `tools/wave_driver.py launch-verify` and `launch-outcome` request. For `/impl-verify` it already inserts a code-derived `Source reports` line.
- **Size** (`skill-budget.out`, `family-load-head.out`). `impl-guide/SKILL.md` is 47,953 B, 47 B under the 48,000 B target. The delivery family's maximum is `impl-verify` at 240,711 B per invocation over 12 files, against a 266,000 B ceiling.
- **Seven readings** (`op01.cmd` … `op07.cmd`, `head-readings.out`). At `89ea8e6f` they print 3, 2, 2, 2, 3, 2 and 5 lines, the files that still lack each mechanism.
  - **Stand-ins:** with the probe's stand-ins all seven print nothing (`standin-readings.out`). The stand-ins are readers and generators in `tools/critical_paths.py` and `tools/pr_export.py`, the builder calls wired into `render_brief`, `build_packet` and `protected_payload`, two stub references, and the one-line `SKILL.md` lines.
  - **Controls:** eighteen negative controls each make a stand-in wrong in one way, and each makes its reading print its file again (`controls.out`).

## Context and enforcement

**The lesson.** When the delivery family was slimmed before, agents did not open the files the main `SKILL.md` pointed to under its cases, and delivery broke. So nothing here depends on an agent choosing to read a file:
- every piece reaches the agent through a code-owned builder when its trigger holds;
- a reader refuses the produced artifact when the trigger holds and the piece's section or field is missing or malformed, so a skipped read becomes a refusal, never silent drift;
- where a tool can render the skeleton, it does, and the agent fills values instead of following prose;
- a `SKILL.md` carries one line: the trigger and the name of the reader that enforces it.

No `SKILL.md` cites `references/critical-paths.md` or `references/change-summary.md`. Those two files are the single source the builders copy their blocks from, and a maintainer's reference.

**The block function.** One function, `tools/critical_paths.py` `context_block(role, guide, record=None)`, returns a role's block — `planner`, `writer`, `verifier` or `outcome` — copied from that role's section of `references/critical-paths.md`, or nothing when the trigger does not hold. Each builder calls it, so the blocks have one source and one trigger rule. The planner's trigger reads the record; the other three read the guide's cards.

| Piece | Trigger | Builder: what puts it in front of the agent | Produced artifact | Reader that fails closed | `SKILL.md` line |
|---|---|---|---|---|---|
| Critical-path record | `/learn-project` on a repository that runs an application, or its `--critical-paths` mode | `tools/critical_paths.py skeleton` (`record_skeleton`) renders the three fields, the CI files it detects and an empty paths table, all marked `{{FILL: …}}` | `docs/plumbrule/critical-paths.md` | `record_errors`, through `tools/critical_paths.py check --record`; it refuses every `{{FILL:` marker | learn-project: the trigger and `record_errors` |
| Card field and lane card | the target's record is absent or declares a running application | `tools/context_packet.py build` (`build_packet`), the planner's packet: the `planner` block (field grammar, risk rule, narrowing rule, lane rule) and the record | the guide's `**Critical business path:**` lines and any `**Running-app lane:**` line | `card_errors`, in the staged guide test of `tests/test_falsifiable_card_contract.py`, with the target's record | impl-guide: the 44 B template line ``**Critical business path:** {`card_errors`}`` |
| Writer duties | a card of the agent's own set carries a non-`none` field | `tools/wave_driver.py prepare` (`render_brief`): the `writer` block beside that agent's cards, as it renders operator decisions today | the DoD's running-app bullet or `**Not E2E-verified:**`; no narrowing settled by editing the old test | `card_errors` holds the card; the verifier's `verification_errors` and its IVs hold the work | start-impl: none |
| Unit-only verification state | a guide card carries a non-`none` field | `tools/wave_driver.py launch-verify`, whose prompt `tools/context_packet.py protected-payload` (`protected_payload`) assembles: the `verifier` block and the cards' field lines, as it adds `Source reports` today | `## Critical path exercise` and the distinct verdict | `verification_errors`, in `round_close.py preflight --role verification` and the staged verification test | impl-verify: the trigger and `verification_errors` |
| Running-app versus stub split | a measured finding's covering card names a non-`none` path | `tools/wave_driver.py launch-outcome`, through the same `protected_payload`: the `outcome` block | `## Running-app coverage`; `not read` for stub-only evidence | `outcome_errors`, in outcome preflight and the staged outcome test | outcome-review: the trigger and `outcome_errors` |
| PR and Jira summary | the target is a foreign repository and the output is a PR description or a Jira task | `tools/pr_export.py summary` (`summary_skeleton`) renders the skeleton from the cards' fields and the diff: touched paths and callers, the class A/B/C inputs per changed entry point (its changed lines and the declared column types where a schema file names them), Required rows, and `{{STAGING: …}}`/`{{VAULT: …}}` slots with an empty read-only `SELECT` for each non-clickable entry point. `render_summary` then renders the body and the Jira section from the filled values | the PR body passed with `--body-file`, and `## For the Jira task` | `summary_refusals`, which refuses every `{{FILL:` marker left and every malformed row before `gh pr create` is printed | pr-export: the trigger and `summary_refusals` |
| Off the mandatory path | always | none | none | a whole-tree pin test in `tests/test_skill_behaviour.py`: no `SKILL.md` cites either reference, neither is in any `invocation_files`, and `render_brief`, `build_packet` and `protected_payload` call `context_block` | none |

**What a skipped read now costs.** It stops at a refusal:
- a planner who never opens the packet still writes a guide that the staged guide test refuses;
- a verifier who ignores the block writes a report that preflight refuses;
- a pr-export session that skips the skeleton cannot get past `summary_refusals`;
- a learn-project run that skips the skeleton leaves a record that `check` refuses.

## Invocation load, before and after

Measured with the toolkit's own classifier (`family_load.py`, `family-load-head.out`, `family-load-probe.out`) and the `CLAUDE.md` one-liner (`one-liner-before-after.out`). "After" is the probe, which adds one sample trigger-and-reader line per skill (44–185 B) and moves nothing. The implementation re-measures its own lines.

| Skill | `SKILL.md` before → after | Mandatory invocation before → after | Family | One-liner before → after |
|---|---|---|---|---|
| `pr-export` | 2,958 → 3,143 B | 12,726 → 12,911 B (4 files) | none | `[]` → `[]` |
| `learn-project` | 21,906 → 22,078 B | 67,906 → 68,078 B (9 files) | none | `[]` → `[]` |
| `impl-guide` | 47,953 → 47,997 B: the 44 B field line ``**Critical business path:** {`card_errors`}`` fits the 47 B headroom, 3 B under the 48,000 B target (`skill-budget-probe.out`, exit 0); no existing text moves | 218,981 → 219,025 B (10 files) | delivery | `(47019, 'delivery')` → `(46975, 'delivery')` |
| `impl-verify` | 47,205 → 47,352 B | 240,711 → 240,858 B (12 files) | delivery | `(25289, 'delivery')` → `(25142, 'delivery')` |
| `outcome-review` | 41,157 → 41,297 B | 180,183 → 180,323 B (6 files) | delivery | `(85817, 'delivery')` → `(85677, 'delivery')` |
| `start-impl` | 47,549 → 47,549 B (no change) | 239,880 → 239,880 B (13 files) | delivery | `(26120, 'delivery')` → `(26120, 'delivery')` |
| `review-cycle` | 47,764 → 47,764 B (no change) | 226,529 → 226,529 B (10 files) | delivery | `(39471, 'delivery')` → `(39471, 'delivery')` |
| `references/critical-paths.md`, `references/change-summary.md` | new | on no mandatory path, cited by no `SKILL.md` | none | absent → `[]` |

- **Delivery family maximum:** 240,711 → 240,858 B, +147 B for `impl-verify`'s line, against a 266,000 B ceiling. Headroom goes from 25,289 to 25,142 B.
- **Other families:** the review, experience and memory families do not move.
- **Briefs and payloads:** the builders' blocks add bytes only to a brief or payload whose trigger holds, never to a mandatory path. Each is one role's section of the reference, not the whole file.
- **Context re-record:** a change to a mandatory-path file moves recorded context figures, so the implementation re-records them through the existing two-pass route.

## Delivery family load (measured cost only)

**Mateusz's decision, relayed by the coordinator:** "no spoko, na razie po prostu nie odchidzaj tego delivery bo to strach ze zepsujemy". For now, the delivery family is not slimmed, for fear of breaking it, so G-428-Q13 is answered: not now. This section records the load as a measured cost only. It recommends nothing to act on now, and G-423 moves nothing off any delivery skill's mandatory path.

Every delivery invocation reads its whole mandatory path before its first step (`family-load-head.out`, `delivery-files-head.out`).

- **The load.**
  - `impl-verify` reads 240,711 B over 12 files and is the family's maximum, against a 266,000 B ceiling with 25,289 B of headroom.
  - `start-impl` reads 239,880 B over 13 files.
  - `review-cycle` reads 226,529 B over 10 files.
  - `impl-guide` reads 218,981 B over 10 files.
  - `outcome-review` reads 180,183 B over 6 files.
- **Where it sits.** Two shared references carry most of it:
  - `references/runtime-execution.md`, 86,583 B, mandatory for `impl-guide`, `start-impl`, `impl-verify` and `outcome-review`, and 36% of `impl-verify`'s load;
  - `references/review-lifecycle.md`, 45,924 B, mandatory for 9 of the 10 delivery skills.

  Some single-skill references are read on every run:
  - `review-cycle`: the phase machine (56,622 B), guardian mode (37,518 B) and the Goal loop (25,724 B);
  - `impl-verify`: measurement corrections (20,025 B), the memory schema (11,673 B) and quality feedback (11,067 B);
  - `start-impl`: the worker execution protocol (28,945 B).
- **What G-423 adds.** One line each to `impl-guide`, `impl-verify` and `outcome-review`: 44, 147 and 140 B in the probe, so the family maximum is +147 B. The two new references sit on no mandatory path.
- **If it is ever revisited,** the lesson of `## Context and enforcement` is its precondition, not a recommendation now. When the delivery family was slimmed before, agents did not open the files a `SKILL.md` pointed to under its cases, and delivery broke. So only text that a code-owned builder includes when its trigger holds, and whose output a reader refuses when missing, could ever leave a mandatory path. A conditional citation alone never can; `test_the_relocated_contract_is_off_every_mandatory_path` records that silent re-conditioning is not a route.

## Asked for

1. **A short summary on every PR and every Jira task a skill produces for a change in a foreign repository**: which part of the system it touches and what to check by hand (G-423, first quote; the binding minimum). It carries the team's QA depth rule and rule 4b, and the Jira task gets the Required rows only.
   - *Acceptance:* the summary reading prints nothing (3 lines at HEAD).
     - The skeleton is rendered from the cards and the diff.
     - The renderer refuses a Required placeholder presented as final, an attack row, a depth that does not follow class and usage, a staging slot without its read-only `SELECT`, and an unfilled skeleton.
     - The Jira section carries the Required rows and not the Optional ones.
2. **A running-app smoke lane a cycle adds ends as a CI job in that project**, on the base branch and every PR branch, not as a local-only script. A project without CI makes the switch-on an owner gate the toolkit surfaces, never a silent local fallback (G-423, second quote).
   - *Acceptance:* the lane reading prints nothing (2 lines at HEAD).
3. **The approved scope of G-423**: one cycle over learn-project, impl-guide, impl-verify, outcome-review and pr-export. It covers:
   - **a record** of the repository's critical business paths and entry points, its running application, its lane and its CI;
   - **a per-card critical-business-path field**, with risk from traced callers and a narrowing flag;
   - **unit-only verification** shown as a state of its own;
   - **outcome review** that splits running-app readings from stub readings.
   - *Acceptance:* the record, card, verification and outcome readings print nothing (3, 2, 2 and 2 lines at HEAD).
4. **Stack-neutral** (brief design). PHP, Docker and Bitbucket are the worked example, not the rule; a repository with no running application declares `none` with a reason instead of inventing a lane.
5. **The lifecycle contract holds** (brief design): plain Markdown fields with code-owned readers, and no registry or state store. On-demand text is preferred over `SKILL.md` growth, within the 48,000 B target and 50,000 B cap.
6. **Stubs are not product evidence** (brief design). The verifier reports "verified at unit level only, critical path not exercised" as a visible state of its own and never as clean. Outcome review never calls a user-facing effect achieved on stubs only.
7. **A behaviour-narrowing card is a product decision** (brief design), never settled by editing the old test.
8. **The session never reads production or staging** (brief design). Usage evidence and staging values come as operator queries and slots.
9. **Name how the summary reaches a Jira task** (brief design). The toolkit has no Jira writer.
10. **Keep the PR and QA procedures decoupled, so one invocation does not read too much at once** (Mateusz, relayed, first message).
    - *Acceptance:* the inclusion reading prints nothing (5 lines at HEAD). That needs four things:
      - no `SKILL.md` cites either reference;
      - neither reference is on a mandatory path;
      - the three builders call `context_block`;
      - each role block appears exactly when its trigger holds.
11. **Name the delivery family's per-invocation load as a measured cost** (first message). Mateusz decided not to act now (G-428-Q13: not now), so nothing is proposed for action.
    - *Acceptance:* the measured-cost section above, carrying his decision; no finding.
12. **Context and enforcement** (Mateusz, relayed, the correction): code-owned inclusion by named builders, failing closed on the produced artifact, generation over procedure, and only a one-line trigger plus the reader's name in `SKILL.md`.
    - *Acceptance:* `## Context and enforcement` above, and the seven readings.
13. **G-423 moves nothing off a delivery skill's mandatory path** (Mateusz, relayed, the decision). `impl-guide`'s 47 B headroom is met by the wording of its field line, never by moving an existing paragraph. The fallbacks, in order, are a shorter pointer and then a recorded growth against the 48,000 B target, under the 50,000 B cap.
    - *Acceptance:* the probe's 44 B line leaves `impl-guide/SKILL.md` at 47,997 B (`skill-budget-probe.out`, exit 0); the invocation table above shows no file leaving a mandatory path.

## Proposed (not asked for)

1. **P1 — a Jira writer through a host connector.** When the operator names the task, the summary's `## For the Jira task` is posted into its "Scope of tests" field through a connector the host offers; this run's host lists Atlassian Jira create and edit operations.
   - *Why:* it removes the paste step on every task.
   - *Cost:* a dependency on a host connector the toolkit has never had, host-specific tool names, and a write to an external system per PR that the operator must authorise each time.
   - **accept / drop / defer** — unanswered; not promoted.
2. **P2 — the CI job posts its lane summary as the PR's first comment.**
   - *Why:* the result follows every push, as the consumer's pipeline already does.
   - *Cost:* a PR-write token per project, which is one more owner act at switch-on; without it the job only prints.
   - **accept / drop / defer** — unanswered; not promoted.
3. **P3 — a `tests-review` lens for test-local stand-ins of production functions across the whole suite.** The voucher `error()` stub is the example.
   - *Why:* it finds the class outside the cards a cycle touches.
   - *Cost:* a new `tests-review` subject, partly overlapping the per-card check the verifier gains here.
   - **accept / drop / defer** — unanswered; not promoted.

## Open questions (each answered by a G-428 coordinator default)

- **The record.**
  - **Where:** a toolkit-owned `docs/plumbrule/critical-paths.md`, beside `docs/plumbrule/repo-conventions.md`.
  - **How it is made:** `tools/critical_paths.py skeleton` renders it to fill, with the CI files it detects. learn-project fills it, and `record_errors` refuses every unfilled marker. A `--critical-paths` mode runs only this phase.
  - **Fields:** `**Running application:**`, `**Running-app lane:**` and `**CI:**`, plus a `## Critical business paths` table `Path`, `Entry points`, `Callers`, `Flow` when an application runs.
  - **CLAUDE.md:** one known-issue line when an application runs without a lane in CI.
  - **This repository** declares `none`.
- **The card field.**
  - **Shape:** one line, `**Critical business path:** {paths}; class: {A, B or C} — {why}; risk: {high, medium or low}; callers: {found, then unknown}; narrowing: {yes — {what}, or no}`, or `none — {reason}`.
  - **When it is owed:** unless the target's record declares no running application; with no record it is owed.
  - **Risk** follows class and flow.
  - **A narrowing** is class C, risk high, and carries `**Decision needed:**`.
  - **How it reaches the planner:** the planner's packet carries the rule.
- **Running-app proof per card.** A DoD bullet `exercised in the running app: {lane case or named manual check}`, or `**Not E2E-verified:** {why}`. The writer's brief carries the duty, and the verification, the outcome and the PR carry it forward.
- **Readers and generators.** A new `tools/critical_paths.py` holds them:
  - readers: `record_errors`, `card_errors`, `verification_errors` and `outcome_errors`;
  - generators: `record_skeleton` and `context_block`;
  - a `check` CLI and a `skeleton` CLI.

  `tools/pr_export.py` gains `summary_skeleton`, `summary_refusals` and `render_summary`. The readers are pure text readers. Staged tests in `tests/test_falsifiable_card_contract.py` run them for guides, verifications and outcome reports, so the dispatcher does not change. They are prospective.
- **Unit-only state.**
  - **The table:** `## Critical path exercise`, with the states `running app` and `unit level only — critical path not exercised`.
  - **The verdict:** a distinct one.
  - **No new outcome word.**
  - **IVs:** a missed caller, an under-rated class or risk, a stub of a production function, and a narrowing settled by editing the old test.
  - **Delivery:** the verifier's payload carries the block.
- **Outcome review.** `## Running-app coverage`. A finding is `achieved` on a path only with a `running app` row, and is otherwise `not read`. The outcome payload carries the block.
- **The summary.** Generation over procedure:
  - `summary_skeleton` renders the skeleton from the cards and the diff;
  - the session fills the values;
  - `summary_refusals` refuses what is unfilled or malformed;
  - `render_summary` renders `## What this touches`, `## QA depth`, `### Required`, `### Optional` and `## For the Jira task`.

  pr-export owns it and passes `--body-file`. The toolkit writes no Jira issue.
- **The lane.**
  - **The deliverable:** a CI job in the project's own CI system, on the base branch and every PR branch.
  - **The card:** the lane card carries ``**Running-app lane:** `{CI file}` job `{job}` ``, that file in its Scope, and the bullet `the lane runs in CI on the base branch and on every PR branch`.
  - **No CI:** without CI, or without a record, it carries `**Decision needed:**`, and a local run never verifies it.
  - **When the planner adds it:** a first-wave lane card, when an application runs without a lane in CI and the guide has a high-risk card.
  - **Local sweeps** run under `tools/host_gate_lock.py run --`.
- **Placement and size.**
  - **The references:** the rules live in `references/critical-paths.md` (one section per role) and `references/change-summary.md`, and no `SKILL.md` cites either.
  - **The builders** include the role blocks.
  - **SKILL.md lines:** each is one line naming its trigger and its reader.
  - **impl-guide's headroom:** the field line is ``**Critical business path:** {`card_errors`}``. At 44 B it fits the 47 B headroom and leaves `impl-guide/SKILL.md` at 47,997 B, with no existing text moved. The fallbacks, in Mateusz's order, are a shorter pointer and then a recorded growth against the 48,000 B target, still under the 50,000 B cap.
  - **No change** to `start-impl/SKILL.md`, `review-cycle/SKILL.md`, `references/review-lifecycle.md`, `references/finding_guard.py` or the dispatcher. Nothing moves off any delivery skill's mandatory path.
- **The pin.** A whole-tree test in `tests/test_skill_behaviour.py`, shaped like `test_the_relocated_contract_is_off_every_mandatory_path`, asserts that:
  - both references exist;
  - no `SKILL.md` cites them, and neither is in any `invocation_files`;
  - `render_brief`, `build_packet` and `protected_payload` call `context_block`.
- **The delivery family's load.** Answered by Mateusz (G-428-Q13): not now. It is recorded as a measured cost only, with no recommendation to act, and it mints no finding.
- **Severity.** The unit-only verification state is `critical`: on the relayed evidence, a verifier signing stub-only evidence let production regressions through on money and document flows. The other six are `medium`, floor `medium`.
- **Class clause on OP rows.** Every row carries `Class:` and a `First found by:` clause, although the readers check only `CR-`, `LCR-` and `IV-` rows.
  - Six rows say `consumer — travelio`.
  - The inclusion finding says `review`, because it was Mateusz's constraint and correction on this package, relayed by the coordinator.

## Out of scope

- Pull requests the guardian opens against the toolkit's own repository (`references/guardian-mode.md` §10): that repository is not foreign.
- `kickstart`, because a new project has no running application yet.
- Any byte change to `review-cycle/SKILL.md` or `start-impl/SKILL.md`. The writer's brief carries the lane case.
- Writing to Jira (P1), posting PR comments (P2), and a suite-wide stand-in lens (P3).
- Reading any consumer repository, or re-running or repairing the consumer's lane.
- Treating PHP-specific traps (`(int)"1e3"` on PHP 5.6, `''` to `0` on a VARCHAR column) as rules rather than examples.
- Any new lifecycle outcome or class word, and any edit to a committed report.
- Any decoupling or slimming of the delivery skills: Mateusz decided not now (G-428-Q13).
