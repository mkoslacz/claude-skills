# What to build — Local terminal adapter

- **Producer:** `impl-guide-proposal`
- **Artifact:** `art_local_terminal_adapter_proposal_20260731`
- **Run:** `run_local_terminal_adapter_proposal_20260731`
- **Date:** 2026-07-31
- **Toolkit version:** 1.30.0
- **Source:** the operator requires skills to execute through local repository
  tooling. Terminal output must remain a local fact, not an invented client or
  host delivery claim.

This proposal is a new local capability. It does not rewrite the immutable
Flow guide or claim that its UI-specific `shown` requirement was met. It
creates a repository-owned adapter that renders a prepared continuation locally
and delegates an already-supported ready-layer run, while preserving the
separate graph, verification, and delivery boundaries.

## PROP-LOCAL-TERMINAL-RENDERER — Render one verified prepared continuation locally

Outcome: provide one local CLI that accepts a complete prepared payload from
`prepare_terminal_continuation`, revalidates its exact deterministic bytes,
writes only its `handoff` bytes to local stdout, and records an external receipt
of that local write.

Constraint: the adapter must not accept a hand-edited payload, partial record,
or terminal-control sequence. It must reject an altered identity, handoff,
digest, unknown field, ANSI/C0/C1 control characters, unsafe receipt path, or
write/publish failure before it can claim `local_terminal_written: true`. The
receipt may state only local stdout facts: continuation ID, terminal key,
handoff digest/byte count, adapter identity/version, session ID, stream, and
whether stdout is a TTY. It must never state `shown`, handoff delivery, graph
mutation, implementation quality, verification, deployment, or network state.

## PROP-LOCAL-TERMINAL-RUNNER — Make local render and local ready execution one documented entrypoint

Outcome: expose a second adapter mode that passes a compiled ready-layer
manifest, launch request, and external process-receipt path unchanged to the
existing local-ready runner, and document both local modes precisely.

Constraint: rendering and process fan-out have different lifecycle evidence;
the adapter must not collapse them into one receipt or infer one from the other.
Its `run-ready` mode must preserve the existing all-start-before-wait behavior
and process-only receipt. Documentation must make local use discoverable across
the skill surface while keeping the existing continuation writer and graph
writers separate. The legacy Flow UI case remains deferred until its own UI DoD
is truly demonstrated.
