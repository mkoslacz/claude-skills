# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-18 20:28:00
- **Branch:** main
- **Commit:** `1b66985fc7f04340a83ba4dec0cbafbec383976f` — docs: record the checker-refs, dispatch and report-cell implementation
- **Impl guide:** `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-impl-report-20260818-2001.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-1443.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01`
- **Source reports:** `docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 9.0.0
- **Reasoning tier applied:** verifier ran at tier `standard` → model **Opus 5** (exact model id
  `claude-opus-5`, read from this session's own runtime statement rather than from a launch
  parameter); the effort half could not be resolved from inside this session — no live enumeration
  was reachable here, so it is recorded as **unresolved, not assumed**, and never folded into the
  model half to make the row look complete
  (`references/runtime-execution.md`, off-scale/unresolvable branch). The card's final implementing
  rung was tier `standard` → model **Sonnet 5** at effort `xhigh`; on this repository's Claude ladder
  (`CLAUDE.md`, runtime-execution) **Opus 5** is the rung above **Sonnet 5** `xhigh`, so the
  verifier's model half is at least as strong as the implementing rung and is never `economy`.
- **Managed-probe capacity evidence:** limits `--max-live-owners 2`, `--max-managed-bytes
  1500000000`, `--min-free-bytes 3000000000`; conservative estimate `allocated_bytes 17252352` /
  `logical_bytes 14999968` by method `git ls-tree blob sizes rounded to filesystem allocation unit
  4096, plus directory/.git overhead; … sparse checkout enabled=False; 0 submodule entries …`;
  observed managed bytes before/after `0` → `16859136` allocated (`0` → `15034952` logical), free
  bytes before/after `16189804544` → `16172793856`; live owners before `[]`, after
  `["verifier:impl-verify-probe-baseline-20260818-2015"]` (concurrency 1); one refusal exercised and
  recorded — `validation-error:ScratchWorkspaceSafetyError:spec and overlay paths must be declared
  exactly once`, `admitted:false`, `allocation_attempted:false`, on a first call that declared the
  spec as an overlay as well; the corrected call returned `admitted:true`, `success:true`.
- **Managed-probe owner closeout:** owner `verifier:impl-verify-probe-baseline-20260818-2015`;
  `{"clean":true,"lease_absent":true,"path_absent":true,"proof_error":null,"registration_absent":true,
  "path":"/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-2296543b4af9a448075013ff7d5a7edf"}`.
- **Source-integrity evidence:** before and after the probe batch `git status --porcelain` was empty
  apart from the verifier's own untracked spec file `iv-probe-spec.json`, which was moved out of the
  repository once the batch closed (`git status --porcelain` then empty); `git worktree list | tail
  -n +2 | wc -l` → `0`; `git tag -l 'impl-save/*' | wc -l` → `0`; `git branch --list 'worktree-wf_*'
  | wc -l` → `0`; no shared or local Git configuration, hook, ref, or object maintenance was
  changed by this verification. **Concurrency, recorded rather than glossed:** a *sibling*
  `impl-verify` session for a different guide was running in this same checkout during this
  verification (owner `verifier:impl-verify-20260818-2035`, its untracked overlay
  `verify-probe-spec.json` visible in `git status --porcelain`). Its probes ran inside its own
  detached managed worktree, never in this checkout, so no tracked file here was mutated by it; it
  was left untouched and its file was not removed. It does mean this verification shared CPU with
  another batch, and that the shared index carried another session's staging alongside this
  report's.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo
  /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` →
  `{"managed_path_count":0,"managed_registered_count":0,"allocated_bytes":0,"logical_bytes":0,
  "rows":[],"violations":[],"private_object_stores":[],"duplicate_owners":[],
  "registry_path_divergence":[]}`, exit `0`, taken immediately after this verifier's own owner
  closed out. A later re-read of the same audit showed one live row — the sibling session's owner
  named above, `lease_state: live`, `issues: []`, `violations: []` — which is that session's
  allocation and not residue of this one.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 1 |
| ✅ Implemented | 0 (0%) |
| ⚠️ Partial | 1 (100%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 8 |
| DoD points met | 7 (88%) |
| Tests required | 5 |
| Tests existing | 4 (80%) |
| Tests passing | Python 1018 / 1019 · Node 306 / 310 (4 skipped, 0 failed) |
| Branch coverage (changed files) | `tools/probe_runner.py` 86% · `tools/*` 87% (floor 83) |
| Mutation score (changed files) | N/A — revert probe used instead (`## Probe results`) |
| New findings (holistic audit) | 0 |

## Completion score: 50%

Calculate: (0 * 1.0 + 1 * 0.5) / (1 - 0) * 100 = 50%.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01` | partial | `f868d29`; the behaviour the card asks for reproduces independently (3 runs for 2 same-command probes, 4 for different commands, 5 for a target switch; `baseline-uncollected:` and `probed-uncollected:` both still fire under a carried baseline; set differences unchanged against a red baseline). Three gaps: the implementation report's `PROBE-H1` reddened set is **2** tests where the payload it names reddens **4** at the result commit; a probe that inherits a baseline and then refuses `mutation-failed:` records no baseline provenance at all, against the card's visibility rule; and the card's own test scenario "both `uncollected` refusals **under a carried baseline**" has a test for one half only |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-impl-report-20260818-2001.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2028.md`
- Attempted set: `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01`
- Re-measured set: `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01` (first pass; the attempted set is the whole guide)
- Cumulative verified set: `none`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `IV-PROBE-01` | `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01` | `tools/probe_runner.py` | `    return (\n        carried is not None\n        and carried.command == probe.command\n        and carried.target_path == probe.target_path\n    )\n` → `    return False\n` | `python3 references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 1b66985fc7f04340a83ba4dec0cbafbec383976f --owner verifier:impl-verify-probe-baseline-20260818-2015 --spec iv-probe-spec.json --max-live-owners 2 --max-managed-bytes 1500000000 --min-free-bytes 3000000000 --json` (child command `python3 -m unittest tests.test_probe_runner`) | match | `test_a_matching_command_and_target_is_eligible`, `test_an_inherited_baseline_still_refuses_a_probed_side_collapse`, `test_the_reused_baseline_is_visible_in_the_printed_table`, `test_two_probes_sharing_a_command_and_target_cost_three_runs` — child stdout `ran=80/80; baseline measured` |

The spec this verifier wrote is reproducible verbatim; it was written to `iv-probe-spec.json` at the
repository root for the duration of the batch and removed afterwards:

```json
{"probes": [{"probe_id": "IV-PROBE-01",
  "card": "docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01",
  "target_path": "tools/probe_runner.py",
  "payload_old": "    return (\n        carried is not None\n        and carried.command == probe.command\n        and carried.target_path == probe.target_path\n    )\n",
  "payload_new": "    return False\n",
  "command": "python3 -m unittest tests.test_probe_runner",
  "predicted_reddened_tests": ["test_a_matching_command_and_target_is_eligible",
    "test_two_probes_sharing_a_command_and_target_cost_three_runs",
    "test_the_reused_baseline_is_visible_in_the_printed_table",
    "test_an_inherited_baseline_still_refuses_a_probed_side_collapse"]}]}
```

**What this probe proves and what it cannot.** It is the tool measuring itself: the mutation is
applied by `tools/probe_runner.py` to `tools/probe_runner.py`, and the verdict is computed by the same
module. It therefore proves the four named tests are non-inert — they are green with the change and
red without it — but it cannot independently prove the runner's own measurement machinery is sound,
because that machinery produced the reading. The independent half of this verification is the
end-to-end driving recorded under `## Per-card verification` below: six hand-built probe batches
executed against disposable roots outside this repository, where the number of command invocations
was counted by the probe **command itself** appending to a file the runner never reads, and the
provenance was read from the printed table. Those counts do not depend on the runner reporting
anything truthfully about itself.

---

## Per-card verification

### IMPL-01 — Reuse a batch baseline only when it is provably identical, and say when it was ⚠️

**Status:** The batch-economics change is real, correct and independently reproducible, but two
Definition-of-Done criteria do not hold as recorded — the implementation report's probe row and the
"every result records its baseline provenance" visibility rule.

**DoD checklist:**

- [x] **A two-probe spec sharing one command and one target performs 3 command runs, not 4, and each
      result records whether its baseline was measured or inherited** — driven independently. A
      disposable root outside this repository with a fake suite that appends one line to a counter
      file per invocation; `python3 tools/probe_runner.py --spec spec-same.json --root <root>` printed

      ```text
      | `P1` | match | test_alpha | ran=3/3; baseline measured |
      | `P2` | match | test_alpha | ran=3/3; baseline inherited |
      ```

      and the counter file held exactly **3** lines. A 3-probe same-command batch (`## Notes` below)
      cost **4** runs, i.e. N+1.
- [x] **A two-probe spec with different commands still performs 4 runs, and neither result claims an
      inherited baseline** — same root, `spec-diff-cmd.json` differing only in the command string:
      both rows printed `baseline measured` and the counter file held **4** lines. The same holds for
      a shared command against a **different target**: a 3-probe batch (`src/one.py`, `src/two.py`,
      `src/two.py`) cost **5** runs and only the third row inherited — `_reuse_eligible`
      (`tools/probe_runner.py`) reads command **and** target.
- [x] **A batch whose first probe ends `restore-failed` abandons the remainder as today, and no
      carried baseline survives that path** — driven with a *real* restore failure rather than a
      patched one: the probe command chmods the target `0444` and its directory `0555` during the
      mutation window, so both the atomic rewrite and its fallback fail. A 3-probe batch printed
      `P1 restore-failed`, `P2 abandoned`, `P3 abandoned`; the counter file held **2** lines, and no
      row printed any baseline provenance. In `execute()` the `restore-failed` branch `break`s
      before `_carry_forward` is reached, so the carry cannot survive by construction.
- [x] **The `uncollected` refusals still fire on both halves under a carried baseline** — both halves
      driven, and this is the property the card names as most at risk, so it was driven three ways.
      (a) *probed side*: a 3-probe batch where the second probe's mutation collapses collection
      printed `P2 refused — probed-uncollected: … all 3 of the tests it reported were the loader's
      stand-in …; baseline inherited`, on a probe whose **only** command run was the mutated one
      (4 runs for 3 probes). (b) *baseline side*: a batch whose command cannot collect at all
      refused **both** probes with `baseline-uncollected:` and cost **2** runs — the refusal returns
      before the restore check, so `restore_verified` stays false, nothing is carried, and the second
      probe re-measures instead of inheriting a good baseline. (c) *adversarial*: a command that
      drifts **outside** the probe target (it deletes an off-target sentinel after its second run, so
      collection collapses for reasons the target restore cannot see) is still refused —
      `probed-uncollected:` fired on the inheriting probe. A carried baseline did not let a
      non-measurement pass as a measurement in any of the three.
- [x] **The set-difference semantics are unchanged: reddened tests are still reported against a
      baseline of the same command** — driven with a baseline that is already red. A fixture whose
      suite fails `test_beta` in *every* run, including the baseline: all three probes reported
      exactly the test their own mutation reddened (`test_alpha`, `test_gamma`, `test_gamma`) and
      none reported `test_beta`. The inherited baseline carried the same failing set and the same
      count as the measured one (`ran=3/3` on every row).
- [x] **`tools/*` coverage floor still passes at `--fail-under=83`** — measured in this round's
      single staged gate run: `python3 -m coverage report --include='tools/*' --fail-under=83` →
      `tools/probe_runner.py 521 stmts, 67 miss, 156 branch, 18 partial, 86%`;
      `tools/skill_payload_budget.py 97%`; TOTAL **87%**, exit `0`. The implementation report's
      recorded `87.1895%` is consistent with this reading.
- [ ] **A revert probe is specified with its measured reddened set — and note the recursion
      honestly** — **PARTIALLY MET.** The recursion half is met, and met well: the implementation
      report states plainly that the tool measured itself, and says what that does and does not
      prove. The *specification* half is not. Two defects, both measured:
      1. **The recorded reddened set is not the set that payload produces.** `PROBE-H1` names payload
         "`_reuse_eligible` forced to return `False`", command `python3 -m unittest
         tests.test_probe_runner`, verdict `match`, reddened set of **two** tests. Re-executed at the
         result commit through the managed-probe route (`## Probe results` above), that exact payload
         and command reddens **four**: the two recorded, plus
         `test_a_matching_command_and_target_is_eligible` (which asserts `_reuse_eligible` returns
         `True`) and `test_an_inherited_baseline_still_refuses_a_probed_side_collapse` (which asserts
         `results[1].baseline_source == "inherited"`). Both were added by the same commit as the
         production change (`f868d29`), and neither file has been touched since
         (`git log --oneline f868d29..HEAD -- tools/probe_runner.py tests/test_probe_runner.py` is
         empty), so the row cannot be explained by a later tree. A probe predicting the two recorded
         names is a `mismatch`, not the recorded `match`. The likeliest history is that the row was
         measured mid-implementation, before those two tests existed, and never re-measured against
         the shipped tree — which is exactly the failure mode `CLAUDE.md` records for probe
         evidence ("record the reddened **set difference**, not a raw count").
      2. **The payload cell is prose, not a byte-exact payload.** `references/review-lifecycle.md`
         requires "the target path, a byte-exact payload (`old` → `new`), the command, and the
         predicted reddened test set"; "`_reuse_eligible` forced to return `False`" is a description
         a third party must reconstruct. This verifier had to reconstruct it before it could be
         re-executed.
- [x] **`python3 -m unittest tests.test_probe_runner` green, and the module's test count does not
      drop** — run at `HEAD`: `Ran 80 tests … OK`. The pre-change module loads **67** test cases
      (`unittest.defaultTestLoader.loadTestsFromName` over `f868d29^:tests/test_probe_runner.py`), so
      the count rose by 13 and did not drop.

**Additional DoD gap — the visibility rule (card "What to do" §2, and DoD criterion 1's second half).**
The card requires that "a probe whose baseline was inherited must say so". Measured
counter-example: a probe that inherits a baseline and then refuses `mutation-failed:` prints **no**
provenance at all. Driven on a disposable root where the command makes the target's directory
unwritable after the first probe's mutated run:

```text
| `P1` | match   | test_alpha | ran=3/3; baseline measured |
| `P2` | refused | —          | mutation-failed: src/one.py could not be rewritten ([Errno 13] …) |
```

The counter file held **2** lines, so `P2` did inherit — it ran no baseline — and its row does not
say so. `measure()` computes `baseline_source` inside the mutation window but the `payload-inert:`
and `mutation-failed:` returns below it pass neither `baseline_source` nor `restore_verified`. The
field's own comment in `Result` claims it is "Empty when this probe never reached that point (a
validation or containment refusal)", and these two paths are neither: they reach the baseline and
then refuse. The practical cost is bounded — such a row reports no set difference and no `ran=`, so
no reader can draw a wrong measurement from it — but the card's visibility rule is stated without
that exception, and the code's own stated invariant is inaccurate for two paths.

**Tests:**
- Unit: ⚠️ **4/5 of the card's named scenarios have a test.** Present and passing: the two-probe
  same-command case (`BaselineReuseTests.test_two_probes_sharing_a_command_and_target_cost_three_runs`),
  the different-command case (`…test_two_probes_with_different_commands_still_cost_four_runs`, with a
  different-target sibling the card did not ask for), the `restore-failed` tail
  (`…test_a_restore_failed_first_probe_abandons_the_rest_without_a_carried_baseline`), and the
  **probed** half of the `uncollected` pair under a carried baseline
  (`…test_an_inherited_baseline_still_refuses_a_probed_side_collapse`). **Missing:** the card asks
  for "both `uncollected` refusals under a carried baseline", and the `baseline-uncollected:` half
  has no batch-level test. Every one of the four assertions naming that code
  (`tests/test_probe_runner.py` lines 1447, 1459, 1548, 1661) calls `probe_runner.measure(probe,
  root)` directly, passing no `carried` argument — the single-probe shape that predates this card.
  Nothing pins that a probe refused at its baseline hands **nothing** forward and that its successor
  therefore re-measures. Driven by hand here (2 command runs for 2 probes, both refused
  `baseline-uncollected:`, neither claiming an inherited baseline), so the behaviour is correct; it
  is the guard against a future regression that is absent. That matters concretely: `_carry_forward`
  builds its count with `int(result.baseline_ran)`, and `baseline_ran` is `""` on exactly the
  refusal paths that hand nothing on — so a future weakening of the `restore_verified` gate turns
  into a `ValueError`, not a wrong number, and no test would name it.
- Integration: ✅ `python3 -m unittest tests.test_probe_runner` → `Ran 80 tests … OK` at `HEAD`, and
  the `tools/*` coverage floor is recorded below. `ReuseEligibilityTests` (7 cases) pins
  `_reuse_eligible`/`_carry_forward` with no subprocess; `BaselineReuseTests` (6 cases) drives real
  subprocesses through `execute()` and counts real `_run` invocations via
  `mock.patch.object(probe_runner, "_run", wraps=probe_runner._run)` — the half of the evidence that
  does not depend on the tool being correct about itself, and the half this verifier weighted most.
- E2E: N/A (not required by the card).

**Edge cases:**
- ✅ **A command that writes to its own target** — the mutation window still opens before the
  baseline; when the baseline is inherited there is no pre-mutation run for it to guard, and the
  window still spans the mutated run. Driven indirectly by the `restore-failed` fixture above, whose
  command writes to (and locks) the target from inside the window.
- ✅ **The tool is measured by its own mechanism** — stated plainly by the implementation report and
  restated, with what it does and does not prove, under `## Probe results` here.
- ⚠️ **Off-target environment drift** — the reuse premise is stated as "the tree is back exactly
  where that baseline found it", but what is verified byte-for-byte is the *target*, not the
  environment. Driven: a command whose collection depends on a file outside the target still ends in
  a refusal (`probed-uncollected:`), and a mutation that shrinks the collected set is still refused
  (`collection-shrunk:` compares against the inherited count). So the narrowing does not produce a
  false green through collapse. It can, in principle, turn a `match` into a `mismatch` if a drifting
  command grows the failing set between probes — a false alarm, not a false pass. This is inside the
  boundary the source finding drew and is recorded as an observation, not a finding.

**Architecture:** ✅ Changes are confined to the card's declared scope — `tools/probe_runner.py` and
`tests/test_probe_runner.py`, and nothing else
(`git show --stat f868d29` lists exactly those two files). The new code is three small module-level
units (`_CarriedBaseline`, `_reuse_eligible`, `_carry_forward`) plus two optional parameters threaded
through `measure()`/`_run_probe()`/`execute()`; `Result` gained two defaulted fields, so the many
hand-built `Result(...)` fixtures elsewhere in the suite are unaffected. No new refusal code, no
change to the refusal vocabulary, no change to the restore path.

**Notes:**
- The implementation report flags a deviation — a third reuse condition (identical target) not in
  `OP-01`'s prose but present in the guide's "What to do" and DoD ("one command **and** one target").
  Verified as correct and correctly flagged: `_reuse_eligible` reads both fields, the different-target
  batch above measured 5 runs for 3 probes, and `ReuseEligibilityTests.test_a_different_target_is_not_eligible`
  pins it. This is a narrowing of reuse, i.e. conservative, and it follows the guide rather than the
  source report's shorter prose.
- `_carry_forward` is gated on `restore_verified` alone and not on the verdict, so a probe refused
  *after* a verified restore (`probed-uncollected:`, `collection-shrunk:`, a post-mutation timeout)
  still hands its baseline on. Measured: in the 3-probe collapse batch, `P3` inherited from `P2`,
  which had itself inherited and then been refused, and cost one run. That is documented behaviour
  rather than an accident, and it is sound — the refusal concerns the mutated run, not the baseline —
  but it is the one place where "inherited" can be several probes removed from the run that measured
  it, and the printed table does not say how far.

---

## Holistic audit

### Consistency across cards — ✅
One card in this guide. Its declared files (`tools/probe_runner.py`, `tests/test_probe_runner.py`)
are touched by no other card of the parent cycle's wave 3, as the guide's execution plan states, and
`git show --stat f868d29` confirms the card's own commit touched only those two. The round's
integration commit `610c40f` touched three other files (`tests/fixtures/skill-behaviour/context-budget.json`,
`tests/test_runtime_execution_contract.py`, `tests/test_skill_behaviour.py`) — the byte cascade for
sibling cards, not this one.

### Regressions — ⚠️ (not caused by this card; caused by a concurrent sibling session)

The whole gate block was run **once**, with this report staged, per the report-staging contract as it
stands in `impl-verify/SKILL.md` at this commit.

**Python block** — `python3 -m coverage run --branch -m unittest discover -s tests -t .` →
`Ran 1019 tests in 646.725s`, `FAILED (failures=1)`. The four coverage floors all pass:
`references/finding_guard.py` **93%** (floor 91), `tools/*` **87%** (floor 83),
`references/scratch_workspace.py` **84%** (floor 83), `references/review-cycle-phase-contract.py`
**85%** (floor 85). `python3 references/finding_guard.py check --root . --base HEAD` →
`ok (604 findings, 353 cards, 215 open); compared 592 of 592 artifacts against the base`, exit `0`.
`python3 tools/skill_payload_budget.py` → `total: 363529 B`, largest `design-prototype (43714 B)`,
both recorded exemptions still current, exit `0`. `ruff format --check` → `130 files already
formatted`. `ruff check` → `All checks passed!`. `mypy` → `Success: no issues found in 6 source
files`. `shellcheck --severity=error` over every tracked `*.sh` → exit `0`.

**The one failure is not this report's and not this card's, and that was separated by measurement
rather than asserted.** It is
`ProbeResultsReportTests` in `tests/test_runtime_execution_contract.py`, whose subject set is
"staged-new or untracked artifacts under `docs/`" — which during this run included a *different*
session's verification report, staged into the shared index while this suite was running:
`docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2037.md`,
row `VPROBE-02`, "reports a count where the template requires the set difference". The contract's
failure path is to unstage the report and re-run to separate a report defect from a tree defect;
unstaging another live session's artifact from the shared index would have interfered with it, so the
same separation was made without touching the index — the module's own helpers were applied to both
reports directly:

```text
…-probe-baseline-per-batch-…-verify-report-20260818-2028.md   missing_columns: []  rows_recording_a_count: []
…-card-source-shorthand-…-verify-report-20260818-2037.md      missing_columns: []  rows_recording_a_count: ['`VPROBE-02`']
```

So this report passes the check that reddened, and the tree carries no defect from this card. The
sibling report's row is that session's to repair and is deliberately not adopted as a finding here.

**Node block**, Node 22 first on `PATH` for both blocks (`node v22.22.3`, `npm 10.9.8`) —
`npm ci` → `found 0 vulnerabilities`; `node quality/check-npm-audit.js …` → `npm audit policy
accepted 0 advisory paths with 0 approved exceptions`; `timeout 900 npm run test` →
`# tests 310 / # pass 306 / # fail 0 / # skipped 4`; `npm run test:coverage` →
`{"status":"passed","tests":310,…}`; `npm run format:check` → `All matched files use Prettier code
style!`; `npm run lint` → clean. Nothing in either block regressed.

`tests.test_probe_runner`, the module this card owns, is green on its own at `HEAD`:
`Ran 80 tests in 8.874s … OK`.

**One thing the staged-run contract cannot close, stated rather than hidden.** The numeric cells in
`## Dashboard` and in this section are values *produced by* that run, so they could not exist in the
file the run read. Everything a content-level gate reads — the probe table, the tier field, the card
table, the Handoff — was final and staged before the run started (the block was restarted from
scratch once, precisely so that it measured the final prose rather than a draft). After the numbers
were transcribed the report was re-staged and the four report-reading modules were re-run over the
final content; their results are recorded here:
`tests.test_report_content_contract` → `Ran 45 tests … OK`; `tests.test_lightweight_contract` →
`Ran 39 tests … OK`; `tests.test_skill_behaviour` → `Ran 128 tests … OK`;
`python3 references/finding_guard.py check --root . --base HEAD` →
`ok (604 findings, 353 cards, 215 open); compared 592 of 592 artifacts against the base`, exit `0`.
`tests.test_runtime_execution_contract` is still `FAILED (failures=1)` on the sibling session's row
alone — re-checked against the final content, this report reads `missing_columns: []` and
`rows_recording_a_count: []`.

### Missed aspects — ✅
`OP-01` is the guide's only source finding and its four asks map one-to-one onto the card: reuse
under identical command + verified restore, visible provenance, unchanged `restore-failed`
abandonment, unchanged set-difference semantics. The source report's `## Boundary` explicitly forbids
weakening restore verification, reusing across different commands or targets, changing set-difference
semantics, or altering the abandonment path; each was checked above and none moved. `OP-01`'s own
`## Expected effects` row asks for "`4` runs for 2 probes … and no result records whether its
baseline was measured or inherited" to become the reused shape; re-read at the result commit the
same reading now gives **3** runs and rows reading `baseline measured` / `baseline inherited`, so the
finding's own observable moved in the direction it asked for.

### Implementation cleanliness — ✅
No debug or WIP residue in the diff, no commented-out code, no new `TODO`/`FIXME`/`XXX` in either
changed file. Documentation was updated where this repository keeps it — the module docstring gained
a paragraph stating the reuse rule and citing `OP-01`, and both new helpers and the two new `Result`
fields carry rationale comments. No migrations are involved.

### Quality metrics — ✅
Coverage replaced the plain test command rather than doubling it, per
`references/quality-feedback-loop.md`'s execution ladder: the one command run was
`python3 -m coverage run --branch -m unittest discover -s tests -t .`, and `Tests passing` in the
dashboard is read from that run. No selector or environment guard was substituted — `PATH` carried
Node 22 first, which is the environment both blocks require on this host.

Scope of the changed files, from the implementation report's own results and confirmed by
`git show --stat f868d29`: `tools/probe_runner.py` and `tests/test_probe_runner.py`.
Branch coverage of the changed production file is **86%** (521 statements, 67 missed, 156 branches,
18 partial); the `tools/*` aggregate is **87%** against a floor of 83, so the card's own DoD line
holds and the floor has headroom. That is a rise, not a regression: the module grew by 230 changed
lines and the aggregate is above the floor the card was required to keep. No mutation-testing script
is configured for Python here; the revert probe under `## Probe results` is this repository's
substitute, and it was re-executed independently rather than read from the implementation report.

### Security & performance of new code — ✅
No new input surface: `_CarriedBaseline` is an internal frozen dataclass built only from a `Probe`
this process already validated and a `Result` this process just produced; nothing new is read from
the spec, the environment, or the command's output. No new subprocess, no new file write, no new
path resolution — containment and the atomic-write path are untouched. The performance change is the
point of the card and is bounded correctly: a same-command, same-target batch of N probes costs N+1
command runs instead of 2N (measured: 3 for 2, 4 for 3), and a batch mixing commands or targets pays
the old cost (measured: 4 for 2, 5 for 3). No loop, retry, or unbounded accumulation is introduced;
the carried value is a single dataclass replaced each iteration.

---

## Findings (sorted by severity)

None. This verification emitted no target `IV-nn`.

All three gaps found are Definition-of-Done / test-scenario gaps on a live current-guide card,
which `impl-verify`'s own contract routes to selective repair on the **same** guide rather than to
new finding lineage: "an ordinary dirty card row does not justify an IV". None needs research a
repairing agent does not already have:

1. re-run the revert probe against the shipped tree and record its byte-exact payload and its actual
   reddened set (the spec under `## Probe results` above is re-executable as written);
2. carry `baseline_source` onto `measure()`'s `payload-inert:` and `mutation-failed:` returns, or
   narrow the card's visibility claim and the `Result` field's own comment to match what the code
   does; and
3. add the missing batch-level test for the `baseline-uncollected:` half under a carried baseline.

The committed implementation report is immutable and is not edited; the repair lands in a **new**
implementation report bound to this verification-chain head.

## Recommendation

⚠️ **Selective repair required** — exact repair set `{IMPL-01}` remains on
`docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md`.
Run
`/start-impl docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md IMPL-01 docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2028.md`.

## Suggested CLAUDE.md Updates

### Known Issues Updates
None. No card closed a Known Issue and no regression was found.

### Pattern Clarifications
- **Gotchas / probe evidence:** the existing gotcha warns that a probe's command must be executable
  as written and that "it failed" is not evidence. This round adds the neighbouring failure: a probe
  whose *reddened set* was measured before the round's own tests existed reads as a confident
  `match` forever. Re-measure a probe row against the tree the round actually ships, not against the
  tree it was drafted on — the integrator, not the author, is the one who can see both.

### New Patterns to Document
- **Probe rows carry a byte-exact payload, not a description of one.**
  `references/review-lifecycle.md` already requires it; the shape that slips through is a
  `Payload (old → new)` cell written as prose ("X forced to return `False`"), which validates as a
  sentence and cannot be re-executed. Recording the spec JSON verbatim beside the row makes the row
  reproducible by a third party.

## Suggested Memory Updates
None.

## Next step

Selective repair of `{IMPL-01}` on the same guide, using the `/start-impl` command under
`## Recommendation`, then a fresh independent `/impl-verify` against that newer implementation
report with this report as its `Previous verification-chain head`.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md`, `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-impl-report-20260818-2001.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01`
- State: `partial`
- Evidence: `1b66985fc7f04340a83ba4dec0cbafbec383976f`; `python3 references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 1b66985fc7f04340a83ba4dec0cbafbec383976f --owner verifier:impl-verify-probe-baseline-20260818-2015 --spec iv-probe-spec.json --max-live-owners 2 --max-managed-bytes 1500000000 --min-free-bytes 3000000000 --json` → `match` on 4 reddened tests; `python3 -m unittest tests.test_probe_runner` → `Ran 80 tests … OK`
- Next: `/start-impl docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md IMPL-01 docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2028.md`
