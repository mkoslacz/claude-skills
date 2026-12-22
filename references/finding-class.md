# Finding classes

Read this file only when a step that cites it applies.

## Declaration

Every `CR-`, `LCR-` or `IV-` row in `## Findings` carries exactly one reader-visible clause in
any cell: `Class: {the assumption or invariant it breaks}; sweep: `{command}`; instances: {N}`.
An `IV-` clause sits in the Problem cell before `Reach:`, which remains the cell's final clause.
Each row also carries exactly one reader-visible `First found by: {word}` clause. `{word}` is
`consumer`, `matrix`, `review` or `differential`, with an optional ` — {evidence}` suffix. `review`
covers a reviewer, verifier, the toolkit's own cycle and a release gate. If a row names two origins,
use the first its report states. In an `IV-` row this clause sits in the Problem cell before `Reach:`.
HTML comments and strikethrough text are invisible and declare neither clause. Other finding
prefixes declare neither class nor origin. A `CR-`, `LCR-` or `IV-` row whose `First found by`
word is `consumer` also carries the `Prior fix:` clause — one per related earlier finding, as
`Prior fix: {ref} — {a, b or c}: {quote}`, or exactly one `Prior fix: none found —` followed
by the census command in backticks — and the reader refuses it without one, prospectively.

The clause names the broken invariant. Its bounded sweep runs against the target repository and
prints one instance per line as `path` or `path:line`. `Read how` contains that command verbatim,
and `Value at emission` lists the population: `{N} instances: `{path}`, …; target: 0`, or
`{N} instances: `{path}`, …; target: {k} exceptions: `{path}` ({why it stays}), …`. Each
exception must be one of the listed instances and carry its reason. The reader checks the visible
declaration and value; it never runs a sweep.

Use `Class: singular — {reason}` only for a named unique subject with no earlier fix of its class.
A row with a `Prior fix:` relation `a`, `b` or `c` is refused as singular: a related finding with one
instance left declares the class with a sweep that prints that instance. A verifier who finds a
sibling disproves the exemption and records a class-form `IV-nn`.
These rules are prospective: only new source and verification reports owe either clause.

## Readers

`finding_class_errors` checks source and verification findings. `class_card_errors` checks guide
cards against their cited class findings. `class_sweep_errors` checks implementation re-sweeps and
verification controls. They live in `tools/report_preflight.py` and are called by staged-artifact
tests; none executes a sweep or selects a report by its filename.

## Open-class sweeps

A `Class:` sweep scans dynamically: a pattern, an AST walk or a tool's output over the whole repository. It is never a closed, hand-enumerated list such as `for t in A B C`, which cannot find the sibling nobody named. Closed enumeration is reserved for `Class: singular` and for an explicit per-exception clause.

## Card, writer and verifier

- **Card:** a card citing a class-form finding lists every emitted instance path, backticked, in
  `#### Scope`. Its `#### Definition of Done` contains the sweep verbatim and states the target.
  Three or more instances use the shared-mechanism rule in
  `references/worker-execution-protocol.md` `### Step 3`.
- **Writer:** re-run the sweep before returning. Fix new instances in scope and report those
  outside it. Record each attempted class card in `## Class sweeps`:
  `| Card | Finding | Sweep | Value at result | New instances |`. The value starts with its
  instance count. `New instances` is `none`, `fixed: …` or `reported: …`; a count off target is
  `reported: …`. For each class-form card, its writer declares the census's
  `CLASS_HISTORY_SEEDS` row in `tests/class_history.py` with its pre-fix commit, paths that include
  the census's own table, and expected sites.
- **Verifier:** re-run the sweep at the result commit, plant one sibling in a managed probe
  worktree per `references/managed-probe-worktrees.md`, and re-run it. Record
  `## Class negative controls` with columns
  `| Finding | Card | Planted sibling | Value now | Value with sibling |`; each value starts with
  its count and the planted sibling is a backticked `path[:line]`. Run `tests/class_history.py` on
  the declared seed row beside the planted sibling. A card is `verified` only when
  `Value now` meets the source target and `Value with sibling` is greater. A partial fix is
  `partial` with a class-form `IV-nn`; a sweep the sibling does not move is an `IV-nn` carrying a
  corrected sweep for the ordinary replan.
