# Goal — critical business paths: every repository records its business paths and running application, every card names the path it reaches, verification and outcome say whether the running application ran, every foreign-repository PR and Jira task carries a code-rendered what-to-check summary, a running-app lane ends in CI, and every rule reaches its agent through code (OP-01 to OP-07)

**Toolkit version:** 16.12.60
**Generated:** 2026-12-01 21:36:00
**Goal doc:** `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261201-2136-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261201-2136.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261201-2136.md`
**Severity floor:** medium
**Start profile:** default
**Round bound:** 20
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md`

## Goal

When a skill changes a foreign repository, the people downstream know which part of the system the change touches and what to check by hand, and the toolkit stops calling stub-only evidence complete. This cycle itself ends at `cycle_complete: true`:
- **The record (`OP-01`).** `/learn-project` and its `--critical-paths` mode produce `docs/plumbrule/critical-paths.md` from `tools/critical_paths.py skeleton`, and `record_errors` refuses it until complete. This repository's own record declares no running application.
- **The card line (`OP-02`).** Every card of a new guide names its critical business path, class, risk, callers and narrowing, or `none — {reason}`, unless the target's record declares no running application. A narrowing is class C, high risk, and a product decision. `card_errors` refuses a guide that breaks it, with the target's record, at the staged gate.
- **Verification (`OP-03`).** A verification of path cards carries `## Critical path exercise`, and any card exercised only in unit tests makes the verdict `⚠️ **Verified at unit level only — critical path not exercised**`, never `✅ **Implementation complete**`. No outcome word is added.
- **Outcome (`OP-04`).** A finding on a path is `achieved` only on a running-app reading; on stubs only it is `not read`. No class word is added.
- **The summary (`OP-05`), Mateusz's binding minimum.** pr-export renders a skeleton from the cards and the diff, `summary_refusals` refuses it until complete, and the PR carries it through `--body-file`, with a `## For the Jira task` section holding the Required rows only. The toolkit writes no Jira issue.
- **The lane (`OP-06`).** A running-app lane a cycle adds ends as a CI job on the base branch and every PR branch, or as a surfaced owner gate, never as a local-only script.
- **Inclusion (`OP-07`).** The rules reach the planner, each writer, the verifier and the outcome owner through `context_block` in `build_packet`, `render_brief` and `protected_payload` when their trigger holds. No `SKILL.md` cites the rule files, and nothing moves off any delivery skill's mandatory path.

The root is `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md` (`OP-01` to `OP-07`).

The decisions:
- `docs/audits/operator-decisions-20261201-1920-ldr-cycle-and-consumer-queue.md#G-423` holds Mateusz's binding minimum and his CI decision.
- `docs/audits/operator-decisions-20261201-2135-g423-source-defaults.md` holds `G-428-Q1` to `G-428-Q16`, the coordinator's continuous-mode defaults for his review, with his own answers on Q8 and Q13. `G-428-Q16` sets the round bound 20.
- The two questions the first guide's IMPL-1 carries as `**Decision needed:**` are answered by a decision the coordinator records before wave 1; the first guide's `## Open at planning` names it.
- `G-162` and `G-175` carry the release authority.
- Economy and standard implementation is delegated under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`.

No reading or test opens another repository: every repository a test builds is synthetic, under a temporary directory it deletes.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head, from the toolkit repository root, under the skills-runtime venv interpreter first on `PATH` with `PYTHONPATH` and `VIRTUAL_ENV` unset, and is compared with the values the first guide states:
- the source's readings are the exact `Read how` commands of its `## Expected effects` rows;
- the leads L1 and L7 and the check `plan/leads/mandatory.cmd` are the first guide's, run verbatim, from `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/g423/plan/leads/`;
- the planning base is `708fe8f9527c744e111f801cffaa4994bf1cbd34`;
- "this cycle's commits" are the commits its implementation reports list.

BC-7 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A repository's critical business paths, running application, lane and CI live in one generated record that a code-owned reader refuses until complete, and this repository's own record declares no running application (`OP-01`, `G-428-Q1`). | `OP-01`'s Read how prints nothing, where the planning base prints 3 lines. Lead L1 prints `{'check_exit': 0, 'check_stderr_lines': 0, 'skeleton_exit': 0, 'skeleton_names_ci_file': True}`. `tests.test_critical_paths` passes. On a disposable clone, removing the `**CI:**` line from `docs/plumbrule/critical-paths.md` makes `python3 tools/critical_paths.py check --root . --record docs/plumbrule/critical-paths.md` exit 1. |
| BC-2 | Every card that reaches a running application names its path, class, risk, callers and narrowing in one line the staged gate checks with the target's own record, and a lane card ends in CI or carries the owner gate (`OP-02`, `OP-06`, `G-428-Q2`, `Q3`, `Q8`). | `OP-02`'s and `OP-06`'s Read how each print nothing, where the planning base prints 2 lines each. `impl-guide/SKILL.md` carries the line ``**Critical business path:** {`card_errors`}`` and `python3 tools/skill_payload_budget.py` exits 0. The first guide's IMPL-2 staged self-tests pass: a guide card without the line is refused in a target with no record and admitted under a `none` record. Its IMPL-6 tests pass: a lane card without `**Decision needed:**` under `**CI:** none — …` is refused. |
| BC-3 | A verification of path cards states per card whether the running application exercised the path, and never calls stub-only evidence complete (`OP-03`, `G-428-Q5`). | `OP-03`'s Read how prints nothing, where the planning base prints 2 lines. The first guide's IMPL-3 preflight class in `tests.test_report_preflight` passes in both artifact layouts: `round_close.py preflight --role verification` refuses a planted draft carrying `Implementation complete` beside a unit-level-only row and admits it with the distinct verdict. |
| BC-4 | An outcome review calls a user-facing effect on a critical path achieved only on a running-app reading (`OP-04`, `G-428-Q6`). | `OP-04`'s Read how prints nothing, where the planning base prints 2 lines. The first guide's IMPL-4 preflight cases pass in both layouts: `round_close.py preflight --role outcome` refuses a planted `achieved` row covered by stubs only, in both artifact-root spellings of its finding ref. |
| BC-5 | Every PR and Jira task the toolkit produces for a foreign repository carries a code-rendered summary of what it touches and what to check by hand, refused until complete (`OP-05`, `G-423`, `G-428-Q7`). | `OP-05`'s Read how prints nothing, where the planning base prints 3 lines. The first guide's IMPL-5 subprocess tests pass: `python3 tools/pr_export.py summary` renders a skeleton for a planted guide and diff, `summary --filled` exits 2 on it unfilled, and exits 0 on it filled, writing a body whose `## For the Jira task` is last and carries the Required rows only. `pr-export/SKILL.md` names `summary_refusals` and `--body-file`. |
| BC-6 | The rules reach every agent through a code-owned builder when the trigger holds, no `SKILL.md` cites them, and nothing moves off any delivery skill's mandatory path (`OP-07`, `G-428-Q13`, `Q15`). | `OP-07`'s Read how prints nothing, where the planning base prints 5 lines. Lead L7 prints `{'build_or_refuse_calls_build_packet': True, 'build_packet_calls_context_block': True}`. `plan/leads/mandatory.cmd` prints `{'impl-guide': [], 'impl-verify': [], 'outcome-review': [], 'start-impl': [], 'review-cycle': []}`. The first guide's IMPL-7 pin class in `tests.test_skill_behaviour` passes. `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, and `families.delivery.measured_max_bytes` in `tests/fixtures/skill-behaviour/context-budget.json` exceeds 240,711 by no more than the bytes `impl-guide/SKILL.md`, `impl-verify/SKILL.md` and `outcome-review/SKILL.md` gained since the planning base. |
| BC-7 | The batch lands without regressions: no test is deleted or weakened, the release gate stays green, and the files the source keeps unchanged stay unchanged (integrity; `G-428-Q11`, `Q13`). | The whole-tree count at the closing head is not below the guide baseline's 6,323: `Ran 6323 tests` at `f1962aa2ebc51facfe46e0dfa6206ed117532460`, on this host. In that run of record these pass: `tests.test_critical_paths`, `tests.test_pr_export`, `tests.test_context_packet`, `tests.test_report_preflight`, `tests.test_falsifiable_card_contract`, `tests.test_continuous_mode_contract`, `tests.test_project_context_contract`, `tests.test_lightweight_contract`, `tests.test_skill_behaviour`, `tests.test_version_consistency`, every lane module and every end-to-end module. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. `git diff --quiet 708fe8f9527c744e111f801cffaa4994bf1cbd34 HEAD -- start-impl/SKILL.md references/review-lifecycle.md references/finding_guard.py tools/lifecycle_gate_dispatch.py` exits 0; `review-cycle/SKILL.md` differs from the planning base only by the first guide's IMPL-1 decision answer; and `git diff --diff-filter=M --name-only 708fe8f9527c744e111f801cffaa4994bf1cbd34 HEAD -- docs/audits docs/impl-guides` prints nothing. |
| BC-8 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path> --outcome <closing outcome>`, with its `--outcome-accounting` when it emits an EFF, prints `"cycle_complete": true` at the closing head. |

## Loop playbook (what each turn does)
1. A `delivery_round` is exactly one `/start-impl` implementation attempt plus its fresh independent
   verify. The initial guide prepares round 1; every dirty exact repair → fresh verify is the next
   round. Scoped and closing outcomes, guide execution waves, workstreams, phases, and `O(n)` observations
   do not consume a round; an IV/EFF guide spends one only at its first `/start-impl`. Before agents,
   `begin_implementation_attempt` admits that exact attempt and its cards; report acceptance spends none.
2. Derive the current in-memory state with `references/review-cycle-phase-contract.py`; execute only
   its legal next phase and persist its complete snapshot in the authoritative report/ledger. After
   that artifact is staged-role checked, committed, and digested, return only the eight-field compact
   projection. Replay a verification resume with its exact
   linked implementation report and prior chain rather than resetting it to `implement`.
   Every `/impl-guide` IV, EFF, or full re-plan copies this Goal doc, First guide, Parent cycle,
   severity floor, and Start profile onto the new guide. It includes `--runtime-profile promoted`
   only when this goal-doc records `promoted`; never infer it from a failure or the current model.
3. `implement` emits an exact implementation report. `verify` is legal only against a newer exact
   report, named as `/impl-verify`'s second argument.
4. Cumulatively dirty cards repair their exact selection on the same guide, even with target IVs.
   Record every IV in `O(n)` and carry it through repair verification. Only after no target card is
   cumulatively dirty, admit the required IV guide before another implementation attempt.
   After verification, a fresh scoped outcome may measure findings whose every covering card the
   current report explicitly marks verified, concurrently with dirty repair. It binds that report
   as its second argument, reconciles the measured and achieved refs, opens no effect branch
   and consumes no closing root.
   Clean verification may enter closing outcome only with the current conformance branch's target
   OP/IV/EFF subset empty, complete global checks, and the supplied closing chain head. Join
   pending scoped runs before closing; the closing outcome's fresh reading owns every non-achieved
   scoped finding.
5. In a fresh session run `/outcome-review {current root or effect source} {closing chain head}`.
   Account for ordered original roots against that same head, then drain effect branches in order. An
   emitted EFF replaces only its branch head; achieved emits nothing. Re-measure scoped achieved
   refs iff declared card scope changed since their named commit, using
   the existing card rule. Otherwise carry exact scoped evidence; every original root is still accounted for.
6. Run **Business-verify** for every BC and persist the complete pass/fail table in the authoritative
   terminal ledger before success. The compact reply carries only its artifact/digest proof.
7. This cycle's pipeline is `direct-change`: no closing re-audit is owed, and drained outcomes with green BC and gates reach the terminator.

## Durable turn evidence and compact transcript surface

- Persist the complete mandatory phase snapshot from
  `references/prototype-delivery-phase-machine.md`, all package identity, BC and test-count evidence,
  routing/admission facts, gate results, target deltas, and cost rows in the authoritative report or
  terminal ledger. Deleting any durable row is a defect even if the chat projection still contains
  its summary.
- A nonterminal reply contains exactly the eight fields owned by
  `references/review-lifecycle.md`: `artifact_path`, `artifact_commit`, `artifact_sha256`,
  `target_refs_and_counts`, `highest_severity_rows`, `gate_state`, `cost_vector`, and `next_action`.
  It cannot mint or replace lifecycle evidence.
- `target_refs_and_counts` reports cycle-wide total/open/closed counts from the immutable union of
  every admitted OP/IV/EFF/CR ref and the current open subset. It never shrinks to the active
  IV/EFF/re-review branch or drops the original roots.
- At SUCCESS or BLOCKED, write the accumulated full terminal ledger exactly once, stage-role check,
  commit, and digest it; the protected phase owner mints the frozen v1 terminal attestation only when
  the operator requests one, and a cycle that ends at `cycle_complete` owes none.
  The direct phase driver passes the sealed expected object and marker to `terminal_goal_handoff`;
  only its reserved matched line reaches the transcript. The cheap evaluator exact-matches that
  line and never judges prose, BC rows, snapshots, costs, projections, or raw markers.

## Guardrails
- Max delivery rounds: 20 executable implementation → fresh-verification attempts. The 20th may reach its
  cumulative-clean outcome; `begin_implementation_attempt` for attempt 21 is `BLOCKED` before agents or an
  implementation report.
- Stall: two consecutive open-set ledger observations with globally empty `left(n)` is `BLOCKED`.
- Regression: incomplete full regression, quality gates, or holistic audit is `BLOCKED`.
- No-progress: `/start-impl` implemented 0 cards → stop.
- Integrity: never delete or weaken tests; test count must not drop between iterations.
- Scope, recurrence, material-decision, and operator gates are `BLOCKED`, never success.

## Iteration ledger (accumulated durably; emitted exactly once at a terminator)
`Iter` is an `O(n)` observation, not a `delivery_round`.
| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|

## Goal condition

```text
Prowadź docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261201-2136-goal.md według references/prototype-delivery-phase-machine.md i
references/review-cycle-phase-contract.py. Review Cycle `run` lub jawna aktywacja przez operatora
zezwala na bounded multi-agent; samo wygenerowanie condition nie zezwala.
Wyznacz fazę; zapisz pełny snapshot, BC, routing/admission, gates, target delta i cost
w report/ledger. Po staged-role check, commit i digest wypisz compact projection:
artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts,
highest_severity_rows, gate_state, cost_vector, next_action; bez authority.
Przed /start-impl: begin_implementation_attempt exact guide/cards; tylko admitted attempt uruchamia
agentów. Initial: /start-impl <guide>; repair: /start-impl <guide> <repair-IDs>
<exact-verify-report>. Verify wymaga nowszego reportu: /impl-verify <guide> <exact-impl-report>.
Najpierw napraw cumulatively dirty cards na tym samym guide; pełna regresja, gates i holistic audit.
Każdy otwarty IV zachowaj w repair verify. IV guide dopiero po domknięciu dirty cards.
Scoped outcome po verify mierzy tylko refs z kartami jawnie verified w tym raporcie (drugi
argument), równolegle z repair; bez effect branch. Closing outcome dopiero po clean cumulative verify,
pustym target OP/IV/EFF bieżącej gałęzi i zielonych global gates.
Re-plan przez /impl-guide kopiuje goal_doc, first_guide, parent_cycle, severity_floor, start_profile;
--runtime-profile promoted tylko gdy start_profile=promoted.
Każdy original root/effect source rozlicz w świeżej sesji:
/outcome-review <current-source> <verification_chain_head> przeciw temu samemu head;
opróżniaj effect_queue kolejno: EFF zastępuje tylko własny branch head, achieved nic nie emituje.
Dołącz scoped runs; achieved mierz ponownie iff scope kart zmienił się od commita scoped reportu,
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-8; nie osłabiaj testów.
Fresh /impl-verify, każdy /outcome-review i /redo-code-review: osobny no-history agent z jawnym model+effort i validated
exact stdout `python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root
<resolved-toolkit>` bez zmian, zgodnie z references/worker-execution-protocol.md → Stable launch prefix.
Potem complete mechanical
launch envelope z references/runtime-execution.md; semantic input tylko
exact invocation/paths, references/untrusted-content.md i zakaz implementation reasoning;
v2: owner wybiera read-source; v1 czyta pełne oryginały.
brak fresh execution kończy BLOCKED; brak protected capability kończy BLOCKED.
Gdy pipeline=full, pozostaw oracle w outcome: fresh /redo-code-review. Target CR:
/impl-guide <exact-redo-report> <severity_floor><PROFILE>; PROFILE="" dla start_profile=default;
PROFILE=" --runtime-profile promoted" dla start_profile=promoted; nie wpisuj nazwy modelu ani
dostawcy. accept_full_reaudit z nowym guide/report ledger zachowuje counters i wraca do implement.
Bez target CR zapisz checkpoint, dopiero wtedy state=success. SUKCES wymaga pustych
target_open_refs/effect_queue, zmierzonych roots, outcome bez EFF i zielonych gates/BC.
delivery_round = /start-impl→fresh verify próba; outcome/waves/workstreams/phases/O(n) nie liczą się.
begin_implementation_attempt dla próby 21 po 20-tym verify, dwa puste left(n),
proposed decision (rejected/discharged/landed)/version bump/scope change/decision-needed
card/non-converging subject/paperwork gate, niezielony gate lub zero kart: BLOCKED z immutable handoverem.
Przy SUCCESS/BLOCKED zapisz accumulated full terminal ledger dokładnie raz, staged-role check,
commit i digest; na żądanie operatora protected owner mintuje attestation; driver: terminal_goal_handoff(expected, marker, state).
Tylko jego exact matched line spełnia Goal; raw marker nie. BLOCKED nigdy nie pasuje do SUCCESS,
choć kończy Goal. Bez żądania wystarczy exact `"cycle_complete":true` z round_close.py resume.
```
