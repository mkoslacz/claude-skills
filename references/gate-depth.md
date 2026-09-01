# Gate-depth contract

This repository has three gate depths: `fast`, `wave`, and `full`. They are
selection names, not reasoning labels. A depth is a whole-repository view: the
Python test modules and the declared Node test files remain one membership
universe even when one command executes only one runtime.

## Membership

`tools/gate_depth.py` is the executable declaration and reader. Its explicit
Python memberships are assigned from the quiet-machine profile and the
measured runtime, I/O class, flakiness, and blast radius. Test naming such as
unit or integration is not an assignment signal. Node test files are declared
at `full` until a recall comparison admits a shallower selection.

The declaration is fail-closed:

- A Python member listed at `fast` or `wave` must be discovered in `tests/`.
- A member absent from both shallow lists resolves to `full`.
- A member listed twice or under an unknown name is refused.
- Node suites absent from a shallow declaration remain in `full`.

`full` selects the complete discovered universe. It does not carry a previous
result, and the reader stores no gate outcome.

## Admission and demotion

No gate point defaults to a shallower depth. A shallower selection becomes
admissible only after a seeded-defect recall comparison shows that it catches
every defect caught by `full`; runtime cost alone is insufficient. A test that
produces both outcomes on one unchanged tree during one round is immediately
at least `wave` for that round and is named in the round report. A flake seen
during independent verification is an `IV-nn` row naming the class; the
verifier does not edit its fixture. Budgets are re-derived on a quiet machine.

## Reader interface

`modules_for_depth(name, root)` returns Python modules. `members_for_depth` and
`node_suites_for_depth` expose the whole-repository view for callers that also
run Node. An unknown name raises `GateDepthRefused` with that name. The
concurrent runner defaults to `full`, so selecting a shallower depth is always
an explicit caller decision.
