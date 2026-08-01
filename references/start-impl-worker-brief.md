# Start-impl worker brief

Compile, do not hand-copy, each worker's dispatch payload:

    python3 start-impl/tools/worker_brief.py \
      --root . --request /private/tmp/worker-brief-request.json --format json

The request accepts only an immutable guide identity, compact `workstream_id`,
an attempt header, selected cards, exclusive ownership, an
orchestrator-asserted Git/snapshot base, the three-rung quality plan, ledger
prohibition, relevant bounded evidence, bounded additional output requirements,
bounded handoff requirements, and bounded execution state. The compiler
validates the base's shape and emits mandatory worker-local Git ancestry and
clean-worktree checks; it does not resolve lineage or snapshot authority. The
orchestrator binds that assertion during routing preflight. The compiler owns the
closed output contract: it derives base verification/recovery, the clean
commit/hash/non-overwriting-tag protocol, and required
per-card/ownership/collision/deviation/blocked report fields. It also emits the
canonical handoff contract: exact cross-file sentences, required evidence kinds
and exclusions. A caller cannot omit or replace them. Graphless execution has
no attempt header; the compiler requires that it be absent rather than
fabricating one. It rejects
guide/source-report/unrelated-phase fields and card text that exceeds the
minimal-brief budget.

For a continued graph flow, routing first appends `attempt_started` from the
registered guide header, then calls this compiler with that same immutable guide
identity, `attempt`, and `workstream_id`. This tool remains a pure format
compiler: it never writes lineage, selects an attempt, or fills missing
continued-flow facts. Graphless execution uses it with no attempt header.

Every input JSON file is capped at 64 KiB and the emitted canonical brief at
32 KiB. The compiler limits cards, attempts, ownership, evidence, commands, and
additional report requirements before rendering, so a caller cannot turn the
brief into a substitute guide or log archive.

When an explicit `--output` is needed, use a **new**, absolute path outside the
repository whose parent directory already exists. The compiler refuses an
existing destination, including an external hard link to repository content, or
a parent directory that changes after preflight.

Every compiled brief carries executable base verification, including a
fail-closed clean-worktree command, and refusal rules for stale or dirty base,
lineage write, unsafe cross-file edit, blind retry, scope expansion, and absent
targeted-test evidence. The derived tag includes the committed hash and is never
overwritten or automatically deleted. It also keeps merged and final gates out
of the worker's card-level execution: only `quality_ladder.card` is
worker-runnable. Its execution branch preserves the golden cases:

- parallel round;
- dirty or stale base;
- deferred cross-file change;
- failed or reworked prior work;
- integration boundary;
- verification boundary;
- graphless execution.

The exact canonical JSON emitted by this command is the worker's dispatched
payload and the only policy source for `workstream_handoff.py`. Do not wrap it
with a source report, phase reference, or copied procedure. The optional
`--format markdown` view is inspection-only and renders the same fields and
safeguards. The brief has no host dispatch claim and no complete guide or source
report. Its canonical JSON byte length is the actual payload measured by
tools/skill_payload_budget.py.
