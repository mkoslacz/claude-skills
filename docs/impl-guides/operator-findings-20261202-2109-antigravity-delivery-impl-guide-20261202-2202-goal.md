# Goal — protected delivery runs under Antigravity (`agy`) end to end: a generated swarm launch, an agy record adapter and a `gemini-4-neon-xhigh` judgment floor admit every protected step, and a `/review-cycle` reaches `cycle_complete` under agy (OP-01..OP-04)

**Toolkit version:** 16.12.65
**Generated:** 2026-12-02 22:02:00
**Goal doc:** `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261202-2202.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 20
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md`

## Goal

Mateusz can run the whole plumbrule delivery route from an Antigravity (`agy`) session, protected steps included, with the same four proofs required of Claude Code and Codex: authorship, model and effort at the floor, an unaltered return, and a single terminal writer. This cycle itself ends at `cycle_complete: true`.

Every protected role (writers, signer, verifier, outcome owner, terminal owner) launches through a toolkit-rendered swarm plan that the agy coordinator executes. A writer's work is collected before `kill`. Each member's records are retained after `kill` and admitted by the `antigravity` native adapter. Planning, review and verdict owners run only at `gemini-4-neon-xhigh`, and the floor refuses by name when that model is unavailable.

The root is `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md`, `OP-01` to `OP-04`.

The decisions:
- `docs/audits/operator-decisions-20261202-2201-op05-and-antigravity-delivery.md`:
  - `G-440-Q1`: the route.
  - `G-440-Q2`: writer collection before `kill`.
  - `G-440-Q3`: refusal when the floor model is unavailable.
  - `G-440-Q4`: only `gemini-4-neon-xhigh` judges.
  - `G-441`: the live acceptance runs unattended with `--dangerously-skip-permissions`, only on a sample repository under `.plumbrule/tmp.noindex/`, and the verifier owns it.
- `docs/audits/operator-decisions-20261202-2020-g423-stall-and-consumer-defect-route.md#G-435-Q1`: both layouts, to `cycle_complete`, with no `NO_CHAIN_SHAPE` exemption.
- `docs/audits/operator-decisions-20261201-2135-g423-source-defaults.md`, `G-428-Q13` and `G-428-Q15`.
- `G-162` and `G-175`: the release authority.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: `high` implementation stays with Claude.

No test reads or writes `~/.gemini` or opens another repository: every repository a test builds is synthetic, under a temporary directory it deletes. Only the verifier's live acceptance starts agy, on a fresh sample repository under `.plumbrule/tmp.noindex/`.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

How each "How to verify" cell runs:
- at the closing verification-chain head, from the toolkit repository root;
- under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset;
- compared with the values the first guide states.

Terms the cells use:
- **OP-nn's reading** is the exact `Read how` command of that finding's `## Expected effects` row.
- **The planning base** is `a5201df5567332abaf1ef908b476837b904d43cc`.
- **The recorded listing** is `LIVE_LISTING` in `tests/test_agy_models.py`.

BC-6 reads the whole-tree run of record at that head and starts no second one. BC-5 reads the verifier's live acceptance evidence and starts no second run.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | The toolkit renders the swarm launch of each of the five protected roles: the members' models, `share` for writers and `inherit` otherwise, the brief by path and SHA-256, and the operator-model exception. A mismatched or missing `add` refuses only its role. A writer's work survives `kill` in its provisioned worktree (`OP-01`). | `OP-01`'s reading prints `N 0 0` with `N` ≥ 1; at the planning base it prints `1 0 1`. The first guide's IMPL-1 tests pass. |
| BC-2 | The protected tools admit `antigravity` from agy's own records with the four proofs, and refuse every disagreement by name (`OP-02`). | `OP-02`'s reading prints `N 0 0 / antigravity claude claude-code codex` with `N` ≥ 1; at the planning base it prints `1 0 1 / claude claude-code codex`. The first guide's IMPL-2 tests pass. `grep -n thinking_level tools/protected_runtime_record.py` prints nothing. |
| BC-3 | Planning, review and verdict owners under agy resolve to `gemini-4-neon-xhigh` only, enforced at preflight, at a new admission, before a plan's `swarm add`, and in the terminal owner. Neon high, Carbon, Hydrogen and `claude-*` IDs are refused, and an unlisted floor ID refuses by name (`OP-03`, `G-440-Q3`, `G-440-Q4`). | `OP-03`'s reading prints `N 0 0 / ('high', 'default')` with `N` ≥ 1; at the planning base it prints `1 0 1 / None`. `resolve_judgment_route('codex','high','default')` still returns `('high', 'default')`. `git diff a5201df5567332abaf1ef908b476837b904d43cc HEAD -- references/runtime-execution.md` adds exactly the one `antigravity` row and removes no line. |
| BC-4 | The `/review-cycle` delivery route reaches `cycle_complete` under agy in both layouts in the suite, replaying agy-shaped records and starting no model. No protected step refuses `antigravity` any more, and each refusal left only together with its launch and proof (`OP-04`, `G-435-Q1`). | `OP-04`'s reading prints `N 0 0 / none` with `N` ≥ 2; at the planning base it prints `1 0 1 / launch-verify outcome-owner report-signing terminal-owner writer-wave`. `CHAIN_MATRIX` carries the legacy and new `agy` cells, `NO_CHAIN_SHAPE` gained no entry, and `grep -rn ANTIGRAVITY_PROTECTED_STEP tools references` prints nothing. |
| BC-5 | A real `/review-cycle` runs under agy on a sample repository to `cycle_complete`, every protected role admitted by the adapter at its plan's model (`OP-04`, `G-441`). | The verification report of the closing chain records the live acceptance: a fresh sample repository under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/`, the agy version, the stream's SHA-256, `"cycle_complete": true` from `round_close.py resume`, and each role's admitted collection record. The stream contains no `ANTIGRAVITY_PROTECTED_STEP`. No consumer repository and no `~/.gemini/config/skills` entry changed. |
| BC-6 | The batch lands without regressions and without moving anything off a mandatory path. No test is deleted or weakened, except the nine tests of `ProtectedStepRefusalTests` in `tests/test_agy_models.py`, which `OP-04` requires replaced by route tests (IMPL-4, IMPL-5). The release gate stays green (integrity, `G-428-Q13`). | Every command of `CLAUDE.md`'s published quality block exits 0 at that head. In the run of record, the whole-tree count is not below the guide baseline's 6,484 (`Ran 6484 tests` at `a5201df5567332abaf1ef908b476837b904d43cc`, on this host), and `tests.test_agy_models`, `tests.test_protected_runtime_record`, `tests.test_launch_preconditions`, `tests.test_tier_honouring`, `tests.test_round_evidence`, `tests.test_consumer_chain_e2e`, `tests.test_skill_behaviour` and `tests.test_artifact_layout` pass. `python3 references/finding_guard.py check --root . --base HEAD` exits 0. `git diff --quiet a5201df5567332abaf1ef908b476837b904d43cc HEAD -- review-cycle/SKILL.md start-impl/SKILL.md impl-verify/SKILL.md references/judgment-routing.md references/review-lifecycle.md references/finding_guard.py` exits 0. `git diff --diff-filter=M --name-only a5201df5567332abaf1ef908b476837b904d43cc HEAD -- docs/audits docs/impl-guides` prints nothing. `python3 tools/agy_models.py table` prints the same 21 lines as at the planning base. |
| BC-7 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path> --outcome <closing outcome>`, with its `--outcome-accounting` when it emits an EFF, prints `"cycle_complete": true` at the closing head. |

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
Prowadź docs/impl-guides/operator-findings-20261202-2109-antigravity-delivery-impl-guide-20261202-2202-goal.md według references/prototype-delivery-phase-machine.md i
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
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-7; nie osłabiaj testów.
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
