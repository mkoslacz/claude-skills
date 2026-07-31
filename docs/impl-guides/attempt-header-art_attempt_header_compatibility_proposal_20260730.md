# What to build

- **Producer:** `impl-guide-proposal`
- **Artifact:** `art_attempt_header_compatibility_proposal_20260730`
- **Run:** `run_attempt_header_compatibility_proposal_20260730`
- **Date:** 2026-07-30
- **Toolkit version:** 1.30.0
- **Source:** the operator requested an immediate, registered implementation
  guide for the attempt-header blockage found while continuing the audit and
  flow plans. No review report precedes this proposal.

The newly committed guide-bound attempt writer correctly refuses caller-supplied
hypotheses. It currently also refuses the semantically valid headers in the two
already registered guides that must continue the active work: one uses exact
Markdown code spans and the other uses the established adjacent-line display
layout. The repair must restore those historical, immutable guide bytes as
inputs without normalizing text, relaxing digest checks, or rewriting an
artifact. The writer must also avoid producing an external worker brief when
the authoritative attempt append has been refused.

## Parse registered guide headers with their exact legacy Markdown layout

Outcome: Parse the exact legacy Markdown attempt-header layouts already present
in registered guides while preserving raw-byte guide binding, literal statement
text, and canonical digest validation before any attempt is recorded.

Constraint: Accept only the two identified historical presentation forms in
addition to the canonical bare inline form: one complete Markdown code span for
an identifier or digest, and the exact immediately following code-span line
where the legacy format puts a Hypothesis ID or strategy digest on the next
line. Do not add a general Markdown renderer, trimming, whitespace folding,
line rewrapping, or a sidecar authorization. The parser must still verify the
registered guide's raw-byte digest before parsing and rederive every hypothesis
ID, hypothesis digest, and root-cause or approach digest from the literal
sentences.

## Emit a worker brief only after the guide-bound attempt exists

Outcome: Write a worker brief to an external output only after its byte-bound
attempt event has been appended successfully, so a refused dispatch leaves no
worker-visible instruction artifact.

Constraint: Keep the existing external-output boundary and exact compiled
brief unchanged on success. On a graph refusal, stale head, or guide-header
failure, do not create, replace, or alter the requested output. Do not weaken
the rule that the generic writer cannot emit `attempt_started`.
