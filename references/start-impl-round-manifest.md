# Start-impl round manifest

Compile the guide's planned workstreams before dispatch at a **new**, absolute
path outside the repository whose parent directory already exists. The compiler
refuses an existing destination, including an external hard link to repository
content, or a parent directory that changes after preflight:

    python3 start-impl/tools/round_manifest.py \
      --request /private/tmp/round-manifest-request.json \
      --output /private/tmp/round-manifest.json

The request has a guide digest, caller-asserted base ref set, workstreams, and
caller-asserted `completed_workstreams` (an empty array for the first round).
Before compiling a later round, the orchestrator must prove those integrations
through the lineage preflight; this pure compiler neither reads lineage nor
creates a snapshot. Each workstream has one identifier, its card IDs, exclusive
repository-relative ownership, and dependency identifiers. The compiler rejects
duplicate cards, ownership collisions, unknown dependencies, cycles, and a
completed set that is not dependency-closed.

Every input JSON file is capped at 64 KiB. A manifest accepts at most 32
workstreams, 16 cards per workstream (128 total), 128 ownership paths (16 KiB
total), and 31 dependencies per workstream. Identifiers are short and validated
before DAG or ownership-collision derivation.

The output contains the canonical ownership/DAG, the remaining workstreams, the
compiler-derived ready layer from the supplied DAG and completed set, and its
derived expected launch count. Its `authority_boundary` marks every caller
assertion explicitly. A submitted planned_ready_layer or expected_launch_count
that serialises a narrower layer is retained only under plan_vs_derived as a
planning deviation. It does not prove a lineage integration and does not mean a
worker was dispatched, queued, waited for, started, or completed.

This is repository planning data. It does not call a host API, does not write a
lineage event, and does not start an attempt. A host adapter is the only
producer of actual dispatch, queue, or wait evidence.

For repository-local process execution of the compiler-derived ready layer,
follow [the local ready runner](start-impl-local-ready-runner.md). That runner
accepts this compiled manifest plus exact local argv descriptors; it does not
turn planning data into lineage, verification, or delivery evidence.
