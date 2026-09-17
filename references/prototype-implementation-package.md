# Prototype implementation-package admission

Read this only when `impl-guide` receives the explicit `--package-root` and
`--package` input form. It admits a generated prototype implementation-readiness
package into the ordinary Markdown lifecycle; it does not add a parser, registry,
receipt, cache, sidecar, or a second state store.

## Boundary and exact input

The package is technical evidence generated from the canonical product contract.
Packages now come from the split `design-prototype-skill` repository
(`github.com/mkoslacz/design-prototype-skill`), never from this one; this file
owns only the consumer/validation half of the route, which points outward to that
repository's generated output rather than to any in-repository directory.
It is **not** a lifecycle source, an effect source, a review report, or production
code. Its `stableIds`, `packageDigest`, contract revision, and readiness status
never mint `PKG-nn` (or any other) lifecycle identity. An outcome review measures
only ordinary source reports, never this package.

The caller accepts exactly one explicit pair:

```text
--package-root {exact-prototype-root} --package {relative-package-path}
```

`{exact-prototype-root}` contains `prototype.json`; `{relative-package-path}` stays
inside that root and may be the custom `implementationPackage.out` location. The
caller must not discover either path by filename, timestamp, or a search. Optional
repeatable `--source {exact-active-report-path}` arguments add ordinary review
sources; they do not change the package path, validation root, or package scope.
For example, `deliveries/ready.json` is valid only when its one exact prototype root
is supplied; a missing, wrong, or ambiguous root is `G-PACKAGE-INPUT`, never a
current-working-directory fallback.

## Deterministic admission gate

Before allocating a `docs/audits/operator-findings-...` path, creating an `OP-nn`
row, or creating any card, run the existing validator from the exact prototype root:

```text
node tools/validate-implementation-package.js {relative-package-path} --require-ready
```

Use the validator CLI or its exported `validatePackage(..., { root, requireReady:
true })` API. Do not recreate its target/API observation logic, digest comparison,
artifact freshness check, or readiness calculation in `impl-guide`.

The command must report `valid IMPLEMENTATION_READY`. Treat every non-zero result as
a named stop, show the exact validator output and package/root paths, then wait for
the smallest corrective input. There is no partial OP report, card, guide, or
review-only fallback while any package gate is open.

The only successful order is `validator -> ordinary OP report -> cards`. These gates
apply unchanged to package-only and package-plus-reviews; an optional `--source`
never permits a failed package invocation to emit an OP row or review card.

| Validator result or blocker | Admission gate | Required next action |
|---|---|---|
| `TARGET_DRIFT` or `TARGET_OBSERVATION_*` | `G-PACKAGE-TARGET-DRIFT` | refresh the exact target observation or package against the named target |
| `API_DRIFT` or `API_OBSERVATION_*` | `G-PACKAGE-API-DRIFT` | refresh the exact API observation or package against the named endpoint |
| `MATERIAL_UNRESOLVED` | `G-PACKAGE-MATERIAL-UNRESOLVED` | obtain the material decision in the canonical contract, then regenerate |
| `PACKAGE_STALE`, `HANDOFF_STALE`, `PACKAGE_DIGEST_INVALID`, stale/missing generated output, asset, capture, or Figma binding | `G-PACKAGE-STALE` | regenerate the named package and its bound output; do not hand-edit evidence |
| `SPEC_COMPLETE`, `IMPLEMENTATION_NOT_READY`, or another readiness blocker | `G-PACKAGE-NOT-READY` | resolve the validator-named blocker and regenerate |
| malformed, unsafe, escaping, or unreadable input | `G-PACKAGE-INPUT` | provide one exact safe root/package pair |

The package's current source evidence, target/API observations, output bindings, and
material-decision state are the current evidence after this gate passes. Do **not**
invoke `references/operator-intake-research.md`, re-run web/local research, or
recreate its B/E/C/A/G ledgers for that same evidence. A failing validator is not a
license to research around drift; it remains a package gate.

## Emit the ordinary OP report before cards

On a pass, create exactly one new ordinary report at
`docs/audits/operator-findings-YYYYMMDD-HHMM-prototype-package.md`, run the
lossless lifecycle check, and display `What will be done` before creating the guide
cards. It contains ordinary `OP-nn` rows, one `## Expected effects` row per OP row,
and the standard five-field `## Handoff`.

Keep these sections in this order:

1. `## Package admission` — exact root, package path, validator command/output,
   `IMPLEMENTATION_READY`, package digest, contract ID/revision/digest, and the
   40-character `prototype.revision` used below as the package commit.
2. `## Package concern coverage` — the lossless mapping table described next.
3. `## Findings` — ordinary `OP-nn` lifecycle findings.
4. `## Expected effects` — a mutable target/API/output observable and reproducible
   read for each emitted OP finding.
5. `## Execution preview` — one row per OP finding.
6. `## Handoff` — `Source:` records the exact package input and optional exact
   review paths; `Scope:` contains only the new `OP-nn` IDs. It never contains a
   `package@commit::stable-ID` value.

The report reports package evidence; it does not claim the package itself achieved
an effect or is executable production code. Its OP findings are the sole lifecycle
bridge into cards and later verification/outcome work.

## Lossless concern coverage and specification traces

The coverage unit is each declared material pair `{implementationTargetId}/{concern}`
from the validated package's `targets[].concerns`. `concern` may be `UI`, `domain`,
`data`, `API`, `integration`, `migration`, `security`, `observability`, or `testing`;
only declared material concerns enter this route. Preserve every pair once, in source
order, in this table:

```markdown
## Package concern coverage
| Concern unit | Package specification refs | OP finding | Evidence |
|---|---|---|---|
| `TARGET-CHECKOUT/UI` | `prototypes/acme/implementation-package.json@0123456789abcdef0123456789abcdef01234567::ACTION-CHECKOUT`, `prototypes/acme/implementation-package.json@0123456789abcdef0123456789abcdef01234567::STATE-CHECKOUT-READY` | `OP-01` | validated package output |
```

Each declared concern unit appears in exactly one row and maps to exactly one
package-derived OP finding; no row, duplicate row, or invented concern is allowed.
The package-derived OP may group only traces belonging to that same unit. Resolve
the trace using the package's bound generated implementation specification and test
projection: active action → state → entity/field → endpoint/integration/event/job →
acceptance/use-case records as applicable. Do not omit a relevant declared trace or
create an unbacked trace. If a material concern cannot be mapped to one or more stable
IDs, stop at `G-PACKAGE-SPEC-COVERAGE` before OP emission.

Every trace literal has exactly this form:

```text
{package-relative-path}@{package.prototype.revision}::{stable-ID}
```

The `commit` is the validated 40-character `prototype.revision`, never a timestamp,
package digest, or semantic contract revision. The stable ID remains specification
evidence, not a lifecycle identifier.

## Source and card rules

After the OP report exists, package-only planning reads it as the sole source.
Package-plus-reviews reads it together with each exact `--source` report under the
normal source/merge rules. A review path is never rewritten to the package; the
package is never promoted to a review path.

```markdown
### IMPL-01: Implement checkout state and transport

**Source:** `docs/audits/operator-findings-20260808-1514-prototype-package.md#OP-01`
**Source:** `docs/audits/product-review-v3.md#PR-04` <!-- only when this card also covers the review -->
**Specification refs:** `prototypes/acme/implementation-package.json@0123456789abcdef0123456789abcdef01234567::ACTION-CHECKOUT`, `prototypes/acme/implementation-package.json@0123456789abcdef0123456789abcdef01234567::ENDPOINT-CHECKOUT-CREATE`
```

`Source:` is always an exact ordinary lifecycle finding ref. Package-derived cards
must carry their emitted OP source and a separate `Specification refs:` line; they
must never write `Source: package@commit::stable-ID`. If the same card also covers an
original review finding, preserve each original `Source:` line. The guide Handoff
Scope contains all OP and original review refs, but never package traces.

## Package-only and package-plus-review completion

For package-only, the emitted OP report is the only source that reaches the normal
severity, triage, subject-cycle, card, round, and guide-Handoff steps. For
package-plus-reviews, use the same emitted OP report plus every named active review;
preserve every original review finding ref and apply ordinary lossless selection to
it. Package concern coverage remains exactly once across package-derived OP rows;
overlap with a review may share a card only when both exact `Source:` lines remain.

Neither mode may reopen unrelated legacy work, create a package-native lifecycle ID,
or repeat the already-current research evidence. After the ordinary OP report and
guide are saved, run the normal lifecycle check. The next action stays the usual
`/start-impl {exact guide path}`; package admission does not change implementation or
verification invocation signatures.

## Combined delivery binding

If the admitted OP report is consolidated with other active reports, the resulting merge is a
presentation projection only. The guide retains the exact ordered original report paths and every
native finding ref; it never turns the package, a package trace, or the merge into an outcome
source. Closing retains its common-head dispatch: only one clean common verification-chain head
conditionally dispatches one fresh outcome measurement per original report. Each closing session
accounts for its root through fresh readings and permitted reused scoped achievements.
An earlier scoped entry may measure the current verification
report's explicitly verified subset beside repair; its ordinary EFF work remains queued, and it
never removes an original root from the mandatory closing measurement. Only an `EFF-nn` emitted by one of those measurements may become
that branch's next `work_source` and `effect_source`; it replaces only its own queued branch, and
an achieved reading emits nothing. Use `references/prototype-delivery-phase-machine.md` for this
conditional dispatch and its global gates rather than duplicating queue or executor state here.
