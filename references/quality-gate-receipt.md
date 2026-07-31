# Quality-gate receipt contract

This is the one reusable identity for start-impl and impl-verify. It records a
completed quality command outside the audited repository; it is evidence, not
a graph event, an attempt, a deployment, or host telemetry.

## Ladder

Use exactly this order:

1. A worker runs only targeted tests for its assigned card.
2. After a workstream or atomic round is merged, run one affected-surface gate.
3. Run cross-runtime or global gates only at finalization, or at an explicitly
   declared cross-cutting boundary.

Coverage replaces an otherwise identical normal test run. Do not run a full
suite once per card merely because it is easy to copy into every prompt.

## Canonical identity

start-impl/tools/quality_gate_receipt.py accepts a JSON request with exactly
these fields:

    snapshot_ref_set, argv, toolchain, environment, exit_state, log_digest,
    duration_ms, changed_surface, cross_cutting_reason

The compiler sorts the ref set, environment maps, and changed surface; it
digests the canonical ref set, argv, and combined toolchain/environment. The
identity includes the canonical snapshot/ref set, normalized argv and digest,
toolchain/environment fingerprint, exit state, log digest, duration, changed
surface, and cross-cutting reason. A receipt is reusable only when every
identity field matches exactly.

Every input JSON file is capped at 64 KiB. The identity carries at most 32 ref
components, 32 argv tokens (1,000 bytes each and 8 KiB total), 32
toolchain/environment entries (8 KiB per map), 128 changed paths (16 KiB total),
a 2 KiB cross-cutting reason, and a duration no longer than 31 days. These are
receipt facts, not a transport for logs or reports.

Create a receipt only at a **new**, absolute path outside the repository whose
parent directory already exists. The compiler never overwrites an existing file,
including one reached through a hard link, and refuses a directory that changes
after the external-output preflight, so generate a fresh receipt name for every
command:

    python3 start-impl/tools/quality_gate_receipt.py --root . \
      --request /private/tmp/quality-request.json \
      --output /private/tmp/quality-receipt.json

Compare before reuse:

    python3 start-impl/tools/quality_gate_receipt.py \
      --expected /private/tmp/quality-receipt.json \
      --candidate /private/tmp/candidate-quality-receipt.json

The comparison exits nonzero for any mismatch, including tree, argv,
toolchain/environment, log, duration, changed surface, exit state, or
cross-cutting reason. Neither operation imports lineage or creates a
.review-lineage file.
