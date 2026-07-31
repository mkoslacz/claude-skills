# Start-impl local terminal adapter

The local terminal adapter is the one discoverable entrypoint for two distinct
repository-local operations. It has no graph writer, verifier, release, or
client-display role. Use the exact mode that matches the fact being recorded;
do not combine their inputs or receipts.

## Exact commands

### `render`

Render one complete, already prepared terminal continuation to local stdout:

```text
python3 start-impl/tools/local_terminal_adapter.py render --root . --prepared /private/tmp/prepared-terminal-continuation.json --session-id local-session-1 --receipt /private/tmp/local-terminal-render-receipt.json
```

`--prepared` is a canonical absolute regular JSON file containing the complete
result of `prepare_terminal_continuation`, not its nested `record`. `--receipt`
is a new canonical absolute destination outside the repository. `--session-id`
is a bounded local identifier. The command writes exactly the UTF-8 `handoff`
bytes to stdout and, only after that write and flush succeed, creates this
separate receipt:

```json
{
  "schema": "start-impl/local-terminal-render-receipt/v1",
  "adapter": {"identity": "start-impl/local_terminal_adapter.py", "version": 1},
  "local_terminal_written": true,
  "continuation": {
    "continuation_id": "tc_<id>",
    "terminal_key": "sha256:<facts>",
    "handoff_digest": "sha256:<handoff>",
    "handoff_bytes": 123
  },
  "session_id": "local-session-1",
  "stream": "stdout",
  "stdout_isatty": false
}
```

Validation is ordered: safe prepared-file read; complete-payload re-derivation;
session-ID check; new external receipt-path preparation; exact stdout write and
flush; atomic receipt creation. Any invalid input or failed step leaves no
success receipt.

### `run-ready`

Run one already compiled ready layer through the existing local process runner:

```text
python3 start-impl/tools/local_terminal_adapter.py run-ready --root . --manifest /private/tmp/round-manifest.json --request /private/tmp/local-ready-launch-request.json --output /private/tmp/local-ready-process-receipt.json
```

The adapter forwards the four flag values directly to
`local_ready_runner.py`. It does not read, transform, validate, or wrap the
manifest, request, output, runner stdout, exit code, or receipt. The runner
therefore retains its exact input schemas:

- `--manifest`: compiled `start-impl/round-manifest/v1` output;
- `--request`: `start-impl/local-ready-launch-request/v1` descriptor bound to
  the manifest digest;
- `--output`: a new canonical absolute receipt destination outside the
  repository.

The runner owns validation in this order: repository and compiled-manifest
checks; request digest, ready-layer bijection, and isolated-worktree checks;
new external output-path preparation; all child starts before any wait; then
one `start-impl/local-ready-process-receipt/v1` process receipt. Its complete
schemas and all-start-before-wait rules remain in
[`start-impl-local-ready-runner.md`](start-impl-local-ready-runner.md).

## Evidence boundary

`render` records only a completed local stdout write. `run-ready` records only
local child-process lifecycle. They have different schemas and are never
written to the same output path. Neither receipt establishes user-interface
presentation, external transmission, graph mutation, implementation quality,
verification, release, or deployment.

The shared terminal-continuation reference links here so every adopted skill
uses this one procedure rather than copying either command into its own
`SKILL.md`.
