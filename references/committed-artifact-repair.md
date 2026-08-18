# When the Committed Artifact Is Itself the Defect

On-demand reference for one stuck state the review lifecycle does not resolve by retrying, editing,
or replanning: a **committed**, immutable guide or report whose own refs will not parse. Read it only
when `check` or `open` refuses over such an artifact — not for an ordinary planning mistake in a
draft, which is fixed by editing the draft.

## The case

A guide is committed with `verified` cards, and one card's `**Source:**` line, or the guide's own
Handoff `Scope`, carries a ref the checker cannot resolve. `_validate_scope`
(`references/finding_guard.py`) then reports a shape of:

```text
{path}: Handoff Scope exact refs differ: Scope names {ref}, which no card **Source:** line does;
card **Source:** lines name {ref} ({card ID}), which Scope omits
```

— the literal instance is pinned by
`python3 -m unittest tests.test_finding_guard.FindingGuardTests.test_scope_ref_mismatch_names_the_role_and_the_owning_card`.
`main()`'s error gate is unconditional: any entry in `analyze()`'s error list makes **both** `check`
and `open` print every error and exit 1 before either command's success branch runs, for the **whole
repository**, not only the offending artifact. That is deliberate — a silent no-op must not read as
a closure — and it is what the same mechanism does for any other analysis error too, pinned end to
end by
`python3 -m unittest tests.test_finding_guard.FindingGuardTests.test_confirmed_rejection_closes_one_unplanned_eff_but_not_a_live_one`.
Measured at `szallasappsource@9da1f56`: `open` exited 1 with one ERROR and no output, while fifteen
of that source's sixteen findings were in fact closed by independently verified cards.

## What immutability forecloses

`references/review-lifecycle.md` already states a committed lifecycle artifact is immutable.
Rewriting, renaming-with-edits, or deleting one is refused by name:

```text
{path}: committed lifecycle artifact is immutable; write a new file
```

pinned by `FindingGuardTests.test_rejects_a_committed_rename_with_edits_in_one_commit` and its
sibling non-ASCII-path case. A guide whose cards are already `verified` also forecloses the
successor-migration route `references/goal-loop.md` documents for a legacy, unattempted package: its
own text refuses a successor once implementation or verification evidence names the guide it would
replace — "`BLOCKED`: a replacement would create competing card histories, so obtain an operator
decision or plan a new reported finding instead." A `verified`-carrying guide always carries that
evidence, so a successor restating its cards is always this refusal, never the narrower migration it
guards.

## What a project does

1. **Ask first whether the unreadable shape is a grammar gap or a genuine defect.** A gap is a shape
   a still-safe, more permissive grammar could legitimately learn — teach the checker, never the
   artifact; a reader fix is not an edit to the artifact and never collides with immutability. This
   is precedent, not theory: the abbreviated continuation ref that produced this exact incident was
   closed exactly this way in `IMPL-01`/`IMPL-02` of
   `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`,
   pinned end to end by
   `FindingGuardTests.test_an_abbreviated_card_source_plans_every_finding_it_names`.
2. **When it genuinely is not** — a wrong ID, a truly ambiguous antecedent, any shape the parser
   correctly and permanently refuses by design — there is no closer today. `rejected` does not apply:
   the work was done, and nothing was decided against it. `discharged` does not apply: it needs
   exactly two card refs, one `verified` and one that cannot converge, and a cardless ref mismatch has
   neither. `landed` does not apply: the work went in through a card, not a direct commit outside the
   cycle, and claiming otherwise to fit the vocabulary would misstate what happened. `check` and
   `open` stay refused for the whole repository — the guard's own tested behaviour above, not a bug
   to route around.
3. **Escalate; do not invent.** `references/review-lifecycle.md` already sets the bar: `rejected`,
   `discharged` and `landed` are the whole vocabulary, and a new word "need[s] their own measured
   failure first." This case clears the "measured" half. It does not by itself clear "first," and it
   does not stand in for an operator's decision. Bring the case to the operator; do not ship a fourth
   word to close it unasked.

## What a project must never do

- Edit, rewrite, or delete the committed artifact — the immutability guard refuses this by name.
- Let a successor or migration guide restate the artifact's already-`verified` cards — the
  competing-histories refusal above applies regardless of intent.

## Why this file exists

The incident is real and was paid for: a delivery in another repository finished eleven cards
verified with its own checker permanently red, on a malformed ref in a committed guide nobody there
introduced and nobody there could close. This file cannot make that state closable — nothing in this
round did — but it stops the next project from re-deriving the diagnosis under time pressure, and it
stops a private workaround (an edited guide, a restating successor, an invented decision word) from
looking safe.
