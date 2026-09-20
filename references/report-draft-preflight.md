# Draft report preflight

Read this when assembling or checking an editable lifecycle report.

Assemble an editable report or check one already authored before publication:

```text
python3 <resolved-toolkit>/tools/round_close.py draft --root <target> --facts <facts.json> --artifact-path <intended-report-path>
python3 <resolved-toolkit>/tools/round_close.py preflight --root <target> --draft <draft.md> --artifact-path <intended-report-path> --role <role>
```

`draft` prints Markdown without writing/staging; `preflight` is read-only. The independent author
supplies all findings, readings, card outcomes and judgments. `tools/report_preflight.py` derives
repeated Source fields and Handoff Scope, isolates canonical admission/cost JSON, and binds the
cost receipt after the final text is assembled. It never launches a semantic role or executes
report commands. The existing `report` subcommand remains the publication path through the
staged-role dispatcher, accepting these facts as well as its original implementation-report API.

`mechanical-report-v1` facts name `role` (`implementation`, `verification`, `outcome`, `source` or
`decision`), `title`, the ordered `sources`, and an ordered `sections` object. A section is prose,
structured `fields`, or a table with `columns` and `rows`. `handoff` supplies only `State`,
`Evidence` and `Next`; Source and Scope are derived from the tuple and the report's own rows.
Verification facts also supply `source_reports`, the current guide's exact ordered source roots;
for a raw draft, repeat `preflight --source-report <path>` with that tuple. Historical provenance
belongs in a separate field. The author obtains roots from the original guide; the checker binds
these supplied values and does not infer ancestry. Optional `admission` is the code-owned producer
object; optional `cost` supplies runtime inputs (`artifact_commit`, `events`, `local`, optional
`native`), never a hand-typed digest or cost total. The skill's report template still defines the
required semantic sections; assembly invents none.
Structured table cells containing a literal bar refuse rather than silently rewriting the
author's reading; use the existing Expected effects bar-free command rule.

Run preflight while the report is editable, before staging or asking an independent owner to judge
its content. Fix a mechanical refusal with the same author, then re-render and revalidate every
dependent digest. A source-binding or JSON-format correction alone does not require another
semantic launch. If a correction changes evidence, scope or a verdict, the independent owner must
reassess that change. Committed reports remain immutable; a later defect takes the ordinary
IV/EFF route. For new findings the author must still execute the exact Expected effects reading
and establish its discrimination under `references/review-lifecycle.md`; structural checks cannot
do that semantic work.

Keep editable drafts outside a protected clean checkout until original reads finish. Retain raw
native receipts and gate logs once; pass their paths and compact diagnostics through orchestration
instead of printing entire reports or canonical JSON repeatedly. Use `durable_projection.py` for
the existing compact presentation. Neither compact output nor a clean preflight closes work.
