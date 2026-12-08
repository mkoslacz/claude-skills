# Goal — Package B-4: judgment launches emit runnable Workflow scripts and the pre-close sequence is written down, three coordinator frictions are gone, code reviews consolidate root causes, test-coverage gaps surface in audit and verification, and layout review fires on real repositories (OP-01..OP-05)

**Toolkit version:** 16.12.79
**Generated:** 2026-12-08 22:25:00
**Goal doc:** `docs/impl-guides/operator-findings-20261208-2208-b4-cycle-speedup-and-review-quality-impl-guide-20261208-2225-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261208-2208-b4-cycle-speedup-and-review-quality-impl-guide-20261208-2225.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261208-2225.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261208-2208-b4-cycle-speedup-and-review-quality.md`

## Goal

A Claude Code `launch-verify` and `launch-outcome` each write a runnable one-agent Workflow script beside an unchanged `dispatch-calls.json`, and `references/execution-cost-controls.md` carries the ordered `## Pre-close sequence` both delivery skills point to; the generated pipeline starts its fix stage for a heading-marked failure line, every shared gap refusal speaks with its caller's prefix and the launch-verify gap names `launch-verify`'s own integration pairs, and `tools/plumbrule-env` runs one command in the published environment; both code-review skills bind the finding-class contract and consolidate symptoms into root-cause findings, and `redo-code-review` regains the Ponytail pass, escalates a recurring family and admits `New (in old code)` at `medium` only on a named invariant failure; the review references agree on Tier 2 severity, Area 4 inventories untested modules whenever tests exist, and a staged verification report's unexplained zero falsifiability sample is refused prospectively; and `tools/layout_census.py` lists fifteen-file and role-prefixed directories, with an offline fallback and a `medium` sprawl rule, run by both review skills on any repository holding code — inside the unchanged 48,000 B skill target, 4,324,000 B orchestration-code cap and context-budget ceilings, and with every published gate green. This cycle ends at `cycle_complete: true`.

The root is `docs/audits/operator-findings-20261208-2208-b4-cycle-speedup-and-review-quality.md`, `OP-01` to `OP-05`.

The decisions, all recorded in the source's `## Brief coverage` and `## Gate decisions` (`G-DECISION` cleared):
- `B-01`..`B-05`: each finding's requested outcome and acceptance, including B-01's preserved `dispatch_calls` and unchanged Codex and Antigravity launches, B-02's caller prefixes and `shellcheck`-clean executable wrapper, and B-04's prospective reader that skips pre-admission blocked reports and keeps `impl-verify/SKILL.md`'s regex-pinned sentences at or under 46,500 B.
- `B-06`: everything stays on `claude/b4-cycle-speedup-and-review-quality-20261208`; no merge to `main`, no `./install.sh`, no `version.txt`, `CHANGELOG.md` or `CLAUDE.md` `- Version:` edit, no push; `shortcuts_cheatsheet`, measurement repair (P2), `tools/claude_models.py` and the Claude table of `references/runtime-execution.md` stay untouched; neither `ORCHESTRATION_CODE_CAP_BYTES` (4,324,000 B) nor `TARGET_BYTES` (48,000 B) is raised, nor any other cap; every `SKILL.md` stays at or under 48,000 B with no `headroom:` warning; no test is deleted.
- `G-426` (blocker mode) and `G-435` (consumer repositories are read only): no card or test reads, copies or changes `/Users/botmateusz/workspaces/claude/shortcuts_cheatsheet`.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

How each "How to verify" cell runs:
- at the closing verification-chain head, from the toolkit repository root;
- with `PYTHONPATH` and `VIRTUAL_ENV` unset and the skills-runtime interpreter, then `/opt/homebrew/bin`, first on `PATH`;
- compared with the values the first guide states.

Terms the cells use:
- **OP-nn's reading** is the exact `Read how` command of that finding's `## Expected effects` row.
- **IMPL-n's reading** is the named `reading:` command of that card's Definition of Done in the first guide.
- **The planning base** is `d2cc3016a3ac4b438f7de7c41ad9fab72ae16c30`; **the baseline run** is the planner's run of `python3 tools/concurrent_test_run.py` at that commit: 189 modules, 6,877 tests, 0 failed.

BC-7 and BC-8 read the whole-tree run of record at the closing head and start no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A Claude Code `launch-verify` and `launch-outcome` each write a runnable one-agent Workflow script that hands the launched agent exactly the arguments of an unchanged `dispatch-calls.json`, Codex and Antigravity launches unchanged; `references/execution-cost-controls.md` carries the ordered `## Pre-close sequence` that `review-cycle` and `start-impl` point to without putting it on their mandatory paths (`OP-01`, B-01). | `OP-01`'s reading prints `True True True True` (base `False False False False`). IMPL-1's "Scripts tested" reading prints `OK`; its "Pointers stay off the mandatory path" reading ends `False`. |
| BC-2 | The generated pipeline starts its fix stage for `### IMPL-13: FAILED`; every gap refusal carries its caller's prefix and the launch-verify gap names `launch-verify`'s own integration pairs; `tools/plumbrule-env` is tracked executable, `shellcheck`-clean and cited in `CLAUDE.md` `## Quality gates` (`OP-02`, B-02). | `OP-02`'s reading prints `True 0 True` (base `False 14 False`). IMPL-2's "New behaviour tested" reading prints `OK`; its "Wrapper mode and shellcheck" reading prints `['100755'] 0`. |
| BC-3 | Both review skills bind `references/finding-class.md` and carry `### Root-cause consolidation`; `redo-code-review` runs the Ponytail pass, escalates a recurring defect family and admits `New (in old code)` at `medium` or above only on a named invariant failure (`OP-03`, B-03). | `OP-03`'s reading prints `True True True True True` (base `False False False False False`). IMPL-3's "Contract tested" reading prints `OK`. |
| BC-4 | No Polish `Brak` token is left and both references rate missing Tier 2 measurement `medium`; Area 4 requires an `untested-module inventory` whenever tests exist; a staged verification report's unexplained zero falsifiability sample is refused, and no committed report is re-read; `impl-verify/SKILL.md` stays at or under 46,500 B with its pinned sentences (`OP-04`, B-04). | `OP-04`'s reading prints `0 False True True` (base `3 True False False`). IMPL-4's "Reader tested" reading prints `OK`, its "Prospective wiring" reading `OK (skipped=1)`, and its "impl-verify inside its bounds" reading a size of at most `46500` followed by `True True`. |
| BC-5 | The census lists fifteen-file and role-prefixed flat directories; `references/canonical-layout.md` carries the `web-doc-unavailable` fallback and the `medium` sprawl rule; both review skills run the census on any repository holding code through a resolved recipe (`OP-05`, B-05). | `OP-05`'s reading prints `15 True True True True True` (base `20 False False False False False`). IMPL-5's "Census and recipes tested" reading prints `OK`. |
| BC-6 | The release and scope boundaries hold: no release act, no raised cap or ceiling, no routing or measurement-repair change, nothing merged (B-06). | `git diff --name-only d2cc3016a3ac4b438f7de7c41ad9fab72ae16c30 HEAD -- version.txt CHANGELOG.md tools/claude_models.py references/runtime-execution.md references/measurement-corrections.md` prints nothing; `git diff d2cc3016a3ac4b438f7de7c41ad9fab72ae16c30 HEAD -- CLAUDE.md` changes no `- Version:` line; `python3 -c "import sys;sys.path.insert(0,'.');from tools import skill_payload_budget as b;print(b.ORCHESTRATION_CODE_CAP_BYTES,b.TARGET_BYTES)"` prints `4324000 48000`; `python3 -c "import json;d=json.load(open('tests/fixtures/skill-behaviour/context-budget.json'));print(sorted((k,v['ceiling_bytes']) for k,v in d['families'].items()))"` prints `[('delivery', 266000), ('experience', 164000), ('memory', 123000), ('review', 214000)]`; `git merge-base --is-ancestor HEAD main` exits non-zero. |
| BC-7 | Every published gate stays green at the closing head and every skill stays inside its budgets (B-06, E-10). | `CLAUDE.md`'s published quality block exits 0 in the round's run of record: the whole-tree tests, the five coverage floors, `python3 references/finding_guard.py check --root . --base HEAD`, `python3 tools/skill_payload_budget.py` (exit 0, no `headroom:` line, orchestration code at most 4,324,000 B), `python3 -m ruff format --check .`, `python3 -m ruff check .`, `python3 -m mypy` and `shellcheck`; `shellcheck --severity=error tools/plumbrule-env` exits 0; `python3 tools/context_budget_rerecord.py check` exits 0; IMPL-3's "Review family inside its window" reading prints `True True 214000 []` after the family maximum. |
| BC-8 | Integrity: no test is deleted or weakened and the test count does not drop (B-06, Guardrails). | In the run of record every module of the baseline run's 189 is present and the test count is at least 6,877 plus the tests the implementation reports list as added; each card's "No test deleted" reading prints its base count and `0`; the implementation reports list no deleted test. |
| BC-9 | This cycle reaches its own terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path> --outcome <closing outcome>`, with its `--outcome-accounting` when an EFF was emitted, prints `"cycle_complete": true` at the closing head. |

## Loop playbook (what each turn does)
1. A `delivery_round` is exactly one `/start-impl` implementation attempt plus its fresh independent
   verify. The initial guide prepares round 1; every dirty exact repair → fresh verify is the next
   round. Closing outcomes, guide execution waves, workstreams, phases, and `O(n)` observations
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
   Clean verification may enter closing outcome only with the current conformance branch's target
   OP/IV/EFF subset empty, complete global checks, and the supplied closing chain head.
5. In a fresh session run `/outcome-review {current root or effect source} {closing chain head}`.
   Account for ordered original roots against that same head, then drain effect branches in order. An
   emitted EFF replaces only its branch head; achieved emits nothing.
6. Run **Business-verify** for every BC and persist the complete pass/fail table in the authoritative
   terminal ledger before success. The compact reply carries only its artifact/digest proof.
7. This cycle's pipeline is `delivery`: no closing re-audit is owed, and drained outcomes with green BC and gates reach the terminator.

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
- Max delivery rounds: 5 executable implementation → fresh-verification attempts. The 5th may reach its
  cumulative-clean outcome; `begin_implementation_attempt` for attempt 6 is `BLOCKED` before agents or an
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
Prowadź docs/impl-guides/operator-findings-20261208-2208-b4-cycle-speedup-and-review-quality-impl-guide-20261208-2225-goal.md według references/prototype-delivery-phase-machine.md i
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
Closing outcome dopiero po
clean cumulative verify, pustym target OP/IV/EFF bieżącej gałęzi i zielonych global gates.
Re-plan przez /impl-guide kopiuje goal_doc, first_guide, parent_cycle, severity_floor, start_profile;
--runtime-profile promoted tylko gdy start_profile=promoted.
Każdy original root/effect source rozlicz w świeżej sesji:
/outcome-review <current-source> <verification_chain_head> przeciw temu samemu head;
opróżniaj effect_queue kolejno: EFF zastępuje tylko własny branch head, achieved nic nie emituje.
Zapisz pass/fail BC-1..BC-9; nie osłabiaj testów.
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
begin_implementation_attempt dla próby 6 po 5-tym verify, dwa puste left(n),
proposed decision (rejected/discharged/landed)/version bump/scope change/decision-needed
card/non-converging subject/paperwork gate, niezielony gate lub zero kart: BLOCKED z immutable handoverem.
Przy SUCCESS/BLOCKED zapisz accumulated full terminal ledger dokładnie raz, staged-role check,
commit i digest; na żądanie operatora protected owner mintuje attestation; driver: terminal_goal_handoff(expected, marker, state).
Tylko jego exact matched line spełnia Goal; raw marker nie. BLOCKED nigdy nie pasuje do SUCCESS,
choć kończy Goal. Bez żądania wystarczy exact `"cycle_complete":true` z round_close.py resume.
```
