# Implementation Guide — probe repo shapes, coverage, and effect-reader repair

**Toolkit version:** 8.2.0
**Source:** `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md`
**Generated:** 2026-08-17 09:32:00
**Severity filter:** medium
**Start profile:** default

## Triage notes

Four `OP` rows clear the filter and become five cards. The guide additionally plans the four open
`EFF` refs emitted by the previous cycle's outcome review and one open `LCR` row that the coverage
work necessarily covers; none of those five is below the filter's reach — they are existing open
findings whose remediation this round performs, cited as exact sources on the cards that do it.

Subject-recurrence count (Step 1.7):

| Subject | Prior cycles | What that cycle changed | What it emitted afterwards |
|---|---|---|---|
| What the checkout estimator refuses (`IMPL-01`…`IMPL-03`) | 1 | `references/scratch_workspace.py` and its contract tests, via `…-2154.md#IMPL-12` — bounded `text`/`eol`/submodules, and introduced the `core.sparseCheckout` refusal by name | closed `#LCR-10`; the remaining shapes were explicitly left in scope for a later decision, not missed |
| Coverage of the managed-probe module (`IMPL-04`, `IMPL-05`, `IMPL-07`) | 1 | the four published gate blocks, via `…-2154.md#IMPL-15` — added the floor at the measured value | closed `#CR-03`; raising the number was never that card's scope, which said so |
| Admissibility of expected-effect readers (`IMPL-06`) | 1 | nothing in product code — the previous cycle authored the defective rows and its outcome review measured them | emitted `EFF-01`/`EFF-02`/`EFF-03` and the v13 `EFF-01`; this is the first cycle to act on them |

No arm of the recurrence gate fires: one prior cycle per subject, each changed product files, and
none emitted a repeat finding about its own subject twice.

## Cards

### IMPL-01: Neutralise declared checkout filters instead of refusing them

**Source:** `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — checkout estimation and materialisation
**Reasoning tier:** high
**Requires:** isolated workspace

#### Context
`_estimate_checkout_capacity` refuses `filter=lfs` by name and every other filter as "custom checkout
filters cannot be estimated safely". Both refusals exist because a smudge program's output size
cannot be bounded from Git metadata, and the LFS one additionally because its smudge writes into
shared `.git/lfs`, which the probe boundary forbids.

Neutralising the filter removes both reasons at once. Measured on a disposable repository with an
expanding smudge program: blob 18 bytes, ambient checkout **43 bytes** with the project's program
executed, neutralised checkout **exactly 18 bytes** with nothing executed.

#### What to do
1. Collect the declared filter names the attribute pass already reads, instead of raising on them.
2. Neutralise each per command wherever the workspace materialises content — the `worktree add` and
   the `reset --hard` inside `_materialize_overlay` both run smudge. Use the same per-command `-c`
   shape `_TRUSTED_MUTATION_CONFIG` already uses. **Never write shared Git configuration**; the
   lifecycle contract forbids it and the whole point is that the probe touches nothing shared.
3. For LFS, the neutralised checkout holds the pointer file. That is correct and is what makes the
   size exact — say so in the estimate's `method` so a report reader is not surprised that an LFS
   asset is a pointer.
4. Keep `materialized_size = blob_size` for a filtered path; with smudge neutralised it is exact
   rather than a bound.
5. Record the neutralised filter names and their count in `method`.

#### Scope
- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`

#### Definition of Done
- [ ] The `OP-01` shape reader prints `admitted` for `custom-filter` and for `lfs`
- [ ] A test proves the project's smudge program does **not** execute during allocation, in the marker shape `tests/test_foreign_repo_gate.py` already uses for `core.fsmonitor`
- [ ] A test proves `.git/lfs` under the source repository is byte-identical before and after
- [ ] The recorded estimate is never smaller than the bytes the checkout actually put on disk
- [ ] No shared Git configuration is written — assert the source repository's local config is unchanged

#### Edge cases
- A path declaring a filter that is not configured anywhere (nothing to neutralise; must still admit).
- A filter name needing shell-unsafe quoting — the argv is a list, keep it one.

#### Test scenarios
- **Unit:** estimate a filtered path and compare against the materialised size.
- **Integration:** full `prepare()` on both shapes, then `audit --assert-clean`.

#### Dependencies
- Blocked by: none. Blocks: IMPL-05, IMPL-07.

---

### IMPL-02: Admit a sparse checkout and check what actually materialised

**Source:** `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md#OP-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — checkout estimation and materialisation
**Reasoning tier:** high
**Requires:** isolated workspace

#### Context
`core.sparseCheckout` refuses by name because `git worktree add` copies `info/sparse-checkout`, so
the full-tree estimate describes a tree that never materialises. But sparse checkout materialises a
**subset** — the full-tree figure is already an upper bound and never under-reports, which is the
only property the estimate owes. The genuine risk is different and currently unnamed: a probe target
outside the cone passes spec validation, because that reads `cat-file blob`, and then is absent on
disk.

#### What to do
1. Admit instead of refusing. Keep the full-tree figure and record in `method` that sparse checkout
   is enabled and the number is a full-tree upper bound, so nobody reads it as a measurement of the
   checkout.
2. Add a post-allocation check that every required regular path — probe spec targets and declared
   overlays — exists in the materialised checkout, refusing by name when one does not. Name the
   missing path.
3. That check is worth having regardless of sparse checkout; do not condition it on the config.

#### Scope
- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`

#### Definition of Done
- [ ] The `OP-02` shape reader prints `admitted` for `sparse`
- [ ] A probe target inside the cone runs normally end to end
- [ ] A probe target **outside** the cone refuses by name, and the message names the path
- [ ] `method` states that the estimate is a full-tree upper bound when sparse checkout is enabled
- [ ] The post-allocation check runs for a non-sparse repository too

#### Edge cases
- Cone mode and non-cone patterns; an empty `info/sparse-checkout`.
- A declared overlay leaf that is legitimately absent at the pinned SHA — that is already an allowed shape and must stay allowed.

#### Dependencies
- Blocked by: IMPL-01 (same file). Blocks: IMPL-05, IMPL-07.

---

### IMPL-03: Bound `working-tree-encoding` instead of refusing it

**Source:** `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md#OP-03`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — checkout estimation and materialisation
**Reasoning tier:** standard
**Requires:** isolated workspace

#### Context
A declared `working-tree-encoding` refuses because a re-encode's output size depends on the blob's
own code points. It is boundable: any encoding Git targets through iconv emits at most four bytes per
Unicode code point and a UTF-8 blob carries at least one byte per code point, so `blob_size * 4` plus
a byte-order mark bounds every target encoding. The module already has two worst-case bounds with
their derivations written beside them — `_line_ending_worst_case` and `_ident_worst_case`.

#### What to do
Add a third worst-case helper in the same shape, with the derivation in its docstring, apply it to a
path declaring `working-tree-encoding`, and count those paths in `method` the way the other two
bounds are counted.

#### Scope
- Files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py`

#### Definition of Done
- [ ] The `OP-03` shape reader prints `admitted` for `encoding`
- [ ] The recorded estimate is never smaller than the materialised size for a UTF-16 path
- [ ] `method` counts the encoding-bounded paths
- [ ] The derivation is written where the bound is, not only in this guide

#### Edge cases
- A path declaring both an encoding and `text` — the bounds compose; make the order explicit and test it.

#### Dependencies
- Blocked by: IMPL-02 (same file). Blocks: IMPL-05, IMPL-07.

---

### IMPL-04: Add the in-process harness for the `run-probes` CLI

**Source:** `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md#OP-04`
**Source:** `docs/audits/latest-changes-review-20260816-2146.md#LCR-18`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — managed-probe entry point measurement
**Reasoning tier:** standard

#### Context
Every `run-probes` case in the entrypoint suite spawns a real subprocess, so `main()`'s whole
run-probes branch reads as uncovered while being well tested. CLAUDE.md already records this exact
lesson for `tools/probe_runner.py`: "the fix is the second harness, not a lower floor". The
consequence here is that the module's coverage number understates it, and the floor `IMPL-07` will
set would be sized against a wrong figure.

#### What to do
Add the in-process harness `run_guard_in_process` in `tests/test_finding_guard.py` already models —
patch `sys.argv`, redirect stdout/stderr through context managers, call `scratch_workspace.main()`
in-process. **Keep every existing subprocess case**: they prove the shipped entry point runs; the
in-process ones prove what it returns and prints.

#### Scope
- Files: `tests/test_managed_probe_entrypoint_contract.py`

#### Definition of Done
- [ ] `main()`'s `run-probes` and `audit` branches appear as covered
- [ ] The existing subprocess cases still pass unchanged
- [ ] No state leaks between tests — argv and streams restored through context managers

#### Dependencies
- Blocked by: none. Blocks: IMPL-07.

---

### IMPL-05: Execute the safety refusals that guard the destructive Git verbs

**Source:** `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md#OP-04`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — checkout estimation and materialisation
**Reasoning tier:** high
**Requires:** isolated workspace

#### Context
121 of 148 `raise ScratchWorkspaceSafetyError` arms never execute, concentrated in
`_repair_exact_relocated_git_pointer` (10), `_snapshot_declared_overlays` (10),
`_sanitize_worktree_attributes` (9) and `_estimate_checkout_capacity` (8). These are what keep
`git clean -ffdx` and `worktree remove --force` pointed at a toolkit-owned lease rather than a user
path, and no gate would notice if a refactor removed one.

#### What to do
1. Start with the removal and relocation-repair paths — `_repair_exact_relocated_git_pointer` and
   `_remove_registered_path`. They decide whether a forced removal may proceed and are the ones with
   real consequence.
2. Then `_snapshot_declared_overlays` and `_sanitize_worktree_attributes`.
3. Drive each refusal through the real API against a disposable repository, the way the suite already
   does. **Do not** reach in and call private helpers with hand-built arguments where a real path
   exists — a refusal proven only by direct invocation does not prove the caller can reach it.
4. Where a refusal is genuinely unreachable through any public path, say so in the implementation
   report rather than manufacturing a call — an unreachable arm is a finding for a later round, not
   a coverage target.

#### Scope
- Files: `tests/test_scratch_workspace_contract.py`

#### Definition of Done
- [ ] Unexecuted refusal arms drop materially from 121; state the exact number reached and which functions remain
- [ ] Every arm covered is reached through a public entry point, not a private call
- [ ] Any arm judged unreachable is listed by name with why
- [ ] Full Python suite passes

#### Edge cases
- A refusal that needs a filesystem state the test user cannot create (root-owned path, unwritable parent) — skip explicitly with the reason, never silently.

#### Dependencies
- Blocked by: IMPL-01, IMPL-02, IMPL-03 (they change which arms exist). Blocks: IMPL-07.

---

### IMPL-06: Re-emit the four inadmissible effect readers and guard the class

**Source:** `docs/audits/outcome-review-latest-changes-review-20260816-2146-20260817-0122.md#EFF-01`
**Source:** `docs/audits/outcome-review-latest-changes-review-20260816-2146-20260817-0122.md#EFF-02`
**Source:** `docs/audits/outcome-review-latest-changes-review-20260816-2146-20260817-0122.md#EFF-03`
**Source:** `docs/audits/outcome-review-code-review-report-v13-20260817-0120.md#EFF-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — expected-effect admissibility
**Reasoning tier:** standard

#### Context
The previous cycle's outcome review found no class A and no class B — every fix landed — but four of
its effect readers could not measure anything. Three pinned absolute line ranges into a file the same
round edited, and two of those then returned values byte-identical to emission while watching
unrelated code, which reads as a false negative. One read a host toolchain property no repository
change can move. One grepped a single spelling of a call. One read the very object its own
recommendation forbade changing.

Re-emitting prose alone would fix four rows and leave the class open. The durable half is the guard.

#### What to do
1. Record, in this card's implementation report, a corrected reading for each of the four subjects —
   symbol-anchored or behavioural, run now, with its value. The committed rows stay untouched; they
   are immutable.
2. Add a contract assertion that no `## Expected effects` row's `Read how` cell in a tracked report
   pins an absolute line range into a repository file. Derive the subject set from
   `tracked_markdown_records()`, exclude the pre-rule corpus by deriving ancestry against a boundary
   commit rather than by listing paths, and make any waiver self-invalidating — the shape
   `NamedModelInReportsTests` in `tests/test_report_content_contract.py` already establishes. Assert
   the invariant, never a count.
3. The other three shapes — a host property, one spelling of a call, an object the recommendation
   forbids changing — are not mechanically detectable in general. Do not invent a detector for them;
   record them in the report as the reviewer-side rule they are.

#### Scope
- Files: `tests/test_report_content_contract.py`

#### Definition of Done
- [ ] The new assertion reddens when an absolute-line-range reader is introduced into a post-rule report, and passes on the committed corpus
- [ ] The subject set and the pre-rule boundary are both derived, not listed
- [ ] Any waiver fails the day its row becomes compliant
- [ ] The implementation report carries a corrected, runnable reading and its value for all four subjects

#### Edge cases
- A `Read how` legitimately naming a line number in prose rather than as a reader (`references/x.py:1312`) — that is a location, not a reading; do not flag it.
- The three committed reports that already carry the defective rows must not be edited to make the guard pass; if they are post-rule, they need the self-invalidating waiver.

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

### IMPL-07: Re-measure and raise the managed-probe coverage floor

**Source:** `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md#OP-04`
**Severity/Priority:** ⚠️ medium
**Workstream:** D — published gates
**Reasoning tier:** standard

#### Context
The floor sits at 78 against a measured 78.6728%. After the refusal-arm coverage and the in-process
harness land, the real number moves and the floor must follow, or the ratchet records an accident
rather than a contract.

#### What to do
Re-measure after every other card, then set the floor for `references/scratch_workspace.py` to the
new measured value, in all four published copies. `--fail-under` compares the exact percentage, not
the rounded display — floor **below** the measured figure, as the previous round learned when 79
failed against 78.6728.

#### Scope
- Files: `CLAUDE.md`, `AGENTS.md`, `README.md`, `.github/workflows/tests.yml`

#### Definition of Done
- [ ] The floor equals the re-measured value rounded down, and the command exits 0
- [ ] All four copies are byte-identical where the guard requires it
- [ ] `tests.test_version_consistency` passes

#### Dependencies
- Blocked by: IMPL-01, IMPL-02, IMPL-03, IMPL-04, IMPL-05. Blocks: nothing.

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Per-command smudge neutralisation at every materialisation point | IMPL-01 | `references/scratch_workspace.py` | IMPL-01, IMPL-02 |
| Post-allocation required-path existence check | IMPL-02 | `references/scratch_workspace.py` | IMPL-02 |
| Derived guard against absolute-line-range effect readers | IMPL-06 | `tests/test_report_content_contract.py` | IMPL-06 |

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`. Waves
are composed by tier and start profile, then split by file ownership. All waves stay inside this
guide's initial `/start-impl` attempt.

Workstream A owns `references/scratch_workspace.py` and `tests/test_scratch_workspace_contract.py`
for four cards that are deeply coupled — IMPL-01…IMPL-03 change which refusals exist and IMPL-05
covers what remains — so one agent takes them in order rather than splitting a file four ways.

### Guide execution wave 1 — `standard` (parallel)
- **Agent 1 — Workstream B: entry-point measurement** — IMPL-04 — files: `tests/test_managed_probe_entrypoint_contract.py` — complexity: S — reasoning: standard
- **Agent 2 — Workstream C: expected-effect admissibility** — IMPL-06 — files: `tests/test_report_content_contract.py` — complexity: M — reasoning: standard

### Guide execution wave 2 — `high` (after wave 1)
- **Agent 3 — Workstream A: checkout estimation and materialisation** — IMPL-01, IMPL-02, IMPL-03, IMPL-05 — requires: isolated workspace — files: `references/scratch_workspace.py`, `tests/test_scratch_workspace_contract.py` — complexity: XL — reasoning: high

### Guide execution wave 3 — `standard` (after wave 2)
- **Agent 4 — Workstream D: published gates** — IMPL-07 — files: `CLAUDE.md`, `AGENTS.md`, `README.md`, `.github/workflows/tests.yml` — complexity: S — reasoning: standard — must re-measure first

### Guide execution wave 4 (sequential) — Integration
- Full Python suite and the full Node block, both whole, over the combined tree.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|-------|--------|-------|------------|-----------|---------------|--------------|
| 1 | 2 | 2 | M | standard | default | none |
| 2 | 1 | 4 | XL | high | default | wave 1 |
| 3 | 1 | 1 | S | standard | default | wave 2 |
| 4 | 1 sequential | integration | M | high | default | wave 3 |

Every wave is single-tier; no mixed bundle is kept.

## Handoff
- Source: `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md`
- Scope: `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md#OP-01`, `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md#OP-02`, `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md#OP-03`, `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md#OP-04`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-18`, `docs/audits/outcome-review-latest-changes-review-20260816-2146-20260817-0122.md#EFF-01`, `docs/audits/outcome-review-latest-changes-review-20260816-2146-20260817-0122.md#EFF-02`, `docs/audits/outcome-review-latest-changes-review-20260816-2146-20260817-0122.md#EFF-03`, `docs/audits/outcome-review-code-review-report-v13-20260817-0120.md#EFF-01`
- State: `planned`
- Evidence: `47c3c3f` — source report committed
- Next: `/start-impl docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md`
