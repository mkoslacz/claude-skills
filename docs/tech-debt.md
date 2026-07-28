# Tech debt backlog

Low-impact and cosmetic items moved out of `CLAUDE.md` > Known Issues & Tech Debt
so that list stays at the ~10 things a fresh session actually needs. Nothing here
is a case on the lineage graph — these have never been observed by a review, so
`/impl-guide` cannot plan them until one does.

Read graph state with `python3 references/lineage-v4.py project-cases --root .`,
never from this file.

## `lineage/` internals

- **`case["events"]` is a declared, dead field.** Initialized in
  `_apply_case_opened` *and* `_apply_attempt_started`
  (`lineage/projection_handlers.py`), appended to by nothing. It spread to a
  second site rather than shrinking — low
- **`lineage/cli.py` dispatch defaults to `lint`**, so a subcommand registered
  without an entry in `SUBCOMMAND_HANDLERS` silently runs `lint` instead of
  erroring. It was a bare fall-through off the end of an `if`/`elif` chain until
  that chain became the handler table; the default was kept deliberately so the
  extraction changed no behaviour, which means this item is unchanged too — low
- **Durable atomic JSON write has two implementations**: shared
  `write_atomic_json` in `lineage/model.py` and a private copy in
  `lineage/legacy_bootstrap.py`. Same shape, different error vocabulary — low
- **`StaleGraphHead` subclasses `GraphError`**, so any `except GraphError` not
  preceded by `except StaleGraphHead` reports a CAS failure as `invalid` rather
  than `stale`. Fixed in `ingress.py`; `legacy_bootstrap.py` unchecked — low
- **`lineage/legacy_bootstrap.py:1286` `_document_ref_parts` re-implements the
  locator decomposition `parse_document_ref` owns.** Binding to the *current*
  ref set would be wrong there — an archived guide lives at an archived revision
  — but the parsing should still be shared — low
- **Unconsumed action key:** the root-review preflight returns
  `"action": "initialize_and_ingest_review"` at `lineage/ingress.py:195` and
  nothing in `lineage/`, `tests/` or any skill reads it. Informational or
  half-wired is undecidable from the code; this is for a code review with the
  graph as its subject, not a doc fix — low
- **`lineage/ingress.py` imports `canonical_json` and never uses it** — cosmetic

## Skills

- **An agent crash with nothing committed is not a WORKTREE LOSS, and
  `start-impl` has no name for it.** The incident template's fields ("Reported
  changes", "Time wasted") assume work existed and was lost; a crash before the
  first commit produced none, and the template cannot express that without a
  false claim. Only the first state justifies hunting for partial results. Give
  the two states separate reports — low
- **Goal mode (`impl-guide --goal`): the `/goal` evaluator counter can reset on
  session resume (`--resume`)**, so its transcript-only max-iteration guard
  remains imperfect. Lineage graph evidence preserves genealogy but cannot
  change the evaluator's internal counter — low
- **`session-wrap-up/SKILL.md` loaded via the skill system may show stale text
  until the symlink cache refreshes.** The file itself is correct — cosmetic
