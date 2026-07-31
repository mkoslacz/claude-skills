# What to build

- **Producer:** `impl-guide-proposal`
- **Artifact:** `art_skill_token_efficiency_proposal_20260730`
- **Run:** `run_skill_token_efficiency_proposal_20260730`
- **Date:** 2026-07-30
- **Toolkit version:** 1.30.0
- **Source:** `docs/impl-guides/skill-token-consumption-analysis-art_skill_token_efficiency_analysis_20260730.md`

The local execution transcript measured 457,657 bytes (an estimated 114,415
output tokens) from one full graph query, plus repeated passing-test and Node
coverage output. This proposal repairs those repository-owned output paths
without changing external services, deleting evidence, or claiming any
unmeasured platform-side saving.

## PROP-LOSSLESS-GRAPH-TRANSPORT — Retain complete graph facts without forcing them through stdout

Outcome: add an opt-in compact transport for selected graph queries that writes
the exact full JSON result to an explicit external file and returns a bounded
summary containing selection counts, path, byte count, and SHA-256 digest,
while preserving the default full-JSON stdout contract unchanged.

Constraint: the compact form must be reconstructable byte-for-byte from the
reported file; it must reject unsafe output paths, never create a graph event,
and keep existing `project-cases` behavior unchanged when callers do not opt
in. The instructions must direct model-facing flows to use a scoped selection
and compact transport whenever the full payload is needed only as evidence.

## PROP-COMPACT-QUALITY-EVIDENCE — Keep full local test evidence while bounding successful output

Outcome: make passing local quality gates emit only a bounded, actionable
summary while retaining their full raw evidence externally with a digest, and
remove redundant successful-test fixture printing that has no assertion value.

Constraint: preserve all current test assertions, coverage parsing, and
failure semantics. Full raw Node coverage/test bytes must remain available from
an explicit caller-chosen external evidence path; a passing Python routing
matrix must retain its inputs in test code but not print them. The result must
not weaken coverage ratchets, hide failures, call external services, or alter
unrelated quality-policy behavior.
