# Inline repair: a trivial finding fixed in place

Read on demand when the orchestrator — for a toolkit defect, the commissioned session — holds a
small fix or a missing test for an open finding. Inside the bound below the fix
replaces a guide round; everything else takes the full route. The operator's standing authorization is
`docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`, with the
choices `G-129`..`G-132`, `G-136` and `G-137` of
`docs/audits/operator-decisions-20261030-1405-root1-choices-and-v33-admission.md`.

- **Subjects.** An open `IV-nn` or `EFF-nn` of the running cycle's chain, or a finding admitted into
  the running version under G-64
  (`docs/audits/operator-decisions-20261023-1242-v9-native-close-repair-run.md#G-64`). Never a
  finding an active card plans.
- **The bound.** The operator raised it on 2026-12-30, as relayed by the supervising session.
  One commit may change up to two primary files, with at most 20 added and 20 removed lines
  across both. The finding's own `## Findings` or `## Expected effects` row names at least one.
  One supplementary test file may have unlimited additions and at most 3 removed lines.
  In a test-only repair a named test may take the primary budget instead.
  The same bound applies at staged
  admission and committed validation. Lifecycle artifacts and dependency manifests are excluded.
  Each attempt meets the bound by itself; their number has no limit. The finding's published `Read how` is an executable command.
- **The commit.** Stage the fix, then commit it through the inline form of the index-commit route:

  ```text
  python3 <resolved-toolkit>/tools/lifecycle_gate_dispatch.py --root <repository> --commit-index --inline-repair <exact path#ID> --message-file <file>
  ```

  It refuses, with HEAD and the index unchanged, unless the finding is open as `unplanned` or
  `known limitation` (see `references/review-lifecycle.md` → `## Finding decisions`), its
  `Read how` holds a backticked command and the index meets the bound. It then runs the targeted
  gate: the command declared at HEAD, behind `--allow-project-gate`
  (`full-measurements.md` → `## The gate declaration`); with none declared, `unittest` modules,
  refusing a staged Python file none reaches: all for a staged non-`.py` path outside `docs/` or
  a package `__init__.py`, else the staged ones and those importing or loading a staged module.
  The staged paths' reader sweeps follow, and it commits with the trailer
  `Inline-repair: <exact path#ID>`. The full gate still runs at the next close, verification and
  release.
- **The closure.** An ordinary eight-cell `landed` row. Its `Read how` is the finding's own reading
  (for a missing test, the new test's revert probe); it names the attempt whose commit moved the
  reading. Its `Value at decision` records the readings
  at `<commit>^` and at `<commit>`, which differ; its `Confirmed by` names the operator's standing
  authorization above. It is not a proposed decision row, so `review-cycle`'s first operator gate
  and the Goal condition's proposed-decision stop do not fire on it. The guard refuses and strips
  the row when its trailered commit leaves the bound. After committing the row write the next
  observation, or `repair-preflight` and `resume` refuse. The `landed` row of a temporary patch closes
  the symptom's finding and never the root finding.
- **Independence.** The orchestrator never marks a card `verified`. A fresh independent
  verification re-measures each card whose declared scope the commit touched, and the closing
  outcome re-reads every inline `landed` row for a finding of this cycle. For a finding of another
  report, its decision row closes it and the closing outcome does not measure it. An inline repair
  committed after the last closing outcome owes one closing-outcome pass over its row before the
  cycle completes if its finding belongs to this cycle.
- **Placement.** Both sides of the G-64 cut-off, and after it only what G-64 already admits. Never
  between a protected verifier's or outcome owner's start and its report commit, between a wave's
  prepare and its close, or during `close-round`. No severity is excluded.
- **Another attempt.** After a failed gate or a reading that does not move, try again in place, each
  attempt as its own commit inside the bound.
- **Escalation.** Anything outside the bound, or any judgment call (a DoD reading, a scope choice),
  takes the full route.
- **P1.** Integration-owner patches and operator-confirmed `landed` fixes take the same targeted
  gate through `--commit-index --targeted-gate`, without the bound and without the trailer.
