# Implementation Guide — learning-ingest round-1 target IV lineage

**Toolkit version:** 12.0.1
**Source:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md`
**Generated:** 2026-08-31 00:02:00 CEST
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md`
**Parent cycle:** none — standalone goal

## Scope and triage

Round 1's fresh independent verification
(`…-verify-report-20260830-2318.md`, commit `f9f41a8faacaf64e4abbb9cb6ce8054c8fb97084`) emitted
three target findings, all ⚠️ medium, all at or above this package's `medium` floor. Every one
becomes a card; none is proposed for rejection and none is `landed`.

The three dirty card rows on the original guide (`IMPL-01`, `IMPL-02`, `IMPL-07`) are **not** planned
here. An ordinary dirty row is repair evidence for its own guide, not new finding lineage; they
repair through `/start-impl` on `…-impl-guide-20260830-1406.md` after this IV guide's round closes.

### Cycle count per subject (Step 1.7)

| Finding | Subject | Prior cycles naming the subject | Gate |
|---|---|---|---|
| `IV-01` | code-owned protected-admission producer | 1 — round 1 `IMPL-01` created `tools/protected_runtime_record.py` and its fixtures; verification emitted `IV-01` about the same subject | no gate (needs 3, or 2 each emitting a fresh finding) |
| `IV-02` | `memory-curate` terminal-gate test coverage | 1 — round 1 `IMPL-04` added `tests/test_memory_curate_terminal_gate.py`; verification emitted `IV-02` about one assertion in it | no gate |
| `IV-03` | Node package-test boundedness | 1 — the delivery that added `COVERAGE_PACKAGE_BUDGET_MS` to the nested spawn; this round measured the outer command still unbounded | no gate |

No cycle in this lineage changed only its own reports, guides and ledger: round 1 changed ten
product and test surfaces. The third arm does not fire.

### Operator decision recorded

The Goal doc's guardrail makes an incomplete cross-language quality block `BLOCKED`. On 2026-08-31
the operator instructed the cycle to continue and repair rather than stop
("nie blokuj tylko rozwiązuj aż na gotowo będzie wszystko zweryfikowane"). `IV-03` is therefore
**planned as work**, not waived: the gate closes by the block completing, not by exemption.

---

### IMPL-01: Make the protected-admission producer read the native records it adapts

**Source:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md#IV-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — protected admission producer
**Wave:** 1
**Reasoning tier:** high

#### Context

Round 1's `IMPL-01` shipped `tools/protected_runtime_record.py` with Claude and Codex native-record
adapters and a `--runtime/--native/--state` producer CLI, and item 6 of that card requires
`impl-verify`, `outcome-review` and closing `redo-code-review` to use that path. The independent
verifier then tried to use it and could not: both adapters refuse the real records they claim to
adapt, so the producer route is unreachable in practice and every protected actor falls back to
assembling the record by hand. The unit fixtures pass because they encode record shapes neither
runtime actually emits — which is why round 1's own tests did not catch this.

Three distinct defects sit behind the one symptom, all in
`tools/protected_runtime_record.py`:

1. `ClaudeNativeRecordAdapter` gets writers from `_native_writers`, which needs a record whose
   `type` is `result`/`task_complete`/`terminal`. A live Claude sub-agent transcript
   (`~/.claude/projects/<slug>/<sessionId>/subagents/workflows/<runId>/agent-<id>.jsonl`) carries
   only `user`, `assistant` and `attachment` records, so writer terminal evidence is never found.
2. `CodexNativeRecordAdapter` reads model and effort through `_first_text`, which descends only into
   `message`, `session_meta` and `turn_context`. A real Codex rollout carries `model` at
   `payload.collaboration_mode.settings.model` and `effort` at `payload.effort`, and its terminal
   event is `{"type":"event_msg","payload":{"type":"task_complete",…}}` — `_native_writers` looks
   for `event_msg` as a key, not for `payload`.
3. `produce_record` takes a single `--native` path but requires the verifier's own
   model/effort/run-id **and** every admitted writer's terminal evidence from it. A genuine
   handover — writer in a prior Codex session, verifier freshly launched in Claude Code — can never
   satisfy that from one file, which is the exact shape this delivery ran in.

A fourth, smaller defect rides along: the Claude adapter derives `no_history_run_id` from the first
`runId`/`run_id`/`sessionId`/`session_id` it sees, which in an agent transcript is the **parent**
`sessionId`. A "no-history" identity that names the history it exists to exclude is wrong on its
face; the fresh per-launch identity is `agentId`.

#### Reading at guide time

Copied verbatim from the source finding's `## Expected effects` row:

- **Observable:** the exit status and stderr of the code-owned producer run against the two real native records named in the finding
- **Read how:** From the repository root, with a Codex rollout at `$CODEX` and a Claude sub-agent transcript at `$CLAUDE`, write an admitted-state file `state.json` containing exactly the keys `admission_started_at`, `expected_base`, `execution_owner`, `verdict_owner`, `verifier_resolved_model`, `verifier_resolved_effort`, `no_history_run_id`, `writers` (one row with `owner`, `final_head`, `workspace_closeout`), then run `python3 tools/protected_runtime_record.py --runtime claude --native "$CLAUDE" --state state.json; echo "claude=$?"` and `python3 tools/protected_runtime_record.py --runtime codex --native "$CODEX" --state state.json; echo "codex=$?"` and record both printed statuses and both stderr lines.
- **Value at emission:** `claude=1` with `BLOCKED: Claude native record is missing writer_terminal_evidence`; `codex=1` with `BLOCKED: Codex native record is missing accepted_model`

#### What to do

1. Teach the Codex adapter the real rollout shape: descend into `payload` when resolving model,
   effort, session identity and issuance time, and recognise the rollout's terminal event
   (`payload.type` of `task_complete`, and `turn_aborted` for a writer that did not complete).
   Keep every existing accepted shape working — this is an addition, not a replacement.
2. Teach the Claude adapter the real agent-transcript shape: derive the run id from `agentId` in
   preference to `sessionId`, take model from the assistant records' `message.model` and effort from
   their `effort` field, and accept the transcript's own terminal form as writer terminal evidence.
3. Separate the two evidence roles in `produce_record`: keep `--native` as the **verifier's** launch
   receipt, and add an optional distinct path for **writer** terminal evidence so a cross-session,
   cross-runtime handover can be produced end to end. When the writer evidence comes from a
   different runtime than the verifier's, each side is read by its own adapter. Preserve the
   existing single-file behaviour when only `--native` is given.
4. Keep every refusal that already exists. A caller-supplied `direct_launch_receipt` or `record` key
   in the admitted state must still be rejected, and every equality the validator enforces
   (model/effort/run-id/issued-at/HEAD/writer-owner) stays exactly as strict.
5. Replace the fixtures that encode unreal shapes with fixtures derived from the **real** record
   layouts named in `references/runtime-execution.md`'s runtime record map. Keep a fixture for each
   accepted shape rather than deleting the old ones outright, so a runtime that still emits the
   older layout is not silently dropped.
6. Update `references/runtime-execution.md`'s runtime record map only where it is now inaccurate
   about which field carries which coordinate. Do not restate the producer's CLI grammar in prose
   that a second surface would then have to be kept in sync with.

Follow the pattern in: `tools/lifecycle_gate_dispatch.py` for a closed, fail-before-subprocess
boundary; the existing `NativeAdapter` protocol in the same module for how a runtime's shape is
isolated behind one reader.

#### Scope

- Files: `tools/protected_runtime_record.py`, `tests/test_protected_runtime_record.py`, `references/runtime-execution.md`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Running the producer against a **real** Claude sub-agent transcript exits 0 and emits a record
      whose `verifier_resolved_model`, `verifier_resolved_effort` and `no_history_run_id` equal that
      transcript's `message.model`, assistant-record `effort`, and `agentId`.
- [ ] Running the producer against a **real** Codex rollout exits 0 and reads model, effort, session
      identity and the `task_complete` terminal event from their actual `payload` locations.
- [ ] A cross-runtime handover — Codex writer terminal evidence, Claude verifier launch receipt —
      produces one canonical record end to end, and that record passes `--validate` with exit 0.
- [ ] `no_history_run_id` for a Claude launch is the `agentId`, never the parent `sessionId`; a
      fixture whose `agentId` and `sessionId` differ proves which one was taken.
- [ ] A caller-supplied `direct_launch_receipt` or `record` key in the admitted state is still
      refused, and every existing validator equality still rejects a changed model, effort, writer
      identity, timestamp, HEAD, key set, or writer terminal state.
- [ ] The old fixture shapes still round-trip, so the change adds accepted shapes without dropping any.
- [ ] Existing tests pass; new tests cover each change; Ruff, mypy and the coverage floors pass.

#### Edge cases

- A Claude transcript whose `agentId` and `sessionId` differ yields the `agentId` as the no-history
  identity, so the emitted record never names the parent session.
- A Codex rollout whose last turn is `turn_aborted` yields writer terminal state `blocked`, not
  `complete`, and the record still validates.
- A writer-evidence file naming an owner absent from the admitted state's `writers` is refused
  before a record is emitted, exactly as the single-file path already refuses it.
- Passing writer evidence from one runtime and verifier evidence from another produces one record
  in which the verifier coordinates come only from the verifier file — a writer's model or effort
  can never leak into `verifier_resolved_*`.
- A native file containing neither shape still exits 1 with a `BLOCKED:` line naming the first
  missing coordinate; the change widens what is readable, never what is guessed.

#### Test scenarios

- **Unit:** `tests.test_protected_runtime_record` asserts that a real-shaped Claude transcript
  fixture yields `agentId` as the run id and that a real-shaped Codex rollout fixture yields model
  and effort from `payload`. Mutation: revert either adapter's descent into the real location; the
  paired test must redden.
- **Integration:** a cross-runtime handover fixture pair produces one record that `--validate`
  accepts. Mutation: let a verifier coordinate be read from the writer file; the test must redden
  on the resulting model/effort mismatch.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-02: Make the memory-curate blocked-payload assertion read the shipped skill

**Source:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md#IV-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — terminal-gate test coverage
**Wave:** 1
**Reasoning tier:** standard

#### Context

`tests/test_memory_curate_terminal_gate.py::test_blocked_payload_names_every_proposal_path_and_guide_me_input`
cannot be reddened by any change to the product it names. Its subject is
`materialize_terminal_output(fixture)`, which assembles a string from the test module's own
`BLOCKED`/`COMPLETE` constants and the fixture objects and never reads `SKILL`. Every assertion in
the test then checks that the assembled string contains the pieces the same function just put into
it.

This was measured, not inferred: round 1's `PROBE-04` replaced `memory-curate/SKILL.md:133`
`Terminal disposition: BLOCKED — unresolved operator gate` with `Terminal disposition: complete` —
deleting the exact gate marker the card exists to add — and the observed reddened set was **empty**.

The card's invariant is not unguarded: five sibling tests in the same module do read `SKILL`, and
`PROBE-04B` confirmed `test_empty_and_proposal_fixtures_have_exactly_one_terminal_marker` reddens on
that same mutation (it calls `contract_defects(SKILL, fixture)`). The defect is that this one test
contributes nothing while its name reads as a product guarantee — which is how a future reader
prices the coverage.

#### Reading at guide time

Copied verbatim from the source finding's `## Expected effects` row:

- **Observable:** whether deleting the terminal gate marker from the shipped skill reddens `test_blocked_payload_names_every_proposal_path_and_guide_me_input`
- **Read how:** From the repository root run `python3 -c 'import pathlib;p=pathlib.Path("memory-curate/SKILL.md");t=p.read_text(encoding="utf-8");p.write_text(t.replace("Terminal disposition: BLOCKED — unresolved operator gate","Terminal disposition: complete",1),encoding="utf-8")'`, then `python3 -m unittest tests.test_memory_curate_terminal_gate.MemoryCurateTerminalGateTests.test_blocked_payload_names_every_proposal_path_and_guide_me_input; echo "status=$?"`, then restore with `git checkout -- memory-curate/SKILL.md` and confirm `git status --porcelain memory-curate/SKILL.md` prints nothing. Record the printed status.
- **Value at emission:** `status=0` — the gate marker is deleted and the test still passes

#### What to do

Prefer the fix over the rename. Make the assertion's subject the shipped text: derive the terminal
block from `SKILL` — the module already has readers for it, `terminal_section` and
`contract_defects` — and assert that the blocked payload's proposal identifiers, kinds, actions,
questions, paths and `guide-me` inputs are what the skill's own terminal contract requires, rather
than what the test just assembled. Keep `materialize_terminal_output` if it is still useful for
modelling the two legal shapes, but it must no longer be the sole subject of a test whose name
promises product coverage.

If, after reading the skill text, deriving the payload from `SKILL` turns out not to be
expressible, the second legal outcome is to rename the test so it cannot be mistaken for product
coverage and to say plainly in the rename why. Do not leave the current name over the current
subject.

Follow the pattern in: the sibling tests in the same module that already call
`contract_defects(SKILL, fixture)` and `terminal_section(SKILL)`.

#### Scope

- Files: `tests/test_memory_curate_terminal_gate.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Deleting `Terminal disposition: BLOCKED — unresolved operator gate` from `memory-curate/SKILL.md`
      reddens this test; the source finding's own `Read how` prints a non-zero `status=`.
- [ ] The test still passes byte-unchanged on the restored tree, and `git status --porcelain
      memory-curate/SKILL.md` prints nothing after the probe.
- [ ] Every assertion the test previously made about proposal identifiers, kinds, actions,
      questions, paths and `guide-me` inputs is still made — coverage is added, not traded away.
- [ ] No sibling test in the module loses an assertion, and the module's test count does not drop.
- [ ] Existing tests pass; Ruff and mypy pass.

#### Edge cases

- The `ONE` and `SEVERAL` fixtures both still exercise every proposal row; a fix that only reads
  `SKILL` for the marker and stops asserting per-proposal content is a coverage trade, not a fix.
- A skill edit that changes only prose around the terminal block leaves the test green — the
  assertion binds to the contract, not to incidental wording.
- The empty-proposal fixture still yields exactly one `COMPLETE` marker and no `BLOCKED`.

#### Test scenarios

- **Unit:** with the gate marker deleted from `memory-curate/SKILL.md`, this test fails; with it
  restored, it passes. Mutation: the deletion above is the falsifying change, and its measured red
  set must contain this test's name.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-03: Bound the Node package test where it is spawned, and publish the block that matches

**Source:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md#IV-03`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — Node gate boundedness
**Wave:** 1
**Reasoning tier:** high

#### Context

The documented cross-language quality block cannot complete on this host, so the delivery cannot
show the whole-block reading its own rules require. Round 1 measured `npm run test` killed at 900 s
(`exit 124`) after 96 subtests `ok` and 0 `not ok`, and `npm run test:coverage` exiting 1 with
`COVERAGE_CHILD_TIMEOUT: nested coverage run exceeded its 300000 ms budget and was stopped`. An
earlier unbounded attempt sat at 27 minutes with no live child.

`design-prototype/` has zero changed files in `b6f7507..488a85c`, so this is pre-existing rather
than caused by this delivery — but it is what stops the block, and the operator has instructed the
cycle to repair rather than stop.

The mismatch is documented in the code itself.
`design-prototype/tools/test/quality/executable-quality.test.js:50` sets
`COVERAGE_PACKAGE_BUDGET_MS = 300000` and its comment closes with: the coverage-package test makes
two bounded calls, so its own worst case is twice this value, "which still lands inside the
`timeout 900 npm run test` wrapper the documented gate block publishes." CLAUDE.md's published
block carries **no** such wrapper — it publishes a bare `npm run test`. So the outer command has no
bound of its own, its stated worst case (600 s of nested spawns plus the rest of the outer suite)
exceeds the wrapper the code assumes, and 900 s was in any case insufficient on a loaded
2026-08-30 macOS run.

`npm ci`, the npm-audit evidence policy, `npm run format:check` and `npm run lint` all exit 0; only
these two steps are at issue.

#### Reading at guide time

Copied verbatim from the source finding's `## Expected effects` row:

- **Observable:** the exit status of the two Node gate commands that did not complete
- **Read how:** With Node 22 first on `PATH` and `CHROME_PATH` set to the pinned Chrome-for-Testing binary, from `design-prototype/tools` run `npm ci`, then `timeout 900 npm run test; echo "test=$?"` and `npm run test:coverage; echo "coverage=$?"`, recording both printed statuses and the final stderr line of each.
- **Value at emission:** `test=124` (killed at the 900 s bound); `coverage=1` with `COVERAGE_CHILD_TIMEOUT: nested coverage run exceeded its 300000 ms budget and was stopped; its process group was killed outright.`

#### What to do

1. Give the outer package test its own named, code-owned bound at the point where it is defined, so
   `npm run test` self-terminates with a named failure instead of depending on a wrapper the
   published block does not carry. Follow the mechanism the nested spawn already uses and the
   repository already documents: a named budget constant, a detached child so the whole process
   group can be signalled, SIGTERM then SIGKILL on expiry, and a failure message that names the
   budget and the kill rather than a bare `ETIMEDOUT`.
2. Reconcile the published block with reality. Whatever command the gate actually is after step 1,
   CLAUDE.md's Quality-gates block must publish exactly that command, and
   `executable-quality.test.js`'s comment must stop asserting a wrapper nobody publishes. One of
   the two has to move; they may not keep disagreeing.
3. Look at the cost driver before sizing any budget. The coverage-package test makes **two** full
   nested `npm run test:coverage` spawns; establish whether both are load-bearing or whether one
   run's evidence can serve both assertions without introducing a cache, a carry-forward, or a
   second state store. `references/protected-delivery-evidence.md`'s live-input rule and
   CLAUDE.md's standing decision D6 both say Node gates rerun fully — a fix that makes the gate
   fast by remembering a previous result is out of scope and forbidden.
4. Size the bound from a measurement you take, not from the existing comment's numbers, and record
   that measurement beside the constant the way `COVERAGE_PACKAGE_BUDGET_MS` records its own. The
   host this ran on is loaded; a bound that only passes on an idle machine repeats the defect.
5. Do not weaken or delete any Node test to make the block fit. The Goal doc's integrity guardrail
   forbids it and the test count must not drop.

Follow the pattern in: `runCoveragePackageCommand` in
`design-prototype/tools/test/quality/executable-quality.test.js` for the detached-spawn + process-group
kill shape and for how a budget constant records the measurement that sized it;
`references/scratch_workspace.py`'s `run()` bound for SIGTERM-grace-SIGKILL with a bounded drain.

#### Scope

- Files: `design-prototype/tools/package.json`, `design-prototype/tools/quality/`, `design-prototype/tools/test/quality/executable-quality.test.js`, `CLAUDE.md`
- New files: a Node runner under `design-prototype/tools/quality/` if the bound needs its own entry point
- Dependencies: none — no new npm package

#### Definition of Done

- [ ] The published outer Node test command completes on this host and exits 0, measured with Node
      22 first on `PATH` and the pinned `CHROME_PATH`; its exit status is read from the command
      itself, not from a wrapper the operator has to remember to add.
- [ ] On a deliberately over-long run the same command self-terminates with a failure naming its own
      budget and the kill, not a bare `ETIMEDOUT` or a silent hang.
- [ ] `npm run test:coverage` completes and exits 0 on this host.
- [ ] CLAUDE.md's Quality-gates block publishes exactly the command the gate is, and no comment in
      `executable-quality.test.js` asserts a wrapper that block does not carry.
- [ ] The budget constant records the measurement that sized it, taken on this host under load.
- [ ] No Node test is deleted, skipped or weakened; the Node test count does not drop.
- [ ] No cached, carried-forward or memoized Node gate result is introduced.
- [ ] `npm ci`, the npm-audit evidence policy, `npm run format:check` and `npm run lint` still exit 0.

#### Edge cases

- A child that ignores SIGTERM is still reaped: the bound escalates to SIGKILL on the process group
  and the failure says which signal ended it.
- On a platform without process groups the bound degrades to killing the direct child, and that
  limit is stated rather than silent — the existing `GROUP_SIGNALS_SUPPORTED` comment already sets
  this precedent.
- A run that finishes just inside the budget exits 0 with no diagnostic noise; the bound is a
  failure path, not a reporting path.
- The nested coverage spawn keeps its own 300000 ms budget; the outer bound must not silently
  replace or shadow it, and both failures must remain distinguishable by message.

#### Test scenarios

- **Unit:** a spawn injected to outlive its budget makes the bounded runner fail with a message
  naming the budget and the process-group kill. Mutation: remove the escalation to SIGKILL, or the
  budget itself; the test must redden.
- **Integration:** the exact command CLAUDE.md publishes runs to completion and exits 0 on Node 22.
  Mutation: change the published command in CLAUDE.md so it no longer names the bounded entry point;
  the contract test that reads the published block must redden.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## New patterns this guide introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Separate verifier-receipt and writer-terminal evidence paths in one producer | IMPL-01 | `tools/protected_runtime_record.py` | every protected actor: `impl-verify`, `outcome-review`, closing `redo-code-review` |
| Code-owned bound on the outer Node package test | IMPL-03 | `design-prototype/tools/quality/` | CLAUDE.md's published quality block |

Both cards create mechanisms other surfaces depend on, which is why both sit at `high`.

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`. The
three cards own disjoint paths — Python producer, one Python test module, and the Node
package plus CLAUDE.md — and none depends on another, so they compose into three independent
workstreams. The resolved launch call carries per-agent model and effort selectors, so the
`standard` card does not force a tier-only wave boundary; all three run in one guide execution wave.
Every wave here belongs to this guide's initial `/start-impl` attempt and no wave alone consumes or
increments `delivery_round`.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: protected admission producer** — IMPL-01 — files: `tools/protected_runtime_record.py`, `tests/test_protected_runtime_record.py`, `references/runtime-execution.md` — complexity: M — reasoning: high
- **Agent 2 — Workstream B: terminal-gate test coverage** — IMPL-02 — files: `tests/test_memory_curate_terminal_gate.py` — complexity: S — reasoning: standard
- **Agent 3 — Workstream C: Node gate boundedness** — IMPL-03 — files: `design-prototype/tools/package.json`, `design-prototype/tools/quality/*`, `design-prototype/tools/test/quality/executable-quality.test.js`, `CLAUDE.md` — complexity: M — reasoning: high

### Guide execution wave 2 (sequential) — Integration
- Integrate the three workstreams on one commit, then run the full Python block and the whole
  cross-language Node block — the block `IMPL-03` publishes — plus the exact lifecycle gate and
  `tests/test_foreign_repo_gate.py`.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|-------|--------|-------|------------|-----------|---------------|--------------|
| 1     | 3 | 3 | M | high (A, C), standard (B) | default | none |
| 2     | 1 sequential | integration | M | high | default | wave 1 |

No wave keeps a mixed bundle: each agent line resolves to exactly one tier and one start profile.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md`
- Scope: `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md#IV-01`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md#IV-02`, `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318.md#IV-03`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-verify-report-20260830-2318-iv-guide-20260831-0002.md`
