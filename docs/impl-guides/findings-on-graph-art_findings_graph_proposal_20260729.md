# What to build

Operator proposal, 2026-07-29. Written down from what the operator asked for in
conversation; it is not a review, carries no severity model and no area list, and
nothing here is an audit finding.

**The operator's own framing:** *"po to jest graf aby trzymać status kodu"* — the
graph is the thing that holds the status, so a finding that lives only in a file
is a finding the system has not really recorded.

## Findings reach the graph without anyone remembering to put them there

A finding that exists reaches the graph as a case as part of the normal flow,
rather than depending on someone knowing to run an extra admission step.

Constraint the operator gave: this must hold **wherever** findings are, not only
on the path that happens to run `/impl-guide` next.

What the operator was looking at when they asked. In the 2026-07-28 verification
round, five findings sat in two registered `verification_report` artifacts and
were on the graph in no form at all: `project-cases` did not see them, no event
carried their text (checked across all 384 events at the time), and their only
pointer was a paragraph in `CLAUDE.md` — inside the section whose own preamble
mandates re-derivation from the graph, so the next agent following the documented
procedure would have deleted it correctly.

## The graph answers which findings are not yet cases

Nobody has to remember whether a given set of findings has already been
registered. The question "what is written down but not yet on the graph" is
answerable from the graph itself.

Today there is no command that reports it. `lint` returns counts and document
integrity; `project-cases` returns cases. Neither can say that a registered
artifact carries rows no case corresponds to, so "already admitted?" is answered
by memory or by re-reading files.

## Getting from the graph to a finding does not require knowing its file

Given the graph, a reader reaches the finding itself without having to know which
document it is in or search for it.

The operator's words: *"nie trzeba było pamiętać gdzie w jakim pliku"*.

## Assumptions this document is written under

Stated here rather than buried in a card, because each is a genuine gap in what
was said and each changes what gets built.

- **"Gdziekolwiek" is read as: any artifact the graph already accepts as
  case-opening** — `review`, `verification_report`, `implementation_report`,
  `proposal`. A findings table in a file the graph does not hold is out of scope,
  because a case must trace to immutable bytes bound to an exact tree, and that
  requirement is not one the operator asked to relax.
- **Automatic admission runs into an existing boundary, and which side gives is
  not decided here.** `ingest-findings` is today an allowed append for
  `impl-guide` only; `impl-verify` may not open cases, which is why the five
  findings above stayed unadmitted after the run that observed them. Making
  admission automatic means either widening who may admit, or moving admission
  into registration. That choice belongs to the implementation cards, with its
  reasoning recorded — not to this document.
- **"Nie gubiły się" is read as a graph requirement, not a file-management one.**
  Nothing here asks for findings to be moved out of documents; the documents stay
  where they are and stay the authority for the wording.
