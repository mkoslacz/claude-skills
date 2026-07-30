# Lineage throughput profile

`references/lineage-profile.py` is a diagnostic launcher, not a V4 protocol
command. It builds disposable synthetic fixtures under the system temporary
directory and never writes a lineage event into the checkout passed with
`--root`.

## What the real-shape fixture proves

The default suite includes a deterministic `real-shape` ledger with exactly
664 events and 61 carry-forward head movements. It is generated from stable
fixture IDs and hashes; it never copies this repository's event files. The
fixture includes two attempts, 61 integration receipts, a verified attempt
whose delivery is found through sixty carry-forward moves, one pending narrow
verification batch, and repeated observations of an older carried ref.

The report records stage durations, causal-edge and ref-signature counters,
and a zero-valued memoized-closure cache baseline. That zero is intentional:
until the graph engine provides a cache, a repeated scan is not called a cache
hit. Profile tests assert structural counts and semantic outcomes, never a
local duration threshold.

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
