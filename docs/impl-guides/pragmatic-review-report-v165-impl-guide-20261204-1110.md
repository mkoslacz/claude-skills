# Implementation guide — 16.12.69: the szallas global-gate resumption classifies its blocked verification's IVs by the floor, every target-subset refusal names its route, and the five toolkit defects met while delivering (v165 CR-01..CR-06), with v164's two open rows and its five at-target rows (v164 CR-01..CR-07)

**Toolkit version:** 16.12.68
**Source:** `docs/audits/pragmatic-review-report-v165.md`, `docs/audits/pragmatic-review-report-v164.md`
**Generated:** 2026-12-04 11:40 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1110-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1110.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261204-1110.md`
**Acceptance sweep:** none

## Subject history and triage

This guide is step 6 of `/toolkit-repair` for one package with two ordered roots, admitted by `docs/audits/operator-decisions-20261204-1057-v165-admission-and-szallas-handback.md#G-447`:
1. `docs/audits/pragmatic-review-report-v165.md`, `CR-01` (❌ crit.) and `CR-02`..`CR-06` (⚠️ med.);
2. `docs/audits/pragmatic-review-report-v164.md`, `CR-01`, `CR-02`, `CR-03`, `CR-05`, `CR-06` (⚠️ med.) and `CR-04`, `CR-07` (💡 low).

The severity filter is `low`, so all thirteen rows become cards. Pragmatic reviews use the native vocabulary `❌ crit.`, `⚠️ med.` and `💡 low`, which `references/severity-mapping.md`'s first row maps. The skill takes the two roots as one guide's `**Source:**` pair, as a combined delivery does in `CLAUDE.md`'s lifecycle section, so no `merge-reviews` projection is written. The package stamp `1110` is the coordinator's; it writes the parent plan `docs/impl-guides/review-cycle-delivery-20261204-1110.md` under it.

Cards, in the brief's order:
- **The consumer block first (wave 1, `G-426`).** IMPL-1 is `CR-01`: a no-kept global-gate resumption classifies the blocked verification's IV rows by the floor. IMPL-2 is `CR-02` with B5 folded: every target-subset refusal names its lawful route, and `correct-observation` gains `--restore`. IMPL-3 is their two-layout `CHAIN_MATRIX` cell, the consumer's shape to `terminal` (`G-435-Q1`, `G-444-D6`).
- **Then the four defects met while delivering and v164's two open rows (waves 2 and 3).** IMPL-4 is v165 `CR-03`, IMPL-5 `CR-04`, IMPL-6 `CR-05`, IMPL-7 `CR-06`, IMPL-8 v164 `CR-05` and IMPL-9 v164 `CR-06`.
- **Their cells (wave 4).** IMPL-10 runs the `with-run` round of v165 `CR-03`, `CR-05`, `CR-06` and v164 `CR-05`, `CR-06` to `terminal`, and IMPL-11 the effect-branch attempt of v165 `CR-04`, both in both layouts.
- **v164's at-target rows (wave 4).** IMPL-12 to IMPL-16 re-card v164 `CR-01`, `CR-02`, `CR-03`, `CR-04` and `CR-07` as record-only. Each reading was re-run at the planning base and returns its target (`## Planning base and evidence`); the verifier re-measures it and closes the row on the reading.

A finding closes only when every card citing it verifies.

**Open set.** `python3 references/finding_guard.py open --root .` at the planning base prints `open findings: 73 / 1977` (`plan/runs/open-base.txt`). The thirteen source refs are among them, each `unplanned`. Every prior fix v165 cites in a `Prior fix:` clause is closed (`plan/runs/closed-base.txt`): v129 `CR-01`, v117 `CR-01` and `CR-02`, v157 `CR-01`, v138 `CR-01`, v115 `CR-01` and v97 `CR-03` closed `landed`; v64 `CR-03` and v22 `CR-07` closed `verified` by their guides' verifications. No other open row names these subjects' sites (`resume_global_gate`, `_below_floor_iv_refs`, `--target-subset`, `correct-observation`, `_collection_expected_base`, `--attempt-context`, `_corpus_sweep_run`, `launched_ids`, `writer_test_scope`, `integrate/dirty`, `card_scope_paths`), so no card carries an extra recurrence `**Source:**`.

**Lineage, walked before any card was written** (one line per prior cycle that named the subject):

| Subject | Prior cycle | What it changed | What came after it about the subject | Card and recorded outcome |
|---|---|---|---|---|
| floor at global-gate resumption (v165 `CR-01`) | `docs/audits/pragmatic-review-report-v117.md#CR-01` | refused a new row naming a held below-floor IV (`tools/round_close.py`) | v129, this root | not attempted: `landed` (`docs/audits/operator-decisions-20261127-1131-v117-below-floor-ivs.md`) |
| floor at global-gate resumption | `docs/audits/pragmatic-review-report-v129.md#CR-01` | the `kept_verdicts` branch of `resume_global_gate` | this root (the no-kept branch it did not sweep) | not attempted: `landed` (`docs/audits/operator-decisions-20261128-2333-v129-landed.md`) |
| target-subset refusals (v165 `CR-02`) | `docs/audits/pragmatic-review-report-v64.md#CR-03` | named the set relations in the B5 refusal | this root (no route) | the v63 guide's card that closed it `verified` (`docs/impl-guides/pragmatic-review-report-v63-impl-guide-20261105-0120-verify-report-20261105-0940.md`): converged |
| target-subset refusals | `docs/audits/pragmatic-review-report-v117.md#CR-02` | the `--demote` correction | this root (restore stays restore-only) | not attempted: `landed` (same register as v117 `CR-01`) |
| gaps of a round's collections (v165 `CR-03`) | `docs/audits/pragmatic-review-report-v138.md#CR-01` | the overlap rule | v157 | not attempted: `landed` (`docs/audits/operator-decisions-20261129-0918-v138-landed.md`) |
| gaps of a round's collections | `docs/audits/pragmatic-review-report-v157.md#CR-01` | one gap rule for both derivers | this root (one base per collection) | not attempted: `landed` (`docs/audits/operator-decisions-20261201-0748-v157-landed.md`) |
| the attempt context (v165 `CR-04`) | `docs/audits/pragmatic-review-report-v22.md#CR-07` | kept the binding at `launch-verify` | `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-05` | the v22 guide's cards `verified`: converged |
| the attempt context | `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-05` | the `start-impl/SKILL.md` sentence (that guide's IMPL-18) | this root (two dead ends in the sentence) | IMPL-18 `verified` by `…-impl-guide-20261203-1447-verify-report-20261203-2340.md`: converged |
| the corpus row (v165 `CR-05`) | `docs/audits/pragmatic-review-report-v115.md#CR-01` | admitted the recorded interpreter | this root (the environment prefix) | not attempted: `landed` (`docs/audits/operator-decisions-20261127-0739-v115-landed-and-release-order.md`) |
| report-kit's card list (v165 `CR-06`) | `docs/audits/pragmatic-review-report-v97.md#CR-03` | narrowed the brief by launch inputs | this root (`--with-run` siblings) | not attempted: `landed` (`docs/audits/operator-decisions-20261119-2319-v97-landed.md`) |
| a writer's test scope (v164 `CR-05`) | none before v164 | — | this root | not attempted: first carded here |
| integrator bytes and shards (v164 `CR-06`) | the toolkit-repair guide's IMPL-14 (`integrate/dirty` names the gap-commit route) | the refusal's route | v164 | `verified` by `…-20261203-1447-verify-report-20261204-0200.md`: converged |
| v164 `CR-01`..`CR-04`, `CR-07` | the toolkit-repair EFF-01 round (`…-20261204-0406-impl-guide-20261204-0415.md`) and the round-2 writer of IMPL-3 (`df68ed90`) | their sites | the closing outcome `f3ab71b6` (EFF-01 achieved) | the sites read at target; the rows are open only because no card cited them |

**Convergence gate.** No subject has an attempted cycle that ended unconverged: each carded prior cycle closed what it named, and the rest closed `landed` or carded nothing. Every attempted count is 0, so the gate does not fire. **Paperwork gate.** Every listed cycle changed a tool, a test or a skill, so none is a paperwork cycle, and the gate does not fire.

This guide proposes nothing `rejected`, `discharged` or `landed`, and it writes no decision row. **No card needs a decision** (`## Open at planning` names the one contingency that would raise one).

## Planning base and evidence

- **Base.** `ee56e78ec2601b5c141555e3481313f58021a66c` on `claude/delivery-overhead-cuts-20261013`, where `version.txt` reads `16.12.68`: the 16.12.68 release `4830277342e0d274c65af57a8c432bebe3f20c7b` plus v165 (`a7262739`) and the `G-447`/`G-448` register (`ee56e78e`). No tool, test, reference or skill differs from `48302773`.
- **Trees.** Each is a `git clone --shared` under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/tr2plan/`; `plan/` below is that folder's `plan/`:
  - `pbase`, detached at the base: every base reading, the open and closed sets, the context packet;
  - `pprev`, detached at v164's emission commit `3bc4f584c0a46eeb39446e148fc550ffb1375cb6`: the record-only cards' off-target controls;
  - `ccopy`, a sparse `docs/` shared clone of the szallas copy `…/c30-next-20261116/tr2/consumer-copy`, detached at the consumer's HEAD `9d9ff299b07d69f2b20a2007b5d6ea13509b7e35`: read only, by `resume` and an in-memory probe;
  - `pclone`, at the base: the staged gate and plan admission over this guide and its Goal doc, staged. It is left in place.
- **Interpreter and environment.** `/Users/botmateusz/.claude/skills-runtime/bin/python3` (Python 3.14.10) first on `PATH`, `PYTHONPATH` and `VIRTUAL_ENV` unset (`scripts/env.sh`), `TMUX` and `TMUX_PANE` unset, `PYTHONDONTWRITEBYTECODE=1`, `TMPDIR` under `tr2plan/tmp`, `PLUMBRULE_HOST_GATE_LOCK` at `tr2plan/lock`.
- **Planning route.** `python3 tools/launch_preconditions.py rung --task-class planning --variant default --runtime claude-code --selectors model,effort` resolves `{'effort': 'max', 'model': 'claude-opus-5-5'}`, authority `final`, and `--variant high` the same (`plan/runs/planning-rung.out`). This planner ran on that pair.
- **Source cells.** `plan/cells.py` extracts each row's `Read how` command and its `Read how` and `Value at emission` cells from the committed reports with `markdown-it-py`, and `plan/render.py` copies them into this guide byte for byte. Command SHA-256 (with its trailing newline), `plan/cells/<root>-CR-0N.cmd`:
  - v165 `CR-01` `0a93d62de2baa0a104434add5f1bda50691042bc5fa1424bc80ca70c0e257e45`, `CR-02` `59ffd27447d1f3f4a68d24f5e8bb63decf77a60a04d7fa0290e48e4caa3c9a3b`, `CR-03` `bdd10a629c483b7e1ddce23bccebd941eddf15e55b5f178b200cb4056b61f826`, `CR-04` `cd90d5cb193c142962687c1118e11e7c700644daaf680af96be2fb39eae76995`, `CR-05` `edbd68a4d2e2333e05d583fe79ce6c5165c11c9f22089f14fb56ce4399626a69`, `CR-06` `69da0e6676928b4f14de3f3b9c1b177908f5902571be825633abf894e4ab8c8a`;
  - v164 `CR-01` `68b0fc6474c5a6af10d8f98acc58cb43ec608768c195ce75ff159d663c4069b4`, `CR-02` `476a5e61567b65e4db23dfe45086c25355e6973829633a4b0e695def9d5c084a`, `CR-03` `6db706e3743db83629c6fdbdd247528e51d49387bb90c47f23470e081e5c33fc`, `CR-04` `c26369c0feae3e4056adc1028b2d107bce0ad0ebc66e1418083e3cd8e6d9ad76`, `CR-05` `57ea41e1c14b8b90e6d71006b9305ccfdbb229861f5eed24ae9f3464682145d7`, `CR-06` `ef9e8a12aef58fcd47f4144a33e4532ae0ac3ac51581d22d0e50493c52dafd0f`, `CR-07` `1bcb6a78de51a4479ce972440ca9883a0647c4d37406645665fd2f72ba20926e`.

### What the base reads

1. **The thirteen source readings** each exit 0 at the base (`plan/runs/base-<root>-CR-0N.out`):
   - v165: `CR-01` prints `references/review-cycle-phase-contract.py:6531`; `CR-02` its six lines; `CR-03` `tools/wave_driver.py:5411` and `:9680`; `CR-04` `start-impl/SKILL.md:106` and `tools/round_close.py:7063`; `CR-05` `False` for all five forms; `CR-06` `tools/report_kit.py:429`. Each is its value at emission.
   - v164: `CR-01` prints two lines, `tools/wave_driver.py:5111` and `tools/wave_driver.py:10480`, which are its two declared exceptions moved by later edits (the quality-gate command `"python3 tools/skill_payload_budget.py",` and the `codex_thread` launch-inventory `"command"` string, read by IMPL-12's lead); `CR-02`, `CR-03`, `CR-04` and `CR-07` print nothing; `CR-05` prints `impl-guide/SKILL.md` and `references/execution-cost-controls.md`; `CR-06` prints `tools/round_close.py:582` and the fourteen tracked `_2` shards.
   - So v164 `CR-01`..`CR-04` and `CR-07` read at target, as v165's `## v164 rows at this commit` recorded at `48302773`, and `CR-05` and `CR-06` still reproduce.
2. **Off-target controls** at v164's emission commit, in `pprev`: `CR-01` prints its 22 lines, `CR-02` `tools/implementation_authorship.py`, `CR-03` `tools/wave_driver.py:7215`, `CR-04` two lines, `CR-07` two lines (`plan/runs/prev-v164-CR-0N.out`). Each record-only reading is therefore not vacuous.
3. **The consumer, read only.** In `ccopy`, stock `round_close.py resume … --global-gate-resumption 'docs/audits/operator-decisions-20261203-1601-booking-money-path-resume.md#RESUME-01'` exits 0 reading `blocked`, `scope gate`, `next_attempt` null, spent 1 of 8 (`plan/runs/a1-resume-stock.out`). v165's in-memory probe `plan/probe_floor_after_resumption.py` (a copy of `tr2/scripts/probe_floor_after_resumption.py`), which replaces `resume_global_gate` in its own process with the floor split and writes nothing, reads `verify dirty`, `stop_reason None`, `next_attempt 2`, with `…-verify-report-20261201-2305.md#IV-01` in `below_floor_ivs` and `open_target_ivs []` (`plan/runs/p1-resume-probe.out`). That is IMPL-1's effect on the consumer, and `G-448`'s plain-resume hand-back.
4. **Chain matrix.** `CHAIN_MATRIX` holds 18 cells; none cites a source ref of this package (the three matrix leads print `[]` per ref, `plan/runs/base-lead-matrix-*.out`). `NO_CHAIN_SHAPE` holds its ten keys. The leads' positive control, the existing `attempt-context` pair's ref `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01`, prints `['legacy', 'new']`.
5. **Pinning tests of changed refusal texts** (v164 `CR-05`'s rule), `git grep -l -F -e <message> HEAD -- tests` at the base (`plan/runs/pinned-text-grep.txt`): the `CR-02` messages are pinned in `tests/test_observation_targets.py` and `tests/test_round_close_2.py`; `effect chain omits an unsuperseded implementation report` in `tests/test_round_close_effect_branch.py`, and the replanned-first-attempt refusal by the regular expression `first attempt .* is committed` in `tests/test_round_close_2.py`; `integrate/dirty` in `tests/test_refusal_route_census.py` and `tests/test_round_close.py`. Each card's `- Pinned text:` line names its messages, and its `- Files:` lists those tests.
6. **Context figures.** The `CLAUDE.md` one-liner prints `(26016, 'delivery')` for `start-impl/SKILL.md`, `(46936, 'delivery')` for `impl-guide/SKILL.md`, `(39297, 'delivery')` for `review-cycle/SKILL.md`, and `[]` for `references/execution-cost-controls.md`, `references/review-cycle-phase-contract.py` and `tools/round_close.py` (`plan/runs/base-context-oneliner.out`). `wc -c` reads `start-impl/SKILL.md` 47,614 B, `impl-guide/SKILL.md` 47,997 B, `impl-verify/SKILL.md` 47,328 B and `review-cycle/SKILL.md` 47,788 B against the 48,000 B target; `python3 tools/skill_payload_budget.py` reports `impl-guide` 3 B under the target and a re-derived target over the 50,000 B hard cap, so `impl-guide/SKILL.md` cannot grow.
7. **The context packet.** `python3 tools/context_packet.py build --root . --commit ee56e78ec2601b5c141555e3481313f58021a66c` with the thirteen requests in caller order exits 2 with decision `blocked` ("committed artifact is unavailable: source.md", a quoted example ref inside v117), and `verify` with the same requests exits 2 (`plan/runs/packet.json`). Its `full_read_paths` are v165, v164, v117, v129 and v64. This planner read v165 and v164 in full and the cited rows of v117, v129 and v64, beside the registers, the code and the tests.
8. **Whole-tree baseline.** The 16.12.68 release gate at `f3ab71b6be0a2a21931199c5c181592b5753ff24`: `Ran 6778 tests in 685.4s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, on this host. Its 175 records in `~/.local/state/plumbrule/gate-timings.jsonl` are at `jobs` 18 and depth `full`, every `returncode` 0 (`plan/runs/baseline-modules.txt`). `python3 tools/round_evidence.py gate-reuse --root . --measured f3ab71b6be0a2a21931199c5c181592b5753ff24 --head HEAD` exits 1, `reusable: false`, naming six changed gate inputs (`CHANGELOG.md`, `CLAUDE.md`, `version.txt`, `docs/current-state-history.md` and the two committed source artifacts; `plan/runs/gate-reuse-base.out`). So no whole-tree run is reused across them, and the round's own integrated run is its measurement.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261204-1057-v165-admission-and-szallas-handback.md`: `G-447` admits v165 `CR-01`..`CR-06` and v164 `CR-01`..`CR-07` as one `delivery` package, floor `low`, round bound 20, release 16.12.69; `G-448` reads the szallas `IV-01` as below the floor, keeps the consumer's committed O(1), makes the hand-back a plain `resume` on 16.12.69, and still delivers `CR-02`'s `--restore` route for a genuinely omitted target IV.
- `docs/audits/operator-decisions-20261203-1440-toolkit-repair-skill.md`: `G-444-D1`..`D9` and `P17` (the route, its steps, the refusal-fix cell, admission parity).
- `docs/audits/operator-decisions-20261202-2020-g423-stall-and-consumer-defect-route.md`: `G-435-Q1` (D1-A, a cell to `cycle_complete` in both layouts, no `NO_CHAIN_SHAPE` exemption), `G-435-Q2` (D2-A, consumer repositories read only), `G-435-Q3` (D3-A), and `G-429-Q1`.
- `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162` (release authority) and `docs/audits/operator-decisions-20261201-1920-ldr-cycle-and-consumer-queue.md`: `G-426` (blocker mode) and `G-422-Q2`.
- `docs/audits/operator-decisions-20261201-2135-g423-source-defaults.md#G-428-Q13`: nothing moves off a delivery skill's mandatory path, and no slimming or decoupling.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: `economy` and `standard` implementation goes to Codex Luna, and `high` stays with Claude.
- `docs/plumbrule/repo-conventions.md` does not exist. No card creates a `tools/*.py` module; should one become necessary, it is claimed byte-neutrally in an existing `review-cycle/SKILL.md` step-table row (`G-422-Q2`, `G-429-Q1`).
- The planner was launched by a stage brief and does not read the vault; the cycle coordinator owns memory. The two auto-memory entries, `hotfix-blocker-mode` (`G-426`) and `consumer-repos-read-only` (`G-435`), are applied below.

**Tiers.**
- **`high`:** IMPL-1 rewrites the phase contract's resumption classification, which observe's pre-write replay, `resume`, `repair-preflight` and `correct-observation` all replay through `resume_machine` (a contract rewrite across modules). IMPL-2 creates a new shared mechanism, the one route composer every target-subset refusal of `tools/round_close.py` and `tools/observation_correction.py` uses, and a new lifecycle correction kind; IMPL-3's cell depends on both. This is the brief's direction as well.
- **`standard`:** IMPL-4 to IMPL-16. Each is work against a stated Definition of Done and an existing model; none names a new shared mechanism other cards depend on or a contract rewrite across modules, and none repeats a `failed` or `partial` card. IMPL-12 to IMPL-16 are record-only readings, which never go below `standard`.
- **Agent 1** carries IMPL-1, IMPL-2 and IMPL-3 and resolves to `high`. IMPL-3 is `standard` work by its nature (a chain cell against an existing seam), but it depends on both and the brief places it in wave 1, so it shares their agent (fail-closed dependency inside one wave); its card records the agent's resolved `high`, and it pays the uplift.

**Choices the sources left to the planner, taken here and not operator decisions:**
1. **The wave-1 cell is the consumer's real shape.** The brief and `G-435-Q1` name it: a `GLOBAL_GATE`-blocked verification whose IV is below the floor, a no-kept act, an O(1) without that IV, `resume`, a repair round and completion, with the consumer-shape refused variant (the O(1) naming the below-floor IV) as the negative control. `CR-02`'s B5 half rides in the same chain at its next observation. v165 `CR-01`'s own cell names a blocked verification with a below-floor and an at-floor IV; the at-floor half completes only through a target-IV replan, which the existing `target-iv-replan` cells drive to `terminal`, so IMPL-1 and IMPL-2 drive that half through `observe` and `resume` in their own tests (deviation 1).
2. **The cells of v165 `CR-03`, `CR-05`, `CR-06` and v164 `CR-05`, `CR-06` share one `with-run` shape.** It is the round in which B1 to B3 were met: a native run and a delegated sibling closed together by `close-round --with-run`, so one collection holds two writer bases. One chain per layout carries all five lawful routes (deviation 2). `CR-04`'s cell is the effect-branch attempt, IMPL-11.
3. **v164 `CR-05`'s "guide-plan reader over a refusal-text card"** reads a declared line: a card that changes a refusal's text names each old message on a `- Pinned text:` line of its Scope section, and the reader refuses a `tests/` file that `git grep -l -F` of that message finds at the guide's base and that the card's `- Files:` does not list. This guide's refusal-text cards (IMPL-2, IMPL-5, IMPL-9) already carry the line, so the reader reads this guide clean when it lands (deviation 3).
4. **Record-only re-cards for v164 `CR-01`..`CR-04` and `CR-07`** (the brief; `G-447`). Each reading was re-measured at the base and returns its target, so each card changes no byte and closes on its reading. They sit in the last wave because their readings read `tools/*.py` and `references/*.py`, which waves 1 to 3 rewrite (relation 1).
5. **Wave order is the brief's.** Waves 2 to 4 hold no card of wave 1's agent; they are ordered after it by the brief's priority under `G-426` (declared as IMPL-3's `Blocks`), and by file ownership where they share a file (`## Execution plan`).
6. **No context re-record is planned.** `start-impl/SKILL.md` (IMPL-5) and `impl-guide/SKILL.md` (IMPL-8) change byte-neutrally, and the other files are on no family's mandatory path.

**Deviations from the sources, with reasons.**
1. **v165 `CR-01`'s cell** carries the consumer's shape (below-floor IV only) to `terminal`, not the two-IV chain the row names; the at-floor half is driven through `observe`, `resume` and the routed refusal in IMPL-1's and IMPL-2's tests, short of `terminal` (choice 1). The brief names the consumer's shape, and `G-435-Q1` asks for "the consumer's real shape".
2. **One cell for five rows.** v165 `CR-03`, `CR-05` and `CR-06` each name their own cell; v164 `CR-05` and `CR-06` name none, and `toolkit-repair` step 6 requires one for every fix. IMPL-10 drives all five in one `with-run` shape per layout (choice 2); if one test cannot hold them within the suite's longest module, the card may split them across two shapes, each to `terminal` in both layouts.
3. **v164 `CR-05`'s reader** reads a declared `- Pinned text:` Scope line (choice 3); the source names the reader but no declaration.
4. **Added cards.** IMPL-3, IMPL-10 and IMPL-11 add cells no `Area` cell names; they follow `G-435-Q1`, `G-444-D6` and `toolkit-repair` step 6.

## Open at planning

- **No card needs a decision.** Every binding answer is in the registers.
- **The one contingency.** IMPL-8 must add its rule to `impl-guide/SKILL.md` byte-neutrally: the file is 3 B under its 48,000 B target, the re-derived target is over the 50,000 B cap, the file is on the delivery mandatory path, and `G-428-Q13` moves nothing out. If the writer finds no byte-neutral wording, IMPL-8 stops `blocked`, naming the bytes it is short, and the question returns to the operator (`G-428-Q9`'s ladder was an operator answer for one card, not a standing rule). Recommended answer, should it be needed: a byte-neutral rewording of the same paragraph, reviewed in the verifier's `## Holistic audit`.
- **The round bound** is 20 (`G-447`), the parent plan's `**Budget decision:**`.
- **The consumer.** No card and no test reads, copies or changes a consumer repository (`G-435-Q2`). The szallas hand-back is the coordinator's, after the 16.12.69 release, from `9d9ff299` (`G-448`); BC-1 reads its predicted `resume` on a copy.
- **Byte-unchanged files.** `references/runtime-execution.md` (admitted only through `--commit-index`, `REPORT_CONTRACT_IDENTITY`), `impl-verify/SKILL.md`, `review-cycle/SKILL.md` (47,788 B) and `references/finding_guard.py` stay byte-unchanged; `start-impl/SKILL.md` stays 47,614 B and `impl-guide/SKILL.md` 47,997 B. A writer that finds a reason to change one reports a deviation and changes nothing.
- **A toolkit defect a card exposes** stops that card `blocked`, naming the defect, and enters through `toolkit-repair`'s intake. No card repairs anything outside its Scope.
- **The release step.** After every card is verified, `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change once, to 16.12.69, and `./install.sh` links the skills (`G-162`).
- **Evidence retention.** Run no `evidence_retention.py prune --apply` or `sweep --apply` over `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116` until the closing outcome is committed.

**Outside this guide's scope, named so their absence is not read as completion:**
- the other 60 refs `finding_guard.py open` lists at the base;
- widening the refusal-route census to the phase contract's `…Violation` raises or to `tools/observation_correction.py` (v165 dropped it as additive);
- any change to the scope gate, which stays the operator's stop for genuinely new scope;
- the szallas hand-back itself.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v165.md#CR-01` | `resume_global_gate` (IMPL-1), replayed by `round_close.py observe`, `resume`, `repair-preflight` and `correct-observation` through `resume_machine`; the consumer's shape to `terminal` (IMPL-3) | `CR-01`'s reading; IMPL-1's tests; the `global-gate-floor` cells; BC-1's consumer `resume` | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v165.md#CR-02` | the route composer and `correct-observation --restore` in `tools/round_close.py` and `tools/observation_correction.py` (IMPL-2), reached by `observe`, `resume` and `correct-observation`; B5 in IMPL-3's chain | `CR-02`'s reading; IMPL-2's tests; the cells' negative controls | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v165.md#CR-03` | `_collection_bases`, read by `_collect_between_collections` (`launch-verify`) and `_outcome_collections_with_gaps` (`launch-outcome`, `terminal_owner`) (IMPL-4); the `with-run` cells (IMPL-10) | `CR-03`'s reading; IMPL-4's tests; the `with-run` cells | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v165.md#CR-04` | the `start-impl/SKILL.md` sentence and the effect-branch replay reached from `repair_dispatch_context` at `launch-verify` (IMPL-5); the `effect-attempt-context` cells (IMPL-11) | `CR-04`'s reading; IMPL-5's tests; the cells | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v165.md#CR-05` | `_corpus_sweep_run`, read by the delegated close (IMPL-6); the `with-run` cells | `CR-05`'s reading; the cells | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v165.md#CR-06` | `report_kit.generate` (IMPL-7), run by `round_close.py report-kit`; the `with-run` cells | `CR-06`'s reading; the cells | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v164.md#CR-05` | the `impl-guide/SKILL.md` rule, the `references/execution-cost-controls.md` sentence, `writer_test_scope` read by every generated brief, and the guide-plan reader in the staged and whole-tree gates (IMPL-8); the `with-run` cells | `CR-05`'s reading; the reader over this guide; the cells | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v164.md#CR-06` | `integrate` and `close-round`'s call of it, and `card_scope_paths` read by `collect` and plan admission (IMPL-9); the `with-run` cells | `CR-06`'s reading; IMPL-9's tests; the cells | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v164.md#CR-01`, `docs/audits/pragmatic-review-report-v164.md#CR-02`, `docs/audits/pragmatic-review-report-v164.md#CR-03`, `docs/audits/pragmatic-review-report-v164.md#CR-04`, `docs/audits/pragmatic-review-report-v164.md#CR-07` | none: record-only (IMPL-12 to IMPL-16) | each reading, at target | the verifier |

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| **One floor split per IV-carrying chain head.** Every path that makes a verification carrying IV rows the chain head classifies those rows by the package floor, as `_accept_verification` does; a no-kept resumption imports no verdict but holds its blocked report's IVs. | IMPL-1 | `references/review-cycle-phase-contract.py` | IMPL-2, IMPL-3 |
| **The target-subset route.** One composer in `tools/round_close.py` renders the `Next:` of every refusal of an observation's target subset from the replay's own sets: for a typed row, the `observe` command with one `--target-subset` per lawful ref; for a committed row, `correct-observation … --restore <IV ref>`. | IMPL-2 | `tools/round_close.py`, `tools/observation_correction.py` | IMPL-3, and every later target-subset refusal |
| **`correct-observation --restore`.** The sibling of `--demote`: one correction block that puts back the held target IVs a committed O(n) omitted, derived from the original commit, validated through `resume_machine(_prospective_correction=…)`, with rows, snapshots, costs and physical iteration identity kept. | IMPL-2 | `tools/observation_correction.py` | IMPL-2's tests |
| **Every writer base of a collection.** `_collection_bases(path)` returns every `expected_base` a collection's terminal records or receipts hold; both gap derivers read it, and the ranges between one collection's bases join the ordered set under the existing gap rule. | IMPL-4 | `tools/wave_driver.py` | IMPL-10 |
| **The `- Pinned text:` Scope line.** A card that changes a refusal's text names each old message on one `- Pinned text:` line of its Scope section, each message in its own backtick span, and its `- Files:` lists every `tests/` file `git grep -l -F` of that message finds at the guide's base; a guide-plan reader refuses one it omits. | IMPL-8 (rule and reader); IMPL-2, IMPL-5, IMPL-9 (this guide's uses) | `impl-guide/SKILL.md`, `tests/test_runtime_execution_contract.py` | every later refusal-text card |
| **A Test scope in both layouts.** The generated writer `Test scope` names each owned test module once per layout: the default and `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new`. | IMPL-8 | `tools/wave_driver.py`, `references/execution-cost-controls.md` | every later writer brief |
| **Declared integration paths through the picks.** `integrate` leaves the close's declared `--integration-path` bytes pending through the picks, as it leaves appended register rows; a Scope naming `tests/<m>.py` owns its `tests/<m>_2.py` shard. | IMPL-9 | `tools/round_close.py`, `tools/wave_driver.py`, `tools/round_evidence.py` | IMPL-10 |
| **Three new consumer-shape cells.** `global-gate-floor`, `with-run` and `effect-attempt-context`, each a legacy and a new `CHAIN_MATRIX` cell to `terminal`, with the refused variants as negative controls. | IMPL-3, IMPL-10, IMPL-11 | `tests/test_consumer_chain_e2e.py` and their own modules | `unshaped_consumer_reports` |

**Note:** IMPL-1 creates the classification IMPL-2 routes and IMPL-3 drives; IMPL-4, IMPL-6, IMPL-7, IMPL-8 and IMPL-9 create what IMPL-10 drives; IMPL-5 creates what IMPL-11 drives. The execution plan orders them so.

## Cards

### IMPL-1: a no-kept global-gate resumption classifies the blocked verification's IV rows by the package floor, as `_accept_verification` does — a below-floor IV is held below the floor, an at-floor IV is target work, and no verdict is imported

**Source:** `docs/audits/pragmatic-review-report-v165.md#CR-01`
**Severity/Priority:** ❌ crit.
**Workstream:** A — the consumer block
**Wave:** 1
**Reasoning tier:** high
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6778 tests in 685.4s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f3ab71b6be0a2a21931199c5c181592b5753ff24` on this host by the 16.12.68 release gate; `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_global_gate_resumption 37.4 s, tests.test_review_cycle_phase_contract 6.1 s, tests.test_round_evidence 127.7 s, tests.test_refusal_route_census 4.7 s

#### Context

`resume_global_gate` in `references/review-cycle-phase-contract.py` continues a `GLOBAL_GATE` stop under a committed act. With no `kept_verdicts`, it sets `verification_chain_head=blocked.report` and returns. `_accept_verification` had stopped at `GLOBAL_GATE` before its floor split (`_below_floor_iv_refs`), so neither `open_target_ivs` nor `_below_floor_ivs` holds the blocked report's IV rows. The first observation after the act meets them as entering refs of the cycle's own lineage, and `record_iteration`'s `entered_legacy` drops only target, outside-cycle and held below-floor refs, so the scope gate fires on an IV the floor makes legacy.

The szallas booking money-path cycle is blocked on it at `9d9ff299`: its `IV-01` is `💡 low` under the package's `medium` floor, its own verification calls it below the floor, and `resume` reads `scope gate` with `below_floor_ivs []` and `open_target_ivs []` (v165 R-A1b; `## Planning base and evidence` item 3). `G-448` reads `IV-01` as below the floor: the consumer's committed O(1) stays valid, and the hand-back is a plain `resume`.

`58ae2997` introduced the act before any floor split existed; `85a68e89` added the split to `_accept_verification`; v117 `CR-01` made `observe` refuse a new row naming a held below-floor IV; v129 `CR-01` added `kept_verdicts` only. None swept the no-kept branch.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v165.md#CR-01` — Read how: `python3 -c "import ast,pathlib as P;p='references/review-cycle-phase-contract.py';t=ast.parse(P.Path(p).read_text(encoding='utf-8'));[print(f'{p}:{c.lineno}') for f in ast.walk(t) if isinstance(f,ast.FunctionDef) and f.name not in ('_accept_verification','recover_pre_admission_block') and '_below_floor_iv_refs(' not in ast.unparse(f) for c in ast.walk(f) if isinstance(c,ast.Call) and getattr(c.func,'attr','')=='_replace_pointers' for k in c.keywords if k.arg=='verification_chain_head' and not (isinstance(k.value,ast.Constant) and k.value.value is None)]"` — from the toolkit root. proxy: a non-`None` `verification_chain_head` handed to `_replace_pointers` inside a function whose source never calls `_below_floor_iv_refs(`, with `_accept_verification` (the split itself) and `recover_pre_admission_block` (its report carries no `IV-nn` by impl-verify's PRE-ADMISSION BLOCKED FORM) left out by name; negative control: the scratch clone `ctl`, whose `resume_global_gate` calls `resumed._below_floor_iv_refs(blocked, …)` ahead of the recovery set (R-S CR-01, R-N) → nothing printed

Value at emission: 1 instance: `references/review-cycle-phase-contract.py:6531`; target: 0

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the command. Re-run at the planning base, it prints `references/review-cycle-phase-contract.py:6531`, exit 0, the value at emission (`plan/runs/base-v165-CR-01.out`). It is a proxy over `references/review-cycle-phase-contract.py`'s source: the card's tests are its behavioural half, and BC-1 reads the consumer's `resume`.

#### What to do

1. In `resume_global_gate`'s no-kept branch, classify the blocked verification the machine already holds (`_blocked_global_verification`) through `_below_floor_iv_refs`, with no downgraded card (the act imports no verdict), and store its rows exactly as `_accept_verification` stores them: below the floor into `_below_floor_ivs`, the rest into `open_target_ivs` and the cycle target lineage. Leave `cumulative_outcomes`, `latest_measured_outcomes` and the recovery set as they are, and leave the `kept_verdicts` branch unchanged.
2. Keep the class, not the instance: any other function that hands `_replace_pointers` a non-`None` `verification_chain_head` for a report carrying IV rows classifies them the same way. `recover_pre_admission_block` is outside the class (its report carries no `IV-nn`), and the source's reading names it.
3. Cover it in `tests/test_global_gate_resumption.py`, comparing exact values with `assertEqual`:
   - the consumer's shape: a blocked report whose only IV is below the floor; after a no-kept act, the IV is in `below_floor_ivs`, `open_target_ivs` is empty, an O(1) that omits it is admitted, and `resume` reads `verify dirty`, `stop_reason` null and next attempt 2;
   - an at-floor IV of a blocked report is held in `open_target_ivs` and the cycle lineage; an O(1) naming it is admitted and `resume` reads `verify dirty`; an O(1) omitting it is refused before any write, with the ledger and snapshots byte-unchanged;
   - no verdict is imported: `cumulative_outcomes` and the recovery cards equal what the no-kept act gave before the change;
   - an O(1) naming the below-floor IV is refused (v117 `CR-01`'s refusal; IMPL-2 gives it its route).
4. The second half of `ObservedGlobalGateTests.test_blocked_reports_own_iv_enters_as_a_target` pinned the admit-then-stop shape (an O(1) omitting the at-floor IV admitted, then `scope gate`). Make it assert the refusal before the write; its first half, an at-floor IV entering as a target, stays.

Reuse: `grep -n "def _below_floor_iv_refs" references/review-cycle-phase-contract.py` → hit, line 6891; `grep -n "self._blocked_global_verification = evidence" references/review-cycle-phase-contract.py` → hit, line 6700; `grep -n "def resume_global_gate" references/review-cycle-phase-contract.py` → hit, line 6453; the in-memory shape is `plan/probe_floor_after_resumption.py`'s `classified`.

#### Scope
- Files: `references/review-cycle-phase-contract.py`, `tests/test_global_gate_resumption.py`, `tests/refusal_routes_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none
- Whole-tree readers this change reaches, run by name at integration: `tests.test_global_gate_resumption`, `tests.test_review_cycle_phase_contract`, `tests.test_round_evidence` (its global-gate resumption tests), `tests.test_refusal_route_census`, `tests.test_lightweight_contract.LifecycleFixtureRoleTests`.

#### Definition of Done
- [ ] **The reading.** The class sweep `python3 -c "import ast,pathlib as P;p='references/review-cycle-phase-contract.py';t=ast.parse(P.Path(p).read_text(encoding='utf-8'));[print(f'{p}:{c.lineno}') for f in ast.walk(t) if isinstance(f,ast.FunctionDef) and f.name not in ('_accept_verification','recover_pre_admission_block') and '_below_floor_iv_refs(' not in ast.unparse(f) for c in ast.walk(f) if isinstance(c,ast.Call) and getattr(c.func,'attr','')=='_replace_pointers' for k in c.keywords if k.arg=='verification_chain_head' and not (isinstance(k.value,ast.Constant) and k.value.value is None)]"`, the source command, prints nothing at the round's result commit, exit 0 (target 0), where the planning base prints `references/review-cycle-phase-contract.py:6531`.
- [ ] **The consumer's shape.** After a no-kept act over a blocked report whose IV is below the floor, `resume` over an O(1) that omits the IV reads `verify dirty`, `stop_reason` null and next attempt 2, with the IV in `below_floor_ivs`; at the planning base the same sequence reads `scope gate`. Removing the classification from `resume_global_gate` reddens the test.
- [ ] **At-floor IVs.** An at-floor IV of a blocked report is in `open_target_ivs` after the act, and an O(1) omitting it is refused before any write.
- [ ] **No verdict imported.** `cumulative_outcomes` and the recovery cards are unchanged by the act; `KeptVerdictResumptionTests` pass unchanged.
- [ ] **Both layouts.** The card's tests pass under the default and under `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new`, and every lifecycle path a test compares goes through `identity()`.
- [ ] **Readers pass.** `tests.test_global_gate_resumption`, `tests.test_review_cycle_phase_contract`, `tests.test_refusal_route_census` and `tests.test_lightweight_contract.LifecycleFixtureRoleTests` pass at the round's result commit.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A blocked report with no IV rows stores nothing: `below_floor_ivs` and `open_target_ivs` stay empty after the act.
- With no stored severity floor every IV stays target work, so an O(1) omitting it is refused.
- A second act on the same blocked report stays refused as stale.
- A `kept_verdicts` act still accepts the blocked report through `_accept_verification`, and its IV classification is the one that method already made.

#### Test scenarios
- **Unit:** `resume_global_gate` with a no-kept act over a blocked report holding `IV-01` (`💡 low`, floor `medium`) and `IV-02` (`⚠️ med.`) gives `below_floor_ivs == {IV-01}` and `open_target_ivs` holding only `IV-02`; without the classification both are empty and the test fails.
- **Integration:** the consumer's O(1) shape exits 0 at `observe`, and `resume` reads `verify dirty` with next attempt 2; at the planning base the same sequence ends at `scope gate`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2, IMPL-3

### IMPL-2: every refusal of an observation's target subset names its lawful route — the exact `--target-subset` list the replay admits for a typed row, and `correct-observation --restore <IV ref>` for a committed one

**Source:** `docs/audits/pragmatic-review-report-v165.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — the consumer block
**Wave:** 1
**Reasoning tier:** high
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6778 tests in 685.4s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f3ab71b6be0a2a21931199c5c181592b5753ff24` on this host by the 16.12.68 release gate; `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_observation_targets 11.4 s, tests.test_observation_correction 21.2 s, tests.test_round_close_2 201.5 s, tests.test_global_gate_resumption 37.4 s, tests.test_refusal_route_census 4.7 s

#### Context

Six sites refuse an observation's target subset and throw away the lawful subset the replay already holds (v165 `CR-02`):
- `_resume_observations`' contradiction refusal (B5) ends `Next: none at 16.12.68 — report it (toolkit-repair)`, though dropping the departed ref was the lawful row;
- `replay_observations`' refusal of a typed row naming a held below-floor IV names those refs, then only the generic observe template;
- the contract's `ScopeViolation`s reach the CLI untailed from `_validate_observation_targets` (`IterationSnapshot.derive`, `validate_observation_targets`) and from `replay_observations`' `record_iteration`: "target subset must be a subset of O(n)" and "ledger target subset must retain every still-open target ref";
- `observation_correction.derive` refuses "only a completely omitted target subset can be restored", with no `Next:`.

After IMPL-1, a no-kept act holds an at-floor IV of the blocked report, so an O(1) omitting it is refused before the write by the retention predicate; this card gives that refusal its route. A ledger committed before the fix in that shape (16.12.68 admitted it) meets the same predicate at `resume`; `--restore` is its correction (`G-448` keeps it for a genuinely omitted target IV). The refusal-route census admits all six today: it reads `…Error`/`…Refusal`/`…Blocked` raises of seven files and counts a `Next: none` tail as swept (v165 R-C1).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v165.md#CR-02` — Read how: `python3 -c "import ast,pathlib as P;S=('tools/round_close.py','tools/observation_correction.py');F={f.name:(p,f) for p in S for f in ast.walk(ast.parse(P.Path(p).read_text(encoding='utf-8'))) if isinstance(f,ast.FunctionDef)};R=lambda s:'--target-subset' not in s and 'correct-observation' not in s;T=lambda s:'target subset' in s or 'target or deltas' in s;G=lambda f:{id(c) for t in ast.walk(f) if isinstance(t,ast.Try) and any(h.type is not None and 'Violation' in ast.unparse(h.type) for h in t.handlers) for b in t.body for c in ast.walk(b)};K={'_validate_observation_targets':('derive','validate_observation_targets'),'replay_observations':('record_iteration',)};[print(f'{p}:{n.lineno}') for k in ('_resume_observations','replay_observations','derive') for p,f in [F[k]] for n in ast.walk(f) if (isinstance(n,ast.Raise) or (isinstance(n,ast.Call) and getattr(n.func,'id','')=='_fail')) and T(s:=ast.unparse(n)) and R(s)];[print(f'{p}:{c.lineno}') for k,a in K.items() for p,f in [F[k]] for g in [G(f)] for c in ast.walk(f) if isinstance(c,ast.Call) and getattr(c.func,'attr','') in a and 'target_subset=targets' not in ast.unparse(c) and id(c) not in g]"` — from the toolkit root. proxy: a `raise` or `_fail(` in `_resume_observations`, `replay_observations` or `observation_correction.derive` whose source names `target subset` or `target or deltas` and neither `--target-subset` nor `correct-observation`, plus a call of `IterationSnapshot.derive` or `validate_observation_targets` in `_validate_observation_targets`, or of `record_iteration` in `replay_observations`, outside a `try` whose handler names a `…Violation` class, with the O(0) guide-source check (`target_subset=targets`) left out; negative control: the scratch clone `ctl`, whose B5 raise names `--target-subset` and whose `record_iteration` call sits in a `try` with `except contract.ScopeViolation` (R-S CR-02, R-N) → those two lines gone, the other four printed

Value at emission: 6 instances: `tools/round_close.py:3549`, `tools/round_close.py:8067`, `tools/observation_correction.py:286`, `tools/round_close.py:1937`, `tools/round_close.py:1943`, `tools/round_close.py:8092`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base over `tools/round_close.py` and `tools/observation_correction.py`, it prints the same six lines, exit 0 (`plan/runs/base-v165-CR-02.out`). The reading is a proxy over each raise's own source text: a composed route counts only where the raise's source names `--target-subset` or `correct-observation` (the source's negative control), and the card's tests are its behavioural half.

#### What to do

1. **The composer.** Add one function to `tools/round_close.py` that renders a refusal's `Next:` from the replay's own sets. The lawful subset of a typed row is the open prior targets plus the held target IVs, less refs outside the open set, decision-closed refs and held below-floor refs. For a typed row the route is the `observe` command (`NEXT_OBSERVE`'s resolved-toolkit spelling) with one `--target-subset <ref>` per lawful ref; for a committed row it is `correct-observation … --restore <IV ref>` per held target IV the row omitted. Each refusal ends with exactly one `Next:` through `refusal_route.next_step`/`untail`; a typed row's never ends `Next: none`. A committed row's refusal that has no correction route is one the pre-write check mirrors (`P17`), classified so in `tests/refusal_routes_round_close.py` with the check that mirrors it.
2. **The six sites.** Route each through it: the B5 refusal (the typed subset minus the refs outside the set), the below-floor refusal (the typed subset minus the held below-floor refs), and the contract's `ScopeViolation`s, which `_validate_observation_targets` and `replay_observations` now catch and re-raise as `RoundCloseError` with the contract's detail and the composed route. The O(0) guide-source check (`target_subset=targets`) keeps its refusal. The scope gate stays a stop and never becomes a `--target-subset` hint. Keep each raise's own source naming the flag or the command it routes to, so the source's reading sees it.
3. **`--restore`.** Give `correct-observation` (its parser in `tools/round_close.py`) a repeatable `--restore <IV ref>`, and extend `tools/observation_correction.py`'s `derive`, `project` and `correct` with that sibling of `--demote`: one correction block (`"restored": [...]`) that puts back the held target IVs a committed O(n) omitted, derived from the original commit and validated through `resume_machine(_prospective_correction=…)`, with rows, snapshots, costs and physical iteration identity kept. The restore-only predicate keeps its own case, and its refusal names `--restore` when the omission is a held target IV. Restoring an OP, a below-floor IV or a ref the replay does not hold is refused, with a route.
4. **The pinned tests.** Update the tests that pin the changed texts to the routed messages: `tests/test_observation_targets.py` (`test_a_departed_target_is_named_in_the_contradiction_refusal`, `test_omitted_or_incomplete_subset_refuses_before_any_write` and its other retention pins), `tests/test_round_close_2.py` (its retention pin and its below-floor pin) and the second half of `tests/test_global_gate_resumption.py`'s `test_blocked_reports_own_iv_enters_as_a_target` (the exact routed refusal). The `- Pinned text:` line below is the planner's `git grep` over the old messages.
5. **New tests**, comparing exact values with `assertEqual` on the exit, the whole stderr line and unchanged ledger and snapshot bytes:
   - B5: a typed row naming a target that left is refused naming the exact admitted list, and that route is admitted;
   - a typed row omitting a held target IV, and one naming a held below-floor IV, are each refused naming the exact list, and each named route is admitted;
   - in `tests/test_observation_correction.py`, a ledger committed in 16.12.68's shape (an O(1) omitting an at-floor IV of a GLOBAL_GATE-blocked report, written as that toolkit admitted it) is refused at `resume` naming `correct-observation … --restore <IV ref>`; that command exits 0 and appends one block, the original rows and snapshots stay byte-identical, `resume` then reads `verify dirty` with the IV in `open_target_ivs` and the spent rounds unchanged, and a second correction is refused.

Reuse: `grep -n "^NEXT_OBSERVE" tools/round_close.py` → hit, line 204; `grep -n "def derive" tools/observation_correction.py` → hit, line 248; `grep -n "demote" tools/observation_correction.py` → hits, the `--demote` sibling's derivation and projection.

#### Scope
- Files: `tools/round_close.py`, `tools/observation_correction.py`, `tests/test_observation_targets.py`, `tests/test_round_close_2.py`, `tests/test_observation_correction.py`, `tests/test_global_gate_resumption.py`, `tests/refusal_routes_round_close.py`
- New files: none
- Dependencies: none
- Pinned text: `target or deltas contradict the recorded set`, `cannot name an IV`, `held below the package severity floor`, `target subset must be a subset of O(n)`, `ledger target subset must retain every still-open`, `only a completely omitted target subset can be restored`
- Whole-tree readers this change reaches, run by name at integration: `tests.test_observation_targets`, `tests.test_observation_correction`, `tests.test_round_close_2`, `tests.test_global_gate_resumption`, `tests.test_refusal_route_census`, `tests.test_lightweight_contract.LifecycleFixtureRoleTests`.

#### Definition of Done
- [ ] **The reading.** The class sweep `python3 -c "import ast,pathlib as P;S=('tools/round_close.py','tools/observation_correction.py');F={f.name:(p,f) for p in S for f in ast.walk(ast.parse(P.Path(p).read_text(encoding='utf-8'))) if isinstance(f,ast.FunctionDef)};R=lambda s:'--target-subset' not in s and 'correct-observation' not in s;T=lambda s:'target subset' in s or 'target or deltas' in s;G=lambda f:{id(c) for t in ast.walk(f) if isinstance(t,ast.Try) and any(h.type is not None and 'Violation' in ast.unparse(h.type) for h in t.handlers) for b in t.body for c in ast.walk(b)};K={'_validate_observation_targets':('derive','validate_observation_targets'),'replay_observations':('record_iteration',)};[print(f'{p}:{n.lineno}') for k in ('_resume_observations','replay_observations','derive') for p,f in [F[k]] for n in ast.walk(f) if (isinstance(n,ast.Raise) or (isinstance(n,ast.Call) and getattr(n.func,'id','')=='_fail')) and T(s:=ast.unparse(n)) and R(s)];[print(f'{p}:{c.lineno}') for k,a in K.items() for p,f in [F[k]] for g in [G(f)] for c in ast.walk(f) if isinstance(c,ast.Call) and getattr(c.func,'attr','') in a and 'target_subset=targets' not in ast.unparse(c) and id(c) not in g]"`, the source command, prints nothing at the round's result commit, exit 0 (target 0), where the planning base prints its six lines.
- [ ] **Routes.** Each of the six refusals ends with exactly one `Next:`: for a typed row, the exact `--target-subset` list the replay admits, never `Next: none`; for a committed row omitting a held target IV, `correct-observation … --restore <IV ref>`. Running each named route is admitted in the card's tests. A committed-row refusal with no correction is classified `mirrored` in the census table, naming its pre-write check.
- [ ] **`--restore`.** The committed 16.12.68 shape is corrected by `correct-observation --restore`, after which `resume` reads `verify dirty` with the IV held as target work, the original rows and snapshots byte-identical and the spent rounds unchanged; restoring an OP or a below-floor IV is refused.
- [ ] **Unchanged conditions.** Every condition stays: the scope gate still stops on an entering ref outside the lineage, and the restore-only predicate keeps its completely-omitted case.
- [ ] **Pinned tests.** Every test file the `- Pinned text:` messages are found in at the planning base is in `- Files:`, and each pin asserts the routed text.
- [ ] **No target-relative recipe.** v164 `CR-01`'s reading (IMPL-12) still prints only its two declared exceptions.
- [ ] **Census.** `tests.test_refusal_route_census` passes, and `tests/refusal_routes_round_close.py` declares the file complete.
- [ ] **Both layouts.** The card's tests pass under the default and under `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new`, and every lifecycle path a test compares goes through `identity()`.
- [ ] **Readers pass.** The readers named in Scope pass at the round's result commit.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A typed row holding all four kinds at once (a departed target, a held target IV omitted, a held below-floor IV named, a decision-closed ref named) is refused with one route whose list is exactly the open prior targets plus the held target IVs.
- An entering ref of no lineage still fires the scope gate; its stop carries no `--target-subset` hint.
- A committed row that replay promotion (G-250) admits replays unchanged.
- A ledger that already holds a correction block refuses a second one, `--restore` included.

#### Test scenarios
- **Unit:** the composer over a typed subset with one departed OP and one omitted held IV returns the `observe` route listing the remaining prior targets and the IV, and not the departed OP.
- **Integration:** the B5 shape, the omitted held IV and the committed 16.12.68 shape each refuse naming their route, and each named route exits 0 and replays to `verify dirty`.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-3

### IMPL-3: the consumer's shape runs to `terminal` — two `CHAIN_MATRIX` cells, legacy and new, drive a `GLOBAL_GATE`-blocked verification whose IV is below the floor through a no-kept act, an O(1) without that IV, `resume`, a repair round and the closing outcome to `cycle_complete` and `terminal`, with the O(1) naming the IV as negative control

**Source:** `docs/audits/pragmatic-review-report-v165.md#CR-01`, `docs/audits/pragmatic-review-report-v165.md#CR-02`
**Severity/Priority:** ❌ crit.
**Workstream:** A — the consumer block
**Wave:** 1
**Reasoning tier:** high
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6778 tests in 685.4s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f3ab71b6be0a2a21931199c5c181592b5753ff24` on this host by the 16.12.68 release gate; `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_consumer_chain_e2e 208.7 s, tests.test_attempt_identity_chain_e2e 212.0 s, tests.test_artifact_layout 11.3 s, tests.test_global_gate_floor_chain_e2e unmeasured, tests.test_global_gate_floor_chain_e2e_2 unmeasured

#### Context

`G-435-Q1` (D1-A), `G-444-D6` and `toolkit-repair` step 6 require the fix to carry a cell that drives the consumer's real shape to `cycle_complete` and `terminal` in both layouts, with the refused variant as the negative control and no `NO_CHAIN_SHAPE` exemption. The consumer's shape is the szallas cycle: a round-1 verification stopped at `GLOBAL_GATE` over dirty cards, carrying one IV below the package floor; a committed no-kept act; an O(1) that omits the IV; `resume`; a repair round; completion. Its refused variant is the O(1) that names the below-floor IV (the G-250 promotion v117 `CR-01` refuses). B5 (`CR-02`) is met at the chain's next observation, when a verified card's OP has left the open set.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v165.md#CR-01` — Read how: `python3 -c "import ast,pathlib as P;p='references/review-cycle-phase-contract.py';t=ast.parse(P.Path(p).read_text(encoding='utf-8'));[print(f'{p}:{c.lineno}') for f in ast.walk(t) if isinstance(f,ast.FunctionDef) and f.name not in ('_accept_verification','recover_pre_admission_block') and '_below_floor_iv_refs(' not in ast.unparse(f) for c in ast.walk(f) if isinstance(c,ast.Call) and getattr(c.func,'attr','')=='_replace_pointers' for k in c.keywords if k.arg=='verification_chain_head' and not (isinstance(k.value,ast.Constant) and k.value.value is None)]"` — from the toolkit root. proxy: a non-`None` `verification_chain_head` handed to `_replace_pointers` inside a function whose source never calls `_below_floor_iv_refs(`, with `_accept_verification` (the split itself) and `recover_pre_admission_block` (its report carries no `IV-nn` by impl-verify's PRE-ADMISSION BLOCKED FORM) left out by name; negative control: the scratch clone `ctl`, whose `resume_global_gate` calls `resumed._below_floor_iv_refs(blocked, …)` ahead of the recovery set (R-S CR-01, R-N) → nothing printed

Value at emission: 1 instance: `references/review-cycle-phase-contract.py:6531`; target: 0

`docs/audits/pragmatic-review-report-v165.md#CR-02` — Read how: `python3 -c "import ast,pathlib as P;S=('tools/round_close.py','tools/observation_correction.py');F={f.name:(p,f) for p in S for f in ast.walk(ast.parse(P.Path(p).read_text(encoding='utf-8'))) if isinstance(f,ast.FunctionDef)};R=lambda s:'--target-subset' not in s and 'correct-observation' not in s;T=lambda s:'target subset' in s or 'target or deltas' in s;G=lambda f:{id(c) for t in ast.walk(f) if isinstance(t,ast.Try) and any(h.type is not None and 'Violation' in ast.unparse(h.type) for h in t.handlers) for b in t.body for c in ast.walk(b)};K={'_validate_observation_targets':('derive','validate_observation_targets'),'replay_observations':('record_iteration',)};[print(f'{p}:{n.lineno}') for k in ('_resume_observations','replay_observations','derive') for p,f in [F[k]] for n in ast.walk(f) if (isinstance(n,ast.Raise) or (isinstance(n,ast.Call) and getattr(n.func,'id','')=='_fail')) and T(s:=ast.unparse(n)) and R(s)];[print(f'{p}:{c.lineno}') for k,a in K.items() for p,f in [F[k]] for g in [G(f)] for c in ast.walk(f) if isinstance(c,ast.Call) and getattr(c.func,'attr','') in a and 'target_subset=targets' not in ast.unparse(c) and id(c) not in g]"` — from the toolkit root. proxy: a `raise` or `_fail(` in `_resume_observations`, `replay_observations` or `observation_correction.derive` whose source names `target subset` or `target or deltas` and neither `--target-subset` nor `correct-observation`, plus a call of `IterationSnapshot.derive` or `validate_observation_targets` in `_validate_observation_targets`, or of `record_iteration` in `replay_observations`, outside a `try` whose handler names a `…Violation` class, with the O(0) guide-source check (`target_subset=targets`) left out; negative control: the scratch clone `ctl`, whose B5 raise names `--target-subset` and whose `record_iteration` call sits in a `try` with `except contract.ScopeViolation` (R-S CR-02, R-N) → those two lines gone, the other four printed

Value at emission: 6 instances: `tools/round_close.py:3549`, `tools/round_close.py:8067`, `tools/observation_correction.py:286`, `tools/round_close.py:1937`, `tools/round_close.py:1943`, `tools/round_close.py:8092`; target: 0

The four lines above are the two source cells and their values, verbatim; IMPL-1 and IMPL-2 move them, and this card's cells drive what they change. The card's own observable is lead L3, which names this card's `tests/test_consumer_chain_e2e.py` by its module and stands on its own line, so the final close runs it:

`tests/test_consumer_chain_e2e.py` — From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_consumer_chain_e2e as m;from tests.artifact_layout import identity as i;R=['docs/audits/pragmatic-review-report-v165.md#CR-01','docs/audits/pragmatic-review-report-v165.md#CR-02'];print([(r.rsplit('/',1)[1],sorted({c.layout for c in m.CHAIN_MATRIX if i(r) in c.provenance and c.steps[-1]=='terminal'})) for r in R],sorted(m.NO_CHAIN_SHAPE)==sorted(m.NO_CHAIN_SHAPE_REPORTS),len(m.NO_CHAIN_SHAPE))"`. Lead L3 prints, for each source ref, the layouts of the `CHAIN_MATRIX` cells ending at `terminal` whose provenance names it, then whether `NO_CHAIN_SHAPE` and `NO_CHAIN_SHAPE_REPORTS` name the same reports, then `NO_CHAIN_SHAPE`'s size. Exact reading of the matrix's own values; negative control: the same command over the existing pair's ref `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01` prints `['legacy', 'new']` for it.

At the planning base, L3 prints `[('pragmatic-review-report-v165.md#CR-01', []), ('pragmatic-review-report-v165.md#CR-02', [])] True 10` (`plan/runs/base-lead-matrix-w1.out`). Its target is `['legacy', 'new']` for both refs, `True` and `10`.

#### What to do

1. **The cells.** Add two cells to `CHAIN_MATRIX` in `tests/test_consumer_chain_e2e.py`, one per layout, shape `global-gate-floor`, steps ending at `terminal`, provenance both `identity("docs/audits/pragmatic-review-report-v165.md#CR-01")` and `identity("docs/audits/pragmatic-review-report-v165.md#CR-02")`. Each drives one chain through the real CLIs:
   - round 1: a verification published with its global checks incomplete over dirty cards, carrying one IV row below the package floor that names a dirty card; the chain stops `GLOBAL_GATE`;
   - a committed `global-gate-resumption-v1` act, no kept verdicts;
   - O(1): the variant naming the below-floor IV is refused, naming its route (the negative control); the consumer's row, which omits it, is admitted;
   - `resume` reads `verify dirty`; the repair attempt runs, closes, reports and verifies clean;
   - the next observation: a row naming a target that left is refused naming its list (B5), and the named route is admitted;
   - the closing outcome is measured, `resume` prints `"cycle_complete": true`, and `terminal` attests; the IV stays held below the floor throughout.
2. **The modules.** Put each layout's test in its own new module, `tests/test_global_gate_floor_chain_e2e.py` (legacy) and `tests/test_global_gate_floor_chain_e2e_2.py` (new), one test each, built on the existing chain seam (`DeliveryFlowFixture`, `run_toolkit_step`, `logged_chain_steps`) and on `tests.test_global_gate_resumption`'s act fixture. Place both in the `NOT_IN_LANE` table of `tests/artifact_layout.py` with `_OUTSIDE_THE_LANE`.
3. **No exemption.** `NO_CHAIN_SHAPE` keeps its ten keys.

Reuse: `grep -n "class ObservedGlobalGateTests" tests/test_global_gate_resumption.py` → hit, line 531, the act and observe fixture; `grep -n "test_attempt_identity_chain_e2e" tests/artifact_layout.py` → hits, lines 207 and 208, the placement precedent.

A check the writer's sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure; the chain modules' Git children may be such a check, and the final close runs them.

#### Scope
- Files: `tests/test_consumer_chain_e2e.py`, `tests/artifact_layout.py`
- New files: `tests/test_global_gate_floor_chain_e2e.py`, `tests/test_global_gate_floor_chain_e2e_2.py`
- Dependencies: none
- Class instances the cells drive, read and never changed here: `references/review-cycle-phase-contract.py`, `tools/observation_correction.py`, `tools/round_close.py`
- Whole-tree readers this change reaches, run by name at integration: `tests.test_global_gate_floor_chain_e2e` and `tests.test_global_gate_floor_chain_e2e_2`, each its one test in its own process; `tests.test_consumer_chain_e2e.ChainCensusTests` and `UnshapedConsumerReportTests`; `tests.test_artifact_layout`, with `tests.artifact_layout.unplaced_modules(Path('.'))` returning `[]`; `tests.test_lightweight_contract.LifecycleFixtureRoleTests`.

#### Definition of Done
- [ ] **The cells.** Lead L3 prints `['legacy', 'new']` for both refs, `True` and `10` at the round's result commit, where the planning base prints `[]` for both. Both new cells' steps end at `terminal`, and both pass.
- [ ] **Class sweeps.** `python3 -c "import ast,pathlib as P;p='references/review-cycle-phase-contract.py';t=ast.parse(P.Path(p).read_text(encoding='utf-8'));[print(f'{p}:{c.lineno}') for f in ast.walk(t) if isinstance(f,ast.FunctionDef) and f.name not in ('_accept_verification','recover_pre_admission_block') and '_below_floor_iv_refs(' not in ast.unparse(f) for c in ast.walk(f) if isinstance(c,ast.Call) and getattr(c.func,'attr','')=='_replace_pointers' for k in c.keywords if k.arg=='verification_chain_head' and not (isinstance(k.value,ast.Constant) and k.value.value is None)]"` and `python3 -c "import ast,pathlib as P;S=('tools/round_close.py','tools/observation_correction.py');F={f.name:(p,f) for p in S for f in ast.walk(ast.parse(P.Path(p).read_text(encoding='utf-8'))) if isinstance(f,ast.FunctionDef)};R=lambda s:'--target-subset' not in s and 'correct-observation' not in s;T=lambda s:'target subset' in s or 'target or deltas' in s;G=lambda f:{id(c) for t in ast.walk(f) if isinstance(t,ast.Try) and any(h.type is not None and 'Violation' in ast.unparse(h.type) for h in t.handlers) for b in t.body for c in ast.walk(b)};K={'_validate_observation_targets':('derive','validate_observation_targets'),'replay_observations':('record_iteration',)};[print(f'{p}:{n.lineno}') for k in ('_resume_observations','replay_observations','derive') for p,f in [F[k]] for n in ast.walk(f) if (isinstance(n,ast.Raise) or (isinstance(n,ast.Call) and getattr(n.func,'id','')=='_fail')) and T(s:=ast.unparse(n)) and R(s)];[print(f'{p}:{c.lineno}') for k,a in K.items() for p,f in [F[k]] for g in [G(f)] for c in ast.walk(f) if isinstance(c,ast.Call) and getattr(c.func,'attr','') in a and 'target_subset=targets' not in ast.unparse(c) and id(c) not in g]"`, the two source commands IMPL-1 and IMPL-2 move, each print nothing at the round's result commit (target 0).
- [ ] **Terminal.** In each layout the chain's `resume` prints `"cycle_complete": true`, and its step log maps to the cell's steps exactly (`logged_chain_steps`).
- [ ] **Negative controls.** In each layout the O(1) naming the below-floor IV is refused, naming its route, with the ledger byte-unchanged; the B5 row is refused naming its list; removing IMPL-1's classification reddens the chain at `resume` (`scope gate`).
- [ ] **No exemption.** `sorted(NO_CHAIN_SHAPE)` is byte-identical to the planning base's ten keys.
- [ ] **Readers pass.** The readers named in Scope pass at the round's result commit, each chain module run alone by its test's full name.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- The below-floor IV never enters the target subset: every observation row of the chain omits it, and `resume`'s `below_floor_ivs` names it at each step.
- The repair attempt spends round 2 of the package's bound, never round 1 again: the chain's ledger reads two spent rounds before the closing outcome.
- A cell whose last logged step is not `terminal` fails its own step assertion.

#### Test scenarios
- **Unit:** not testable by a unit test, because the card adds an end-to-end shape; its two cells and their negative controls are the check.
- **Integration:** both layouts reach `"cycle_complete": true`; reverting IMPL-1's classification ends both at `scope gate`, and reverting IMPL-2's route composer makes the negative controls' refusals lose their `--target-subset` lists.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2
- Blocks: IMPL-4, IMPL-5, IMPL-6, IMPL-7, IMPL-8, IMPL-9

### IMPL-4: both gap derivers read every writer base a collection records — `_collection_bases` feeds `_collect_between_collections` and `_outcome_collections_with_gaps`, so a range inside a `--with-run` collection is captured under the existing gap rule

**Source:** `docs/audits/pragmatic-review-report-v165.md#CR-03`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — the wave driver
**Wave:** 2
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6778 tests in 685.4s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f3ab71b6be0a2a21931199c5c181592b5753ff24` on this host by the 16.12.68 release gate; `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_wave_driver_2 203.5 s, tests.test_wave_driver_routes 20.7 s, tests.test_refusal_route_census 4.7 s

#### Context

`close-round --with-run` merges a delegated sibling into the native run's collection, which then records two writer bases. `_collection_expected_base` returns the one base every other descends from, and both gap derivers read only that one: `_collect_between_collections` (`launch-verify`) captures ranges between collections only, and `_outcome_collections_with_gaps` (`launch-outcome`, and `tools/terminal_owner.py` through it) the same. For `c30-tr-w6` no range ends at the sibling's reservation `74d4f35a`, a ledger-only commit, and the before-verifier provenance refused its row in both retained attempts (v165 R-B1b, R-B1c). Every `launch-verify` of that cycle then ran from a hand-patched toolkit clone carrying the uncommitted `…/c30-next-20261116/tr-lvfix/within-collection-gaps.patch` (SHA-256 `8940600a35963d78adafb9f2cbb883b771fce344f2cb7dbdc0abc151f83a385b`), which covers `launch-verify` only.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v165.md#CR-03` — Read how: `python3 -c "import ast,pathlib as P;p='tools/wave_driver.py';[print(f'{p}:{f.lineno}') for f in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef) and 'gap_collection(' in (s:=ast.unparse(f)) and '_collection_expected_base(' in s and '_collection_bases(' not in s]"` — from the toolkit root. proxy: a top-level function of `tools/wave_driver.py` whose source calls `gap_collection(` and `_collection_expected_base(` but not `_collection_bases(`, the every-base reader the subtraction names; negative control: the scratch clone `ctl`, in which both functions call `_collection_bases(path)` (R-S CR-03, R-N) → nothing printed

Value at emission: 2 instances: `tools/wave_driver.py:5411`, `tools/wave_driver.py:9680`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base over `tools/wave_driver.py`, it prints `tools/wave_driver.py:5411` and `tools/wave_driver.py:9680`, exit 0, the value at emission (`plan/runs/base-v165-CR-03.out`). It is a proxy over each function's source; the card's tests are its behavioural half.

#### What to do

1. Give `tools/wave_driver.py` one reader, `_collection_bases(path)`, returning every `expected_base` a collection's terminal records hold, else its receipts. The patch above is a starting point, not a specification.
2. Make `_collect_between_collections` and `_outcome_collections_with_gaps` both read it: order one collection's bases by ancestry, and let each range between consecutive bases join the ordered set and be captured under the existing gap rule — v157's one rule, `_gap_commits_admitted` and the landed filter. A lifecycle-only range is captured as an orchestrator gap collection; a range changing product paths is judged by the same admission as a range between collections. `_collection_expected_base` stays the collection's starting base.
3. Cover it in `tests/test_wave_driver_2.py`, comparing exact values with `assertEqual`:
   - a collection with two writer bases whose range changes only the cycle ledger: `launch-verify`'s merge captures it as an orchestrator gap and the before-verifier provenance admits the ledger row;
   - the same range changing a product path with no admission is refused, naming the adoption route;
   - `_outcome_collections_with_gaps` captures the same range;
   - a single-base collection is unchanged.

Reuse: `grep -n "def _collection_expected_base" tools/wave_driver.py` → hit, line 5327; `grep -n "def gap_collection" tools/round_evidence.py` → hit, line 6290, the capture both derivers call.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver_2.py`
- New files: none
- Dependencies: none
- Whole-tree readers this change reaches, run by name at integration: `tests.test_wave_driver_2`, `tests.test_wave_driver_routes`, `tests.test_integration_gap_e2e`, `tests.test_global_gate_resumption`, `tests.test_refusal_route_census`.

#### Definition of Done
- [ ] **The reading.** The class sweep `python3 -c "import ast,pathlib as P;p='tools/wave_driver.py';[print(f'{p}:{f.lineno}') for f in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef) and 'gap_collection(' in (s:=ast.unparse(f)) and '_collection_expected_base(' in s and '_collection_bases(' not in s]"`, the source command, prints nothing at the round's result commit, exit 0 (target 0), where the planning base prints its two lines.
- [ ] **Within a collection.** A two-base collection's ledger-only range is captured by `launch-verify` and by `launch-outcome`, and the before-verifier provenance admits the row it writes; a product range with no admission is refused naming the adoption route. Removing `_collection_bases` from either deriver reddens its test.
- [ ] **Unchanged rules.** Between-collection captures keep v157's gap rule, the overlap rule and the landed filter; a single-base collection captures what it captured at the planning base.
- [ ] **No target-relative recipe.** v164 `CR-01`'s reading (IMPL-12) still prints only its two declared exceptions.
- [ ] **Both layouts.** The card's tests pass under the default and under `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new`, and every lifecycle path a test compares goes through `identity()`.
- [ ] **Readers pass.** The readers named in Scope pass at the round's result commit.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- Two bases that are not ancestors of each other are refused as before ("multiple writer bases"), never silently ordered.
- A range between bases that is already inside an earlier collection's reach is not captured twice: the ordered set holds each commit once.
- A collection whose records carry no base keeps its current reading.

#### Test scenarios
- **Unit:** `_collection_bases` over a collection with terminal records at bases A and B returns both, and over receipts only returns the receipts' bases.
- **Integration:** a two-run wave closed with `--with-run` whose sibling reservation commit sits between the two bases passes `launch-verify`'s before-verifier provenance, where the planning base refuses it.

#### Dependencies
- Blocked by: IMPL-3
- Blocks: IMPL-10

### IMPL-5: the attempt context reaches only the steps that take it — the `start-impl/SKILL.md` sentence names no close, and an effect-branch attempt's own committed report is admitted at its `launch-verify`, as a same-guide repair's is

**Source:** `docs/audits/pragmatic-review-report-v165.md#CR-04`
**Severity/Priority:** ⚠️ med.
**Workstream:** C — the effect-branch attempt
**Wave:** 2
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6778 tests in 685.4s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f3ab71b6be0a2a21931199c5c181592b5753ff24` on this host by the 16.12.68 release gate; `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_round_close_effect_branch 107.5 s, tests.test_round_close_2 201.5 s, tests.test_round_evidence 127.7 s, tests.test_skill_behaviour 10.1 s, tests.test_lightweight_contract 13.7 s

#### Context

`start-impl/SKILL.md:106` (that guide's IMPL-18, from OP-05) says to pass the `repair-preflight` JSON as `--attempt-context` to "every wave, close and `launch-verify` of the attempt". Two of those steps cannot take it:
- **close.** Neither `close` nor `close-round` parses the flag (`close-round … --attempt-context` exits 2, "unrecognized arguments"); the close reads the attempt from the launch input `prepare` wrote.
- **`launch-verify` of an effect replan guide.** Its `collect` re-derives the attempt through `repair_dispatch_context`, which refuses once the attempt's own report is committed, and `launch-verify` runs only after that commit: "the replanned guide's first attempt … is committed" (`_guide_segments`, `tools/round_close.py:7063`) on a first pass, and "effect chain omits an unsuperseded implementation report" (`_refuse_effect_report_forks`, `:7187`) on a repair round. A same-guide repair's context at its report commit is admitted (v165 R-B4e, `91a29825`).

Each was answered by dropping the flag, the second guess `toolkit-repair`'s consumer side forbids. v22 `CR-07` keeps the binding at `launch-verify`.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v165.md#CR-04` — Read how: `python3 -c "import sys,argparse,tempfile,traceback,pathlib as P;sys.path.insert(0,'.');from tools import wave_driver as W,round_evidence as E;from tests.test_round_close_effect_branch import EffectBranchFixture as X;A=[a for a in W._parser()._actions if isinstance(a,argparse._SubParsersAction)][0];N=[n for n in ('close','close-round') if '--attempt-context' not in A.choices[n]._option_string_actions];[print(f'start-impl/SKILL.md:{i}') for i,l in enumerate(P.Path('start-impl/SKILL.md').read_text(encoding='utf-8').splitlines(),1) if N and '--attempt-context' in l and 'close' in l];f=X(P.Path(tempfile.mkdtemp()));f.add_effect_guide();s,o,e=f.preflight();c=f.root/'.git/ac.json';c.write_text(o);f.add_effect_attempt();k=['IMPL-8'];m='/tools/';q=':';exec('try:\n E.repair_dispatch_context(f.root,f.effect_guide,f.verification,None,k,c,recheck_readers=False)\nexcept E.RoundEvidenceError as r:\n t=[x for x in traceback.extract_tb((r.__cause__ or r.__context__ or r).__traceback__) if m in x.filename][-1]\n print(P.Path(t.filename).relative_to(P.Path.cwd()).as_posix()+q+str(t.lineno))')"` — from the toolkit root. proxy: a line of `start-impl/SKILL.md` naming `--attempt-context` and `close` while neither `close` nor `close-round` parses the flag, plus the innermost `tools/` frame of the refusal `repair_dispatch_context` raises for `EffectBranchFixture`'s EFF first-pass context once that attempt is committed; negative control: the same command without `f.add_effect_attempt();`, the context before its attempt is committed (R-N4b) → only `start-impl/SKILL.md:106`, and the scratch clone `ctl`, whose sentence names no close step (R-S CR-04) → only `tools/round_close.py:7063`

Value at emission: 2 instances: `start-impl/SKILL.md:106`, `tools/round_close.py:7063`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, it prints `start-impl/SKILL.md:106` and `tools/round_close.py:7063`, exit 0, the value at emission (`plan/runs/base-v165-CR-04.out`). Its fixture holds no effect repair round, so the `:7187` branch is the card's tests' half.

#### What to do

1. **The sentence.** Edit the `start-impl/SKILL.md` sentence so it hands the context to every wave and to `launch-verify` and names no close step, with no line holding `--attempt-context` naming `close`. Keep the file byte-neutral: `wc -c start-impl/SKILL.md` stays 47614 (the file is on the delivery mandatory path).
2. **The effect branches.** Let the replay read the attempt context's own committed implementation report as the pending attempt on both effect-branch paths, as the same-guide branch reads its own: the report whose Source pair names this guide and the context's feedback, whose attempted cards equal the context's, and which no same-attempt successor supersedes. Change `_guide_segments`' admission-only branch and `_refuse_effect_report_forks` in `tools/round_close.py`, threading what they need from `repair_dispatch_context` in `tools/round_evidence.py`; every other committed report of the branch is refused as before, and a plain `resume` from the predecessor head (no context) still refuses the committed first attempt.
3. `close-round` keeps parsing no `--attempt-context`, and its handover keeps naming the context for `launch-verify`, which now admits it.
4. Cover it in `tests/test_round_close_effect_branch.py`, comparing exact values with `assertEqual`: the first pass's context admitted before and after its report commit; the repair round's context admitted after its report commit; a context naming another attempt (other cards, or another report) refused; the no-context `resume` refusal unchanged. Update `tests/test_round_close_2.py`'s pin of the first-attempt refusal only if its text changes.

Reuse: `grep -n "def _guide_segments" tools/round_close.py` → hit, line 7017; `grep -n "def _refuse_effect_report_forks" tools/round_close.py` → hit, line 7115; `grep -n "def repair_dispatch_context" tools/round_evidence.py` → hit, line 3519; `grep -n "class EffectBranchFixture" tests/test_round_close_effect_branch.py` → hit, the fixture the source reading drives.

#### Scope
- Files: `start-impl/SKILL.md`, `tools/round_close.py`, `tools/round_evidence.py`, `tests/test_round_close_effect_branch.py`, `tests/test_round_close_2.py`, `tests/test_round_evidence.py`
- New files: none
- Dependencies: none
- Pinned text: `effect chain omits an unsuperseded implementation report`, `is committed; resume from its verification`
- Whole-tree readers this change reaches, run by name at integration: `tests.test_round_close_effect_branch`, `tests.test_round_close_2`, `tests.test_round_evidence`, `tests.test_refusal_route_census`, `tests.test_attempt_identity_census`; the corpus sweeps over `start-impl/SKILL.md`, `tests.test_lightweight_contract` whole and `tests.test_runtime_execution_contract` whole; `tests.test_skill_behaviour`.

#### Definition of Done
- [ ] **The reading.** The class sweep `python3 -c "import sys,argparse,tempfile,traceback,pathlib as P;sys.path.insert(0,'.');from tools import wave_driver as W,round_evidence as E;from tests.test_round_close_effect_branch import EffectBranchFixture as X;A=[a for a in W._parser()._actions if isinstance(a,argparse._SubParsersAction)][0];N=[n for n in ('close','close-round') if '--attempt-context' not in A.choices[n]._option_string_actions];[print(f'start-impl/SKILL.md:{i}') for i,l in enumerate(P.Path('start-impl/SKILL.md').read_text(encoding='utf-8').splitlines(),1) if N and '--attempt-context' in l and 'close' in l];f=X(P.Path(tempfile.mkdtemp()));f.add_effect_guide();s,o,e=f.preflight();c=f.root/'.git/ac.json';c.write_text(o);f.add_effect_attempt();k=['IMPL-8'];m='/tools/';q=':';exec('try:\n E.repair_dispatch_context(f.root,f.effect_guide,f.verification,None,k,c,recheck_readers=False)\nexcept E.RoundEvidenceError as r:\n t=[x for x in traceback.extract_tb((r.__cause__ or r.__context__ or r).__traceback__) if m in x.filename][-1]\n print(P.Path(t.filename).relative_to(P.Path.cwd()).as_posix()+q+str(t.lineno))')"`, the source command, prints nothing at the round's result commit, exit 0 (target 0), where the planning base prints `start-impl/SKILL.md:106` and `tools/round_close.py:7063`.
- [ ] **The repair round.** An effect replan's repair-round context is admitted at `launch-verify` after its report commit; at the planning base it is refused "effect chain omits an unsuperseded implementation report".
- [ ] **Still refused.** A context naming another attempt, and a no-context `resume` over the committed first attempt, are refused as at the planning base.
- [ ] **Byte-neutral.** `wc -c start-impl/SKILL.md` prints 47614, and the `CLAUDE.md` one-liner for `start-impl/SKILL.md` still prints `(26016, 'delivery')`.
- [ ] **One owner.** `tests.test_attempt_identity_census` passes with `NOT_ROUTED` empty: a site the change adds that derives or compares the attempt's identity calls `tools/attempt_identity.py`.
- [ ] **No target-relative recipe.** v164 `CR-01`'s reading (IMPL-12) still prints only its two declared exceptions.
- [ ] **Both layouts.** The card's tests pass under the default and under `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new`, and every lifecycle path a test compares goes through `identity()`.
- [ ] **Readers pass.** The readers and corpus sweeps named in Scope pass at the round's result commit.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- An effect replan with two committed reports for one attempt, one superseding the other, admits only the unsuperseded one.
- A context whose attempted cards differ from the committed report's by one card is refused, naming both sets.
- The same-guide repair branch reads exactly as at the planning base.

#### Test scenarios
- **Unit:** `repair_dispatch_context` over `EffectBranchFixture`'s first-pass context after `add_effect_attempt()` returns, where the planning base raises at `tools/round_close.py:7063`.
- **Integration:** an effect replan's repair round, prepared from its `repair-preflight` context, is admitted at `launch-verify` after its report commit.

#### Dependencies
- Blocked by: IMPL-3
- Blocks: IMPL-11

### IMPL-6: the delegated close reads the corpus row behind an environment-only prefix — `_corpus_sweep_run` drops a leading `env`/`NAME=VALUE` prefix before its check and refuses any `LIFECYCLE_GATE_*` name in it

**Source:** `docs/audits/pragmatic-review-report-v165.md#CR-05`
**Severity/Priority:** ⚠️ med.
**Workstream:** D — the delegated close
**Wave:** 2
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6778 tests in 685.4s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f3ab71b6be0a2a21931199c5c181592b5753ff24` on this host by the 16.12.68 release gate; `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_workflow_codex 95.6 s, tests.test_workflow_codex_reports 6.3 s

#### Context

`_corpus_sweep_run` admits only `python3` or the recorded interpreter, then `-m unittest`, then module names. Four integrators (`c30-fl-r2-w1`, `c30-cce-iv-w1`, `c30-ldr-w2`, `c30-tr-eff-w1`) ran the row behind an environment-only prefix (`PATH=…`, `env TMPDIR=…`, `/usr/bin/env -u … TMPDIR=…`), recorded it exactly as their brief asks, and the close refused `DELEGATED_REMEASUREMENT_REQUIRED`; each cost an orchestrator re-measurement and a second `close-round --final`. A narrowing row stays refused: a class-qualified module and any `LIFECYCLE_GATE_*` assignment (v115 `CR-01` kept the rest; `## Priced and kept`).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v165.md#CR-05` — Read how: `python3 -c "import sys;sys.path.insert(0,'.');from tools import workflow_codex as w;[print(w._corpus_sweep_run(c,'python3'),c) for c in ('env TMPDIR=/private/tmp python3 -m unittest tests.test_lightweight_contract','PATH=/opt/runtime/bin:/usr/bin python3 -m unittest tests.test_lightweight_contract','/usr/bin/env -u TMUX TMPDIR=/private/tmp python3 -m unittest tests.test_lightweight_contract','env LIFECYCLE_GATE_SCOPE=staged-artifact python3 -m unittest tests.test_lightweight_contract','python3 -m unittest tests.test_lightweight_contract.AllowlistContractTests')]"` — from the toolkit root; exact: `_corpus_sweep_run`'s own boolean for each form. Three are environment-only prefixes of the kind four integrators recorded, and two are narrowing controls, a `LIFECYCLE_GATE_SCOPE` assignment and a class-qualified module (R-S CR-05)

Value at emission: `False` for all five forms; target: `True` for the three environment-only forms and `False` for the two narrowing forms

The two lines above are the source cell and its value, verbatim. The command reads `tools/workflow_codex.py`'s `_corpus_sweep_run` for five recorded forms. Re-run at the planning base, it prints `False` for all five, exit 0, the value at emission (`plan/runs/base-v165-CR-05.out`). It is an exact reading of the predicate's own return values.

#### What to do

1. Make `_corpus_sweep_run` in `tools/workflow_codex.py` drop a leading environment-only prefix before its existing check: `env` or `/usr/bin/env` followed only by `-u NAME` and `NAME=VALUE` words, or bare `NAME=VALUE` words. It returns `False` when any name set or unset there starts with `LIFECYCLE_GATE_`, and for any other `env` option. What follows the prefix keeps today's check: the interpreter, `-m unittest`, the whole corpus module, no option.
2. Cover it in `tests/test_workflow_codex.py` with `assertEqual` on the boolean for each of the reading's five forms, for `env -i …` and for a prefix before the recorded interpreter's form; and one close over a recorded prefixed row admitted where the planning base refuses `DELEGATED_REMEASUREMENT_REQUIRED`.
3. The integrator brief's owed row stays `python3 -m unittest tests.test_lightweight_contract`.

Reuse: `grep -n "def _corpus_sweep_run" tools/workflow_codex.py` → hit, line 806; `grep -n "^CORPUS_CHECK" tools/workflow_codex.py` → hit, line 48.

#### Scope
- Files: `tools/workflow_codex.py`, `tests/test_workflow_codex.py`
- New files: none
- Dependencies: none
- Whole-tree readers this change reaches, run by name at integration: `tests.test_workflow_codex`, `tests.test_workflow_codex_reports`, `tests.test_integrator_brief_rows`, `tests.test_gate_scope`.

#### Definition of Done
- [ ] **The reading.** The source command prints `True` for the three environment-only forms and `False` for the two narrowing forms, in the reading's order, at the round's result commit, where the planning base prints `False` for all five.
- [ ] **The close.** A delegated close over a recorded `env TMPDIR=… python3 -m unittest tests.test_lightweight_contract` row admits it; the class-qualified and `LIFECYCLE_GATE_SCOPE` rows are refused `DELEGATED_REMEASUREMENT_REQUIRED` as before.
- [ ] **No target-relative recipe.** v164 `CR-01`'s reading (IMPL-12) still prints only its two declared exceptions.
- [ ] **Readers pass.** The readers named in Scope pass at the round's result commit.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A prefix that assigns `LIFECYCLE_GATE_STAGED_PATHS`, or unsets `LIFECYCLE_GATE_SCOPE` with `-u`, reads `False`.
- `env --` before the interpreter, and an assignment after the interpreter, read `False`.
- A row whose note follows the backticked command keeps today's reading of the note.

#### Test scenarios
- **Unit:** `_corpus_sweep_run('env TMPDIR=/private/tmp python3 -m unittest tests.test_lightweight_contract', 'python3')` is `True`; with `LIFECYCLE_GATE_SCOPE=staged-artifact` in the prefix it is `False`.
- **Integration:** the delegated close over a prefixed recorded row passes where the planning base refuses it.

#### Dependencies
- Blocked by: IMPL-3
- Blocks: IMPL-10

### IMPL-7: report-kit's signer brief lists exactly the cards of the basis it binds — the `launched_ids` narrowing goes, so a `--with-run` sibling's cards are listed

**Source:** `docs/audits/pragmatic-review-report-v165.md#CR-06`
**Severity/Priority:** ⚠️ med.
**Workstream:** E — the report kit
**Wave:** 2
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6778 tests in 685.4s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f3ab71b6be0a2a21931199c5c181592b5753ff24` on this host by the 16.12.68 release gate; `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_report_kit 1.1 s

#### Context

`tools/report_kit.py` `generate` narrows the signer brief's Card IDs to the union of the run directories' `launch-input.json` cards, while the route basis it binds reads the collections' receipts. A wave closed with `close-round --with-run` merges the sibling's receipts into the native run's collection, so for round 1 of the toolkit-repair cycle the brief listed 16 cards and omitted `IMPL-12`, `IMPL-13`, `IMPL-18` and `IMPL-20`, while the basis predicted all 20 (v165 R-B2). v97 `CR-03`'s purpose stays: a repair's collections carry receipts for its attempted cards only, so a brief read from them still lists only those cards.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v165.md#CR-06` — Read how: `python3 -c "import ast,pathlib as P;p='tools/report_kit.py';[print(f'{p}:{n.lineno}') for n in ast.walk(ast.parse(P.Path(p).read_text(encoding='utf-8'))) if isinstance(n,ast.Assign) and any(getattr(t,'id','')=='card_ids' for t in n.targets) and 'launched_ids' in ast.unparse(n.value)]"` — from the toolkit root. proxy: an assignment to `card_ids` in `tools/report_kit.py` whose value's source names `launched_ids`; negative control: the scratch clone `ctl`, whose assignment reads `card_ids = [c for c in card_ids if c in predicted]` (R-S CR-06, R-N) → nothing printed

Value at emission: 1 instance: `tools/report_kit.py:429`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, it prints `tools/report_kit.py:429`, exit 0, the value at emission (`plan/runs/base-v165-CR-06.out`). It is a proxy over the assignment's source; the card's tests are its behavioural half.

#### What to do

1. Make `generate` in `tools/report_kit.py` list in the signer brief's Card IDs exactly the cards of the basis it binds (`basis["outcomes"]`), and delete the `launched_ids` narrowing. An attempt context still narrows afterwards.
2. Cover it in `tests/test_report_kit.py` with `assertEqual` on the brief's Card IDs: a `--with-run` round whose sibling's receipts carry cards the native launch input lacks lists them, equal to the basis; a repair round's brief lists only its attempted cards (v97 `CR-03`).

Reuse: `grep -n "launched_ids" tools/report_kit.py` → hits, the narrowing to delete; `grep -n "## Card IDs" tests/test_report_kit.py` → hits, the brief section the tests read.

#### Scope
- Files: `tools/report_kit.py`, `tests/test_report_kit.py`
- New files: none
- Dependencies: none
- Whole-tree readers this change reaches, run by name at integration: `tests.test_report_kit`, `tests.test_refusal_route_census`, `tests.test_attempt_identity_census`.

#### Definition of Done
- [ ] **The reading.** The class sweep `python3 -c "import ast,pathlib as P;p='tools/report_kit.py';[print(f'{p}:{n.lineno}') for n in ast.walk(ast.parse(P.Path(p).read_text(encoding='utf-8'))) if isinstance(n,ast.Assign) and any(getattr(t,'id','')=='card_ids' for t in n.targets) and 'launched_ids' in ast.unparse(n.value)]"`, the source command, prints nothing at the round's result commit, exit 0 (target 0), where the planning base prints `tools/report_kit.py:429`.
- [ ] **The brief.** For a `--with-run` round, the signer brief's Card IDs equal the bound basis's cards; for a repair round, its attempted cards only.
- [ ] **One owner.** `tests.test_attempt_identity_census` passes with `NOT_ROUTED` empty.
- [ ] **No target-relative recipe.** v164 `CR-01`'s reading (IMPL-12) still prints only its two declared exceptions.
- [ ] **Readers pass.** The readers named in Scope pass at the round's result commit.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A run directory without a launch input no longer changes the brief: the basis alone decides it.
- An attempt context naming fewer cards than the basis narrows the brief to them, as at the planning base.

#### Test scenarios
- **Unit:** `generate` over two collections whose receipts hold `IMPL-1`..`IMPL-4`, with a native launch input naming `IMPL-1` and `IMPL-2`, lists `IMPL-1`..`IMPL-4`.
- **Integration:** the round-1 shape of v165 R-B2 (a with-run sibling's cards) lists every card the basis predicts.

#### Dependencies
- Blocked by: IMPL-3
- Blocks: IMPL-10

### IMPL-8: a writer's test scope reaches every test its own change can redden — `impl-guide/SKILL.md` lists the tests that pin a changed refusal text, the generated `Test scope` names each owned test module in both layouts, and a guide-plan reader refuses a refusal-text card that omits a pinning test

**Source:** `docs/audits/pragmatic-review-report-v164.md#CR-05`
**Severity/Priority:** ⚠️ med.
**Workstream:** B — the wave driver
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6778 tests in 685.4s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f3ab71b6be0a2a21931199c5c181592b5753ff24` on this host by the 16.12.68 release gate; `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_runtime_execution_contract 7.6 s, tests.test_wave_driver 127.1 s, tests.test_skill_behaviour 10.1 s, tests.test_lightweight_contract 13.7 s, tests.test_version_consistency 0.4 s

#### Context

Two delivery defects of the toolkit-repair cycle (v164 `CR-05`):
- A card that changes a refusal's text scopes no test that pins that text. Wave 5's refusal-text sweep left about 166 foreign tests and 13 wrapper or tail defects for the integration repair `ed375a6d`, and `impl-guide/SKILL.md` carries no Scope rule naming them.
- A writer's `Test scope` (`references/execution-cost-controls.md` `## Writer test scope`) names its cards' modules only, never the layout-differential lane, so a writer cannot see a `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new` failure; `ada21ef9` fixed one such miss. v165's B6 (`d39d7881`) is the same miss.

`impl-guide/SKILL.md` is 3 B under its 48,000 B target, the target cannot be re-derived under the 50,000 B cap, and the file is on the delivery mandatory path, so the rule enters byte-neutrally (`G-428-Q13`).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v164.md#CR-05` — Read how: `python3 -c "from pathlib import Path as P;[print(p) for p,w in (('impl-guide/SKILL.md','that pin'),('references/execution-cost-controls.md','PLUMBRULE_TEST_ARTIFACT_LAYOUT')) if w not in P(p).read_text(encoding='utf-8')]"` — from the toolkit root; proxy: the phrase `that pin` in the guide skill's text and the variable name in the cost-controls reference, a presence reading of the rule each fix adds; negative control: the scratch copy `d12` whose two files carry the phrase and the variable (R6) → nothing printed

Value at emission: 2 instances: `impl-guide/SKILL.md`, `references/execution-cost-controls.md`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base, it prints `impl-guide/SKILL.md` and `references/execution-cost-controls.md`, exit 0, the value at emission (`plan/runs/base-v164-CR-05.out`). It is a presence proxy for the two rules; the reader and the Test scope tests are the card's behavioural half.

#### What to do

1. **The rule.** Add one sentence to `impl-guide/SKILL.md`'s Step 4 Scope derivation: a card changing a refusal's text names each old message on a `- Pinned text:` line of its Scope section and lists in `- Files:` every test that pins that text, found by `git grep -l -F` on the message at the guide's base. Reword within the same file so `wc -c impl-guide/SKILL.md` stays 47997; move nothing out of it (`G-428-Q13`). If no byte-neutral wording exists, stop `blocked`, naming the bytes short (`## Open at planning`).
2. **The writer test scope.** Extend `references/execution-cost-controls.md` `## Writer test scope` with the rule that the generated `Test scope` names each owned test module once per layout, the default and `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new`. Make `writer_test_scope` in `tools/wave_driver.py`, and the brief's `## Test scope` paragraph, carry that per-layout list for each owned `tests/*.py` module; the Codex brief reads the same scope.
3. **The reader.** Add to `tests/test_runtime_execution_contract.py` a guide-plan reader, declared through `gate_scope` like the other newest-guide readers, that refuses a card whose `- Pinned text:` message is found by `git grep -l -F` under `tests/` at the guide's base (the parent of the commit that first added the guide, or `HEAD` for a staged guide) in a file the card's `- Files:` does not list. Run it against this guide, the round's own, and record the result: IMPL-2, IMPL-5 and IMPL-9 carry the line, so it reads no defect.
4. Update the tests that pin the Test scope JSON in `tests/test_wave_driver.py` (`writer_dispatch.test_scope`).

Reuse: `grep -n "def writer_test_scope" tools/wave_driver.py` → hit, the generator; `grep -n "def guide_wave_dependency_reading" tests/test_runtime_execution_contract.py` → hit, line 1901, a newest-guide reader to model; `grep -n "^## Writer test scope" references/execution-cost-controls.md` → hit, line 199.

#### Scope
- Files: `impl-guide/SKILL.md`, `references/execution-cost-controls.md`, `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none
- Whole-tree readers this change reaches, run by name at integration: `tests.test_runtime_execution_contract` whole, `tests.test_gate_reader_scope_contract`, `tests.test_wave_driver`, `tests.test_skill_behaviour`, `tests.test_version_consistency`, and the corpus sweeps over `impl-guide/SKILL.md` and the reference, `tests.test_lightweight_contract` whole.

#### Definition of Done
- [ ] **The reading.** The class sweep `python3 -c "from pathlib import Path as P;[print(p) for p,w in (('impl-guide/SKILL.md','that pin'),('references/execution-cost-controls.md','PLUMBRULE_TEST_ARTIFACT_LAYOUT')) if w not in P(p).read_text(encoding='utf-8')]"`, the source command, prints nothing at the round's result commit, exit 0 (target 0), where the planning base prints its two paths.
- [ ] **Byte-neutral.** `wc -c impl-guide/SKILL.md` prints 47997, the `CLAUDE.md` one-liner for it still prints `(46936, 'delivery')`, and `python3 tools/skill_payload_budget.py` exits 0.
- [ ] **The reader.** It refuses a synthetic card whose pinned message a `tests/` file holds while its `- Files:` omits that file, admits the same card with the file listed, and reads this guide with no defect.
- [ ] **The Test scope.** A generated writer brief's `Test scope` names each owned `tests/*.py` module once per layout; a brief whose agent owns no test module names none.
- [ ] **Pinned tests.** The Test scope pins in `tests/test_wave_driver.py` assert the new scope.
- [ ] **No target-relative recipe.** v164 `CR-01`'s reading (IMPL-12) still prints only its two declared exceptions.
- [ ] **Readers pass.** The readers and corpus sweeps named in Scope pass at the round's result commit.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A card with no `- Pinned text:` line is not read by the reader: the rule binds a card that declares a changed text.
- A pinned message found only in non-test files reads no defect.
- A guide older than the reader's boundary is skipped by name, as the other newest-guide readers skip.

#### Test scenarios
- **Unit:** the reader over a synthetic guide whose one card pins the message `old message` on its `- Pinned text:` line, with a temporary `tests/test_x.py` holding `old message` and the card's `- Files:` omitting it, returns one defect naming the card and the file.
- **Integration:** `prepare` for an agent owning `tests/test_x.py` writes a brief whose `Test scope` lists `tests/test_x.py` under both layouts.

#### Dependencies
- Blocked by: IMPL-3
- Blocks: IMPL-10

### IMPL-9: the close admits every path the plan lets a writer or the integrator change — `integrate` keeps the close's declared integration paths pending through the picks, and a Scope naming `tests/<m>.py` owns its `tests/<m>_2.py` shard

**Source:** `docs/audits/pragmatic-review-report-v164.md#CR-06`
**Severity/Priority:** ⚠️ med.
**Workstream:** F — the close's admission
**Wave:** 3
**Reasoning tier:** standard
**Gate reader:** `tests/test_finding_guard_2.py`, `tests/test_report_content_contract_2.py`
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6778 tests in 685.4s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f3ab71b6be0a2a21931199c5c181592b5753ff24` on this host by the 16.12.68 release gate; `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_round_close 122.5 s, tests.test_round_evidence 127.7 s, tests.test_delivery_flow_e2e 122.8 s, tests.test_refusal_route_census 4.7 s

#### Context

Delivery defect (3) of the toolkit-repair cycle (v164 `CR-06`):
- `integrate` in `tools/round_close.py` takes no integration paths. Before the picks it refuses any pending path other than appended register rows (`integrate/dirty`), so an integrator's declared `--integration-path` bytes enter only through a separate gap commit adopted at `launch-verify`.
- `card_scope_paths` in `tools/round_evidence.py` owns a Scope's exact paths only, so a `_2` shard of an owned module, which reaches its original "by attribute" (`CLAUDE.md`), is outside every owner boundary unless the guide lists it, and `collect` refuses it.

Ownership still refuses a path no card or declared integration path owns.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v164.md#CR-06` — Read how: `python3 -c "import ast,sys;from pathlib import Path;sys.path.insert(0,'.');from tools.round_evidence import card_scope_paths as c;[print(f'tools/round_close.py:{n.lineno}') for n in ast.parse(Path('tools/round_close.py').read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef) and n.name=='integrate' and not any('integration_path' in a.arg for a in n.args.args+n.args.kwonlyargs)];[print(s) for s in sorted(map(str,Path('tests').glob('*_2.py'))) if s not in c('#### Scope'+chr(10)+'- Files: '+chr(96)+s[:-5]+'.py'+chr(96))]"` — from the toolkit root; exact for the shards (membership in the derived ownership list of a Scope naming the base module); proxy: `integrate`'s parameter names containing `integration_path`; negative control: the scratch copy `d3`, whose stand-in `integrate` takes `integration_paths` and which holds no shard (R7) → nothing printed, while a planted `tests/test_x_2.py` there printed itself

Value at emission: 15 instances: `tools/round_close.py:582`, `tests/test_admission_parity_e2e_2.py`, `tests/test_attempt_identity_chain_e2e_2.py`, `tests/test_consumer_chain_e2e_2.py`, `tests/test_delivery_flow_e2e_2.py`, `tests/test_finding_guard_2.py`, `tests/test_outcome_measurement_recovery_2.py`, `tests/test_protected_on_demand_e2e_2.py`, `tests/test_repair_round_label_e2e_2.py`, `tests/test_replan_admission_e2e_2.py`, `tests/test_report_content_contract_2.py`, `tests/test_round_close_2.py`, `tests/test_round_close_outcome_recovery_2.py`, `tests/test_terminal_owner_2.py`, `tests/test_wave_driver_2.py`; target: 0

The two lines above are the source cell and its value, verbatim. Re-run at the planning base over `tools/round_close.py` and `tools.round_evidence`, it prints `tools/round_close.py:582` and the fourteen `_2` shards, exit 0, the value at emission (`plan/runs/base-v164-CR-06.out`).

#### What to do

1. **`integrate`.** Give `integrate` in `tools/round_close.py` a repeatable `--integration-path` and let it leave those paths pending through the picks and restage them afterwards, exactly as it does appended register rows. Any other pending path still refuses with the `integrate/dirty:` prefix and its gap-commit route; the prefix stays, because the refusal-route census's consumer hit reads it.
2. **`close-round`.** Make the close in `tools/wave_driver.py` pass its declared `inputs.integration_paths` to `integrate`.
3. **Shards.** Make `card_scope_paths` in `tools/round_evidence.py` return, for each `tests/<m>.py` a Scope names, its `tests/<m>_2.py` shard as well, so plan admission and `collect` read one owner for both.
4. Cover it with `assertEqual`: in `tests/test_round_close.py`, a pending declared integration path survives the picks and lands in the integration commit with no gap commit, and an undeclared pending path is still refused naming the gap-commit route; in `tests/test_round_evidence.py`, a Scope naming `tests/test_x.py` owns `tests/test_x_2.py`; in `tests/test_delivery_flow_e2e.py`, one `close-round` integrating an `--integration-path` without a gap commit, and one collect admitting a writer's change to the shard of a module its Scope names.

Reuse: `grep -n "^def integrate" tools/round_close.py` → hit, line 582; `grep -n "^def card_scope_paths" tools/round_evidence.py` → hit; `grep -n "def test_collect_adoption" tests/test_delivery_flow_e2e.py` → hit, the close-round adoption cell to model.

#### Scope
- Files: `tools/round_close.py`, `tools/wave_driver.py`, `tools/round_evidence.py`, `tests/test_round_close.py`, `tests/test_round_evidence.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_refusal_route_census.py`
- New files: none
- Dependencies: none
- Class instances: `tests/test_admission_parity_e2e_2.py`, `tests/test_attempt_identity_chain_e2e_2.py`, `tests/test_consumer_chain_e2e_2.py`, `tests/test_delivery_flow_e2e_2.py`, `tests/test_finding_guard_2.py`, `tests/test_outcome_measurement_recovery_2.py`, `tests/test_protected_on_demand_e2e_2.py`, `tests/test_repair_round_label_e2e_2.py`, `tests/test_replan_admission_e2e_2.py`, `tests/test_report_content_contract_2.py`, `tests/test_round_close_2.py`, `tests/test_round_close_outcome_recovery_2.py`, `tests/test_terminal_owner_2.py`, `tests/test_wave_driver_2.py`, `tools/round_close.py` — the shards are owned through `card_scope_paths` and never edited by this card
- Pinned text: `integrate/dirty`
- Whole-tree readers this change reaches, run by name at integration: `tests.test_round_close`, `tests.test_round_evidence`, `tests.test_delivery_flow_e2e`, `tests.test_wave_driver_2`, `tests.test_refusal_route_census`, `tests.test_report_content_contract` (its `card_scope_paths` readers), `tests.test_review_cycle_phase_contract`, `tests.test_lightweight_contract.LifecycleFixtureRoleTests`.

#### Definition of Done
- [ ] **The reading.** The class sweep `python3 -c "import ast,sys;from pathlib import Path;sys.path.insert(0,'.');from tools.round_evidence import card_scope_paths as c;[print(f'tools/round_close.py:{n.lineno}') for n in ast.parse(Path('tools/round_close.py').read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef) and n.name=='integrate' and not any('integration_path' in a.arg for a in n.args.args+n.args.kwonlyargs)];[print(s) for s in sorted(map(str,Path('tests').glob('*_2.py'))) if s not in c('#### Scope'+chr(10)+'- Files: '+chr(96)+s[:-5]+'.py'+chr(96))]"`, the source command, prints nothing at the round's result commit, exit 0 (target 0), where the planning base prints fifteen lines.
- [ ] **Integration paths.** A close declaring `--integration-path P` integrates P's pending bytes with no gap commit; an undeclared pending path is refused `integrate/dirty:` naming the gap-commit route.
- [ ] **Shards.** A writer's change to `tests/<m>_2.py` of a module its Scope names is collected; a path no card or declared integration path owns is still refused.
- [ ] **Pinned tests.** Every test file the `- Pinned text:` message is found in at the planning base is in `- Files:`, and `tests.test_refusal_route_census`'s consumer hit for `integrate/dirty:` still reads.
- [ ] **No target-relative recipe.** v164 `CR-01`'s reading (IMPL-12) still prints only its two declared exceptions.
- [ ] **Both layouts.** The card's tests pass under the default and under `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new`, and every lifecycle path a test compares goes through `identity()`.
- [ ] **Readers pass.** The readers named in Scope pass at the round's result commit.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- Two agents of one wave naming `tests/<m>.py` and `tests/<m>_2.py` separately now overlap, and plan admission refuses them as one shared owner.
- A declared integration path that is also a writer's owned path is refused as before: the integrator never rewrites a writer's bytes.
- An integration path with no pending bytes changes nothing.

#### Test scenarios
- **Unit:** `card_scope_paths` over a Scope whose `- Files:` names only `tests/test_x.py` returns `tests/test_x.py` and `tests/test_x_2.py`.
- **Integration:** a two-writer close with an integrator byte declared by `--integration-path` exits `ok` with no gap commit, where the planning base refuses `integrate/dirty`.

#### Dependencies
- Blocked by: IMPL-3
- Blocks: IMPL-10

### IMPL-10: the `with-run` round runs to `terminal` — two `CHAIN_MATRIX` cells, legacy and new, drive a native run and a delegated sibling closed together by `close-round --with-run` through `launch-verify` and `launch-outcome` to `cycle_complete` and `terminal`, with each fix's refused variant as negative control

**Source:** `docs/audits/pragmatic-review-report-v165.md#CR-03`, `docs/audits/pragmatic-review-report-v165.md#CR-05`, `docs/audits/pragmatic-review-report-v165.md#CR-06`, `docs/audits/pragmatic-review-report-v164.md#CR-05`, `docs/audits/pragmatic-review-report-v164.md#CR-06`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — the chain cells
**Wave:** 4
**Reasoning tier:** standard
**Gate reader:** `tests/test_finding_guard_2.py`, `tests/test_report_content_contract_2.py`
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6778 tests in 685.4s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f3ab71b6be0a2a21931199c5c181592b5753ff24` on this host by the 16.12.68 release gate; `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_consumer_chain_e2e 208.7 s, tests.test_delivery_flow_e2e 122.8 s, tests.test_artifact_layout 11.3 s, tests.test_with_run_chain_e2e unmeasured, tests.test_with_run_chain_e2e_2 unmeasured

#### Context

`toolkit-repair` step 6 (`G-444-D6`, `G-435-Q1`) requires each fix to carry a cell that drives its shape to `terminal` in both layouts, with the refused variant as negative control. v165 `CR-03`, `CR-05` and `CR-06` were met in one shape, the toolkit-repair cycle's `--with-run` rounds (`c30-tr-w4` to `w6`, and `c30-tr-eff-w1`'s prefixed row), and v164 `CR-05` and `CR-06` in the integration of the same cycle. This card drives that one shape with all five lawful routes (`## Triage notes`, choice 2).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v165.md#CR-03` — Read how: `python3 -c "import ast,pathlib as P;p='tools/wave_driver.py';[print(f'{p}:{f.lineno}') for f in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef) and 'gap_collection(' in (s:=ast.unparse(f)) and '_collection_expected_base(' in s and '_collection_bases(' not in s]"` — from the toolkit root. proxy: a top-level function of `tools/wave_driver.py` whose source calls `gap_collection(` and `_collection_expected_base(` but not `_collection_bases(`, the every-base reader the subtraction names; negative control: the scratch clone `ctl`, in which both functions call `_collection_bases(path)` (R-S CR-03, R-N) → nothing printed

Value at emission: 2 instances: `tools/wave_driver.py:5411`, `tools/wave_driver.py:9680`; target: 0

`docs/audits/pragmatic-review-report-v165.md#CR-05` — Read how: `python3 -c "import sys;sys.path.insert(0,'.');from tools import workflow_codex as w;[print(w._corpus_sweep_run(c,'python3'),c) for c in ('env TMPDIR=/private/tmp python3 -m unittest tests.test_lightweight_contract','PATH=/opt/runtime/bin:/usr/bin python3 -m unittest tests.test_lightweight_contract','/usr/bin/env -u TMUX TMPDIR=/private/tmp python3 -m unittest tests.test_lightweight_contract','env LIFECYCLE_GATE_SCOPE=staged-artifact python3 -m unittest tests.test_lightweight_contract','python3 -m unittest tests.test_lightweight_contract.AllowlistContractTests')]"` — from the toolkit root; exact: `_corpus_sweep_run`'s own boolean for each form. Three are environment-only prefixes of the kind four integrators recorded, and two are narrowing controls, a `LIFECYCLE_GATE_SCOPE` assignment and a class-qualified module (R-S CR-05)

Value at emission: `False` for all five forms; target: `True` for the three environment-only forms and `False` for the two narrowing forms

`docs/audits/pragmatic-review-report-v165.md#CR-06` — Read how: `python3 -c "import ast,pathlib as P;p='tools/report_kit.py';[print(f'{p}:{n.lineno}') for n in ast.walk(ast.parse(P.Path(p).read_text(encoding='utf-8'))) if isinstance(n,ast.Assign) and any(getattr(t,'id','')=='card_ids' for t in n.targets) and 'launched_ids' in ast.unparse(n.value)]"` — from the toolkit root. proxy: an assignment to `card_ids` in `tools/report_kit.py` whose value's source names `launched_ids`; negative control: the scratch clone `ctl`, whose assignment reads `card_ids = [c for c in card_ids if c in predicted]` (R-S CR-06, R-N) → nothing printed

Value at emission: 1 instance: `tools/report_kit.py:429`; target: 0

`docs/audits/pragmatic-review-report-v164.md#CR-05` — Read how: `python3 -c "from pathlib import Path as P;[print(p) for p,w in (('impl-guide/SKILL.md','that pin'),('references/execution-cost-controls.md','PLUMBRULE_TEST_ARTIFACT_LAYOUT')) if w not in P(p).read_text(encoding='utf-8')]"` — from the toolkit root; proxy: the phrase `that pin` in the guide skill's text and the variable name in the cost-controls reference, a presence reading of the rule each fix adds; negative control: the scratch copy `d12` whose two files carry the phrase and the variable (R6) → nothing printed

Value at emission: 2 instances: `impl-guide/SKILL.md`, `references/execution-cost-controls.md`; target: 0

`docs/audits/pragmatic-review-report-v164.md#CR-06` — Read how: `python3 -c "import ast,sys;from pathlib import Path;sys.path.insert(0,'.');from tools.round_evidence import card_scope_paths as c;[print(f'tools/round_close.py:{n.lineno}') for n in ast.parse(Path('tools/round_close.py').read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef) and n.name=='integrate' and not any('integration_path' in a.arg for a in n.args.args+n.args.kwonlyargs)];[print(s) for s in sorted(map(str,Path('tests').glob('*_2.py'))) if s not in c('#### Scope'+chr(10)+'- Files: '+chr(96)+s[:-5]+'.py'+chr(96))]"` — from the toolkit root; exact for the shards (membership in the derived ownership list of a Scope naming the base module); proxy: `integrate`'s parameter names containing `integration_path`; negative control: the scratch copy `d3`, whose stand-in `integrate` takes `integration_paths` and which holds no shard (R7) → nothing printed, while a planted `tests/test_x_2.py` there printed itself

Value at emission: 15 instances: `tools/round_close.py:582`, `tests/test_admission_parity_e2e_2.py`, `tests/test_attempt_identity_chain_e2e_2.py`, `tests/test_consumer_chain_e2e_2.py`, `tests/test_delivery_flow_e2e_2.py`, `tests/test_finding_guard_2.py`, `tests/test_outcome_measurement_recovery_2.py`, `tests/test_protected_on_demand_e2e_2.py`, `tests/test_repair_round_label_e2e_2.py`, `tests/test_replan_admission_e2e_2.py`, `tests/test_report_content_contract_2.py`, `tests/test_round_close_2.py`, `tests/test_round_close_outcome_recovery_2.py`, `tests/test_terminal_owner_2.py`, `tests/test_wave_driver_2.py`; target: 0

The ten lines above are the five source cells and their values, verbatim; IMPL-4, IMPL-6, IMPL-7, IMPL-8 and IMPL-9 move them. The card's own observable is lead L10, which names this card's `tests/test_consumer_chain_e2e.py` by its module and stands on its own line, so the final close runs it:

`tests/test_consumer_chain_e2e.py` — From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_consumer_chain_e2e as m;from tests.artifact_layout import identity as i;R=['docs/audits/pragmatic-review-report-v165.md#CR-03','docs/audits/pragmatic-review-report-v165.md#CR-05','docs/audits/pragmatic-review-report-v165.md#CR-06','docs/audits/pragmatic-review-report-v164.md#CR-05','docs/audits/pragmatic-review-report-v164.md#CR-06'];print([(r.rsplit('/',1)[1],sorted({c.layout for c in m.CHAIN_MATRIX if i(r) in c.provenance and c.steps[-1]=='terminal'})) for r in R],len(m.NO_CHAIN_SHAPE))"`. Lead L10 prints, for each of the five refs, the layouts of the `CHAIN_MATRIX` cells ending at `terminal` whose provenance names it, then `NO_CHAIN_SHAPE`'s size. Exact reading of the matrix's own values; negative control: the same command over `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01` prints `['legacy', 'new']` for it.

At the planning base, L10 prints `[]` for each of the five refs and `10` (`plan/runs/base-lead-matrix-withrun.out`). Its target is `['legacy', 'new']` for each ref and `10`.

#### What to do

1. **The cells.** Add a legacy and a new cell to `CHAIN_MATRIX` in `tests/test_consumer_chain_e2e.py`, shape `with-run`, steps ending at `terminal`, provenance the five source refs through `identity()`. Each drives one chain through the real CLIs:
   - one wave of two runs: a native run and a delegated sibling, closed together by `close-round … --with-run`, so the collection holds two writer bases with the sibling's reservation commit between them;
   - the delegated integrator records its corpus row as `env TMPDIR=<dir> python3 -m unittest tests.test_lightweight_contract`, and the close admits it (`CR-05`);
   - the close declares an `--integration-path` the integration commit carries, integrated with no gap commit, and one writer changes the `_2` shard of a module its Scope names, collected without refusal (v164 `CR-06`);
   - each generated writer brief's `Test scope` names its owned test module in both layouts (v164 `CR-05`);
   - report-kit's signer brief lists both runs' cards, equal to the bound basis (`CR-06`);
   - `launch-verify` captures the range between the collection's two bases and the before-verifier provenance admits the sibling's ledger row, and `launch-outcome` reads the same range (`CR-03`);
   - the closing outcome is measured, `resume` prints `"cycle_complete": true`, and `terminal` attests.
2. **Negative controls**, in each layout: a class-qualified corpus row and a `LIFECYCLE_GATE_SCOPE` row are refused `DELEGATED_REMEASUREMENT_REQUIRED`; an undeclared integrator byte is refused `integrate/dirty:`; a path no card owns is refused at collect.
3. **The modules.** Put each layout's test in its own new module, `tests/test_with_run_chain_e2e.py` (legacy) and `tests/test_with_run_chain_e2e_2.py` (new), one test each, built on `DeliveryFlowFixture`, `run_toolkit_step`, `logged_chain_steps` and the fixture's delegated run. Place both in `NOT_IN_LANE` of `tests/artifact_layout.py` with `_OUTSIDE_THE_LANE`. If one test cannot hold the five halves within the suite's longest module, split them across two shapes, each with a legacy and a new cell to `terminal`, and report the split.
4. **No exemption.** `NO_CHAIN_SHAPE` keeps its ten keys.

Reuse: `grep -n "def test_sibling_runs_close" tests/test_delivery_flow_e2e.py` → hit, the two-run close to extend; `grep -n "def _prepare_delegated_fixture" tests/test_delivery_flow_e2e.py` → hit, the delegated run.

A check the writer's sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure; the chain modules' Git children may be such a check, and the final close runs them.

#### Scope
- Files: `tests/test_consumer_chain_e2e.py`, `tests/artifact_layout.py`
- New files: `tests/test_with_run_chain_e2e.py`, `tests/test_with_run_chain_e2e_2.py`
- Dependencies: none
- Class instances the cells drive, read and never changed here: `tools/wave_driver.py`, `tools/report_kit.py`, `impl-guide/SKILL.md`, `references/execution-cost-controls.md`, `tests/test_admission_parity_e2e_2.py`, `tests/test_attempt_identity_chain_e2e_2.py`, `tests/test_consumer_chain_e2e_2.py`, `tests/test_delivery_flow_e2e_2.py`, `tests/test_finding_guard_2.py`, `tests/test_outcome_measurement_recovery_2.py`, `tests/test_protected_on_demand_e2e_2.py`, `tests/test_repair_round_label_e2e_2.py`, `tests/test_replan_admission_e2e_2.py`, `tests/test_report_content_contract_2.py`, `tests/test_round_close_2.py`, `tests/test_round_close_outcome_recovery_2.py`, `tests/test_terminal_owner_2.py`, `tests/test_wave_driver_2.py`, `tools/round_close.py`
- Whole-tree readers this change reaches, run by name at integration: `tests.test_with_run_chain_e2e` and `tests.test_with_run_chain_e2e_2`, each its one test in its own process; `tests.test_consumer_chain_e2e.ChainCensusTests` and `UnshapedConsumerReportTests`; `tests.test_artifact_layout`, with `tests.artifact_layout.unplaced_modules(Path('.'))` returning `[]`; `tests.test_lightweight_contract.LifecycleFixtureRoleTests`.

#### Definition of Done
- [ ] **The cells.** Lead L10 prints `['legacy', 'new']` for each of the five refs and `10` at the round's result commit, where the planning base prints `[]` for each. Each new cell's steps end at `terminal`, and each passes.
- [ ] **Class sweeps.** `python3 -c "import ast,pathlib as P;p='tools/wave_driver.py';[print(f'{p}:{f.lineno}') for f in ast.parse(P.Path(p).read_text(encoding='utf-8')).body if isinstance(f,ast.FunctionDef) and 'gap_collection(' in (s:=ast.unparse(f)) and '_collection_expected_base(' in s and '_collection_bases(' not in s]"`, `python3 -c "import ast,pathlib as P;p='tools/report_kit.py';[print(f'{p}:{n.lineno}') for n in ast.walk(ast.parse(P.Path(p).read_text(encoding='utf-8'))) if isinstance(n,ast.Assign) and any(getattr(t,'id','')=='card_ids' for t in n.targets) and 'launched_ids' in ast.unparse(n.value)]"`, `python3 -c "from pathlib import Path as P;[print(p) for p,w in (('impl-guide/SKILL.md','that pin'),('references/execution-cost-controls.md','PLUMBRULE_TEST_ARTIFACT_LAYOUT')) if w not in P(p).read_text(encoding='utf-8')]"` and `python3 -c "import ast,sys;from pathlib import Path;sys.path.insert(0,'.');from tools.round_evidence import card_scope_paths as c;[print(f'tools/round_close.py:{n.lineno}') for n in ast.parse(Path('tools/round_close.py').read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef) and n.name=='integrate' and not any('integration_path' in a.arg for a in n.args.args+n.args.kwonlyargs)];[print(s) for s in sorted(map(str,Path('tests').glob('*_2.py'))) if s not in c('#### Scope'+chr(10)+'- Files: '+chr(96)+s[:-5]+'.py'+chr(96))]"`, the source commands IMPL-4, IMPL-7, IMPL-8 and IMPL-9 move, each print nothing at the round's result commit (target 0); `CR-05`'s class is singular, and its reading is IMPL-6's.
- [ ] **Terminal.** In each layout the chain's `resume` prints `"cycle_complete": true`, and its step log maps to the cell's steps exactly.
- [ ] **Lawful routes.** In each layout the five halves of What to do step 1 hold; reverting any one of IMPL-4, IMPL-6, IMPL-7, IMPL-8 or IMPL-9 reddens the chain at its step.
- [ ] **Negative controls.** The four refused variants of What to do step 2 are refused in each layout.
- [ ] **No exemption.** `sorted(NO_CHAIN_SHAPE)` is byte-identical to the planning base's ten keys.
- [ ] **Readers pass.** The readers named in Scope pass at the round's result commit, each chain module run alone by its test's full name.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- The sibling's reservation commit is captured once, not again as a range between collections.
- The two runs report one implementation report naming one attempt.
- A cell whose last logged step is not `terminal` fails its own step assertion.

#### Test scenarios
- **Unit:** not testable by a unit test, because the card adds an end-to-end shape; its cells and their negative controls are the check.
- **Integration:** both layouts reach `"cycle_complete": true` through the five routes; at the planning base the same chain stops at `launch-verify`'s before-verifier provenance.

#### Dependencies
- Blocked by: IMPL-4, IMPL-6, IMPL-7, IMPL-8, IMPL-9
- Blocks: nothing

### IMPL-11: the effect-branch attempt runs to `terminal` — two `CHAIN_MATRIX` cells, legacy and new, drive an EFF replan's first pass and its repair round, each launched through the handover's `launch-verify … --attempt-context`, to `cycle_complete` and `terminal`, with `close-round … --attempt-context` still refused by its parser

**Source:** `docs/audits/pragmatic-review-report-v165.md#CR-04`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — the chain cells
**Wave:** 4
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6778 tests in 685.4s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f3ab71b6be0a2a21931199c5c181592b5753ff24` on this host by the 16.12.68 release gate; `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement, and the seconds only size the run. modules: tests.test_consumer_chain_e2e 208.7 s, tests.test_round_close_effect_branch 107.5 s, tests.test_refusal_route_chain_e2e 396.6 s, tests.test_effect_attempt_context_chain_e2e unmeasured, tests.test_effect_attempt_context_chain_e2e_2 unmeasured

#### Context

`CR-04`'s two dead ends were met in this repository's EFF-01 round: a first pass refused at `launch-verify` once its report was committed (`626f383b`), and a repair round refused the same way (`da71870f`), each answered by dropping the flag. `toolkit-repair` step 6 requires the fix to carry a cell to `terminal` in both layouts; the lawful route is the handover's `launch-verify … --attempt-context`, and the refused variant, `close-round … --attempt-context`, stays refused by its parser.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v165.md#CR-04` — Read how: `python3 -c "import sys,argparse,tempfile,traceback,pathlib as P;sys.path.insert(0,'.');from tools import wave_driver as W,round_evidence as E;from tests.test_round_close_effect_branch import EffectBranchFixture as X;A=[a for a in W._parser()._actions if isinstance(a,argparse._SubParsersAction)][0];N=[n for n in ('close','close-round') if '--attempt-context' not in A.choices[n]._option_string_actions];[print(f'start-impl/SKILL.md:{i}') for i,l in enumerate(P.Path('start-impl/SKILL.md').read_text(encoding='utf-8').splitlines(),1) if N and '--attempt-context' in l and 'close' in l];f=X(P.Path(tempfile.mkdtemp()));f.add_effect_guide();s,o,e=f.preflight();c=f.root/'.git/ac.json';c.write_text(o);f.add_effect_attempt();k=['IMPL-8'];m='/tools/';q=':';exec('try:\n E.repair_dispatch_context(f.root,f.effect_guide,f.verification,None,k,c,recheck_readers=False)\nexcept E.RoundEvidenceError as r:\n t=[x for x in traceback.extract_tb((r.__cause__ or r.__context__ or r).__traceback__) if m in x.filename][-1]\n print(P.Path(t.filename).relative_to(P.Path.cwd()).as_posix()+q+str(t.lineno))')"` — from the toolkit root. proxy: a line of `start-impl/SKILL.md` naming `--attempt-context` and `close` while neither `close` nor `close-round` parses the flag, plus the innermost `tools/` frame of the refusal `repair_dispatch_context` raises for `EffectBranchFixture`'s EFF first-pass context once that attempt is committed; negative control: the same command without `f.add_effect_attempt();`, the context before its attempt is committed (R-N4b) → only `start-impl/SKILL.md:106`, and the scratch clone `ctl`, whose sentence names no close step (R-S CR-04) → only `tools/round_close.py:7063`

Value at emission: 2 instances: `start-impl/SKILL.md:106`, `tools/round_close.py:7063`; target: 0

The two lines above are the source cell and its value, verbatim; IMPL-5 moves it. The card's own observable is lead L11, which names this card's `tests/test_consumer_chain_e2e.py` by its module and stands on its own line, so the final close runs it:

`tests/test_consumer_chain_e2e.py` — From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_consumer_chain_e2e as m;from tests.artifact_layout import identity as i;R=['docs/audits/pragmatic-review-report-v165.md#CR-04'];print([(r.rsplit('/',1)[1],sorted({c.layout for c in m.CHAIN_MATRIX if i(r) in c.provenance and c.steps[-1]=='terminal'})) for r in R],len(m.NO_CHAIN_SHAPE))"`. Lead L11 prints the layouts of the `CHAIN_MATRIX` cells ending at `terminal` whose provenance names `CR-04`, then `NO_CHAIN_SHAPE`'s size. Exact reading of the matrix's own values; negative control: the same command over `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-01` prints `['legacy', 'new']` for it.

At the planning base, L11 prints `[('pragmatic-review-report-v165.md#CR-04', [])] 10` (`plan/runs/base-lead-matrix-eff.out`). Its target is `['legacy', 'new']` and `10`.

#### What to do

1. **The cells.** Add a legacy and a new cell to `CHAIN_MATRIX` in `tests/test_consumer_chain_e2e.py`, shape `effect-attempt-context`, steps ending at `terminal`, provenance `identity("docs/audits/pragmatic-review-report-v165.md#CR-04")`. Each drives one chain through the real CLIs: a round whose closing outcome emits an EFF; the EFF replan guide's first pass, prepared from its `repair-preflight` context and launched through the handover's `launch-verify … --attempt-context` after its report commit, verified with one card dirty; its repair round, prepared and launched the same way, verified clean; the closing outcome over the effect branch, `resume` printing `"cycle_complete": true`, and `terminal`.
2. **Negative control**, in each layout: `close-round … --attempt-context` exits 2, "unrecognized arguments".
3. **The modules.** Put each layout's test in its own new module, `tests/test_effect_attempt_context_chain_e2e.py` (legacy) and `tests/test_effect_attempt_context_chain_e2e_2.py` (new), one test each, built on the chain seam and on `tests.test_round_close_effect_branch`'s `EffectBranchFixture`. Place both in `NOT_IN_LANE` of `tests/artifact_layout.py` with `_OUTSIDE_THE_LANE`.
4. **No exemption.** `NO_CHAIN_SHAPE` keeps its ten keys.

Reuse: `grep -n "class EffectBranchFixture" tests/test_round_close_effect_branch.py` → hit, the EFF branch; `grep -n "REPLAN_THROUGH_TERMINAL" tests/test_consumer_chain_e2e.py` → hits, a replan's steps to model.

A check the writer's sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure; the chain modules' Git children may be such a check, and the final close runs them.

#### Scope
- Files: `tests/test_consumer_chain_e2e.py`, `tests/artifact_layout.py`
- New files: `tests/test_effect_attempt_context_chain_e2e.py`, `tests/test_effect_attempt_context_chain_e2e_2.py`
- Dependencies: none
- Class instances the cells drive, read and never changed here: `start-impl/SKILL.md`, `tools/round_close.py`
- Whole-tree readers this change reaches, run by name at integration: `tests.test_effect_attempt_context_chain_e2e` and `tests.test_effect_attempt_context_chain_e2e_2`, each its one test in its own process; `tests.test_consumer_chain_e2e.ChainCensusTests` and `UnshapedConsumerReportTests`; `tests.test_artifact_layout`; `tests.test_lightweight_contract.LifecycleFixtureRoleTests`.

#### Definition of Done
- [ ] **The cells.** Lead L11 prints `['legacy', 'new']` and `10` at the round's result commit, where the planning base prints `[]`. Both new cells' steps end at `terminal`, and both pass.
- [ ] **Class sweep.** `python3 -c "import sys,argparse,tempfile,traceback,pathlib as P;sys.path.insert(0,'.');from tools import wave_driver as W,round_evidence as E;from tests.test_round_close_effect_branch import EffectBranchFixture as X;A=[a for a in W._parser()._actions if isinstance(a,argparse._SubParsersAction)][0];N=[n for n in ('close','close-round') if '--attempt-context' not in A.choices[n]._option_string_actions];[print(f'start-impl/SKILL.md:{i}') for i,l in enumerate(P.Path('start-impl/SKILL.md').read_text(encoding='utf-8').splitlines(),1) if N and '--attempt-context' in l and 'close' in l];f=X(P.Path(tempfile.mkdtemp()));f.add_effect_guide();s,o,e=f.preflight();c=f.root/'.git/ac.json';c.write_text(o);f.add_effect_attempt();k=['IMPL-8'];m='/tools/';q=':';exec('try:\n E.repair_dispatch_context(f.root,f.effect_guide,f.verification,None,k,c,recheck_readers=False)\nexcept E.RoundEvidenceError as r:\n t=[x for x in traceback.extract_tb((r.__cause__ or r.__context__ or r).__traceback__) if m in x.filename][-1]\n print(P.Path(t.filename).relative_to(P.Path.cwd()).as_posix()+q+str(t.lineno))')"`, the source command IMPL-5 moves, prints nothing at the round's result commit (target 0).
- [ ] **Terminal.** In each layout the chain's `resume` prints `"cycle_complete": true`, and its step log maps to the cell's steps exactly.
- [ ] **The lawful route.** In each layout both effect-branch attempts are admitted at `launch-verify` with their context after their report commits; reverting IMPL-5's replay change reddens the first `launch-verify`.
- [ ] **Negative control.** `close-round … --attempt-context` exits 2 in each layout.
- [ ] **No exemption.** `sorted(NO_CHAIN_SHAPE)` is byte-identical to the planning base's ten keys.
- [ ] **Readers pass.** The readers named in Scope pass at the round's result commit, each chain module run alone by its test's full name.
- [ ] **Assertion style.** New tests compare exact values with `assertEqual`.
- [ ] **Lint and types.** `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- The repair round's context is not the first pass's: the two contexts' digests differ, and each is admitted only for its own attempt.
- The effect branch's closing outcome reads the branch's own source, never the original root's.
- A cell whose last logged step is not `terminal` fails its own step assertion.

#### Test scenarios
- **Unit:** not testable by a unit test, because the card adds an end-to-end shape; its cells and their negative control are the check.
- **Integration:** both layouts reach `"cycle_complete": true` through two context-bound `launch-verify` calls; at the planning base the first one is refused "the replanned guide's first attempt … is committed".

#### Dependencies
- Blocked by: IMPL-5
- Blocks: nothing

### IMPL-12: record-only re-measurement of v164 `CR-01` — refusal recipes print the resolved toolkit path; only the two declared exceptions remain, at unchanged bytes

**Source:** `docs/audits/pragmatic-review-report-v164.md#CR-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — the chain cells
**Wave:** 4
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6778 tests in 685.4s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f3ab71b6be0a2a21931199c5c181592b5753ff24` on this host by the 16.12.68 release gate; `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement.

#### Context

**Record-only.** The reading is at target over unchanged bytes: record it and change nothing.

v164 `CR-01` named 22 target-relative `python3 tools/…` recipes; the toolkit-repair EFF-01 round composed them through `<resolved-toolkit>` paths (16.12.68), and its closing outcome measured EFF-01 achieved at `f3ab71b6`. At the planning base the reading prints two lines, `tools/wave_driver.py:5111` and `:10480`, the row's two declared exceptions moved by later edits: the final close's quality-gate command `"python3 tools/skill_payload_budget.py",`, which runs in the toolkit's own clone, and the `codex_thread` launch-inventory `"command"` string, compared as text and never printed as a route. The row is open only because no card cited it (`G-447`).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v164.md#CR-01` — Read how: `python3 -c "import re,pathlib as P;[print(f'{p}:{n}') for d in ('tools','references') for p in sorted(P.Path(d).glob('*.py')) for n,l in enumerate(p.read_text(encoding='utf-8').splitlines(),1) if re.match(r'^[^#]*[^ #a-z]python3 tools/[a-z_]+[.]py',l)]"` — from the toolkit root; proxy: a non-comment source line where `python3 tools/<name>.py` directly follows a quote, backtick or other non-space, non-letter character, which is how a string literal starts a recipe, so usage docstrings indented by spaces and comments are not matched; negative control: the usage docstring line `tools/git_spawn_census.py:56` and, in the scratch copy `cr01`, a resolved `f"python3 {ROOT}/tools/x.py run"` line, a docstring line and a comment line (R2) → none printed, while the copy's literal `"python3 tools/x.py run"` printed `tools/standin.py:1`

Value at emission: 22 instances: `tools/attempt_identity.py:175`, `tools/claude_models.py:212`, `tools/claude_models.py:213`, `tools/claude_models.py:264`, `tools/inner_redispatch.py:99`, `tools/inner_redispatch.py:103`, `tools/inner_redispatch.py:106`, `tools/inner_redispatch.py:111`, `tools/inner_redispatch.py:116`, `tools/inner_redispatch.py:120`, `tools/report_kit.py:30`, `tools/report_kit.py:34`, `tools/report_kit.py:40`, `tools/report_preflight.py:55`, `tools/report_preflight.py:58`, `tools/report_preflight.py:62`, `tools/report_preflight.py:67`, `tools/report_preflight.py:71`, `tools/round_evidence.py:89`, `tools/round_evidence.py:97`, `tools/wave_driver.py:5113`, `tools/wave_driver.py:10463`; target: 2 exceptions: `tools/wave_driver.py:5113` (a quality-gate command the final close runs inside its own toolkit clone, whose working directory is the toolkit), `tools/wave_driver.py:10463` (a launch-inventory identity string that protected_runtime_record compares as text and never prints as a route)

The two lines above are the source cell and its value, verbatim. Its target names line numbers that later edits move, so lead L12 reads the two printed lines by content. It stands on its own line, so the final close runs it:

`tools/wave_driver.py` — From the repository root run `python3 -c "import re,pathlib as P;[print(p.as_posix()+':'+l.strip()) for d in ('tools','references') for p in sorted(P.Path(d).glob('*.py')) for n,l in enumerate(p.read_text(encoding='utf-8').splitlines(),1) if re.match(r'^[^#]*[^ #a-z]python3 tools/[a-z_]+[.]py',l)]"`. Lead L12 prints each line the source's sweep matches, as its path and its stripped source text. Proxy: the source's own regular expression; negative control: at v164's emission commit `3bc4f584` it prints 22 lines (`pprev`).

At the planning base the source command prints `tools/wave_driver.py:5111` and `tools/wave_driver.py:10480`, and L12 prints `tools/wave_driver.py:"python3 tools/skill_payload_budget.py",` and `tools/wave_driver.py:"command": "python3 tools/codex_thread.py --task-class verification",` (`plan/runs/base-v164-CR-01.out`). At `3bc4f584` the source command prints its 22 lines (`plan/runs/prev-v164-CR-01.out`).

#### What to do

1. Change no file. This card owns no path.
2. Run the source command and lead L12 at the agent's base and record both outputs with the base commit. Report the card with the status line `IMPL-12: OK — measure-only`, nothing after it. A sandbox that refuses a reading leaves it a pending check through `tools/writer_checks.py`; the final close runs it.

#### Scope
- Files: none
- New files: none
- Dependencies: none
- Class instances, read and never changed: `tools/attempt_identity.py`, `tools/claude_models.py`, `tools/inner_redispatch.py`, `tools/report_kit.py`, `tools/report_preflight.py`, `tools/round_evidence.py`, `tools/wave_driver.py`
- Whole-tree readers: none beyond the round's whole-tree gate; the card changes no byte.

#### Definition of Done
- [ ] **The reading, at target.** At the round's result commit the class sweep `python3 -c "import re,pathlib as P;[print(f'{p}:{n}') for d in ('tools','references') for p in sorted(P.Path(d).glob('*.py')) for n,l in enumerate(p.read_text(encoding='utf-8').splitlines(),1) if re.match(r'^[^#]*[^ #a-z]python3 tools/[a-z_]+[.]py',l)]"`, the source command, prints exactly 2 lines, exit 0 (target 2: the two declared exceptions), and lead L12 prints them as the quality-gate command `"python3 tools/skill_payload_budget.py",` and the `codex_thread` launch-inventory `"command"` string.
- [ ] **The negative control off target.** The source command, run from a `git clone --shared` checkout of this repository detached at `3bc4f584c0a46eeb39446e148fc550ffb1375cb6`, prints its 22 lines.
- [ ] **No byte.** The card's Commit cell reads `none — record-only`.
- [ ] No new test is owed: the card changes no byte.
- [ ] Existing tests pass.
- [ ] Local gate block passes.

#### Edge cases
- A sibling that adds a recipe spelled `python3 tools/<name>.py` after a quote makes the source command print a third line, and this card's reading is then off target.
- A line moved by a sibling's edit keeps its content, which is what lead L12 reads.

#### Test scenarios
- **Unit:** none: the card changes no byte, and no new test is owed.
- **Integration:** at the result commit lead L12 prints the two exceptions; at `3bc4f584` the source command prints 22 lines.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-13: record-only re-measurement of v164 `CR-02` — `contract_identity` records only an identity its own reader admits, at unchanged bytes

**Source:** `docs/audits/pragmatic-review-report-v164.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — the chain cells
**Wave:** 4
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6778 tests in 685.4s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f3ab71b6be0a2a21931199c5c181592b5753ff24` on this host by the 16.12.68 release gate; `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement.

#### Context

**Record-only.** The reading is at target over unchanged bytes: record it and change nothing.

v164 `CR-02`: signing against uncommitted `references/runtime-execution.md` text recorded an identity its own reader later refused. The toolkit-repair EFF-01 round made `contract_identity` refuse at signing; at the planning base the reading prints nothing, its target, and at v164's emission commit it prints `tools/implementation_authorship.py`. No card of this guide changes `tools/implementation_authorship.py` or `references/runtime-execution.md`.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v164.md#CR-02` — Read how: `python3 -c "import sys;sys.path.insert(0,'.');exec('def C(f,*a):\n try:\n  return 0,f(*a)\n except Exception as e:\n  return 1,e');from tools import implementation_authorship as a;s,i=C(a.contract_identity,'x');[print(p) for p in ['tools/implementation_authorship.py'][:s==0 and C(a._identity_contract,i)[0]==1]]"` — from the toolkit root; exact: whether each of the two calls raises, for a contract text that differs from the committed one. Control: the same reading with the committed `references/runtime-execution.md` text in place of `'x'` prints nothing (R3)

Value at emission: 1 instance: `tools/implementation_authorship.py`; target: 0

The two lines above are the source cell and its value, verbatim. At the planning base it prints nothing, exit 0 (`plan/runs/base-v164-CR-02.out`); at `3bc4f584` it prints `tools/implementation_authorship.py` (`plan/runs/prev-v164-CR-02.out`), its negative control off target.

#### What to do

1. Change no file. This card owns no path.
2. Run the source command at the agent's base and record its output with the base commit. Report the card with the status line `IMPL-13: OK — measure-only`, nothing after it.

#### Scope
- Files: none
- New files: none
- Dependencies: none
- Class instances, read and never changed: `tools/implementation_authorship.py`
- Whole-tree readers: none beyond the round's whole-tree gate; the card changes no byte.

#### Definition of Done
- [ ] **The reading, at target.** The class sweep `python3 -c "import sys;sys.path.insert(0,'.');exec('def C(f,*a):\n try:\n  return 0,f(*a)\n except Exception as e:\n  return 1,e');from tools import implementation_authorship as a;s,i=C(a.contract_identity,'x');[print(p) for p in ['tools/implementation_authorship.py'][:s==0 and C(a._identity_contract,i)[0]==1]]"`, the source command, prints nothing at the round's result commit, exit 0 (target 0).
- [ ] **The negative control off target.** Run from a `git clone --shared` checkout detached at `3bc4f584c0a46eeb39446e148fc550ffb1375cb6`, it prints `tools/implementation_authorship.py`.
- [ ] **No byte.** The card's Commit cell reads `none — record-only`.
- [ ] No new test is owed: the card changes no byte.
- [ ] Existing tests pass.
- [ ] Local gate block passes.

#### Edge cases
- The reading signs the text `'x'`: a sibling that re-opened the window between signing and reading would print the path again.
- Signing the committed contract text still succeeds: the source's control reads nothing.

#### Test scenarios
- **Unit:** none: the card changes no byte, and no new test is owed.
- **Integration:** at the result commit the source command prints nothing; at `3bc4f584` it prints the path.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-14: record-only re-measurement of v164 `CR-03` — the final close's readings refresh is conditioned on a Claude round, at unchanged bytes

**Source:** `docs/audits/pragmatic-review-report-v164.md#CR-03`
**Severity/Priority:** ⚠️ med.
**Workstream:** G — the chain cells
**Wave:** 4
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6778 tests in 685.4s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f3ab71b6be0a2a21931199c5c181592b5753ff24` on this host by the 16.12.68 release gate; `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement.

#### Context

**Record-only.** The reading is at target over unchanged bytes: record it and change nothing.

v164 `CR-03`: the final close's `readings` branch called `claude_models.refresh()` whatever the round's runtime. The toolkit-repair EFF-01 round conditioned it on the registered Claude runtime family (`0658d006`). At the planning base the reading prints nothing; at v164's emission commit it prints `tools/wave_driver.py:7215`.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v164.md#CR-03` — Read how: `python3 -c "import ast,pathlib as P;[print(f'{p}:{n.lineno}') for p in sorted(P.Path('tools').glob('*.py')) for n in ast.walk(ast.parse(p.read_text(encoding='utf-8'))) if isinstance(n,ast.If) and 'claude_models.refresh(' in (b:=ast.unparse(ast.Module(n.body,[]))) and not any(w in b+ast.unparse(n.test) for w in ('runtime','antigravity'))]"` — from the toolkit root; proxy: an `if` whose body source contains the call text `claude_models.refresh(` and whose body and test sources contain neither `runtime` nor `antigravity`; negative control: the scratch copy `cr03` of `tools/wave_driver.py` with the refresh nested under `if runtime == "claude":` (R4) → nothing printed

Value at emission: 1 instance: `tools/wave_driver.py:7215`; target: 0

The two lines above are the source cell and its value, verbatim. At the planning base it prints nothing, exit 0 (`plan/runs/base-v164-CR-03.out`); at `3bc4f584` it prints `tools/wave_driver.py:7215` (`plan/runs/prev-v164-CR-03.out`), its negative control off target.

#### What to do

1. Change no file. This card owns no path.
2. Run the source command at the agent's base and record its output with the base commit. Report the card with the status line `IMPL-14: OK — measure-only`, nothing after it.

#### Scope
- Files: none
- New files: none
- Dependencies: none
- Class instances, read and never changed: `tools/wave_driver.py`
- Whole-tree readers: none beyond the round's whole-tree gate; the card changes no byte.

#### Definition of Done
- [ ] **The reading, at target.** The class sweep `python3 -c "import ast,pathlib as P;[print(f'{p}:{n.lineno}') for p in sorted(P.Path('tools').glob('*.py')) for n in ast.walk(ast.parse(p.read_text(encoding='utf-8'))) if isinstance(n,ast.If) and 'claude_models.refresh(' in (b:=ast.unparse(ast.Module(n.body,[]))) and not any(w in b+ast.unparse(n.test) for w in ('runtime','antigravity'))]"`, the source command, prints nothing at the round's result commit, exit 0 (target 0).
- [ ] **The negative control off target.** Run from a `git clone --shared` checkout detached at `3bc4f584c0a46eeb39446e148fc550ffb1375cb6`, it prints `tools/wave_driver.py:7215`.
- [ ] **No byte.** The card's Commit cell reads `none — record-only`.
- [ ] No new test is owed: the card changes no byte.
- [ ] Existing tests pass.
- [ ] Local gate block passes.

#### Edge cases
- A sibling that adds an unconditioned `claude_models.refresh(` call inside an `if` of `tools/*.py` makes the reading print it.
- The Claude route's refresh and its wait stay as v7 `CR-04` made them.

#### Test scenarios
- **Unit:** none: the card changes no byte, and no new test is owed.
- **Integration:** at the result commit the source command prints nothing; at `3bc4f584` it prints `tools/wave_driver.py:7215`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-15: record-only re-measurement of v164 `CR-04` — identity masking leaves a code span's text visible, at unchanged bytes

**Source:** `docs/audits/pragmatic-review-report-v164.md#CR-04`
**Severity/Priority:** 💡 low
**Workstream:** G — the chain cells
**Wave:** 4
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6778 tests in 685.4s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f3ab71b6be0a2a21931199c5c181592b5753ff24` on this host by the 16.12.68 release gate; `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement.

#### Context

**Record-only.** The reading is at target over unchanged bytes: record it and change nothing.

v164 `CR-04`: `references/finding_guard.py`'s `_reader_visible` masked an HTML comment or a strikethrough inside an inline code span. The toolkit-repair EFF-01 round made a backslash-escaped backtick literal text (`ba177eec`) and the earlier round masks only CommonMark's own spans. At the planning base the reading prints nothing; at v164's emission commit it prints two lines. No card of this guide changes `references/finding_guard.py`.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v164.md#CR-04` — Read how: `python3 -c "import sys;sys.path.insert(0,'.');from references import finding_guard as g;[print(f'references/finding_guard.py:{n}') for k,t in (('HTML_COMMENT','<'+'!-- x --'+'>'),('STRIKETHROUGH','~'*2+'x'+'~'*2)) for n,l in enumerate(open('references/finding_guard.py',encoding='utf-8'),1) if l.startswith(k+' =') and (lambda s,v:v[0]!=s[0])(*g._reader_visible('a '+chr(96)+t+chr(96)+' b')[:2])]"` — from the toolkit root; exact for the masking (whether the visible line equals its source); proxy: the definition line starting `HTML_COMMENT =` or `STRIKETHROUGH =` locates each instance; negative control: the same reading over a code span holding plain `x` instead of either construct (R5) → nothing printed

Value at emission: 2 instances: `references/finding_guard.py:230`, `references/finding_guard.py:237`; target: 0

The two lines above are the source cell and its value, verbatim. At the planning base it prints nothing, exit 0 (`plan/runs/base-v164-CR-04.out`); at `3bc4f584` it prints `references/finding_guard.py:230` and `references/finding_guard.py:237` (`plan/runs/prev-v164-CR-04.out`), its negative control off target.

#### What to do

1. Change no file. This card owns no path.
2. Run the source command at the agent's base and record its output with the base commit. Report the card with the status line `IMPL-15: OK — measure-only`, nothing after it.

#### Scope
- Files: none
- New files: none
- Dependencies: none
- Class instances, read and never changed: `references/finding_guard.py`
- Whole-tree readers: none beyond the round's whole-tree gate; the card changes no byte.

#### Definition of Done
- [ ] **The reading, at target.** The class sweep `python3 -c "import sys;sys.path.insert(0,'.');from references import finding_guard as g;[print(f'references/finding_guard.py:{n}') for k,t in (('HTML_COMMENT','<'+'!-- x --'+'>'),('STRIKETHROUGH','~'*2+'x'+'~'*2)) for n,l in enumerate(open('references/finding_guard.py',encoding='utf-8'),1) if l.startswith(k+' =') and (lambda s,v:v[0]!=s[0])(*g._reader_visible('a '+chr(96)+t+chr(96)+' b')[:2])]"`, the source command, prints nothing at the round's result commit, exit 0 (target 0).
- [ ] **The negative control off target.** Run from a `git clone --shared` checkout detached at `3bc4f584c0a46eeb39446e148fc550ffb1375cb6`, it prints its two lines.
- [ ] **No byte.** The card's Commit cell reads `none — record-only`.
- [ ] No new test is owed: the card changes no byte.
- [ ] Existing tests pass.
- [ ] Local gate block passes.

#### Edge cases
- Masking outside a code span stays: a hidden comment outside backticks is still invisible to the guard.
- A code span holding plain text reads nothing at both commits (the source's control).

#### Test scenarios
- **Unit:** none: the card changes no byte, and no new test is owed.
- **Integration:** at the result commit the source command prints nothing; at `3bc4f584` it prints two lines.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-16: record-only re-measurement of v164 `CR-07` — no attempt-identity site is exempted from the owner, at unchanged bytes

**Source:** `docs/audits/pragmatic-review-report-v164.md#CR-07`
**Severity/Priority:** 💡 low
**Workstream:** G — the chain cells
**Wave:** 4
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** `Ran 6778 tests in 685.4s across 175 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f3ab71b6be0a2a21931199c5c181592b5753ff24` on this host by the 16.12.68 release gate; `gate-reuse` refuses it at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement.

#### Context

**Record-only.** The reading is at target over unchanged bytes: record it and change nothing.

v164 `CR-07`: `tests/test_attempt_identity_census.py`'s `NOT_ROUTED` exempted two attempt-identity sites. The round-2 writer of the toolkit-repair guide's IMPL-3 (`df68ed90`) routed both, and `NOT_ROUTED` is `{}`. At the planning base the reading prints nothing; at v164's emission commit it prints two lines. IMPL-5 and IMPL-7 keep `NOT_ROUTED` empty (their Definitions of Done).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v164.md#CR-07` — Read how: `python3 -c "import ast,sys;from pathlib import Path;sys.path.insert(0,'.');from tests import test_attempt_identity_census as t;[print(f'{p}:{n.lineno}') for k in sorted(t.NOT_ROUTED) for p,f in [k.split(':')] for n in ast.walk(ast.parse(Path(p).read_text(encoding='utf-8'))) if isinstance(n,ast.FunctionDef) and n.name==f]"` — from the toolkit root; exact: the census's own `NOT_ROUTED` table, each key resolved to its function's definition line

Value at emission: 2 instances: `tools/wave_driver.py:6365`, `tools/wave_driver.py:572`; target: 0

The two lines above are the source cell and its value, verbatim. At the planning base it prints nothing, exit 0 (`plan/runs/base-v164-CR-07.out`); at `3bc4f584` it prints `tools/wave_driver.py:6365` and `tools/wave_driver.py:572` (`plan/runs/prev-v164-CR-07.out`), its negative control off target.

#### What to do

1. Change no file. This card owns no path.
2. Run the source command at the agent's base and record its output with the base commit. Report the card with the status line `IMPL-16: OK — measure-only`, nothing after it.

#### Scope
- Files: none
- New files: none
- Dependencies: none
- Class instances, read and never changed: `tools/wave_driver.py`
- Whole-tree readers: none beyond the round's whole-tree gate; the card changes no byte.

#### Definition of Done
- [ ] **The reading, at target.** The class sweep `python3 -c "import ast,sys;from pathlib import Path;sys.path.insert(0,'.');from tests import test_attempt_identity_census as t;[print(f'{p}:{n.lineno}') for k in sorted(t.NOT_ROUTED) for p,f in [k.split(':')] for n in ast.walk(ast.parse(Path(p).read_text(encoding='utf-8'))) if isinstance(n,ast.FunctionDef) and n.name==f]"`, the source command, prints nothing at the round's result commit, exit 0 (target 0).
- [ ] **The negative control off target.** Run from a `git clone --shared` checkout detached at `3bc4f584c0a46eeb39446e148fc550ffb1375cb6`, it prints its two lines.
- [ ] **No byte.** The card's Commit cell reads `none — record-only`.
- [ ] No new test is owed: the card changes no byte.
- [ ] Existing tests pass.
- [ ] Local gate block passes.

#### Edge cases
- A sibling that adds a `NOT_ROUTED` row instead of routing its site through the owner makes the reading print it.
- `tests.test_attempt_identity_census` itself still fails on a new unrouted site.

#### Test scenarios
- **Unit:** none: the card changes no byte, and no new test is owed.
- **Integration:** at the result commit the source command prints nothing; at `3bc4f584` it prints two lines.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round, round 1 of this package; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

The `high` agent runs natively on Claude. `standard` agents are delegated to Codex Luna, the newest release the live catalogue offers, at its strongest accepted effort, through the Claude Workflow delegated pipeline, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. No wave mixes the two, so no wave needs a second run. No card needs an operator answer before its wave is prepared.

### Guide execution wave 1 (sequential)
- **Agent 1 — Workstream A: the consumer block** — IMPL-1, IMPL-2, IMPL-3 — files: `references/review-cycle-phase-contract.py`, `tests/test_global_gate_resumption.py`, `tests/refusal_routes_review_cycle_phase_contract.py`, `tools/round_close.py`, `tools/observation_correction.py`, `tests/test_observation_targets.py`, `tests/test_round_close_2.py`, `tests/test_observation_correction.py`, `tests/refusal_routes_round_close.py`, `tests/test_consumer_chain_e2e.py`, `tests/artifact_layout.py`, `tests/test_global_gate_floor_chain_e2e.py`, `tests/test_global_gate_floor_chain_e2e_2.py` — complexity: XL — reasoning: high (resolved from standard+high; IMPL-3 pays the uplift)

Wave 1 keeps one mixed bundle: Agent 1 resolves to `high`, and IMPL-3 (`standard`) pays the uplift. IMPL-3 depends on IMPL-1 and IMPL-2, and the brief places all three in wave 1, so a dependency inside the wave shares one agent; a tier-only split would cost one more wave boundary and is not taken. The agent runs IMPL-1, then IMPL-2, then IMPL-3.

### Guide execution wave 2 (parallel; after wave 1)
- Relation forced by: dependency — the brief's order under `G-426`: the consumer pair and its cell are integrated first, declared as IMPL-3's `Blocks`; file ownership — IMPL-5 rewrites `tools/round_close.py` and `tests/test_round_close_2.py` after IMPL-2
- **Agent 2 — Workstream B: the wave driver** — IMPL-4, IMPL-8 — files: `tools/wave_driver.py`, `tests/test_wave_driver_2.py`, `impl-guide/SKILL.md`, `references/execution-cost-controls.md`, `tests/test_wave_driver.py`, `tests/test_runtime_execution_contract.py` — complexity: L — reasoning: standard
- **Agent 3 — Workstream C: the effect-branch attempt** — IMPL-5 — files: `start-impl/SKILL.md`, `tools/round_close.py`, `tools/round_evidence.py`, `tests/test_round_close_effect_branch.py`, `tests/test_round_close_2.py`, `tests/test_round_evidence.py` — complexity: M — reasoning: standard
- **Agent 4 — Workstream D: the delegated close** — IMPL-6 — files: `tools/workflow_codex.py`, `tests/test_workflow_codex.py` — complexity: S — reasoning: standard
- **Agent 5 — Workstream E: the report kit** — IMPL-7 — files: `tools/report_kit.py`, `tests/test_report_kit.py` — complexity: S — reasoning: standard

The four agents own disjoint paths; IMPL-4 and IMPL-8 share Agent 2 by file ownership (`tools/wave_driver.py`). The four relations between the agents:
- None records a measurement over another's bytes.
- None extends an artifact another creates this round.
- None moves a recorded value: `start-impl/SKILL.md` and `impl-guide/SKILL.md` change byte-neutrally, and every other path is on no family's mandatory path (`CLAUDE.md` one-liner `[]`).
- None removes anything another needs.

### Guide execution wave 3 (after wave 2)
- Relation forced by: file ownership — IMPL-9 rewrites `tools/wave_driver.py` after IMPL-4 and IMPL-8, and `tools/round_close.py`, `tools/round_evidence.py` and `tests/test_round_evidence.py` after IMPL-5
- **Agent 6 — Workstream F: the close's admission** — IMPL-9 — files: `tools/round_close.py`, `tools/wave_driver.py`, `tools/round_evidence.py`, `tests/test_round_close.py`, `tests/test_round_evidence.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_refusal_route_census.py` — complexity: M — reasoning: standard

### Guide execution wave 4 (after wave 3)
- Relation forced by: dependency — IMPL-10's cells drive IMPL-4, IMPL-6, IMPL-7, IMPL-8 and IMPL-9, and IMPL-11's drive IMPL-5; records a measurement over another card's bytes — IMPL-12 to IMPL-16 read `tools/*.py`, `references/*.py` and `tests/test_attempt_identity_census.py`, which waves 1 to 3 rewrite or must leave at target; file ownership — IMPL-10 and IMPL-11 rewrite `tests/test_consumer_chain_e2e.py` and `tests/artifact_layout.py` after IMPL-3, so they share Agent 7
- **Agent 7 — Workstream G: the chain cells** — IMPL-12, IMPL-13, IMPL-14, IMPL-15, IMPL-16, IMPL-10, IMPL-11 — files: `tests/test_consumer_chain_e2e.py`, `tests/artifact_layout.py`, `tests/test_with_run_chain_e2e.py`, `tests/test_with_run_chain_e2e_2.py`, `tests/test_effect_attempt_context_chain_e2e.py`, `tests/test_effect_attempt_context_chain_e2e_2.py` — complexity: L — reasoning: standard

Agent 7 runs the five record-only readings first, then IMPL-10, then IMPL-11; its record-only cards own no path, and no wave-4 byte is a path their readings read.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 3 | XL | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 4 | 5 | L | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 1 | M | standard | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 4 | 1 | 7 | L | standard | default | wave 3 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

The lane cells are this repository's declaration (`references/gate-depth.md`, `tools/gate_depth.py`): no gate point defaults to a shallower depth, and no recall comparison has admitted a `fast` or `wave` selection, so both read `full`.

**Worker targeted commands.** A worker runs its cards' own readings and the tests that reach or read its files, by module, class or test name, never as the whole suite:
- each card's source cells and leads, each in its own invocation;
- the card's new and changed test modules, whole, once under the default and once under `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new`, the layout-differential lane, for every test that compares lifecycle paths;
- each chain-cell test by its full name, alone in its own process, never two chain modules in one process;
- the readers its Scope names, by class or test name;
- the `CLAUDE.md` context one-liner over each scoped `*/SKILL.md` and `references/*.md`, `wc -c` over the two byte-neutral skills, `python3 tools/skill_payload_budget.py` and `python3 tools/context_budget_rerecord.py check --root .`;
- `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy`.

**Not in a worker:** the whole suite; two chain modules in one process; `python3 tools/context_budget_rerecord.py apply`, in any form; `./install.sh`; any consumer repository; a real `agy`, `claude` or `codex`; any read or write under `~/.gemini`; any push or remote call. The whole-tree gate runs everything else.

**Environment.** Run every reading from the repository root under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset, as `scripts/env.sh` sets them, and with `TMUX` and `TMUX_PANE` unset.

Runs and integration:
- **Records root.** Every `prepare` and `close-round` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex`. Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
- **Run IDs.** Wave 1 is the native run `c30-v165-w1`; waves 2, 3 and 4 are the delegated runs `c30-v165-w2`, `c30-v165-w3` and `c30-v165-w4`. Each wave is closed by `close-round N c30-v165-wN`, the last by `close-round 4 c30-v165-w4 --final`, under the integration owner `close-round` records. `close-round` takes no `--attempt-context`; this attempt is a guide's first and has none.
- **Executor flags.** A delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code`. Under another session ID it refuses `EXECUTOR_INVOCATION_MISMATCH`; the coordinator then needs a fresh executor act, or runs those agents natively at their tier.
- **The delegated integrator's corpus row** is recorded as the bare command `python3 -m unittest tests.test_lightweight_contract`, run as the whole shell command with no environment prefix: this round's closes run the 16.12.68 toolkit, whose reader IMPL-6 widens only from 16.12.69.
- **Observations.** Each `observe` names in `--target-subset` only refs still open at that observation; a ref that left is dropped, and a refusal's named list is the row to write.
- **Blocker mode** (`G-426`). Before each wave, the final close and the verifier, check whether a separate hotfix is in flight; while one is, start none of them. This package's own waves are the fix's delivery.
- **Integration.** Integrators run the whole suite: the final close's `full-gate` is the round's integrated whole-tree run, once, at the round's final integration commit, with the layout-differential lane included, under the host gate lock on a quiet host, with `/usr/local/opt/node@22/bin` first on `PATH`. A test one card's change breaks in a module another agent owns is named and repaired by the integration owner under a declared `--integration-path`.
- **No context re-record.** The final close's `context` step prints `context budget: apply OK; 0 files changed`. Anything else is a deviation, re-recorded by the two-pass route `start-impl/SKILL.md` `### Step 4` states before the whole-tree gate.
- **Final readings.** `close-round --final` runs every card's source cells and leads L3, L10, L11 and L12 in its clean clone.
- **Report kit.** Run `round_close.py report-kit` at the round's final integration commit, with `--output-dir /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/report-kit-v165` and every run directory.
- **Before the verifier.** With no wave, gate or protected owner in flight, the protected verifier launches with explicit model and effort after `protected_runtime_record.py --preflight` reads `ready`. Besides the cards' readings, it runs, read-only and in its own scratch clones, IMPL-12 to IMPL-16's source commands at `3bc4f584c0a46eeb39446e148fc550ffb1375cb6`, their negative controls off target. Its `IV-` rows carry `Class:` and the `First found by:` clause.
- **Release step.** Under `G-162`, the coordinator releases 16.12.69 once, after every card is verified.
- **Closing outcome.** At the closing verification-chain head, each root is accounted for in a fresh session, v165 first and v164 second, against that one head; Business-verify then reads the Goal doc's BC-1 to BC-8.

## Handoff
- Source: `docs/audits/pragmatic-review-report-v165.md`, `docs/audits/pragmatic-review-report-v164.md`
- Scope: `docs/audits/pragmatic-review-report-v165.md#CR-01`, `docs/audits/pragmatic-review-report-v165.md#CR-02`, `docs/audits/pragmatic-review-report-v165.md#CR-03`, `docs/audits/pragmatic-review-report-v165.md#CR-04`, `docs/audits/pragmatic-review-report-v165.md#CR-05`, `docs/audits/pragmatic-review-report-v165.md#CR-06`, `docs/audits/pragmatic-review-report-v164.md#CR-01`, `docs/audits/pragmatic-review-report-v164.md#CR-02`, `docs/audits/pragmatic-review-report-v164.md#CR-03`, `docs/audits/pragmatic-review-report-v164.md#CR-04`, `docs/audits/pragmatic-review-report-v164.md#CR-05`, `docs/audits/pragmatic-review-report-v164.md#CR-06`, `docs/audits/pragmatic-review-report-v164.md#CR-07`
- State: `planned`
- Evidence: `uncommitted`; planned at `ee56e78ec2601b5c141555e3481313f58021a66c`, where every planning reading ran. Its staged gate and plan admission ran in a shared clone of it
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1110.md`
