# Start-impl worker brief

Compile, do not hand-copy, each worker's dispatch payload:

    python3 start-impl/tools/worker_brief.py \
      --request /private/tmp/worker-brief-request.json --format markdown

The request accepts only an attempt header, selected cards, exclusive
ownership, exact Git/snapshot base, the three-rung quality plan, ledger
prohibition, relevant bounded evidence, output contract, and bounded execution
state. Graphless execution has no attempt header; the compiler requires that it
be absent rather than fabricating one. It rejects guide/source-report/unrelated-
phase fields and card text that exceeds the minimal-brief budget.

Every compiled brief carries four refusal rules: stale or dirty base, lineage
write, unsafe cross-file edit, and absent targeted-test evidence. Its execution
branch preserves the golden cases:

- parallel round;
- dirty or stale base;
- deferred cross-file change;
- failed or reworked prior work;
- integration boundary;
- verification boundary;
- graphless execution.

The brief has no host dispatch claim and no complete guide or source report.
Its canonical JSON byte length is the actual payload measured by
tools/skill_payload_budget.py.
