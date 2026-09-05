# merged-review-v6 — wave log

## Wave 1 — 7 agents, 14 cards + IMPL-86 — all `complete`, 0 blockers

Base `5782123`. Integrated by serial cherry-pick, 7 clean picks, no conflict.
File ownership was **disjoint in fact**: 23 files across 7 agents, zero pairwise overlap.

| Agent | Workstream | Cards | Commit |
|---|---|---|---|
| 1 | B — wave axis | IMPL-1..3 + `-1905#IMPL-86` | `33676ee` -> `91d161c` |
| 2 | C — worker/report discipline | IMPL-4..6 | `493307f` -> `eb6e39d` |
| 3 | D — lossless guard & phase contract | IMPL-7..10 | `41a0822` -> `bd95d03` |
| 4 | E — probe machinery | IMPL-11 | `fbc02c4` -> `92c5e95` |
| 5 | F — node runtime & recorded readers | IMPL-12 | `df55cf5` -> `9bfdaf5` |
| 6 | G — host pins | IMPL-13 | `d69a8c9` -> `64b822b` |
| 7 | H — lifecycle expected effect | IMPL-14 | `63142d8` -> `c466267` |

### Readings the cards moved, agent-reported and to be re-measured by the integrator gate
- `OP-01` wave-axis relations: all five keys `0` -> `{reads:1, measures:2, extends:1, same_agent:2, fail_closed:1}`
- `OP-02` relation fields in the emitted plan: `0` -> `10`
- `OP-03` concurrent-pair reading: `0` -> `1`
- `IMPL-86` mixed-tier encodings accepted: `0 of 3` -> `3 of 3`

### Deviations worth carrying forward
1. **Agent 1 widened its file set by one line**, into
   `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json`. `IMPL-2`'s DoD names that
   file, so the widening is sanctioned by the card rather than improvised. Making the wave tier cell
   parse exposed a defect a failed parse had been masking in an immutable guide
   (`…-20260825-0026.md` wave 6, profile cell `default, promoted, promoted`). One string added; that
   guide's live defect count fell 3 -> 1.
2. **Agent 1 caught its own green control and repaired it before reporting.** Its first
   relation-field assertion survived deleting one of three occurrences
   (`assertGreaterEqual(count, 2)`); it was replaced with a per-ordered-wave assertion and
   re-measured red. That is exactly the discipline this round's dead-assertion class exists to
   install, applied by a worker to its own work rather than caught downstream.
3. **`IMPL-86` bullet 1 and its order-mismatch scenario are only jointly satisfiable** if the wave
   cell may name fewer tiers than the wave carries. Implemented rule: the cell's named tiers must be
   an ordered subsequence of the agent tiers. Recorded because it is an interpretation, not a
   transcription.
4. **`impl-guide/SKILL.md` is now 36,029 B against a 37,000 B target** — ~1 KB of headroom. The next
   card that grows that file must check the budget first.
5. The v6 guide itself declares **9 asymmetric `Blocked by:`/`Blocks:` edges** and **0 inversions**.
   Its DoD asks for zero inversions, which holds; the asymmetries are recorded, not asserted,
   because the guide is immutable.

### Wave 1 integration gate — 2455 tests / 51 modules / 358.5 s, 3 modules red

| Gate | Result |
|---|---|
| coverage `references/finding_guard.py` >=91 | **93% — exit 0.** `IV-03` regression CLOSED (was 90%, exit 2) |
| coverage tools / scratch / phase / learning | all exit 0 |
| lossless | exit 0 — 947 findings, 921 cards, 179 open, 0 changed |
| payload budget, ruff format, ruff lint, mypy, shellcheck | all exit 0 |
| `tests.test_dependency_contract` | **now ok** — `IMPL-13` closed the host pin drift the handover called pre-existing |

Red, and each attributed rather than lumped together:
1. `tests.test_skill_behaviour` (10 subtests, ContextCostTests) — **scheduled, not a regression.**
   The context-budget re-record is Workstream K, wave 4, which by design runs after every
   byte-changing sibling. Two wave-1 agents named this in their own reports as owed to K.
2. `tests.test_project_context_contract` — **scheduled**, same reason: `IV-04`'s fix lives in
   Workstream K, whose declared files include `tests/test_project_context_contract.py`.
3. `tests.test_gate_reader_scope_contract` — **NOT scheduled. A defect of the planning step.**

### The gate-reader-scope defect — recorded, deliberately not silenced

`LiveSweepTests.test_the_subject_is_bounded_by_this_modules_own_adding_commit` sweeps guides added
after `cc38e980`. The subject is exactly **one** guide — `merged-review-v6-impl-guide-20260903-2234.md`
— carrying **15** defects of the form: a card's `#### Scope` names a gate-reader test module (e.g.
`tests/test_runtime_execution_contract.py`) that blocks staged roles, while no `**Gate reader:**`
field declares it.

Provenance, measured not assumed: the subject contains only that guide, so the module went red the
moment the guide was committed at `5782123` — **before wave 1**. No wave-1 card caused it.

Why it shipped: the guide's own staged-role gate ran the `guide-goal-plan` role set (lossless,
finding, goal, report, review-cycle readers). `tests.test_gate_reader_scope_contract` is **not in
that set**, so the guide's own gate could not see a defect in the guide. That is the same species as
this round's Card A subject — a gate whose scope does not cover what it is meant to certify.

Why it is not being silenced here: the guide is committed and immutable, so it cannot be edited, and
the module has **no baseline mechanism** — `assertEqual(defects, [])`, strict zero. The repository
does have a sanctioned pattern for known defects in immutable guides
(`tests/fixtures/runtime-execution/guide-plan-defect-baseline.json`, a per-guide ceiling), and that
is the likely correct fix. Adding it unbidden mid-loop would be an agent widening a guard's
tolerance to make its own red go away, with no card and no operator sanction. Left red, recorded
here, and carried to the verification as new lineage.

## Wave 2 — 2 agents, 6 cards — both `complete`, 0 blockers

Base `c466267`. File sets disjoint again (3 files vs 5, no overlap); two clean cherry-picks
-> `5c1a5d3`, `1891d2b`.

### Card A delivered the operator's headline complaint, with measurements

| Reading | Before | After |
|---|---|---|
| whole staged-role gate, one source report staged, end to end | ~261 s | **123.1 s** |
| `test_report_content_contract` under the staged selector | 252 tests / 151.4 s | **192 tests / 18.2 s** |
| whole-tree gate | 258 tests | **258 tests, still green** — nothing deleted |

The split is declared per test by a decorator the test carries (method-first, then class), not by a
scan of its body — the drift that made the substring heuristic silently reclassify 17 tests is
therefore structurally excluded. Undeclared runs in **both** gates and reddens a named assertion.
Measured split at `c466267` by runtime trace: 192 staged / 66 whole-tree. The source report's
151/73/45 at `dceef87` came from the heuristic this card replaces; both are correct for their own
commit and method, and the card records which is which.

### Card D + IV-07 delivered with the probe's corrections, not the artifact's stale account
`references/runtime-execution.md`, `.claude/settings.json` and `references/baseline-allowlist.md`
changed; `~/.codex/config.toml` and everything else outside the repository untouched, as instructed.

### Carried forward — flagged by the agent, deliberately not fixed
1. **`tools/concurrent_test_run.py`'s `child_environment` inherits `os.environ`.** An operator who
   exported `LIFECYCLE_GATE_SCOPE` globally would silently narrow the **whole-tree** gate to the
   per-artifact class — the one gate that must never narrow. One line there would strip the key.
   The agent left it because that file is outside its declared file set and said so instead of
   widening. Nothing in the toolkit exports the variable today, so this is latent, not live. This is
   real new lineage for the next round.
2. **Card A's rule 5 needed an interpretation and the agent recorded it rather than hiding it.**
   "Keep every check that reads the staged blob in the staged-role gate" read literally would move
   nothing, because every corpus sweep reads the index. Taken as "a check whose subject is an
   index-visible record its own HEAD does not carry" — measured at exactly 12 tests, and that became
   the runtime guard.
3. **A second self-caught non-measurement.** Probe P3 first read exit 0 because a comment the agent
   wrote quoted the mutated source line verbatim, making the payload ambiguous. It reworded the
   comment — noting it would also have made the finding's own `Read how` ambiguous — and re-ran to a
   real redden. Second wave running, second agent catching its own green control before reporting.
4. Wave 2 adds ~926 lines to two test modules, which **moves the context-budget figures wave 4
   re-records**. Expected and correct under relation (2); noted so wave 4 is not surprised.

## Wave 3 — 1 agent, 1 merged card (IMPL-21 = IV-23 + IV-29 + IV-30) — `complete`

All three refs were one mechanism: a bare presence check over a whole block or document that a
second, unrelated occurrence of the same token already satisfies. Each is now anchored to the
sentence it protects, and each fix is evidenced by applying the destroying mutation, measuring the
reddened set (**empty before, named test after**) and restoring byte-identically — no predictions.

### Adversarial finding the agent produced, and it outranks its own card

`IV-23`'s recorded `Read how` in the (now immutable) verification report
`…-1818-verify-report-20260903-2044.md` **does not exercise the guard it was written for.** The
recipe is a whole-file first-occurrence replace, `t.replace('proceed','**halt**',1)`. The first
lowercase `proceed` in `references/runtime-execution.md` is at **line 461** — the single-tier
launch-call sentence in `## Step 2` — not the recovery block at line 604.

Measured at the base commit **before any change**: the verbatim recipe already returned
`mutated_exit=1`, reddening `test_the_launch_call_is_chosen_by_rule_and_recorded`, an assertion
unrelated to the finding. So the recorded `Value at emission: mutated_exit=0` does not hold at that
base, and the non-zero it returns comes from the wrong place.

This is the nastiest shape an inadmissible observable can take: it does not fail loudly, it
**passes for the wrong reason**. A verifier re-running it would read a healthy non-zero and conclude
the guard works. The finding's causal story is nonetheless correct — flipping the clean-ancestor
branch to `**halt**` did leave all 204 tests green pre-fix — so the card was implemented against the
real defect and the recipe, not the story, is what needs rewording.

Carried to the verification as new lineage. The report is immutable, so the recipe cannot be edited
in place; a re-worded observable targeting the exact string
`report the new HEAD, and **proceed** —` belongs in whatever artifact next owns it.

### Other deviations
- `references/memory-schema.md` is in the card's Files but was deliberately **not edited** — the
  card's own edge case requires the rationale clause to keep its wording; only the assertion's
  window narrowed. Read, not written.
- Bootstrap note: the digest check first mismatched because the worktree copy was ~220 commits stale
  (`8a36796…` vs expected `6fd63521…`). After `git merge --ff-only 1891d2b8` it matched. The
  mandated ff-only recovery did exactly its job.

## Wave 4 — 1 agent, 8 cards — `partial` (7 of 8 fully met), 4 clean cherry-picks

Base `5f8e597` -> `8eed36e`. Split into four commits by the agent for a correct reason: two cards
record a measurement over bytes this same workstream changed, and `measured_at_commit` must name a
commit whose tree IS the tree measured — so mandatory-path edits land first and the ledger naming
them lands after.

### Both budget red modules CLOSED — the second critical regression is gone
| Module | Before | After |
|---|---|---|
| `tests.test_project_context_contract` | `AssertionError: 61110 not less than 60292` | **23 tests OK** — `IV-04` closed |
| `tests.test_skill_behaviour` | 10 red subtests, `skipped=1` | **261 tests OK, skipped=0** |
| whole suite | 3 modules red | **2488 tests / 246.8 s / 1 module red** |

Every coverage floor exit 0, lossless exit 0, payload/ruff/mypy/shellcheck exit 0. The one red module
is `tests.test_gate_reader_scope_contract` — the immutable guide's own 15 defects, which the agent
had every opportunity to silence with a baseline and **did not**.

### IMPL-23 partial — a sequencing artifact, not a defect, and I verified it rather than accepting it
The agent reported DoD bullet 1 unmeetable: the critical not-attempted reader returns 1, namely
`operator-findings-20260901-1850#OP-01` planned as `-1905#IMPL-86`, and `git log --grep=IMPL-86`
finds only planning commits.

Checked directly: **the work IS on the tree.** Wave 1's commit `91d161c` carries it in its own
subject — "compose waves by disjointness and logic, **and make tier an agent property**" — and
`tests.test_runtime_execution_contract` is 204 tests OK with the same-agent packing rule present.
The grep missed it because the message never spells the literal string `IMPL-86`.

So the finding reads `not attempted` because **no implementation report cites it yet**, and that
report is written at the end of this round. The bullet becomes meetable the moment it exists. The
agent could not close it from inside its workstream and recorded it instead of faking it, which is
the right call; the orchestrator closes it by citing `IMPL-86` in the round's implementation report.

### Judgement calls the agent recorded rather than buried
- **The `decision row` is not always a `## Finding decisions` row.** `finding_guard.py` admits only
  `rejected`/`discharged`/`landed`, and a `landed` row for a finding an *active card plans* is
  refused — which `IV-04` is, planned by `IMPL-28` itself. So four cards were written as a
  `## Records that are not finding decisions` section, each stating what it does **not** close. Only
  the three genuinely unplanned, already-fixed findings took real decision rows.
- **`IMPL-24` restated the headroom rule as a FLOOR rather than re-deriving ceilings downward**,
  because re-deriving down would silently undo an operator raise taken deliberately at `3d8e8bf`.
  Restating deletes the equality that made four correct ceilings look wrong. Reason recorded in both
  the fixture and the report.
- **`IMPL-25`'s repair changed a shared helper, not three numbers** — correcting the values alone
  would have reddened the v4-contracts -> flow-speed successor check.
- `IMPL-26` filed three genuinely open operator decisions as unplanned findings. Open set therefore
  moved **179 -> 182**: this round is deferring decisions to the operator exactly as instructed, and
  a rising open count here is correct behaviour, not drift.

## OP-01 fix — the night's most important card, verified by the orchestrator independently

Guide `operator-findings-20260904-0559-guards-that-look-alive-impl-guide-20260904-0615.md` (3 cards,
committed `6a07b46`). `IMPL-1` implemented and integrated at `4796eeb`.

### Design
A **third** declared class, `corpus-sweep` (14 tests), rather than a dual declaration — so the
module's exactly-one-class-per-test rule survives. Measured membership at `4796eeb`:
`corpus-sweep 14 | staged-artifact 197 | whole-tree 52`, total 263, `undeclared 0`.
Those 14 run in the staged gate **narrowed to the staged artifact**, and whole in the whole-tree gate.

### The prize was kept
Staged selection with one report bound: **211 tests / 22.0 s**, against 192 / 18.2 s before the card
and 151.4 s for the whole module. Subjects read per narrowed sweep = **1** for all 14, measured by
wrapping `tracked_report_corpus` and attributing every read to the running test — never the
229-report corpus. So the gate gained the corpus rules for +19 tests and +3.8 s.

### Independent counterfactual, run by the orchestrator rather than trusted
I copied `…-impl-report-20260904-0152.md` — one of the three artifacts damaged tonight — to a fresh
minute stamp, injected one further corpus violation (`Total cards` 33 -> 40), and staged it.

`python3 tools/lifecycle_gate_dispatch.py --root . --path <probe> --execute` -> **exit 1**, five
failures, every one naming the report by path:
- `test_no_post_rule_report_disagrees_with_its_own_card_results_count` — my injected defect
- `test_every_post_boundary_report_states_its_prompt_context_number`
- `test_every_post_rule_confirmation_claim_carries_checkable_evidence`
- `test_every_post_rule_report_names_the_model_its_tier_resolved_to`
- `test_every_git_derived_post_rule_probe_row_replays_at_its_report_commit`

The last four are the **inherited** defects of the real report. That is the exact counterfactual:
had this card existed eight hours earlier, that report would have been stopped at its own gate,
before it became immutable. Probe unstaged and deleted; tree clean.

### The fifth self-caught green control of the night
The card's mutation F (removing a `root == ROOT` guard) initially **survived** — exit 0 with 16
skips instead of 1, because a `SkipTest` is not a failure. The agent noticed its own control was
green, tightened the assertion so the skip becomes a named failure, and re-measured to a real redden.
Five agents across five waves have now caught their own dead assertion before reporting it.

### Side effect
The module's whole-tree failure count fell **14 -> 12** at the commit.

## Gate-reader class fix — 9 cards, 3 working waves, all complete

Guide `…-0800-gate-readers-run-whole-impl-guide-20260904-0820.md` (base `8528e24`), integrated
`364a309` → `5452316`. Nine clean cherry-picks, every wave file-disjoint in fact.

### The class observable, measured by the orchestrator at each stage
| Stage | `unscoped_gate_readers` | `tests_they_run_whole` |
|---|---|---|
| source report | 6 | 745 |
| after wave 2 | **0** | **0** |

### Tiers were honoured for the first time
The guide assigned them and the launch used them: `opus/xhigh` ×2 (IMPL-2 finding_guard 281 tests,
IMPL-3 runtime 205), `sonnet/xhigh` ×3 (IMPL-4/5/6), `sonnet/low` ×1 (IMPL-7, the smallest module
with five siblings working the identical pattern). **All six returned `complete`.** Wave 3 ran
`sonnet/xhigh` for IMPL-8 and `opus/xhigh` for IMPL-9. This is the measured refutation of the
overnight default: four of nine agents did not need Opus, and the two hardest needed `xhigh` rather
than the `high` the overnight run actually sent.

### Two agents exceeded their card, correctly
- **IMPL-8 refused its own source's proxy.** Rather than checking the `gate_scope` substring the
  source report's `Read how` uses, it imports each of the seven modules derived from `GATE_COMMANDS`
  and exercises that module's own `load_tests` under the staged selector — asserting the real
  property (an honoured selector, a complete census) instead of a spelling. Import cost measured at
  0.461 s wall for all seven, so no proxy fallback was needed.
- **IMPL-2 found instance nine and closed it for its own module only.** Mutation M2 moved the
  module's only per-report defect check from `corpus-sweep` to `whole-tree`: the census and both
  selection assertions stayed GREEN while the check silently left the staged gate. It added
  `test_no_live_subject_reader_here_is_declared_whole_tree`, derived from the module's own AST with
  a non-vacuity floor of 6.

### The soundness half is measured, scoped and owed
`IMPL-8` investigated closing that soundness guard across all readers and **declined**, with the
measurement: 6 of 7 readers lack it (0 pattern hits in the six, 4 in `test_finding_guard.py`). Doing
it generically needs either a hand-rolled per-module list of live-state helper names — the exact
hard-coding this class is about — or a heuristic with large false-positive risk against the many
legitimately `whole-tree` tests that read synthetic tempfile fixtures. Reported as owed work, one
card per remaining reader, rather than widened into scope.

**So the class is closed on presence and open on soundness**, and that distinction is now measured
rather than assumed. It is the concrete instance of `…-1133#OP-02`'s third class: a check that
verifies a declaration exists, not that it is true.

### Gate after integration
`Ran 2587 tests in 397.5s across 52 modules (2 failed)` — the two operator-reserved reds only. All
five coverage floors, lossless (975 findings, 933 cards, 157 open), payload budget, ruff format,
ruff check, mypy and shellcheck exit 0. The 397.5 s is contended (three workflows ran concurrently)
and is recorded as a reading, not a cost.
