# Protected whole-block evidence reuse

This on-demand contract derives deterministic reuse facts from the exact checkout, runtime receipt,
Markdown artifacts, and Git, then discards them. It creates no registry, cache, receipt sidecar, or
lifecycle state. Protected launch admission is owned by
`references/runtime-execution.md` → `## Protected independent admission`; durable output is owned by
`references/review-lifecycle.md` → `## Durable evidence and compact projection`.

## Whole-block evidence reuse

Reuse is permitted only for a complete deterministic pre-report block produced in the current
cycle/batch after every writer is terminal. It is evidence-only. An economy producer may execute the
commands; only a protected verifier may interpret them or own a verdict.

```text
cycle_id
batch_id
producer_id
run_id
task_class
producer_authority
producer_route
execution_owner
verdict_owner
writer_terminal_evidence
canonical_cwd
worktree_git_dir
head
head_tree
index_tree
staged_paths
tracked_worktree_diff
untracked_paths
subject_paths
subject_digests
runtime_identity
tool_versions
environment_selectors
report_stage
started_at
ended_at
commands
log_path
```

The protected verifier directly reads the complete log and recomputes every field. IDs must match
the current batch's committed Markdown launch/routing envelope. `task_class` must be `gates`;
`producer_authority` must
be `evidence-only`; `producer_route` must name the exact neutral and resolved route. The execution
owner must be the producer, while the distinct verdict owner is the protected verifier.

Every cycle/batch/producer/run and owner ID is a nonempty string. Canonical cwd and Git-dir are
existing absolute real paths; HEAD/tree/index are exact 40-hex Git object IDs. Subject paths are
unique sorted canonical repository-relative POSIX paths (never absolute, `.`/`..`, or backslash),
and runtime/tool/environment maps have nonempty string keys and values. Equality between two null or
malformed values is never evidence.

`writer_terminal_evidence` must match the admitted duplicate-free writer set and prove every writer
joined terminal before `started_at`. Canonical cwd/Git-dir, HEAD/tree/index, and the empty
staged/tracked/untracked sets must match the current physical checkout. `subject_paths` is the exact
ordered relevant path set; `subject_digests` is its exact path-to-SHA-256 map recomputed from current
bytes. `runtime_identity`, every named `tool_versions` row, and all `environment_selectors` match
current values. Commands are the full documented argv list in order, each with complete
stdout/stderr, integer zero status, and bounds. `report_stage` is `before-report-staging`.
Citation fields `directly_read`, `log_path`, and `log_sha256` bind the bytes read.

Any changed subject byte, runtime/tool/environment selector, writer state, route/authority/owner,
commit/index/worktree fact, command/log byte, missing or partial field, nonzero status, live or
time-sensitive input, wrong checkout, or ambiguous attribution reruns the whole block. Each verifier
still stages only its own report and independently runs that report's derived reader; that gate is
never reused.

Semantic correctness, security judgment, lifecycle closure, outcome classification, final gate
meaning, and every non-inert verifier probe are never reusable, even from an admitted block.

## Full-gate evidence

Full regression and quality gates cover the whole tree; an implementer-owned acceptance sweep's
record is gate evidence too, its at-target verdicts the verifier's. Producer: the orchestrator's integrated
run at the implementation's result commit (`Final tests:` count and commit), recorded by
`round_evidence.py gate-run` in the report's `## Full-gate runs`; a writer's worktree run never is. Input: every tracked path. One under `docs/audits/`, `docs/impl-guides/`,
`docs/plumbrule/` or `docs/cycle-state/` is outside it only under a prefix the gate's owner declares
unread in `.plumbrule/full-gate-boundary.json`, a committed regular file unchanged since the run.
v1 has exactly `schema` `plumbrule-full-gate-boundary-v1`, `unread` (a non-empty list of unique
canonical directories ending `/` at or below one of those roots) and a non-empty `reason`.

Without `--implementation-report`, `gate-reuse` compares committed trees only. The verifier reuses
the run only when `python3 <resolved-toolkit>/tools/round_evidence.py gate-reuse --root <repo> --measured <R>`
exits 0 with `--implementation-report <I> --gate <check> --command <cmd>`: the implementation report
records the same command, runtime, tool versions and environment the verifier would run; if any is
unrecorded or differs, the verifier runs both gates at the verified commit and draft preflight
refuses the reuse claim (`references/full-measurements.md` when recording or reusing a run). A stale PASS is never evidence; its targeted tests, behaviour checks, negative controls,
readings, audit and staged gate always run. A PASS names only the verified commit, or
``reused from `<R>` `` per gate-reuse.

### Fresh same-HEAD host gate evidence

A gate that exercises the native sandbox itself cannot run inside that same non-reentrant
sandbox. Do not give `sandbox-exec`, a shell, an interpreter, or the whole gate a protected
`no-sandbox` capability. The existing authorized host integration actor may produce the exact
published full gate after every implementation/report writer is terminal, on the final committed
implementation-report HEAD. The protected model gains no host executor. Its independent verdict,
readings, negative controls, falsifiability and report-staging gate remain its own work.

`tools/protected_gate_evidence.py` is the read-only bridge for that fresh measurement, not reuse
of an earlier `Final tests:` result. Before the existing `round_evidence.py gate-run`, its
`snapshot` command captures the physical cwd/Git-dir, HEAD/tree/index, every tracked path's mode
and bytes, complete collected writer union and evidence-only producer identity. A pre-existing
empty external directory is named for interpreter identity reads; the reader creates no temp
directory and executes only the existing code-owned identity snippet. The ordinary producer owns
the host gate lock and complete native output. `bind` then requires an unchanged snapshot and
exit-zero native result, checks its complete log and bounds, and emits an ephemeral descriptor.
Neither command runs a gate, edits the source, stages a report or creates lifecycle authority.

Put that descriptor in `protected_dispatch.envelope.same_head_gate_evidence` before dispatch.
The existing plaintext payload binding binds its exact paths and hashes to the native admission.
After admission, the verifier calls `read` with the actual broker-owned `admission.json`, its
independently selected published command, gate, interpreters, tools and environment selectors.
The reader recomputes the dispatch binding and current tracked bytes, requires precisely the
admitted complete/clean writer union to have joined before the native run, and keeps the producer
distinct from the protected execution/verdict owner. It rereads the record and full log, verifies
their bound hashes, byte count, last line, native exit and chronological bounds, and re-probes
the independently named runtime/tool/environment identity. It never executes recorded gate argv
or an interpreter name taken from the record. Its complete log and mechanical evidence output
still require the protected owner's direct reading and interpretation.

A different physical checkout, any changed HEAD (including a docs-only commit), changed tracked
bytes/index, dirty state, missing or unfinished writer, changed selector/command/log, red gate,
late run or unbound external pointer refuses. No `.plumbrule/full-gate-boundary.json` or unread
prefix is introduced. An inadmissible reading is `BLOCKED`, not a PASS, a sandbox exception or
permission to run another suite. Record a successful reading in Global checks as fresh host
producer evidence at the exact Verification moment commit, with the reader command/status and
log path/hash; never label it `reused from` an earlier result. The subsequent report is independently
staged and checked as usual. This descriptor and reader output are ephemeral evidence, not a
second registry, persisted lifecycle store, terminal verdict or closure.
