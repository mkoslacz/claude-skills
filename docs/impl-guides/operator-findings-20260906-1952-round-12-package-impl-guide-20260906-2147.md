*plumbrule v13.0.0*

# Implementation guide — the round-12 package: the close chain as a tool, agent lines from cards, wall clocks in briefs, the restarted agent, the module split, a reading reads its subject, evidence retained, CLAUDE.md's stale paragraph, test levels — and every open IV of this cycle plus every September finding at or above medium

**Toolkit version:** 13.0.0
**Source:** `docs/audits/operator-findings-20260906-1952-round-12-package.md`
**Source:** `docs/audits/operator-findings-20260902-1930-pre-admission-recovery-unreachable.md`
**Source:** `docs/audits/operator-findings-20260903-1208-wave-evidence-is-ephemeral.md`
**Source:** `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md`
**Source:** `docs/audits/operator-findings-20260904-1925-loop-state-lives-outside-the-repository.md`
**Source:** `docs/audits/pragmatic-review-report-v2.md`
**Source:** `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md`
**Source:** `docs/audits/operator-findings-20260901-0751-learning-ingest.md`
**Source:** `docs/audits/operator-findings-20260903-1225-flow-speed-receipt-owed.md`
**Source:** `docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md`
**Source:** `docs/audits/operator-findings-20260904-1619-payload-target-blocks-work.md`
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md`
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551.md`
**Source:** `docs/audits/operator-findings-20260904-1913-verifiers-have-no-cost-rule.md`
**Source:** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md`
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md`
**Source:** `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805-verify-report-20260904-1855.md`
**Source:** `docs/impl-guides/stranded-work-recovery-verify-report-20260902-2052.md`
**Source:** `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md`
**Source:** `docs/audits/operator-findings-20260901-1850-wave-axis-and-per-card-tier.md`
**Source:** `docs/audits/operator-findings-20260902-1733-chain-head-filename-proxy.md`
**Source:** `docs/audits/operator-findings-20260902-1740-empty-probe-table-prose-claim.md`
**Source:** `docs/audits/operator-findings-20260902-2132-wave-composition.md`
**Source:** `docs/audits/operator-findings-20260902-2138-card-subset-reader-gaps.md`
**Source:** `docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md`
**Source:** `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md`
**Source:** `docs/audits/operator-findings-20260904-1952-delegation-has-no-role-split.md`
**Source:** `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300-verify-report-20260906-0200.md`
**Source:** `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md`
**Generated:** 2026-09-06 21:47:00 CEST
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `17a71aa`

## Why this guide

The operator's two instructions of 2026-09-06 (16:40, 17:20) fix this round's scope: every open `IV` this cycle's rounds emitted, every open September finding at or above `medium`, the walkthrough's leftovers, and the eight gaps the session named about its own flow plus `IMPL-20`'s undone step — ten findings in `docs/audits/operator-findings-20260906-1952-round-12-package.md`. 78 cards, 21 agents, 5 waves; every agent line is the union of its cards' files (this guide applies its own `IMPL-2` by hand), every reading below was executed at `17a71aa`, and the split of the two heaviest modules (`IMPL-5`) runs last so it moves final text. Wave agents run only the modules their cards name (`D-17`, round 10 `IMPL-1`); the whole tree runs once, at the result commit.

## Triage notes (Step 1)

78 refs clear the `medium` filter or are this cycle's own `IV` rows (the two `low` cycle IVs are in by the operator's word). Every one becomes a card; no rejection and no `landed` row is proposed. The 58 August `IV` rows and 7 pre-cycle September `IV` rows at `low` are outside the scope by the 17:20 clarification and stay open in their reports. A card whose ref's reading already returns its target at the base commit is a **record-only card**: its writer records the reading in the README its agent owns, and the verifier closes the ref on that reading (round 10 `IMPL-13`, `IMPL-16`, `IMPL-17` were closed this way).

### Recurrence (Step 1.7) — attempted cycles per subject, from the lineage

- **The ten boundary findings (OP-01..OP-10).** Never carded; `OP-09` is the third step of round 10's `IMPL-20`, which converged its own card. **attempted = 0** each.
- **`docs/audits/operator-findings-20260901-0751-learning-ingest.md`** — `OP-04`, `OP-02`, `OP-03`: a source finding never carded. **attempted = 0**.
- **`docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md`** — `OP-10`: a source finding never carded. **attempted = 0**.
- **`docs/audits/operator-findings-20260901-1850-wave-axis-and-per-card-tier.md`** — `OP-01`: a source finding never carded. **attempted = 0**.
- **`docs/audits/operator-findings-20260902-1733-chain-head-filename-proxy.md`** — `OP-01`: a source finding never carded. **attempted = 0**.
- **`docs/audits/operator-findings-20260902-1740-empty-probe-table-prose-claim.md`** — `OP-01`: a source finding never carded. **attempted = 0**.
- **`docs/audits/operator-findings-20260902-1930-pre-admission-recovery-unreachable.md`** — `OP-01`: a source finding never carded. **attempted = 0**.
- **`docs/audits/operator-findings-20260902-2132-wave-composition.md`** — `OP-01`, `OP-02`: a source finding never carded. **attempted = 0**.
- **`docs/audits/operator-findings-20260902-2138-card-subset-reader-gaps.md`** — `OP-03`, `OP-04`, `OP-05`: a source finding never carded. **attempted = 0**.
- **`docs/audits/operator-findings-20260903-1208-wave-evidence-is-ephemeral.md`** — `OP-02`, `OP-01`: a source finding never carded. **attempted = 0**.
- **`docs/audits/operator-findings-20260903-1225-flow-speed-receipt-owed.md`** — `OP-01`, `OP-02`: a source finding never carded. **attempted = 0**.
- **`docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md`** — `OP-01`, `OP-02`: a source finding never carded. **attempted = 0**.
- **`docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md`** — `OP-01`: a source finding never carded. **attempted = 0**.
- **`docs/audits/operator-findings-20260904-1619-payload-target-blocks-work.md`** — `OP-01`, `OP-02`: a source finding never carded. **attempted = 0**.
- **`docs/audits/operator-findings-20260904-1913-verifiers-have-no-cost-rule.md`** — `OP-02`, `OP-01`: a source finding never carded. **attempted = 0**.
- **`docs/audits/operator-findings-20260904-1925-loop-state-lives-outside-the-repository.md`** — `OP-01`, `OP-02`: a source finding never carded. **attempted = 0**.
- **`docs/audits/operator-findings-20260904-1952-delegation-has-no-role-split.md`** — `OP-01`: a source finding never carded. **attempted = 0**.
- **`docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md`** — `OP-03`: a source finding never carded. **attempted = 0**.
- **`docs/audits/pragmatic-review-report-v2.md`** — `CR-05`, `CR-01`, `CR-02`, `CR-03`: a source finding never carded. **attempted = 0**.
- **`docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551.md`** — `IV-02`: an IV row of a verification at chain depth 1, so the subject has 1 attempted cycle(s) under earlier identities. **attempted = 1**.
- **`docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md`** — `IV-11`: an IV row of a verification at chain depth 1, so the subject has 1 attempted cycle(s) under earlier identities. **attempted = 1**.
- **`docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md`** — `IV-02`, `IV-03`, `IV-05`, `IV-01`, `IV-04`: an IV row of a verification at chain depth 1, so the subject has 1 attempted cycle(s) under earlier identities. **attempted = 1**.
- **`docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md`** — `IV-03`, `IV-04`, `IV-06`, `IV-08`, `IV-01`, `IV-07`, `IV-02`, `IV-05`, `IV-09`: an IV row of a verification at chain depth 1, so the subject has 1 attempted cycle(s) under earlier identities. **attempted = 1**.
- **`docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md`** — `IV-02`, `IV-03`, `IV-01`: an IV row of a verification at chain depth 1, so the subject has 1 attempted cycle(s) under earlier identities. **attempted = 1**.
- **`docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md`** — `IV-02`, `IV-03`, `IV-04`, `IV-08`, `IV-05`, `IV-06`, `IV-01`, `IV-07`: an IV row of a verification at chain depth 1, so the subject has 1 attempted cycle(s) under earlier identities. **attempted = 1**.
- **`docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805-verify-report-20260904-1855.md`** — `IV-01`, `IV-02`: an IV row of a verification at chain depth 1, so the subject has 1 attempted cycle(s) under earlier identities. **attempted = 1**.
- **`docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300-verify-report-20260906-0200.md`** — `IV-01`: an IV row of a verification at chain depth 1, so the subject has 1 attempted cycle(s) under earlier identities. **attempted = 1**.
- **`docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md`** — `IV-01`, `IV-02`, `IV-03`, `IV-04`, `IV-05`: an IV row of a verification at chain depth 1, so the subject has 1 attempted cycle(s) under earlier identities. **attempted = 1**.
- **`docs/impl-guides/stranded-work-recovery-verify-report-20260902-2052.md`** — `IV-01`: an IV row of a verification at chain depth 1, so the subject has 1 attempted cycle(s) under earlier identities. **attempted = 1**.

Derivation: an `IV` row's subject was carded, executed and recorded at least once by construction (the verification that emitted it recorded that card's outcome), so its attempted count is the chain depth of the report that emitted it — one per `-verify-report-` segment. A source finding (`OP`, `CR`, `EFF`) that no guide carded counts zero. The operator's "do skutku" (16:40) is the ratification for every subject at two or more; it is recorded per subject above and holds until a count grows.

### Tier (D-15)

Every card is `standard` except `IMPL-1` and `IMPL-7`, whose agent runs `high` for the written architectural reason `D-15` admits: `tools/round_close.py` is a new tool that drives Git, the staged-role dispatcher, the ledger and the phase machine from generated inputs and refuses on the first failing step — the shape whose defects cost this cycle five failures — and its evidence-retention step (`IMPL-7`) is the same tool. No other card is promoted; a repeat after a recorded `failed`/`partial` takes the contract's next rung.

### Paperwork spinning (Step 1.8)

Not derived per subject for the 68 cited refs: the gate reads the *what changed* half of a lineage line, and the lines above are derived from chain depth alone. The operator's instruction of 16:40 answers both gates for every subject here — attempt it — and this guide records that answer as the blanket ratification it is, rather than deriving a count it would then override.

### Hazards for the writers

1. **Mandatory-path files.** `start-impl/SKILL.md` (42,497 B against 43,900), `impl-guide/SKILL.md`, `references/runtime-execution.md`, `references/review-lifecycle.md` and `references/worker-execution-protocol.md` are on the mandatory path; the context-budget re-record is the integration writer's step. Add sentences, never paragraphs, to the two skills.
2. **The `proceed` anchor tuple** in `tests/test_runtime_execution_contract.py` moves with any addition to `references/runtime-execution.md` before its anchor line; the agent that edits both re-derives it once, after its edits.
3. **Table cells.** No raw bar inside a Markdown table cell; alternations are tuples in code and words in prose.
4. **Targeted tests only.** Run the modules the card names and the modules the change reaches; never the whole suite. Modules above 200 s on this host (`tests.test_report_content_contract`, `tests.test_finding_guard`, `tests.test_runtime_execution_contract`, `tests.test_falsifiable_card_contract`, `tests.test_skill_behaviour`) go to the background with one blocking wait on a completion marker.
5. **A restarted agent** reads its worktree (`git status --short`, its own worker report) before it works — this guide's `IMPL-4`, applied by the brief before the protocol carries it.

---

### IMPL-1: The orchestrator's close of a round is one tool, `tools/round_close.py`, driven by a fixture

**Source:** docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-01
**Severity/Priority:** medium
**Workstream:** A — the close tool and evidence retention
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_round_close.py`
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

Every round of this cycle closed through scratch scripts rewritten per round — integrate the wave (cherry-pick the writers, commit the integrator with its capture), render the implementation report from a facts file, append the stage row, compute the ledger observation with its digest and its left/entered lists, and replay the phase machine. Five failures in one day (`F-19`, `F-22`, `F-32`, two reset commits, three refused report attempts) were shell chains whose exit nobody read, a stale capture file and a missing message file. `tools/codex_wave.py close` already owns the writer half; the orchestrator half has no tool.

#### Reading at guide time

`python3 -c "import pathlib;p=pathlib.Path('tools/round_close.py');s=pathlib.Path('start-impl/SKILL.md').read_text();print({'round_close_tool_exists':p.exists(),'start_impl_names_the_round_close_tool':'round_close.py' in s,'control_wave_close_tool_exists':pathlib.Path('tools/codex_wave.py').exists()})"` — run from the repository root.

Value at emission: ``{'round_close_tool_exists': False, 'start_impl_names_the_round_close_tool': False, 'control_wave_close_tool_exists': True}``

#### What to do

1. `tools/round_close.py` with subcommands the round's inputs drive: `integrate` (cherry-pick the writers' producing commits in order, commit the integrator's staged bytes with the message file, take the integration capture through `tools/round_evidence.py capture`, refuse on any non-zero exit), `report` (render the implementation report from a JSON facts file into the template `start-impl/SKILL.md` publishes, then stage it by exact path and run `tools/lifecycle_gate_dispatch.py --execute --then-commit` for it), `stage-row` (append the stage-table row), `observe` (the ledger `O(n)` row: `finding_guard.py open` digest of sorted refs, left/entered lists against the previous observation, written to the ledger register) and `replay` (rehydrate the phase machine over the registers and print the admission) — each reads every subprocess exit status and stops at the first failure with the step named.
2. Never a shell chain: every step is its own `subprocess.run` with `check` semantics; the tool commits nothing when a gate refused.
3. `references/runtime-execution.md` `### Generated round inputs` lists its subcommands in order after the wave gate (the one `start-impl/SKILL.md` sentence naming the tool is `IMPL-3`'s edit, same wave, because that card owns the skill file).
4. `tests/test_round_close.py` drives `integrate` and `observe` over a two-writer fixture repository and asserts the refusal on a failing step; a reader pins the contract sentence.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close.py`, `references/runtime-execution.md`
- New files: `tools/round_close.py`, `tests/test_round_close.py`
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `round_close_tool_exists: True` (its second key, `start_impl_names_the_round_close_tool`, is `IMPL-3`'s sentence in the same wave and turns `True` at the round's integration), control unchanged
- [ ] `python3 -m unittest tests.test_round_close tests.test_runtime_execution_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A step that already happened (the integrator commit exists, the row is present) is reported as done and skipped, never repeated.
- `report` refuses when the facts file names a card the guide does not carry.

#### Test scenarios
- **Unit:** two-writer fixture → integrated in order with one capture each; a failing gate → no commit, the step named; `observe` over two open sets → correct left/entered lists and digest.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-2: An agent line is the union of its cards' files, and the plan reader refuses one that omits a card's path

**Source:** docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-02
**Severity/Priority:** medium
**Workstream:** B — the planner's agent lines, the brief's wall clocks and the restarted agent
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

Round 10's Agent 9 line omitted `docs/cycle-state/worker-reports/README-round10-iv09-1301.md`, the file `IMPL-12`'s Scope names, so `collect` refused a correct writer as `changed outside guide ownership` and the wave closed in the blocked form (`F-34`) — the third shape of `F-27`. Step 4 of `impl-guide/SKILL.md` says how to pack agents but not that a line's files are derived from its cards.

#### Reading at guide time

`python3 -c "import pathlib,re;g=pathlib.Path('impl-guide/SKILL.md').read_text();ts=list(pathlib.Path('tests').glob('test_*.py'));print({'impl_guide_derives_agent_lines_from_cards':bool(re.search(r'agent line[^.]{0,200}union of[^.]{0,80}cards',g,re.I)),'a_reader_checks_agent_lines_cover_card_files':any(re.search(r'def test_[a-z_]*agent_line[a-z_]*cover',p.read_text()) for p in ts),'control_skill_read':len(g)>30000})"` — run from the repository root.

Value at emission: ``{'impl_guide_derives_agent_lines_from_cards': False, 'a_reader_checks_agent_lines_cover_card_files': False, 'control_skill_read': True}``

#### What to do

1. `impl-guide/SKILL.md` Step 4, one sentence: an agent line's `files:` is the union of its cards' `- Files:` and `- New files:` entries, a trailing-slash directory admitted as a prefix; a line naming fewer is a plan defect.
2. `tests/test_runtime_execution_contract.py`: the guide-plan reader adds `agent_line_omits_card_path` naming the card and the path; the round-10 guide (`docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md`) is the fixture it must flag and the ceiling mapping records that one defect for it.

#### Scope
- Files: `impl-guide/SKILL.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `impl_guide_derives_agent_lines_from_cards: True` and `a_reader_checks_agent_lines_cover_card_files: True`, control unchanged
- [ ] `python3 -m unittest tests.test_runtime_execution_contract` exits 0
- [ ] `python3 tools/skill_payload_budget.py` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A card whose `- Files:` names a directory with a trailing slash is covered by an agent line naming that directory or any of its files' common prefix.
- `- New files: none` adds nothing.

#### Test scenarios
- **Unit:** the round-10 guide → one defect naming `IMPL-12` and the README path; this guide → none.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-3: A brief carries the measured seconds of every module the card runs, and the guide's baseline names them

**Source:** docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-03
**Severity/Priority:** medium
**Workstream:** B — the planner's agent lines, the brief's wall clocks and the restarted agent
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_lightweight_contract.py`
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

The brief's host-facts bullet names "mandated-gate wall clocks" by category; nothing puts a number beside a module. Round 10's Agent 2 ran `tests.test_report_content_contract` (624 s on this host) in the foreground, hit the harness bound at 24 minutes and was restarted from the brief (`F-33`). The runner prints per-module seconds on every whole-tree run and nobody carries them forward.

#### Reading at guide time

`python3 -c "import pathlib,re;s=pathlib.Path('start-impl/SKILL.md').read_text();g=pathlib.Path('impl-guide/SKILL.md').read_text();print({'brief_carries_measured_module_wall_clocks':bool(re.search(r'wall clock[^.]{0,200}modules?[^.]{0,120}measured',s,re.I)),'guide_baseline_carries_named_module_seconds':bool(re.search(r'Test baseline[^.]{0,300}seconds',g)),'control_skill_read':len(s)>30000})"` — run from the repository root.

Value at emission: ``{'brief_carries_measured_module_wall_clocks': False, 'guide_baseline_carries_named_module_seconds': False, 'control_skill_read': True}``

#### What to do

1. `start-impl/SKILL.md`: step 6 names `tools/round_close.py` in one sentence beside `codex_wave.py close` (for `IMPL-1`, which owns no skill file), and the host-facts bullet says the brief names, for every module the card's DoD runs, that module's seconds from the last whole-tree runner output, and states the background-then-block-once rule for any module above the foreground bound — the number, not the category.
2. `impl-guide/SKILL.md`: the card format's `Test baseline` line may carry, after the measurement commit, `modules: name seconds, …` for the modules the card's DoD names, read from the same runner output; the template shows one.
3. `tests/test_lightweight_contract.py` pins the brief sentence; `tests/test_runtime_execution_contract.py`'s guide-plan reader admits the optional `modules:` tail and refuses a malformed one.

#### Scope
- Files: `start-impl/SKILL.md`, `impl-guide/SKILL.md`, `tests/test_lightweight_contract.py`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `brief_carries_measured_module_wall_clocks: True` and `guide_baseline_carries_named_module_seconds: True`, control unchanged
- [ ] `python3 -m unittest tests.test_lightweight_contract tests.test_runtime_execution_contract` exits 0
- [ ] `python3 tools/skill_payload_budget.py` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A module the runner never timed (new this round) is named with `unmeasured`, never a guessed figure.
- Guides without the tail keep passing the reader unchanged.

#### Test scenarios
- **Unit:** the reader over a baseline with a well-formed tail → clean; a tail naming seconds without a module → the defect named.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-4: A restarted agent reads its worktree before it works

**Source:** docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-04
**Severity/Priority:** medium
**Workstream:** B — the planner's agent lines, the brief's wall clocks and the restarted agent
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_lightweight_contract.py`
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

The harness restarted round 10's Agent 2 in the same worktree after the foreground bound killed its first attempt; the second attempt began from the brief and re-did edits already on disk (`F-33`). The worker protocol says nothing about an attempt that is not the first.

#### Reading at guide time

`python3 -c "import pathlib,re;w=pathlib.Path('references/worker-execution-protocol.md').read_text();print({'protocol_tells_a_restarted_agent_to_read_its_worktree_first':bool(re.search(r'restart[^.]{0,240}worktree',w,re.I)),'control_protocol_read':len(w)>10000})"` — run from the repository root.

Value at emission: ``{'protocol_tells_a_restarted_agent_to_read_its_worktree_first': False, 'control_protocol_read': True}``

#### What to do

1. `references/worker-execution-protocol.md`: one sentence under the goal-driven rule — an agent whose worktree already carries uncommitted edits or a partial worker report reads them first (`git status --short`, the report file), continues from that state, and records the restart in its report's deviations.
2. `tests/test_lightweight_contract.py` pins the sentence.

#### Scope
- Files: `references/worker-execution-protocol.md`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `protocol_tells_a_restarted_agent_to_read_its_worktree_first: True`, control unchanged
- [ ] `python3 -m unittest tests.test_lightweight_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A clean worktree is the ordinary first attempt; the sentence changes nothing for it.

#### Test scenarios
- **Unit:** the reader over the edited protocol → clean; with the sentence removed → the defect named.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-5: The two heaviest test modules are split by reader class so no module bounds the whole-tree wall clock

**Source:** docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-05
**Severity/Priority:** medium
**Workstream:** U — the module split and the level declarations
**Wave:** 5
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

`tests/test_report_content_contract.py` (15,226 lines) and `tests/test_finding_guard.py` (11,231 lines) ran 318 s and 321 s at round 10's result commit while the runner's other 57 modules finished; the whole tree cannot go below the slower of the two however many cores it has.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('tests/test_report_content_contract.py').read_text();g=pathlib.Path('tests/test_finding_guard.py').read_text();print({'report_content_module_lines':len(t.splitlines()),'finding_guard_module_lines':len(g.splitlines()),'report_content_split_into_shards':len(list(pathlib.Path('tests').glob('test_report_content_contract_*.py')))>0,'finding_guard_split_into_shards':len(list(pathlib.Path('tests').glob('test_finding_guard_*.py')))>0})"` — run from the repository root.

Value at emission: ``{'report_content_module_lines': 15298, 'finding_guard_module_lines': 11231, 'report_content_split_into_shards': False, 'finding_guard_split_into_shards': False}``

#### What to do

1. Split each module into sibling modules by reader class (each new module a coherent set of `TestCase`s with its own imports, `gate_scope` and `test_level` declarations carried over unchanged), keeping the original module name for the classes that stay so every committed guide naming it still resolves.
2. `tools/lifecycle_gate_dispatch.py` `GATE_COMMANDS` names the new modules wherever it named the old; `tests/test_lifecycle_gate_dispatch.py`'s census (`_unscoped_markdown_readers`) and the concurrent runner's baseline fixtures name them too.
3. Record before and after: the two modules' line counts, each module's seconds from the runner, and the whole-tree wall clock at the result commit.

#### Scope
- Files: `tests/`, `tools/lifecycle_gate_dispatch.py`
- New files: sibling modules beside the two split ones, under `tests/`, named by reader class
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `report_content_split_into_shards: True` and `finding_guard_split_into_shards: True`, with both line counts below 8,000
- [ ] `python3 -m unittest tests.test_lifecycle_gate_dispatch tests.test_concurrent_test_run` exits 0 and every `gate_scope` census finds the same declared set as before
- [ ] The whole-tree wall clock at the result commit is below round 10's 297.4 s
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A test that moves keeps its name, its scope and its level; a moved test that reddens is a split defect, not a product finding.
- The dispatcher's staged plan for a report runs the same readers as before, from their new modules.

#### Test scenarios
- **Unit:** the census over the new modules equals the old census; **Runtime:** the runner's per-module seconds after the split.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-6: A `Read how` reads the finding's subject, never a standalone reproduction

**Source:** docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-06
**Severity/Priority:** medium
**Workstream:** O — the effects rubric's subject rule
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

Three readings of round 10 could not move with their repairs: `IMPL-19`'s cell reproduced the cpu-seconds defect with its own child process instead of reading the runner; `IMPL-16`'s cell searched a phrase the repair retired; `IMPL-4`'s cell searched a needle no file carries. Each returned the same value before and after a correct repair, so the verifier had to argue instead of read.

#### Reading at guide time

`python3 -c "import pathlib,re;r=pathlib.Path('references/review-lifecycle.md').read_text();ts=list(pathlib.Path('tests').glob('test_*.py'));print({'lifecycle_says_a_reading_reads_the_subject_not_a_reproduction':any(re.search(r'reproduc[^.]{0,200}'+w,r,re.I) for w in ('subject','observable')),'a_reader_flags_a_standalone_reproduction':any(re.search(r'def test_[a-z_]*reproduc',p.read_text()) for p in ts),'control_reference_read':len(r)>20000})"` — run from the repository root.

Value at emission: ``{'lifecycle_says_a_reading_reads_the_subject_not_a_reproduction': False, 'a_reader_flags_a_standalone_reproduction': True, 'control_reference_read': True}``

#### What to do

1. `references/review-lifecycle.md`, the expected-effect rubric: the observable is read from the subject the finding names — its path, symbol or command — and never from a standalone reproduction that returns the same value after the repair; a cell whose command names none of the finding's own paths or symbols is inadmissible.
2. `tests/test_falsifiable_card_contract.py`: `subject_reading_defect` flags a `Read how` whose command names no path or symbol from the finding's own `Area` cell; the three cells above are its fixtures, the rule is prospective (sweeps no committed report).

#### Scope
- Files: `references/review-lifecycle.md`, `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `lifecycle_says_a_reading_reads_the_subject_not_a_reproduction: True`, control unchanged
- [ ] `python3 -m unittest tests.test_falsifiable_card_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A manual observation names its subject in words; the reader checks commands only.

#### Test scenarios
- **Unit:** the three fixture cells → flagged by name; a cell naming the finding's path → clean.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-7: A round's generated evidence is retained under `docs/cycle-state/evidence/round-N/`

**Source:** docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-07
**Severity/Priority:** medium
**Workstream:** A — the close tool and evidence retention
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_round_close.py`
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

Captures, collections, terminal receipts, tier declarations and gate lines of every round live in one session's scratch directory on one host; the verifier of round 10 read them from a path only this session knows. Nothing in the repository lets another host re-derive the round.

#### Reading at guide time

`python3 -c "import pathlib,re;e=pathlib.Path('docs/cycle-state/evidence');r=pathlib.Path('references/runtime-execution.md').read_text();print({'evidence_directory_exists':e.exists(),'contract_names_evidence_retention':bool(re.search(r'docs/cycle-state/evidence',r)),'control_contract_read':len(r)>30000})"` — run from the repository root.

Value at emission: ``{'evidence_directory_exists': False, 'contract_names_evidence_retention': False, 'control_contract_read': True}``

#### What to do

1. `tools/round_close.py retain --round N --from <records dir>` copies the round's generated JSON inputs (captures, collections, declarations, receipts, gate lines — small JSON and text only, never a transcript or a worktree) under `docs/cycle-state/evidence/round-N/`, refusing any file above 256 KiB and any path outside the records directory.
2. `references/runtime-execution.md` `### Generated round inputs` says the copies are evidence the verifier reads, never a state store the guard derives from; `docs/cycle-state/evidence/README.md` states the layout in five lines.
3. `tests/test_round_close.py` covers the copy, the size refusal and the path refusal.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close.py`, `references/runtime-execution.md`, `docs/cycle-state/evidence/README.md`
- New files: `docs/cycle-state/evidence/README.md`
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `evidence_directory_exists: True` and `contract_names_evidence_retention: True`, control unchanged
- [ ] `python3 -m unittest tests.test_round_close tests.test_runtime_execution_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A round whose records directory is gone is retained as empty with a line saying so, never reconstructed from prose.

#### Test scenarios
- **Unit:** three small files → copied; one large file → refused by name; a path with `..` → refused.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-8: `CLAUDE.md` stops calling the two reserved modules an open operator decision

**Source:** docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-08
**Severity/Priority:** medium
**Workstream:** P — the CLAUDE.md paragraph
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

The `## Current state` paragraph beginning "`tests/test_report_content_contract.py` and `tests/test_gate_reader_scope_contract.py` are red over artifacts that are already committed" predates `D5-A`: round 10's `IMPL-3` made both readers prospective at the staged gate's coverage and the whole tree went green at `5774972`. The paragraph still tells a reader not to touch them and to expect red.

#### Reading at guide time

`python3 -c "import pathlib,re;c=pathlib.Path('CLAUDE.md').read_text();print({'claude_md_still_calls_the_reserved_modules_an_open_decision':bool(re.search(r'red\s+over artifacts that are already committed',c)),'claude_md_records_the_prospective_boundary':'prospective' in c and 'staged gate' in c,'control_read':len(c)>50000})"` — run from the repository root.

Value at emission: ``{'claude_md_still_calls_the_reserved_modules_an_open_decision': True, 'claude_md_records_the_prospective_boundary': True, 'control_read': True}``

#### What to do

1. Replace the paragraph with one that names the prospective boundary (`D5-A`, round 10 `IMPL-3`), the green whole tree at `5774972`, and the rule that a new post-rule violation is caught by the staged gate before commit; nothing else of the old paragraph survives.

#### Scope
- Files: `CLAUDE.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `claude_md_still_calls_the_reserved_modules_an_open_decision: False` and `claude_md_records_the_prospective_boundary: True`
- [ ] `python3 -m unittest tests.test_version_consistency` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- No other `CLAUDE.md` sentence changes; the context-budget re-record is the integration writer's step if the byte count moves a family maximum.

#### Test scenarios
- **Manual:** the reading before and after.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-9: `test_level("e2e")` is declared on every module the tests review classified as forking a real process

**Source:** docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-09
**Severity/Priority:** medium
**Workstream:** U — the module split and the level declarations
**Wave:** 5
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

Round 10's `IMPL-20` built the level axis (`tests/gate_scope.py test_level`, the runner's census) and left its third step undone because the modules lay outside the card's files: 2 of 59 modules declare a level and the census reads `e2e=0` against the review's 493. By the review's own rule (4 modules today): `tests/test_finding_guard.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_managed_probe_entrypoint_contract.py`, `tests/test_scratch_workspace_contract.py`.

#### Reading at guide time

`python3 -c "import pathlib,re;ts=sorted(pathlib.Path('tests').glob('test_*.py'));declared=[p.name for p in ts if re.search(r'test_level\(',p.read_text())];print({'modules_declaring_a_test_level':len(declared),'total_test_modules':len(ts)})"` — run from the repository root.

Value at emission: ``{'modules_declaring_a_test_level': 2, 'total_test_modules': 59}``

#### What to do

1. Declare `test_level("e2e")` on every `TestCase` (or at module level where the module exposes one) of the modules the CR-02 rule classifies `e2e`, re-deriving the list from the rule at the tree you edit rather than copying it from here.
2. Declare nothing on the other modules in this card; the runner's census reads the e2e count the review measured and no test changes lane.

#### Scope
- Files: `tests/`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `modules_declaring_a_test_level` at or above 6 of 59
- [ ] `python3 tools/concurrent_test_run.py --help` still runs and the census line at the result commit reads an `e2e` count equal to the review's rule applied to the same tree
- [ ] `python3 -m unittest tests.test_gate_scope tests.test_concurrent_test_run` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A module split by `IMPL-5` carries its declaration into every shard.
- A module the rule classifies `integration` stays undeclared (the default already reads it as integration).

#### Test scenarios
- **Unit:** `level_census` over a declared module → its cases under `e2e`; the census line of the runner.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-10: The contract and `start-impl` describe the repair's `--cards` form, and readers pin it

**Source:** docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-10
**Severity/Priority:** medium
**Workstream:** T — the declaration's card subset
**Wave:** 4
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

The dirty repair of round 10's `IMPL-3` launched one agent of wave 1; `round_evidence.py declare --wave 1` refused the single call and, at integration, `collect --wave 1` refused the repair's captures, so the orchestrator landed `--cards` on `declare`, `collect` and `tier_honouring report` as its own integration commit (`047dc95`, two tests). The contract's `### Generated round inputs` and `start-impl/SKILL.md`'s repair admission still describe only the whole-wave forms, so the next repair would rediscover the option by refusal.

#### Reading at guide time

`python3 -c "import pathlib,re;r=pathlib.Path('references/runtime-execution.md').read_text();i=r.index('### Generated round inputs');sec=r[i:i+9000];s=pathlib.Path('start-impl/SKILL.md').read_text();print({'contract_describes_the_repair_subset_form':bool(re.search(r'--cards',sec)),'start_impl_names_the_repair_declaration':bool(re.search(r'--cards',s)),'control_section_read':len(sec)>2000})"` — run from the repository root.

Value at emission: ``{'contract_describes_the_repair_subset_form': False, 'start_impl_names_the_repair_declaration': False, 'control_section_read': True}``

#### What to do

1. `references/runtime-execution.md` `### Generated round inputs`: one paragraph beside the wave form — a dirty repair declares, collects and reports with `--cards IMPL-a,IMPL-b`, the ids its admission used; a call set covering neither the wave nor the subset is refused.
2. `start-impl/SKILL.md` `### Repair admission`: one sentence — the repair's declaration is generated with `--cards` before the agent launches.
3. `tests/test_runtime_execution_contract.py` pins the paragraph; `tests/test_lightweight_contract.py` pins the sentence; the two subset tests already in `tests/test_round_evidence.py` and `tests/test_tier_honouring.py` stay as they are.

#### Scope
- Files: `references/runtime-execution.md`, `start-impl/SKILL.md`, `tests/test_runtime_execution_contract.py`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `contract_describes_the_repair_subset_form: True` and `start_impl_names_the_repair_declaration: True`, control unchanged
- [ ] `python3 -m unittest tests.test_runtime_execution_contract tests.test_lightweight_contract` exits 0
- [ ] `python3 tools/skill_payload_budget.py` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The `proceed` anchor tuple moves with the contract addition; re-derive it once.
- `start-impl/SKILL.md` has 1,403 B of headroom: one sentence, not a paragraph.

#### Test scenarios
- **Unit:** the readers over the edited files → clean; with either sentence removed → the defect named.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-11: The documented escape from a blocked verifier admission is unreachable for every round after the first, because its guard requires membership in a set…

**Source:** docs/audits/operator-findings-20260902-1930-pre-admission-recovery-unreachable.md#OP-01
**Severity/Priority:** critical
**Workstream:** C — prototype-delivery-phase-machine.md, review-cycle-phase-contract.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**The documented escape from a blocked verifier admission is unreachable for every round after the first, because its guard requires membership in a set only that same function can populate.** `recover_pre_admission_block` refuses when `verification_chain_head` is not `None` and not in `self._pre_admission_blocked_heads`; measured, that set has exactly **1** site that can add to it and **0** such sites outside the recovery function itself, so the only heads it ever contains are ones a previous recovery already routed. A guide whose *first* verification blocks has `verification_chain_head is None` and passes; a guide whose *repair* verification blocks has an accepted head from the earlier round and can never pass. There is then no admissible move at all: the phase is `verify`, `begin_implementation_attempt` is legal only from `implement` or `verify dirty`, and `accept_verification` needs… (emitted 2026-09-02, not verified.)

#### Reading at guide time

`python3 -c "import re;t=open('references/review-cycle-phase-contract.py',encoding='utf-8').read();print({'guard_requires_blocked_head_membership':bool(re.search(r'not in self\._pre_admission_blocked_heads',t)),'sites_that_can_add_membership':len(re.findall(r'self\._pre_admission_blocked_heads\.add',t)),'such_sites_outside_the_recovery_itself':len([n for n in re.findall(r'def (\w+)\(',t) if n!='recover_pre_admission_block' and '_pre_admission_blocked_heads.add' in t.split('def '+n+'(')[1].split(chr(10)+'    def ')[0]])})"` — run from the repository root.

Value at emission: ``{'guard_requires_blocked_head_membership': False, 'sites_that_can_add_membership': 1, 'such_sites_outside_the_recovery_itself': 0}``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/prototype-delivery-phase-machine.md`, `references/review-cycle-phase-contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_goal_loop_contract tests.test_lifecycle_gate_dispatch` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-12: An initial attempt must cover every card of its guide, so guide size alone decides how much work is end-loaded into one report.

**Source:** docs/audits/operator-findings-20260903-1208-wave-evidence-is-ephemeral.md#OP-02
**Severity/Priority:** medium
**Workstream:** C — prototype-delivery-phase-machine.md, review-cycle-phase-contract.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**An initial attempt must cover every card of its guide, so guide size alone decides how much work is end-loaded into one report.** `required_implementation_cards` returns `self.target_cards` verbatim while `latest_measured_outcomes` is empty; its only parameter is validated as a subset and then discarded on that branch. An 11-card selection against this guide raises `ScopeViolation`; all 75 return ACCEPTED. Per-chapter packages are shut too, because `TerminalPackageContext` derives `goal_doc` from the first guide, so one guide owns exactly one Goal doc. The guide itself plans four sequential chapter-rounds and the machine cannot express that. This is deliberate — a partial initial attempt is a route to silently dropping planned cards — so the fix is not obviously to relax it, and it is filed at medium as a design question rather than a defect. Outcome: the constraint is stated where a p… (emitted 2026-09-03, unplanned.)

#### Reading at guide time

`python3 -c "import re,pathlib;t=pathlib.Path('references/review-cycle-phase-contract.py').read_text(encoding='utf-8');i=t.index('def required_implementation_cards');s=t[i:i+1400];print({'returns_whole_target_set':'return self.target_cards' in s,'subset_param_discarded':'changed_declared_scope' in s})"` — run from the repository root.

Value at emission: ``{'returns_whole_target_set': True, 'subset_param_discarded': True}``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/review-cycle-phase-contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_goal_loop_contract tests.test_lifecycle_gate_dispatch` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-13: `#IMPL-2`'s DoD bullet 1 requires the module's census — total, per-class counts, `undeclared == 0`, and the staged-artifact selection — recorded in th…

**Source:** docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-02
**Severity/Priority:** medium
**Workstream:** C — prototype-delivery-phase-machine.md, review-cycle-phase-contract.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

`#IMPL-2`'s DoD bullet 1 requires the module's census — total, per-class counts, `undeclared == 0`, and the staged-artifact selection — **recorded in the implementation report with the exact command**, and bullet 3 requires narrowing demonstrated by a named staged-artifact defect the module catches under the selector plus a committed-artifact defect that leaves the selection green. The report carries neither: the strings `census` and `undeclared` occur **0** times in it, and its row for this card restates the card title beside the shared blind reading. The split itself is correct — I measured 285 tests, 14 / 6 / 265, 0 undeclared, 20 selected. (emitted 2026-09-04, unplanned.)

#### Reading at guide time

`python3 -c "import pathlib;t=pathlib.Path('docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-impl-report-20260904-1835.md').read_text();print({k:t.count(k) for k in ('census','undeclared','staged-artifact')})"` — run from the repository root.

Value at emission: ``{'census': 0, 'undeclared': 0, 'staged-artifact': 0}``

#### What to do

1. Re-run the reading above at the round's base commit and record, in your workstream report under a heading naming `IMPL-13` and `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-02`, the exact command, its output and the commit it ran at. **Change no bytes**: this card creates and modifies no file, and the orchestrator carries your reading into the implementation report's own `## Card results` evidence cell, where the verifier re-runs it (`docs/audits/pragmatic-review-report-v2.md#CR-03`). If the reading does not return its target at that commit, this card is not measurement-only: do the repair the row's recommendation names inside the files this agent owns and record both readings.
2. The row's recommendation, for the reader: The census is now on record in this verification report and in `### IMPL-2`, which closes bullet 1's substance in a lifecycle artifact. Bullet 3 still needs its two-sided demonstration; that is one staged-artifact defect and one committed-artifact control, cheap to run, and it is what would have caught `IV-01` at delivery time. Repair stays on this guide as `#IMPL-2`.

#### Scope
- Files: none — a measurement-only card changes no bytes
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The workstream report carries this card's reading, its output and the commit it ran at
- [ ] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [ ] This card changed no bytes (`git status --porcelain` names none of its own)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-14: One of the three contracted records is used and has been for a month; the other two have never existed; and this run produced none of them while writi…

**Source:** docs/audits/operator-findings-20260904-1925-loop-state-lives-outside-the-repository.md#OP-01
**Severity/Priority:** high
**Workstream:** D — review-cycle-delivery-20260904-2130-stages-20260904-2130.md, continuous-mode.md, test_continuous_mode_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**One of the three contracted records is used and has been for a month; the other two have never existed; and this run produced none of them while writing the same material outside the repository.** Measured on this tree, excluding this guide's own files whose names collide with the record shapes: **11** ledgers exist across all runs, dated from 2026-08-04 to 2026-08-30, so the mechanism works and has been adopted before. **0** of them belong to this run. **0** decision registers have ever been produced and **0** failure registers, so two thirds of the contracted state has no instance anywhere in the repository's history. The same run wrote **76,182 B across eight files** into `~/claude-evidence/round2-loop/` — a wave log, a decision register carrying seven deferred operator decisions, twenty measured guard-failure instances, an admission brief and three analyses. None is tracked, none i… (emitted 2026-09-04, not verified.)

#### Reading at guide time

`python3 -c "import pathlib;g=pathlib.Path('docs/impl-guides');art=lambda n:('-impl-guide-' in n or '-impl-report-' in n or '-verify-report-' in n);rec=lambda pat:[x.name for x in g.glob(pat) if not art(x.name)];led=rec('*-ledger-*.md');dec=rec('*-decision-register-*.md');fail=rec('*-failure-register-*.md');today=[n for n in led if '20260904' in n.split('-ledger-')[1]];print({'ledgers_all_runs':len(led),'ledgers_this_run':len(today),'decision_registers_ever':len(dec),'failure_registers_ever':len(fail),'control_lifecycle_artifacts_excluded':len([x for x in g.glob('*-failure-register-*.md')])>len(fail)})"` — run from the repository root.

Value at emission: ``{'ledgers_all_runs': 12, 'ledgers_this_run': 1, 'decision_registers_ever': 0, 'failure_registers_ever': 0, 'control_lifecycle_artifacts_excluded': True}``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/continuous-mode.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_continuous_mode_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-15: `docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md`, the `Note` column — price: 3,419 B across 10 rows today, and one more…

**Source:** docs/audits/pragmatic-review-report-v2.md#CR-05
**Severity/Priority:** medium
**Workstream:** D — review-cycle-delivery-20260904-2130-stages-20260904-2130.md, continuous-mode.md, test_continuous_mode_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

`docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md`, the `Note` column — price: 3,419 B across 10 rows today, and one more cell per lifecycle admitted. Beside it the guide-path column holds 1,050 B and the three status cells 12,536 B, of which the loop reads one owed-or-done word per cell — so roughly 1,140 B of the table's 17,005 B of cell text is state and the remaining 93% is narrative about it; breaks if removed: Nothing the loop reads. `references/continuous-mode.md:42` fixes this record's fields as "the guide, and which of `impl`, `impl-verify` and `outcome-review` it still owes", and `R3` at line 93 reads only whether a stage is owed. The round provenance the `Note` restates is already columnar in the iteration ledger, which carries `Delivery round` and `Current guide`, and every commit, report path and gate result it narrates sits in the immutable repor… (emitted 2026-09-06, unplanned.)

#### Reading at guide time

`python3 -c "import pathlib;B=chr(124);r=[l for l in pathlib.Path('docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md').read_text().splitlines() if l.startswith(B+' ')];h=[c.strip() for c in r[0].strip().strip(B).split(' '+B+' ')];b=[[c.strip() for c in l.strip().strip(B).split(' '+B+' ')] for l in r[1:]];print({'columns':len(h),'last_column':h[-1],'data_rows':len(b),'note_cell_bytes':sum(len(c[4]) for c in b if len(c)>4)})"` — run from the repository root.

Value at emission: ``{'columns': 5, 'last_column': 'Note', 'data_rows': 10, 'note_cell_bytes': 3383}``

#### What to do

1. Drop the `Note` column, returning the record to the four fields its own contract fixes, and bound each status cell to its owed-state plus the exact report path
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md`, `references/continuous-mode.md`, `tests/test_continuous_mode_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_continuous_mode_contract tests.test_add_to_cycle_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-16: That finding's `Read how` globs `*/SKILL.md`, `references/*.md` and `tests/*.py` and not `tools/`, where the card's entire 996-line mechanism lives.

**Source:** docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md#IV-02
**Severity/Priority:** medium
**Workstream:** D — review-cycle-delivery-20260904-2130-stages-20260904-2130.md, continuous-mode.md, test_continuous_mode_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

That finding's `Read how` globs `*/SKILL.md`, `references/*.md` and `tests/*.py` and **not** `tools/`, where the card's entire 996-line mechanism lives. Re-measured by me: the emission-to-delivery move of `files_checking_assigned_tier_against_launch` from 0 to 1 is produced **wholly** by `tests/test_tier_honouring.py` — printing the hit list returns exactly that one path and never `tools/tier_honouring.py`. I then deleted the whole mechanism file and re-ran the reading verbatim: it still printed `{'files_checking_assigned_tier_against_launch': 1, 'control_subprocess_docstring_excluded': True}`, while `tests.test_tier_honouring` collapsed to an import error. The observable is structurally incapable of seeing the thing the card built. Restored and sha256-verified: `5bb0872e…a67` on both sides. (emitted 2026-09-04, unplanned.)

#### Reading at guide time

``python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md').read_text();m=re.search(r'^\\| `' + re.escape('docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md#IV-02') + r'` \\|(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip('|').split('|')] if m else [];rh=cells[1] if len(cells)>1 else '';print({'effects_row_cells':len(cells),'read_how_names_an_executable':bool(re.search(r'python3 (-c|-m unittest)',rh)),'source_row_present':bool(m)})"`` — run from the repository root.

Value at emission: ``{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}``

#### What to do

1. Re-run the reading above at the round's base commit and record, in your workstream report under a heading naming `IMPL-16` and `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md#IV-02`, the exact command, its output and the commit it ran at. **Change no bytes**: this card creates and modifies no file, and the orchestrator carries your reading into the implementation report's own `## Card results` evidence cell, where the verifier re-runs it (`docs/audits/pragmatic-review-report-v2.md#CR-03`). If the reading does not return its target at that commit, this card is not measurement-only: do the repair the row's recommendation names inside the files this agent owns and record both readings.
2. The row's recommendation, for the reader: Re-word the observable wherever it is next owned to include `tools/*.py` in its glob, and state the mechanism file by exact path so the reading names it rather than inferring it from vocabulary. Record `tests/test_tier_honouring.py` (55 tests) and a live `tools/tier_honouring.py report` invocation as the card's evidence. For `outcome-review`.

#### Scope
- Files: none — a measurement-only card changes no bytes
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The workstream report carries this card's reading, its output and the commit it ran at
- [ ] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [ ] This card changed no bytes (`git status --porcelain` names none of its own)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-17: The retrospection framework measures five things and none of them is the rung an agent was launched at, so an all-one-rung fan-out is invisible unless…

**Source:** docs/audits/operator-findings-20260901-0751-learning-ingest.md#OP-04
**Severity/Priority:** medium
**Workstream:** E — SKILL.md, test_session_learnings_invocation_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**The retrospection framework measures five things and none of them is the rung an agent was launched at, so an all-one-rung fan-out is invisible unless an operator asks.** The learning records, as `Entry 1`, that its own launch-rung observation had to be filed as a repetition verdict because no lens accepts it — "0 hits in the lens section, 10 in the verdict section". That count is out-of-repository provenance. Measurable here: the section the skill itself delimits between `## The five lenses` and `### Validated emission barrier` defines 5 lenses and contains 0 occurrences of model, rung, tier, economy, or effort. A retrospective can therefore report a fan-out as correctly partitioned, correctly read-only and correctly based while every agent in it ran at the strongest rung, and nothing in the report will say so. This is not `docs/audits/operator-findings-20260830-1244-learning-ingest.m… (emitted 2026-09-01, verification open.)

#### Reading at guide time

`python3 -c "import re;t=open('session-learnings/SKILL.md',encoding='utf-8').read();s=t[t.index('## The five lenses'):t.index('### Validated emission barrier')];p=re.compile(chr(124).join(['model','rung','tier','economy','effort']),re.I);print({'lenses':len(re.findall(r'(?m)^\d+\. \*\*',s)),'launch_rung_vocabulary':len(p.findall(s))})"` — run from the repository root.

Value at emission: ``{'lenses': 8, 'launch_rung_vocabulary': 15}``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `session-learnings/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-18: The section's guard reads four elements — the default path, the flag, the phrase `the contention indicator recorded beside it`, and the measured conte…

**Source:** docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md#IV-03
**Severity/Priority:** low
**Workstream:** E — SKILL.md, test_session_learnings_invocation_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

The section's guard reads four elements — the default path, the flag, the phrase `the contention indicator recorded beside it`, and the measured contention spread — plus the closing `never re-run a command to find out how long it already took`. It does **not** read the section's opening directive. Measured: rewriting `Before asking an agent to re-measure how long a gate command took, read the persisted record it may already have written` into its exact opposite, `Ask an agent to measure how long each gate command took`, leaves the module at **28 tests OK**. The delivered document then simultaneously instructs an agent to re-measure and forbids it, and no test notices the contradiction. This does not fail the card's Definition of Done — the operative clause is guarded by name, which mutation M15 confirms — but the section can be made self-contradictory silently. (emitted 2026-09-04, unplanned.)

#### Reading at guide time

``python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md').read_text();m=re.search(r'^\\| `' + re.escape('docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md#IV-03') + r'` \\|(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip('|').split('|')] if m else [];rh=cells[1] if len(cells)>1 else '';print({'effects_row_cells':len(cells),'read_how_names_an_executable':bool(re.search(r'python3 (-c|-m unittest)',rh)),'source_row_present':bool(m)})"`` — run from the repository root.

Value at emission: ``{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}``

#### What to do

1. Add the opening directive to the same clause list the guard already walks, as a fifth needle named the way the other four are, so an inversion turns the existing `test_removing_any_one_clause_is_caught_by_name` red with its own output string. One line in the reader; no document change is owed.
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `session-learnings/SKILL.md`, `tests/test_session_learnings_invocation_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_session_learnings_invocation_contract tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-19: Same two unmet DoD bullets as `IV-02`, for the runtime reader.

**Source:** docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-03
**Severity/Priority:** medium
**Workstream:** E — SKILL.md, test_session_learnings_invocation_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

Same two unmet DoD bullets as `IV-02`, for the runtime reader. Measured census, absent from the report: 211 tests, 148 `staged-artifact` / 10 `corpus-sweep` / 53 `whole-tree`, 0 undeclared, 158 selected. This card additionally owed evidence that the guide-plan sweeps **narrowed rather than vanished**; they are declared `corpus-sweep` and therefore resolve to both gates, which is correct, but the report does not say so or show it. (emitted 2026-09-04, unplanned.)

#### Reading at guide time

`python3 -c "import importlib,sys,collections;sys.path.insert(0,'.');from tests.gate_scope import module_test_cases,declared_gate_scopes,gate_scopes_running,STAGED_ARTIFACT_SCOPE as S;n='tests.test_runtime_execution_contract';importlib.import_module(n);c=module_test_cases(n);d=collections.Counter(x for t in c for x in set(declared_gate_scopes(t)));print({'total':len(c),**dict(d),'undeclared':sum(1 for t in c if not declared_gate_scopes(t)),'selected':sum(1 for t in c if S in gate_scopes_running(t))})"` — run from the repository root.

Value at emission: ``{'total': 226, 'staged-artifact': 161, 'whole-tree': 55, 'corpus-sweep': 10, 'undeclared': 0, 'selected': 171}``

#### What to do

1. Re-run the reading above at the round's base commit and record, in your workstream report under a heading naming `IMPL-19` and `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-03`, the exact command, its output and the commit it ran at. **Change no bytes**: this card creates and modifies no file, and the orchestrator carries your reading into the implementation report's own `## Card results` evidence cell, where the verifier re-runs it (`docs/audits/pragmatic-review-report-v2.md#CR-03`). If the reading does not return its target at that commit, this card is not measurement-only: do the repair the row's recommendation names inside the files this agent owns and record both readings.
2. The row's recommendation, for the reader: Record the census and the two-sided narrowing demonstration, and state the `corpus-sweep` disposition of the guide-plan sweeps explicitly, since "narrowed, not removed" was the specific regression this card was written to avoid. Repair stays on this guide as `#IMPL-3`.

#### Scope
- Files: none — a measurement-only card changes no bytes
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The workstream report carries this card's reading, its output and the commit it ran at
- [ ] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [ ] This card changed no bytes (`git status --porcelain` names none of its own)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-20: The fixture carries no `flow_speed_remeasurement` receipt, so five families each fail three separate checks and the failures present as an unrelated b…

**Source:** docs/audits/operator-findings-20260903-1225-flow-speed-receipt-owed.md#OP-01
**Severity/Priority:** medium
**Workstream:** F — context-budget.json
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**The fixture carries no `flow_speed_remeasurement` receipt, so five families each fail three separate checks and the failures present as an unrelated baseline nobody owns.** Measured: `green_control_context_remeasurement_defects` returns **15** defects — `missing successor receipt flow_speed_remeasurement`, `missing flow_speed_remeasurement` and `missing flow-speed rationale`, once per family for `review`, `delivery`, `experience`, `design` and `memory`. Those 15 surface as five failing tests (`test_a_receipt_does_not_pin_its_family_ceiling` ×4 across two families and two ceiling deltas, plus `test_the_green_control_receipt_is_live_and_carries_its_own_arithmetic`). The receipt is named in the module's own key list at `tests/test_skill_behaviour.py:879` and read at `:3206` as `budget["families"]["delivery"]["flow_speed_remeasurement"]`, so the reader was written expecting the flow-speed… (emitted 2026-09-03, unplanned.)

#### Reading at guide time

`python3 -c "import sys;sys.path.insert(0,'.');import tests.test_skill_behaviour as t;print(len(t.green_control_context_remeasurement_defects(t.load_fixture('context-budget.json'))))"` — run from the repository root.

Value at emission: ``0``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/fixtures/skill-behaviour/context-budget.json`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_context_budget_rerecord tests.test_falsifiable_card_contract tests.test_goal_loop_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-21: Six verification reports emitted 16 `IV-nn` rows and none is planned as a card.

**Source:** docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md#OP-03
**Severity/Priority:** high
**Workstream:** F — context-budget.json
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**Six verification reports emitted 16 `IV-nn` rows and none is planned as a card.** Measured: **16** IV rows across the round's six verification reports. Three guides *reference* those reports — they cite them as sources or name them as concurrent hazards — and that is the number the reading returns, deliberately, because it is the honest upper bound a glob can give. **None of the three carries a card citing an `IV-nn` of them**, which is the claim: the rows exist and no plan addresses one. Four of the seven verifications are additionally `blocked` rather than `verified`, because `tools/protected_runtime_record.py` cannot derive writer terminal evidence for cards the orchestrator implemented itself — no launched worker means no `worker-terminal-receipt-v1` to admit. Outcome: one guide plans the 16, and the blocked four are either re-verified against work that has a writer record or recor… (emitted 2026-09-04, unplanned.)

#### Reading at guide time

``python3 -c "import pathlib,re;t=pathlib.Path('docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md').read_text();m=re.search(r'^\\| `' + re.escape('docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md#OP-03') + r'` \\|(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip('|').split('|')] if m else [];rh=cells[1] if len(cells)>1 else '';print({'effects_row_cells':len(cells),'read_how_names_an_executable':bool(re.search(r'python3 (-c|-m unittest)',rh)),'source_row_present':bool(m)})"`` — run from the repository root.

Value at emission: ``{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}``

#### What to do

1. Re-run the reading above at the round's base commit and record, in your workstream report under a heading naming `IMPL-21` and `docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md#OP-03`, the exact command, its output and the commit it ran at. **Change no bytes**: this card creates and modifies no file, and the orchestrator carries your reading into the implementation report's own `## Card results` evidence cell, where the verifier re-runs it (`docs/audits/pragmatic-review-report-v2.md#CR-03`). If the reading does not return its target at that commit, this card is not measurement-only: do the repair the row's recommendation names inside the files this agent owns and record both readings.
2. The row's recommendation, for the reader: the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report

#### Scope
- Files: none — a measurement-only card changes no bytes
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The workstream report carries this card's reading, its output and the commit it ran at
- [ ] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [ ] This card changed no bytes (`git status --porcelain` names none of its own)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-22: Same two unmet DoD bullets as `IV-02`, for the falsifiability reader.

**Source:** docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-04
**Severity/Priority:** medium
**Workstream:** F — context-budget.json
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

Same two unmet DoD bullets as `IV-02`, for the falsifiability reader. Measured census, absent from the report: 107 tests, 81 `staged-artifact` / 7 `corpus-sweep` / 19 `whole-tree`, 0 undeclared, 88 selected. (emitted 2026-09-04, unplanned.)

#### Reading at guide time

``python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md').read_text();m=re.search(r'^\\| `' + re.escape('docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-04') + r'` \\|(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip('|').split('|')] if m else [];rh=cells[1] if len(cells)>1 else '';print({'effects_row_cells':len(cells),'read_how_names_an_executable':bool(re.search(r'python3 (-c|-m unittest)',rh)),'source_row_present':bool(m)})"`` — run from the repository root.

Value at emission: ``{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}``

#### What to do

1. Re-run the reading above at the round's base commit and record, in your workstream report under a heading naming `IMPL-22` and `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-04`, the exact command, its output and the commit it ran at. **Change no bytes**: this card creates and modifies no file, and the orchestrator carries your reading into the implementation report's own `## Card results` evidence cell, where the verifier re-runs it (`docs/audits/pragmatic-review-report-v2.md#CR-03`). If the reading does not return its target at that commit, this card is not measurement-only: do the repair the row's recommendation names inside the files this agent owns and record both readings.
2. The row's recommendation, for the reader: Record the census and the two-sided narrowing demonstration. Repair stays on this guide as `#IMPL-4`.

#### Scope
- Files: none — a measurement-only card changes no bytes
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The workstream report carries this card's reading, its output and the commit it ran at
- [ ] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [ ] This card changed no bytes (`git status --porcelain` names none of its own)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-23: The largest non-exempt skill sits fifteen bytes under the target, nothing in it can be deleted, and the remedy the tool records for this moment cannot…

**Source:** docs/audits/operator-findings-20260904-1619-payload-target-blocks-work.md#OP-01
**Severity/Priority:** high
**Workstream:** G — skill_payload_budget.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**The largest non-exempt skill sits fifteen bytes under the target, nothing in it can be deleted, and the remedy the tool records for this moment cannot relieve it.** `start-impl/SKILL.md` measures 36,985 B against a 37,000 B target — **15 B**. Three things were measured before proposing a raise, each by an independent lens and each re-run by an adversarial refuter instructed to default to refuted. **(a) Nothing is deletable.** Every section over 2 kB in `start-impl` and `impl-guide` traces to a contract-test binding, a downstream field reader, or non-duplicated authorial text; the one literal duplication is test-locked into both copies. **(b) The recorded alternative is aimed at a different quantity.** "Split the delivery family" addresses the per-family **context** ceiling — the summed bytes of a skill's whole mandatory invocation set — while the constraint here is the byte length of *… (emitted 2026-09-04, verification open.)

#### Reading at guide time

`python3 -c "import json,subprocess,sys;sys.path.insert(0,'.');import tools.skill_payload_budget as spb;d=json.loads(subprocess.run(['python3','tools/skill_payload_budget.py','--json'],capture_output=True,text=True).stdout);ex=set(spb.TARGET_EXEMPTIONS);ne=[m for m in d if m['skill'] not in ex];top=max(ne,key=lambda m:m['bytes']);alltop=max(d,key=lambda m:m['bytes']);print({'headroom_of_largest_non_exempt_bytes':spb.TARGET_BYTES-top['bytes'],'largest_non_exempt':top['skill'],'control_exempt_skill_is_not_the_subject':alltop['skill']!=top['skill'],'target_bytes':spb.TARGET_BYTES})"` — run from the repository root.

Value at emission: ``{'headroom_of_largest_non_exempt_bytes': 1403, 'largest_non_exempt': 'start-impl', 'control_exempt_skill_is_not_the_subject': True, 'target_bytes': 43900}``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tools/skill_payload_budget.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_falsifiable_card_contract tests.test_finding_guard tests.test_goal_loop_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-24: Nine cards carry Definition-of-Done bullets pinned to control literals that later correct work moved, so they can never be met and are re-attempted ev…

**Source:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-02
**Severity/Priority:** medium
**Workstream:** G — skill_payload_budget.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

Nine cards carry Definition-of-Done bullets pinned to control literals that later correct work moved, so they can never be met and are re-attempted every round at the cost of a full agent each. Five re-derived in one reading, every one disagreeing with its pin: `lenses` 7 vs 8, skill target 33,000 vs 37,000, `delivery` ceiling 137,000 vs 255,000, `memory` ceiling 85,000 vs 123,000, gate invocations 12 vs 13; `files_instructing_an_agent_launch` 10 vs 11 measured separately. Three movers are sibling cards of this same guide, two are operator `landed` decisions. The implementation report enumerates twelve such bullets; I measured a **thirteenth** it missed — `IMPL-72` DoD 1 pins `Ran 25 tests` for `ContextCostTests`, which runs 43. (emitted 2026-09-01, unplanned.)

#### Reading at guide time

`python3 -c "import sys,re,glob,importlib;sys.path.insert(0,'.');from tests.test_skill_behaviour import load_fixture;sp=importlib.import_module('tools.skill_payload_budget');b=load_fixture('context-budget.json')['families'];ts=[open(f,encoding='utf-8').read() for f in sorted(glob.glob('references/*.md')+glob.glob('*/SKILL.md'))];sl=open('session-learnings/SKILL.md',encoding='utf-8').read();s=sl[sl.index('## The five lenses'):sl.index('### Validated emission barrier')];g=sum(len(re.findall(r'finding_guard\.py check',t))+len(re.findall(r'lifecycle_gate_dispatch\.py',t)) for t in ts);print({'lenses':(7,len(re.findall(r'(?m)^\d+\. \*\*',s))),'skill_target_bytes':(33000,sp.TARGET_BYTES),'delivery_ceiling':(137000,b['delivery']['ceiling_bytes']),'memory_ceiling':(85000,b['memory']['ceiling_bytes']),'gate_invocations':(12,g)})"` — run from the repository root.

Value at emission: ``{'lenses': (7, 8), 'skill_target_bytes': (33000, 43900), 'delivery_ceiling': (137000, 255000), 'memory_ceiling': (85000, 123000), 'gate_invocations': (12, 17)}``

#### What to do

1. Re-run the reading above at the round's base commit and record, in your workstream report under a heading naming `IMPL-24` and `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-02`, the exact command, its output and the commit it ran at. **Change no bytes**: this card creates and modifies no file, and the orchestrator carries your reading into the implementation report's own `## Card results` evidence cell, where the verifier re-runs it (`docs/audits/pragmatic-review-report-v2.md#CR-03`). If the reading does not return its target at that commit, this card is not measurement-only: do the repair the row's recommendation names inside the files this agent owns and record both readings.
2. The row's recommendation, for the reader: Close these bullets by decision rather than by re-attempt. `landed` fits the ones a delivery commit already satisfied (`IMPL-26`, `IMPL-45`, `IMPL-42`, `IMPL-50`, `IMPL-72`); the sibling-invalidated control literals (`IMPL-12` bullets 1 and 3, `IMPL-74` bullet 2, `IMPL-75` bullet 2) need the decision recorded with the measurement, not a repair round.

#### Scope
- Files: none — a measurement-only card changes no bytes
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The workstream report carries this card's reading, its output and the commit it ran at
- [ ] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [ ] This card changed no bytes (`git status --porcelain` names none of its own)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-25: The report's second mutation walk records "5 tests failing by name" and lists five.

**Source:** docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-08
**Severity/Priority:** medium
**Workstream:** G — skill_payload_budget.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

The report's second mutation walk records "**5 tests failing by name**" and lists five. Re-run by me at this commit the same mutation turns **12** tests red, and the five named are a subset of the twelve. This is not a tree difference: `references/tests-review-areas.md` and `tests/test_tests_review_contract.py` are both byte-identical between the result commit `967cded` and this commit (sha256 `c88cec32…` and `4acfe256…` at both), and the module's total is 71 at both. A walk that under-reports its own measured set is the mirror image of the failure this round kept finding — it makes a strong guard look weak, and a later reader trimming "unnecessary" tests would be trusting a number that was never measured. (emitted 2026-09-04, unplanned.)

#### Reading at guide time

`python3 -c "import pathlib;p=pathlib.Path('references/tests-review-areas.md');t=p.read_text();assert t.count('### 6. Gate scope')==1;n=t.replace('### 6. Gate scope','### 6. Lane cost');assert n!=t;p.write_text(n)"` — run from the repository root.

Value at emission: ````

#### What to do

1. Re-run the reading above at the round's base commit and record, in your workstream report under a heading naming `IMPL-25` and `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-08`, the exact command, its output and the commit it ran at. **Change no bytes**: this card creates and modifies no file, and the orchestrator carries your reading into the implementation report's own `## Card results` evidence cell, where the verifier re-runs it (`docs/audits/pragmatic-review-report-v2.md#CR-03`). If the reading does not return its target at that commit, this card is not measurement-only: do the repair the row's recommendation names inside the files this agent owns and record both readings.
2. The row's recommendation, for the reader: Record the corrected set. The twelve are listed in `## Falsifiability samples` here. More generally: the measured set is a set difference, and transcribing a truncated list of it into a report drops the property that makes the walk evidence at all.

#### Scope
- Files: none — a measurement-only card changes no bytes
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The workstream report carries this card's reading, its output and the commit it ran at
- [ ] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [ ] This card changed no bytes (`git status --porcelain` names none of its own)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-26: `IMPL-61` DoD 4 requires every foreign-target toolkit recipe to resolve from the installed toolkit.

**Source:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-03
**Severity/Priority:** medium
**Workstream:** H — test_lifecycle_gate_dispatch.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

`IMPL-61` DoD 4 requires every foreign-target toolkit recipe to resolve from the installed toolkit. Six still do not, in `ingest-learnings/SKILL.md` (×2), `operator-brief/SKILL.md`, `progress-status/SKILL.md`, `references/review-areas.md` and `references/review-lifecycle.md` — and **none of those carriers is in any card's declared file set**, as the residue's own `OPEN_WORK` text states. The implementation report attributes the unmet bullet to the three `MUST_NOT_RESOLVE` rows instead, which are outside the bullet by its own wording ("for a foreign target"). The bullet is therefore unclosable by `IMPL-61` and unowned by every other card, and the residue table is the only thing keeping it visible. (emitted 2026-09-01, unplanned.)

#### Reading at guide time

`python3 -c "import sys;sys.path.insert(0,'.');from tests.test_lifecycle_gate_dispatch import UNRESOLVED_TOOLKIT_RECIPE_RESIDUE as R, OPEN_WORK;print(sum(1 for v in R.values() if v == OPEN_WORK))"` — run from the repository root.

Value at emission: ``6``

#### What to do

1. Give the six `OPEN_WORK` rows a card that owns their carriers, or record a decision that they stay unresolved with the reason. Do not close `IMPL-61` DoD 4 on the strength of the `MUST_NOT_RESOLVE` split alone.
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_lifecycle_gate_dispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_lifecycle_gate_dispatch tests.test_foreign_repo_gate` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-27: This delivery's own guide carries no execution-plan wave assignment table and assigns none of its 77 cards to an execution-plan agent, so the toolkit'…

**Source:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551.md#IV-02
**Severity/Priority:** medium
**Workstream:** H — test_lifecycle_gate_dispatch.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

This delivery's own guide carries no execution-plan wave assignment table and assigns none of its 77 cards to an execution-plan agent, so the toolkit's own plan reader returns 78 defects for it, beginning `execution plan has no wave assignment table`. Its plan is written as per-chapter bullet lines ("- Guide execution wave — `economy` (1 cards, parallel): IMPL-4"), which `impl-guide/SKILL.md`'s `## Execution plan` template does not sanction: the template requires the wave assignment table and `- **Agent N — Workstream X: {name}** — IMPL-a, IMPL-b — files: …` agent lines. Chapters 2 to 5 (69 cards) are still to be executed from this plan, and the guide is immutable, so `/start-impl`'s wave reconciliation and the phase machine read no agent-to-card assignment from it for any of them. This defect was invisible until IMPL-77 wired the checker, which is the value that card delivered even whil… (emitted 2026-09-01, verification open.)

#### Reading at guide time

``python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551.md').read_text();m=re.search(r'^\\| `' + re.escape('docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551.md#IV-02') + r'` \\|(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip('|').split('|')] if m else [];rh=cells[1] if len(cells)>1 else '';print({'effects_row_cells':len(cells),'read_how_names_an_executable':bool(re.search(r'python3 (-c|-m unittest)',rh)),'source_row_present':bool(m)})"`` — run from the repository root.

Value at emission: ``{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}``

#### What to do

1. Re-run the reading above at the round's base commit and record, in your workstream report under a heading naming `IMPL-27` and `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551.md#IV-02`, the exact command, its output and the commit it ran at. **Change no bytes**: this card creates and modifies no file, and the orchestrator carries your reading into the implementation report's own `## Card results` evidence cell, where the verifier re-runs it (`docs/audits/pragmatic-review-report-v2.md#CR-03`). If the reading does not return its target at that commit, this card is not measurement-only: do the repair the row's recommendation names inside the files this agent owns and record both readings.
2. The row's recommendation, for the reader: Reissue the guide's plan half through `/impl-guide` for the unattempted chapters, emitting the wave assignment table and explicit agent lines the card format requires, and link the new file to this one as an ordinary second attempt — never an edit. Chapter 1 is already delivered and needs no replanning. Until then, treat each chapter's wave composition as operator-supplied rather than plan-derived and say so in the round's implementation report.

#### Scope
- Files: none — a measurement-only card changes no bytes
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The workstream report carries this card's reading, its output and the commit it ran at
- [ ] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [ ] This card changed no bytes (`git status --porcelain` names none of its own)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-28: Same two unmet DoD bullets as `IV-02`, for the lightweight reader.

**Source:** docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-05
**Severity/Priority:** medium
**Workstream:** H — test_lifecycle_gate_dispatch.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

Same two unmet DoD bullets as `IV-02`, for the lightweight reader. Measured census, absent from the report: 78 tests, 39 `staged-artifact` / 19 `corpus-sweep` / 20 `whole-tree`, 0 undeclared, 58 selected, confirmed end to end in real subprocesses (unset 78, staged 58, whole-tree 39). (emitted 2026-09-04, unplanned.)

#### Reading at guide time

``python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md').read_text();m=re.search(r'^\\| `' + re.escape('docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-05') + r'` \\|(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip('|').split('|')] if m else [];rh=cells[1] if len(cells)>1 else '';print({'effects_row_cells':len(cells),'read_how_names_an_executable':bool(re.search(r'python3 (-c|-m unittest)',rh)),'source_row_present':bool(m)})"`` — run from the repository root.

Value at emission: ``{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}``

#### What to do

1. Re-run the reading above at the round's base commit and record, in your workstream report under a heading naming `IMPL-28` and `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-05`, the exact command, its output and the commit it ran at. **Change no bytes**: this card creates and modifies no file, and the orchestrator carries your reading into the implementation report's own `## Card results` evidence cell, where the verifier re-runs it (`docs/audits/pragmatic-review-report-v2.md#CR-03`). If the reading does not return its target at that commit, this card is not measurement-only: do the repair the row's recommendation names inside the files this agent owns and record both readings.
2. The row's recommendation, for the reader: Record the census and the two-sided narrowing demonstration. Repair stays on this guide as `#IMPL-5`.

#### Scope
- Files: none — a measurement-only card changes no bytes
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The workstream report carries this card's reading, its output and the commit it ran at
- [ ] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [ ] This card changed no bytes (`git status --porcelain` names none of its own)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-29: The published release-gate block's npm-audit policy gate exits 1 on `UNAPPROVED_ADVISORY: advisory 1158506 in package qs at node_modules/qs (severity…

**Source:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-05
**Severity/Priority:** medium
**Workstream:** I — npm-audit-policy.json
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

The published release-gate block's npm-audit policy gate exits 1 on `UNAPPROVED_ADVISORY: advisory 1158506 in package qs at node_modules/qs (severity: moderate, range: >=6.14.2 <=6.15.3)`. `qs@6.15.3` is transitive under `firebase-tools@15.26.0` via `googleapis-common` and `express@5.2.1`. This is a **third** red in the published block beside the two modules the operator already holds as decisions, and neither of those two covers it. It is not caused by this round and no card of either open guide names it. (emitted 2026-09-01, unplanned.)

#### Reading at guide time

`python3 -c "import subprocess,tempfile,pathlib;d=pathlib.Path(tempfile.mkdtemp());t='design-prototype/tools';r=subprocess.run(['npm','audit','--json'],cwd=t,capture_output=True,text=True);(d/'raw.json').write_text(r.stdout);(d/'err.log').write_text(r.stderr);(d/'status').write_text(str(r.returncode)+chr(10));c=subprocess.run(['node','quality/check-npm-audit.js',str(d/'raw.json'),'--stderr',str(d/'err.log'),'--exit-status',str(d/'status'),'--normalized-output',str(d/'norm.json')],cwd=t,capture_output=True,text=True);print(c.returncode,c.stdout.strip(),c.stderr.strip())"` — run from the repository root.

Value at emission: ``0 npm audit policy accepted 1 advisory paths with 1 approved exceptions.``

#### What to do

1. Either take an upstream bump that moves `qs` out of the vulnerable range, or record a reviewed, expiring policy exception with its measurement — `"exceptions": []` is the documented default and the gate is behaving correctly by refusing. Do not silence the gate.
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `design-prototype/tools/quality/npm-audit-policy.json`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] The test modules that read the changed files exit 0 (named in the worker report)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-30: Verification fan-out is unbounded by anything but the harness's concurrency cap, and this host's slowest module triples under load, so seven concurren…

**Source:** docs/audits/operator-findings-20260904-1913-verifiers-have-no-cost-rule.md#OP-02
**Severity/Priority:** medium
**Workstream:** I — npm-audit-policy.json
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**Verification fan-out is unbounded by anything but the harness's concurrency cap, and this host's slowest module triples under load, so seven concurrent verifiers can cost more wall clock than three.** The same unchanged module has been measured at **292.3, 158.8, 101.5 and 111.5 s** across four runs on this host with no code change between them; the variance is contention. Seven verifiers were launched at once because the admission rule requires one pinned base and separate workflows would interrupt each other — both true, and neither implies seven at once rather than three then four at the same base. Outcome: the verification launch states a width, derived from the target repository's own slowest declared gate rather than from the concurrency cap, and the reason is recorded where the launch is planned. (emitted 2026-09-04, not verified.)

#### Reading at guide time

``python3 -c "import pathlib,re;t=pathlib.Path('docs/audits/operator-findings-20260904-1913-verifiers-have-no-cost-rule.md').read_text();m=re.search(r'^\\| `' + re.escape('docs/audits/operator-findings-20260904-1913-verifiers-have-no-cost-rule.md#OP-02') + r'` \\|(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip('|').split('|')] if m else [];rh=cells[1] if len(cells)>1 else '';print({'effects_row_cells':len(cells),'read_how_names_an_executable':bool(re.search(r'python3 (-c|-m unittest)',rh)),'source_row_present':bool(m)})"`` — run from the repository root.

Value at emission: ``{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}``

#### What to do

1. Re-run the reading above at the round's base commit and record, in your workstream report under a heading naming `IMPL-30` and `docs/audits/operator-findings-20260904-1913-verifiers-have-no-cost-rule.md#OP-02`, the exact command, its output and the commit it ran at. **Change no bytes**: this card creates and modifies no file, and the orchestrator carries your reading into the implementation report's own `## Card results` evidence cell, where the verifier re-runs it (`docs/audits/pragmatic-review-report-v2.md#CR-03`). If the reading does not return its target at that commit, this card is not measurement-only: do the repair the row's recommendation names inside the files this agent owns and record both readings.
2. The row's recommendation, for the reader: the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report

#### Scope
- Files: none — a measurement-only card changes no bytes
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The workstream report carries this card's reading, its output and the commit it ran at
- [ ] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [ ] This card changed no bytes (`git status --porcelain` names none of its own)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-31: That finding's `Read how` opens only `review-cycle/SKILL.md`, while the card's deliverable is `references/continuous-mode.md`.

**Source:** docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md#IV-01
**Severity/Priority:** medium
**Workstream:** I — npm-audit-policy.json
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

That finding's `Read how` opens only `review-cycle/SKILL.md`, while the card's deliverable is `references/continuous-mode.md`. Re-measured by me at this base, not taken from the report: I deleted the entire 18,235 B contract file and re-ran the recorded reading verbatim — it returned the **identical passing value** `{'continuous_mode': 5, 'decision_register': 2, 'control_terminators_present': True}`. On that same tree `python3 -m unittest tests.test_continuous_mode_contract` went from 34 tests OK to 1 failure and 27 errors. The observable therefore cannot distinguish the deliverable existing from it being absent, and an `outcome-review` reading it as a status field would report success over a deleted contract. Restored and sha256-verified: `a8ab67b9…c2c7` on both sides. (emitted 2026-09-04, unplanned.)

#### Reading at guide time

``python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md').read_text();m=re.search(r'^\\| `' + re.escape('docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md#IV-01') + r'` \\|(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip('|').split('|')] if m else [];rh=cells[1] if len(cells)>1 else '';print({'effects_row_cells':len(cells),'read_how_names_an_executable':bool(re.search(r'python3 (-c|-m unittest)',rh)),'source_row_present':bool(m)})"`` — run from the repository root.

Value at emission: ``{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}``

#### What to do

1. Re-run the reading above at the round's base commit and record, in your workstream report under a heading naming `IMPL-31` and `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md#IV-01`, the exact command, its output and the commit it ran at. **Change no bytes**: this card creates and modifies no file, and the orchestrator carries your reading into the implementation report's own `## Card results` evidence cell, where the verifier re-runs it (`docs/audits/pragmatic-review-report-v2.md#CR-03`). If the reading does not return its target at that commit, this card is not measurement-only: do the repair the row's recommendation names inside the files this agent owns and record both readings.
2. The row's recommendation, for the reader: The finding and the guide are committed and immutable, so the recipe cannot be edited in place. Re-word the observable wherever it is next owned to read `references/continuous-mode.md` itself — the requirement identifiers `R1`–`R14` are the structural anchor — and record `tests/test_continuous_mode_contract.py`, not the substring count, as this card's evidence. For `outcome-review`.

#### Scope
- Files: none — a measurement-only card changes no bytes
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The workstream report carries this card's reading, its output and the commit it ran at
- [ ] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [ ] This card changed no bytes (`git status --porcelain` names none of its own)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-32: `test_step_six_names_the_shipped_invocation` asserts `"tools/worker_terminal_record.py --manifest" in collapsed`, and `--manifest` is a prefix of `--m…

**Source:** docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-03
**Severity/Priority:** medium
**Workstream:** J — test_worker_terminal_record.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

`test_step_six_names_the_shipped_invocation` asserts `"tools/worker_terminal_record.py --manifest" in collapsed`, and `--manifest` is a **prefix** of `--manifest-path`. Renaming the shipped flag leaves the assertion green: measured under managed probe `P22` (mutation applied, module ran, reddened set **empty**, verdict `refused` on `temp-root-contained`) and proven independently by evaluating the assertion itself on the mutated text, which returns `True`. This is the same substring class `#IMPL-21` was written to remove, applied to a flag name rather than a number. (emitted 2026-09-03, verification open.)

#### Reading at guide time

`python3 -c "import pathlib;t=pathlib.Path('start-impl/SKILL.md').read_text(encoding='utf-8');m=t.replace('tools/worker_terminal_record.py --manifest <ownership manifest>','tools/worker_terminal_record.py --manifest-path <ownership manifest>');print('survives_rename:', 'tools/worker_terminal_record.py --manifest' in ' '.join(m.split()))"` — run from the repository root.

Value at emission: ``survives_rename: True``

#### What to do

1. Anchor the assertion to the flag as a whole token — assert the collapsed text contains `--manifest <` (or match on the token list the sibling loop already builds) — and add the mutated form as a negative case so the rename reddens.
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_worker_terminal_record.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_worker_terminal_record` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-33: The delivered guide schedules a declared blocker in a LATER wave than the card it blocks on 20 distinct edges (21 occurrences), and 11 further edges a…

**Source:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-11
**Severity/Priority:** medium
**Workstream:** J — test_worker_terminal_record.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

The delivered guide schedules a declared blocker in a LATER wave than the card it blocks on 20 distinct edges (21 occurrences), and 11 further edges are asymmetric between `- Blocked by:` and `- Blocks:`. Examples: `IMPL-15`/`IMPL-17`/`IMPL-84` at wave 8 blocked by `IMPL-14` at wave 11; `IMPL-25` at 20 by `IMPL-24` at 28; `IMPL-52` at 15 by `IMPL-48`/`IMPL-49` at 28; `IMPL-67`..`IMPL-70` at 32 and `IMPL-71` at 33 by `IMPL-66` at 34. The sharpest case is invisible to any packer that reads only `Blocked by:`: `IMPL-83` sits at wave 6 and declares `Blocks: IMPL-13`, while `IMPL-13` — the chapter's single context-budget re-record, whose byte-exact remeasure requires every byte-changing card of the chapter to have landed — sits at wave 4 and names only `IMPL-8`/`9`/`10`/`11`. `IMPL-20`'s `- Blocked by:` names `IMPL-21` twice. The round's `## Deviations from plan` item 16 accounts for three in… (emitted 2026-09-01, verification open.)

#### Reading at guide time

`python3 -c "import re;t=open('docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md').read();parts=re.split(r'(?m)^### (IMPL-[0-9]+)',t)[1:];pairs=list(zip(parts[0::2],parts[1::2]));wave={c:int(m.group(1)) for c,b in pairs if (m:=re.search(r'[*][*]Wave:[*][*]\s*([0-9]+)',b))};blocked={c:(re.findall(r'IMPL-[0-9]+',m.group(1)) if (m:=re.search(r'- Blocked by:(.*)',b)) else []) for c,b in pairs};print(sum(1 for c,bs in blocked.items() for b in bs if b in wave and c in wave and wave[b]>wave[c]))"` — run from the repository root.

Value at emission: ``21``

#### What to do

1. Re-run the reading above at the round's base commit and record, in your workstream report under a heading naming `IMPL-33` and `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-11`, the exact command, its output and the commit it ran at. **Change no bytes**: this card creates and modifies no file, and the orchestrator carries your reading into the implementation report's own `## Card results` evidence cell, where the verifier re-runs it (`docs/audits/pragmatic-review-report-v2.md#CR-03`). If the reading does not return its target at that commit, this card is not measurement-only: do the repair the row's recommendation names inside the files this agent owns and record both readings.
2. The row's recommendation, for the reader: Make the packer read both directions and refuse a plan whose dependency graph disagrees with its own wave order, rather than relying on an integrator to spot inversions at launch. That is `IMPL-86`'s subject; running it is the repair.

#### Scope
- Files: none — a measurement-only card changes no bytes
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The workstream report carries this card's reading, its output and the commit it ran at
- [ ] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [ ] This card changed no bytes (`git status --porcelain` names none of its own)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-34: Same two unmet DoD bullets as `IV-02`, for the goal reader.

**Source:** docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-06
**Severity/Priority:** medium
**Workstream:** J — test_worker_terminal_record.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

Same two unmet DoD bullets as `IV-02`, for the goal reader. Measured census, absent from the report: 34 tests, 13 `staged-artifact` / 6 `corpus-sweep` / 15 `whole-tree`, 0 undeclared, 19 selected. (emitted 2026-09-04, unplanned.)

#### Reading at guide time

``python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md').read_text();m=re.search(r'^\\| `' + re.escape('docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-06') + r'` \\|(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip('|').split('|')] if m else [];rh=cells[1] if len(cells)>1 else '';print({'effects_row_cells':len(cells),'read_how_names_an_executable':bool(re.search(r'python3 (-c|-m unittest)',rh)),'source_row_present':bool(m)})"`` — run from the repository root.

Value at emission: ``{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}``

#### What to do

1. Re-run the reading above at the round's base commit and record, in your workstream report under a heading naming `IMPL-34` and `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-06`, the exact command, its output and the commit it ran at. **Change no bytes**: this card creates and modifies no file, and the orchestrator carries your reading into the implementation report's own `## Card results` evidence cell, where the verifier re-runs it (`docs/audits/pragmatic-review-report-v2.md#CR-03`). If the reading does not return its target at that commit, this card is not measurement-only: do the repair the row's recommendation names inside the files this agent owns and record both readings.
2. The row's recommendation, for the reader: Record the census and the two-sided narrowing demonstration. Repair stays on this guide as `#IMPL-6`.

#### Scope
- Files: none — a measurement-only card changes no bytes
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The workstream report carries this card's reading, its output and the commit it ran at
- [ ] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [ ] This card changed no bytes (`git status --porcelain` names none of its own)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-35: The `unmeasurable` guarantee is bound only to the prose sentence `TAGLESS_BRANCH` matches; the shipped executable reading block is `compile()`d and fr…

**Source:** docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-04
**Severity/Priority:** medium
**Workstream:** K — SKILL.md, test_outcome_review_achieved_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

The `unmeasurable` guarantee is bound only to the **prose** sentence `TAGLESS_BRANCH` matches; the shipped executable reading block is `compile()`d and fragment-checked for `git`, `log`, `### Guide execution wave` and `- **Agent `, none of which is the output literal. Changing the block's `print("unmeasurable - no per-wave agent card tags")` to `print("0 collisions")` — the exact defect `#IMPL-3` DoD bullet 2 exists to catch — leaves the module green: measured under a managed probe (reddened set **empty**, verdict `refused` on `temp-root-contained`) and confirmed statically from the compile-only assertion. An operator running the shipped recipe would read `0 collisions` where nothing was measured. (emitted 2026-09-03, verification open.)

#### Reading at guide time

`python3 -c "import pathlib;p=pathlib.Path('outcome-review/SKILL.md');t=p.read_text(encoding='utf-8');p.write_text(t.replace(chr(39)+'unmeasurable - no per-wave agent card tags'+chr(39), chr(39)+'0 collisions'+chr(39)), encoding='utf-8')" && python3 -m unittest tests.test_outcome_review_achieved_contract > /tmp/iv04.log 2>&1; echo mutated_exit=$?; git checkout -- outcome-review/SKILL.md` — run from the repository root.

Value at emission: ``mutated_exit=0``

#### What to do

1. Assert the block's own tagless output literal alongside the prose sentence — the same string in both places, checked in both — or execute the block's tagless branch against a fixture round record instead of only compiling it.
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `outcome-review/SKILL.md`, `tests/test_outcome_review_achieved_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_outcome_review_achieved_contract tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-36: The records are named into `docs/impl-guides/`, which holds immutable lifecycle artifacts, so live run state and committed evidence share one namespac…

**Source:** docs/audits/operator-findings-20260904-1925-loop-state-lives-outside-the-repository.md#OP-02
**Severity/Priority:** medium
**Workstream:** K — SKILL.md, test_outcome_review_achieved_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**The records are named into `docs/impl-guides/`, which holds immutable lifecycle artifacts, so live run state and committed evidence share one namespace and neither reads as what it is.** Measured: `docs/` has **5** subdirectories — `audits`, `impl-guides`, `learnings`, `proposals`, `specs` — and **0** is named for a running cycle's own state. A ledger, a decision register and a failure register are none of those five things: they are live, appended during a run, and superseded by the next run, while everything in `docs/impl-guides/` is immutable once committed and everything in `docs/audits/` owns finding identity. Mixing them puts a file that is meant to grow beside files the immutability guard forbids rewriting. Outcome: the durable records move to their own directory, the contract names it, and the distinction between live run state and committed lifecycle evidence is visible from t… (emitted 2026-09-04, not verified.)

#### Reading at guide time

``python3 -c "import pathlib,re;t=pathlib.Path('docs/audits/operator-findings-20260904-1925-loop-state-lives-outside-the-repository.md').read_text();m=re.search(r'^\\| `' + re.escape('docs/audits/operator-findings-20260904-1925-loop-state-lives-outside-the-repository.md#OP-02') + r'` \\|(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip('|').split('|')] if m else [];rh=cells[1] if len(cells)>1 else '';print({'effects_row_cells':len(cells),'read_how_names_an_executable':bool(re.search(r'python3 (-c|-m unittest)',rh)),'source_row_present':bool(m)})"`` — run from the repository root.

Value at emission: ``{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}``

#### What to do

1. Re-run the reading above at the round's base commit and record, in your workstream report under a heading naming `IMPL-36` and `docs/audits/operator-findings-20260904-1925-loop-state-lives-outside-the-repository.md#OP-02`, the exact command, its output and the commit it ran at. **Change no bytes**: this card creates and modifies no file, and the orchestrator carries your reading into the implementation report's own `## Card results` evidence cell, where the verifier re-runs it (`docs/audits/pragmatic-review-report-v2.md#CR-03`). If the reading does not return its target at that commit, this card is not measurement-only: do the repair the row's recommendation names inside the files this agent owns and record both readings.
2. The row's recommendation, for the reader: the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report

#### Scope
- Files: none — a measurement-only card changes no bytes
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The workstream report carries this card's reading, its output and the commit it ran at
- [ ] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [ ] This card changed no bytes (`git status --porcelain` names none of its own)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-37: The `OP-01` reading the implementation report cites as the evidence for eight of its nine cards is blind to the regression it exists to detect.

**Source:** docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-01
**Severity/Priority:** medium
**Workstream:** K — SKILL.md, test_outcome_review_achieved_contract.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

The `OP-01` reading the implementation report cites as the evidence for eight of its nine cards is **blind to the regression it exists to detect**. Its predicate is the substring `gate_scope` in a module's source, so a module that imports the helper and declares nothing — or, as I measured, one whose `load_tests = gate_scope_load_tests()` line is deleted while the import stays — is still counted as scoped. Measured by me as sample `F-04`: with the mechanism disabled the review-cycle reader runs all **40** tests under the staged-artifact selector instead of 35, and the reading still returns `{'unscoped_gate_readers': 0, 'tests_they_run_whole': 0, 'control_report_reader_excluded': True}`. The guide anticipated this in `#IMPL-1`'s own Reading-at-guide-time note — "this card is exactly where that proxy is weakest" — and directed the reader to the census bullets instead; the implementation re… (emitted 2026-09-04, unplanned.)

#### Reading at guide time

`python3 -c "import pathlib;t=pathlib.Path('tests/test_review_cycle_change_brief_contract.py').read_text();m=t.replace('load_tests = gate_scope_load_tests()','# disabled');print('reading_still_clean:', 'gate_scope' in m);print('negative_control:', 'gate_scope' in m.replace('gate_scope','REMOVED'))"` — run from the repository root.

Value at emission: ``negative_control: False``

#### What to do

1. Re-run the reading above at the round's base commit and record, in your workstream report under a heading naming `IMPL-37` and `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-01`, the exact command, its output and the commit it ran at. **Change no bytes**: this card creates and modifies no file, and the orchestrator carries your reading into the implementation report's own `## Card results` evidence cell, where the verifier re-runs it (`docs/audits/pragmatic-review-report-v2.md#CR-03`). If the reading does not return its target at that commit, this card is not measurement-only: do the repair the row's recommendation names inside the files this agent owns and record both readings.
2. The row's recommendation, for the reader: Do not repair the committed reading — it is immutable. Where this observable is next carried (an `outcome-review` of `#OP-01` is the obvious place), replace it with the behavioural reader that already exists and already works: `_unscoped_markdown_readers()` in `tests/test_lifecycle_gate_dispatch.py`, which imports each derived module and exercises its real `load_tests` under the selector. It returns `{}` today and named the disabled module by path under `F-03`. One call, no new mechanism.

#### Scope
- Files: none — a measurement-only card changes no bytes
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The workstream report carries this card's reading, its output and the commit it ran at
- [ ] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [ ] This card changed no bytes (`git status --porcelain` names none of its own)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-38: `child_environment` returns `{os.environ, "COVERAGE_FILE": …}` and never strips `LIFECYCLE_GATE_SCOPE`, which `tools/lifecycle_gate_dispatch.py:72` de…

**Source:** docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-06
**Severity/Priority:** medium
**Workstream:** L — concurrent_test_run.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

`child_environment` returns `{**os.environ, "COVERAGE_FILE": …}` and never strips `LIFECYCLE_GATE_SCOPE`, which `tools/lifecycle_gate_dispatch.py:72` defines and `tests/test_report_content_contract.py`'s `load_tests` reads to select a gate class. An operator who exported that variable globally would silently narrow the **whole-tree** run — the one gate that must never narrow — and the run would still print a green summary over a smaller set. Latent, not live: nothing in the toolkit exports it today, the dispatcher sets it per child. Flagged by wave 2's worker, deliberately not fixed because the file is outside that card's declared set. (emitted 2026-09-03, verification open.)

#### Reading at guide time

`python3 -c "import os,sys,pathlib;sys.path.insert(0,'.');os.environ['LIFECYCLE_GATE_SCOPE']='staged-artifact';import importlib;m=importlib.import_module('tools.concurrent_test_run');print('child_inherits_selector:', 'LIFECYCLE_GATE_SCOPE' in m.child_environment(pathlib.Path('.'),'tests.test_report_content_contract'))"` — run from the repository root.

Value at emission: ``child_inherits_selector: False``

#### What to do

1. Strip `LIFECYCLE_GATE_SCOPE` in `child_environment` (one line), and assert it: a test that sets the variable in the parent environment and shows the child's environment does not carry it.
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tools/concurrent_test_run.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_gate_scope tests.test_goal_loop_contract tests.test_lifecycle_gate_dispatch` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-39: The round committed a defective implementation report at `fa057b8`, then superseded it at `7f0ffe6` and left the original tracked.

**Source:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-01
**Severity/Priority:** critical
**Workstream:** L — concurrent_test_run.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

The round committed a defective implementation report at `fa057b8`, then superseded it at `7f0ffe6` and left the original tracked. `tests.test_report_content_contract` is a corpus sweep, so the superseded report is still read and still fails: 2 dedicated failures plus one item inside the shared `ProbeRowPerDodNamedProbeTests` corpus test. The operator brief recorded 12 failures in this module; I measure 14, and the two extra are this. Superseding does not clear the red, and there is no route that both keeps the immutability guarantee and removes the defects. (emitted 2026-09-01, verification open.)

#### Reading at guide time

`python3 -c "import subprocess;r=subprocess.run(['python3','-m','unittest','tests.test_report_content_contract'],capture_output=True,text=True);print(sum(1 for line in (r.stdout+r.stderr).splitlines() if line.startswith('FAIL:') and '20260904-0424' in line))"` — run from the repository root.

Value at emission: ``0``

#### What to do

1. Re-run the reading above at the round's base commit and record, in your workstream report under a heading naming `IMPL-39` and `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-01`, the exact command, its output and the commit it ran at. **Change no bytes**: this card creates and modifies no file, and the orchestrator carries your reading into the implementation report's own `## Card results` evidence cell, where the verifier re-runs it (`docs/audits/pragmatic-review-report-v2.md#CR-03`). If the reading does not return its target at that commit, this card is not measurement-only: do the repair the row's recommendation names inside the files this agent owns and record both readings.
2. The row's recommendation, for the reader: Decide the boundary explicitly rather than by accretion: either record `…-0424.md` in a pre-rule baseline the way `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json` already does for guides, or add the rule that a report superseded inside its own round is excluded from the post-rule corpus by its own `**Supersedes:**` field. Do not widen the whole-module baseline.

#### Scope
- Files: none — a measurement-only card changes no bytes
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The workstream report carries this card's reading, its output and the commit it ran at
- [ ] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [ ] This card changed no bytes (`git status --porcelain` names none of its own)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-40: Same two unmet DoD bullets as `IV-02`, for the review-cycle reader.

**Source:** docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-07
**Severity/Priority:** medium
**Workstream:** L — concurrent_test_run.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

Same two unmet DoD bullets as `IV-02`, for the review-cycle reader. Measured census, absent from the report: 40 tests, 34 `staged-artifact` / 1 `corpus-sweep` / 5 `whole-tree`, 0 undeclared, 35 selected, confirmed end to end in real subprocesses (unset 40, staged 35, whole-tree 6). (emitted 2026-09-04, unplanned.)

#### Reading at guide time

``python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md').read_text();m=re.search(r'^\\| `' + re.escape('docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-07') + r'` \\|(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip('|').split('|')] if m else [];rh=cells[1] if len(cells)>1 else '';print({'effects_row_cells':len(cells),'read_how_names_an_executable':bool(re.search(r'python3 (-c|-m unittest)',rh)),'source_row_present':bool(m)})"`` — run from the repository root.

Value at emission: ``{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}``

#### What to do

1. Re-run the reading above at the round's base commit and record, in your workstream report under a heading naming `IMPL-40` and `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-07`, the exact command, its output and the commit it ran at. **Change no bytes**: this card creates and modifies no file, and the orchestrator carries your reading into the implementation report's own `## Card results` evidence cell, where the verifier re-runs it (`docs/audits/pragmatic-review-report-v2.md#CR-03`). If the reading does not return its target at that commit, this card is not measurement-only: do the repair the row's recommendation names inside the files this agent owns and record both readings.
2. The row's recommendation, for the reader: Record the census and the two-sided narrowing demonstration. Repair stays on this guide as `#IMPL-7`.

#### Scope
- Files: none — a measurement-only card changes no bytes
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The workstream report carries this card's reading, its output and the commit it ran at
- [ ] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [ ] This card changed no bytes (`git status --porcelain` names none of its own)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-41: No canonical `worker-terminal-receipt-v1` was produced for any worker of this round: the wave gate `#IMPL-6` shipped was never invoked, no wave sectio…

**Source:** docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-08
**Severity/Priority:** medium
**Workstream:** M — worker_terminal_record.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

No canonical `worker-terminal-receipt-v1` was produced for any worker of this round: the wave gate `#IMPL-6` shipped was never invoked, no wave section of the round record carries its exit status, and the reader's own sweep over preserved agent transcripts still returns `0`. The consequence is stated but not repaired: per-wave ownership was checked by file-set comparison and is disjoint in fact, while the "global changed set equals the validated union of per-worker sets" equality has no end-of-round recomputation for this round. A round that ships the enforcement and then walks past it leaves the same prose-only obligation the finding was raised about. (emitted 2026-09-03, verification open.)

#### Reading at guide time

`python3 -c "import pathlib;q=chr(34);root=pathlib.Path('/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills');key=q+'schema'+q;want='worker-terminal-receipt-v1';n=sum(1 for f in root.rglob('agent-*.jsonl') if want in f.read_text(errors='ignore') and key in f.read_text(errors='ignore'));print('transcripts carrying a canonical receipt object:',n)"` — run from the repository root.

Value at emission: ``transcripts carrying a canonical receipt object: 0``

#### What to do

1. Make the wave gate's invocation a step the orchestrator cannot skip silently — its exit status recorded per wave in the round record, with a missing status refused the way a missing record is — and run it retroactively over this round's preserved per-agent transcripts to produce the ownership equality it owes.
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tools/worker_terminal_record.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_runtime_execution_contract tests.test_worker_terminal_record` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-42: The round's own implementation report, committed at `cbc3dec`, reddens `tests.test_report_content_contract` with 8 failures in 5 classes: (a) `Cost ve…

**Source:** docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-01
**Severity/Priority:** critical
**Workstream:** M — worker_terminal_record.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

The round's own implementation report, committed at `cbc3dec`, reddens `tests.test_report_content_contract` with 8 failures in 5 classes: (a) `Cost vector` names the prompt/context byte dimension and states no value; (b) `Reasoning tier applied` names no model; (c) `Installation` records no `tracked N` count; (d) a confirmation-style measurement claim carries neither a quoted sentence nor a recorded command result; (e) `#IMPL-15` DoD bullet 5, `#IMPL-20` DoD bullet 3 and `#IMPL-21` DoD bullet 2 each name a probe with no `## Probe results` row and no stated no-probe reason. The gate never saw it: the round's integration reading was taken at `575ebff`, one commit before the report existed. (emitted 2026-09-03, unplanned.)

#### Reading at guide time

`python3 -m unittest tests.test_report_content_contract > /tmp/iv01.log 2>&1; echo module_exit=$?; grep -c '^FAIL:' /tmp/iv01.log; grep -c 'merged-review-v6-impl-guide-20260903-2234-impl-report-20260904-0152' /tmp/iv01.log` — run from the repository root.

Value at emission: ``0``

#### What to do

1. Re-run the reading above at the round's base commit and record, in your workstream report under a heading naming `IMPL-42` and `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-01`, the exact command, its output and the commit it ran at. **Change no bytes**: this card creates and modifies no file, and the orchestrator carries your reading into the implementation report's own `## Card results` evidence cell, where the verifier re-runs it (`docs/audits/pragmatic-review-report-v2.md#CR-03`). If the reading does not return its target at that commit, this card is not measurement-only: do the repair the row's recommendation names inside the files this agent owns and record both readings.
2. The row's recommendation, for the reader: The report is committed and immutable, so the repair is the one the guard's own messages name: record an exception for each class naming this finding (`COST_VECTOR_EXCEPTIONS`, the model-row exception list, and the corresponding installation/confirmation/probe-row lists), or scope each corpus rule at this report's adding commit. Separately, make the round's own artifacts a gate input before the commit that carries them, so the next report is measured with itself staged.

#### Scope
- Files: none — a measurement-only card changes no bytes
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The workstream report carries this card's reading, its output and the commit it ran at
- [ ] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [ ] This card changed no bytes (`git status --porcelain` names none of its own)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-43: The card's own recorded acceptance reading — `contract_files_requiring_a_failure_record_at_observation` at least 1 — cannot distinguish this card's de…

**Source:** docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805-verify-report-20260904-1855.md#IV-01
**Severity/Priority:** medium
**Workstream:** M — worker_terminal_record.py
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

The card's own recorded acceptance reading — `contract_files_requiring_a_failure_record_at_observation` at least 1 — cannot distinguish this card's delivered row existing from it being deleted. Independently re-measured (`## Card walk` above): removing the entire delivered `references/continuous-mode.md` failure-register row drops the reading only from 2 to 1, because `session-learnings/SKILL.md`'s own generic phrase ("a run's own durable failure register," added one wave earlier by `merged-review-v7#IMPL-7` in anticipation of this card) independently satisfies the same regex. DoD bullet 1's literal "at least 1" threshold is met either way, so a reader who trusted bullet 1 alone would certify a total removal of the delivered artifact as done. The guide's own text anticipated exactly this weakness in writing (`Reading at guide time`: "necessary and never sufficient"), and DoD bullets 2-5… (emitted 2026-09-04, unplanned.)

#### Reading at guide time

``python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805-verify-report-20260904-1855.md').read_text();m=re.search(r'^\\| `' + re.escape('docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805-verify-report-20260904-1855.md#IV-01') + r'` \\|(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip('|').split('|')] if m else [];rh=cells[1] if len(cells)>1 else '';print({'effects_row_cells':len(cells),'read_how_names_an_executable':bool(re.search(r'python3 (-c|-m unittest)',rh)),'source_row_present':bool(m)})"`` — run from the repository root.

Value at emission: ``{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}``

#### What to do

1. Re-run the reading above at the round's base commit and record, in your workstream report under a heading naming `IMPL-43` and `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805-verify-report-20260904-1855.md#IV-01`, the exact command, its output and the commit it ran at. **Change no bytes**: this card creates and modifies no file, and the orchestrator carries your reading into the implementation report's own `## Card results` evidence cell, where the verifier re-runs it (`docs/audits/pragmatic-review-report-v2.md#CR-03`). If the reading does not return its target at that commit, this card is not measurement-only: do the repair the row's recommendation names inside the files this agent owns and record both readings.
2. The row's recommendation, for the reader: Nothing to repair on the delivered artifact — DoD bullets 2-5 already gate a real removal. Where this pattern recurs, treat a regex/substring source reading as a necessary, never sufficient, precondition and require at least one DoD bullet whose test asserts on the artifact's own file, as bullets 2 and 4 of this card already do; consider noting the "necessary, never sufficient" framing as a standing convention in `references/review-lifecycle.md` beside the existing `Read how` proxy-declaration rule.

#### Scope
- Files: none — a measurement-only card changes no bytes
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The workstream report carries this card's reading, its output and the commit it ran at
- [ ] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [ ] This card changed no bytes (`git status --porcelain` names none of its own)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-44: The published quality-gate block's `npm audit` policy step exits 1: `UNAPPROVED_ADVISORY: advisory 1158506 in package qs`, and behind it a high-severi…

**Source:** docs/impl-guides/stranded-work-recovery-verify-report-20260902-2052.md#IV-01
**Severity/Priority:** medium
**Workstream:** N — package-lock.json
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

The published quality-gate block's `npm audit` policy step exits 1: `UNAPPROVED_ADVISORY: advisory 1158506 in package qs`, and behind it a high-severity `fast-uri` set (1158521, 1158524, 1158527, 1158530) plus `body-parser` and `express`, all transitive through `firebase-tools@15.26.0` with `fixAvailable: true`. `quality/npm-audit-policy.json` has `"exceptions": []`, so the gate stays red until the tree moves or an exception is reviewed in. Nothing in the repository changed — the same check read rc 0 at `28b68c5` five hours earlier. (emitted 2026-09-02, unplanned.)

#### Reading at guide time

``python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/stranded-work-recovery-verify-report-20260902-2052.md').read_text();m=re.search(r'^\\| `' + re.escape('docs/impl-guides/stranded-work-recovery-verify-report-20260902-2052.md#IV-01') + r'` \\|(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip('|').split('|')] if m else [];rh=cells[1] if len(cells)>1 else '';print({'effects_row_cells':len(cells),'read_how_names_an_executable':bool(re.search(r'python3 (-c|-m unittest)',rh)),'source_row_present':bool(m)})"`` — run from the repository root.

Value at emission: ``{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}``

#### What to do

1. Refresh the lockfile to the fixed transitive versions and re-run the policy check; where a fix is unavailable, record a reviewed, dated exception in `quality/npm-audit-policy.json` naming the advisory and why it does not reach shipped product.
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `design-prototype/tools/package-lock.json`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_project_context_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-45: The delivery family's structured component arithmetic no longer sums to its live maximum, and the gap is 5,134 B.

**Source:** docs/audits/operator-findings-20260903-1225-flow-speed-receipt-owed.md#OP-02
**Severity/Priority:** medium
**Workstream:** N — package-lock.json
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**The delivery family's structured component arithmetic no longer sums to its live maximum, and the gap is 5,134 B.** Measured: the test asserts `163109 != 157975`. The live maximum is correct and re-derived every re-record; the structured components that are supposed to explain it have not been extended as this round's eight re-records moved the figure. A recorded arithmetic that no longer reaches its own total is worse than an absent one, because it reads as an explanation. Outcome: the structured components sum to the recorded maximum, or the discrepancy is itself a recorded component with its reason. (emitted 2026-09-03, unplanned.)

#### Reading at guide time

``python3 -c "import pathlib,re;t=pathlib.Path('docs/audits/operator-findings-20260903-1225-flow-speed-receipt-owed.md').read_text();m=re.search(r'^\\| `' + re.escape('docs/audits/operator-findings-20260903-1225-flow-speed-receipt-owed.md#OP-02') + r'` \\|(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip('|').split('|')] if m else [];rh=cells[1] if len(cells)>1 else '';print({'effects_row_cells':len(cells),'read_how_names_an_executable':bool(re.search(r'python3 (-c|-m unittest)',rh)),'source_row_present':bool(m)})"`` — run from the repository root.

Value at emission: ``{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}``

#### What to do

1. Re-run the reading above at the round's base commit and record, in your workstream report under a heading naming `IMPL-45` and `docs/audits/operator-findings-20260903-1225-flow-speed-receipt-owed.md#OP-02`, the exact command, its output and the commit it ran at. **Change no bytes**: this card creates and modifies no file, and the orchestrator carries your reading into the implementation report's own `## Card results` evidence cell, where the verifier re-runs it (`docs/audits/pragmatic-review-report-v2.md#CR-03`). If the reading does not return its target at that commit, this card is not measurement-only: do the repair the row's recommendation names inside the files this agent owns and record both readings.
2. The row's recommendation, for the reader: the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report

#### Scope
- Files: none — a measurement-only card changes no bytes
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The workstream report carries this card's reading, its output and the commit it ran at
- [ ] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [ ] This card changed no bytes (`git status --porcelain` names none of its own)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-46: That finding's recorded `Read how` is a whole-file first-occurrence replace, `t.replace('proceed','halt',1)`, over `references/runtime-execution.md`.

**Source:** docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-07
**Severity/Priority:** medium
**Workstream:** N — package-lock.json
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

That finding's recorded `Read how` is a whole-file first-occurrence replace, `t.replace('proceed','**halt**',1)`, over `references/runtime-execution.md`. Re-measured by me at this commit: the first lowercase `proceed` is at byte offset **32543**, **line 461** — the single-tier launch-call sentence in `## Step 2` — while the recovery block the finding is about is at line 604. The recipe therefore mutates the wrong sentence and, at the finding's own base, already returned a non-zero status from an unrelated assertion, so its recorded `Value at emission: mutated_exit=0` does not hold and the non-zero it returns comes from the wrong place. It does not fail loudly; it **passes for the wrong reason**, and a verifier re-running it would conclude the guard works. (emitted 2026-09-03, verification open.)

#### Reading at guide time

`python3 -c "import pathlib;t=pathlib.Path('references/runtime-execution.md').read_text(encoding='utf-8');i=t.find('proceed');print('offset',i,'line',t[:i].count(chr(10))+1);print('recovery_block_line',[n for n,l in enumerate(t.splitlines(),1) if 'report the new HEAD, and **proceed**' in l])"` — run from the repository root.

Value at emission: ``recovery_block_line [841]``

#### What to do

1. Re-run the reading above at the round's base commit and record, in your workstream report under a heading naming `IMPL-46` and `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-07`, the exact command, its output and the commit it ran at. **Change no bytes**: this card creates and modifies no file, and the orchestrator carries your reading into the implementation report's own `## Card results` evidence cell, where the verifier re-runs it (`docs/audits/pragmatic-review-report-v2.md#CR-03`). If the reading does not return its target at that commit, this card is not measurement-only: do the repair the row's recommendation names inside the files this agent owns and record both readings.
2. The row's recommendation, for the reader: The verification report is committed and immutable, so the recipe cannot be edited in place. Re-word the observable in whatever artifact next owns it to target the exact string `report the new HEAD, and **proceed** —`, which `P06` shows reddens `test_isolated_workspace_carries_the_agent_facing_recovery_block`, and record the base reading beside it.

#### Scope
- Files: none — a measurement-only card changes no bytes
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The workstream report carries this card's reading, its output and the commit it ran at
- [ ] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [ ] This card changed no bytes (`git status --porcelain` names none of its own)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-47: The report's `## Summary` line 25 and `## Card results` line 47 both cite the card's own delivery commit as `8a6782ad0d1e1a1b8e0a97c4c04dcd42a4d34ba4`…

**Source:** docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805-verify-report-20260904-1855.md#IV-02
**Severity/Priority:** low
**Workstream:** N — package-lock.json
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

The report's `## Summary` line 25 and `## Card results` line 47 both cite the card's own delivery commit as `8a6782ad0d1e1a1b8e0a97c4c04dcd42a4d34ba4`. That exact 40-character string does not resolve to any Git object: `git cat-file -e 8a6782ad0d1e1a1b8e0a97c4c04dcd42a4d34ba4^{commit}` fails with `fatal: Not a valid object name`. The real commit implementing this card is `8a6782acc3fe075d3b73fe8cd4287a73746973cb` — same 7-character abbreviation, different full hash — confirmed by its commit message ("feat: give the iteration ledger a sibling that records observed guard failures [IMPL-1]"), its diff (adds exactly the failure-register row to `references/continuous-mode.md`), and its authored date `2026-09-04T16:06:28+02:00`, which matches the report's own separately-stated date for `8a6782a` in the `Cost vector` line. This violates the instruction that any SHA a report writes must be read… (emitted 2026-09-04, unplanned.)

#### Reading at guide time

``python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805-verify-report-20260904-1855.md').read_text();m=re.search(r'^\\| `' + re.escape('docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805-verify-report-20260904-1855.md#IV-02') + r'` \\|(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip('|').split('|')] if m else [];rh=cells[1] if len(cells)>1 else '';print({'effects_row_cells':len(cells),'read_how_names_an_executable':bool(re.search(r'python3 (-c|-m unittest)',rh)),'source_row_present':bool(m)})"`` — run from the repository root.

Value at emission: ``{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}``

#### What to do

1. Re-run the reading above at the round's base commit and record, in your workstream report under a heading naming `IMPL-47` and `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805-verify-report-20260904-1855.md#IV-02`, the exact command, its output and the commit it ran at. **Change no bytes**: this card creates and modifies no file, and the orchestrator carries your reading into the implementation report's own `## Card results` evidence cell, where the verifier re-runs it (`docs/audits/pragmatic-review-report-v2.md#CR-03`). If the reading does not return its target at that commit, this card is not measurement-only: do the repair the row's recommendation names inside the files this agent owns and record both readings.
2. The row's recommendation, for the reader: Where the report is still editable, replace both occurrences of the un-proven hash with the git-verified `8a6782acc3fe075d3b73fe8cd4287a73746973cb`. The report is committed and therefore immutable in this repository's lifecycle contract, so if it has already landed, record the correction here instead, as this row does.

#### Scope
- Files: none — a measurement-only card changes no bytes
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The workstream report carries this card's reading, its output and the commit it ran at
- [ ] The reading returns its target at that commit, or the repair that makes it is recorded beside it
- [ ] This card changed no bytes (`git status --porcelain` names none of its own)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-48: A mandated gate has no rule that it is its own invocation, so one buried in a compound command returns neither output nor exit status and is re-run at…

**Source:** docs/audits/operator-findings-20260901-0751-learning-ingest.md#OP-02
**Severity/Priority:** medium
**Workstream:** Q — SKILL.md, finding_guard.py, review-lifecycle.md and 5 more
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**A mandated gate has no rule that it is its own invocation, so one buried in a compound command returns neither output nor exit status and is re-run at the same tree.** The learning records, as `Entry 2`, "4 invocations, 2 at the same tree state, the first of that pair inside `git add … && python3 … check`" — out-of-repository provenance. Measurable here is the missing rule against the surface that needs it: every `references/*.md` and every `*/SKILL.md` together document mandated-gate invocations 12 times and state zero times that such a gate runs as its own command whose exit status is read rather than chained behind another. The adjacent instructions cover a different half — `impl-verify/SKILL.md` says to read a test run's exit code rather than a live pipe, and `start-impl/SKILL.md` says to background a command exceeding the foreground bound — and neither reaches the case where the g… (emitted 2026-09-01, verification open.)

#### Reading at guide time

`python3 -c "import glob,re;ts=[open(f,encoding='utf-8').read() for f in sorted(glob.glob('references/*.md')+glob.glob('*/SKILL.md'))];r=re.compile(chr(124).join([r'gate[^\n]{0,120}?own (?:command'+chr(124)+r'invocation)',r'gate[^\n]{0,120}?separate (?:command'+chr(124)+r'invocation)',r'gate[^\n]{0,120}?(?:not'+chr(124)+r'never) chained',r'(?:own'+chr(124)+r'separate) (?:command'+chr(124)+r'invocation)[^\n]{0,120}?gate']),re.I);n=re.compile(chr(124).join([r'finding_guard\.py check',r'lifecycle_gate_dispatch\.py']),re.I);print({'standalone_gate_rules':sum(len(r.findall(t)) for t in ts),'documented_mandated_gate_invocations':sum(len(n.findall(t)) for t in ts)})"` — run from the repository root.

Value at emission: ``{'standalone_gate_rules': 4, 'documented_mandated_gate_invocations': 17}``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/worker-execution-protocol.md`, `start-impl/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-49: The read-only constraint for an evidence-gathering agent exists only in whatever the orchestrator retypes, so a fan-out that omits it is indistinguish…

**Source:** docs/audits/operator-findings-20260901-0751-learning-ingest.md#OP-03
**Severity/Priority:** medium
**Workstream:** Q — SKILL.md, finding_guard.py, review-lifecycle.md and 5 more
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**The read-only constraint for an evidence-gathering agent exists only in whatever the orchestrator retypes, so a fan-out that omits it is indistinguishable from one that carries it.** The learning records, as `Entry 4`, "14 and 14, against 15 agents and 0 mutating tool calls" — the constraint held, and it held because it was hand-authored into 14 of 15 prompts. That count is out-of-repository provenance. Measurable here: 10 tracked reference and skill files instruct an agent launch, and across every `references/*.md` and every `*/SKILL.md` there are **zero** durable rules binding a launched agent or worker to a non-writing constraint. The toolkit has a durable carrier for exactly this shape already — the worker protocol's mechanical envelope, whose SHA-256 every generated brief recomputes and blocks on — and the read-only class is not in it. This is not `docs/audits/operator-findings-20… (emitted 2026-09-01, verification open.)

#### Reading at guide time

`python3 -c "import glob,re;fs=sorted(glob.glob('references/*.md')+glob.glob('*/SKILL.md'));ts=[open(f,encoding='utf-8').read() for f in fs];r=re.compile(chr(124).join([r'(?:agent'+chr(124)+r'worker)[^\n]{0,120}?(?:read-only'+chr(124)+r'read only'+chr(124)+r'change no files'+chr(124)+r'write no files'+chr(124)+r'must not write)',r'(?:read-only'+chr(124)+r'read only'+chr(124)+r'change no files'+chr(124)+r'write no files'+chr(124)+r'must not write)[^\n]{0,120}?(?:agent'+chr(124)+r'worker)']),re.I);l=re.compile(chr(124).join([r'launch(?:es'+chr(124)+r'ed'+chr(124)+r'ing)? (?:an? '+chr(124)+r'every '+chr(124)+r'each )?(?:parallel '+chr(124)+r'sub-?)?agent']),re.I);print({'durable_read_only_agent_rules':sum(len(r.findall(t)) for t in ts),'files_instructing_an_agent_launch':sum(1 for t in ts if l.search(t))})"` — run from the repository root.

Value at emission: ``{'durable_read_only_agent_rules': 4, 'files_instructing_an_agent_launch': 11}``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/worker-execution-protocol.md`, `start-impl/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-50: `finding_guard.py check` decodes and parses every committed lifecycle artifact on every run, and the only exclusion it implements excludes nothing, so…

**Source:** docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-10
**Severity/Priority:** medium
**Workstream:** Q — SKILL.md, finding_guard.py, review-lifecycle.md and 5 more
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**`finding_guard.py check` decodes and parses every committed lifecycle artifact on every run, and the only exclusion it implements excludes nothing, so the mandatory gate's cost tracks a corpus that is immutable by contract and can only grow.** Measured at HEAD `f83ebb8`, tracked tree clean: `_discover` walks `docs/audits` and `docs/impl-guides` for `*.md` and skips a path only when `"archive"` is one of its parts; `find docs/audits docs/impl-guides -type d` returns four directories (the two roots and two `d2-fixtures`) and no `archive`, so that predicate excludes 0 of 779 artifacts. Instrumenting `pathlib.Path.read_bytes` around a real in-process `check --root . --base HEAD` shows the run decoding 779 of the 779 `.md` files present and 14,839,771 of the 14,839,771 bytes present — every artifact exactly once (779 reads for 779 files), so there is no redundant re-parse for a cache to rem… (emitted 2026-09-01, verification open.)

#### Reading at guide time

`python3 -c "import pathlib,sys,types,contextlib,io; root=pathlib.Path('.').resolve(); gp=root/'references/finding_guard.py'; g=(str(root/'docs/audits'),str(root/'docs/impl-guides')); mod=types.ModuleType('fgprobe'); mod.__file__=str(gp); sys.modules['fgprobe']=mod; exec(compile(gp.read_text(encoding='utf-8'),str(gp),'exec'),mod.__dict__); seen={}; orig=pathlib.Path.read_bytes; pathlib.Path.read_bytes=lambda self,_o=orig,_s=seen,_g=g: (_s.__setitem__(str(self),1) if str(self).endswith('.md') and str(self).startswith(_g) else None, _o(self))[1]; sys.argv=['finding_guard.py','check','--root',str(root),'--base','HEAD']; c=contextlib.redirect_stdout(io.StringIO()); c.__enter__(); mod.main(); c.__exit__(None,None,None); pathlib.Path.read_bytes=orig; pres=[p for d in ('docs/audits','docs/impl-guides') for p in (root/d).rglob('*.md')]; print('parsed',len(seen),'of',len(pres),'files;',sum(pathlib.Path(f).stat().st_size for f in seen),'of',sum(p.stat().st_size for p in pres),'bytes')" — it loads the guard as a module, counts what the real` — run from the repository root.

Value at emission: ``parsed 939 of 939 files; 22704629 of 22704629 bytes``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/finding_guard.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_dependency_contract tests.test_falsifiable_card_contract tests.test_finding_guard` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-51: The planner is told a guide execution wave may hold agents at different tiers, and the reader rejects every way of writing one, so tier becomes the wa…

**Source:** docs/audits/operator-findings-20260901-1850-wave-axis-and-per-card-tier.md#OP-01
**Severity/Priority:** critical
**Workstream:** Q — SKILL.md, finding_guard.py, review-lifecycle.md and 5 more
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**The planner is told a guide execution wave may hold agents at different tiers, and the reader rejects every way of writing one, so tier becomes the wave axis and the plan loses its parallelism.** `impl-guide/SKILL.md:236-245` is explicit that file ownership and dependencies define waves and that "With per-agent model and reasoning-effort selectors, distinct tier/profile pairs use separate agents in the same guide execution wave and do not split otherwise-independent work into another wave"; `:246` adds that a tier split happens "only when required". `references/runtime-execution.md:278-281` resolves a tier to a model and an effort **per card**, and `:326-327` requires the effort to come from the card's tier, "Never a model picked per card against an effort picked per guide execution wave". But the emitted artifact cannot say it: the wave heading carries one tier (`:410-419`) and the wa… (emitted 2026-09-01, not verified.)

#### Reading at guide time

`python3 -c "import sys;sys.path.insert(0,'.');P=chr(124);from tests.test_runtime_execution_contract import execution_plan_assignments as E;H=P+P.join(['Guide execution wave','Agents','Cards','Complexity','Reasoning','Start profile','Dependencies','Target repository','Fast lane','Wave lane','Full lane'])+P;S=P+P.join(['---']*11)+P;R=lambda t:P+P.join(['1','2','2','M',t,'default','none','r','full','full','cmd'])+P;A=lambda n,w,c,t:'- **Agent '+str(n)+' — Workstream '+w+': w** — '+c+' — files: x — complexity: M — reasoning: '+t;D=lambda t1,t2,cell,head:'## Execution plan'+chr(10)+chr(10)+'### Guide execution wave 1 — \` — run from the repository root.

Value at emission: ``/bin/sh: -c: line 1: syntax error: unexpected end of file``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `impl-guide/SKILL.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_runtime_execution_contract tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-52: The bounded artifact-name rule and the chain-head checker are mutually unsatisfiable, so no implementation report that follows a stem-minted verificat…

**Source:** docs/audits/operator-findings-20260902-1733-chain-head-filename-proxy.md#OP-01
**Severity/Priority:** critical
**Workstream:** Q — SKILL.md, finding_guard.py, review-lifecycle.md and 5 more
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**The bounded artifact-name rule and the chain-head checker are mutually unsatisfiable, so no implementation report that follows a stem-minted verification report can name its own chain head.** `references/review-lifecycle.md` now mints a lifecycle basename as `{scope-stem}-{role}-YYYYMMDD-HHMM.md`, where the stem drops every trailing `-{role}-YYYYMMDD-HHMM` group; that section states in terms that "Nothing reads ancestry out of a name" and that lineage lives in `**Source:**`. But `chain_head_violates` requires an implementation report's `Previous verification-chain head` to satisfy `head_path.startswith(f"{guide_stem}-verify-report-")`, and its own docstring names this "the filename-prefix proxy". Measured: the predicate refuses `docs/impl-guides/stranded-work-recovery-verify-report-20260902-1555.md` as a chain head for `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.m… (emitted 2026-09-02, verification open.)

#### Reading at guide time

`python3 -c "import sys;sys.path.insert(0,'.');from tests.test_report_content_contract import chain_head_violates as v;G='docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md';H='docs/impl-guides/stranded-work-recovery-verify-report-20260902-1555.md';O='docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939-verify-report-20260902-1555.md';print({'stem_minted_head_refused':v(G,H),'chained_head_accepted':not v(G,O)})"` — run from the repository root.

Value at emission: ``{'stem_minted_head_refused': False, 'chained_head_accepted': True}``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/review-lifecycle.md`, `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_report_content_contract tests.test_add_to_cycle_contract tests.test_binding_behaviour_claim_contract tests.test_context_budget_rerecord` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-53: One committed report claims probe evidence in prose over an empty `## Probe results` table, and because the corpus sweep narrows to reports added sinc…

**Source:** docs/audits/operator-findings-20260902-1740-empty-probe-table-prose-claim.md#OP-01
**Severity/Priority:** medium
**Workstream:** Q — SKILL.md, finding_guard.py, review-lifecycle.md and 5 more
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**One committed report claims probe evidence in prose over an empty `## Probe results` table, and because the corpus sweep narrows to reports added since the rule module last changed, that defect was invisible until a round changed the module — so it blocks every future rule-module change rather than only the round that found it.** Measured: `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002-impl-report-20260831-1016.md`, added at `a9527a2be51e0c517a60711323003c3198f4e0d6`, carries no `## Probe results` table at all while its line 330 reads "…reddened 5 tests", which `probe_evidence_claims` derives as the claim span `reddened`. `references/review-lifecycle.md` states the rule the report breaks — zero rows mean no claim and no evidence, and contrary prose fails. The report is committed and immutable… (emitted 2026-09-02, unplanned.)

#### Reading at guide time

`python3 -c "import sys;sys.path.insert(0,'.');import tests.test_report_content_contract as M;s=M.settled_report_paths();c=set();[c.add(r) for _p in (M.IMPLEMENTATION_REPORT_ROLE,M.VERIFICATION_REPORT_ROLE) for r,t in M.narrow_to_unsettled(M.tracked_report_corpus(M.PAYLOAD_EVIDENCE_RULE_COMMIT,role=_p)[0],s) if not M.probe_results_has_data_row(t) and M.claims_probe_evidence(t)];d=set(getattr(M,'EMPTY_PROBE_TABLE_PROSE_CLAIM_EXCEPTIONS',{}));print({'claimants_over_an_empty_table':len(c),'undischarged':len(c-d),'stale_discharges':len(d-c)})"` — run from the repository root.

Value at emission: ``{'claimants_over_an_empty_table': 0, 'undischarged': 0, 'stale_discharges': 1}``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_gate_reader_scope_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-54: Every rule governing which cards may share a guide execution wave keys on file ownership, and none keys on semantic conflict, so two cards that touch…

**Source:** docs/audits/operator-findings-20260902-2132-wave-composition.md#OP-01
**Severity/Priority:** high
**Workstream:** Q — SKILL.md, finding_guard.py, review-lifecycle.md and 5 more
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**Every rule governing which cards may share a guide execution wave keys on file ownership, and none keys on semantic conflict, so two cards that touch disjoint files while making mutually unsatisfiable claims are composed into the same wave and can both pass their own gate.** Measured: `{'wave_rules_keyed_on_file_ownership': 2, 'wave_rules_keyed_on_semantic_conflict': 0}`. The class is not hypothetical and this repository already records four instances. `CLAUDE.md` states it verbatim — "An expected-effect observable can be invalidated by a sibling card in its own package" — after a git-fan-out counting recipe measured `0` because a sibling card had made `tests/__init__.py` prepend its own shim, a non-measurement that reads like a spectacular success. `docs/impl-guides/stranded-work-recovery-verify-report-20260902-1555.md` marks `IMPL-3` `partial` because its reading "did not move in thi… (emitted 2026-09-02, unplanned.)

#### Reading at guide time

``python3 -c "import pathlib,re;t=pathlib.Path('docs/audits/operator-findings-20260902-2132-wave-composition.md').read_text();m=re.search(r'^\\| `' + re.escape('docs/audits/operator-findings-20260902-2132-wave-composition.md#OP-01') + r'` \\|(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip('|').split('|')] if m else [];rh=cells[1] if len(cells)>1 else '';print({'effects_row_cells':len(cells),'read_how_names_an_executable':bool(re.search(r'python3 (-c|-m unittest)',rh)),'source_row_present':bool(m)})"`` — run from the repository root.

Value at emission: ``{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `impl-guide/SKILL.md`, `references/runtime-execution.md`, `start-impl/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-55: The tier-split rule is contradicted by the worked example printed beside it, and the corpus follows the example rather than the rule.

**Source:** docs/audits/operator-findings-20260902-2132-wave-composition.md#OP-02
**Severity/Priority:** medium
**Workstream:** Q — SKILL.md, finding_guard.py, review-lifecycle.md and 5 more
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**The tier-split rule is contradicted by the worked example printed beside it, and the corpus follows the example rather than the rule.** `impl-guide/SKILL.md` says "Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it." A Workflow call carries per-agent model and reasoning-effort selectors, so it never requires it — under the runtime this toolkit actually uses, the split is never mandatory. Three lines below, the same file's template heads its waves with bare tier names, and guides across the corpus copy that shape. Measured: `{'rule_forbidding_a_tier_split': 1, 'template_waves_headed_by_a_bare_tier': 3, 'corpus_single_tier_waves': 128, 'corpus_mixed_tier_waves': 7}`. Mixing is already practised, so the defect is not a prohibition anyone is violating; it is the template teaching the opposite of the rule it sits beside, and the cost is… (emitted 2026-09-02, unplanned.)

#### Reading at guide time

``python3 -c "import pathlib,re;t=pathlib.Path('docs/audits/operator-findings-20260902-2132-wave-composition.md').read_text();m=re.search(r'^\\| `' + re.escape('docs/audits/operator-findings-20260902-2132-wave-composition.md#OP-02') + r'` \\|(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip('|').split('|')] if m else [];rh=cells[1] if len(cells)>1 else '';print({'effects_row_cells':len(cells),'read_how_names_an_executable':bool(re.search(r'python3 (-c|-m unittest)',rh)),'source_row_present':bool(m)})"`` — run from the repository root.

Value at emission: ``{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `impl-guide/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-56: A card ref whose path is elided with `U+2026` yields zero refs and zero problems, so the field's own "exact implementation card refs only" error never…

**Source:** docs/audits/operator-findings-20260902-2138-card-subset-reader-gaps.md#OP-03
**Severity/Priority:** medium
**Workstream:** Q — SKILL.md, finding_guard.py, review-lifecycle.md and 5 more
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**A card ref whose path is elided with `U+2026` yields zero refs and zero problems, so the field's own "exact implementation card refs only" error never fires and the field silently becomes an empty set; the failure resurfaces much later as a set-inequality error that names every card and never names the ref the reader could not read.** Measured: `{'ellipsis': (0, 0), 'control_full_path': (2, 0), 'control_id_shorthand': (2, 0)}`. `_parse_attempted_card_subset` guards with `len(card_refs) != len(refs)`, which for the elided shape is `0 != 0` — `False` — so the guard passes on emptiness. The operator is then told the three sets disagree and every card is "results-only", which is true and useless: nothing anywhere names the unreadable ref. This is a **misleading diagnostic, not a silent pass** — the guard does exit 1 and no wrong artifact is admitted — and it is filed at that severity delib… (emitted 2026-09-02, unplanned.)

#### Reading at guide time

`python3 -c "import sys;sys.path.insert(0,'references');import finding_guard as g;Q=chr(96);P='docs/impl-guides/g-impl-guide-20260831-1514.md';C={'ellipsis':Q+'…-impl-guide-20260831-1514.md#IMPL-01'+Q+', '+Q+'…-impl-guide-20260831-1514.md#IMPL-02'+Q,'control_full_path':Q+P+'#IMPL-01'+Q+', '+Q+P+'#IMPL-02'+Q,'control_id_shorthand':Q+P+'#IMPL-01'+Q+', '+Q+'#IMPL-02'+Q};print({n:(lambda p: (len(g._extract_refs(l,p)),len(p)))([]) for n,l in C.items()})"` — run from the repository root.

Value at emission: ``{'ellipsis': (0, 0), 'control_full_path': (2, 0), 'control_id_shorthand': (2, 0)}``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/finding_guard.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_dependency_contract tests.test_falsifiable_card_contract tests.test_finding_guard` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-57: The field is matched line-anchored with `IGNORECASE` only, so a value whose refs soft-wrap onto the next physical line parses to an empty set even tho…

**Source:** docs/audits/operator-findings-20260902-2138-card-subset-reader-gaps.md#OP-04
**Severity/Priority:** medium
**Workstream:** Q — SKILL.md, finding_guard.py, review-lifecycle.md and 5 more
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**The field is matched line-anchored with `IGNORECASE` only, so a value whose refs soft-wrap onto the next physical line parses to an empty set even though the reader resolves those refs correctly when handed that line.** Measured: `{'refs_from_the_matched_value': 0, 'refs_on_the_wrapped_line': 3, 'pattern_has_dotall': False}`. The pattern is anchored `^...$` with no `DOTALL` and no continuation join, and only `group("value")` reaches `_extract_refs`, so a field opening with a prose lead-in and wrapping its refs loses all of them. The `3` on the wrapped line is the non-vacuity control: the refs are readable, and the `0` is the field parser's loss rather than an unreadable input. This is a **distinct defect from `OP-03`** and the two must not be merged: no ellipsis is involved here, and a fix that teaches the reader the elided shape leaves this one standing untouched. Its consequence is t… (emitted 2026-09-02, unplanned.)

#### Reading at guide time

`python3 -c "import re,sys;sys.path.insert(0,'references');import finding_guard as g;Q=chr(96);A='- **Attempted card subset:** all nineteen cards —';B='  '+Q+'docs/impl-guides/g-impl-guide-20260831-0752.md#{IMPL-01,IMPL-02,IMPL-03}'+Q;m=g.ATTEMPTED_CARD_SUBSET.match(A);print({'refs_from_the_matched_value':len(g._extract_refs(m.group('value'))),'refs_on_the_wrapped_line':len(g._extract_refs(B)),'pattern_has_dotall':bool(g.ATTEMPTED_CARD_SUBSET.flags & re.DOTALL)})"` — run from the repository root.

Value at emission: ``{'refs_from_the_matched_value': 0, 'refs_on_the_wrapped_line': 3, 'pattern_has_dotall': False}``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/finding_guard.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_dependency_contract tests.test_falsifiable_card_contract tests.test_finding_guard` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-58: The rule that Attempted card subset, Card results and Handoff Scope are one exact set is written repair-scoped and enforced unconditionally, and only…

**Source:** docs/audits/operator-findings-20260902-2138-card-subset-reader-gaps.md#OP-05
**Severity/Priority:** medium
**Workstream:** Q — SKILL.md, finding_guard.py, review-lifecycle.md and 5 more
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**The rule that Attempted card subset, Card results and Handoff Scope are one exact set is written repair-scoped and enforced unconditionally, and only one of the two parse paths populates the field it depends on.** Measured: `{'sentences_stating_the_three_way_equality': 1, 'of_those_scoped_to_a_repair': 1, 'invocation_mode_branches_in_the_enforcer': 0, 'parse_paths_populating_the_field': 1}`. The rule is stated exactly once, and that once is the tail of a sentence opening "For a repair, …", while the enforcer carries zero invocation-mode branches and applies it to every implementation report, including one declaring `Invocation mode: initial/full`. The guard is therefore stricter than its own written contract — the defect is the gap between them, in whichever direction the operator chooses to close it. The second half is an asymmetry rather than a scope question: `_artifact_from_text` n… (emitted 2026-09-02, unplanned.)

#### Reading at guide time

``python3 -c "import pathlib,re;t=pathlib.Path('docs/audits/operator-findings-20260902-2138-card-subset-reader-gaps.md').read_text();m=re.search(r'^\\| `' + re.escape('docs/audits/operator-findings-20260902-2138-card-subset-reader-gaps.md#OP-05') + r'` \\|(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip('|').split('|')] if m else [];rh=cells[1] if len(cells)>1 else '';print({'effects_row_cells':len(cells),'read_how_names_an_executable':bool(re.search(r'python3 (-c|-m unittest)',rh)),'source_row_present':bool(m)})"`` — run from the repository root.

Value at emission: ``{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/finding_guard.py`, `start-impl/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-59: Each agent returns the only per-card evidence that exists — base, result commit, DoD count, byte deltas, gates run with results, the card's own `Read…

**Source:** docs/audits/operator-findings-20260903-1208-wave-evidence-is-ephemeral.md#OP-01
**Severity/Priority:** high
**Workstream:** Q — SKILL.md, finding_guard.py, review-lifecycle.md and 5 more
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**Each agent returns the only per-card evidence that exists — base, result commit, DoD count, byte deltas, gates run with results, the card's own `Read how` re-run, and deviations — and nothing in the toolkit persists it.** Measured: `start-impl/SKILL.md` mentions the workstream report twice and defines its format, while a search for any rule that saves, writes or persists it to a path returns **0**, and `git ls-files` matches **0** tracked workstream reports. The evidence therefore lives only in the orchestrating session's context and in harness scratch files. Measured on this round: **362 task output files, 7.3 MB, across 34 workflow directories, of which only 3 carry a truncation marker** — so the material is intact today and assembling the report is reading rather than reconstruction. But every byte of it sits under `/private/tmp`, which the host sweeps, and none is in the repository… (emitted 2026-09-03, unplanned.)

#### Reading at guide time

``python3 -c "import pathlib,re;t=pathlib.Path('docs/audits/operator-findings-20260903-1208-wave-evidence-is-ephemeral.md').read_text();m=re.search(r'^\\| `' + re.escape('docs/audits/operator-findings-20260903-1208-wave-evidence-is-ephemeral.md#OP-01') + r'` \\|(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip('|').split('|')] if m else [];rh=cells[1] if len(cells)>1 else '';print({'effects_row_cells':len(cells),'read_how_names_an_executable':bool(re.search(r'python3 (-c|-m unittest)',rh)),'source_row_present':bool(m)})"`` — run from the repository root.

Value at emission: ``{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `start-impl/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-60: The staged-role gate stopped checking the staged artifact against the corpus rules that apply to it, so a lifecycle report now passes its own gate and…

**Source:** docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md#OP-01
**Severity/Priority:** critical
**Workstream:** R — CLAUDE.md, , SKILL.md and 9 more
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**The staged-role gate stopped checking the staged artifact against the corpus rules that apply to it, so a lifecycle report now passes its own gate and is committed carrying defects only a later whole-tree run can see — by which time it is immutable.** `IMPL-15` split the module by declared class: measured at HEAD, **192 tests declare `staged-artifact`, 66 declare `whole-tree`, and 0 declare both**. The staged-role gate runs only the first class; the corpus sweeps that read a report as a member of the committed corpus run only in the whole-tree gate, which an integrator runs *before* the report exists. Measured consequence in one night: three artifacts shipped this way. The implementation report of the merged-review-v6 round contributed 8 corpus failures, its verification report 4 more, and a superseded repair report 2 — 14 failures at HEAD, in three files that are all immutable. The th… (emitted 2026-09-04, verification open.)

#### Reading at guide time

`python3 -c "import sys,unittest,importlib;sys.path.insert(0,'.');m=importlib.import_module('tests.test_report_content_contract');ldr=unittest.TestLoader();w=lambda s:[x for t in s for x in (w(t) if isinstance(t,unittest.TestSuite) else [t])];ts=w(ldr.loadTestsFromModule(m));from collections import Counter;c=Counter(tuple(sorted(m.declared_gate_scopes(t))) for t in ts);print({'staged_only':c[('staged-artifact',)],'whole_tree_only':c[('whole-tree',)],'both':c[('staged-artifact','whole-tree')],'undeclared':c[()]})"` — run from the repository root.

Value at emission: ``{'staged_only': 203, 'whole_tree_only': 46, 'both': 0, 'undeclared': 0}``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_report_content_contract.py`, `tools/lifecycle_gate_dispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_report_content_contract tests.test_add_to_cycle_contract tests.test_binding_behaviour_claim_contract tests.test_continuous_mode_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-61: An expected effect may be read by a substring or first-occurrence proxy with nothing declaring that it is a proxy and nothing proving it excludes what…

**Source:** docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md#OP-02
**Severity/Priority:** high
**Workstream:** R — CLAUDE.md, , SKILL.md and 9 more
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**An expected effect may be read by a substring or first-occurrence proxy with nothing declaring that it is a proxy and nothing proving it excludes what it must exclude, so ordinary sibling work silently invalidates it and the reading keeps returning a plausible number.** Four instances in one round, each measured independently: (1) `…-1405#OP-01`'s classifier used `'corpus' in body`, and a memoisation that moved the derivation behind an `lru_cache`d wrapper silently reclassified **17 tests** into the class the card was shrinking; (2) `…-2044#IV-23`'s recipe replaces the **first** `proceed` in `references/runtime-execution.md`, at line 461 in `## Step 2`, not the recovery block at line 604 — it already returned `mutated_exit=1` at its own base from an unrelated assertion, so its recorded `Value at emission: 0` never held and it passes for the wrong reason; (3) `…-1818#IMPL-74`'s control… (emitted 2026-09-04, verification open.)

#### Reading at guide time

`python3 -c "import re,pathlib;t=pathlib.Path('references/review-lifecycle.md').read_text();f=lambda p:len(re.findall(p,t,re.I));print({'negative_control':f('negative control'),'proxy_declared':f(r'substring[^.]{0,80}proxy')+f(r'proxy[^.]{0,80}declare'),'must_not_match':f(r'must not match')})"` — run from the repository root.

Value at emission: ``{'negative_control': 4, 'proxy_declared': 2, 'must_not_match': 1}``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/review-lifecycle.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_context_budget_rerecord tests.test_falsifiable_card_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-62: The staged-role gate narrows exactly one of its seven readers, so adding one artifact still runs 745 tests that cannot say anything about it.

**Source:** docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-01
**Severity/Priority:** high
**Workstream:** R — CLAUDE.md, , SKILL.md and 9 more
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**The staged-role gate narrows exactly one of its seven readers, so adding one artifact still runs 745 tests that cannot say anything about it.** Measured at HEAD by parsing `GATE_COMMANDS` itself rather than a hand-written list: `FINDING_READER` 281 tests, `RUNTIME_READER` 205, `FALSIFIABILITY_READER` 107, `LIGHTWEIGHT_READER` 78, `REVIEW_CYCLE_READER` 40, `GOAL_READER` 34 — **six modules, 745 tests, none carrying any narrowing mechanism** — against `REPORT_READER`'s 263, which does. The cost is not evenly spread and the finding does not pretend otherwise: the same reader measured 292.3 s, 158.8 s, 101.5 s and 111.5 s across four dispatcher runs with no code change between them, so its wall clock is dominated by host contention and **no timing claim is made here**. The structural fact is what the finding rests on: 745 tests whose subject is the reader's own honesty run to certify one fi… (emitted 2026-09-04, verification open.)

#### Reading at guide time

`python3 -c "import importlib.util,sys,re,pathlib;sys.path.insert(0,'.');s=importlib.util.spec_from_file_location('d','tools/lifecycle_gate_dispatch.py');m=importlib.util.module_from_spec(s);sys.modules['d']=m;s.loader.exec_module(m);u={};[u.__setitem__(a[i+2],len(re.findall(r'(?m)^    def test_',(pathlib.Path(a[i+2].replace('.','/')+'.py').read_text() if pathlib.Path(a[i+2].replace('.','/')+'.py').exists() else '')))) for c in m.GATE_COMMANDS.values() for a in [c.argv] for i,x in enumerate(a) if x=='-m' and i+2<len(a) and a[i+1]=='unittest' and 'gate_scope' not in (pathlib.Path(a[i+2].replace('.','/')+'.py').read_text() if pathlib.Path(a[i+2].replace('.','/')+'.py').exists() else '')];print({'unscoped_gate_readers':len(u),'tests_they_run_whole':sum(u.values()),'control_report_reader_excluded':'tests.test_report_content_contract' not in u})"` — run from the repository root.

Value at emission: ``{'unscoped_gate_readers': 0, 'tests_they_run_whole': 0, 'control_report_reader_excluded': True}``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tools/lifecycle_gate_dispatch.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_continuous_mode_contract tests.test_falsifiable_card_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-63: The raise is a stopgap and is recorded as one; the extraction that would make it unnecessary is smaller than first measured and is booked here rather…

**Source:** docs/audits/operator-findings-20260904-1619-payload-target-blocks-work.md#OP-02
**Severity/Priority:** medium
**Workstream:** R — CLAUDE.md, , SKILL.md and 9 more
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**The raise is a stopgap and is recorded as one; the extraction that would make it unnecessary is smaller than first measured and is booked here rather than assumed.** A first measurement claimed 17,271 B (47.7%) of `impl-guide` was extractable and was **wrong**: its heading slicer did not track fenced code blocks and counted example headings inside ```` ```markdown ```` templates as real sections. Re-measured by slicing on real level-3 headings only, the explicitly conditional mass is **3,647 B (10.1%)** in `impl-guide` — `### Step 7: Goal handoff package (only with --goal)` at 1,855 B, `### Goal-resume input (only with --goal)` at 1,190 B, `### Package-admission route` at 602 B — and **0 B in `start-impl`**. Each section states its own precondition in its heading and each already delegates to a reference off the mandatory path, so moving them is not the procedure-splitting the target e… (emitted 2026-09-04, unplanned.)

#### Reading at guide time

`python3 -c "import pathlib,re;P=['only with','was passed','Skip this step entirely','Skip this section entirely'];H=lambda t:[(m.start(),m.group(0).strip()) for m in re.finditer(r'(?m)^### .+$',t)];S=lambda f:(lambda t,hs:[(h,t[a:(hs[i+1][0] if i+1<len(hs) else len(t))]) for i,(a,h) in enumerate(hs)])(pathlib.Path(f).read_text(),H(pathlib.Path(f).read_text()));C=lambda h,b:any(p.lower() in (h+' '+' '.join([l for l in b.split(chr(10))[1:] if l.strip()][:2])).lower() for p in P);R={f:[(h,b) for h,b in S(f) if C(h,b)] for f in ['impl-guide/SKILL.md','start-impl/SKILL.md']};print({'conditional_bytes':{f:sum(len(b.encode()) for h,b in R[f]) for f in R},'control_counted_of_total_sections':{f:(len(R[f]),len(S(f))) for f in R}})"` — run from the repository root.

Value at emission: ``{'conditional_bytes': {'impl-guide/SKILL.md': 3647, 'start-impl/SKILL.md': 0}, 'control_counted_of_total_sections': {'impl-guide/SKILL.md': (3, 15), 'start-impl/SKILL.md': (0, 12)}}``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `impl-guide/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-64: An implementation worker is told never to run the whole suite because the integrator runs it once; a verifier is told nothing, and neither is told to…

**Source:** docs/audits/operator-findings-20260904-1913-verifiers-have-no-cost-rule.md#OP-01
**Severity/Priority:** high
**Workstream:** R — CLAUDE.md, , SKILL.md and 9 more
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**An implementation worker is told never to run the whole suite because the integrator runs it once; a verifier is told nothing, and neither is told to narrow an artifact check through the gate dispatcher this round shipped for exactly that.** Measured: the whole-suite prohibition appears **1** time in `references/worker-execution-protocol.md` under the exact phrase this finding's reading uses, and a second time in a looser form the reading deliberately does not count and **0** times in `impl-verify/SKILL.md`. `tools/lifecycle_gate_dispatch.py` is named **once** in `impl-verify/SKILL.md`, and only as "stage this report by exact path, then run" at the report step — never as the narrowing path for re-measuring an artifact during verification. The cost is not theoretical: this round's `gate-readers` guide split six gate readers so that certifying one artifact runs 211 tests in roughly 40 s… (emitted 2026-09-04, not verified.)

#### Reading at guide time

`python3 -c "import pathlib,re;impl=pathlib.Path('references/worker-execution-protocol.md').read_text();ver=pathlib.Path('impl-verify/SKILL.md').read_text();sti=pathlib.Path('start-impl/SKILL.md').read_text();pat=re.compile(r'never the whole suite',re.I);nar=re.compile(r'lifecycle_gate_dispatch',re.I);stage=re.compile(r'Stage this report by exact path',re.I);print({'worker_rule':len(pat.findall(impl)),'verifier_rule':len(pat.findall(ver)),'verifier_dispatcher_mentions':len(nar.findall(ver)),'control_rule_is_findable_where_it_exists':len(pat.findall(impl))>0,'control_verifier_mention_is_only_the_report_staging_step':len(stage.findall(ver))>0})"` — run from the repository root.

Value at emission: ``{'worker_rule': 1, 'verifier_rule': 1, 'verifier_dispatcher_mentions': 2, 'control_rule_is_findable_where_it_exists': True, 'control_verifier_mention_is_only_the_report_staging_step': True}``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `impl-verify/SKILL.md`, `references/worker-execution-protocol.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-65: The two skills that own planning and execution never mention a delegated executor, so nothing stops one being handed the planning, the execution and i…

**Source:** docs/audits/operator-findings-20260904-1952-delegation-has-no-role-split.md#OP-01
**Severity/Priority:** high
**Workstream:** R — CLAUDE.md, , SKILL.md and 9 more
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

**The two skills that own planning and execution never mention a delegated executor, so nothing stops one being handed the planning, the execution and its own evidence in a single launch.** Measured: the string `delegat` appears **0** times in `start-impl/SKILL.md` and **0** times in `impl-guide/SKILL.md`, while `references/runtime-execution.md` names it and is the only file that does. The consequence was reached in one step on 2026-09-04: an orchestrator delegating a round wrote a launch asking an external runtime to author the implementation guide, implement every card **and** write the implementation report, which the operator stopped. Nothing in the toolkit would have refused it, and the resulting artifacts would have carried no marker distinguishing them from work the orchestrator planned. The separation that makes this lifecycle mean anything — a plan written by one party, executed… (emitted 2026-09-04, not verified.)

#### Reading at guide time

`python3 -c "import pathlib,re;si=pathlib.Path('start-impl/SKILL.md').read_text();ig=pathlib.Path('impl-guide/SKILL.md').read_text();rt=pathlib.Path('references/runtime-execution.md').read_text();pat=re.compile(r'delegat',re.I);print({'start_impl_names_a_delegated_executor':len(pat.findall(si)),'impl_guide_names_a_delegated_executor':len(pat.findall(ig)),'control_delegation_is_named_in_the_runtime_reference':len(pat.findall(rt))>0})"` — run from the repository root.

Value at emission: ``{'start_impl_names_a_delegated_executor': 12, 'impl_guide_names_a_delegated_executor': 1, 'control_delegation_is_named_in_the_runtime_reference': True}``

#### What to do

1. the finding names no repair shape: do what closes its own reading, inside the files above, and record the reasoning in the worker report
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `impl-guide/SKILL.md`, `references/runtime-execution.md`, `start-impl/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-66: `references/review-lifecycle.md`, the `### Retention boundary` subsection, lines 424 to 448 — price: 1,705 B over 25 lines, measured by joining those…

**Source:** docs/audits/pragmatic-review-report-v2.md#CR-01
**Severity/Priority:** critical
**Workstream:** R — CLAUDE.md, , SKILL.md and 9 more
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

`references/review-lifecycle.md`, the `### Retention boundary` subsection, lines 424 to 448 — price: 1,705 B over 25 lines, measured by joining those lines from the file's own bytes; carried on the mandatory invocation path of 21 skills, whose tightest binding family (`experience`) has 16,156 B of ceiling headroom left; breaks if removed: Nothing. The section describes a `_discover` deferral split that no longer exists: `_discover` at `references/finding_guard.py:1872-1885` walks `docs/audits` and `docs/impl-guides` with no path-part test at all, `grep -c "RETENTION_PART&#124;_admit_deferred&#124;_outbound_refs" references/finding_guard.py` prints `0`, and no test names the heading — `grep -rn "Retention boundary" tests/ tools/ references/ --include='*.py'` returns nothing. Its one operator instruction, "move a chain across only when it is closed", is refused by the module's own immutabi… (emitted 2026-09-06, unplanned.)

#### Reading at guide time

`python3 -c "import pathlib;from markdown_it import MarkdownIt;t=pathlib.Path('references/review-lifecycle.md').read_text();k=MarkdownIt('commonmark').parse(t);h=[k[i+1].content for i,x in enumerate(k) if x.type=='heading_open'];print({'retention_boundary_headings':h.count('Retention boundary')})"` — run from the repository root.

Value at emission: ``{'retention_boundary_headings': 1}``

#### What to do

1. Delete the `### Retention boundary` subsection whole, leaving `## Mandatory lossless check` followed directly by `### Staged role gate`
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/review-lifecycle.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_context_budget_rerecord tests.test_falsifiable_card_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-67: `references/review-lifecycle.md`, the `## Managed mutation-probe worktrees` section, lines 236 to 283 — price: 3,791 B over 48 lines, measured the sam…

**Source:** docs/audits/pragmatic-review-report-v2.md#CR-02
**Severity/Priority:** medium
**Workstream:** R — CLAUDE.md, , SKILL.md and 9 more
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

`references/review-lifecycle.md`, the `## Managed mutation-probe worktrees` section, lines 236 to 283 — price: 3,791 B over 48 lines, measured the same way; paid unconditionally by all 21 skills whose mandatory invocation includes this file, of which exactly 3 — `start-impl`, `impl-verify`, `review-cycle` — can reach the probe entry point, so 18 skills carry it for a route they can never run; breaks if removed: Four citations, each a migration that follows the section rather than a guarantee that stops holding: the anchor in `CLAUDE.md:212`, the citation in `impl-verify/SKILL.md:87`, the in-file cross-reference at `references/review-lifecycle.md:374`, and `MANAGED_PROBE_HEADING` at `tests/test_runtime_execution_contract.py:2449`. The boundary text itself is unchanged and its reader keeps reading it at the new path (emitted 2026-09-06, unplanned.)

#### Reading at guide time

`python3 -c "import pathlib;from markdown_it import MarkdownIt;t=pathlib.Path('references/review-lifecycle.md').read_text();k=MarkdownIt('commonmark').parse(t);h=[k[i+1].content for i,x in enumerate(k) if x.type=='heading_open'];print({'managed_probe_headings':h.count('Managed mutation-probe worktrees')})"` — run from the repository root.

Value at emission: ``{'managed_probe_headings': 1}``

#### What to do

1. Move the section verbatim into `references/managed-probe-worktrees.md`, cited conditionally by the three skills that can run a probe — the pattern `references/pragmatic-review-areas.md` already uses for `extended-code-review` — and repoint the `CLAUDE.md` anchor, the `impl-verify` citation, the in-file cross-reference and `MANAGED_PROBE_HEADING`'s subject
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `CLAUDE.md`, `impl-verify/SKILL.md`, `references/review-lifecycle.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_runtime_execution_contract tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-68: `docs/cycle-state/worker-reports/README-round10-eff01.md`, `README-round10-iv09-1301.md`, `README-round10-op01-1404.md`, `README-round10-op04-2119.md`…

**Source:** docs/audits/pragmatic-review-report-v2.md#CR-03
**Severity/Priority:** medium
**Workstream:** R — CLAUDE.md, , SKILL.md and 9 more
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

`docs/cycle-state/worker-reports/README-round10-eff01.md`, `README-round10-iv09-1301.md`, `README-round10-op01-1404.md`, `README-round10-op04-2119.md` — price: 10,803 B in 4 files, `wc -c` on the four paths; each is the fourth copy of one reading already carried by its guide card, its implementation-report row and its verification row; breaks if removed: Nothing executable. No file outside `docs/` names the directory, measured with `grep -rn "worker-reports" --include='*.md' --include='*.py' .` and discarding `docs/` hits. `finding_guard.py` never reads `docs/cycle-state`: its `_discover` and both `ls-files` calls name only `docs/audits` and `docs/impl-guides`. The round-10 verification re-ran each reading itself and quotes its own output, never the file. And `tools/worker_terminal_record.py:707` already admits a `no-op` receipt "complete with no changed paths", so the writer never neede… (emitted 2026-09-06, unplanned.)

#### Reading at guide time

`python3 -c "import pathlib;p=['docs/cycle-state/worker-reports/README-round10-eff01.md','docs/cycle-state/worker-reports/README-round10-iv09-1301.md','docs/cycle-state/worker-reports/README-round10-op01-1404.md','docs/cycle-state/worker-reports/README-round10-op04-2119.md'];print({'present':sum(pathlib.Path(x).is_file() for x in p),'bytes':sum(pathlib.Path(x).stat().st_size for x in p if pathlib.Path(x).is_file())})"` — run from the repository root.

Value at emission: ``{'present': 4, 'bytes': 10803}``

#### What to do

1. Delete the four files, and let a measurement-only card record its command and output in the implementation report's `## Card results` evidence cell — which already carries them verbatim — closing its writer receipt as `no-op`
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `docs/cycle-state/worker-reports/`, `start-impl/SKILL.md`, `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_report_content_contract tests.test_add_to_cycle_contract tests.test_binding_behaviour_claim_contract tests.test_brain_memory_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-69: An expected effect whose `Read how` is a substring or ordinal proxy for a semantic property may be emitted with no obligation to say it is one and no…

**Source:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-04
**Severity/Priority:** medium
**Workstream:** R — CLAUDE.md, , SKILL.md and 9 more
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

An expected effect whose `Read how` is a **substring or ordinal proxy** for a semantic property may be emitted with no obligation to say it is one and no negative control. `IMPL-74`'s reader counts substring occurrences of a module path and calls them "mandated gate invocations"; `IMPL-75`'s counts files whose text matches a launch phrase and calls them files that instruct a launch. Both were correct at emission and both were invalidated by ordinary, correct sibling work of the same guide, and both fail **silently** — they return a plausible non-zero, so a later reader sees a healthy number. Measured: `len(re.findall(r'negative control', <the `## Expected effects` section>))` is **0**. (emitted 2026-09-01, unplanned.)

#### Reading at guide time

`python3 -c "import re;t=open('references/review-lifecycle.md',encoding='utf-8').read();s=t[t.index('## Expected effects'):];s=s[:s.index(chr(10)+'## ',10)];print(len(re.findall(r'negative control',s,re.I)))"` — run from the repository root.

Value at emission: ``0``

#### What to do

1. Require a proxy reading to declare itself one and to carry a negative control: an input the proxy must NOT match, asserted at emission. `IMPL-75` is the clean example — a control asserting that a file which merely *reads* launch evidence is not counted would have failed at emission, when it was cheap, instead of costing a repair agent a full round two guides later.
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `references/review-lifecycle.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_context_budget_rerecord tests.test_falsifiable_card_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-70: 15 cards of the immutable v6 guide name a gate-reader test module in `#### Scope` with no `Gate reader:` field, and `LiveSweepTests.test_the_subject_i…

**Source:** docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-02
**Severity/Priority:** critical
**Workstream:** R — CLAUDE.md, , SKILL.md and 9 more
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

15 cards of the immutable v6 guide name a gate-reader test module in `#### Scope` with no `**Gate reader:**` field, and `LiveSweepTests.test_the_subject_is_bounded_by_this_modules_own_adding_commit` asserts strict zero. Re-derived provenance: module added `cc38e98` and unchanged; guide added `5782123` and unchanged; wave 1's first commit is `91d161c`. The module therefore went red at the guide commit, before any agent ran. The guide's own staged-role gate ran the `guide-goal-plan` role set, which does not include this module — a gate whose scope does not cover what it certifies. It has been red across the whole round with no identity in the finding graph. (emitted 2026-09-03, unplanned.)

#### Reading at guide time

`python3 -c "import sys;sys.path.insert(0,'.');from tests.test_gate_reader_scope_contract import boundary_commit,tracked_guides_added_after,reader_blocked_roles,gate_reader_scope_defects,ROOT;b=boundary_commit();subs=tracked_guides_added_after(b);r=reader_blocked_roles();print(sum(len(gate_reader_scope_defects((ROOT/g).read_text(encoding='utf-8'),r)) for g in subs if (ROOT/g).is_file()))"` — run from the repository root.

Value at emission: ``ImportError: cannot import name 'boundary_commit' from 'tests.test_gate_reader_scope_contract' (/private/tmp/claude-501/-Users-botmateusz-workspaces-claude-claude-skills/f748a809-216c-47b0-9c7b-f3949655d274/scratchpad/read-worktree/tests/test_gate_reader_scope_contract.py)``

#### What to do

1. The guide cannot be edited. Give this module the per-guide ceiling pattern the repository already sanctions for immutable guides (`tests/fixtures/runtime-execution/guide-plan-defect-baseline.json`), recording all 15 defects against this guide with the round that observed them; and add `tests.test_gate_reader_scope_contract` to the `guide-goal-plan` staged role set so the next guide's own gate can see the same class.
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_gate_reader_scope_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_gate_reader_scope_contract tests.test_lifecycle_gate_dispatch` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-71: `guide_wave_dependency_reading` — the reader the card exists to add and the one `impl-guide/SKILL.md` Step 4 point 3 names as refusing both edge direc…

**Source:** docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-05
**Severity/Priority:** medium
**Workstream:** R — CLAUDE.md, , SKILL.md and 9 more
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

`guide_wave_dependency_reading` — the reader the card exists to add and the one `impl-guide/SKILL.md` Step 4 point 3 names as refusing both edge directions — is called from five sites, all hard-coded to two named guides plus one synthetic fixture. There is no corpus sweep and no per-guide ceiling, so no guide beyond those two is ever read: the v6 guide's own 9 asymmetric edges are reported by the reader as defects and enforced by nothing, and a future guide's inversions would ship exactly as the 17 that shipped in `…-1818.md`. The card's own `#### Test scenarios` Integration entry asks for precisely this sweep. (emitted 2026-09-03, unplanned.)

#### Reading at guide time

``python3 -c "import pathlib,re;t=pathlib.Path('docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md').read_text();m=re.search(r'^\\| `' + re.escape('docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-05') + r'` \\|(.*)$',t,re.M);cells=[c.strip() for c in m.group(1).strip().strip('|').split('|')] if m else [];rh=cells[1] if len(cells)>1 else '';print({'effects_row_cells':len(cells),'read_how_names_an_executable':bool(re.search(r'python3 (-c|-m unittest)',rh)),'source_row_present':bool(m)})"`` — run from the repository root.

Value at emission: ``{'effects_row_cells': 0, 'read_how_names_an_executable': False, 'source_row_present': False}``

#### What to do

1. Wire the reading into the corpus sweep beside `guide_plan_baseline_failures`, which the card names as the pattern to follow, with the same per-guide ceiling file; record the v6 guide's 9 asymmetric edges as its ceiling, since that guide is immutable. Repair stays on this guide as `#IMPL-2`.
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_runtime_execution_contract tests.test_goal_loop_contract tests.test_lightweight_contract tests.test_report_content_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-72: `start-impl/SKILL.md` makes a `CLAUDE.md` update mandatory after every guide execution wave, covering new architecture, shared mechanisms and conventi…

**Source:** docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-09
**Severity/Priority:** medium
**Workstream:** S — CLAUDE.md, SKILL.md, test_gate_reader_scope_contract.py and 1 more
**Wave:** 4
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

`start-impl/SKILL.md` makes a `CLAUDE.md` update mandatory after every guide execution wave, covering new architecture, shared mechanisms and conventions. The round changed `CLAUDE.md` only where three cards required it (payload target, context ledger, PYTHONPATH precondition) and wrote **none** of its eight new mechanisms into it. Measured: `grep -ci` over `CLAUDE.md` returns `0` for each of `gate_scope`, `staged-artifact`, `wave relation`, `Delegated execution`, `claim set`, `verdict of record`, `worker-terminal-receipt`. The next fresh session inherits a project memory that does not know the gate is now class-split, that delegated values are a claim set, or that gate re-runs are bounded. (emitted 2026-09-03, verification open.)

#### Reading at guide time

`python3 -c "import pathlib;t=pathlib.Path('CLAUDE.md').read_text(encoding='utf-8').lower();terms=['gate_scope','staged-artifact','wave relation','delegated execution','claim set','verdict of record','worker-terminal-receipt'];print({w:t.count(w) for w in terms});print('named:',sum(1 for w in terms if t.count(w)))"` — run from the repository root.

Value at emission: ``named: 7``

#### What to do

1. Add the eight mechanisms from the implementation report's `## Architectural changes` to `CLAUDE.md`'s conventions and current-state sections, each with the reader that binds it, and keep the addition inside the mandatory-path context budget the same file publishes.
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `CLAUDE.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] The test modules that read the changed files exit 0 (named in the worker report)
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-73: The bullet pins `blocked_on_writer_owners` to the literal 9 — a count over *every* committed verification report in the repository, a population no ca…

**Source:** docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300-verify-report-20260906-0200.md#IV-01
**Severity/Priority:** medium
**Workstream:** S — CLAUDE.md, SKILL.md, test_gate_reader_scope_contract.py and 1 more
**Wave:** 4
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

The bullet pins `blocked_on_writer_owners` to the literal **9** — a count over *every* committed verification report in the repository, a population no card can hold still. Measured at HEAD it is **12**: the nine blobs named at emission are byte-identical, and three verification reports written by later rounds are themselves `pre-admission-blocked-v1` on `admitted_writer_owners`. The invariant the bullet's own prose states ("this card does not touch them") holds; the criterion as written can never be satisfied again, so `IMPL-1` cannot converge through a `/start-impl` repair and its closure needs the `discharged` route instead. The same guide's `IMPL-2` shows the form that survives: it pins `records_carrying_effort` at `0` and `records_carrying_model` as "non-zero" and still reads true after 17 further records. (emitted 2026-09-04, verification open.)

#### Reading at guide time

`python3 -m unittest tests.test_falsifiable_card_contract.DoDBulletScopeTests` — run from the repository root.

Value at emission: ``OK``

#### What to do

1. State in `impl-guide/SKILL.md` that a card's Definition-of-Done reading may pin only values inside that card's own declared scope — an invariant, or a count over paths the card owns — never a repository-global snapshot number, and give the rule a reader so a guide that breaks it reddens when it is written rather than when it is verified.
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `impl-guide/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_add_to_cycle_contract tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-74: The published release gate is red at HEAD.

**Source:** docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md#IV-01
**Severity/Priority:** critical
**Workstream:** S — CLAUDE.md, SKILL.md, test_gate_reader_scope_contract.py and 1 more
**Wave:** 4
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

The published release gate is red at HEAD. `tests.test_report_content_contract.ProbeRowPerDodNamedProbeTests.test_the_committed_corpus_is_scoped_at_the_rule_commit` reports one post-rule offender: this round's own implementation report records `DoD 6/6` for `IMPL-11`, a card with five DoD bullets. The report is committed and therefore immutable, so no edit to it can clear the gate, and the guide's own `IMPL-3` edge case forbids moving the reader's boundary for a report the round itself commits. (emitted 2026-09-06, verification open.)

#### Reading at guide time

`python3 -c "import subprocess;r=subprocess.run(['python3','-m','unittest','-q','tests.test_report_content_contract'],capture_output=True,text=True);print({'report_content_module_green':r.returncode==0,'control_module_ran':'Ran' in r.stderr})"` — run from the repository root.

Value at emission: ``{'report_content_module_green': True, 'control_module_ran': True}``

#### What to do

1. Decide the disposition of this one offender as an operator decision recorded in the round's decisions file, and land `IV-02` so the class cannot recur. Do not widen the rule and do not create a baseline for either reserved module.
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_gate_reader_scope_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-75: Four classes carry a `test_the_committed_corpus_is_scoped_at_the_rule_commit` whose subject is `tracked_report_corpus(...)` — a set of live tracked pa…

**Source:** docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md#IV-02
**Severity/Priority:** critical
**Workstream:** S — CLAUDE.md, SKILL.md, test_gate_reader_scope_contract.py and 1 more
**Wave:** 4
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

Four classes carry a `test_the_committed_corpus_is_scoped_at_the_rule_commit` whose subject is `tracked_report_corpus(...)` — a set of live tracked paths, the textbook `corpus-sweep` class — yet each is declared `@gate_scope(WHOLE_TREE_SCOPE)`. `SCOPE_GATES[WHOLE_TREE_SCOPE]` is `{whole-tree}`, so the staged gate never runs them over the artifact being staged. Two sibling sweeps in the same module are correctly declared `CORPUS_SWEEP_SCOPE`, so the class exists and was chosen elsewhere. The measured cost is `IV-01`: the round-10 implementation report passed its staged gate and then reddened the whole tree permanently. (emitted 2026-09-06, verification open.)

#### Reading at guide time

`python3 -c "import re,pathlib;t=pathlib.Path('tests/test_report_content_contract.py').read_text();blocks=re.split(r'(?=\n    @gate_scope)',t);bad=[b for b in blocks if 'test_the_committed_corpus_is_scoped_at_the_rule_commit' in b[:2000] and b.startswith('\n    @gate_scope(WHOLE_TREE_SCOPE)')];print({'corpus_scoped_tests_declared_whole_tree':len(bad),'control_sweeps_declared_corpus':t.count('@gate_scope(CORPUS_SWEEP_SCOPE)')})"` — run from the repository root.

Value at emission: ``{'corpus_scoped_tests_declared_whole_tree': 0, 'control_sweeps_declared_corpus': 19}``

#### What to do

1. Redeclare those four tests `CORPUS_SWEEP_SCOPE` so the staged gate applies them to the staged subject alone, and add a reader that refuses a `whole-tree` declaration on a test whose subject is a tracked-path set.
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_gate_reader_scope_contract.py`, `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_gate_reader_scope_contract tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_goal_loop_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-76: The report's `- Next:` line names `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-impl-report-2026…

**Source:** docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md#IV-03
**Severity/Priority:** medium
**Workstream:** S — CLAUDE.md, SKILL.md, test_gate_reader_scope_contract.py and 1 more
**Wave:** 4
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

The report's `- Next:` line names `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-impl-report-20260906-1619.md` — the round-8 stem carrying round 10's minute stamp. No such file exists. A verifier that follows the report's own handoff fails closed on a nonexistent path, and `impl-verify`'s input contract forbids discovering a replacement. (emitted 2026-09-06, verification open.)

#### Reading at guide time

`python3 -c "import re,pathlib;t=pathlib.Path('tests/test_report_content_contract.py').read_text();print({'a_reader_resolves_the_next_path_of_an_implementation_report':bool(re.search(r'def test_\w*next\w*(path|resolves|exists)',t)),'control_module_read':len(t)>1000})"` — run from the repository root.

Value at emission: ``{'a_reader_resolves_the_next_path_of_an_implementation_report': False, 'control_module_read': True}``

#### What to do

1. Make `start-impl` derive the `Next:` invocation's report path from the report's own path rather than retyping it, and add a reader that refuses a `Next:` naming a path absent from the tree.
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_gate_reader_scope_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-77: The `- Evidence:` line claims "both wave gates exit 0 with generated receipts" while the same report's `- Wave gate exit status:` field records `wave…

**Source:** docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md#IV-04
**Severity/Priority:** medium
**Workstream:** S — CLAUDE.md, SKILL.md, test_gate_reader_scope_contract.py and 1 more
**Wave:** 4
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

The `- Evidence:` line claims "both wave gates exit 0 with generated receipts" while the same report's `- **Wave gate exit status:**` field records `wave 1: 0; wave 2: blocked — …` with no collection for wave 2. A reader who trusts the Handoff summary is told the round's gate evidence is complete when the report's own field says half of it is the blocked form. (emitted 2026-09-06, verification open.)

#### Reading at guide time

`python3 -c "import re,pathlib;t=pathlib.Path('tests/test_report_content_contract.py').read_text();print({'a_reader_checks_evidence_against_the_wave_gate_field':bool(re.search(r'def test_\w*(wave_gate|evidence)\w*(contradict|agree|consistent)',t)),'control_module_read':len(t)>1000})"` — run from the repository root.

Value at emission: ``{'a_reader_checks_evidence_against_the_wave_gate_field': False, 'control_module_read': True}``

#### What to do

1. Add a reader that compares a produced report's `Wave gate exit status` field against its `## Handoff` `Evidence:` line and refuses a summary that upgrades a blocked wave.
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_gate_reader_scope_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---
### IMPL-78: The report carries no `Toolkit version:` field, which is the display target `start-impl/SKILL.md:43` names on its `references/version-display.md` cita…

**Source:** docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md#IV-05
**Severity/Priority:** medium
**Workstream:** S — CLAUDE.md, SKILL.md, test_gate_reader_scope_contract.py and 1 more
**Wave:** 4
**Reasoning tier:** standard
**Test baseline:** `Ran 3029 tests in 598.3s across 59 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `047dc954029468b9eed33d1da05a72e1b0772e5a`

#### Context

The report carries no `**Toolkit version:**` field, which is the display target `start-impl/SKILL.md:43` names on its `references/version-display.md` citation, and its banner reads `*plumbrule v12.0.1*` while `version.txt` read `13.0.0` at the guide base `37d2668`, at the result commit `57749725` and at the report's own commit `5427675`. Its guide, produced by the same round, reads `13.0.0`. Nothing in the suite reads a produced report's version display, so the stale banner recurs across the recent implementation reports. (emitted 2026-09-06, verification open.)

#### Reading at guide time

`python3 -c "import re,pathlib;t=pathlib.Path('tests/test_report_content_contract.py').read_text();print({'a_reader_requires_the_toolkit_version_field_and_banner':bool(re.search(r'def test_\w*toolkit_version',t)),'control_module_read':len(t)>1000})"` — run from the repository root.

Value at emission: ``{'a_reader_requires_the_toolkit_version_field_and_banner': False, 'control_module_read': True}``

#### What to do

1. Emit the declared `**Toolkit version:**` field from `version.txt` at report time, and add a staged-artifact reader that refuses a produced report whose displayed version is not the tree's own.
2. Re-run the reading above after the change and record its output in the worker report; a reading whose command is a row probe is re-read as the row's own `Read how` cell, executed by hand, and the executed command is written into the report.

#### Scope
- Files: `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns its target after the change (the ref's `Read how` cell, re-read)
- [ ] `python3 -m unittest tests.test_report_content_contract tests.test_binding_behaviour_claim_contract tests.test_finding_guard tests.test_gate_reader_scope_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- The cited row is immutable; the repair lands in the files named above, never in the report that emitted it.
- A reading that already returns its target at the base commit makes this a record-only card: record it and change nothing.

#### Test scenarios
- **Unit:** the card's own reading before and after the change, and the modules the DoD names.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| `tools/round_close.py` — the orchestrator's close as a tool | IMPL-1 | `tools/round_close.py` | every round's close from round 13 |
| Evidence retention under `docs/cycle-state/evidence/round-N/` | IMPL-7 | `tools/round_close.py retain` | every verifier from round 13 |
| Agent lines derived from cards | IMPL-2 | `impl-guide/SKILL.md` Step 4 | every guide |
| Reader-class module shards | IMPL-5 | `tests/` | the whole-tree runner |

**Note:** Cards that CREATE patterns must be implemented BEFORE cards that USE them. The execution plan below reflects this.

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and
dependencies first; split by tier/profile only when the launch call requires it. All waves remain
inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That
attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent
owns its listed files, and no agent line carries a tier range.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: the close tool and evidence retention** — IMPL-1, IMPL-7 — files: `docs/cycle-state/evidence/README.md`, `references/runtime-execution.md`, `tests/test_round_close.py`, `tools/round_close.py` — complexity: L — reasoning: high
- **Agent 2 — Workstream B: the planner's agent lines, the brief's wall clocks and the restarted agent** — IMPL-2, IMPL-3, IMPL-4 — files: `impl-guide/SKILL.md`, `references/worker-execution-protocol.md`, `start-impl/SKILL.md`, `tests/test_lightweight_contract.py`, `tests/test_runtime_execution_contract.py` — complexity: L — reasoning: standard
- **Agent 3 — Workstream C: prototype-delivery-phase-machine.md, review-cycle-phase-contract.py** — IMPL-11, IMPL-12, IMPL-13 — files: `references/prototype-delivery-phase-machine.md`, `references/review-cycle-phase-contract.py` — complexity: M — reasoning: standard
- **Agent 4 — Workstream D: review-cycle-delivery-20260904-2130-stages-20260904-2130.md, continuous-mode.md, test_continuous_mode_contract.py** — IMPL-14, IMPL-15, IMPL-16 — files: `docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md`, `references/continuous-mode.md`, `tests/test_continuous_mode_contract.py` — complexity: M — reasoning: standard
- **Agent 5 — Workstream E: SKILL.md, test_session_learnings_invocation_contract.py** — IMPL-17, IMPL-18, IMPL-19 — files: `session-learnings/SKILL.md`, `tests/test_session_learnings_invocation_contract.py` — complexity: M — reasoning: standard
- **Agent 6 — Workstream F: context-budget.json** — IMPL-20, IMPL-21, IMPL-22 — files: `tests/fixtures/skill-behaviour/context-budget.json` — complexity: M — reasoning: standard
- **Agent 7 — Workstream G: skill_payload_budget.py** — IMPL-23, IMPL-24, IMPL-25 — files: `tools/skill_payload_budget.py` — complexity: M — reasoning: standard
- **Agent 8 — Workstream H: test_lifecycle_gate_dispatch.py** — IMPL-26, IMPL-27, IMPL-28 — files: `tests/test_lifecycle_gate_dispatch.py` — complexity: M — reasoning: standard
- **Agent 9 — Workstream I: npm-audit-policy.json** — IMPL-29, IMPL-30, IMPL-31 — files: `design-prototype/tools/quality/npm-audit-policy.json` — complexity: M — reasoning: standard
- **Agent 10 — Workstream J: test_worker_terminal_record.py** — IMPL-32, IMPL-33, IMPL-34 — files: `tests/test_worker_terminal_record.py` — complexity: M — reasoning: standard
- **Agent 11 — Workstream K: SKILL.md, test_outcome_review_achieved_contract.py** — IMPL-35, IMPL-36, IMPL-37 — files: `outcome-review/SKILL.md`, `tests/test_outcome_review_achieved_contract.py` — complexity: M — reasoning: standard
- **Agent 12 — Workstream L: concurrent_test_run.py** — IMPL-38, IMPL-39, IMPL-40 — files: `tools/concurrent_test_run.py` — complexity: M — reasoning: standard
- **Agent 13 — Workstream M: worker_terminal_record.py** — IMPL-41, IMPL-42, IMPL-43 — files: `tools/worker_terminal_record.py` — complexity: M — reasoning: standard
- **Agent 14 — Workstream N: package-lock.json** — IMPL-44, IMPL-45, IMPL-46, IMPL-47 — files: `design-prototype/tools/package-lock.json` — complexity: L — reasoning: standard
- **Agent 15 — Workstream O: the effects rubric's subject rule** — IMPL-6 — files: `references/review-lifecycle.md`, `tests/test_falsifiable_card_contract.py` — complexity: L — reasoning: standard
- **Agent 16 — Workstream P: the CLAUDE.md paragraph** — IMPL-8 — files: `CLAUDE.md` — complexity: L — reasoning: standard

### Guide execution wave 2 (sequential; after wave 1)
- Relation forced by: file ownership — Agent 17 shares `references/runtime-execution.md` with Agent 1 of wave 1
- **Agent 17 — Workstream Q: SKILL.md, finding_guard.py, review-lifecycle.md and 5 more** — IMPL-48, IMPL-49, IMPL-50, IMPL-51, IMPL-52, IMPL-53, IMPL-54, IMPL-55, IMPL-56, IMPL-57, IMPL-58, IMPL-59 — requires: Workstream A, Workstream B, Workstream O — files: `impl-guide/SKILL.md`, `references/finding_guard.py`, `references/review-lifecycle.md`, `references/runtime-execution.md`, `references/worker-execution-protocol.md`, `start-impl/SKILL.md`, `tests/test_report_content_contract.py`, `tests/test_runtime_execution_contract.py` — complexity: L — reasoning: standard

### Guide execution wave 3 (sequential; after wave 2)
- Relation forced by: file ownership — Agent 18 shares `references/runtime-execution.md` with Agent 1 of wave 1
- **Agent 18 — Workstream R: CLAUDE.md, , SKILL.md and 9 more** — IMPL-60, IMPL-61, IMPL-62, IMPL-63, IMPL-64, IMPL-65, IMPL-66, IMPL-67, IMPL-68, IMPL-69, IMPL-70, IMPL-71 — requires: Workstream A, Workstream B, Workstream O, Workstream P, Workstream Q — files: `CLAUDE.md`, `docs/cycle-state/worker-reports/`, `impl-guide/SKILL.md`, `impl-verify/SKILL.md`, `references/review-lifecycle.md`, `references/runtime-execution.md`, `references/worker-execution-protocol.md`, `start-impl/SKILL.md`, `tests/test_gate_reader_scope_contract.py`, `tests/test_report_content_contract.py`, `tests/test_runtime_execution_contract.py`, `tools/lifecycle_gate_dispatch.py` — complexity: L — reasoning: standard

### Guide execution wave 4 (parallel; after wave 3)
- Relation forced by: file ownership — Agent 19 shares `impl-guide/SKILL.md` with Agent 2 of wave 1; Agent 20 shares `references/runtime-execution.md` with Agent 1 of wave 1
- **Agent 19 — Workstream S: CLAUDE.md, SKILL.md, test_gate_reader_scope_contract.py and 1 more** — IMPL-72, IMPL-73, IMPL-74, IMPL-75, IMPL-76, IMPL-77, IMPL-78 — requires: Workstream B, Workstream P, Workstream Q, Workstream R — files: `CLAUDE.md`, `impl-guide/SKILL.md`, `tests/test_gate_reader_scope_contract.py`, `tests/test_report_content_contract.py` — complexity: L — reasoning: standard
- **Agent 20 — Workstream T: the declaration's card subset** — IMPL-10 — requires: Workstream A, Workstream B, Workstream Q, Workstream R — files: `references/runtime-execution.md`, `start-impl/SKILL.md`, `tests/test_runtime_execution_contract.py`, `tests/test_lightweight_contract.py` — complexity: L — reasoning: standard

### Guide execution wave 5 (sequential; after wave 4)
- Relation forced by: file ownership — Agent 21 shares `tests/` with Agent 1 of wave 1 — and IMPL-5 splits two modules every earlier agent may edit, so it runs over their final text
- **Agent 21 — Workstream U: the module split and the level declarations** — IMPL-5, IMPL-9 — requires: Workstream A, Workstream B, Workstream D, Workstream E, Workstream F, Workstream H, Workstream J, Workstream K, Workstream O, Workstream Q, Workstream R, Workstream S, Workstream T — files: `tests/`, `tools/lifecycle_gate_dispatch.py` — complexity: L — reasoning: standard

### Integration (after the last wave) — the integration writer
- Re-record the context budget (`python3 <resolved-toolkit>/tools/context_budget_rerecord.py apply`, then `check`), run `./install.sh`, take the whole-tree verdict once at the round's result commit and diff its record-set block against round 10's, retain this round's generated inputs under `docs/cycle-state/evidence/round-12/` by hand (the tool `IMPL-1`/`IMPL-7` build lands this round and closes round 13), and write the implementation report from the wave facts. Every e2e module `IMPL-9` declares and every shard `IMPL-5` creates is named in the report's `Final tests` line.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 16 | 44 | L | high, standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 12 | M | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 12 | M | standard | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 4 | 2 | 8 | M | standard | default | wave 3 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 5 | 1 | 2 | M | standard | default | wave 4 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The three lane cells are the target repository's own declaration, read rather than invented:
`references/gate-depth.md` admits no gate point below `full` for this repository, so both shallower
lanes record `full` with that reason, and the full lane is the published runner.

## Handoff
- Source: `docs/audits/operator-findings-20260906-1952-round-12-package.md`
- Scope: `docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-01`, `docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-02`, `docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-03`, `docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-04`, `docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-05`, `docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-06`, `docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-07`, `docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-08`, `docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-09`, `docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-10`, `docs/audits/operator-findings-20260902-1930-pre-admission-recovery-unreachable.md#OP-01`, `docs/audits/operator-findings-20260903-1208-wave-evidence-is-ephemeral.md#OP-02`, `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-02`, `docs/audits/operator-findings-20260904-1925-loop-state-lives-outside-the-repository.md#OP-01`, `docs/audits/pragmatic-review-report-v2.md#CR-05`, `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md#IV-02`, `docs/audits/operator-findings-20260901-0751-learning-ingest.md#OP-04`, `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md#IV-03`, `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-03`, `docs/audits/operator-findings-20260903-1225-flow-speed-receipt-owed.md#OP-01`, `docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md#OP-03`, `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-04`, `docs/audits/operator-findings-20260904-1619-payload-target-blocks-work.md#OP-01`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-02`, `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-08`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-03`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551.md#IV-02`, `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-05`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-05`, `docs/audits/operator-findings-20260904-1913-verifiers-have-no-cost-rule.md#OP-02`, `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md#IV-01`, `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-03`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-11`, `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-06`, `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-04`, `docs/audits/operator-findings-20260904-1925-loop-state-lives-outside-the-repository.md#OP-02`, `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-01`, `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-06`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-01`, `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-07`, `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-08`, `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-01`, `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805-verify-report-20260904-1855.md#IV-01`, `docs/impl-guides/stranded-work-recovery-verify-report-20260902-2052.md#IV-01`, `docs/audits/operator-findings-20260903-1225-flow-speed-receipt-owed.md#OP-02`, `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-07`, `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805-verify-report-20260904-1855.md#IV-02`, `docs/audits/operator-findings-20260901-0751-learning-ingest.md#OP-02`, `docs/audits/operator-findings-20260901-0751-learning-ingest.md#OP-03`, `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-10`, `docs/audits/operator-findings-20260901-1850-wave-axis-and-per-card-tier.md#OP-01`, `docs/audits/operator-findings-20260902-1733-chain-head-filename-proxy.md#OP-01`, `docs/audits/operator-findings-20260902-1740-empty-probe-table-prose-claim.md#OP-01`, `docs/audits/operator-findings-20260902-2132-wave-composition.md#OP-01`, `docs/audits/operator-findings-20260902-2132-wave-composition.md#OP-02`, `docs/audits/operator-findings-20260902-2138-card-subset-reader-gaps.md#OP-03`, `docs/audits/operator-findings-20260902-2138-card-subset-reader-gaps.md#OP-04`, `docs/audits/operator-findings-20260902-2138-card-subset-reader-gaps.md#OP-05`, `docs/audits/operator-findings-20260903-1208-wave-evidence-is-ephemeral.md#OP-01`, `docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md#OP-01`, `docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md#OP-02`, `docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md#OP-01`, `docs/audits/operator-findings-20260904-1619-payload-target-blocks-work.md#OP-02`, `docs/audits/operator-findings-20260904-1913-verifiers-have-no-cost-rule.md#OP-01`, `docs/audits/operator-findings-20260904-1952-delegation-has-no-role-split.md#OP-01`, `docs/audits/pragmatic-review-report-v2.md#CR-01`, `docs/audits/pragmatic-review-report-v2.md#CR-02`, `docs/audits/pragmatic-review-report-v2.md#CR-03`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-04`, `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-02`, `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-05`, `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-09`, `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300-verify-report-20260906-0200.md#IV-01`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md#IV-01`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md#IV-02`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md#IV-03`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md#IV-04`, `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410-verify-report-20260906-1707.md#IV-05`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md`
