# start-impl on-demand rules and templates

Detail moved out of `start-impl/SKILL.md` so that skill stays under its byte target. Each section
keeps its rule unchanged; read only the section the skill names, when the step that needs it runs.
`references/start-impl-on-demand.md` keeps the progress display.

## Card filter

The optional second argument is a comma-separated list of card IDs to implement:
- `IMPL-1,IMPL-3,IMPL-5` — implement only these cards, skip all others
- If not provided — implement all cards (existing behavior)
- Cards filter respects workstream grouping — only workstreams with a selected card launch; unselected cards inside them are skipped.

## Repair preflight

If reader defects occur, follow `references/measurement-corrections.md` for fresh legacy-closure
adjudication. Forward
`--verification`/`--measurement-repairs` to plan/launch/close. Refusal blocks; permission closes no IV.
Run `repair-preflight` once per attempt, before its first wave, and pass that same JSON file as
`--attempt-context` to every wave, plus each `launch-verify` of the attempt. It revalidates the whole
admitted attempt; explicit `--cards` remains
only this worker's selection. Never widen that selection or omit it to satisfy dependencies.
Collection preserves admitted scope after writer edits; it grants no new launch or verdict.

## Overlapping root causes

While reconciling agent results:
- Read each agent's workstream report
- Check for overlapping root causes between workstreams (two agents may have independently discovered the same underlying problem)
- If overlap exists — reconcile before the next wave: keep the better abstraction, remove the duplicate

## Diff review evidence

Bind the review to the diff: `python3 <resolved-toolkit>/tools/review_evidence.py build --root .
--base <round base> --head <result commit> --decisions <judgments.json>` takes four judgments,
one per behavioural rule, each naming a changed path, plus one keep-or-extract decision per
changed file's longest comment block, and emits the report's `## Diff review evidence` fence.
The report gate recomputes it, so a record that is absent, stale, or copied from another diff
refuses admission while the rule prose stays.

## Update CLAUDE.md (mandatory)

Update an existing CLAUDE.md after every guide execution wave: architecture, shared mechanisms, conventions,
changed module patterns, gotchas and root causes. Remove fixed issues; add two-occurrence warnings
and failed-card debt so later work can reuse the new patterns.

## Version bump (if defined)

Classify major/minor/patch and ask approval. If approved, update manifest/display and
`CHANGELOG.md`, then commit/tag; otherwise leave them untouched and record the skip.

## Whole-tree reading precondition

The named measurement commit must be the result commit or an ancestor of it, so the reading
provably covers a tree the result contains; a commit the result does not reach measured some other
delivery. A card can be deferred; a report precondition cannot — the round that shipped
`Final tests: unavailable` shipped two regressions nobody had looked for. A red reading is
admissible; an absent, `unavailable`, or undated one is not. One whole-tree run satisfies it per
round, taken once at the round's final integration commit — never once per wave.

## Mapping literals in Evidence

An Evidence cell quoting a mapping literal must name, beside it, the same commit as
this report's own `Result commit` — `render_report` refuses one naming no commit or a different one.
Quote that literal whole: a cell that opens `{` and never closes it is refused too, so shorten a
long reading by stating the elision as an elision rather than by cutting it mid-token.
