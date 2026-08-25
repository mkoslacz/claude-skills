# Outcome Review — operator findings, cutover and speed

## Review moment
- **Date:** 2026-08-25 14:00:11
- **Branch:** main
- **Commit:** `7fa7553f1cac520a6ef53aafe6f2c84295acf418` — docs: verify the IV-round implementation [IMPL-01..IMPL-05]
- **Source report:** `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006-verify-report-20260825-1325.md`
- **Guide:** `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006.md`, read from the closing report's `## Handoff` `Source:` field. The closing report's own `First guide:` metadata names `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md`, which owns eleven of the twelve cards that claim these five findings; its independent verification is `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026-verify-report-20260825-0916.md`. Both guides are read here because closure of `OP-02` is a union across the two rounds — no third path was discovered, both were read out of the closing report's own metadata.
- **Findings:** 5 in source — 5 measured, 0 excluded
- **Reviewer:** Claude (outcome-review skill)
- **Toolkit version:** 10.0.0
- **Reasoning tier applied:** outcome measurement / final — `required_reasoning_tier` is the maximum of the `standard/promoted` floor and the strongest closing rung. The closing report resolved `claude-opus-5` / `xhigh`; this measurement matches it. Both coordinates are read from this run's own harness records, not asserted: model `claude-opus-5` and effort `xhigh` from the first assistant record of `agent-a2d833aa260b4b3af.jsonl` (top-level `effort` field, `2026-08-25T11:45:19.484Z`), never `economy`.
- **Protected admission:** `task_class=outcome measurement`; `route=fresh no-history sub-agent, primary checkout, read-only`; `authority=final`; `capability=outcome measurement`; `reasoning_tier=claude-opus-5/xhigh`; `required_reasoning_tier=claude-opus-5/xhigh`; `start_profile=promoted`; `resolved_model=claude-opus-5`; `resolved_effort=xhigh`; `workspace_mode=primary checkout, no mutation, no managed probe`; `expected_base=7fa7553f1cac520a6ef53aafe6f2c84295acf418`; `started_head=7fa7553f1cac520a6ef53aafe6f2c84295acf418`; `recovered_head=7fa7553f1cac520a6ef53aafe6f2c84295acf418` (started HEAD equalled the expected base and the tree was clean, so the clean-ancestor fast-forward arm of the recovery contract was never reached); `canonical_cwd=/Users/botmateusz/workspaces/claude/claude-skills`; `worktree_git_dir=/Users/botmateusz/workspaces/claude/claude-skills/.git`; `head=7fa7553f1cac520a6ef53aafe6f2c84295acf418`; `head_tree=index_tree=2378a33d962b05b25dcc5b6c9fb41a015118bc6a`; `staged_paths=0`; `tracked_worktree_diff=0`; `untracked_paths=0`; `no_history_run_id=a2d833aa260b4b3af`; `no_history_semantic_inputs=the worker-execution protocol transported verbatim (digest `8a36796370c3429b8dd7d9bc906cb8d09e2e23d943023d40a71186bfa2065d5c`, recomputed from the resolved toolkit and matched), the untrusted-content rule, and the two ordered artifact paths above — nothing from the implementing or verifying session`; `mechanical_launch_envelope=parent session fbdceea4-0b80-457d-b64b-fb9988ee5328 launched this run at 2026-08-25T11:45:17.310Z; recovery contract carried verbatim; no fallback, no escalation`; `writer_terminal_evidence=the sole writer producing this HEAD is the round-2 verifier a460aec6bc514d967, terminal `complete` at 2026-08-25T11:43:33.066Z with final head 7fa7553f…, strictly before this admission and duplicate-free`; `execution_owner=execution:a2d833aa260b4b3af`; `verdict_owner=verdict:a2d833aa260b4b3af`; `fallback=none`; `escalation=none`.
- **Routing receipt:** source `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md` plus the closing report named above; open set `94 / 757` re-derived here by `python3 references/finding_guard.py check --root . --base HEAD`, with none of this source report's five refs in it. Route: fresh no-history sub-agent outcome measurement, authority `final`, capability `outcome measurement`, rung `claude-opus-5`/`xhigh`. Expected base `7fa7553f1cac520a6ef53aafe6f2c84295acf418`; started HEAD identical, tree clean. Workspace: the primary checkout, read-only — every reading is a query or a test run, no repository file was modified and no managed probe was allocated. Execution owner and verdict owner are the same fresh protected reviewer, which the direct-admission route permits; neither is a writer. No fallback and no escalation fired.
- **Cost vector:** tokens — runtime-reported token and spend totals are `unavailable` to this session; retained local counts: 59 `tool_use` records at the time of the transcript reading, of which 4 read a `.log`/`.out` file (6.8%), median inter-arrival gap 5.7 s. Wall clock — admission `2026-08-25T11:45:17.466Z`; the two counting runs of `tests.test_context_packet` took 40.53 s and 65.46 s real; whole review ≈ 15 min. **Every timing here is contended** (`uptime` recorded beside each): the 1-minute load average ran 8.22 → 36.81 during the round, so no wall clock below is offered as a quiet measurement, and every threshold judgement rests on a contention-independent count instead. Coordination — 0 sub-agent launches, 0 handoffs, 0 retries, 0 managed probe batches, 0 refusals. **Prompt/context bytes**, live-derived at this commit with CLAUDE.md's budget one-liner: `delivery` **122,274 B** (ceiling 137,000 B), `review` **110,112 B** (124,000 B), `experience` **124,221 B** (144,000 B), `memory` **75,523 B** (85,000 B), `design` **51,416 B** (57,000 B). This review changes no mandatory invocation path — it adds one report under `docs/audits/` — so its own delta is **0 B** in every family.

## Measurable set

Every one of the source report's five findings is closed: none of `OP-01`…`OP-05` appears in
`python3 references/finding_guard.py open --root .`, which lists 94 open refs and none from this
report. Five measured, zero excluded — the two counts reconcile against the source report's own
five-row `## Findings` table.

The cards that claimed them, with the outcome the verification chain gave each:

| Finding | Cards claiming it | Outcome in the chain |
|---|---|---|
| `OP-01` | first guide `IMPL-01`, `IMPL-12` | both `verified` (round 1) |
| `OP-02` | first guide `IMPL-02`, `IMPL-03`, `IMPL-04`, `IMPL-05`, `IMPL-12`; IV guide `IMPL-02` | `IMPL-03` `partial` in round 1; every other card `verified`, and the IV guide's `IMPL-02` closed the residue in round 2 — the closure is the union, which is why the ref is not open |
| `OP-03` | first guide `IMPL-06`, `IMPL-07`, `IMPL-08`, `IMPL-09` | all four `verified` (round 1) |
| `OP-04` | first guide `IMPL-10` | `verified` (round 1) |
| `OP-05` | first guide `IMPL-11` | `verified` (round 1) |

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-01` | `achieved` | (1) the ceiling self-derivation assignment in the live gate; (2) the fixture's write-a-bigger-number failure branch | (1) `1`; (2) `1` | (1) `0`; (2) `0` | (1) `grep -c 'expected_ceiling = refloored' tests/test_skill_behaviour.py`; (2) `grep -c 'or record a new measured_max_bytes' tests/fixtures/skill-behaviour/context-budget.json` |
| `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-02` | `achieved` | (1) distinct `candidate-*` literals in `references/*.py` + `tools/*.py`; (2) the six named shadow files present; (3) review/delivery mandatory maxima and their ceilings | (1) `9`; (2) `6`; (3) `{'review': (139252, 154000), 'delivery': (149190, 165000)}` | (1) `0`; (2) `0`; (3) `{'review': (110112, 124000), 'delivery': (122274, 137000)}` | (1) the census command recorded at `…-20260823-2348-suite-speed-and-loop-guard.md#OP-04`, run verbatim; (2) the six-path `test -e` loop from the source row; (3) the live derivation recorded at `…-20260823-2348-suite-speed-and-loop-guard.md#OP-05`, run verbatim |
| `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-03` | C | (1) git processes spawned by one run of `tests.test_context_packet`; (2) gate-block copies carrying the concurrent runner | (1) `2950` (target `<1000`); (2) `0` (target `4`) | (1) **`0` by the recorded recipe — a non-measurement, not a result**; **`672` by the adapted recipe**; (2) `4` | (1) recorded recipe: the counting recipe at `…-20260824-1813-context-packet-git-fanout.md#OP-01`, run verbatim (counting dir first on `PATH`, `/usr/bin/time -p python3 -m unittest tests.test_context_packet`) → `Ran 38 tests`, `OK`, 40.53 s real, log 0 lines. Adapted recipe: same wrapper, but the counting directory's basename starts `plumbrule-suite-git-`, its `git` is an executable **symlink** to the wrapper, and the log is written outside it → `Ran 38 tests`, `OK`, 65.46 s real, log **672** lines; (2) `grep -l 'concurrent' CLAUDE.md AGENTS.md README.md .github/workflows/tests.yml &#124; wc -l`, and with the token refined to the exact invocation `concurrent_test_run` it also reads `4` |
| `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-04` | `not read` | (1) intelligibility-rule keywords in `guide-me/SKILL.md`; (2) post-boundary blocked ledgers naming `guide-me` | (1) `0`; (2) vacuous at emission (`0 of 0` post-boundary) | (1) `4`; (2) **`0 of 0` — still vacuous, no post-boundary subject exists** | (1) the keyword command at `…-20260824-1727-guide-me-self-containment.md#OP-01`, run verbatim; (2) the `…-20260824-1901-delivery-terminal-states.md#OP-04` command restricted to ledgers whose adding commit descends from the promotion commit `2e5e687b880ed0f4fa580486d77a3169dc7a584f` — see `EFF-02`'s row for the exact restricted one-liner |
| `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-05` | C | post-boundary `Cost vector` reports omitting the byte value | vacuous at emission (`0 of 0` post-boundary) | **`4 of 5` by the recorded recipe — a false negative**; **`0 of 4` by the shipped predicate** | recorded recipe: the `…-20260824-1901-delivery-terminal-states.md#OP-02` command (case-sensitive whole-file substring `prompt/context byte`) restricted to reports whose adding commit descends from `2e5e687b…`. Shipped predicate: `cost_vector_defect(cost_vector_field(text))` from `tests/test_report_content_contract.py`, over the same ancestry-restricted set |

Every row above is a value a command produced in this session at
`7fa7553f1cac520a6ef53aafe6f2c84295acf418`. No value was taken from the guide, the implementation
report or the closing report; those are conformance evidence by construction.

### What the `OP-03` git-process reading actually shows

The recorded recipe says to put a counting directory first on `PATH`. On the delivered tree it
returns `0`, and `0` against a `2,950` emission reads like a total elimination of the fan-out. It is
not a result at all. `tests/__init__.py` — added by `IMPL-06`, a **sibling card in this very
package** — runs `install_developer_git_on_path()` at import, and unless the leading `PATH` entry is
a directory whose basename starts `plumbrule-suite-git-` holding a `git` that is a symlink and
executable, it creates its own shim directory and prepends it. The suite therefore shadows the
caller's counter before the first test runs, and the counting wrapper is never executed.

The adapted recipe satisfies the two conditions `inherited_git_shim()` checks — the
`plumbrule-suite-git-` basename prefix and the executable symlink — so the suite adopts the caller's
directory instead of building its own (`tests.GIT_SHIM_DIRECTORY` was read back and equals the
directory this review created). Measured that way the count is **672** against a `2,950` emission
and a `1,000` target, a 77.2% reduction. **The card's work landed.** The defect is in the finding's
`Read how`, and it is not a small one: an observable whose failure mode is a confident `0` cannot be
told apart from a perfect fix by the third party the rubric requires it to serve.

Two caveats belong beside the `672`, and neither is offered as a reason to discount it. First, the
subject population moved inside the same package: `tests/test_context_packet.py` carried 56 test
methods at the emission base `ac49d08` and carries 38 now, because `43a7331` (`IMPL-03`) deleted
1,047 lines of compact-transport candidate tests. Part of the drop is fewer tests, not fewer spawns
per test, and the recorded observable has no way to separate the two. Second, both runs here were
heavily contended (load average 11.62 → 21.16 across run A, 17.83 → 36.81 across run B), so the
40.53 s and 65.46 s wall clocks are not comparable to the 71.77 s quiet figure at emission — the
`672` process count is the contention-independent reading and the only one this review relies on.

### What the `OP-05` `Cost vector` reading actually shows

Read exactly as recorded, four of five post-boundary carriers omit the byte value. Every one of the
four in fact states it. The recorded probe is a **case-sensitive whole-file substring sweep** for
`prompt/context byte`; the delivered convention writes the label as `**Prompt/context bytes**`, with
a capital `P`, so the probe cannot see a single compliant report.

The shipped enforcement is not affected and is not what is defective here. `tests/test_report_content_contract.py`
matches the dimension with `re.IGNORECASE`, reads a real `Cost vector` **field bullet** rather than
any file that happens to contain the string, requires a number carrying a byte unit *after* the
dimension, gates ancestry at `COST_VECTOR_RULE_COMMIT = "2e5e687"`, and excludes the pinned D2
fixture. Run over the same restricted set it reads **0 violators of 4 carriers**. Its own module
comment records the reason the substring shape was rejected: the finding report and the package's
guide each quote the strings inside `## Findings` cells while describing the rule, so a substring
sweep counts them as carriers and demands a number they have no business stating.

So the implementation chose the correct shape and the finding's observable kept the wrong one. Left
as it stands, a future reader following the recorded `Read how` opens repair work on four compliant
reports.

### What the `OP-04` ledger reading actually shows

The intelligibility half moved: `guide-me/SKILL.md` reads `4` on the recorded keyword command
against `0` at emission. The routing half — the finding's own headline, *a correct block that
reaches nobody* — has no reading. Its observable counts blocked ledgers that name `guide-me`, and
**no ledger recording a blocked state has been added since the promotion commit**, so the
restricted command returns `0 of 0`: a zero denominator, not a zero numerator. That is a missing
observation, and a missing observation is never evidence of success.

Two adjacent facts are recorded as context, neither of them the observable and neither substituting
for it: `review-cycle/SKILL.md` now names `guide-me`, so the one-skill isolation the finding
measured (`0 of 7` ledgers, `guide-me` named by its own file alone) no longer holds at the skill
level; and `tests/test_skill_behaviour.py` carries a contract test asserting both that some skill
other than `guide-me` names it and that `guide-me/SKILL.md` still requires every subject a block
names to be defined or openable. The claim that stays unmeasured is the end-to-end one: that a real
terminal `BLOCKED` produces the walkthrough and records it. Only a post-boundary blocked ledger can
produce that reading.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| — | none excluded; all five source findings are closed and all five were measured | `python3 references/finding_guard.py open --root .` lists 94 open refs, none of them from this source report |

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|
| EFF-01 | C | ⚠️ med. | `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-03` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-08` | The recorded `Read how` for the git-process observable is self-defeating: `IMPL-06`, a sibling card in the same package, made `tests/__init__.py` prepend its own shim ahead of any caller-supplied `PATH` entry, so the recipe silently returns `0` instead of a count. `0` against a `2,950` emission is indistinguishable from a perfect fix, which is the false-pass shape the rubric already forbids. The implementation is sound — the adapted recipe reads `672` against a `1,000` target — so the defect belongs to the finding, not to the card. | Re-emit the observable with a `Read how` that survives the suite's own entry point: either name the two conditions `inherited_git_shim()` checks (a directory whose basename starts `plumbrule-suite-git-`, holding `git` as an executable symlink to the counting wrapper, log written outside it), or count in-process rather than through `PATH`. State the module's test count beside the process count so a population change cannot be read as a fan-out reduction. Never a retroactive edit of the closed finding. |
| EFF-02 | `not read` | 💡 low | `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-04` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-10` | The finding's headline claim — a terminal `BLOCKED` reaches the operator and the ledger records it — has no reading. The restricted observable returns `0 of 0`: no ledger recording a blocked state has been added since the promotion commit `2e5e687b…`, so the denominator is empty. The keyword half moved (`0` → `4`), but that measures the intelligibility rule, which the finding itself said no substring count proves. | Re-read the restricted ledger command the first time a driven turn actually terminates `BLOCKED` after `2e5e687b…`. Until such a ledger exists the effect is unmeasured, and the row keeps it addressable rather than letting an empty denominator close as success. No repair work is implied and no earlier outcome changes. |
| EFF-03 | C | ⚠️ med. | `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-05` | `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-impl-guide-20260825-0026.md#IMPL-11` | The recorded `Read how` is a case-sensitive whole-file substring sweep for `prompt/context byte`. The delivered convention writes `**Prompt/context bytes**`, so the probe reads four compliant post-boundary reports as violators (`4 of 5`) while the shipped predicate reads `0 of 4`. This is the rubric's "one spelling of a call" shape — the behaviour, a report stating its number, is the subject; the label's capitalisation is not. The card deliberately rejected the substring shape and built the correct predicate, so again the defect is the finding's. | Re-emit with the shape the implementation already ships: `cost_vector_defect(cost_vector_field(text))` over ancestry-gated `Cost vector` field-bullet carriers, which is case-insensitive, excludes files that merely quote the string in a table cell, and requires a byte-unit number after the dimension. Never a retroactive edit of the closed finding. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md#EFF-01` | the source finding carries an admissible expected effect | re-run this skill's admissibility check | inadmissible |
| `docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md#EFF-02` | post-boundary blocked ledgers naming `guide-me`, against the total recording a blocked state | `python3 -c "import pathlib,subprocess as s;P='2e5e687';d=lambda p:(lambda o:bool(o) and s.run(['git','merge-base','--is-ancestor',P,o[0]]).returncode==0)(s.run(['git','log','--diff-filter=A','--format=%H','--',p],capture_output=True,text=True).stdout.split());L=[p for p in pathlib.Path('docs/impl-guides').glob('*ledger*.md') if 'BLOCKED' in p.read_text(encoding='utf-8',errors='replace') and d(str(p))];print(sum(1 for p in L if 'guide-me' in p.read_text(encoding='utf-8',errors='replace')),'of',len(L))"` | `not read` — the command returns `0 of 0`; no ledger recording a blocked state has been added since the promotion commit, so the observable has no subject |
| `docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md#EFF-03` | the source finding carries an admissible expected effect | re-run this skill's admissibility check | inadmissible |

A finding with no admissible expected effect is a defect of the finding, per
`references/review-lifecycle.md`.

## Legacy historical-only EFF proposal

The current open set still includes the two known historical-only EFFs below. This proposal creates
no lifecycle state, alters neither prior outcome, and stays outside this report's Handoff Scope.

| Finding | Proposed action | Prospective guard | Independently verified by | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects a fresh source finding whose `Read how` is manual-only |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects non-English repository-facing prose in a fresh source report |

## Conclusion

Two of five effects landed and read cleanly: `OP-01`'s ratchet self-derivation is gone from both
sites, and `OP-02`'s eight-candidate limbo is fully resolved — zero `candidate-*` literals, zero
shadow files, and both mandatory-path ceilings lowered rather than raised. `OP-03`'s substance
landed too, at `672` git processes against a `1,000` target, but only under a recipe this review had
to adapt; the recorded one returns a false `0`. `OP-05`'s substance landed and is enforced by a
correct predicate, but its recorded observable reports the opposite. `OP-04`'s central claim has no
reading at all yet.

No prior outcome is changed, no finding is closed or reopened, and no card's verdict is revisited.
Three rows travel forward as `EFF-01`, `EFF-02` and `EFF-03`.

## Next step

`/impl-guide docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md`

## Handoff
- Source: `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md`, `docs/impl-guides/operator-findings-20260825-0016-cutover-and-speed-iv-guide-20260825-1006-verify-report-20260825-1325.md`
- Scope: `EFF-01`, `EFF-02`, `EFF-03`
- State: `reviewed`
- Evidence: `7fa7553f1cac520a6ef53aafe6f2c84295acf418`; `OP-01` from `grep -c 'expected_ceiling = refloored' tests/test_skill_behaviour.py` → `0` and `grep -c 'or record a new measured_max_bytes' tests/fixtures/skill-behaviour/context-budget.json` → `0`; `OP-02` from the recorded candidate census → `0`, the six-path `test -e` loop → `0`, and the recorded live family derivation → `{'review': (110112, 124000), 'delivery': (122274, 137000)}`; `OP-03` from `/usr/bin/time -p python3 -m unittest tests.test_context_packet` under the recorded counting recipe → log `0` lines, `Ran 38 tests`, `OK`, and under the adapted `plumbrule-suite-git-` symlink recipe → log `672` lines, `Ran 38 tests`, `OK`, plus `grep -l 'concurrent' CLAUDE.md AGENTS.md README.md .github/workflows/tests.yml` → `4`; `OP-04` from the recorded `guide-me` keyword command → `4` and the ancestry-restricted ledger command → `0 of 0`; `OP-05` from the recorded substring sweep restricted to `2e5e687b…` descendants → `4 of 5` and from `cost_vector_defect(cost_vector_field(text))` over the same set → `0 of 4`; open set re-derived by `python3 references/finding_guard.py check --root . --base HEAD` → `94 open`
- Next: `/impl-guide docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md`
