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
`unread` exempts only non-executable `.md`, `.json`, `.jsonl`, `.txt`, `.patch`, `.diff` and `.log` files
on both sides. A recorded `unread_reads` path under any such prefix blocks reuse that depends on
`unread`. `gate-run` omits this field when it cannot measure access times.
v1 has exactly `schema` `plumbrule-full-gate-boundary-v1`, `unread` (a non-empty list of unique
canonical directories ending `/` at or below one of those roots) and a non-empty `reason`.
A non-executable lifecycle Markdown path is also outside it when every touching commit changes only
those roots and carries one `Gate-Receipt` from `lifecycle_gate_dispatch.py --execute --then-commit`.
Its digest re-derives from the exact diff and blobs, and its gates cover each path's role. Merges,
hand or mixed commits admit nothing. The committed v2 boundary must list the role in `receipt_roles`.

Without `--implementation-report`, `gate-reuse` compares committed trees only. The verifier reuses
the run whenever `python3 <resolved-toolkit>/tools/round_evidence.py gate-reuse --root <repo> --measured <R>`
exits 0 with `--implementation-report <I> --gate <check> --command <cmd>` and the launch's
`--environment <file>`: it records both full-gate rows as
``reused from `<R>` under environment `<file>` SHA-256 `<sha256>` `` and runs a gate itself
only for a reason it records in that row. `gate-run` writes the run's environment values beside its log
as `<log>.environment.json`, the file the launch hands over. Draft preflight rereads the file a row
names, refuses it missing or with another digest, and re-checks the claim under its values; a row
naming none is re-checked in the reader's own environment. `gate-reuse` admits the run when the implementation report
records the same command, runtime, tool versions and environment the verifier would run; if any is
unrecorded or differs, the verifier runs both gates at the verified commit and records the refusal
reason in the row, and draft preflight
refuses the reuse claim (`references/full-measurements.md` when recording or reusing a run; an
acceptance sweep keeps that file's rule). A stale PASS is never evidence; its targeted tests, behaviour checks, negative controls,
readings, audit and staged gate always run. A PASS names only the verified commit, or
``reused from `<R>` `` per gate-reuse.

### Fresh same-HEAD host gate evidence

Native sandbox self-tests use the snapshot/bind/read contract in `full-measurements.md` →
`Fresh same-HEAD gate evidence when the gate exercises the sandbox`. It grants no verifier
executor or reusable verdict; mismatches refuse.
