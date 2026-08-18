# Implementation Report — probe baseline repair, re-measuring `PROBE-R2a`

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md`
- **Source report:** `docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-1443.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** repair
- **Verification feedback:** `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2233.md`
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2233.md`
- **Newest prior implementation evidence:** `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-impl-report-20260818-2204.md`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01`
- **Result commit:** `uncommitted` at authoring time; committed with this report (a `docs:` commit — this round changes no production or test file)
- **Toolkit version:** 9.0.0
- **Runtime and workspace mode:** Claude Code, launched by an orchestration script for a single card in
  an isolated Git worktree; single-agent sequential (no further sub-agents spawned from here).
- **Reasoning tier applied:** card tier `standard`/`default`, model **Sonnet 5** (this session's own
  runtime statement). The effort half is **not resolvable from inside this session** — it was launched
  by the orchestration script and no live enumeration was reachable here — so it is recorded as
  unresolved rather than assumed, per `references/runtime-execution.md`'s off-scale/unresolvable
  branch, and is never folded into the model half to make the row look complete.
- **Agent bases:** first read `3cdd818ab72c57f3daac2abe4778a6c3ab14a990` (tree clean); fast-forwarded
  via `git merge --ff-only 377c5f3971877af7b7e093e6a72f5087709501d9` to the orchestrator's stated
  expected base, which was an ff-only ancestor-descendant relationship (`git merge-base --is-ancestor
  3cdd818… 377c5f3…` → exit 0).
- **Baseline tests:** not independently re-measured this round — the orchestrator's task explicitly
  scoped this repair to targeted suites only and reserves the full-suite run for its own integration
  pass. Last known full-suite count, from the admitted verification-chain head
  (`…-verify-report-20260818-2233.md`, measured by the orchestrator after the verifying agent died mid-gate):
  Python **1024** (`OK`); Node **310** (306 pass, 0 fail, 4 skipped).
- **Final tests:** unchanged from that count — this round touches no test file. Self-measured this
  round: `tests.test_probe_runner` **83/83** `OK` (module count did not drop from the chain head's 83);
  `tests.test_runtime_execution_contract` **61/61** `OK`. Full-suite re-verification is deferred to the
  orchestrator's integration pass, per instruction.
- **Branch coverage (changed files):** N/A — no production or test file changed this round; the
  round's only change is this report.
- **Mutation score (changed files):** N/A — same reason.
- **Managed-probe capacity evidence:** `not applicable` — the probe below was run directly with
  `python3 tools/probe_runner.py` inside this already-isolated worktree, not through the managed
  `references/scratch_workspace.py` route.
- **Managed-probe owner closeout:** `not applicable` — same reason.
- **Source-integrity evidence:** measured immediately before staging this report, in a worktree shared
  by a concurrent multi-agent wave (11 sibling agents on other guides, per the launching task) — so the
  raw worktree/tag/branch counts below are **not** zero and are recorded as observed rather than forced
  to the single-agent shape: `git worktree list | tail -n +2 | wc -l` → `12`; `git tag -l 'impl-save/*'
  | wc -l` → `5`; `git branch --list 'worktree-wf_*' | wc -l` → `12`. None of those are this agent's —
  this worktree owns no tag or branch of its own until the commit below, and `git status --porcelain`
  was empty both immediately before and immediately after the probe run (see `## Probe results`).
- **Final post-join global audit:** `python3 references/finding_guard.py check --root . --base HEAD` →
  `ok (606 findings, 390 cards, 171 open); compared 600 of 600 artifacts against the base` (measured
  before this report existed on disk, i.e. against the base this agent started from; re-run after
  commit below).
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01` | implemented | this report's commit; `PROBE-R2a` re-specified with an unambiguous payload, executable as written, `match`, reddening exactly the two tests it now names |

Fix level: none — no code change. The DoD line the previous verification found dirty is about the
round's own evidence (a revert-probe *specification*), not about `tools/probe_runner.py`'s behaviour,
and the verifier already independently re-measured that behaviour as correct on both repaired paths.

## What was wrong with the previous `PROBE-R2a` row, and what changed

`…-impl-report-20260818-2204.md`'s `## Probe results` table specified `PROBE-R2a` with
`payload_old` = `` `                baseline_source=baseline_source,\n` `` — a line that occurs
**twice** in `tools/probe_runner.py` (the `payload-inert:` return and the `mutation-failed:` return, at
lines 1135 and 1152, unchanged since `3a5a9e5` and still true at this report's base). Fed to
`tools/probe_runner.py` verbatim it is refused `payload-ambiguous`, not measured. Its
`Reddened (set difference)` cell then read "the provenance test for the `mutation-failed:` path" —
singular prose naming no test, where re-execution measures **two**. Both defects were newly measured
and recorded by the independent verification at `…-verify-report-20260818-2233.md` (`## Per-card
verification`, DoD line "A revert probe is specified with its measured reddened set").

**That report is committed and immutable and this repair does not touch it** — the defective row
stands as the record of what was claimed. This repair instead re-specifies the same probe, under the
same ID, in this new report, with a payload that names exactly one site.

The fix is disambiguation, not relocation: `payload_old` now carries the two preceding comment lines
unique to the `mutation-failed:` block (`# confirmed, so \`restore_verified\` stays \`False\` and
nothing` / `# carries forward.`) ahead of the same `baseline_source=baseline_source,` /
`restore_verified=False,` lines the previous row named alone. Uniqueness was checked before writing the
spec, not assumed:

```text
$ python3 -c "
content = open('tools/probe_runner.py', encoding='utf-8').read()
payload_old = (
    '                # confirmed, so \`restore_verified\` stays \`False\` and nothing\n'
    '                # carries forward.\n'
    '                baseline_source=baseline_source,\n'
    '                restore_verified=False,\n'
)
print('occurrences:', content.count(payload_old))
"
occurrences: 1
```

Preflighted with `--validate-only` before the batch ran, then run for real. Working tree was clean
(`git status --porcelain` empty) immediately before and immediately after — the runner's own restore
independently confirmed:

```text
$ python3 tools/probe_runner.py --spec probe-r2a-spec.json --root . --validate-only
| Probe | Verdict | Reddened (set difference) | Detail |
|---|---|---|---|
| `PROBE-R2a` | valid | — | — |

$ git status --porcelain
(empty)

$ python3 tools/probe_runner.py --spec probe-r2a-spec.json --root .
| Probe | Verdict | Reddened (set difference) | Detail |
|---|---|---|---|
| `PROBE-R2a` | match | test_a_mutation_failed_refusal_still_shows_which_baseline_it_used, test_an_inherited_baseline_still_shows_its_provenance_after_a_mutation_failed_refusal | ran=83/83; baseline measured |
exit=0

$ git status --porcelain
(empty)
```

The mutation removes the whole provenance block (both keyword arguments plus the two disambiguating
comment lines) from the `mutation-failed:` return only — the same site the previous head's row named,
correctly identified this time — reverting exactly the visibility fix `3a5a9e5` added there. The
reddened set names both tests the removal actually breaks: `_MutationFailedProvenanceTests` covers the
fresh-baseline half (`test_a_mutation_failed_refusal_still_shows_which_baseline_it_used`) and the
inherited-baseline half (`test_an_inherited_baseline_still_shows_its_provenance_after_a_mutation_failed_refusal`)
of the same repaired return; removing its two keyword arguments reddens both, and the runner's own
report shows exactly those two names and no others.

**No production or test code change was needed.** The probe proves the shipped code (`3a5a9e5`,
unchanged since) is still correct — the previous round's defect was in how the row was written, not in
what it was measuring, and the independent verification already established that separately (drives
A–E, disposable roots, outside the tool). This report's contribution is a specification that is
executable as written, closing the one DoD line that was still open.

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-R2a` | `…#IMPL-01` | `tools/probe_runner.py` | `                # confirmed, so \`restore_verified\` stays \`False\` and nothing\n                # carries forward.\n                baseline_source=baseline_source,\n                restore_verified=False,\n` → `` (the whole provenance block removed from the `mutation-failed:` return) | `python3 -m unittest tests.test_probe_runner` | match | `test_a_mutation_failed_refusal_still_shows_which_baseline_it_used`, `test_an_inherited_baseline_still_shows_its_provenance_after_a_mutation_failed_refusal` |

## Architectural changes

None.

## Warnings

- **The tool still measures itself.** This probe mutates `tools/probe_runner.py` and its verdict is
  computed by the same module, exactly as `…-impl-report-20260818-2204.md`'s `## Warnings` and
  `…-verify-report-20260818-2233.md` both already state. This report adds no independent evidence
  beyond what that verification already produced on disposable roots outside the repository (drives
  A–E); it only makes the self-measuring probe's own specification executable and its claim checkable.

## CLAUDE.md Changes Made

None. `…-verify-report-20260818-2233.md#IV-01` and its `### Pattern Clarifications` /
`### New Patterns to Document` sections already record the general lesson (a payload must be
byte-exact **and** unique; a `Reddened (set difference)` cell must name identifiers, and the guard
that reads it should require them). That finding is outside `IMPL-01`'s declared scope
(`tools/probe_runner.py`, `tests/test_probe_runner.py`) and is not this card's to fix; the guide's own
`Handoff` already routes it to `/impl-guide` separately.

## Deviations from plan

None beyond the plan's own boundary: the guide's DoD line asked for a revert probe "specified with its
measured reddened set." The card's production code needed no further change — the verifier already
independently confirmed both repaired paths correct outside the tool — so this round's only artifact is
a corrected specification. The previous round's third gap (`PROBE-H1` in
`…-impl-report-20260818-2001.md`) remains correctly untouched: that report is committed and immutable
and this repair does not cite or alter it.

## Failed / skipped cards

None.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-impl-report-20260818-2357.md`.
- `IV-01` from `…-verify-report-20260818-2233.md` is out of this card's scope
  (`tests/test_runtime_execution_contract.py`) and is not addressed here; it is planned separately
  through `/impl-guide` per that report's own `## Recommendation`.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md`
- Scope: `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md#IMPL-01`
- State: `implemented`
- Evidence: this report's own commit (see `Result commit` above) — `python3 tools/probe_runner.py --spec probe-r2a-spec.json --root .` → `PROBE-R2a` `match`, reddening exactly
  `test_a_mutation_failed_refusal_still_shows_which_baseline_it_used` and
  `test_an_inherited_baseline_still_shows_its_provenance_after_a_mutation_failed_refusal`;
  `python3 -m unittest tests.test_probe_runner` → `Ran 83 tests … OK`;
  `python3 -m unittest tests.test_runtime_execution_contract` → `Ran 61 tests … OK`
- Next: `/impl-verify docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752.md docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-impl-report-20260818-2357.md`
