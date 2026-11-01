# Goal — 16.11.0: the project work root, a wrap-up sweep and a wrap-up question at every cycle end, and four consumer repairs

**Toolkit version:** 16.10.0
**Generated:** 2026-11-01 09:50:00
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261101-0950.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/pragmatic-review-report-v38.md`, `docs/audits/pragmatic-review-report-v37.md`, `docs/audits/operator-findings-20261101-0941-learning-ingest.md`

## Goal

16.11.0 ships with these properties, and this cycle itself ends at `cycle_complete: true`:
- Every persistent checkout, clone, scratch directory and new evidence or wave run the toolkit creates by default lies under the project's own ignored work root, `<primary checkout>/.plumbrule/tmp.noindex/`.
- Every cycle end offers `/session-wrap-up` as one yes/no question.
- `/session-wrap-up` sweeps away integrated residue without touching another repository, another branch pattern or an untracked user file.
- Four consumer repairs land: the executor act survives a context continuation, `launch-outcome` derives inline-repair gaps, a single card base keeps its gap's base, and the accounting refusal names its flag.

The roots are `docs/audits/pragmatic-review-report-v38.md` (`CR-01`..`CR-05`), `docs/audits/pragmatic-review-report-v37.md` (`CR-01`..`CR-05`) and `docs/audits/operator-findings-20261101-0941-learning-ingest.md` (`OP-01`). They are admitted by `docs/audits/operator-decisions-20261101-0946-c21-cycle-delegation-and-admission.md#G-144` and `#G-145`, with the payload choice bound by `#G-143`.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Each "How to verify" runs the named source finding's own `Read how` cell, which the first guide's `#### Reading at guide time` copies verbatim. It runs at the closing verification-chain head, from the toolkit repository root under the published gate's interpreter, and is compared with the after-value the first guide's card states.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | Every persistent worktree, clone and scratch directory the toolkit creates by default lies under `<primary checkout>/.plumbrule/tmp.noindex/`, excluded through the repository's own `info/exclude`. The gate's readers see nothing of a nested clone placed there (v38 `CR-02`). | v38 `CR-02`'s reading exits 0 with `OK`. In a clean clone of the closing head holding a nested `git clone --shared` under the work root, `git status --porcelain` prints nothing, and `python3 -m ruff check .`, `python3 -m ruff format --check .`, `python3 -m mypy` and `python3 references/finding_guard.py check --root . --base HEAD` exit 0. |
| BC-2 | New evidence and wave runs default to the project's work root, and the two legacy roots are only read and pruned, never moved (v38 `CR-03`). | v38 `CR-03`'s reading, run from `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, prints exactly `['/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence', '/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves', '/Users/botmateusz/.local/share/plumbrule/delivery-evidence', '/Users/botmateusz/.local/share/plumbrule/waves']`. |
| BC-3 | A finished cycle asks one yes/no `/session-wrap-up` question. It is paid for by moving the conditional divergent-ledger and combined-projection paragraphs out of `review-cycle/SKILL.md` (v38 `CR-04`, v37 `CR-04`). | v38 `CR-04`'s reading prints `1`, and its negative control prints `0`. v37 `CR-04`'s reading prints a value of at most `47500`. `python3 tools/skill_payload_budget.py` exits 0. |
| BC-4 | `/session-wrap-up` sweeps the project's work root and the legacy roots under the existing retention and pruning rules, never touching another repository, another branch pattern or an untracked user file. Its first run on this repository removed the integrated harness branches and outside worktrees and kept and named the rest. No scratch line sends a directory outside the project (v38 `CR-05`, v37 `CR-03`, v37 `CR-05`). | v38 `CR-05`'s reading prints at least `2`, and its negative control prints `0`. v37 `CR-03`'s reading prints the kept counts the first guide's IMPL-8 recorded right after its apply, beyond which only items created after that apply appear. The two consumer `git worktree list --porcelain` snapshots and `codex/spa-signer-override-20261015`'s commit equal IMPL-8's before-snapshots. v37 `CR-05`'s reading prints no line. |
| BC-5 | A delegated launch from a session continued from the act's session keeps the act, while an unrelated or an ancestor session is still refused (v37 `CR-01`). | v37 `CR-01`'s reading exits 0 with `OK`. |
| BC-6 | `launch-outcome` derives a gap made of `Inline-repair:` commits the guard admits, and still refuses an untrailered code commit (v37 `CR-02`). | v37 `CR-02`'s reading exits 0 with `OK`. |
| BC-7 | A wave with one card base keeps an older integration-only gap's base in writer provenance (v38 `CR-01`). | v38 `CR-01`'s reading exits 0 with `OK`. |
| BC-8 | The closing-outcome resume's missing-accounting refusal names `--outcome-accounting`, so a caller can act on the message alone (`OP-01`). | `OP-01`'s reading prints `[True]`, and its negative control prints `[]`. |
| BC-9 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 5,837 (`Ran 5837 tests` at `7f3ce9fb50958fb4b3f9d6c5c63bf88e3d904711`). Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-10 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path>`, with every closing outcome as `--outcome` and its `--outcome-accounting`, prints `"cycle_complete": true` at the closing head. |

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
Prowadź docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950-goal.md według references/prototype-delivery-phase-machine.md i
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
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-10; nie osłabiaj testów.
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
