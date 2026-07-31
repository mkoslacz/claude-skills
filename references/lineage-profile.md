# Lineage throughput profile

`references/lineage-profile.py` is a diagnostic launcher, not a V4 protocol
command. It builds disposable synthetic fixtures under the system temporary
directory and never writes a lineage event into the checkout passed with
`--root`.

## What the real-shape fixture proves

The default suite includes a deterministic `real-shape` ledger with exactly
664 events and 61 head movements. It is generated from stable fixture IDs and
hashes; it never copies this repository's event files. Fifty-eight movements
carry work forward. The remaining three are a controlled `revert`, `rollback`,
and `override` boundary: a source before the boundary is reachable before it
but refused afterwards, while a source observed after it remains carryable into
the final head. The fixture also includes two attempts, a completed
verification, a pending narrow verification batch, and repeated observations
of the carried source ref.

The report records stage durations and structural counters emitted inside the
measured call paths: replayed event nodes/edges and ref snapshots, ref
signatures, local signature-cache hits and misses, carry traversal edges and
non-carry boundaries, plus resolver acceptance/refusal and verification carry
checks. Fixture metadata describes topology only; it never injects counters
into a sample. Profile tests assert those per-operation counters and semantic
outcomes, never a local duration threshold.

## Before / after procedure

1. Capture a baseline against the same ref identity and the same declared host
   queue facts. Write the receipt outside the checkout.
2. Apply one bounded change. Keep the same selected operations, sample count,
   warmups, ref identity, and host-fact schema for the comparison.
3. Capture the after receipt outside the checkout. Compare stage totals and
   structural counters first; compare p50/p95 only as host-local observations,
   never as a CI gate.
4. Preserve semantic tests and the profile fixture checks. A faster result that
   changes carry-forward, rollback, reconciliation, or verification meaning is
   not an improvement.

Example (the ref set comes from the caller's authoritative snapshot or CI
receipt):

```sh
python3 -B references/lineage-profile.py \
  --root /absolute/path/to/checkout \
  --operations load-graph,lint-document-heavy,resolve-impl-verify,append,impl-verify-record \
  --samples 5 --warmups 1 \
  --observation-output /private/tmp/lineage-before.json \
  --observed-ref-set '[{"repo_id":"repo_example","component":"toolkit","head":"sha256:…","tree":"sha256:…","content_digest":"sha256:…"}]' \
  --host-wait-facts '{"source":"ci-queue","queue_wait_ns":null,"dispatch_wait_ns":null,"queue_depth":null}'
```

`--observation-output` fails when it points inside `--root`, the ref identity
is missing or malformed, or an operation ID is unknown. Host wait facts are
optional; when they are unavailable the receipt records explicit `null`s and
never invents a zero-duration queue wait.
