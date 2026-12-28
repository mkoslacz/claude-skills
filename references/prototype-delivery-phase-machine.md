# Prototype delivery phase machine

For a live delivery, run `round_close.py resume` with the exact guide, verification head and
live ledger. Its `phase`, `repair_selection`, `open_target_ivs`, `outcome_pending`,
`effect_pending`, `spent_rounds`, `round_bound`, `owed`, `contradictions` and
`next_action` come from the committed documents. Use the named launch's admission. Record the
observation with `observe`. Its `commit_command` includes the ledger, retained snapshot and
any paired closing stage row. Keep gate and measurement evidence in the reports. For Goal's two
exits read `references/goal-loop.md`. A pre-verification stop uses the five-line handover in
`references/review-cycle-scheduling.md`.

The snapshot and attestation examples below describe the format of retained deliveries.

## Exact inputs

The current snapshot carries:

- exact `entry_projection`, ordered `root_sources`, exact `work_source`, and optional
  `effect_source` (`none` before a queued EFF branch becomes current); a merge projection is never
  a root or effect source;
- the current guide, latest implementation report, and verification-chain head;
- the immutable closure guide, exact repair cards, invocation-interface cards, outcome pending list,
  effect queue, current effect source, target-open refs, and the stored full-cycle severity floor;
- exact target source findings and guide cards;
- implementation evidence with a caller-resolved Git order and the attempted-card set;
- verification evidence naming that exact implementation report and previous chain head;
- one outcome for every guide card, using `not checked` for abstention;
- target `IV-nn` refs and the exact target cards they name;
- results of the full regression suite, complete quality-gate block, and holistic audit; and
- exact open sets used to print `O(n)`, `left(n)`, `entered(n)`, and the target subset.

An exact path is a repository-relative `.md` path without discovery syntax or a grouped fragment.
The caller establishes evidence order from Git; a timestamp or filename sort is not authority.

## Mandatory phase printout

A retained snapshot lists exact paths, refs, and ordered sets. `none` and the empty set are
explicit values. For a live run use the fields from `resume` and the committed reports and
ledger instead of rendering this snapshot.

```text
entry_projection: {exact presentation path | none}
root_sources: [{ordered exact original source-report paths}]
work_source: {exact report path}
effect_source: {exact latest effect-branch report path | none before EFF}
outcome_pending: [{ordered unmeasured original source-report paths}]
effect_queue: [{ordered exact outcome-report paths with emitted EFF refs}]
current_effect_source: {exact outcome-report path | none}
closure_guide: {exact initial closing guide path}
current_guide: {exact guide path}
pending_implementation_attempt: {none | guide, round, exact cards, verification feedback}
latest_impl_report: {exact implementation-report path | none}
verification_chain_head: {exact verification-report path | none}
repair_cards: [{exact card refs}]
invocation_interface_cards: [{exact card refs}]
target_open_refs: [{exact target OP/IV/EFF refs}]
O(n): {sha256 digest of the canonically ordered globally open refs}, cardinality {n}
left(n): [{all exact globally departed refs}]
entered(n): [{all exact globally entering refs}]
target_subset: [{exact open refs in this cycle's fixed lineage}]
entering_ref_accounting: [{ref, subject, prior_cycle_count, current_cycle_cost}]
severity_floor: {critical | medium | low | none outside `full`}
delivery_round: {n}/{N}
```

`O(n)` is printed as a bounded stand-in — one SHA-256 digest over the canonically ordered
(sorted) open refs, plus its cardinality — while `left(n)` and `entered(n)` stay full
literal enumerations: the reconstruction needs the deltas and the round's own work bounds
them. The stored `O(n-1)` minus the printed `left(n)` plus the printed `entered(n)` re-derives
`O(n)` exactly. `round_close.py resume` checks each ledger row's printed digest against its
retained snapshot. Cardinality alone never satisfies the check, because two distinct same-size sets
carry different digests.

`O(n)`, `left(n)`, and `entered(n)` are always global. The target subset and repair selection may
be narrow; global sets, regression, quality gates and consistency audit may not. Account for
every entering ref separately, even two sharing a subject. Legacy refs remain visible in the
global sets but never become target cards without an operator-confirmed scope change, which ends the
current run as blocked. A later snapshot may add a freshly evidenced target but must retain every
still-open target from the preceding projection and every IV emitted by the current dirty verification
unless an admitted `## Finding decisions` row committed no later than the first ledger row,
verification or guide omitting it closed it (the IV stays closed, verifies no card, refunds no
round). The target subset therefore keeps every active OP/IV/EFF in the cycle.

## Delivery-round boundary

`delivery_round` counts one executable `/start-impl` attempt ending in its fresh independent
`/impl-verify`, never a guide execution wave, workstream, phase, outcome, or `O(n)` observation. Before
agents run, the launch checks the current state, exact selection and bound. The admitted attempt
starts its round. Its linked implementation report records the same attempt. The initial guide
prepares round 1; all waves stay inside it. Every dirty exact repair starts the next round, unless an
open target IV requires its separate replan first. A clean verify may then run outcome, which does not
increment the counter. A target-IV or EFF guide resets its guide/cards/chain but spends a round only
when its first implementation attempt is admitted. Thus the plan-selected `N`th verification and
legitimate outcome remain allowed; the bound fires before implementation attempt `N + 1`, before
agents or an implementation report exist. `N` defaults to 5 only when the cycle plan does not select
another positive bound.

## Carried ledger cost

A divergent or incomplete ledger carries its cost only, never a verdict, predecessor or head.
Before a guide has any report, `round_close.py replay` bootstraps the spent rounds, and a metadata
successor keeps them with `round_close.py ledger-init --cost-predecessor <old ledger>@<full sha>`
(`references/package-intake.md`). Once current-guide reports exist, `round_close.py resume`
reconstructs the rounds and dirty cards, and `repair-preflight` says whether a repair may run. The
tools read the committed ledger path, commit, digest and spent rounds, then check the next
attempt against the existing bound.

A fresh verifier that is blocked before protected admission has no semantic verification to accept.
Its immutable `pre-admission-blocked-v1` report is nevertheless the feedback head for the
same-guide repair: `round_close.py resume` reads it from the guide's committed chain, and
`repair-preflight` says whether `/start-impl {guide} {repair-IDs} {exact-verify-report}` may run.
It imports no outcomes and no global checks, so earlier accepted verdicts stay. The repaired writer
must then be the terminal producer of the HEAD used for the next fresh verifier admission; no
report commit may land between that writer's terminal record and the protected verifier admission.

## Conformance phases

Retained reports use `implement`, `verify dirty`, `verify`, `verify clean`, `outcome`,
`effect plan`, `blocked`, and `success`. Some full-pipeline ledgers also record fresh
`CR-nn` targets from a closing code re-audit with their original report and severity.

### Adjudicated measurement repair on the current guide

A current independent `Probe defect` IV may authorize a reader correction while its card is dirty;
it does not need to wait for the IV replan or for a previously verified correction card.
`references/measurement-corrections.md` owns the immutable supplement and artifact reader.
Pass it to the ordinary repair launch (`references/measurement-corrections.md`). The launch check
requires the exact current head, the IV's admitted card, the unchanged target source and a selected cumulatively dirty card.
The fixed preserved-acceptance field forbids weakening the source, `at_target` or other conjuncts.
This is the same-guide next attempt, with the same guide/roots, closed cards and round counter.
The supplement gives the existing card owner only the IV's exact reader-file ownership.

The new implementation report names `Measurement repair supplement`; the subsequent protected
verification must independently check every admitted correction and supply the exact IV set in
`VerificationEvidence.measurement_corrections_checked`, backed by its
`## Repair measurement verification` table. A verified card's unmet check blocks. Reader permission
never closes a finding: a corrected OP-54 work census with `recalc=exit4` is still off target, and
all product acceptance and the ordinary target-IV carry rule continue to apply. Existing inherited
corrections retain their already-verified route. Neither route edits an immutable guide or report.

## Blocked ledger

For a live stop, quote the reason and route from `resume`. Before verification, commit the
five-line ledger in `references/review-cycle-scheduling.md` and bind it in the operator act.
The following shape describes earlier saved handovers.

The retained handover includes the phase snapshot, stop reason, triggering evidence, unresolved
target refs and queues, failed global checks, exact evidence paths, and the next action or operator
question. The terminal state is `BLOCKED`.

## Frozen v1 terminal attestation

This section describes retained evidence. Read a committed attestation with `durable_projection.py`
and the exact artifact path and commit. For a live run only `resume` supplies the Goal verdict.

A SUCCESS ledger contains the complete phase snapshot, exact report inventory, routing/admission
receipt, BC and global-check rows, target proof, and four-dimension cost evidence. A BLOCKED
ledger contains the blocked handover and the same retained evidence. The frozen v1 payload binds
the protected final owner and admission HEAD/Goal, SHA-256 digests of the ledger and phase reports,
BC inventory and results, global checks, and the target and open-target sets.

In v1, `target_refs` is the immutable cycle-wide union of every admitted OP/IV/EFF/CR identity,
including the original roots. `target_open_refs` is the exact terminal open snapshot within the union.
The terminal ledger and compact `target_refs_and_counts` derive total/open/closed counts from
those two values.
