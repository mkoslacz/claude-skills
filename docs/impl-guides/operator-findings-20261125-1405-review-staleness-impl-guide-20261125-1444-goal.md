# Goal — 16.12.27: review staleness — `redo-code-review` records its unreviewed range (OP-01) and the `review-cycle` terminator shows how stale the last code review is (OP-02)

**Toolkit version:** 16.12.26
**Generated:** 2026-11-25 15:20:00
**Goal doc:** `docs/impl-guides/operator-findings-20261125-1405-review-staleness-impl-guide-20261125-1444-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261125-1405-review-staleness-impl-guide-20261125-1444.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261125-1444.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261125-1405-review-staleness.md`

## Goal

16.12.27 ships with these properties, and this cycle itself ends at `cycle_complete: true`:
- `redo-code-review` audits the head of the branch that receives its report. Committed onto another head, the report records `git diff --shortstat <audited commit> <that head>` as **Unreviewed range**, as `extended-code-review` has since v105 `CR-01`. The `review` context figures are re-recorded and no ceiling is raised.
- Every `review-cycle` terminator report prints, for the target repository:
  - the `**Commit:**` of the newest `code-review-report-vN.md` that names one;
  - `git diff --shortstat <that commit> HEAD`, marked `not an ancestor of HEAD` when `git merge-base --is-ancestor` exits 1;
  - or `none` with no code review.

  The line fits the 48,000 B payload target, so no target raise is owed.
- No consumer repository is changed by this delivery. The Flutter NOP worktree is read with read-only Git, at the fixed commit `10dbb71a`, for `OP-02`'s acceptance.

The root is `docs/audits/operator-findings-20261125-1405-review-staleness.md` (`OP-01`, `OP-02`).

The decisions:
- `docs/audits/operator-decisions-20261125-1442-v105-questions.md#G-283` cards `OP-01` with its context re-record.
- `#G-284` cards `OP-02`. The `SKILL.md` target may be raised only if the line does not fit, never past the 50,000 B hard cap. It fits.
- v105 `CR-01` to `CR-03` are outside this package's cards. The coordinator repaired them inline and closed them `landed` (G-280 to G-282), and they ship in the same 16.12.27.
- G-162 and G-175 carry the release authority.
- The delivery is delegated under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`.

The effect on a later report sits outside this cycle: the first `redo-code-review` report committed onto another head, and the first terminator report written by a session that runs the installed 16.12.27 skill. The closing outcome may read either if one exists, and gates on neither.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head, from the toolkit repository root under the published gate's interpreter (`VIRTUAL_ENV` unset), and each is compared with the values the first guide states. The source's readings are the exact `Read how` commands of its `## Expected effects` rows, and the leads are the first guide's, run verbatim. BC-2's consumer reading uses read-only Git against `/Users/botmateusz/workspaces/szallas-apps-master/worktrees/nop-figma-parity-20261102` at the fixed commit `10dbb71a0224eccdeffd00be20d60b525e8ed839`. BC-4 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | `redo-code-review` names the receiving head and records the **Unreviewed range** in its Step 2, within `CR-01`'s 184 B, and its fresh-first boundary still holds (`OP-01`). | `OP-01`'s Read how prints `True`, where the planning base `6b693bdafcead9e0a27fb459d75422e8afc02d08` prints `False`, and its negative control prints `False`. The first guide's IMPL-1 Step 2 lead prints `<b> [(<k>, <n>)]` with `n` at most 184 and `b` at most 19,848. `python3 -m unittest tests.test_skill_behaviour.RedoFreshFirstTests` prints `OK`. |
| BC-2 | Every terminator report prints the newest code review's audited commit and its whole-tree shortstat against HEAD, the non-ancestor mark, or `none`, in one line (`OP-02`). | `OP-02`'s Read how prints `True`, where the planning base prints `False`, and its negative control prints `False`. The first guide's IMPL-2 line lead prints `<b> [(<n>, [])]` with `n` at most 276 and `b` at most 48,000. `python3 -m unittest tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests.test_each_terminator_report_ends_with_one_wrap_up_question tests.test_skill_behaviour.TerminalBlockOperatorRoutingTests.test_every_blocked_terminator_is_named_as_one_beside_the_table` prints `OK`. Followed read-only at the NOP commit, the line yields `docs/audits/code-review-report-v3.md`'s `e270fa676c4f46f328c15c7f0a23ed33983ebfa2`, `git merge-base --is-ancestor` exit 0 (no mark) and ` 2256 files changed, 429734 insertions(+), 39884 deletions(-)`. In this repository `git merge-base --is-ancestor 234739c00bbfa3e6581cf5f5ba4a0c02d66dbafb HEAD` exits 1. |
| BC-3 | The recorded context figures match the live bytes, no ceiling was raised, and every skill stays within its payload target. | `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. The first guide's IMPL-1 fixture lead prints `<m> <m>` with 193,298 < `m` ≤ 193,482. The fixture's `review` ceiling is still 214,000 B and its `delivery` ceiling 264,000 B. `python3 tools/skill_payload_budget.py` exits 0, and its `TARGET_BYTES` is still 48,000. |
| BC-4 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 6,061: `Ran 6061 tests` at `5b235b6c308f50fcc6003b2d7fb776ffdac8e3bc`, the 16.12.26 release gate. In that run of record, these pass: `tests.test_skill_behaviour`, `tests.test_review_cycle_change_brief_contract`, `tests.test_context_budget_rerecord`, `tests.test_version_consistency`, `tests.test_skill_payload_budget`, `tests.test_lightweight_contract`, `tests.test_runtime_execution_contract`, `tests.test_report_content_contract_2` and `tests.test_round_close`. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-5 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path> --outcome <closing outcome>`, with its `--outcome-accounting` when it emits an EFF, prints `"cycle_complete": true` at the closing head. |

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
Prowadź docs/impl-guides/operator-findings-20261125-1405-review-staleness-impl-guide-20261125-1444-goal.md według references/prototype-delivery-phase-machine.md i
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
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-5; nie osłabiaj testów.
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
