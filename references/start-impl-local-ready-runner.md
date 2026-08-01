# Start-impl local ready runner

The local ready runner is the repository-local execution boundary for one
already compiled ready layer. It starts exact local argv descriptors and emits
an external process receipt. It is not a graph writer, verifier, host adapter,
or user-interface renderer.

## Exact command

Create the compiled manifest, launch request, and receipt at new absolute paths
outside the repository. Invoke the runner with every public flag explicitly:

```text
python3 start-impl/tools/local_ready_runner.py \
  --root . \
  --manifest /private/tmp/round-manifest.json \
  --request /private/tmp/local-ready-launch-request.json \
  --output /private/tmp/local-ready-process-receipt.json
```

`--manifest` is the compiled output of `round_manifest.py`, not its planning
request. `--request` is the local launch descriptor below. `--output` is a new
external receipt destination. The runner refuses unsafe or pre-existing
external outputs instead of replacing a prior receipt.

## Launch request schema

The launch request is a JSON object with this exact shape:

```json
{
  "schema": "start-impl/local-ready-launch-request/v1",
  "manifest_digest": "sha256:<compiled-manifest-bytes>",
  "launches": [
    {
      "workstream_id": "A",
      "argv": ["python3", "-m", "unittest", "tests.test_example"],
      "worktree": "/private/tmp/claude-skills-local-ready-a"
    }
  ]
}
```

The `manifest_digest` binds the descriptor to the exact compiled manifest.
`launches` has exactly one descriptor for every and only every identifier in
the manifest's compiler-derived `ready_layer`. A descriptor has a nonempty
argv array, never a shell command string. Each `worktree` is absolute,
distinct, local, and isolated: it cannot be the repository root, shared with a
second descriptor, or nested inside another selected worktree. The runner does
not discover commands, create worktrees, infer ownership, or fill missing
descriptors.

## Preflight and lifecycle

1. Compile the planned DAG with `round_manifest.py`; a `plan_vs_derived`
   deviation is not executable by this runner.
2. Open legal graph attempts independently through the generic `append` route
   in `references/start-impl-routing.md` where the continued flow requires them.
   The local runner neither opens nor changes attempts.
3. Build the external launch request with the exact manifest digest and the
   ready-layer bijection. Pass the command above.
4. The runner validates repository identity, the compiled manifest, the launch
   request, descriptor bijection, worktree isolation, and the external output
   before starting a child process.
5. The runner follows an `all-start-before-wait` lifecycle: it calls `Popen`
   once for every ready-layer descriptor before it calls `wait`, `communicate`,
   or polls any child. A later spawn failure
   terminates and reaps earlier children. A nonzero child exit terminates and
   reaps remaining children. Neither path emits an overall success outcome.

The runner does not run descriptors serially, add a descriptor absent from the
ready layer, or omit an identifier that the compiled manifest names.

## Process receipt schema and authority boundary

On completion, the runner creates one external JSON receipt with this exact
shape:

```json
{
  "schema": "start-impl/local-ready-process-receipt/v1",
  "identity": {
    "manifest_digest": "sha256:<compiled-manifest-bytes>",
    "request_digest": "sha256:<launch-request-bytes>"
  },
  "outcome": "succeeded",
  "processes": [
    {
      "workstream_id": "A",
      "argv_digest": "sha256:<argv>",
      "worktree": "/private/tmp/claude-skills-local-ready-a",
      "started": true,
      "state": "exited",
      "exit_code": 0
    }
  ]
}
```

`outcome` is exactly `succeeded`, `failed`, or `spawn_failed`. A process
`state` is exactly `exited`, `failed`, `cancelled`, or `spawn_failed`; a
process has `started` set to `true` or `false`, and `exit_code` is an integer or
`null`. The receipt has no timestamps or additional lifecycle fields.

The receipt is process-only. It records no `.review-lineage` mutation, graph
integration, verification, handoff delivery, user-facing delivery, UI
rendering, agent reasoning, host queue state, host wait claim, or time field. A
process exit is not evidence that a worker made a correct change. The receipt
does not prove graph mutation, verification, or user-facing delivery.

The normal completion route remains unchanged: the orchestrator owns graph
progress, postflight, integration, and later `impl-verify`; the existing
terminal continuation contract remains separate.
