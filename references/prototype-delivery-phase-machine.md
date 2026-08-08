# Prototype delivery phase machine

Read this reference when a Review Cycle delivery run needs selective repair, repeated verification,
more than one source report, or outcome work. `references/review-cycle-phase-contract.py` is the
executable oracle for the rules below. Markdown artifacts and Git remain authoritative: callers
derive inputs from exact committed paths, run the model in memory, and discard it. Never serialize
the object, append state to this file, or introduce a registry, receipt, cache, or sidecar.

## Exact inputs

The current snapshot carries:

- ordered `root_sources`, plus exact `work_source` and `effect_source` report paths;
- the current guide, latest implementation report, and verification-chain head;
- exact target source findings and guide cards;
- implementation evidence with a caller-resolved Git order and the attempted-card set;
- verification evidence naming that exact implementation report and previous chain head;
- one outcome for every guide card, using `not checked` for abstention;
- target `IV-nn` refs and the exact target cards they name;
- results of the full regression suite, complete quality-gate block, and holistic audit; and
- exact open sets used to print `O(n)`, `left(n)`, `entered(n)`, and the target subset.

An exact path is a repository-relative `.md` path without discovery syntax or a grouped fragment.
The caller establishes evidence order from Git; a timestamp or filename sort is not authority.

## Conformance phases

| Current phase | Required evidence | Legal next phase |
|---|---|---|
| `implement` | an exact implementation report for all initial target cards | `verify` |
| `verify dirty` | a newer implementation report covering exactly the repair selection | `verify` |
| `verify` | a fresh report bound to that implementation report and the chain head | `verify clean` or `verify dirty` |
| `verify clean` | every target card cumulatively verified, no target IV open, global checks complete | `outcome` |
| `outcome` | every ordered root measurement and then every emitted effect batch | `success` or `effect plan` |
| any nonterminal phase | bound, stall, recurrence, scope, or operator gate | `blocked` |

`VERIFY_DIRTY -> OUTCOME` is always illegal. Re-running verification without a newer exact
implementation report is always illegal. A report for another guide, a stale order, a missing
previous chain head, or a non-target card fails closed.

## Cumulative closure and selective repair

Fold the verification chain in order. `not checked` is an abstention: it changes neither the latest
measured outcome nor cumulative closure. `verified` remains cumulative closure even if a later report
abstains. A later `partial`, `failed`, or `blocked` observation cannot erase that optimistic Markdown
union; it must carry a target `IV-nn` naming the downgraded card, and that open IV blocks outcome.

After a dirty pass, select exactly:

1. target cards whose latest non-abstaining measurement is `partial`, `failed`, or `blocked`; plus
2. previously measured target cards whose declared file scope actually changed.

Nothing else may enter the implementation attempt. The following verification measures exactly that
attempted set and writes `not checked` for every other card. The full regression suite, complete
quality-gate block, and holistic consistency audit remain global; none may be scoped to the selected
cards.

Canonical closure example:

```text
verify-1: A=verified, B=partial
implement-2: B
verify-2: A=not checked, B=verified
cumulative: A=verified, B=verified
```

This chain may enter outcome only when `verify-2` names `implement-2`, names `verify-1` as its
previous head, records all three global checks as complete, and the current target-IV set is empty.

## Target lineage and open-set ledger

Derive target lineage to a fixed point from exact Markdown links:

1. seed it with the declared target source findings;
2. add every guide card whose exact `Source:` intersects that set; and
3. add an `IV-nn` only when its naming cell names one of those cards.

Everything else stays legacy integrity evidence. For iteration `n`:

```text
left(n) = O(n-1) - O(n)
entered(n) = O(n) - O(n-1)
```

Print the exact identities in all four sets; counts never replace them. A legacy ref already present
in `O(n-1)` remains visible and outside target planning. A newly entered legacy ref fires the scope
gate before carding and ends the run as `blocked` unless the operator explicitly changes scope.

## Outcome queue

Measure ordered root sources first against the same clean verification-chain head. An achieved effect
emits no row and never re-enters. An outcome report that emits `EFF-nn` rows contributes one ordered
effect batch; after all roots are measured, that exact report becomes both `work_source` and
`effect_source` for a new ordinary plan. Re-measure only the emitted batch after its own conformance
chain is clean. A later batch cannot restore an already achieved effect.

## Terminal states

Round bound, two-round stall, subject recurrence, scope, and operator gates are terminal `blocked`
states. They are not successful exhaustion. Once any fires, no later `declare_success` call is legal.
Success requires a clean cumulative chain, an empty target-IV set, all global checks, and a fully
drained outcome queue.
