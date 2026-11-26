# Goal — 16.12.29: unattended guardian start — folder trust registered at install in both runtimes (OP-01), one validated Codex wrapper, installed outside every Codex workspace, behind one host rule (OP-02, G-302, G-306), and a zero-dialog live acceptance that counts an unattended Codex round trip (OP-03)

**Toolkit version:** 16.12.27
**Generated:** 2026-11-26 20:32:00
**Goal doc:** `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261126-1835.md`
**Severity floor:** medium
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261126-1719-guardian-unattended.md`

## Goal

16.12.29 starts the guardian without anyone attaching to tmux, and this cycle itself ends at `cycle_complete: true`:
- `./install.sh` registers folder trust for `{root}` in Claude Code and in Codex: one key each, written atomically under each runtime's own locking rule, idempotent, backed up, and never over an explicit Codex value. It also installs the toolkit's one guardian wrapper and the launcher it spawns as a mode-0555 copy in `${XDG_DATA_HOME:-~/.local/share}/plumbrule/bin/`, outside every Codex workspace, refreshed on every install. It writes one Codex rule naming that copy, never a path under `{root}`.
- A Codex cycle and its guardian reach `tmux`, `codex queue` and `gh` only through that installed copy, called as `{bin}/guardian_host.py --root {root}`. The wrapper runs only the contract's commands with fully validated arguments, spawns only the launcher beside it, and refuses everything else before it runs anything.
- The live acceptance needs no dialog, no approval and no attach, and Codex's own records count an unattended round trip.
- No consumer repository is changed by this delivery. The live acceptance runs in a scratch consumer clone and a scratch toolkit root under the work root, and stops every session it starts. Only that acceptance writes this host's real trust files; every test uses synthetic homes.

The root is `docs/audits/operator-findings-20261126-1719-guardian-unattended.md` (`OP-01` to `OP-03`).

The decisions:
- `docs/audits/operator-decisions-20261126-1741-guardian-unattended.md#G-299` (D1-A), `#G-300` (D2-A) and `#G-302` (D2-C) are Mateusz's answers. `#G-302` replaces OP-02's nine prefix rules with the wrapper, and its operator side, removing the `has-session` line of `~/.codex/rules/default.rules`, is Mateusz's own.
- `#G-303` is the coordinator's set of recommended defaults, shown to Mateusz with the `G-302` question, for his review.
- `docs/audits/operator-decisions-20261126-1948-guardian-wrapper-location.md#G-306` (D1-A) is Mateusz's answer: the wrapper and its launcher run from a copy installed outside every Codex workspace, and the rule and the contract name that copy. `#G-307` is the coordinator's recommended default, for his review: the recorded Codex guardian may queue to any thread, and every other sender only to the recorded guardian's thread.
- G-162 and G-175 carry the release authority; `G-304` ships guardian mode, and this package with it, as 16.12.29.
- The delivery is delegated under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`.

The release's own `./install.sh` in the primary checkout is the first run that registers this host's real `{root}`. The release step records it, and this cycle's terminator gates on none of it.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head. Each runs from the toolkit repository root, under the published gate's interpreter (`VIRTUAL_ENV` unset), with `TMUX`, `TMUX_PANE` and `XDG_DATA_HOME` removed from its environment, and is compared with the values the first guide states:
- the source's readings are the exact `Read how` commands of its `## Expected effects` rows;
- `OP-02g` and the leads are the first guide's, run verbatim;
- the live acceptance records are the ones the first guide's `## Live acceptance` names, kept in the implementation report.

BC-6 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | `./install.sh` registers folder trust for the toolkit root it was run for, in both runtimes, idempotently, and never overwrites an explicit Codex value (`OP-01`, `G-299`, `G-303`). | `OP-01`'s Read how prints `{'install_exit': 0, 'claude': True, 'codex': 'trusted'}`, where the planning base `6a91e8fdfdd436831a802372e01b9ac086777f17` prints `{'install_exit': 0, 'claude': None, 'codex': None}`. The first guide's IMPL-1 lead prints `1 True True True`. `python3 -m unittest tests.test_guardian_register tests.test_install_contract` prints `OK`. The live acceptance's pre-registration records show `$A/toolkit` and `$A/consumer` absent in this host's `~/.claude.json` and `~/.codex/config.toml` before the routine, and set after it. |
| BC-2 | One host rule admits one wrapper, run from a mode-0555 copy outside every Codex workspace that `./install.sh` refreshes; it runs the contract's Codex guardian commands and refuses the source's residual set, and no bare `tmux`, `codex` or `gh` command and no path under `{root}` is admitted (`OP-02` as `G-302` and `G-306` deliver it). | The first guide's `OP-02g` prints `{'rule_files': 1, 'rule_in_root': 0, 'copy': True, 'refresh': True, 'launcher': True, 'allowed': 11, 'of': 11, 'bare_allowed': 0, 'of_bare': 23, 'refused': 18, 'of_refused': 18}` (planning base `{'rule_files': 0, 'rule_in_root': 0, 'copy': False, 'refresh': False, 'launcher': False, 'allowed': 0, 'of': 11, 'bare_allowed': 0, 'of_bare': 23, 'refused': 0, 'of_refused': 18}`). On the first guide's over-wide control it prints `bare_allowed` 18 and `refused` 0, and on its in-root control `rule_in_root` 1, `allowed` 0 and `bare_allowed` 1. `OP-02`'s own Read how prints `{'rule_files': 1, 'allowed': 0, 'of': 9, 'unintended_allowed': 0, 'of_unintended': 10}`, the recorded `G-302` deviation, and the first guide's IMPL-2 contract lead prints `18 [] []`. In the acceptance, the copy's four files under this host's `~/.local/share/plumbrule/` are mode 0555 and byte-equal to `$A/toolkit/tools/`, and the rules file for `$A/toolkit` holds exactly one `prefix_rule`, naming `{bin}/guardian_host.py`, `--root` and `$A/toolkit`, and no path under `$A/toolkit`. |
| BC-3 | The live acceptance runs with no dialog, no approval and no attach, and Codex's own records count an unattended round trip (`OP-03`, `G-300`). | After the live exchange, `OP-03`'s Read how prints at least `1` on this host, where the planning base prints `0`. With `CODEX_HOME` set to `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/guardian2/scripts/homes/rt-clean` it prints `1`, and with `…/rt-escalated` it prints `0`. `docs/audits/operator-findings-20261126-0005-guardian-mode.md#OP-04`'s Read how prints at least `1`, and the first guide's IMPL-3 lead prints `True []`. The acceptance records show each pane's captures with neither a trust dialog nor an approval prompt, no `tmux attach`, and every started session killed by exact name after its pane-pid check. |
| BC-4 | No context figure moves, the skill stays inside its payload target, and both new tools are claimed by a step. | `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. The `CLAUDE.md` one-liner prints `(<h>, 'delivery')` for `references/guardian-mode.md` with `h` at least 24,002. `review-cycle/SKILL.md` is at most 48,000 B, and `python3 tools/skill_payload_budget.py` exits 0 with `TARGET_BYTES` 48,000 and `TARGET_EXEMPTIONS` empty. `python3 -m unittest tests.test_continuous_mode_contract.StepOwnershipTests` prints `OK`. |
| BC-5 | The running guardian-mode package's readings do not regress. | Every command in the `#### Reading at guide time` sections of `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md` prints the value its 1718 verification recorded: `True` for `OP-01` to `OP-03`, the IMPL-1 skill lead's `<b> True False 1 True False False True` with `b` at most 48,000, the IMPL-2 lead's two empty lists, the IMPL-3 lead's `[] 1 []` and the IMPL-4 lead's `1205 True []`. Byte figures track this delivery's growth. |
| BC-6 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 6,051: `Ran 6051 tests` at `bde1d571b06ca0c429671befe0c040071882a4ec`, on this host. In that run of record, these pass: `tests.test_guardian_register`, `tests.test_guardian_host`, `tests.test_install_contract`, `tests.test_dependency_contract`, `tests.test_continuous_mode_contract`, `tests.test_lifecycle_gate_dispatch`, `tests.test_lightweight_contract`, `tests.test_runtime_execution_contract`, `tests.test_skill_behaviour`, `tests.test_finding_guard`, `tests.test_finding_prefix_census`, `tests.test_protected_runtime_record`, `tests.test_context_budget_rerecord` and `tests.test_skill_payload_budget`. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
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
Prowadź docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835-goal.md według references/prototype-delivery-phase-machine.md i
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
