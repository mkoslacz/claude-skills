# Outcome Review — outcome review, cutover and speed

## Review moment
- **Date:** 2026-08-25 17:42:00
- **Branch:** main
- **Commit:** `6a21d80382b2c12bb2110d2a0edc3dc4d3f62f4a` — docs: verify the EFF repair round independently [IMPL-01..IMPL-04]
- **Source report:** `docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md`
- **Closing report:** `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535-verify-report-20260825-1701.md`
- **Second argument as briefed, and why it is not the closing report:** the launching brief named `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535-impl-report-20260825-1609.md`. An implementation report closes nothing — only an independent verification may, per `references/review-lifecycle.md`. That verification landed at `6a21d80` at 17:30:03, **41 seconds before this run's first record**, so the brief was composed while it did not yet exist. Both were read: the implementation report for the card-to-finding mapping and for nothing else, the verification report for the outcomes that constitute closure. No value in this report comes from either.
- **Guide:** `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md`, read from the closing report's `## Handoff` `Source:` field. It carries four cards; `IMPL-04` claims a finding of a different source report and is not in scope here.
- **Findings:** 3 in source — 3 measured, 0 excluded
- **Reviewer:** Claude (outcome-review skill)
- **Toolkit version:** 10.0.0
- **Reasoning tier applied:** outcome measurement / final — `required_reasoning_tier` is the maximum of the `standard/promoted` floor and the strongest closing rung. The closing verification resolved `claude-opus-5` / `xhigh`; this measurement matches it. Both coordinates are read from this run's own harness record, not asserted: model `claude-opus-5` and top-level `effort` `xhigh` from the first assistant record of `agent-ada57378226ee0ca3.jsonl` at `2026-08-25T15:30:47.552Z`, never `economy`.
- **Protected admission:** `task_class=outcome measurement`; `route=fresh no-history sub-agent, primary checkout, read-only`; `authority=final`; `capability=outcome measurement`; `reasoning_tier=claude-opus-5/xhigh`; `required_reasoning_tier=claude-opus-5/xhigh`; `start_profile=promoted`; `resolved_model=claude-opus-5`; `resolved_effort=xhigh`; `workspace_mode=primary checkout, no mutation, no managed probe`; `expected_base=882508dab416c43ccc76686bfa3bd348bf3d8357` **as briefed, and stale — see the deviation note below**; `started_head=6a21d80382b2c12bb2110d2a0edc3dc4d3f62f4a`; `recovered_head=6a21d80382b2c12bb2110d2a0edc3dc4d3f62f4a` (no recovery arm was reached: the tree was clean and the briefed base is a strict **ancestor** of the started HEAD, not the other way round, so `git merge --ff-only` had nothing to do); `canonical_cwd=/Users/botmateusz/workspaces/claude/claude-skills`; `worktree_git_dir=/Users/botmateusz/workspaces/claude/claude-skills/.git`; `head=6a21d80382b2c12bb2110d2a0edc3dc4d3f62f4a`; `head_tree=index_tree=55829f6dc2d7795f0c1f9f1ab8270a68809f13a3`; `staged_paths=0`; `tracked_worktree_diff=0`; `untracked_paths=0`; `no_history_run_id=ada57378226ee0ca3`; `no_history_semantic_inputs=the worker-execution protocol transported verbatim (digest `8a36796370c3429b8dd7d9bc906cb8d09e2e23d943023d40a71186bfa2065d5c`, recomputed from the resolved toolkit and matched byte-for-byte), the untrusted-content rule, and the two ordered artifact paths of the brief — nothing from the implementing or verifying session`; `mechanical_launch_envelope=parent session fbdceea4-0b80-457d-b64b-fb9988ee5328; this run's first record 2026-08-25T15:30:44.924Z; recovery contract carried verbatim; no fallback, no escalation`; `writer_terminal_evidence=the sole writer producing this HEAD is the round-3 verifier, harness run `ac292891e7e96ba6d`, whose last transcript record at 2026-08-25T15:30:44.853Z announces final head 6a21d80… — strictly 71 ms before this run's own first record at 15:30:44.924Z, terminal and duplicate-free; no other writer is admitted`; `execution_owner=execution:ada57378226ee0ca3`; `verdict_owner=verdict:ada57378226ee0ca3`; `fallback=none`; `escalation=none`.
- **Admission deviation, stated rather than concealed:** the contract requires `head == expected_base`. It does not hold here, and the inequality is one commit in the **forward** direction: `882508da…` is a proven ancestor of `6a21d80…` (`git merge-base --is-ancestor` exits 0 that way and non-zero the other), the tree is clean, and the single intervening commit is the closing verification report this review exists to measure. **The reading I took is the terminal writer's own final head.** Measuring at the briefed base instead would place this run before the verification existed, leaving all three source findings open and the whole run a vacuous deferral — a worse artifact produced by obeying a value that was already stale when it was written. Nothing was reset, fast-forwarded or rewritten to reach this state; the checkout was already here.
- **Routing receipt:** source `docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md` plus the closing verification report named above; open set `94 / 761` re-derived here by `python3 references/finding_guard.py open --root .`, with none of this source report's three refs in it. Route: fresh no-history sub-agent outcome measurement, authority `final`, capability `outcome measurement`, rung `claude-opus-5`/`xhigh`. Briefed base `882508da…`; started HEAD `6a21d80…` and clean, per the deviation note. Workspace: the primary checkout, read-only — every reading is a query or a test run; no repository file was created, modified or deleted before this report, and no managed worktree was allocated. Execution owner and verdict owner are the same fresh protected reviewer, which the direct-admission route permits; neither is a writer. No fallback and no escalation fired.
- **Cost vector:** tokens — runtime-reported and read from this run's own transcript: input 190, cache-creation 287,150, cache-read 11,017,465, output 30,986 at the time of the reading. Money `unavailable` to this session; never estimated. Wall clock — first record `2026-08-25T15:30:44.924Z`; the two census runs took 31.56 s and 23.72 s real; whole review ≈ 12 min. **Every timing here is contended** (`uptime` recorded beside each): the 1-minute load average ran 8.51 → 21.04 during the round, so no wall clock is offered as a quiet measurement and no judgement below rests on one — the process counts, exit codes and set sizes are contention-independent by construction. Coordination — 0 sub-agent launches, 0 handoffs, 0 retries, 0 managed probe batches, 0 refusals, 47 local `tool_use` records of which 9 (19.1%) read a log or scratch file. **Prompt/context bytes** of every family, live-derived at this commit with the CLAUDE.md budget one-liner: `delivery` **122,274 B** (ceiling 137,000 B, headroom 14,726 B), `review` **110,112 B** (124,000 B, 13,888 B), `experience` **124,221 B** (144,000 B, 19,779 B), `memory` **75,523 B** (85,000 B, 9,477 B), `design` **51,416 B** (57,000 B, 5,584 B). This review changes no mandatory invocation path — it adds one report under `docs/audits/` — so its own delta is **0 B** in every family.

## Measurable set

All three of the source report's findings are closed: none of `EFF-01`, `EFF-02`, `EFF-03` appears in
`python3 references/finding_guard.py open --root .`, which lists 94 open refs and none from this
report. Three measured, zero excluded — the counts reconcile against the source report's own
three-row `## Findings` table.

| Source finding | Card claiming it | Outcome in the closing verification |
|---|---|---|
| `EFF-01` (the git-process observable) | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-02` | `verified` |
| `EFF-02` (the blocked-ledger observable) | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-01` | `verified` |
| `EFF-03` (the cost-receipt observable) | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-03` | `verified` |

### How the two class-C rows were read

`EFF-01` and `EFF-03` are class-C rows, and the skill fixes their expected-effect shape exactly:
`Observable:` the source finding carries an admissible expected effect; `Read how:` re-run this
skill's admissibility check; `Value at emission:` inadmissible. The literal subjects — the `OP-03`
and `OP-05` rows of `docs/audits/operator-findings-20260825-0016-cutover-and-speed.md` — are
committed lifecycle artifacts and can never change; `git log` on that file shows exactly one commit,
`2e5e687`, and on the source report exactly one, `729f301`. Read literally, therefore, no repair
could ever move either row and the mandated class-C shape would itself be inadmissible for want of a
mutable locus.

That is not the reading. Class C's own recommendation is *"re-emission with an admissible expected
effect"*, so the observable asks whether **an admissible expected effect for that finding's
observable now exists somewhere mutable** — not whether an immutable row was edited. Both rows are
measured that way, and both re-emissions are named in the guide: `tools/git_spawn_census.py` for the
git-process observable, `cost_vector_reading()` for the cost-receipt one. The immutable rows are
retained below only as baseline.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md#EFF-01` | `achieved` | the source finding carries an admissible expected effect for the git-process observable | inadmissible — the recorded `PATH` recipe returns a false `0` indistinguishable from a perfect fix | **admissible** — `tools/git_spawn_census.py` reports `git processes: 672 / tests run: 38`, exit 0, and refuses rather than returning an unmeasured zero on all four uncounted paths | re-run this skill's admissibility check against the re-emitted reading: `python3 tools/git_spawn_census.py` and the four refusal probes recorded below |
| `docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md#EFF-02` | `not read` | post-boundary blocked ledgers naming `guide-me`, against the total recording a blocked state | `not read` — the command returned `0 of 0`, an empty denominator | `not read` — the command returns **`0 of 1`**, and the single denominator member was added at `0f13e60` (2026-08-25 14:41:45), which **predates** the `IMPL-01` fix commit `db974b2`. Gated at that fix commit the reading is **`0 of 0`**: still no post-fix subject | the recorded command from the source row, run verbatim, plus the same command gated at `db974b2` — the exact two-boundary form is the `Read how` of `EFF-01` below |
| `docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md#EFF-03` | `achieved` | the source finding carries an admissible expected effect for the cost-receipt observable | inadmissible — a case-sensitive whole-file substring sweep that misreads compliant reports as violators | **admissible** — the published `COST_VECTOR_READING_COMMAND` prints ``0 of 8 post-boundary `Cost vector` carrier(s) state no prompt/context byte number``, exit 0, while the recorded sweep now reads **`5 of 9`** with five confirmed false positives | re-run this skill's admissibility check against the re-emitted reading: `python3 -c "import sys; sys.path.insert(0, '.'); from tests.test_report_content_contract import cost_vector_reading; print(cost_vector_reading())"`, with the recorded sweep re-run beside it as baseline |

Every value above is one a command produced in this session at
`6a21d80382b2c12bb2110d2a0edc3dc4d3f62f4a`. No value was taken from the guide, the implementation
report or the closing verification report; those are conformance evidence by construction. The two
`achieved` rows carry nothing forward, which is the contract for that class and not an omission; the
`not read` row emits `EFF-01` below.

### What the re-emitted git-process reading actually shows

`python3 tools/git_spawn_census.py --json --quiet` returns
`{"git_processes": 672, "max_processes": 1000, "measured": true, "modules": ["tests.test_context_packet"], "schema_version": 1, "subprocess_spawns": 673, "tests_run": 38, "within_target": true}`,
exit 0, 31.56 s real at load 8.51 → 9.85. The emission was 2,950 against a target of 1,000, so the
reading is in the emission's units and inside the target, with the module's test count beside it as
the source recommendation demanded.

Three independent measurements now agree on **672** exactly: the source review's adapted `PATH`
recipe under load 17.83 → 36.81, the closing verification's re-run, and this one at load 8.51. Two
of the three use a different mechanism from the third, and the count did not move across a fourfold
swing in host load. That is what an observable counting only its own interpreter's spawns should
look like, and it is the property the displaced `PATH` recipe never had.

**The defect the finding was about is closed, and I attacked it directly rather than taking the
claim.** Four ways to produce an uncounted run were constructed here, two of them from modules
written outside the repository tree, and every one exits `2` with `measured: false` and a sentence
naming which state it refused:

- an unloadable module — `the census could not load tests.no_such_module_at_all: ModuleNotFoundError…`;
- an importable module that spawns nothing — `the counter observed no spawn of any program … either the counter was displaced inside the measured window or the module spawns nothing at all`;
- an importable module collecting no tests — `collected no tests, so the run counted nothing; an uncounted run is an error, not a zero`;
- a module that spawns git and then fails — `a run that stops early spawns an unrepresentative number of processes, so there is no comparable count to report`.

There is no input under which this reading reports a `0` it did not watch being produced, which is
precisely the false-pass shape that made the original observable inadmissible.

Two further admissibility properties were checked rather than assumed. Run from a **foreign working
directory** — the scratchpad, outside the repository — the same reading prints `git processes: 672 /
tests run: 38`, exit 0, because the module derives its repository root from its own file. And the
closed finding is **discoverable from the reading**: the module's docstring names
`docs/audits/operator-findings-20260825-0016-cutover-and-speed.md#OP-03` in full, so a third party
who lands on the immutable row can grep their way to the live one. Against the rubric's four
forbidden shapes it is clean: no absolute line range, no single spelling of a call (it patches the
`Popen` construction seam, which `run`, `check_output`, `check_call`, `call` and a direct `Popen`
all reach whatever name they were imported under, and it documents the seam's boundary instead of
hiding it), no whole-graph count, no literal table separator.

### What the re-emitted cost-receipt reading actually shows

The published command runs verbatim and prints ``0 of 8 post-boundary `Cost vector` carrier(s) state
no prompt/context byte number``, exit 0. The denominator has grown from the 6 the implementation
recorded and the 7 the verification recorded, because each round adds carriers; the numerator has
stayed 0. A denominator that grows while the numerator does not is the shape a corpus rule in force
should have.

The defective recipe is not merely superseded, it is **still wrong and getting worse**. Re-run today
with the same ancestry restriction the source review used, the case-sensitive whole-file sweep for
`prompt/context byte` reads **`5 of 9`** — up from the `4 of 5` recorded at emission — and names five
reports as violators. Two were opened here and both state the figure, under the label
`Prompt/context bytes`, which the singular case-sensitive substring cannot see. Unrestricted, the
same sweep reads `22 of 27`. Anyone following the immutable row would open repair work on five
compliant artifacts.

Against the rubric the re-emission is admissible: one documented command a third party runs without
reading any prose, a value in `N of M` form directly comparable to the emission's, a mutable locus in
`tests/test_report_content_contract.py`, and none of the four forbidden shapes — it is
case-insensitive by construction, so it pins a behaviour rather than one spelling; it counts field
**carriers** rather than every file containing a string, so a report quoting the dimension in a table
cell is not a subject; and it returns `unavailable`, never `0`, when the corpus cannot be derived,
which keeps "nothing counted" and "nothing defective" apart. One small observation, not a finding:
the module's own back-reference to the closed finding is elided as ``…-0016-cutover-and-speed-20260825-1400.md``,
so it is greppable by its distinctive tail but not by the full path the census module spells out.

### What the ledger reading actually shows, and why it cannot move yet

The recorded command returns **`0 of 1`**. At emission it returned `0 of 0`, so the denominator moved
and the numerator did not — and the denominator's movement is not evidence of anything. Its single
member is `docs/impl-guides/review-cycle-delivery-20260825-0023-ledger-20260825-1433.md`, added by
`0f13e60` at 2026-08-25 14:41:45. `git merge-base --is-ancestor` confirms that commit is an ancestor
of `db974b2`, the commit that added the rule to `review-cycle/SKILL.md`. It is the very ledger whose
failure motivated the card, it is immutable, and it can never name `guide-me`.

Gated at the fix commit instead, the same command returns **`0 of 0`**. No driven turn has terminated
`BLOCKED` since the rule landed, so the finding's headline claim — that a real terminal `BLOCKED`
produces the walkthrough and records it — still has no subject. **Unmoved, and unmovable by any
repository change**: only a future driven turn can produce the reading. That is a missing
observation, and a missing observation is never evidence of success.

The mechanism is in place — `review-cycle/SKILL.md` now carries **`stall`, `bound` and `gate` are
each a `BLOCKED` terminal state; only `floor met` is not** at line 269 — but that is conformance, it
is what the closing verification already established, and it is not the effect. It is recorded here
as context and is not offered as a reading.

One thing did get worse, and `EFF-01` below carries it: the recorded boundary `2e5e687` now yields a
number that *looks* like a measured failure. `0 of 1` reads as "one blocked ledger, none routed",
when the truthful statement is "no post-fix ledger exists". A reader who follows the row and stops
there — which is exactly what the admissibility bar says a reader must be able to do — draws the
wrong conclusion. The successor row re-gates the same observable at the fix commit and prints both
values, so the inherited baseline is not lost.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| — | none excluded; all three source findings are closed and all three were measured | `python3 references/finding_guard.py open --root .` lists 94 open refs, none of them from this source report |

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|
| EFF-01 | `not read` | 💡 low | `docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md#EFF-02` | `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md#IMPL-01` | The claim still has no reading. Gated at the `IMPL-01` fix commit `db974b2` the observable returns `0 of 0`: no driven turn has terminated `BLOCKED` since the rule landed, so nothing can yet show that a terminal `BLOCKED` produces the walkthrough and records the `guide-me` path. Gated at the recorded `2e5e687` boundary it returns `0 of 1`, and that `1` is the pre-fix ledger `…-0023-ledger-20260825-1433.md` (added `0f13e60`, an ancestor of `db974b2`), which is immutable and can never satisfy the numerator — so the recorded row now yields a number that reads as a measured failure while measuring nothing. | Re-read the observable at the fix boundary the first time a driven turn actually terminates `BLOCKED` after `db974b2`, keeping the recorded `2e5e687` value printed beside it as the inherited baseline. **No repair work is implied and no earlier outcome changes**: the mechanism was independently verified, and the only thing missing is a subject that the repository cannot manufacture. The row keeps the claim addressable instead of letting an empty denominator — or a misleading `0 of 1` — close as success. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/outcome-review-outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400-20260825-1742.md#EFF-01` | post-fix ledgers recording a blocked state that name `guide-me`, against the total recording one — gated at the `IMPL-01` fix commit `db974b2`, with the recorded `2e5e687` boundary printed beside it as the inherited baseline | `python3 -c "import pathlib,subprocess as s;A=lambda P,p:(lambda o:bool(o) and s.run(['git','merge-base','--is-ancestor',P,o[0]]).returncode==0)(s.run(['git','log','--diff-filter=A','--format=%H','--',p],capture_output=True,text=True).stdout.split());R=lambda P:(lambda L:(sum(1 for p in L if 'guide-me' in p.read_text(encoding='utf-8',errors='replace')),len(L)))([p for p in pathlib.Path('docs/impl-guides').glob('*ledger*.md') if 'BLOCKED' in p.read_text(encoding='utf-8',errors='replace') and A(P,str(p))]);print('fix-gated db974b2: %d of %d; recorded-gated 2e5e687: %d of %d'%(R('db974b2')+R('2e5e687')))"` | `not read` — the command prints `fix-gated db974b2: 0 of 0; recorded-gated 2e5e687: 0 of 1`; no ledger recording a blocked state has been added since the fix commit, so the observable still has no subject, and the single pre-fix member of the recorded boundary's denominator cannot become one |

A finding with no admissible expected effect is a defect of the finding, per
`references/review-lifecycle.md`.

## Legacy historical-only EFF proposal

The current open set still includes the two known historical-only EFFs below, both re-derived here by
`finding_guard.py open`. This proposal creates no lifecycle state, alters neither prior outcome, and
stays outside this report's Handoff Scope.

| Finding | Proposed action | Prospective guard | Independently verified by | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects a fresh source finding whose `Read how` is manual-only |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects non-English repository-facing prose in a fresh source report |

## Conclusion

This round existed because three observables were inadmissible. **Two of the three are now
admissible, measured against the rubric rather than against the implementer's claim.** The
git-process reading survives its own suite's entry point, returns 672 against a 1,000 target with 38
tests named beside it, reproduces byte-identically from a foreign working directory and across a
fourfold swing in host load, and refuses on every one of the four uncounted paths constructed against
it — the false `0` that made the original inadmissible is now unreachable. The cost-receipt reading
runs as one published command, reports `0 of 8`, and is demonstrably better than what it replaced:
the recorded sweep has drifted from `4 of 5` to `5 of 9` false positives in the meantime.

The third is unmoved, exactly as predicted, and unmovable by anything in the repository. `0 of 0`
post-fix is an empty denominator, not a failed fix; the mechanism was independently verified and only
a real driven turn can supply the subject. One row travels forward as `EFF-01`, and it carries a
correction the round could not have anticipated: the recorded boundary now returns `0 of 1`, a
number that reads as failure while measuring a ledger written before the fix existed.

No prior outcome is changed, no finding is closed or reopened, and no card's verdict is revisited.

## Next step

`/impl-guide docs/audits/outcome-review-outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400-20260825-1742.md`

## Handoff
- Source: `docs/audits/outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400.md`, `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535-verify-report-20260825-1701.md`, `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535-impl-report-20260825-1609.md`
- Scope: `EFF-01`
- State: `reviewed`
- Evidence: `6a21d80382b2c12bb2110d2a0edc3dc4d3f62f4a`; source `EFF-01` from `python3 tools/git_spawn_census.py --json --quiet` → `git_processes 672, tests_run 38, measured true, within_target true`, exit 0, plus the same reading from a foreign working directory → `672 / 38`, exit 0, plus four constructed uncounted runs each exit `2` with `measured false`; source `EFF-02` from the recorded ledger command → `0 of 1` and from the fix-gated form → `0 of 0`, with `git merge-base --is-ancestor 0f13e60 db974b2` exit 0 proving the sole denominator member predates the fix; source `EFF-03` from `COST_VECTOR_READING_COMMAND` → ``0 of 8 post-boundary `Cost vector` carrier(s) state no prompt/context byte number``, exit 0, against the recorded substring sweep → `5 of 9` with two flagged reports opened and both found compliant; open set re-derived by `python3 references/finding_guard.py open --root .` → `94 / 761`
- Next: `/impl-guide docs/audits/outcome-review-outcome-review-operator-findings-20260825-0016-cutover-and-speed-20260825-1400-20260825-1742.md`
