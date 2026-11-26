# Goal — 16.12.28: `review-cycle` guardian mode — the default contract and its `no guardian` opt-out (OP-01), the Claude Code guardian (OP-02), questions, reports and the fix route (OP-03), and the Codex guardian over `codex queue` (OP-04)

**Toolkit version:** 16.12.27
**Generated:** 2026-11-26 02:01:51
**Goal doc:** `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261126-0049.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261126-0005-guardian-mode.md`

## Goal

16.12.28 ships `review-cycle` guardian mode, and this cycle itself ends at `cycle_complete: true`:
- `review-cycle/SKILL.md` reads the new `references/guardian-mode.md` on its mandatory path, before procedure step 1. Explicit `no guardian` wording turns it off for that invocation only. Two duplicated `## Continuous mode` passages pay for the sentence, so the skill stays within its 48,000 B target, and no context figure, payload target or ceiling moves.
- A Claude Code cycle spawns its guardian in `tmux`, in the toolkit folder, with its own observed model, effort and permission mode and with Remote Control, or attaches to the one already running. It prints one status line, never blocks, and starts none for a toolkit target. The guardian's first message is its ready reply.
- The cycle's toolkit questions and problems reach the guardian over `SendMessage`. The guardian answers, reviews and admits them. In the owner case it releases patch versions without asking; for anyone else it opens a pull request — always inside the contract's safety boundary. `references/continuous-mode.md` reads its foreign-repository clauses through the contract.
- A Codex cycle gets its own Codex guardian over `codex queue`, with a sender header, and Codex's own records count the round trip.
- No consumer repository is changed by this delivery. The live acceptance runs in a scratch consumer clone and a scratch toolkit root under the work root, and stops every session it starts.

The root is `docs/audits/operator-findings-20261126-0005-guardian-mode.md` (`OP-01` to `OP-04`).

The decisions:
- `docs/audits/operator-decisions-20261125-2326-guardian-mode.md#G-286` to `#G-294` are Mateusz's answers to the specification. `G-290` is the coordinator's resolution of his objection, for his review.
- `docs/audits/operator-decisions-20261126-0043-guardian-defaults.md#G-295` to `#G-297` are the coordinator's continuous-mode defaults, for his review.
- G-162 and G-175 carry the release authority.
- The delivery is delegated under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`.

The release and pull-request routes act on `origin`. Their first real use is the effect on a later report, outside this cycle. The closing outcome may read one if it exists, and gates on none.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head. Each runs from the toolkit repository root, under the published gate's interpreter (`VIRTUAL_ENV` unset), and is compared with the values the first guide states. The source's readings are the exact `Read how` commands of its `## Expected effects` rows. The leads are the first guide's, run verbatim. The live acceptance records are the ones the first guide's `## Live acceptance` names, kept in the implementation report. BC-6 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | `review-cycle` reads the guardian contract on its mandatory path and names the `no guardian` opt-out in its execution-ownership section. It keeps every pinned continuous-mode phrase and stays within the 48,000 B target (`OP-01`). | `OP-01`'s Read how prints `True`, where the planning base `f8b7cb41d3cd7818183f99125997f39a28fab5ec` prints `False`, and its negative control prints `False`. The first guide's IMPL-1 skill lead prints `<b> True False 1 True False False True` with `b` at most 48,000. `python3 -m unittest tests.test_continuous_mode_contract.SkillPointerTests` prints `OK`, and `python3 tools/skill_payload_budget.py` exits 0. |
| BC-2 | A Claude Code cycle spawns or attaches its guardian in the toolkit folder, with its own observed model, effort and permission mode and with Remote Control. It prints one status line, honours `no guardian` and gives a toolkit target no guardian (`OP-02`). | `OP-02`'s Read how prints `True` (planning base `False`), and its negative control prints `False`. The first guide's IMPL-2 lead prints `<g> [] []`. The implementation report records live acceptance (a)–(g), each command with its exact output, and Mateusz's (h) observation in his own words. The Claude guardian's own transcript rows carry `cwd` equal to the scratch toolkit root, and the cycle's model and `permissionMode`. |
| BC-3 | A cycle's toolkit question reaches the guardian over `SendMessage`, and its answer comes back. The owner rule reads the canonical repository's owner. The contract carries intake, the owner-case release, the non-owner pull request and the safety boundary, and `references/continuous-mode.md` points its refusal clauses at it (`OP-03`). | `OP-03`'s Read how prints `True` (planning base `False`), and its negative control prints `False`. The first guide's IMPL-3 lead prints `[] 1 []`. `python3 -m unittest tests.test_foreign_repo_gate.ForeignRepositoryNonBlockingTests` prints `OK`. Both transcripts hold the exchange as rows whose `origin.kind` is `peer`, read as JSON records. `gh api user --jq .login` and `gh api repos/mkoslacz/claude-skills --jq .owner.login` print the same login. |
| BC-4 | A Codex cycle reaches its own Codex guardian over `codex queue` and gets an answer, as Codex's own records show (`OP-04`). | `OP-04`'s Read how prints at least `1` after the live exchange; the planning base prints `0`. With `CODEX_HOME` set to `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/guardian/synthetic-codex-home/negative` it prints `0`, and to `…/positive` it prints `1`. The first guide's IMPL-4 lead prints `1205 True []`. |
| BC-5 | No context figure moves, no payload target or ceiling is raised, and no tool or step-table row is added. | `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. The first guide's IMPL-1 context lead prints `239998 impl-verify 264000 <r> <a> <g>` with `r` at most 239,998. `tools/skill_payload_budget.py`'s `TARGET_BYTES` is still 48,000 and its `TARGET_EXEMPTIONS` still empty. `python3 -m unittest tests.test_continuous_mode_contract.StepOwnershipTests` prints `OK`. |
| BC-6 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 6,059: `Ran 6059 tests` at `8b7b4139cedc2901df3701e2a345477f3d9a0454`, the 16.12.27 release gate. In that run of record, these pass: `tests.test_skill_behaviour`, `tests.test_continuous_mode_contract`, `tests.test_foreign_repo_gate`, `tests.test_review_cycle_change_brief_contract`, `tests.test_lifecycle_gate_dispatch`, `tests.test_lightweight_contract`, `tests.test_runtime_execution_contract`, `tests.test_report_content_contract_2`, `tests.test_context_budget_rerecord` and `tests.test_skill_payload_budget`. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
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
Prowadź docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049-goal.md według references/prototype-delivery-phase-machine.md i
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
begin_implementation_attempt dla próby 6 po 5-tym verify, dwa puste left(n),
proposed decision (rejected/discharged/landed)/version bump/scope change/decision-needed
card/non-converging subject/paperwork gate, niezielony gate lub zero kart: BLOCKED z immutable handoverem.
Przy SUCCESS/BLOCKED zapisz accumulated full terminal ledger dokładnie raz, staged-role check,
commit i digest; na żądanie operatora protected owner mintuje attestation; driver: terminal_goal_handoff(expected, marker, state).
Tylko jego exact matched line spełnia Goal; raw marker nie. BLOCKED nigdy nie pasuje do SUCCESS,
choć kończy Goal. Bez żądania wystarczy exact `"cycle_complete":true` z round_close.py resume.
```
