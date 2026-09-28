# Execution cost controls

Read the relevant section when preparing a launch, writer dispatch or retained-evidence publication.
This procedure extends `runtime-execution.md`; the existing ledger and execution receipts remain authoritative.

### Internal redispatch bound

Each formal cycle attempt has an **internal redispatch limit**: default **1** additional
hunt→repair cycle. The guide's final Execution plan may explicitly
set `**Internal redispatch limit:** 0` through `9`; omission on an existing guide means 1.
This counts additional whole-scope review/repair batches, including a repair without a hunt.
It excludes each planned wave's first dispatch, its declared integration checkpoint, and a
worker's ordinary local edit/test loop. A repeated planned wave/owner is a repair, never another
free planned wave. A cycle admits one hunt, then one repair dispatch per planned wave/owner,
and one integration checkpoint; another hunt or repeated repair starts the next cycle.

Before dispatch, supply `execution_budget` in the existing call/context; both wave CLIs accept
`--execution-budget <request.json>` with these exact fields:

```json
{"record":"docs/cycle-state/<plan stem>-ledger-YYYYMMDD-HHMM.md","feedback":"initial","kind":"planned","cycle":0,"dispatch":"attempt1-wave1"}
```

`feedback` is `initial` only before this guide's first verification, otherwise the same exact
verification head admitted by repair-preflight. `kind` is `planned`, `hunt`, `repair`, or
`integration`; extra cycles start at 1. The request is launch input, not a state store.
The record is the live ledger that `round_close.py ledger-init` created and the package commit
carries (`package-intake.md`). With a real `Parent cycle` and no committed ledger, stop
`BLOCKED` naming `round_close.py ledger-init`; never render briefs, author launch prompts or
launch writers by hand around the refusal. The live ledger stays the input the terminal owner
reads; the terminal ledger it writes under `docs/impl-guides/` is a separate immutable output.
The existing committed cycle ledger owns the visible `## Internal dispatch cost` table. `tools/inner_redispatch.py` locks that
file, appends each reservation and stages only that record before launch; its event ID joins
the existing receipt's `launch` events. Resume compares both HEAD and index, so a restored file
cannot erase a reservation. Aborted reservations stay spent. Keep this section last and commit
it with the next existing execution checkpoint. Integration preserves only validated cost appends;
other pending changes still refuse. Never create a second ledger or remove
rows to make a new session, directory, dispatch ID, or edited limit regain budget.

Native shared writers use the generated `start-native` check instead of global cleanliness:
validated cost appends and declared disjoint sibling writes are admissible, while their own
pre-existing edits and foreign changes refuse. The launch declaration retains ledger-prefix
digests to detect rollback through both index and working file. This read-only startup check
neither reserves again nor changes HEAD; the existing ledger remains the only cost authority.

`round_evidence.py declare` reserves actual writer batches; the native and Codex wave preparers
check before provisioning, and Codex checks before catalogue access. Every writer launch and
protected hunt bound to a real `Parent cycle` requires this request; omitting the plan limit
still means 1. Absent parent or `none` / `none — standalone goal` means standalone execution,
which retains its existing launch path without a mandatory budget record. A final immutable
implementation report is never a mutable cost ledger. Formal `/impl-verify`, `/outcome-review`
and validated terminal/historical-reader roles retain their existing admission.
Native protected launch inventories carry the same metadata as `execution_context`;
`protected_runtime_record.preflight_and_launch` checks and reserves before invoking the transport.
For a native protected batch launched outside that callback, call `tools/inner_redispatch.py --root . --guide <guide> --wave <N>
--agent <whole-scope-batch-owner> --request <existing-launch-request> --reserve` before launching.
Never relaunch a reserved dispatch; report an aborted batch as spent.

At the cap, do not start another batch, raise the limit, or mint a package. Complete the
implementation evidence and hand off to formal independent verification when its existing
readiness checks pass. Otherwise return `BLOCKED`, naming the cap and the missing readiness
condition. A local test failure is evidence for that handoff, not permission for an extra
whole-scope dispatch. The delivery-round counter remains unchanged by this internal accounting.

## Writer test scope

`wave_driver.py` generates the sole structured `Test scope`: card IDs, owned files,
affected modules/targeted reproductions, and `final-integration` as whole-tree owner.
Quoted card baselines, hazards and project-wide gate instructions are requirements for that
checkpoint, not permission for each writer to run them. Missing fast/wave lanes keep the
writer scoped; unavailable targeted execution is reported to integration. Full gates and
independent verification retain their existing rules, including safe evidence reuse.

Transported writer calls carry `writer_dispatch` (base, brief path, test scope). The public
`round_evidence.py declare` path and Codex wave preflight regenerate the entire brief and
compare the actual launch prompt, so an appended override, altered scope, stale prefix or
later native wrapper refuses before admission. Native generated wrappers bind the exact
brief SHA-256 and require the worker to refuse changed bytes. Regenerate briefs for later
repairs; never append a second task/test suffix or author launch prompts by hand.

## Retained-evidence publication

Publication classifies only flat `docs/cycle-state/evidence/round-N/<name>.json|txt|md`
files (also under the existing `docs/plumbrule/` root) as retained evidence, with positive,
un-padded `N`. The staged blob must be a non-executable regular file, at most 256 KiB,
readable UTF-8 without unsafe control bytes; JSON must be an object or array with unique
keys, finite numbers and at most 64 nesting levels. Executable modes, script shebangs
(including BOM-prefixed ones), recognizable Python programs and common shell command
signatures retain the integration gate, even in `.txt` or `.md`. These conservative
signatures can also select integration for a retained source excerpt; no arbitrary prose
is evaluated to prove it inert. Invalid or unreadable candidate data refuses publication.
Unrecognized paths and extensions keep their normal gate class. This data-only class keeps all Markdown,
integrity and lifecycle readers without selecting the toolkit's Python/shell/Node integration
block. A real executable or configuration change in the same staged set still selects that
block. Retained bytes neither become lifecycle state nor authorize any command inside them.
