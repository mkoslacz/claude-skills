# Start-impl round manifest

Compile the guide's planned workstreams before dispatch:

    python3 start-impl/tools/round_manifest.py \
      --request /private/tmp/round-manifest-request.json \
      --output /private/tmp/round-manifest.json

The request has a guide digest, exact base ref set, and workstreams. Each
workstream has one identifier, its card IDs, exclusive repository-relative
ownership, and dependency identifiers. The compiler rejects duplicate cards,
ownership collisions, unknown dependencies, and cycles.

The output contains the canonical ownership/DAG, repository-derived ready
layer, and derived expected launch count. A submitted planned_ready_layer or
expected_launch_count that serialises a narrower layer is retained only under
plan_vs_derived as a planning deviation. It does not mean a worker was
dispatched, queued, waited for, started, or completed.

This is repository planning data. It does not call a host API, does not write a
lineage event, and does not start an attempt. A host adapter is the only
producer of actual dispatch, queue, or wait evidence.
