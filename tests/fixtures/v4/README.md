# V4 lineage fixture contracts

Each JSON file is a portable, offline scenario contract.  The test harness
materialises its event trace in a temporary `.review-lineage/v4/events` graph
through the public V4 API; it does not depend on a Git checkout, a semantic
index, MCP, or an Obsidian vault.

The fixture describes the intended graph relationship and expected observable
state.  Immutable Git/tree/content values are deterministically synthesized by
the harness, so no host-specific path, `HEAD`, `latest`, or `artifact://` value
is present in the test data.
