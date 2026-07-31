# Local skill-token consumption analysis

- **Date:** 2026-07-30
- **Scope:** this execution transcript and repository-local tooling only
- **Decision:** the measured avoidable output is large enough to remediate now,
  but no platform-side token figure is invented.

## Observed evidence

| Local operation | Observed payload | Why it reached the model | Lossless remediation boundary |
|---|---:|---|---|
| Unfiltered `project-cases` graph dump | 457,657 bytes; the tool recorded an estimated 114,415 output tokens | `lineage/cli.py` serializes every matching case and its nested history directly to stdout | Keep the existing full JSON contract; add an opt-in compact transport that writes the exact full payload to a caller-selected external file and returns a bounded summary plus digest. |
| Full Python quality gate | 7,185 output tokens | `tests/test_terminal_continuation_router.py` prints every large router matrix fixture during a passing test | Preserve the matrix and assertions, but stop printing passing fixtures; retain focused failure diagnostics. |
| Node coverage quality gate | about 2,760 output tokens | `run-node-coverage.js` forwards the complete Node test and coverage transcript before printing its ratchet result | Preserve the complete raw transcript in an explicit external evidence file and print a bounded verified summary; failures keep actionable diagnostics. |

The graph dump alone is more than one hundred thousand estimated output tokens
for one call. The two successful quality gates add repeatable noise on every
implementation run. This is material waste, not an aesthetic optimization.

## Why the cost occurs

1. The graph CLI has a correct machine-readable full-payload interface, but
   its only useful presentation form is currently the full nested object.
   A scoped `--case-id` call is a safe immediate workaround, not a transport
   contract for callers that must retain every selected record.
2. A routing matrix test uses `print()` as ad-hoc test debugging. Its values
   are already asserted; printing them after a pass supplies no extra
   verification evidence.
3. The Node coverage wrapper treats its child process transcript as both
   parsing input and live presentation. Those needs are separate: parsing and
   retention require full bytes, while a successful operator-facing result
   requires counts, thresholds, path, and digest.

## What is deliberately not claimed

This repository cannot measure platform tokenization, prompt caching, which
linked skill references a client loads, or inter-agent context reuse. Static
file sizes identify candidates for later measurement, not verified runtime
cost. The implementation therefore changes only locally observed output paths
and preserves the full evidence bytes and existing default CLI behavior.

## Lossless acceptance rule

For every compact presentation, the original full payload or transcript must
remain reconstructable byte-for-byte from an explicit external file whose
SHA-256 digest is reported. Existing callers that do not opt in retain their
current output contract. No evidence is deleted, truncated, or silently
summarized.
