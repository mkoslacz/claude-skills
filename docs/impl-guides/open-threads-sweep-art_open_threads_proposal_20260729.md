# What to build

- **Producer:** `impl-guide-proposal`
- **Artifact:** `art_open_threads_proposal_20260729`
- **Run:** `run_open_threads_proposal_20260729`
- **Date:** 2026-07-29
- **Toolkit version:** 1.25.0
- **Source:** the operator's own request, stated in session. No report precedes
  this document and none is owed — `## OPERATOR PROPOSAL` in `impl-guide/SKILL.md`.

The operator's problem, in their terms: the toolkit can answer *is this case
closed* (`project-cases`) and *is the graph consistent* (`lint`). It cannot
answer the question an operator actually asks — **what is still open, everywhere,
and what is to be done about it.** No skill, command or document collects that.

## Measurements this proposal was written against

Taken 2026-07-29 by `lint` and `load_graph` on both graphs the operator named.
Every figure below was re-measured in this session and agrees with the
operator's table except where marked.

| | `discinventoryz` | `claude-skills` |
|---|---|---|
| cases total | 84 | 113 |
| open | 14 (+1 `accepted-risk`) | 20 |
| cases with no attempt | 10 | 12 |
| attempts `evidence_state: unverified` | 2 | 8 |
| finding rows never admitted | 31 in 6 artifacts | 56 in 7 artifacts |
| findings tables the parser cannot read | 2 | 4 |

Three further facts were measured here and are load-bearing for what follows.

1. **All 13 artifacts holding unadmitted rows still carry their ref sets
   forward.** `ref_set_is_current_or_carried_forward` returns `True` for every
   one of them on both graphs, and neither graph's `head_moves` chain contains
   a `revert`, `rollback` or `override` — `claude-skills` holds 19
   `manual_hotfix`, 19 `cherry_pick` and 1 `observed`; `discinventoryz` holds
   17, 16, 3 `merge` and 1 `observed`. The first such operation makes all 87
   rows permanently unadmissible and unplannable. **The backlog has an expiry
   date and nothing watches it.**
2. **The six unreadable tables are not lost findings.** All six are `review`
   artifacts whose table heads `| # | Area | Severity | … |` — an `Area` column
   the canonical parser deliberately refuses to read as `type`. Counting each
   document's data rows against `graph.review_projections` for that artifact:
   16/16, 16/16, 13/13, 9/9, 8/8 and 44/44. **All 106 rows are admitted**, under
   the older `CR-A{NN}[-{hex}]` producer scheme. `columns_unreadable` therefore
   means *the parser cannot repeat the reading*, not *these findings have no
   case* — and today `lint` reports only how many, so nobody can tell those two
   apart without writing this measurement by hand.
3. **The producer literal is recoverable, not guessable.** Reproduced by
   fingerprint on both graphs: `implementation_report` → `start-impl`,
   `verification_report` → `impl-verify`, `review` → `extended-code-review`.
   The first two are already fixed by the table in `### Partial-bootstrap
   ingress`; the third is not in any table and was recovered by matching
   `review_case_fingerprint(candidate, row.normalized)` against a registered
   case's fingerprint.

**One divergence from the operator's numbers, reported as asked.** The head of
this graph is `evt_planfix_20260729`, not `evt_planfix_run_20260729`. Every other
figure matches.

## A skill that collects every open thread into one re-derivable document

Outcome: invoking one command produces a single document that states, for a
named set of repositories, every thread that is still open — unadmitted finding
rows, open cases with no attempt, attempts whose evidence is unverified, and
findings tables whose reading cannot be repeated — with what is to be done about
each, and from which the work can be continued.

Constraint the operator stated: it must work when the threads hang on many
source artifacts and many repositories at once, because that is the actual state.

Constraint the operator stated: the document may not close anything.
`verified_resolved` stays the exclusive property of `/impl-verify`, on its own
evidence. A thread-collecting skill is not a verification and must not become
one through the back door.

Constraint the operator stated: it may not edit a closed artifact, may not
paraphrase a finding row, may not pick authority by filename, date or `latest`,
and may not guess the `producer` literal.

Assumption being planned under, because the operator did not settle it: the
document is written to `docs/audits/` in the repository the skill is invoked
from, even when it covers several, and is re-derived rather than edited.

## Admission of unadmitted rows performed by the skill, with the producer reproduced

Outcome: the skill runs `ingest-findings --artifact-file` itself for every
registered artifact holding unadmitted rows, so the gap closes in the run that
found it rather than waiting for someone to remember.

Constraint the operator stated: the `producer` literal is never guessed. Where a
new artifact type appears, the literal is reproduced against an already
registered fingerprint before the first admission goes out.

## Separation of a live thread from one already fixed, by measurement

Outcome: before anything becomes a card, each admitted row is classified by
measuring the current tree — not by its age, not by reading the finding's own
wording — and the measurement that decided it is recorded beside the row.

The operator's reason, in their terms: `ingest-findings` opens every row as
`open`, including rows whose defect has been gone for four rounds. Without this
step the product is a task list that is mostly out of date, and worse than its
absence because it is trusted.

## Naming the repository a finding belongs to, and the route to a case there

Outcome: a row whose `Location` points outside the repository that observed it
is named as such, its target repository is named, and the one legal route to a
case in that repository is stated.

The operator's evidence: four of the six findings in `impl-report-v4-07-08`
point at files of this toolkit, not at `discinventoryz`. No `/impl-verify` in
`discinventoryz` can ever close them, and the model has no notion today of a
finding belonging to another repository.

## `lint` names the artifacts whose findings table it could not read

Outcome: `lint` reports which artifacts fell into `columns_unreadable`, not only
how many, symmetrically with `unadmitted_findings_rows`.

The operator's reason, in their terms: today they are invisible, so passing over
them in a collecting report would reproduce exactly the defect the skill exists
to cure.

## The toolkit's skill count is derivable rather than restated

Outcome: the number of skills stops being a literal repeated in prose and
becomes something read from the filesystem, or is removed where it earns
nothing.

The operator's reason, in their terms: `17 skills` stands in five places today,
an eighteenth skill invalidates all five, and this repository already has this
exact class of defect written up as *a counter in prose that nothing watches*.
Raising it quietly would be its sixth occurrence.
