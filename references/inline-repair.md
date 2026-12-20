# Inline repair: a trivial finding fixed in place

Read on demand when the orchestrator holds a one-line fix or a single missing test for an open
finding. Inside the bound below the fix replaces a guide round; everything else takes the full
route. The operator's standing authorization is
`docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`, with the
choices `G-129`..`G-132`, `G-136` and `G-137` of
`docs/audits/operator-decisions-20261030-1405-root1-choices-and-v33-admission.md`.

- **Subjects.** An open `IV-nn` or `EFF-nn` of the running cycle's chain, or a finding admitted into
  the running version under G-64
  (`docs/audits/operator-decisions-20261023-1242-v9-native-close-repair-run.md#G-64`). Never a
  finding an active card plans.
- **The bound.** One commit holding at most one primary file named in the finding's own
  `## Findings` row or `## Expected effects` row, with at most 3 added and 3 removed lines, plus at
  most one supplementary test file with unlimited additions and at most 3 removed lines. A test,
  including a newly added test, may fill the primary slot if it is named and meets both primary
  limits. Two test paths require one to fill that primary slot. The same bound applies at staged
  admission and committed validation. Lifecycle artifacts and dependency manifests are excluded.
  One inline attempt per finding. The finding's published `Read how` is an executable command.
- **The commit.** Stage the fix, then commit it through the inline form of the index-commit route:

  ```text
  python3 <resolved-toolkit>/tools/lifecycle_gate_dispatch.py --root <repository> --commit-index --inline-repair <exact path#ID> --message-file <file>
  ```

  It refuses, with HEAD and the index unchanged, unless the finding is open and unplanned, its
  `Read how` holds a backticked command and the index meets the bound, and it refuses a staged
  Python file no test module reaches. It then runs the targeted gate — every test module when a
  staged path outside `docs/` is not a `.py` file or is a package `__init__.py`, because a test reads, runs or
  fingerprints such a file by path and no import names it; otherwise the staged test modules and
  every test module importing a staged module or loading it from its file, plus the
  prose-assertion sweep whenever a test file is staged; and the corpus sweeps of the readers the
  staged paths select, narrowed to those paths — and commits with the trailer
  `Inline-repair: <exact path#ID>`. The full gate still runs at the next close, verification and
  release.
- **The closure.** An ordinary eight-cell `landed` row. Its `Read how` is the finding's own reading
  (for a missing test, the new test's revert probe); its `Value at decision` records the readings
  at `<commit>^` and at `<commit>`, which differ; its `Confirmed by` names the operator's standing
  authorization above. It is not a proposed decision row, so `review-cycle`'s first operator gate
  and the Goal condition's proposed-decision stop do not fire on it. The guard refuses and strips
  the row when its trailered commit leaves the bound.
- **Independence.** The orchestrator never marks a card `verified`. A fresh independent
  verification re-measures each card whose declared scope the commit touched, and the closing
  outcome re-reads every inline `landed` row. An inline repair committed after the last closing
  outcome owes one closing-outcome pass over its row before the cycle completes.
- **Placement.** Both sides of the G-64 cut-off, and after it only what G-64 already admits. Never
  between a protected verifier's or outcome owner's start and its report commit, between a wave's
  prepare and its close, or during `close-round`. No severity is excluded.
- **Escalation.** Anything outside the bound, a second attempt, a failed gate, a reading that does
  not move, or any judgment call (a DoD reading, a scope choice) takes the full route.
- **P1.** Integration-owner patches and operator-confirmed `landed` fixes take the same targeted
  gate through `--commit-index --targeted-gate`, without the bound and without the trailer.
