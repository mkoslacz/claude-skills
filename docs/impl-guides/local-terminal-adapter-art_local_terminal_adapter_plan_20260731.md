# Implementation Guide — Local terminal adapter

- **Source:** `docs/impl-guides/local-terminal-adapter-art_local_terminal_adapter_proposal_20260731.md`
- **Generated:** 2026-07-31
- **Severity filter:** N/A — operator capability proposal
- **Toolkit version:** 1.30.0

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative N/A.
- **Planning run / guide artifact:** `run_local_terminal_adapter_plan_20260731` / `art_local_terminal_adapter_plan_20260731`.
- **Based on:** source artifact `art_local_terminal_adapter_proposal_20260731` at `sha256:d642f101ef3482f437b395cc3cd369d6432bbec3cc6f4f5ebb53c6e586a9a169`, produced by `run_local_terminal_adapter_proposal_20260731`, ref `repo_claude_skills` / `toolkit` → `sha256:49245034e5f20ca607442d51cd54b3d5c042e0de994ccfbc0e4a753105375a5c`; planning frontier `evt_a1cdc396997a29b595a0c567`.
- **Cases:** `case_e16414c02471d2c29a1cd7d3`, `case_60599644eb6a9b8b158f0153` — capability cases; each card below names exactly one.
- **Related deferred case:** `case_fa55c760cf997a1f79fd1ee1` remains deferred. This guide does not claim its UI-specific `shown` evidence; it creates a separate local capability only.
- **Authority:** this immutable plan is not an attempt, integration, verification, deployment, host rendering, or proof that a user saw a handoff.

## Semantic retrieval

- **Semantic summary:** provide a safe repository-local terminal renderer and a discoverable local entrypoint for existing ready-layer execution, with separate local receipts and no fabricated UI or graph authority.
- **Delivery state:** planned — no local renderer, implementation, verification, integration, or UI evidence is established by this document.
- **Source provenance:** exact local operator capability proposal and current content-addressed ref above; no network, remote host, or client fact is used.
- **Retrieval terms:** local terminal adapter, prepared continuation, stdout bytes, local receipt, control characters, ready layer, process-only receipt, no shown.

## Scope and safety boundary

The adapter has exactly two modes:

1. `render` accepts only the complete deterministic result of
   `prepare_terminal_continuation`, writes its exact UTF-8 `handoff` bytes to
   local stdout, then may record that local write in an external receipt.
2. `run-ready` passes an existing manifest/request/output triple unchanged to
   `local_ready_runner`; it retains that runner's process-only receipt and
   all-start-before-wait behavior.

The modes must not share a success receipt, infer one fact from the other, or
write `.review-lineage`. A renderer may record `local_terminal_written`; it
must never report `shown`, delivery, host observation, verification, release,
deployment, graph mutation, or network activity. A payload that contains ANSI,
C0, or C1 terminal controls is refused before output. Existing literal LF in a
validated `/goal` condition remains the sole intentional multiline allowance.

## New pattern introduced

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Exact local prepared-payload renderer with local-only receipt | IMPL-1 | `start-impl/tools/local_terminal_adapter.py` | local terminal continuation completion |
| Public prepared-payload validator and terminal-safe literal boundary | IMPL-1 | `brain-memory/tools/terminal_continuation.py` | continuation writer and local renderer |
| Two-mode local execution entrypoint with explicit evidence separation | IMPL-2 | adapter reference and skill surface | local skills and ready-layer execution |

## Workstream A — Safe exact local handoff rendering

**Attempt:** `attempt_local_terminal_adapter_render_20260731`
**Hypothesis ID:** `hyp_25c39ef384277fde` — `sha256:25c39ef384277fdec4b157ba66c474c4d39654ad8c94f80f1732c55982486e38`
**Approach digest:** `sha256:99db098f3b128e34cd1732fd6f574ab095f5ac6a159c00288254bf3491ab9444`

**Hypothesis:** A shared full-payload validator plus a local renderer that writes only validated handoff bytes can create a truthful local-terminal receipt without asserting host delivery.
**Approach:** Derive a canonical prepared payload from facts, reject terminal control characters centrally, write the exact handoff to stdout, and publish an external receipt only after that local write succeeds.

### IMPL-1: Render a verified prepared continuation as local terminal bytes

**Source:** `docs/impl-guides/local-terminal-adapter-art_local_terminal_adapter_proposal_20260731.md#PROP-LOCAL-TERMINAL-RENDERER`
**Case ID:** `case_e16414c02471d2c29a1cd7d3`
**Source artifact:** `art_local_terminal_adapter_proposal_20260731` at `sha256:d642f101ef3482f437b395cc3cd369d6432bbec3cc6f4f5ebb53c6e586a9a169`
**Severity/Priority:** capability — no severity
**Workstream:** A — Safe exact local handoff rendering

#### Context

The current terminal router is deterministic and the continuation writer
re-derives a complete prepared payload before writing memory. There is no local
command that safely renders those already-validated handoff bytes, so local
execution is needlessly conflated with unavailable host/UI delivery.

#### What to do

1. Add a public validator in `brain-memory/tools/terminal_continuation.py` for
   the complete prepared payload. It must re-derive `prepare_terminal_continuation`
   from `facts`, compare canonical full payload bytes, and return only a
   normalized prepared object. Reuse it from any continuation writer path that
   currently repeats equivalent verification; do not let the renderer accept
   a partial `record` or manually composed object.
2. Harden the common literal-text boundary: refuse ESC, all C0 controls other
   than an explicitly allowed LF, and C1 controls. Apply this to inputs before
   the router renders a handoff, preserving the existing deliberate multiline
   `/goal` condition only.
3. Add `start-impl/tools/local_terminal_adapter.py render --root . --prepared
   /absolute/path --session-id <id> --receipt /absolute/path`. Validate the
   prepared JSON before stdout or receipt I/O; prepare the external receipt
   path with the existing external-output rule; write exact `handoff.encode("utf-8")`
   bytes to stdout; flush successfully; then atomically create a distinct
   external receipt with only the local facts defined in the proposal.
4. On a malformed payload, altered digest/identity/handoff, control character,
   invalid session ID, unsafe/existing receipt, stdout write/flush failure, or
   receipt publish failure, return nonzero and create no success receipt.
   Preserve the original continuation writer behavior and never mutate the
   graph.

#### Scope

- Files: `brain-memory/tools/terminal_continuation.py`,
  `brain-memory/tools/record-terminal-continuation.py` only if delegation
  removes duplicated validation, `start-impl/tools/local_terminal_adapter.py`,
  `tests/test_terminal_continuation_router.py`, and a new focused adapter test.
- Dependencies: standard library and existing router/external-output helpers only.
- Must not change: graph writers, `shown` semantics, host adapters, the
  ready-layer runner, or the content of a valid existing handoff.

#### Definition of Done

- [ ] `render` writes byte-for-byte equal handoff bytes to stdout and the
      external receipt binds the same continuation ID, terminal key, digest,
      byte count, local session ID, adapter identity, stream, and TTY fact.
- [ ] Any altered full payload, missing/extra field, digest/identity mismatch,
      unsafe receipt path, ANSI/C0/C1 control input, stdout failure, or receipt
      failure fails closed without a success receipt.
- [ ] The validator proves that a full prepared payload, not only its record,
      was re-derived from facts; the existing writer remains behaviorally
      compatible.
- [ ] No test path writes `.review-lineage`, claims `shown`, or emits delivery
      evidence.
- [ ] Focused router/adapter tests and the full Python suite pass.

#### Test scenarios

- **Unit:** valid canonical prepared payload, altered handoff/digest/identity,
  extra field, null/structured replacement, ANSI/C0/C1 literal, and invalid
  session ID all exercise the validator before output.
- **Integration:** pseudoterminal or injected binary stdout is byte-equal to
  `handoff`; external receipt fields/digest/byte count agree; stdout and
  receipt failure each leave no success receipt.
- **Regression:** current router and continuation-writer fixtures remain green
  and valid `/goal` multiline input remains accepted only where specified.

## Workstream B — Expose two local modes without merging their evidence

**Attempt:** `attempt_local_terminal_adapter_entrypoint_20260731`
**Hypothesis ID:** `hyp_ceb631c730321af9` — `sha256:ceb631c730321af950a52bdd383d9b67fd2222122c6a74e76b99c2d96afa19d7`
**Approach digest:** `sha256:50bfa752341d302726e1957f212d12ae2ee1a5e2fb4729ddfaf762e0b3b48c9f`

**Hypothesis:** A two-mode local adapter that delegates ready-layer execution unchanged and documents separate receipts can make local skill execution discoverable without conflating rendering with process fan-out.
**Approach:** Expose run-ready as a strict passthrough to the existing runner; document both modes and enforce cross-skill discovery plus the no-shown and no-graph boundaries in regression tests.

### IMPL-2: Publish the local terminal adapter and ready-layer passthrough

**Source:** `docs/impl-guides/local-terminal-adapter-art_local_terminal_adapter_proposal_20260731.md#PROP-LOCAL-TERMINAL-RUNNER`
**Case ID:** `case_60599644eb6a9b8b158f0153`
**Source artifact:** `art_local_terminal_adapter_proposal_20260731` at `sha256:d642f101ef3482f437b395cc3cd369d6432bbec3cc6f4f5ebb53c6e586a9a169`
**Severity/Priority:** capability — no severity
**Workstream:** B — Expose two local modes without merging their evidence

#### Context

`local_ready_runner.py` already executes a compiled ready layer locally, but
the local terminal operation has no unified discoverable entrypoint. Combining
its process receipt with a rendered-handoff receipt would make an unsupported
delivery claim; leaving the two paths undocumented makes local operation hard
to use correctly.

#### What to do

1. Add `run-ready` to `local_terminal_adapter.py`, with exactly `--root`,
   `--manifest`, `--request`, and `--output`; delegate the same argv values to
   `local_ready_runner.main` without reading, rewriting, or wrapping its
   receipt. Its exit code and process-only receipt semantics must be unchanged.
2. Add `references/start-impl-local-terminal-adapter.md` defining both exact
   commands, input/output schemas, validation order, external-path rule, and
   evidence boundary. Explain that a render receipt is local-terminal-only and
   a ready receipt is process-only; neither is UI, graph, or verification proof.
3. Link the reference from the compact `start-impl` kernel and only the
   relevant routing/finalization/terminal-continuation references. Update the
   shared skill terminal marker/adoption contract where necessary so every
   discovered skill can find the same local entrypoint without duplicate full
   procedures.
4. Add focused contract/adoption tests that compare documented flags against
   the real CLI, prove exact passthrough arguments, preserve all-start-before-
   wait through the existing runner test, and reject `shown`/delivery/graph
   claims in adapter documentation.

#### Scope

- Files: `start-impl/tools/local_terminal_adapter.py`,
  `references/start-impl-local-terminal-adapter.md`, relevant `start-impl`
  and terminal-continuation references, discovered `SKILL.md` markers only as
  required by the existing adoption contract, and focused docs/adoption tests.
- Dependencies: IMPL-1 freezes the adapter's `render` interface; `run-ready`
  must reuse the existing runner rather than reimplement it.
- Must not change: local-ready runner semantics, graph writers, Flow UI case
  outcome, host delivery claims, or version/changelog release state.

#### Definition of Done

- [ ] `run-ready` forwards exactly the existing runner's root/manifest/request/
      output arguments and preserves its process-only receipt and exit status.
- [ ] The local renderer receipt and ready-layer receipt are separate,
      unambiguous schemas and neither is upgraded into `shown`, delivery,
      graph, or verification evidence.
- [ ] Every relevant skill can discover the local adapter from one shared
      reference, and documentation contract tests fail on stale flags or a
      forbidden evidence claim.
- [ ] Existing all-start-before-wait and terminal-continuation adoption tests
      remain green.
- [ ] Focused tests, full Python suite, formatting, type checks, and graph
      lint pass.

#### Test scenarios

- **Unit:** parser accepts only the two declared modes/flag sets; `run-ready`
  passes exact argv; stale/doubled flags and in-repository receipt paths fail.
- **Integration:** execute a harmless compiled ready layer through the adapter
  and compare its external receipt to the existing runner's process-only
  contract; render and ready receipts never appear in one output file.
- **Regression:** all discovered skill markers resolve to the shared local
  adapter reference; forbidden host/UI wording and stale command spelling fail
  the documentation test.

## Execution plan

### Round 1

- **Agent 1 — Workstream A: Safe exact local handoff rendering** — IMPL-1 —
  files: router validation, adapter render, focused tests — complexity L.

### Round 2

- **Agent 2 — Workstream B: Expose two local modes without merging their evidence** — IMPL-2 —
  files: adapter passthrough, shared reference, scoped docs/adoption tests —
  complexity M; begin after the render CLI flags are frozen.

### Round 3 — Integration and verification

Merge in dependency order, create a current snapshot, prove stdout/receipt and
ready-layer boundaries with focused plus full local tests, record one local
integration receipt, then run `impl-verify` separately for both capability
cases. Do not turn that verification into an outcome for the old Flow UI case.

## Next step facts and constraints

- Eligible input: this final guide, its registered source proposal, the two
  explicit capability cases, graph frontier at start, and the exact current
  local ref set.
- Required implementation evidence: byte-equal local stdout, external receipt
  binding, validator refusal tests, unchanged ready-runner passthrough, local
  full test gates, snapshot, and graph lint.
- Excluded: remote host, client rendering, `shown`, Flow UI resolution,
  networking, release, deployment, and any rewrite of historical graph bytes.
