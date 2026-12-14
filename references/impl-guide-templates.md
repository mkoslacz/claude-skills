# impl-guide on-demand templates and rules

Detail moved out of `impl-guide/SKILL.md` so that skill stays under its byte target. Each section
keeps its rule unchanged; read only the section the skill names, when the step that needs it runs.

## No path argument and pre-5.0 reports

If no path argument, consider only reports carrying the lightweight `## Handoff` block with all
five fields: Source, Scope, State, Evidence, and Next. Choose one only when the user's request and
document metadata make it unambiguous; otherwise list candidates and ask for an exact path.
Pre-5.0 reports remain readable only when named explicitly. Before planning one, import its selected
actionable rows into a new operator findings report so the new guide never points at an untracked ID.

## Scope and agent-line paths

In either derivation (a card's `#### Scope` and its agent line), a path a step merely cites as its
source or forbids touching joins neither `#### Scope` nor the agent line.

A card's `- New files:` list and any path its own `#### What to do` requires deleted or removed are
derived from the card's own instruction, not from what is on disk, and unioned into both the card's
`#### Scope` and its agent line **before any existence filter** — filtering a card's paths against
the tree drops the path the card exists to create, as one round's wave-3 collection was refused for
a file its `#### Scope` and agent line both omitted. A required path absent from either is a plan
defect naming the card and the path.

## New patterns

Step 5 scans all cards for changes creating NEW shared mechanisms, patterns, or architectural
precedents:
- Cards creating new files in shared locations (middleware, utils, schemas)
- Cards establishing a convention multiple others will follow
- Cards changing the module template or architecture layers

Summarize these in the guide's `## New Patterns This Guide Introduces` section so implementing
agents know what architecture changes to expect and can implement foundations first:

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| {e.g., Shared validation middleware} | IMPL-3 | src/middleware/validate.ts | IMPL-3, IMPL-7 |

**Note:** Cards that CREATE patterns must be implemented BEFORE cards that USE them. The execution
plan reflects this.

Omit the section if no new patterns are introduced.

## Rendered cells and finding references

A `Value at emission` cell is the executed reading's own stdout, so the renderer **refuses** a cell
whose command exited non-zero or printed nothing, names the card and quotes the exit status, and the
reading is repaired before the guide ships: a cell reading `(exit 1, no stdout)`, or standing empty,
leaves a verifier nothing to compare against and is a defect of the finding rather than of the
implementation.

Mint every finding reference through one helper instead of formatting one by hand wherever a
renderer needs one. The form is `{report}#OP-{n:02d}` — two digits, always — and
`mint_finding_reference` in `tests/test_falsifiable_card_contract.py` is that helper; its reader
refuses a three-digit `#OP-` reference in the staged or newest guide or audit, so a report's tenth
finding can never reach a committed artifact as a three-digit ref.

## Requires line

**`Requires:`** names a capability the card cannot run without — most often `isolated workspace`,
when two parallel agents would otherwise write the same file. Add the line only when it is true; an
unmet requirement forces the card into its own guide execution wave rather than silently overlapping
another agent.

## High-tier discipline

`high-tier-discipline` keeps `high` for open architectural, security or state-machine choices: the
executor must pick a design, a trust boundary or a transition rule the card does not fix. A card that
names its change, its files and a deterministic test per DoD bullet leaves none of those open, so it
starts on `standard` even when its files are core orchestration (`tools/round_close.py`, the phase
contract, an adapter). Touching a critical file is not an architectural choice; an unfixed design is.
Evidence still escalates: a card that recorded `failed` or `partial` follows the retry ladder.
