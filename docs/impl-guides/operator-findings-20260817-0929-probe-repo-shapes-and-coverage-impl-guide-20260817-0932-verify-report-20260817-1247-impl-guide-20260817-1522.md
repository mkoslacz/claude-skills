# Implementation Guide — target IV replan: unreachable estimator refusals

**Toolkit version:** 8.2.0
**Source:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md`
**Generated:** 2026-08-17 15:22:00
**Severity filter:** medium
**Start profile:** default

## Triage notes

One target `IV` clears the filter and becomes one card. `IV-04` of the same head is closed by an
operator-confirmed `landed` row in `docs/audits/operator-decisions-20260817-1521.md` and is
deliberately not carded: its work went in as a direct commit and a retroactive card would be exactly
the shape `landed` exists to avoid.

Subject-recurrence count (Step 1.7) for *coverage of the managed-probe estimator*:

| Prior cycles | What that cycle changed | What it emitted afterwards |
|---|---|---|
| 1 — `…-0932.md#IMPL-05` | `tests/test_scratch_workspace_contract.py`; drove 27 refusal arms through public entry points, moving the module 78.67% → 82.49% | recorded these eight arms as unreached **by name and with why**, rather than manufacturing a private call; the verification independently re-derived that judgement and carried it as `IV-03` |

One prior cycle, which changed a product-adjacent file and did not repeat a finding about its own
subject. No arm of the recurrence gate fires.

**The finding's recommendation is not the only remedy, and this card takes a cheaper one.** `IV-03`
proposes an injectable Git-listing seam. The suite already has one: `_run_git` is a module-level
function and four existing tests patch it with a *delegating spy* that passes every call through
except the one under study. That reaches the arms through `ScratchWorkspace.prepare()` — the real
public entry point, the real caller chain, only the git output synthetic — and costs no production
indirection added solely for tests. If the implementer finds the delegating patch genuinely cannot
reach an arm, that arm stays uncovered and is named, exactly as the previous round named these eight.

## Cards

### IMPL-01: Reach the estimator's malformed-Git refusals through the public entry point

**Source:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md#IV-03`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — estimator refusal coverage
**Reasoning tier:** high
**Requires:** isolated workspace

#### Context
Eight `raise ScratchWorkspaceSafetyError` arms inside `_estimate_checkout_capacity` never execute.
They are the module's defence against Git returning output it cannot parse conservatively — a
truncated `ls-tree` record, a non-ASCII mode or object id, a non-blob entry surviving `-r`, an
unparseable size column, an unsupported mode or negative size, and three `check-attr` shapes
(unreadable, ambiguous, incomplete). Real Git never emits these, which is why the previous round
reached none of them and said so rather than faking a call.

They matter because this estimator is the sole gate before allocation: if one silently stopped
refusing, a repository whose listing cannot be measured would be allocated against a wrong number,
and the whole conservative-estimate contract would be a claim rather than a property.

#### What to do
1. Drive each arm through `ScratchWorkspace.prepare()` against a disposable repository, with
   `_run_git` patched by a **delegating spy** that passes every call through untouched except the
   one whose output the case is about — the shape `tests/test_managed_probe_entrypoint_contract.py`
   already uses in four places. Synthesising git's *output* is legitimate; synthesising the *caller*
   is not.
2. Cover all eight, one case per arm, each asserting the exact refusal reason, that no worktree was
   added, that `workspace.path` is None, and that the managed root does not exist afterwards — the
   assertions `_assert_real_estimator_refuses` already makes.
3. Add one test proving the spy itself is honest: with the pass-through spy installed and **no**
   output substituted, an ordinary allocation still succeeds. Without it, a broken spy would make
   every case above pass for the wrong reason.
4. If an arm cannot be reached this way, leave it and name it in the implementation report with why.
   Do not add production indirection to reach one.
5. Make no change to `references/scratch_workspace.py`. This is a test-only card; if it turns out a
   production change is genuinely required, stop and report `blocked` rather than widening scope.

#### Scope
- Files: `tests/test_scratch_workspace_contract.py`

#### Definition of Done
- [ ] Unexecuted refusal arms inside `_estimate_checkout_capacity` drop from 8; state the exact number reached and name any that remain with why
- [ ] Every case reaches its arm through `ScratchWorkspace.prepare()`, never by calling a private helper directly
- [ ] The pass-through control test exists and passes, so the spy cannot fake the other cases
- [ ] `references/scratch_workspace.py` is unchanged — `git diff --name-only` names only the test file
- [ ] Branch coverage of the module rises; report the exact figure so the floor can follow
- [ ] Full Python suite passes

#### Edge cases
- A patched call that the estimator makes more than once — make the substitution specific to the
  invocation under study, not to every `ls-tree` in the run.
- An arm whose `raise` is inside an `except` clause: the case must produce the real exception rather
  than raising the wrapper directly.

#### Test scenarios
- **Unit:** one disposable repository per arm, `prepare()` raising `CapacityAdmissionError` with the exact reason.
- **Integration:** the pass-through control, plus the existing suite unchanged.

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

### IMPL-02: Move the coverage floor to the re-measured value

**Source:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md#IV-03`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — published gates
**Reasoning tier:** standard

#### Context
The floor for `references/scratch_workspace.py` is 82 against a measured 82.4895%. `IMPL-01` raises
the real number; a ratchet that does not follow records an accident rather than a contract.

#### What to do
Re-measure after `IMPL-01`, then set the floor in all four published copies. `--fail-under` compares
the exact percentage, not the rounded display — floor **below** the measured figure, as this
repository learned when 79 failed against 78.6728.

#### Scope
- Files: `CLAUDE.md`, `AGENTS.md`, `README.md`, `.github/workflows/tests.yml`

#### Definition of Done
- [ ] The floor equals the re-measured value rounded down and the command exits 0
- [ ] `--fail-under={floor + 1}` fails, confirming the boundary was measured rather than guessed
- [ ] All four copies agree where the guard requires it; `tests.test_version_consistency` passes

#### Dependencies
- Blocked by: IMPL-01. Blocks: nothing.

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`. Two
waves, one agent each, serialized because the second measures what the first produces.

### Guide execution wave 1 — `high`
- **Agent 1 — Workstream A: estimator refusal coverage** — IMPL-01 — requires: isolated workspace — files: `tests/test_scratch_workspace_contract.py` — complexity: M — reasoning: high

### Guide execution wave 2 — `standard` (after wave 1)
- **Agent 2 — Workstream B: published gates** — IMPL-02 — files: `CLAUDE.md`, `AGENTS.md`, `README.md`, `.github/workflows/tests.yml` — complexity: S — reasoning: standard

### Guide execution wave 3 (sequential) — Integration
- Full Python suite and the full Node block, both whole.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|-------|--------|-------|------------|-----------|---------------|--------------|
| 1 | 1 | 1 | M | high | default | none |
| 2 | 1 | 1 | S | standard | default | wave 1 |
| 3 | 1 sequential | integration | S | high | default | wave 2 |

Every wave is single-tier; no mixed bundle is kept.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md`
- Scope: `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md#IV-03`
- State: `planned`
- Evidence: `8b253bd` — the verification emitting this IV is committed
- Next: `/start-impl docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522.md`
