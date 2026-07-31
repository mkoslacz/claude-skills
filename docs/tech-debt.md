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
- **Unconsumed action key:** the root-review preflight returns
  `"action": "initialize_and_ingest_review"` (`root_review_preflight` in
  `lineage/ingress.py`) and nothing in `lineage/`, `tests/` or any skill reads
  it. Informational or half-wired is undecidable from the code; this is for a
  code review with the graph as its subject, not a doc fix — low
- **Skill and reference prose still describes the pre-cutover machinery**
  (snapshot commands, resolver preflights, attempt headers, `pending/`
  persistence, `.review-lineage/receipts/`). Deliberate inter-step state of the
  lineage diet: Step 2 (2.0.0) cut the code, Steps 3–4 rewrite the contract and
  the skill prose. Until then a skill following its own prose against the lean
  CLI fails loudly on the removed subcommands — tracked by the plan
  (`docs/impl-guides/lineage-diet-plan-20260731.md`), not here — noted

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
