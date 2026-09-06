*plumbrule v12.0.1*

# Implementation guide — probes resolve to Luna and `high` promotes to Astra, every failure leftover becomes code or a reader, the two round 1–2 findings that cannot converge close through the cards that share their subject, and a wave closes through one tool

**Toolkit version:** 12.0.1
**Source:** `docs/audits/operator-findings-20260906-0418-boundary-package.md`
**Source:** `docs/audits/outcome-review-operator-findings-20260905-1922-delegation-routing-and-admission-coverage-20260906-0410.md`
**Source:** `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260905-2320.md`
**Source:** `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260906-0342.md`
**Source:** `docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md`
**Source:** `docs/audits/operator-findings-20260904-2255-writer-evidence-is-unreachable.md`
**Source:** `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330-verify-report-20260905-1840.md`
**Source:** `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300-verify-report-20260906-0200.md`
**Source:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-verify-report-20260906-0040.md`
**Source:** `docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md`
**Generated:** 2026-09-06 04:21:00 CEST
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `1f99533`

## Why this guide, and what rounds 5 and 6 already proved

Round 5 delivered the resolver, the wave launcher, the child-thread adapter, the self-capturing commit path
and the admission-before-launch rule, and its verification was admitted on the first attempt; round 6
repaired the one card that verification left `partial`. This guide is the boundary package the operator
asked for in three sentences — probes on Luna and a Sol → Astra rung (`D-11`), an unlimited number of rounds
(`D-12`), and "feed everything left, including everything left from the failures, into the next round" — plus
what the round-5 outcome review measured (`EFF-01`) and what round 4's verification left `partial` on a card
whose guide the phase machine now holds as a predecessor (`IMPL-4`).

Three rules the writers inherit from rounds 4–6, each paid for: **grep the readers before amending anything a
writer pinned** (`F-15`, `F-17`); **a socket fixture measures the resolved path and skips by name where no
admissible root fits** (`F-21`, the round-5 `IV-02`); and **no bar character inside a table cell's `Read how`**
— a raw bar splits the CommonMark row and `\|` reaches Python as a literal bar (`EFF-01`); every reading in
this guide is written with a tuple or an `any(...)`.

## Triage notes (Step 1)

Fourteen findings and three open target IVs (`…-2320.md#IV-01`, `#IV-02`, `…-0342.md#IV-01`) clear the `medium` filter; every one is carried by a card — the IVs as additional sources of `IMPL-1` and `IMPL-4`, whose subjects they share. No rejection and no `landed`
row is proposed: nothing here was done as a direct commit, and nothing is judged not worth doing. Round 4's
`IMPL-7` (`…-1330.md`) is not carded: its fourth DoD bullet reads an immutable guide's own text and is an
operator decision at `/guide-me`, recorded in the source report's `P2`.

### Recurrence (Step 1.7) — attempted cycles per subject, from the lineage

- **Probe routing and the Codex `high` rung (OP-01, OP-02).** Round 5, `…-1930.md#IMPL-1` (`verified`) carded
  the resolver, not the probe class or a promoted rung; the operator's words arrived during that round and were
  queued (`D-11`). **attempted = 0.**
- **The failing record set (OP-03).** `F-18` was recorded in round 4 as a procedure (read the record sets by
  hand); never carded. **attempted = 0.**
- **Socket fixtures (OP-04, `…-2320.md#IV-02`, `…-0342.md#IV-01`).** Round 5, `…-1930.md#IMPL-3` (`partial`) relocated one fixture and its verification found the class in the sibling module; round 6 repaired it (`verified`) and its verification measured the `$HOME` fallback. **attempted = 2, each ending with a fresh finding about the same subject — the gate fires.** The operator's answer is `D-12` and the instruction to feed every leftover into the next round: **ratified at attempted=2**; the gate fires again at 3.
- **The producing commit and the closing steps (OP-05, OP-08).** `F-22` in round 5; the closing half of a wave
  was scratch in rounds 4, 5 and 6; never carded. **attempted = 0.**
- **Admission before launch (OP-06).** Round 5, `…-1930.md#IMPL-5` (`verified`) wrote the rule; its published
  reading is unreadable (`EFF-01`) and the probe needs a record that does not exist yet. One converged cycle; this
  is its next attempt to count. **attempted = 0** for the probe form.
- **Child-thread evidence in the contract (OP-07).** Round 5, `…-1930.md#IMPL-3` delivered the adapter; no card
  owned the contract file. **attempted = 0.**
- **The audit gate (OP-09).** `…-1840.md#IV-01`, `stranded-work-recovery-verify-report-20260902-2052.md#IV-01`,
  `merged-review-v5-…-20260904-0527.md#IV-05` name it; no card was ever executed for it. **attempted = 0.**
- **The open-set triage (OP-10).** Never carded. **attempted = 0.**
- **The guard's effects-row cells (OP-11).** Never carded. **attempted = 0.**
- **The live daemon check (OP-12).** Round 4, `…-1330.md#IMPL-4` (`partial` on that bullet alone). **attempted = 1.**
- **A DoD bullet that pins a repository-global count (OP-14).** Round 1 (`…-2155.md#IMPL-1`, `partial` on its second pass) and round 2 (`…-2300.md#IMPL-1`, `partial` on its second pass) each paid for it once; never carded as a rule. **attempted = 0** for the rule itself.
- **A closure for a one-card finding that cannot converge (OP-13).** Measured by round 1's second-pass verifier on 2026-09-06; never carded. **attempted = 0.**

No subject reaches the gate's threshold (three attempted cycles, or two attempted cycles each ending with a
fresh finding).

### Paperwork spinning (Step 1.8)

Rounds 4, 5 and 6 changed tools, tests and product files for every subject above; no two consecutive cycles of
this lineage changed only lineage artifacts. The gate does not fire.

### Three hazards for the writers

1. **Pinned text.** `tests/test_lightweight_contract.py` pins the delegated grants (model tokens, sandbox per
   route) and both skills' admission sentence byte-for-byte; `tests/test_runtime_execution_contract.py` pins
   contract sentences as exact fragments and the `proceed` offsets over `start-impl/SKILL.md`;
   `tests/test_skill_behaviour.py` pins the mandatory-path byte maxima. Grep `tests/` for every phrase you change.
2. **Payload.** `start-impl/SKILL.md` sits 23 B under the 43,900 B target. A card that adds a sentence there
   must move material to an on-demand reference in the same change or fail the payload gate.
3. **Sockets.** Any new fixture that binds an `AF_UNIX` socket measures the resolved path against 104 bytes and
   skips by name where no admissible root fits; never a literal `/tmp`.

---

### IMPL-1: A probe is a task class with a tier, and its pair comes from the resolver, never from the recipe

**Source:** docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-01
**Source:** docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260905-2320.md#IV-01
**Source:** docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md#OP-01
**Severity/Priority:** high
**Workstream:** A — routing and the contract's prose
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_lightweight_contract.py`, `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 2887 tests in 692.5s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `9c889864dd442fd3a1795d88764487200cd9aaa9`

#### Context

`references/runtime-execution.md` `## Delegated execution` decides a probe's sandbox (`--sandbox read-only`) and
says nothing about its pair; `resolve_codex_pair('economy', 'default', catalogue)` already answers Luna at its
strongest accepted effort, but no recipe asks it, so this cycle's probes ran `gpt-5.4-mini`/`low` by habit
(E-05 of the source). The round-5 verification's `IV-01` measured the second half of the same gap: the eight grants give each routed
model one sandbox, so no model the table routes to can be launched `--sandbox read-only` (`grant_admits` → `False` for
Sol, Luna, Terra) — the very next conforming probe would prompt. Round 1's `…-2115.md#OP-01` is the same subject one round earlier — the grant matrix a delegated round needs — planned by a card whose DoD pinned the grant count of 2026-09-04 and can no longer converge (`…-0040.md#IV-01`); this card cites it so the finding closes on this round's verification, with a DoD that reads the matrix by rule (one grant per admitted value) rather than by count.

#### Reading at guide time

`python3 -c "import pathlib,re;r=pathlib.Path('references/runtime-execution.md').read_text();i=r.index('## Delegated execution');sec=r[i:i+6000];t=pathlib.Path('tools/launch_preconditions.py').read_text();print({'delegated_section_routes_probes_to_a_tier':any(re.search(r'probe[^.]{0,160}'+w,sec,re.I) for w in ('economy','tier')),'resolver_names_a_probe_class':'probe' in t.lower(),'control_section_found':len(sec)>1000})"` — run from the repository root.

Value at emission: ``{'delegated_section_routes_probes_to_a_tier': False, 'resolver_names_a_probe_class': False, 'control_section_found': True}``

#### What to do

1. In `## Delegated execution`'s task-class routing, one sentence: a probe — a question, a smoke turn, a
   child-thread check — is the `economy` class and resolves its pair through the resolver like any card; never a
   literal model in a recipe. Write the sentence beside the sandbox rule it completes.
2. `tools/launch_preconditions.py`: a `probe` task class (or the `economy` tier under a named probe route) that
   `resolve_codex_pair` accepts; `tools/codex_thread.py` and `tools/codex` take `--task-class probe` and resolve
   the pair from the live catalogue when no `--model` is given, pinning `--sandbox read-only`.
3. `.claude/settings.json`: a `read-only` grant for every routed model (Sol, Luna, Terra beside Astra) on both
   executables, one grant per admitted value as the contract says, each pinning its sandbox as the last token before
   `*`, no absolute path; the delegated-grant readers in `tests/test_lightweight_contract.py` pin the new shape and a
   test asserts `grant_admits` is `True` for a read-only launch of every routed model.
4. A test pins the resolved probe pair to the catalogue's Luna row over the fixture catalogue; a reader in
   `tests/test_runtime_execution_contract.py` pins the sentence.

#### Scope
- Files: `references/runtime-execution.md`, `tools/launch_preconditions.py`, `tools/codex_thread.py`, `tools/codex`, `.claude/settings.json`, `tests/test_launch_preconditions.py`, `tests/test_codex_thread.py`, `tests/test_lightweight_contract.py`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `delegated_section_routes_probes_to_a_tier: True` and `resolver_names_a_probe_class: True`, control unchanged
- [ ] A probe launched through `tools/codex_thread.py --task-class probe` without `--model` records the catalogue's Luna row at its strongest accepted effort in its launch context, asserted against the fake app-server
- [ ] `grant_admits` returns `True` for `--sandbox read-only` on every model the advisory table routes to, asserted in `tests/test_lightweight_contract.py`, and `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260905-2320.md#IV-01`'s own reading turns `True` for all four models
- [ ] `python3 -m unittest tests.test_launch_preconditions tests.test_codex_thread tests.test_lightweight_contract tests.test_runtime_execution_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A catalogue without Luna: the probe class resolves to the `economy` row's next rung by the resolver's own rule, or refuses `DELEGATED_PAIR_UNRESOLVED`; never a typed fallback.
- A probe given an explicit `--model` still passes `declare`'s comparison against the resolved pair; a disagreement refuses as today.

#### Test scenarios
- **Unit:** `resolve_codex_pair('probe', 'default', fixture)` → Luna at its strongest accepted effort; the probe form refuses a typed `--model` that disagrees with the resolved pair.
- **Integration:** the client's probe form against the fake app-server: `thread/start` carries the resolved pair and `read-only`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-4, IMPL-6, IMPL-12 (they extend `tools/codex_thread.py` after this card's argv change)

---

### IMPL-2: The Codex `high` row gains its promoted rung — Sol → Astra — and the resolver honours it

**Source:** docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-02
**Severity/Priority:** high
**Workstream:** A — routing and the contract's prose
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 2887 tests in 692.5s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `9c889864dd442fd3a1795d88764487200cd9aaa9`

#### Context

The advisory table's Claude `high` cell names two rungs (`Opus 5 … or Fable 5`) and the retry rule names Fable;
the Codex cell names one (`Sol at its strongest accepted effort`), so `resolve_codex_pair('high', 'promoted', …)`
refuses `DELEGATED_PAIR_UNRESOLVED` although `gpt-6-astra` accepts `ultra` (E-06, E-07 of the source). The
operator's words fix the rung: "promocja z Solą na Astrę", mirroring Opus → Fable.

#### Reading at guide time

`python3 -c "import pathlib,re;r=pathlib.Path('references/runtime-execution.md').read_text();rows=[l for l in r.splitlines() if l.startswith(chr(124)) and re.match(r'^. .high. .',l)];cells=[c.strip() for c in rows[0].split(chr(124))];codex=cells[3];print({'codex_high_row_names_a_promoted_rung':('→' in codex) or ('promoted' in codex),'codex_high_row_names_astra':'astra' in codex.lower(),'control_claude_row_names_two_rungs':'Fable' in cells[2],'control_row_found':bool(rows)})"` — run from the repository root.

Value at emission: ``{'codex_high_row_names_a_promoted_rung': False, 'codex_high_row_names_astra': False, 'control_claude_row_names_two_rungs': True, 'control_row_found': True}``

#### What to do

1. The Codex `high` cell reads `Sol at its strongest accepted effort → Astra at its strongest accepted effort
   (promoted)` in the `standard` row's ordered-arrow grammar; the retry rule's "next calibrated rung" for `high`
   names Astra.
2. `resolve_codex_pair('high', 'promoted', catalogue)` returns `('gpt-6-astra', <strongest accepted>)`; `declare`
   records `promoted` in `resolution_reason` exactly as it records `default`.
3. The resolver-to-table reader pins both rungs; a fixture-catalogue test asserts the promoted answer.

#### Scope
- Files: `references/runtime-execution.md`, `tools/launch_preconditions.py`, `tools/round_evidence.py`, `tests/test_launch_preconditions.py`, `tests/test_round_evidence.py`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `codex_high_row_names_a_promoted_rung: True` and `codex_high_row_names_astra: True`, both controls unchanged
- [ ] `resolve_codex_pair('high', 'promoted', fixture)` returns `('gpt-6-astra', 'ultra')` over a fixture catalogue where Astra accepts `ultra`, and refuses by name where Astra is absent
- [ ] `declare` writes `resolution_reason: promoted: gpt-6-astra/ultra from high/promoted` for a promoted launch, asserted in `tests/test_round_evidence.py`
- [ ] `python3 -m unittest tests.test_launch_preconditions tests.test_round_evidence tests.test_runtime_execution_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The `standard` row's arrows and Claude's cells are untouched; the reader that compares the resolver to the table must still pass on them.
- A catalogue exposing Sol but not Astra: `('high', 'promoted')` refuses by name, `('high', 'default')` still resolves.

#### Test scenarios
- **Unit:** the promoted answer over the fixture catalogue; the refusal without Astra; the reader over the edited table row → `[]`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-3: The whole-tree runner ends with the failing record set, and the quality gates say to diff it

**Source:** docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-03
**Severity/Priority:** medium
**Workstream:** C — the runner's record block
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 2887 tests in 692.5s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `9c889864dd442fd3a1795d88764487200cd9aaa9`

#### Context

Two modules are red by operator decision, so `(2 failed)` is the steady state and a new failing record inside
one of them changes nothing the runner prints (`F-18`: a wave-4 regression was invisible until the FAIL lines of
two logs were diffed by hand).

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('tools/concurrent_test_run.py').read_text();q=pathlib.Path('CLAUDE.md').read_text();g=q[q.index('## Quality gates'):][:9000];print({'runner_prints_a_failing_record_block':any(re.search(k+r'[^\n]{0,120}'+w,t) for k in ('FAIL','ERROR') for w in ('record','sorted')),'quality_gates_say_diff_the_record_block':('record set' in g) or ('record-set' in g),'control_runner_read':len(t)>1000})"` — run from the repository root.

Value at emission: ``{'runner_prints_a_failing_record_block': False, 'quality_gates_say_diff_the_record_block': False, 'control_runner_read': True}``

#### What to do

1. `tools/concurrent_test_run.py` ends its run with one block, after the `Ran N tests …` line: per failing
   module, the sorted `FAIL:`/`ERROR:` record names it collected from that module's output — stable, diffable,
   no timing.
2. A test in `tests/test_concurrent_test_run.py` drives the runner over a fixture with two red modules and asserts
   the block's exact text and order.
3. `CLAUDE.md` `## Quality gates`: one sentence — diff the record-set block against the previous integration
   commit's block; a count is not a reading.

#### Scope
- Files: `tools/concurrent_test_run.py`, `tests/test_concurrent_test_run.py`, `CLAUDE.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `runner_prints_a_failing_record_block: True` and `quality_gates_say_diff_the_record_block: True`, control unchanged
- [ ] The fixture run's stdout carries the block with both modules' record names in sorted order
- [ ] `python3 -m unittest tests.test_concurrent_test_run` exits 0; `python3 -m coverage report --include='tools/*' --fail-under=83` still exits 0 after the whole-tree run
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A green run prints an empty block with a fixed header, so a diff against a red run is one-sided, never absent.
- A module that produced no shard is still a refusal naming it; the block never replaces that refusal.

#### Test scenarios
- **Unit:** two red fixture modules → block text; zero red → empty block with header.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-4: A socket fixture binds inside the temporary root — a client socket override, both fixtures repaired, and the rule written where card authors read it

**Source:** docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-04
**Source:** docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260905-2320.md#IV-02
**Source:** docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260906-0342.md#IV-01
**Severity/Priority:** medium
**Workstream:** G — socket fixtures and the DoD rule
**Wave:** 3
**Reasoning tier:** high
**Test baseline:** `Ran 2887 tests in 692.5s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `9c889864dd442fd3a1795d88764487200cd9aaa9`

#### Context

`F-21`: a relocated fixture measured the unresolved path (103 B) while the client binds the resolved one (111 B on
macOS); the managed probe's contained temp root is longer still. `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260905-2320.md#IV-02`: `tests/test_codex_wave.py`'s
`WaveServer` binds `directory / "s"` under an unbounded temporary directory with no length check, so its two
multi-agent tests error `AF_UNIX path too long` inside a probe worktree. `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260906-0342.md#IV-01`: round 6's repair fell back to
`Path.home()`, so twelve tests create and remove `~/ct-XXXXXXXX` on every run, outside every temporary root. All three
fail for one reason: the client derives its socket path from `CODEX_HOME` with a fixed 46-byte suffix, so no macOS
temporary root fits — and nothing in `impl-guide/SKILL.md` Step 3 says what a socket fixture must measure.

#### Reading at guide time

`python3 -c "import pathlib,re;g=pathlib.Path('impl-guide/SKILL.md').read_text();w=pathlib.Path('references/scratch_workspace.py').read_text();print({'impl_guide_names_the_socket_fixture_rule':any(re.search(r'socket[^.]{0,220}'+k,g,re.I) for k in ('resolved','sun_path','103 bytes','104 bytes')),'scratch_workspace_documents_sun_path_under_the_contained_root':any(k in w for k in ('sun_path','103 bytes','104 bytes')),'control_impl_guide_read':len(g)>1000})"` — run from the repository root.

Value at emission: ``{'impl_guide_names_the_socket_fixture_rule': False, 'scratch_workspace_documents_sun_path_under_the_contained_root': False, 'control_impl_guide_read': True}``

#### What to do

1. `tools/codex_thread.py`: an explicit socket override — a `--socket <path>` argument and the `CODEX_APP_SERVER_SOCKET`
   environment variable, read before the path is derived from `CODEX_HOME`; the value is passed to `connect` as given,
   so a relative path stays relative; recorded in the launch context like every other coordinate; absent override →
   the `CODEX_HOME` derivation byte-identical to today (`tests/test_codex_thread.py` pins it).
2. `tests/test_codex_thread.py` and `tests/test_codex_wave.py`: each fixture creates its root with
   `tempfile.TemporaryDirectory()` under the default temporary root, `chdir`s into it for the test's duration (restored
   by `addCleanup`), binds the fake server on a **short relative path** and points the client at the same relative path
   through the override — `sun_path` counts the bytes passed, so the fixture fits under every temporary root; no
   `Path.home()`, no `/tmp`, no length-dependent skip; where an absolute path must be passed, measure its resolved length
   and skip by name as today.
3. `impl-guide/SKILL.md` Step 3: one sentence — a card whose fixture binds a Unix socket names, in its DoD, the bytes
   the kernel is handed against `sun_path` (104 bytes) and the managed probe's contained temp root; a relative path from a
   `chdir`-ed temporary directory is the shape that fits everywhere, and neither `/tmp` nor `$HOME` is a root.
4. `references/scratch_workspace.py`: beside `_CHILD_SANDBOX_PROFILE`, a docstring paragraph recording the measured
   lengths on this host (default root resolved 111 B with the 46-byte suffix; contained root ~190 B; `/tmp` denied by
   the profile; `$HOME` remapped inside a probe). A reader in `tests/test_skill_behaviour.py` pins the Step-3 sentence,
   `tests/test_scratch_workspace_contract.py` pins the paragraph.

#### Scope
- Files: `tools/codex_thread.py`, `tests/test_codex_thread.py`, `tests/test_codex_wave.py`, `impl-guide/SKILL.md`, `references/scratch_workspace.py`, `tests/test_skill_behaviour.py`, `tests/test_scratch_workspace_contract.py`
- New files: none
- Dependencies: IMPL-1, IMPL-12 (the same client file, finished in waves 1 and 2 — this card is the client's last writer)

#### Definition of Done
- [ ] The card's own reading returns `impl_guide_names_the_socket_fixture_rule: True` and `scratch_workspace_documents_sun_path_under_the_contained_root: True`, control unchanged
- [ ] `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260905-2320.md#IV-02`'s own reading: the named wave test ends `ok` under the long `TMPDIR`; `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260906-0342.md#IV-01`'s own readings: both end `ok`, the second with `HOME` set to the long root as well
- [ ] `grep -n "Path.home()" tests/test_codex_thread.py tests/test_codex_wave.py` and `grep -n "/tmp" tests/test_codex_thread.py tests/test_codex_wave.py` print nothing
- [ ] One managed probe over `tests.test_codex_wave.CodexWaveTests.test_two_agents_start_before_either_completes_and_keep_separate_artifacts` reports an empty baseline red set
- [ ] `python3 -m unittest tests.test_codex_thread tests.test_codex_wave tests.test_skill_behaviour tests.test_scratch_workspace_contract` exits 0 outside the sandbox
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A test that changes the working directory restores it in `addCleanup`, so a failing test cannot leave the process in a temporary directory.
- `IMPL-14` adds its own Step-3 sentence in the same agent; the two sentences are adjacent and each has its own reader.
- `IMPL-8` extends `tests/test_codex_wave.py` one wave later against this card's final text.

#### Test scenarios
- **Unit:** override relative → the client connects to the relative path; override absent → the `CODEX_HOME` path; both socket modules under a 200-byte `TMPDIR` → every test `ok`; the two readers over the skill and the profile → `[]`, and a defect naming the file when the sentence or paragraph is removed.

#### Dependencies
- Blocked by: IMPL-1, IMPL-12
- Blocks: IMPL-8 (shares `tests/test_codex_wave.py`)


### IMPL-5: The contract says where the producing commit is made, and `collect`'s refusal names the remedy

**Source:** docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-05
**Source:** docs/audits/operator-findings-20260904-2255-writer-evidence-is-unreachable.md#OP-01
**Severity/Priority:** medium
**Workstream:** A — routing and the contract's prose
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 2887 tests in 692.5s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `9c889864dd442fd3a1795d88764487200cd9aaa9`

#### Context

`F-22`: `collect` refused `writer … workspace closeout is not clean` because the single-writer integration had
built `W2` on `main` from the capture without a producing commit in the writer's worktree — the clean workspace
`collect` resolves `final_head` from. `### Generated round inputs` never says that step exists. Round 2's `…-2255.md#OP-01` — writer evidence a round can actually produce — is the same subject: its card delivered the barrier and cannot converge because one DoD bullet pins a repository-global count (`…-0200.md#IV-01`); this card cites it so the finding closes on this round's verification.

#### Reading at guide time

`python3 -c "import pathlib,re;r=pathlib.Path('references/runtime-execution.md').read_text();i=r.index('### Generated round inputs');sec=r[i:i+5000];t=pathlib.Path('tools/round_evidence.py').read_text();print({'generated_inputs_name_the_producing_commit_in_the_writer_workspace':any(re.search(r'producing commit[^.]{0,200}'+w,sec) for w in ('own workspace','writer.s workspace','worktree')),'collect_refusal_names_the_remedy':'make the producing commit' in t,'control_section_found':len(sec)>500})"` — run from the repository root.

Value at emission: ``{'generated_inputs_name_the_producing_commit_in_the_writer_workspace': False, 'collect_refusal_names_the_remedy': False, 'control_section_found': True}``

#### What to do

1. `### Generated round inputs`: one sentence — the writer's producing commit is made in the writer's own
   workspace from the captured bytes and cherry-picked onto the primary checkout; `collect` resolves `final_head`
   from that clean workspace.
2. `tools/round_evidence.py collect`: the `workspace closeout is not clean` refusal appends `— make the producing
   commit in the writer's workspace from the captured bytes, then re-capture`; a test in
   `tests/test_round_evidence.py` asserts the exact refusal text.
3. A reader in `tests/test_runtime_execution_contract.py` pins the sentence.

#### Scope
- Files: `references/runtime-execution.md`, `tools/round_evidence.py`, `tests/test_round_evidence.py`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `generated_inputs_name_the_producing_commit_in_the_writer_workspace: True` and `collect_refusal_names_the_remedy: True`, control unchanged
- [ ] `python3 -m unittest tests.test_round_evidence tests.test_runtime_execution_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The refusal keeps its first clause byte-identical (`tests/test_round_evidence.py` may pin it); only the remedy is appended.

#### Test scenarios
- **Unit:** a dirty writer capture → the refusal with the remedy; the reader over the section → `[]`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-6 (shares `tools/round_evidence.py`)

---

### IMPL-6: `admitted-state --probe` needs no verifier record, and both skills name it

**Source:** docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-06
**Severity/Priority:** medium
**Workstream:** B — the probe form and the listing mode
**Wave:** 2
**Reasoning tier:** high
**Gate reader:** `tests/test_lightweight_contract.py`
**Test baseline:** `Ran 2887 tests in 692.5s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `9c889864dd442fd3a1795d88764487200cd9aaa9`

#### Context

The rule round 5 wrote requires `admitted-state` to exit 0 before a verifier launches, but the command needs a
verifier native record that does not exist before the launch; this session borrowed round 4's transcript and
`protected_runtime_record.py --state` then read `writer joins at or after admission start` (E-11 of the source).
This card also carries `…-1922.md#OP-05`'s effect forward bar-free (`EFF-01`).

#### Reading at guide time

`python3 -c "import pathlib;t=pathlib.Path('tools/round_evidence.py').read_text();i=t.index('admitted-state');s=pathlib.Path('start-impl/SKILL.md').read_text();v=pathlib.Path('impl-verify/SKILL.md').read_text();print({'admitted_state_has_a_probe_form':'--probe' in t,'both_skills_name_the_probe_form':('admitted-state --probe' in s) and ('admitted-state --probe' in v),'both_skills_require_admission_before_launch':('Before any verifier launch' in s) and ('Before any verifier launch' in v),'control_subcommand_found':i>0})"` — run from the repository root.

Value at emission: ``{'admitted_state_has_a_probe_form': False, 'both_skills_name_the_probe_form': False, 'both_skills_require_admission_before_launch': True, 'control_subcommand_found': True}``

#### What to do

1. `tools/round_evidence.py admitted-state --probe`: derives the collection side only — writer union reaches
   `--head`, closeouts clean, admitted head equal — records `probe` as both owners and no verifier coordinates,
   and exits with the same refusal vocabulary as the full form; `--runtime`/`--native` are not required with it.
2. Both skills' pre-launch sentence names the probe form (`admitted-state --probe`) and keeps `Before any verifier
   launch` byte-identical in both; move material from `start-impl/SKILL.md` to an on-demand reference if the
   payload target requires it (23 B of headroom).
3. Tests cover accept and refuse; the reader in `tests/test_lightweight_contract.py` pins the amended sentence.

#### Scope
- Files: `tools/round_evidence.py`, `tests/test_round_evidence.py`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: IMPL-5 (same tool)

#### Definition of Done
- [ ] The card's own reading returns `admitted_state_has_a_probe_form: True`, `both_skills_name_the_probe_form: True`, `both_skills_require_admission_before_launch: True`, control unchanged
- [ ] `python3 tools/round_evidence.py admitted-state --probe --root . --collected <this round's head collection> --head <HEAD>` exits 0, and exits non-zero with the named refusal over a collection whose head is stale
- [ ] `python3 tools/skill_payload_budget.py` exits 0
- [ ] `python3 -m unittest tests.test_round_evidence tests.test_lightweight_contract tests.test_lifecycle_gate_dispatch` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The probe writes a state file marked `probe`; `protected_runtime_record.py --state` refuses it by name so it can never stand in for a verifier's admission.

#### Test scenarios
- **Unit:** accept over a fixture collection at its head; refuse over a stale head; the protected record refuses the probe state.

#### Dependencies
- Blocked by: IMPL-1, IMPL-5
- Blocks: IMPL-8 (shares `start-impl/SKILL.md`)

---

### IMPL-7: The contract binds a child thread's rollout to a writer row

**Source:** docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-07
**Source:** docs/audits/outcome-review-operator-findings-20260905-1922-delegation-routing-and-admission-coverage-20260906-0410.md#EFF-01
**Severity/Priority:** medium
**Workstream:** A — routing and the contract's prose
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 2887 tests in 692.5s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `9c889864dd442fd3a1795d88764487200cd9aaa9`

#### Context

Round 5's `IMPL-3` taught the adapter to read child rollouts by `parentThreadId`; `…-1922.md#OP-03`'s third key
`contract_binds_child_evidence` still reads `False` because no card owned `references/runtime-execution.md` for
that sentence (E-13 of the source); the round-6 outcome review measured the effect as class A (`…-0410.md#EFF-01`): the
contract still says child admission is owned by a resolver that owns its **eventual** admission — a sentence landed before
the binding — and names no `DELEGATED_CHILDREN_UNREADABLE` refusal anywhere under `references/`, `start-impl/` or
`impl-verify/`. Replace that clause; do not add a mechanism.

#### Reading at guide time

`python3 -c "import pathlib,re;p=pathlib.Path('tools/protected_runtime_record.py').read_text();r=pathlib.Path('references/runtime-execution.md').read_text();print({'adapter_reads_child_threads':any(k in p for k in ('subAgent','spawn_agent','parentThreadId')),'contract_documents_spawn_agent':'spawn_agent' in r,'contract_binds_child_evidence':any(re.search(r'child[^\n]{0,100}'+w,r) for w in ('rollout','evidence','record')),'control_adapter_read':len(p)>0})"` — run from the repository root.

Value at emission: ``{'adapter_reads_child_threads': True, 'contract_documents_spawn_agent': True, 'contract_binds_child_evidence': False, 'control_adapter_read': True}``

#### What to do

1. `## Delegated execution`: one sentence — a `multi_agent` child's rollout is a writer row with its own accepted
   pair, read by `parentThreadId` from the root, and a launch whose children cannot be read refuses
   `DELEGATED_CHILDREN_UNREADABLE`.
2. `delegated_execution_defects` in `tests/test_runtime_execution_contract.py` pins the sentence as one more
   clause.

#### Scope
- Files: `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `contract_binds_child_evidence: True`, the other three keys unchanged
- [ ] `delegated_execution_defects(references/runtime-execution.md)` returns `[]` and names the file when the sentence is removed
- [ ] `python3 -m unittest tests.test_runtime_execution_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The sentence sits inside `## Delegated execution`, within the 6,000-character window the reading scans.

#### Test scenarios
- **Unit:** the reader over the contract → `[]`; over a copy without the sentence → one defect.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-8: Closing a wave is one tool — producing commit, cherry-pick, capture, collect, gate, tier honouring

**Source:** docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-08
**Severity/Priority:** high
**Workstream:** H — closing a wave is code
**Wave:** 4
**Reasoning tier:** high
**Test baseline:** `Ran 2887 tests in 692.5s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `9c889864dd442fd3a1795d88764487200cd9aaa9`

#### Context

Rounds 4, 5 and 6 each rewrote the closing half of a wave in scratch (`integrate_*.sh`, `finish_*.sh`,
`build_w.py`); `F-22` is what one missing step in scratch cost. Round 5's `IMPL-2` made only the launch half code.

#### Reading at guide time

`python3 -c "import pathlib,re;w=pathlib.Path('tools/codex_wave.py').read_text() if pathlib.Path('tools/codex_wave.py').exists() else '';c=pathlib.Path('tools/round_close.py');cw=c.read_text() if c.exists() else '';print({'a_close_step_is_code':c.exists() or bool(re.search(r'add_parser\(\s*.close',w)),'closing_names_cherry_pick':bool(re.search(r'cherry.pick',w+cw)),'control_launcher_read':len(w)>1000})"` — run from the repository root.

Value at emission: ``{'a_close_step_is_code': False, 'closing_names_cherry_pick': False, 'control_launcher_read': True}``

#### What to do

1. `tools/codex_wave.py close --guide <guide> --wave <N> --base <SHA> --message-file <per-agent W message> …` (or
   a sibling `tools/round_close.py` with the same contract) performs, in order and refusing on the first failure:
   producing commit in each writer worktree from the captured bytes, tree-equality check, cherry-pick onto the
   primary checkout whose HEAD must equal the wave base, then — after the orchestrator's own `I` commit, as a
   second invocation `close --integration` — the integration capture on the last `W`, `collect` over N+1 captures,
   `worker_terminal_record.py`, and `tier_honouring.py report`. It commits nothing it is not told to commit,
   writes no state store, and prints the receipts' owners, heads and states.
2. Tests drive both invocations against a fixture repository with two writers and a fake collection.
3. `start-impl/SKILL.md` step 6 names the tool where it now lists the steps by hand; keep the payload under target
   by moving the hand-listed steps to `references/runtime-execution.md` `### Generated round inputs` if needed.

#### Scope
- Files: `tools/codex_wave.py`, `tests/test_codex_wave.py`, `start-impl/SKILL.md`, `references/runtime-execution.md`
- New files: `tools/round_close.py` (only if the sibling shape is chosen), `tests/test_round_close.py` (same)
- Dependencies: IMPL-4 (same test module), IMPL-6 (same skill file)

#### Definition of Done
- [ ] The card's own reading returns `a_close_step_is_code: True` and `closing_names_cherry_pick: True`, control unchanged
- [ ] A two-writer fixture round closes through the tool end to end in a test: two producing commits, two cherry-picks, one integration capture, `collect` with three receipts, wave gate exit 0
- [ ] `python3 tools/skill_payload_budget.py` exits 0
- [ ] `python3 -m unittest tests.test_codex_wave tests.test_round_evidence tests.test_worker_terminal_record` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A primary checkout whose HEAD is not the wave base refuses before any cherry-pick (`F-09`).
- A writer worktree that is already committed (a re-run) is accepted when its tree equals the captured bytes.

#### Test scenarios
- **Integration:** the fixture round; HEAD moved past the base → refusal naming `F-09`'s rule.

#### Dependencies
- Blocked by: IMPL-4, IMPL-6
- Blocks: nothing

---

### IMPL-9: The published release gate is green on `npm audit`, by upgrade first and exception only with a reason

**Source:** docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-09
**Source:** docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330-verify-report-20260905-1840.md#IV-01
**Source:** docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300-verify-report-20260906-0200.md#IV-02
**Severity/Priority:** medium
**Workstream:** E — the audit gate
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2887 tests in 692.5s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `9c889864dd442fd3a1795d88764487200cd9aaa9`

#### Context

`check-npm-audit.js` exits 1 with `UNAPPROVED_ADVISORY: advisory 1158506 in package qs` (transitive under
`firebase-tools@15.26.0`); the lockfile is unchanged since `1736ec0`, so the advisory database moved. Three open
findings name it and none was ever planned.

#### Reading at guide time

`cd design-prototype/tools && d="$(mktemp -d)" && set +e && npm audit --json > "$d/audit.raw.json" 2> "$d/audit.stderr.log"; printf '%d\n' $? > "$d/audit.status"; set -e && node quality/check-npm-audit.js "$d/audit.raw.json" --stderr "$d/audit.stderr.log" --exit-status "$d/audit.status" --normalized-output "$d/audit.normalized.json"; echo "policy check exit $?"` — run from the repository root with Node 22 first on `PATH` (`/usr/local/opt/node@22/bin`).

Value at emission: ``UNAPPROVED_ADVISORY: advisory 1158506 in package qs at node_modules/qs (severity: moderate, range: >=6.14.2 <=6.15.3) — audit read from /var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/tmp.TNuiwbnIIV/audit.raw.json (exit 1)``

#### What to do

1. Upgrade the dependency chain (`firebase-tools`, or its transitive `qs` through the lockfile) until `npm audit
   --json` carries no unapproved advisory and `npm run test`, `npm run test:coverage`, `npm run format:check`,
   `npm run lint` stay green under Node 22.
2. Only if the upgrade breaks a gate: a reviewed, dated entry in `quality/npm-audit-policy.json` `exceptions` with
   the advisory, the reason and a re-test date; the implementation report records which path was taken and why.
3. Keep the `uuid ^11.1.1` override until `npm ls uuid` is clean without it.

#### Scope
- Files: `design-prototype/tools/package.json`, `design-prototype/tools/package-lock.json`, `design-prototype/tools/quality/npm-audit-policy.json`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The published `npm audit` policy check exits 0 under Node 22 (`…-1840.md#IV-01`'s own reading)
- [ ] `npm run test`, `npm run test:coverage`, `npm run format:check`, `npm run lint` exit 0 under Node 22
- [ ] If an exception was recorded, it carries the advisory id, the reason and a re-test date, and the report names it
- [ ] Existing tests pass
- [ ] Linting / CI passes

#### Edge cases
- `npm audit fix --force` is not the upgrade: a major bump of `firebase-tools` is a deliberate choice recorded in the report.

#### Test scenarios
- **Integration:** the published block from `CLAUDE.md` `## Quality gates` run end to end under Node 22.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-10: One measured triage snapshot of every open ref older than September

**Source:** docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-10
**Severity/Priority:** medium
**Workstream:** F — the open-set triage snapshot
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 2887 tests in 692.5s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `9c889864dd442fd3a1795d88764487200cd9aaa9`

#### Context

The open set holds 183 refs, 60 of them emitted 2026-08-04…07 against guides since superseded; nothing measures
whether they are still live, so the count is read as debt and no `rejected` or `landed` decision can rest on it.

#### Reading at guide time

`python3 -c "import glob;paths=sorted(glob.glob('docs/audits/open-threads-*.md'));print({'open_threads_snapshots_dated_after_2026-09-05':len([p for p in paths if p.split('open-threads-')[1][:8]>'20260905']),'control_glob_read':True})"` — run from the repository root.

Value at emission: ``{'open_threads_snapshots_dated_after_2026-09-05': 0, 'control_glob_read': True}``

#### What to do

1. One read-only report `docs/audits/open-threads-YYYYMMDD-HHMM.md` in the `open-threads` skill's shape, listing
   every ref `finding_guard.py open` returns with an emission date before 2026-09-01: its state, severity, the
   subject path's presence and whether it changed since the emitting artifact's commit, the row's own `Read how`
   re-run where it has one (verbatim output), or the named reason it cannot be re-run.
2. It closes nothing, mints no identity, and proposes per-ref actions (`rejected` candidate, `landed` candidate
   with the commit that did the work, still live) for the operator.

#### Scope
- Files: none changed
- New files: `docs/audits/open-threads-YYYYMMDD-HHMM.md`
- Dependencies: none

#### Definition of Done
- [ ] The snapshot exists and covers 100% of the refs emitted before 2026-09-01 (count stated and equal to the guard's)
- [ ] Every row carries a re-run output or a named reason
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` exits 0 with the snapshot staged
- [ ] Existing tests pass
- [ ] Linting / CI passes

#### Edge cases
- A `Read how` that needs Node or a live daemon is reported as `not read` with the reason, never skipped silently.

#### Test scenarios
- **Manual:** the snapshot's ref count against `finding_guard.py open` filtered by date.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-11: The guard refuses an expected-effects row whose CommonMark cell count is not four

**Source:** docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-11
**Severity/Priority:** medium
**Workstream:** D — the guard's table cells
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_finding_guard.py`
**Test baseline:** `Ran 2887 tests in 692.5s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `9c889864dd442fd3a1795d88764487200cd9aaa9`

#### Context

`EFF-01` of the round-5 outcome review: four raw bar characters inside `…-1922.md#OP-05`'s `Read how` split the
CommonMark row, the published `Value at emission` reads a regex fragment, and `_parse_effects` accepted the
eight-cell row because it refuses only fewer than four cells and empty cells.

#### Reading at guide time

`python3 -c "import pathlib;t=pathlib.Path('references/finding_guard.py').read_text();i=t.index('def _parse_effects');sec=t[i:i+6000];print({'parse_effects_refuses_a_row_whose_cell_count_is_not_four':any(k in sec for k in ('literal bar','more than four','!= 4','exceeds four','not four','exactly four')),'control_function_found':i>0})"` — run from the repository root.

Value at emission: ``{'parse_effects_refuses_a_row_whose_cell_count_is_not_four': False, 'control_function_found': True}``

#### What to do

1. `_parse_effects` in `references/finding_guard.py` refuses a row whose cell count is not exactly four, naming
   the ref and the count (`literal bar` in the message), so the staged-role gate rejects the report before it is
   committed; existing committed reports are read as they are (the immutability guard forbids repair) — the
   refusal is prospective, scoped to rows in artifacts added after this card's commit, exactly as the proxy rule
   is.
2. A test in `tests/test_finding_guard.py` carries the `…-1922.md#OP-05` row shape as its fixture.
3. `references/review-lifecycle.md`'s admissibility rubric: one sentence — an alternation in a `Read how` is
   written without a bar (a character class, a tuple, an `any(...)`), never as `\|`, which reaches Python as a
   literal bar.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`, `references/review-lifecycle.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `parse_effects_refuses_a_row_whose_cell_count_is_not_four: True`, control unchanged
- [ ] The fixture row is refused by name; the committed `…-1922.md` still passes `finding_guard.py check` (prospective scope)
- [ ] `python3 -m unittest tests.test_finding_guard` exits 0; `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` still exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A bar inside a code span is still a bar to CommonMark's table parser; the reader counts rendered cells, never characters.

#### Test scenarios
- **Unit:** the fixture row → refusal naming the ref and `8 cells`; a four-cell row → accepted.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-13: A one-card finding whose card cannot converge gets a closure the checker re-derives

**Source:** docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-13
**Source:** docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-verify-report-20260906-0040.md#IV-01
**Severity/Priority:** medium
**Workstream:** D — the guard's table cells
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_finding_guard.py`
**Test baseline:** `Ran 2887 tests in 692.5s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `9c889864dd442fd3a1795d88764487200cd9aaa9`

#### Context

`…-2115.md#OP-01` is planned by one card whose first DoD point pins `codex_grants: 2`; rounds 2–5 legitimately
moved the reading to 4, so the card can never reach `verified`, and every decision word is refused: `rejected`
(an active guide plans it), `landed` (a card planned it), `discharged` (`_discharge_errors` needs two cited card
refs with one `verified`). The round-1 second-pass verifier measured the shape the vocabulary clause says needs
a measured failure before a new route is authorised; this card is that route, kept as narrow as the measurement.

#### Reading at guide time

`python3 -c "import pathlib;t=pathlib.Path('references/finding_guard.py').read_text();i=t.index('def _discharge_errors');r=pathlib.Path('references/review-lifecycle.md').read_text();print({'discharge_admits_a_one_card_finding_whose_card_cannot_converge':'_one_card_discharge' in t,'rubric_names_the_sole_planning_card_case':'sole planning card' in r,'control_function_found':i>0})"` — run from the repository root.

Value at emission: ``{'discharge_admits_a_one_card_finding_whose_card_cannot_converge': False, 'rubric_names_the_sole_planning_card_case': False, 'control_function_found': True}``

#### What to do

1. A helper `_one_card_discharge` beside `_discharge_errors` in `references/finding_guard.py` admits a
   `Convergence evidence` cell naming **one** card ref when the graph itself shows the finding has exactly one
   planning card and that card's latest recorded outcome is `partial` — the count and the outcome re-derived from
   the graph, never read from the row; every other shape keeps today's two-ref rule.
2. `references/review-lifecycle.md`: one rubric sentence naming the **sole planning card** case and forbidding it
   where a second card exists or where the sole card is `failed`, `blocked` or `not checked`.
3. A test in `tests/test_finding_guard.py` carries `…-2115.md#OP-01`'s shape: one card, `partial`, a one-ref
   decision row → accepted; the same row with a second card in the graph → refused by name.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`, `references/review-lifecycle.md`
- New files: none
- Dependencies: IMPL-11 (same files, same agent)

#### Definition of Done
- [ ] The card's own reading returns `discharge_admits_a_one_card_finding_whose_card_cannot_converge: True` and `rubric_names_the_sole_planning_card_case: True`, control unchanged
- [ ] The fixture decision row is accepted; the two-card variant is refused by name; `python3 references/finding_guard.py check --root . --base HEAD` still exits 0 on the committed tree
- [ ] `python3 -m unittest tests.test_finding_guard` exits 0; `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` still exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The card writes no decision row: `docs/audits/operator-decisions-*.md` for `…-2115.md#OP-01` is the operator's act at `/guide-me`, and `outcome-review` re-reads its `Value at decision` cell like any other.
- `IMPL-1` of this guide also cites `…-2115.md#OP-01`; if `IMPL-1` verifies first the finding closes through it and the decision row is never needed — the mechanism stays for the next one-card finding.

#### Test scenarios
- **Unit:** one card `partial` + one-ref row → `[]`; two cards → refusal naming the second card; sole card `failed` → refusal.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-14: A DoD bullet never pins a repository-global count, and a reader says so before the guide is committed

**Source:** docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-14
**Source:** docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300-verify-report-20260906-0200.md#IV-01
**Severity/Priority:** medium
**Workstream:** G — socket fixtures and the DoD rule
**Wave:** 3
**Reasoning tier:** high
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Test baseline:** `Ran 2887 tests in 692.5s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `9c889864dd442fd3a1795d88764487200cd9aaa9`

#### Context

Two second-pass verifications each failed one card on the same shape: round 1's `IMPL-1` pinned `codex_grants: 2`
and round 2's `IMPL-1` pinned `blocked_on_writer_owners: 9` — counts over populations later rounds legitimately
move (4 and 12 at HEAD), so correct work can never read `verified`. Nothing in `impl-guide/SKILL.md` Step 3
forbids the shape and no reader flags it while the guide is still editable.

#### Reading at guide time

`python3 -c "import pathlib,re;g=pathlib.Path('impl-guide/SKILL.md').read_text();t=pathlib.Path('tests/test_falsifiable_card_contract.py').read_text();print({'impl_guide_forbids_a_dod_bullet_pinning_a_repository_global_count':any(re.search(r'DoD[^.]{0,260}'+w,g,re.I) for w in ('repository-global count','repository-wide count','count no card can hold still','holds still')),'reader_class_exists':'class DoDBulletScopeTests' in t,'control_files_read':len(g)>1000 and len(t)>1000})"` — run from the repository root.

Value at emission: ``{'impl_guide_forbids_a_dod_bullet_pinning_a_repository_global_count': False, 'reader_class_exists': False, 'control_files_read': True}``

#### What to do

1. `impl-guide/SKILL.md` Step 3: one sentence — a DoD bullet measures the card's own files or states a rule; it
   never pins a repository-global count no card can hold still (a guard `open` count, a glob over every report,
   a grant total), because later rounds move it and the card can then never converge.
2. `tests/test_falsifiable_card_contract.py`: a class `DoDBulletScopeTests` whose reader, over a guide's text,
   flags a DoD bullet that pins an integer to a reading over a repository-wide population, using the two measured
   bullets as fixtures and a bullet over the card's own files as the negative control; declared with the
   `gate_scope` class the module already uses so the staged-guide gate runs it.

#### Scope
- Files: `impl-guide/SKILL.md`, `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: IMPL-4 (same skill file, same agent)

#### Definition of Done
- [ ] The card's own reading returns `impl_guide_forbids_a_dod_bullet_pinning_a_repository_global_count: True` and `reader_class_exists: True`, control unchanged
- [ ] `python3 -m unittest tests.test_falsifiable_card_contract.DoDBulletScopeTests` exits 0, with the two measured bullets flagged and the own-files bullet accepted
- [ ] `python3 tools/skill_payload_budget.py` exits 0
- [ ] `python3 -m unittest tests.test_falsifiable_card_contract tests.test_skill_behaviour` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The reader is prospective: it runs over staged guides, never over the committed guides of rounds 1–2, which stay as they are.
- `impl-guide/SKILL.md` is not near its payload target; `IMPL-4` adds its sentence to the same Step in the same agent.

#### Test scenarios
- **Unit:** the round-1 and round-2 bullets → flagged by name; a bullet over the card's own module → accepted.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-12: The client lists threads read-only, and round 4's live daemon check is recorded

**Source:** docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-12
**Source:** docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md#OP-04
**Severity/Priority:** medium
**Workstream:** B — the probe form and the listing mode
**Wave:** 2
**Reasoning tier:** high
**Test baseline:** `Ran 2887 tests in 692.5s across 59 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `9c889864dd442fd3a1795d88764487200cd9aaa9`

#### Context

Round 4's `IMPL-4` is `partial` on one bullet — a real read-only `initialize` → `initialized` → `thread/list
{"sourceKinds":["exec"]}` recorded in the implementation report with each row's `status: notLoaded` — and its
guide is a frozen predecessor of the phase machine, so the finding closes through this card.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('tools/codex_thread.py').read_text();print({'client_has_a_read_only_thread_listing_mode':bool(re.search(r'add_argument\(\s*.--list-threads',t)),'listing_reads_status_notLoaded':'notLoaded' in t,'control_client_read':len(t)>1000})"` — run from the repository root.

Value at emission: ``{'client_has_a_read_only_thread_listing_mode': False, 'listing_reads_status_notLoaded': False, 'control_client_read': True}``

#### What to do

1. `tools/codex_thread.py --list-threads <sourceKind>[,<sourceKind>]`: connects, `initialize` → `initialized` →
   `thread/list` with the given source kinds, prints one line per row with `id`, `sourceKind`, `status.type`,
   `path`, starts no turn, pins `--sandbox read-only` and records its launch context like every mode.
2. Tests drive the mode against the fake app-server (rows with `status: notLoaded`, an empty list, a refused
   `initialize`).
3. The orchestrator runs the mode live over `exec` and records the output in this round's implementation report —
   the card's DoD, not the writer's job.

#### Scope
- Files: `tools/codex_thread.py`, `tests/test_codex_thread.py`
- New files: none
- Dependencies: IMPL-1 (argv change in the same client)

#### Definition of Done
- [ ] The card's own reading returns `client_has_a_read_only_thread_listing_mode: True` and `listing_reads_status_notLoaded: True`, control unchanged
- [ ] The implementation report records one live `--list-threads exec` run with this cycle's exec threads and their `status`
- [ ] `python3 -m unittest tests.test_codex_thread` exits 0 outside the sandbox
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The listing never starts a thread; a daemon that is not running refuses by name as the client already does.

#### Test scenarios
- **Unit:** three fake rows → three lines with `notLoaded`; `initialize` error → named refusal, no `thread/list` sent.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-4 (the socket override lands in the client this card extends)

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Probe task class resolved through the resolver | IMPL-1 | `tools/launch_preconditions.py`, `tools/codex_thread.py` | every probe recipe; IMPL-12 |
| Promoted rung for Codex `high` | IMPL-2 | `references/runtime-execution.md`, `tools/launch_preconditions.py` | `declare`, the retry rule |
| Failing record-set block | IMPL-3 | `tools/concurrent_test_run.py` | `CLAUDE.md` quality gates |
| `admitted-state --probe` | IMPL-6 | `tools/round_evidence.py` | both skills' pre-launch step |
| One-tool wave close | IMPL-8 | `tools/codex_wave.py` | `start-impl` step 6 |
| Client socket override | IMPL-4 | `tools/codex_thread.py` | both socket fixtures; any launcher targeting a specific daemon socket |
| Effects-row cell-count refusal | IMPL-11 | `references/finding_guard.py` | every staged-role gate |
| One-card discharge re-derived from the graph | IMPL-13 | `references/finding_guard.py` | operator decision rows |
| DoD-bullet scope reader | IMPL-14 | `tests/test_falsifiable_card_contract.py` | every staged guide |

**Note:** Cards that CREATE patterns must be implemented BEFORE cards that USE them. The execution plan below reflects this.

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and
dependencies first; split by tier/profile only when the launch call requires it. All waves remain
inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That
attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent
owns its listed files, and no agent line carries a tier range.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: routing and the contract's prose** — IMPL-1, IMPL-2, IMPL-5, IMPL-7 — files: `references/runtime-execution.md`, `tools/launch_preconditions.py`, `tools/codex_thread.py`, `tools/codex`, `.claude/settings.json`, `tools/round_evidence.py`, `tests/test_launch_preconditions.py`, `tests/test_codex_thread.py`, `tests/test_round_evidence.py`, `tests/test_lightweight_contract.py`, `tests/test_runtime_execution_contract.py` — complexity: L — reasoning: high
- **Agent 2 — Workstream C: the runner's record block** — IMPL-3 — files: `tools/concurrent_test_run.py`, `tests/test_concurrent_test_run.py`, `CLAUDE.md` — complexity: M — reasoning: standard
- **Agent 3 — Workstream D: the guard's table cells** — IMPL-11, IMPL-13 — files: `references/finding_guard.py`, `tests/test_finding_guard.py`, `references/review-lifecycle.md` — complexity: M — reasoning: high
- **Agent 4 — Workstream E: the audit gate** — IMPL-9 — files: `design-prototype/tools/package.json`, `design-prototype/tools/package-lock.json`, `design-prototype/tools/quality/npm-audit-policy.json` — complexity: M — reasoning: high
- **Agent 5 — Workstream F: the open-set triage snapshot** — IMPL-10 — files: `docs/audits/open-threads-YYYYMMDD-HHMM.md` — complexity: M — reasoning: standard

### Guide execution wave 2 (sequential; after wave 1)
- Relation forced by: file ownership — `IMPL-6` and `IMPL-12` extend `tools/round_evidence.py` and `tools/codex_thread.py`, which `IMPL-1`, `IMPL-2` and `IMPL-5` rewrite in wave 1.
- **Agent 6 — Workstream B: the probe form and the listing mode** — IMPL-6, IMPL-12 — requires: Workstream A — files: `tools/round_evidence.py`, `tools/codex_thread.py`, `tests/test_round_evidence.py`, `tests/test_codex_thread.py`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `tests/test_lightweight_contract.py` — complexity: L — reasoning: high

### Guide execution wave 3 (sequential; after wave 2)
- Relation forced by: file ownership — `IMPL-4` is the last writer of `tools/codex_thread.py` and `tests/test_codex_thread.py` after `IMPL-1` (wave 1) and `IMPL-12` (wave 2); `IMPL-4` and `IMPL-14` share `impl-guide/SKILL.md`, so one agent.
- **Agent 7 — Workstream G: socket fixtures and the DoD rule** — IMPL-4, IMPL-14 — requires: Workstream A, Workstream B — files: `tools/codex_thread.py`, `tests/test_codex_thread.py`, `tests/test_codex_wave.py`, `impl-guide/SKILL.md`, `references/scratch_workspace.py`, `tests/test_skill_behaviour.py`, `tests/test_scratch_workspace_contract.py`, `tests/test_falsifiable_card_contract.py` — complexity: L — reasoning: high

### Guide execution wave 4 (sequential; after wave 3)
- Relation forced by: file ownership — `IMPL-8` shares `tests/test_codex_wave.py` with `IMPL-4` (wave 3) and `start-impl/SKILL.md` with `IMPL-6` (wave 2); dependency — the close tool consumes the probe form and the client's final argv.
- **Agent 8 — Workstream H: closing a wave is code** — IMPL-8 — requires: Workstream B, Workstream G — files: `tools/codex_wave.py`, `tests/test_codex_wave.py`, `start-impl/SKILL.md`, `references/runtime-execution.md` — complexity: L — reasoning: high

### Integration (after the last wave) — the integration writer
- Re-record the context budget (`python3 <resolved-toolkit>/tools/context_budget_rerecord.py apply`, then `check`), run `./install.sh`, take the whole-tree verdict and diff its record-set block against the previous integration commit's, run the live `--list-threads exec` reading for `IMPL-12` and record it in the implementation report, and close each wave through the delivered tool once `IMPL-8` has landed (waves before it close as round 6 did).

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 5 | 9 | L | high, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 2 | L | high | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 2 | L | high | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 4 | 1 | 1 | L | high | default | wave 3 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The three lane cells are the target repository's own declaration, read rather than invented:
`references/gate-depth.md` admits no gate point below `full` for this repository, so both shallower
lanes record `full` with that reason, and the full lane is the published runner.

## Handoff
- Source: `docs/audits/operator-findings-20260906-0418-boundary-package.md`
- Scope: `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-01`, `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260905-2320.md#IV-01`, `docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md#OP-01`, `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-02`, `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-03`, `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-04`, `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260905-2320.md#IV-02`, `docs/impl-guides/operator-findings-20260905-1922-delegation-routing-and-admission-coverage-impl-guide-20260905-1930-verify-report-20260906-0342.md#IV-01`, `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-05`, `docs/audits/operator-findings-20260904-2255-writer-evidence-is-unreachable.md#OP-01`, `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-06`, `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-07`, `docs/audits/outcome-review-operator-findings-20260905-1922-delegation-routing-and-admission-coverage-20260906-0410.md#EFF-01`, `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-08`, `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-09`, `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330-verify-report-20260905-1840.md#IV-01`, `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300-verify-report-20260906-0200.md#IV-02`, `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-10`, `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-11`, `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-13`, `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-verify-report-20260906-0040.md#IV-01`, `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-14`, `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300-verify-report-20260906-0200.md#IV-01`, `docs/audits/operator-findings-20260906-0418-boundary-package.md#OP-12`, `docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md#OP-04`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260906-0418-boundary-package-impl-guide-20260906-0421.md`
