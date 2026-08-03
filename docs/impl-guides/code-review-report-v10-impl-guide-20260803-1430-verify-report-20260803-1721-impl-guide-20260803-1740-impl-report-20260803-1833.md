# Implementation Report — closing the four findings of the 1721 verification

## Summary

- **Source guide:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721-impl-guide-20260803-1740.md`
- **Source report:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721.md` (IV-01..IV-03); also `docs/audits/code-review-report-v10.md` (CR-33)
- **Result commit:** `b7d3d5a` (round), `031200c` (version bump, tagged `v5.7.1`)
- **Toolkit version:** 5.7.1
- **Runtime and workspace mode:** Claude Code, detected from the skill install path
  (`~/.claude/skills/start-impl`) and from the calls this session exposes. Two sub-agent launch
  calls were available and both were enumerated before choosing: **`Agent`** (per-agent `model`,
  a `worktree` isolation flag, **no** per-agent reasoning-effort selector) and **`Workflow`**
  (per-agent `model` **and** `effort`, plus deterministic orchestration). `Agent` was used.
  `Workflow` is the finer call and would have carried the effort coordinate, but it is gated behind
  an explicit user opt-in this session does not have; taking it would have meant either asking for
  an opt-in the round does not need or spending it silently. That cost is stated rather than
  avoided, per `references/runtime-execution.md` Step 1.
  Workspace mode: **shared working directory**. Isolation was available as a parameter and was
  deliberately not used — `CLAUDE.md` records that a worktree checkout with `core.symlinks=false`
  materializes every `{skill}/references` symlink as a 13-byte text file and reddens the symlink
  contract 18 times, "which is also why implementation rounds here run in a shared working
  directory, not isolated worktrees". No agent was told it was isolated.
- **Reasoning tier applied:**
  - *Workstream A (IMPL-1)* — plan tier `standard` → **Sonnet 5** at effort **`high`**.
    Effort was **not** per-agent: the `Agent` call carries no effort selector, so the orchestrating
    session's own effort became the effort half. That session runs at `high` (global
    `effortLevel: "high"`), which is **one notch below** the `xhigh` the calibration table pairs
    with Sonnet 5 for `standard`. This is recorded as a resolution decision, not absorbed as a loss:
    the round is single-tier, so no card resolves off-table relative to any other, but every card
    resolves one effort notch under its calibrated combination. Compensation is stated under
    *Deviations*: the orchestrator executed all four adversarial probes itself rather than
    accepting an agent's claim.
  - *Workstream B (IMPL-2, IMPL-3)* — plan tier `standard` → **executed by the orchestrating session
    itself**, Opus 5 at effort `high`, after the launched agent was interrupted (below). This is a
    tier **uplift**, not a degradation: `Opus 5` at `high` sits above the `standard` row's
    first-listed `Sonnet 5 xhigh` and its named alternative `Opus 5 medium`. It was not chosen on
    merit — it is simply the model and effort the orchestrating session runs at — and it is recorded
    because an unrecorded uplift is as much a mis-report as an unrecorded degradation.
  - Model selection followed the within-row default: `standard` row, first-listed (**Sonnet 5**),
    with no named reason to escalate to `Opus 5 medium`. The `Agent` call exposes a model selector
    but no effort selector, so each combination collapsed to its model and the cheaper first-listed
    model won.
  - No tier degraded below `standard`'s row. No mixed bundle existed, so no card was uplifted by
    bundling and no round boundary was traded away.
- **Agent bases:** expected base `ef60a90`. Agent 1 reported
  `ef60a90742d5ede1119c873aaf53919f19b19a3b` — match, no resolution needed. Agent 2 reported no base
  (interrupted before completing; it wrote nothing to disk, confirmed by `git status`). Workstream B
  was then executed by the orchestrator directly against the same `ef60a90`.
  **Base-vs-guide note:** the guide names base `4a32a0b`; `HEAD` at launch was `ef60a90`, two commits
  ahead. Both are documentation-only (`3bb1aa1`, `ef60a90` add two impl-guides and nothing else).
  `git diff 4a32a0b..ef60a90` touches no file in any card's scope, and `brain-memory/setup/doctor.sh`
  was verified byte-identical to `4a32a0b` before work started. The mismatch was therefore resolved
  by measurement, not waived.
- **Baseline tests:** 202 Python (green), 89 Node (green)
- **Final tests:** 209 Python (+7 new), 89 Node (unchanged)
- **Branch coverage (changed files):** `references/finding_guard.py` **92%** (floor 82; was 84% at
  `41eb391` — the round added 8 points of margin rather than eating it). `tools/*` 95% (floor 47).
- **Mutation score (changed files):** N/A — no mutation tool is configured. **Four hand-built
  revert/mutant probes were executed at integration** in its place; all four matched prediction
  exactly. Details under *Probe results*.
- **Total cards:** 3 | ✅ 3 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none merged beyond the guide's own pairing. IMPL-2 and
  IMPL-3 share one root cause (the timeout error path) and one harness, and the guide already
  placed them in one workstream in dependency order; they were implemented as one change with two
  distinct DoDs. IMPL-1 shares the *class* of defect with IMPL-3 — a guard that cannot fail — but
  the two have disjoint files and disjoint mechanisms, and the shared lesson is already recorded in
  `CLAUDE.md`. Nothing to extract; no merge.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721-impl-guide-20260803-1740.md#IMPL-1` | implemented | `b7d3d5a`. Revert probe executed: restoring `grep -Eq "$pattern" "$note"` at `doctor.sh:190` and `:210` reddens exactly `test_required_field_in_body_but_not_frontmatter_fails` and `test_contract3_vault_exits_non_zero_and_reads_the_manifest_version` — 2 failures / 209, both in `tests/test_brain_memory_contract.py` |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721-impl-guide-20260803-1740.md#IMPL-2` | implemented | `b7d3d5a`. `test_bare_check_fails_when_rev_parse_times_out` asserts exit 1 and `ERROR: git rev-parse timed out (60s)` through the in-process CLI harness; revert probe reddens 4 tests while both preserved-path tests stay green |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721-impl-guide-20260803-1740.md#IMPL-3` | implemented | `b7d3d5a`. `test_handles_git_subprocess_timeout` now asserts `git diff timed out`; mutating `_git`'s message to a subcommand-less string reddens 5 tests / 209 |

**On `docs/audits/code-review-report-v10.md#CR-33`.** It is a *finding* ref, not a card, so it gets
no row above — the table carries card outcomes. It is nonetheless covered: the guide's `IMPL-1`
cites it as a second `**Source:**` precisely so a later verification can close it, and `IMPL-1` is
`implemented` above. The frontmatter-boundary rule CR-33 asked for is unchanged in `doctor.sh` and
is now protected by a guard proven able to fail. In the derived graph CR-33 stays `verification
open` until an independent `verified` outcome lands, which is correct and expected here.

Fix level: **inline (1 occurrence)** for all three. Agent 1 swept the whole
`tests/fixtures/brain-memory/` tree for other body lines shaped like a required-field pattern and
found none; the orchestrator swept `references/finding_guard.py` for other places an error string
is collapsed into a value indistinguishable from a benign one and found none besides
`_default_base` — `_changed_paths` already routes its timeout correctly and was the model for the
fix. No shared mechanism was warranted by the 3+ rule.

---

## Per-card detail

### IMPL-1 — Make the frontmatter-boundary fixture actually exercise the rule ✅

**Root cause.** Not the production code. `doctor.sh:190`/`:210` were already correct. The fixture's
line 32 was `- outcome: done — to nie powinno spowodować PASSu w walidacji`, a Markdown list item,
while the required pattern is anchored `^outcome: (done|partial|abandoned)$`. That line matched
neither the pre-fix whole-file grep nor the post-fix frontmatter-scoped one, so the note failed in
both worlds for the trivial reason that the field was genuinely absent — leaving the fix unguarded.

**Fix.** The body line is now a bare column-0 `outcome: done` (line 36), sitting 17 lines below the
closing `---`, with the Polish explanation moved to its own sentences around it. The frontmatter
still omits `outcome:` — that asymmetry is the whole fixture. A new
`test_required_field_in_frontmatter_passes` pins the positive direction by name against the existing
`2026-07-25-1000-claude-poprawna-v3.md`: it asserts both that the note's frontmatter block literally
contains `outcome: done` (via a `frontmatter_lines()` helper mirroring `doctor.sh`'s own awk
boundary) and that the linter draws no output mentioning that note.

**DoD: 6/6 met.**

- [x] Whole-note anchored grep succeeds **and** `frontmatter_block` emits no `outcome:` line — both
      measured twice, once by the agent and once independently by the orchestrator:
      `grep -nE '^outcome: (done|partial|abandoned)$' <note>` → `36:outcome: done`, exit 0;
      `frontmatter_block` (doctor.sh:147-153 awk, verbatim) emits 17 lines, zero `outcome:` lines,
      and the frontmatter-scoped anchored grep does not match.
- [x] Revert probe executed and recorded — see *Probe results, PROBE 1*.
- [x] Every reddened test traceable to this fixture, none outside `tests/test_brain_memory_contract.py`
      — confirmed by running the probe against the **full** 209-test suite, not just the module.
- [x] The positive-direction test is falsifiable — see *Probe results, PROBE 2*.
- [x] `brain-memory/setup/doctor.sh` byte-identical to `4a32a0b` — verified twice, after each probe,
      with `diff -q` against a pre-probe copy, and once more at commit time.
- [x] Full Python suite green (209); ShellCheck clean; ruff format/check green.

**Edge case honoured.** The two-test blast radius was predicted, measured, and **not** "fixed". The
guide is right that relaxing `test_contract3_vault_exits_non_zero_and_reads_the_manifest_version`'s
failing-set assertion to reach a count of one would be the wrong move; both reddened tests are the
same fixture's guard expressed twice. This is now written into `CLAUDE.md` so the next reader does
not undo it.

### IMPL-2 — A wedged git must fail a bare `check`, not warn and pass ✅

**Root cause.** `_default_base` returned `str | None`, and `None` carried two incompatible meanings:
"this is not a Git work tree" (benign, warn and continue) and "git timed out" (the gate is wedged).
`main` could only see the benign one, so it printed the skip warning and exited 0 while the
immutability and Handoff guards were silently skipped.

**Fix.** `_default_base` now returns `tuple[str | None, list[str]]` — the exact shape
`_changed_paths` already uses — and routes a `_git` timeout string into the error list. `main`
extends `errors` with it and warns only when `base is None and not base_errors`, so the warn path is
preserved for the case it was written for rather than replaced. Both `_git` call sites in the
function are covered, and a non-zero `returncode` from a git that *did* answer is still read as
"no HEAD", not folded into the error case.

**DoD: 5/5 met.**

- [x] Bare `check` with `rev-parse` wedged prints `ERROR: git rev-parse timed out (60s)` and exits
      **1**, asserted through the in-process CLI harness
      (`test_bare_check_fails_when_rev_parse_times_out`), with a companion for the second call site
      (`test_bare_check_fails_when_the_head_lookup_times_out`).
- [x] A genuinely non-Git root still warns and exits 0 —
      `test_bare_check_outside_a_work_tree_still_warns_and_passes`, which also asserts no `ERROR`
      appears. It stays green under the IMPL-2 revert probe, which is the proof that it tests the
      preserved path and not the new one.
- [x] Branch coverage of `references/finding_guard.py` **92%**, above the 82 floor and 8 points above
      the 84% the previous round left.
- [x] `python3 -m mypy` green under `strict = true`, no new `ignore` in the guard.
- [x] Full Python suite green; ruff format/check green.
- [x] `CLAUDE.md`'s `check --base` gotcha now names the third case.

### IMPL-3 — Assert the timeout message's subcommand and its exit code ✅

**Root cause.** `test_handles_git_subprocess_timeout` asserted `any("timed out" in error …)`. The
subcommand name is the entire reason the timeout travels as a string instead of being raised, and
nothing asserted it survived.

**Fix.** The assertion now names `git diff timed out`. A new
`test_check_with_an_explicit_base_fails_when_diff_times_out` drives the `--base HEAD` shape through
the same in-process harness and asserts exit 1 plus `ERROR: git diff timed out (60s)`. One harness
covers both invocation shapes, as the card asked. The ad-hoc `slow_git` closure the old test
carried inline was generalised into the reusable `wedged_git(*subcommands)` helper; it still passes
every non-git call through to the real `subprocess.run`.

**DoD: 4/4 met.**

- [x] The assertion names the subcommand — probed, see *Probe results, PROBE 3*.
- [x] Exit code 1 asserted at the CLI level for both invocation shapes (bare `check` with
      `rev-parse` wedged; `check --base HEAD` with `diff` wedged).
- [x] `run_guard`'s subprocess shape left alone — untouched, and the harness docstring says why both
      shapes stay.
- [x] Full Python suite green; branch coverage floors held; ruff and mypy green.

---

## Probe results

All four probes were executed by the orchestrator, serially, against the **full** 209-test suite,
with the mutated file restored and `diff`-verified after each. No probe was run by the author of the
code it tests. Every prediction was recorded before execution and every one matched.

| # | Probe | Predicted | Measured | Match |
|---|---|---|---|---|
| 1 | Restore `grep -Eq "$pattern" "$note"` at `doctor.sh:190` and `:210` | 2 failures: `test_required_field_in_body_but_not_frontmatter_fails`, `test_contract3_vault_exits_non_zero_and_reads_the_manifest_version` | `FAILED (failures=2)` / 209, exactly those two | ✅ exact |
| 2 | Insert `/^outcome:/ { next }` into `frontmatter_block` | 4 failures: `test_required_field_in_frontmatter_passes`, `test_valid_post_cutover_v3_note_passes`, `test_vault_on_contract_2_is_validated_against_2`, `test_contract3_vault_exits_non_zero_and_reads_the_manifest_version` | `FAILED (failures=4)` / 209, exactly those four | ✅ exact |
| 3 | `_git` message → `"timed out (60s)"` (subcommand dropped) | 5 failures: the four new timeout tests plus `test_handles_git_subprocess_timeout` | `FAILED (failures=5)` / 209, exactly those five | ✅ exact |
| 4 | Revert IMPL-2: collapse the timeout back into `None`, restore the two-outcome `main` | 4 reddened: 2 assertion failures on the new CLI tests, 2 errors from the tuple-unpack in the `_default_base` unit tests; both preserved-path tests stay green | `FAILED (failures=2, errors=2)` / 209, exactly that set; `test_bare_check_outside_a_work_tree_still_warns_and_passes` and `test_check_with_an_explicit_base_fails_when_diff_times_out` green | ✅ exact |

Probe 2's blast radius is wider than the one test it was written to falsify, and that was predicted
and reported rather than narrowed: the mutation breaks `outcome:` for every note that carries it in
frontmatter, so it necessarily falsifies the sibling assertion in
`test_valid_post_cutover_v3_note_passes` and the contract-2 vault's note too. A narrower mutation
would have produced a cleaner-looking number and a weaker probe.

Probe 4 is the one the guide did not require. It was run because IMPL-2 ships a guard, and this
repository's recorded lesson is that a guard is not proven until a revert makes it fail. Its most
useful result is negative: the two tests that stayed green are exactly the two that must, which is
what distinguishes "the warn path is preserved" from "the warn path is untested".

## Architectural changes

**In-process CLI harness** (`tests/test_finding_guard.py`) — the first test in this suite to run the
guard's `main()` in this process. `run_guard_in_process(root, *args, wedge=…)` patches `sys.argv`,
redirects stdout/stderr through context managers, optionally patches `GUARD.subprocess.run`, and
returns `(exit_code, stderr)`. `wedged_git(*subcommands)` is the companion stand-in that raises
`TimeoutExpired` only for the named git subcommands and passes everything else through to the real
`subprocess.run`.

The existing `run_guard` shells out to `finding_guard.py`, so a `patch.object(GUARD.subprocess,
"run", …)` made in the test process can never reach it — which is why the source finding's own
recommended shape (`run_guard(root, "check", "--base", "HEAD")` "under the patch") does not work and
the guide correctly overrode it. Both shapes stay: `run_guard` remains right wherever a real
subprocess is what is being tested. Recorded in `CLAUDE.md` Conventions so the next CLI assertion
reaches for the right one.

**`_default_base`'s return shape** changed from `str | None` to `tuple[str | None, list[str]]`,
aligning it with `_changed_paths`. Both git-touching helpers in the module now use one convention:
return the value, return the errors, let the caller decide. This is a two-occurrence pattern, not
three, so nothing was extracted — see *Warnings*.

## Warnings

- **Two occurrences, no extraction yet.** `_changed_paths` and `_default_base` now both return
  `(value, errors)` and both route a `_git` timeout string into the error list by hand. A third
  git-touching helper with the same shape is the signal to extract a small wrapper that does the
  `isinstance(result, str)` routing once. Two is not yet a rule.
- **`tools/*` floor at 47 against a measured 95** remains a 48-point window that ratchets nothing.
  Carried over from the 1721 verification's Quality metrics, unchanged by this round, still not a
  defect — noted so it does not silently become permanent.

## CLAUDE.md Changes Made

- **Gotchas — `check --base`**: rewritten to name **three** outcomes rather than two. A wedged git is
  now stated as an error, never "no HEAD", with the exact message and exit code and one line on what
  folding the two cost.
- **Gotchas — vacuous guards**: the existing anchored-fixture entry (already present at `4a32a0b`,
  correctly not redone) gained the closing measurement: the third instance is closed, its revert
  probe has a two-test blast radius **on purpose**, that is one guard expressed twice rather than a
  test to relax, and the probe belongs to whoever *integrates* the round rather than to whoever
  writes the fixture — which is precisely how the vacuous guard shipped.
- **Conventions — new bullet**: the in-process CLI harness, when to use it instead of `run_guard`,
  and why `run_guard` structurally cannot see a patched `subprocess.run`.
- **Current state**: version `5.7.0` → `5.7.1`.

## Deviations from plan

1. **Workstream B ran sequentially in the orchestrating session, not as a sub-agent.** The launched
   Agent 2 hung and was interrupted by the operator. It had written nothing (`git status` confirmed
   `references/finding_guard.py` and `tests/test_finding_guard.py` untouched), so there was no
   partial work to recover and no merge to reconcile. The orchestrator implemented IMPL-2 and
   IMPL-3 directly against the same base. Consequence for tier accounting is recorded above: the
   work ran at Opus 5 / `high`, an uplift over the planned `standard`.
2. **All four probes moved from the agents to the orchestrator, by design and before launch.** The
   guide's Round 1 note says Agent 1 "must read `brain-memory/setup/doctor.sh` and temporarily
   revert it for the probe". In a shared working directory that is a mutation of a file the agent
   does not own, executed while a second agent runs tests in the same checkout — either agent's
   suite would have gone red for reasons unrelated to its own work, and the natural reaction to a
   red suite is to "fix" it. Agents were therefore required to *specify* each probe (exact edit,
   exact command, exact predicted reddened set and count) and the orchestrator executed them
   serially at integration. This is strictly stronger than the plan for the defect this round
   exists to close: the previous round's probe bullet was checked off by its author without being
   run, and an author no longer marks their own probe.
3. **`CLAUDE.md` was taken from Agent 2's file list and kept by the orchestrator.**
   `references/runtime-execution.md`'s shared-directory rule reserves `CLAUDE.md`, `version.txt`,
   `CHANGELOG.md` and `AGENTS.md` for the orchestrator; the guide's per-agent file list predates the
   mode resolution, and the reference governs. The agent's obligation became supplying the
   replacement text; in the event, the orchestrator wrote it after implementing the change itself.
4. **One extra probe (PROBE 4) beyond the guide's DoD.** IMPL-2's DoD asks for CLI assertions but no
   revert. A guard shipped without a revert probe is exactly the class this round closes, so IMPL-2's
   own guard was revert-probed too. No card required it; it is recorded so a later verification
   knows the evidence exists.
5. **`wedged_git` generalised out of the old inline `slow_git` closure.** The card asked to keep the
   existing closure "as the right starting point"; it became a reusable, annotated helper on the
   test class so all four timeout tests share one wedge. `test_handles_git_subprocess_timeout`'s
   behaviour is unchanged apart from the strengthened assertion.

## Failed / skipped cards

None. All three cards implemented; the fourth ref (`CR-33`) is closed by IMPL-1 as the guide
intended.

**Still open by design:**
`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721.md#IV-04`
remains `unplanned` in the derived graph and this round did not touch it. The guide states the
reasoning: a card would make `/start-impl` invoke `/impl-verify`, would destroy the session
independence that is the whole deliverable, and would carry a self-satisfying DoD. `finding_guard.py
open` will keep listing it until the three operator-run verifications exist. That is the intended
behaviour, not an oversight. `finding_guard.py check --root . --base HEAD` reports **12 open** at
`b7d3d5a`, unchanged from the base — the three cards closed work that was already `verification
open`/`unplanned` and this report now claims them, so the count moves when a verification lands, not
here.

## Gate block at `031200c`

| Gate | Result |
|---|---|
| `coverage run --branch -m unittest discover` | 209 tests, OK (baseline 202) |
| guard branch coverage (floor 82) | 92% |
| `tools/*` branch coverage (floor 47) | 95% |
| `finding_guard.py check --root . --base HEAD` | ok (90 findings, 94 cards, 12 open) |
| `tools/skill_payload_budget.py` | green; one `exempt-over-target`, unchanged |
| `ruff format --check .` | 99 files already formatted |
| `ruff check .` | all checks passed |
| `mypy` (strict) | success, 3 source files |
| `shellcheck --severity=error` | clean |
| Node `npm run test` | 89 / 89 |
| Node `npm run test:coverage` | passed |
| Node `npm run format:check` / `lint` | clean |
| `npm audit` policy | 0 advisory paths, 0 approved exceptions |
| `brain-memory/setup/doctor.sh` vs `4a32a0b` | byte-identical |

## Suggested Memory Updates

### Feedback

- **A probe belongs to the integrator, not the author.** This round's whole subject was a DoD bullet
  ("reverting reddens the new test") checked off without being executed. Moving every probe to the
  orchestrator, and requiring each agent to *predict* its reddened set in advance, turned four
  claims into four measurements — and all four predictions held, which is itself evidence the agents
  reasoned rather than guessed. Worth keeping as a standing rule for rounds that ship guards, not
  just for this one.
- **A hung agent is not a lost round.** Agent 2 hung and wrote nothing; because the mode was a
  shared working directory with declared ownership, `git status` answered "what was lost?" in one
  command and the orchestrator absorbed the workstream without a merge, a recovery, or a re-plan.
  The isolated-worktree recovery ladder would have been five steps for the same outcome.

## Follow-up

- Run `/impl-verify docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721-impl-guide-20260803-1740.md`
  in a fresh session to check DoD compliance.
- The operator instruction from IV-04 is still outstanding and is not closed by this round — three
  `/impl-verify` runs, one fresh session each, `…-1455.md` first, then `…-1449.md`, then `…-1441.md`.

## Handoff

- Source: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721-impl-guide-20260803-1740.md`
- Scope: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721-impl-guide-20260803-1740.md#IMPL-1`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721-impl-guide-20260803-1740.md#IMPL-2`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721-impl-guide-20260803-1740.md#IMPL-3`
- State: `implemented`
- Evidence: `b7d3d5a (round), 031200c (v5.7.1); 209/209 Python + 89/89 Node; guard branch coverage 92% against floor 82; four adversarial probes executed at integration, all matching prediction exactly; python3 -m coverage run --branch -m unittest discover -s tests -t .`
- Next: `/impl-verify docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721-impl-guide-20260803-1740.md`
