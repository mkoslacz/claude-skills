# Prototype delivery phase machine

Read this reference when a Review Cycle delivery run needs selective repair, repeated verification,
more than one source report, or outcome work. `references/review-cycle-phase-contract.py` is the
executable oracle for the rules below. Markdown artifacts and Git remain authoritative: callers
derive inputs from exact committed paths, run the model in memory, and discard it. Never serialize
the object, append state to this file, or introduce a registry, receipt, cache, or sidecar.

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

After the guide, every implementation and verification pass, each outcome measurement, and every
terminal transition, print this complete snapshot into the reply. Values are exact paths, refs, or
ordered sets; `none` and the empty set are explicit values, never omitted fields.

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
them. The oracle's stored `O(n-1)` minus the
printed `left(n)` plus the printed `entered(n)` re-derives `O(n)` exactly, and the printed digest
must equal the digest of that reconstruction; a mismatch is an `EvidenceViolation`. Cardinality
alone never satisfies the check, because two distinct same-size sets carry different
digests. The machine still carries the full open set forward as the next `O(n-1)`. Only the
printed field is bounded, and no cache, registry, sidecar, or second state store holds the digest.

`O(n)`, `left(n)`, and `entered(n)` are always global. The target subset and repair selection may
be narrow; global sets, regression, quality gates and consistency audit may not. Account for
every entering ref separately, even two sharing a subject. Legacy refs remain visible in the
global sets but never become target cards without an operator-confirmed scope change, which ends the
current run as blocked. A later snapshot may add a freshly evidenced target but must retain every
still-open target from the preceding projection and every IV emitted by the current dirty verification
unless an admitted `## Finding decisions` row committed no later than the first ledger row,
verification or guide omitting it closed it (the IV stays closed, verifies no card, refunds no
round); it may not erase an active
OP/IV/EFF by shrinking `target_subset`. Every supplied snapshot is an exact
`IterationSnapshot`; each public ledger
boundary validates and copies its integer and frozen-set fields before any repeated read, gate, counter,
or pointer mutation. Attribute-compatible or stateful objects therefore cannot change `O(n)` after its
delta was checked. The canonical copy is checked against the oracle's stored preceding `O(n-1)`: caller-
supplied `left(n)` and `entered(n)` must equal the two set differences below. The only pre-declared scope
exception is `full`'s exact fresh code re-audit: its `CR-nn` rows enter through `accept_full_reaudit`,
never through ordinary repair or `record_iteration`.

The machine constructor likewise accepts only an exact `PhasePointers` value and rebuilds it before
storing open-set, severity, or round-bound evidence; every later pointer transition preserves that
captured plan value, so a caller cannot alter those fields after admission.

## Delivery-round boundary

`delivery_round` counts one executable `/start-impl` attempt ending in its fresh independent
`/impl-verify`, never a guide execution wave, workstream, phase, outcome, or `O(n)` observation. Before
agents run, `begin_implementation_attempt` checks the legal phase, exact selection, and bound; only an
accepted admission records the pending attempt and starts its round. `accept_implementation` then
accepts evidence only for that pending attempt and never increments the counter. The initial guide
prepares round 1; all waves stay inside it. Every dirty exact repair starts the next round, unless an
open target IV requires its separate replan first. A clean verify may then run outcome, which does not
increment the counter. A target-IV or EFF guide resets its guide/cards/chain but spends a round only
when its first implementation attempt is admitted. Thus the plan-selected `N`th verification and
legitimate outcome remain allowed; the bound fires before implementation attempt `N + 1`, before
agents or an implementation report exist. `N` defaults to 5 only when the cycle plan does not select
another positive bound.

## Plan dry run

A plan declaring more than one admission declares its intended sequence: replay the proposed
sequence against the phase machine before its first artifact is written, and report a refused
sequence as a plan defect. `dry_run_planned_sequence(*, machine, steps)` in
`references/review-cycle-phase-contract.py` is the replay, and it is how you simulate the phase
machine in memory. It opens nothing, so a prospective report path that names no file on disk
replays exactly as a committed one does.

The only legal starting state is a machine built by the ordinary `DeliveryPhaseMachine` constructor
from the exact `PhasePointers` the real run will use. The replay takes no chain-head, spent-round,
outcome, or open-IV parameter, so it adds no state-entry point: whatever those pointers refuse, a
dry run refuses identically. It takes ownership of the machine it is handed and mutates it exactly
as a real run would, so the caller passes a throwaway built for the replay. Cloning the plan instead
is not available: a declared step's evidence normalises its mappings to `MappingProxyType`, which
`copy.deepcopy` refuses with `TypeError`.

An admissible sequence returns `None`. The first inadmissible step returns one refusal carrying its
zero-based step index, the declared step kind, and either the contract-violation class name with
`str(error)` verbatim, or — for the round-bound stop, which is a legal terminal transition rather
than an exception — the `StopReason` with the handover's own `triggering_evidence`. Replay stops
there and applies no later step, and no `ContractViolation` reaches the caller.

The declared sequence is plan intent. Nothing downstream reads it, no checker derives from it, it is
never an admission authority, and it is not a second lifecycle state store:
`begin_implementation_attempt` remains the sole admission, and only an accepted admission starts a
delivery round. An admissible replay proves the sequence is admissible, not that the planned work is
right and not that the guide will be obeyed.

## Divergent continuation rehydration

Divergent ledger: cost-only, never serial replay. Derive Markdown/Git facts,
caller-derived `ContinuationResumeScope` (package tuple/roots/bound/cards/findings), and fresh `O(0)`;
call `DeliveryPhaseMachine.rehydrate_continuation` with clean pointers + `ContinuationRehydrationEvidence`.
Scope/evidence match; continuous records derive count. A committed ledger carrying a nonzero
spent count and no serial chain rehydrates through
`DeliveryPhaseMachine.rehydrate_committed_ledger_cost` with `CommittedLedgerCostEvidence`
(ledger path, commit, digest, spent rounds): cost only, never a verdict, predecessor or head, and
the next attempt is checked against the existing bound.

Bootstrap: `delivery_round: 0/N`, roots pending, targets in `O(0)`, no admission/head/outcomes/IVs/effect/checks.
History unavailable. Cycle A `6/12` admits 19 cards as attempt 7/12. Ordinary constructor/manual
`delivery_round = 6`, copied head, and direct `/start-impl` are refused; serial paths replay.

A predecessor consisting of exactly one completed attempt is valid divergent evidence when the
bootstrap is clean and the resume guide is new: there is no internal predecessor edge to replay,
so the factory imports only its cost and derives `delivery_round = 1`. Multi-record serial graphs
remain invalid for this route and must use ordinary committed-chain replay.

A fresh verifier that is blocked before protected admission has no semantic verification to accept.
Its immutable `pre-admission-blocked-v1` report is nevertheless the exact feedback head for the
same-guide repair: `recover_pre_admission_block` moves the current `verify` attempt to `verify dirty`
without importing outcomes or global checks, so `/start-impl {guide} {repair-IDs} {exact-verify-report}`
can be admitted. The route serves a **repair round** exactly as it serves a guide's first
verification: an earlier accepted verification head does not close it, and that head's own outcomes
survive the recovery, because only the attempted cards are marked `blocked` and the cumulative fold
is left alone. What it still refuses: a report that **is** the accepted verification-chain head,
since a recovery may never re-classify a verification that was accepted; a report naming another
guide, a stale implementation report or order, or a different attempted-card set; and a repeat of a
report this route already carried, refused as a stale artifact path and therefore spending no second
delivery round. The repaired writer must then be the terminal producer of the HEAD used for the next
fresh verifier admission; no report commit may land between that writer's terminal record and the
protected verifier admission.

## Conformance phases

| Current phase | Required evidence | Legal next phase |
|---|---|---|
| `implement` | pre-start admission for the exact target cards starts one round; its matching implementation report accepts the pending attempt | `verify` |
| `verify dirty` | cumulatively dirty cards: admit the exact same-guide repair, retaining every open target IV; only after no target card is cumulatively dirty, admit its IV guide from the current head | `verify` or `implement` |
| `verify` | a fresh report bound to that implementation report and the chain head | `verify clean` or `verify dirty` |
| `verify clean` | every target card cumulatively verified, no target IV open, global checks complete | `outcome` |
| `outcome` | every ordered root measurement and then every emitted effect batch | `success` or `effect plan` |
| `effect plan` | a guide rooted only in the first queued branch head; admission resets the branch chain, then its `/start-impl` starts the next round | `implement` |
| drained `outcome` in `full` | fresh `/redo-code-review`; exact report ledger, and a new guide when target CRs remain | `success` or `implement` through `accept_full_reaudit` |
| any nonterminal phase | bound, stall, recurrence, scope, or operator gate | `blocked` |

`VERIFY_DIRTY -> OUTCOME` is always illegal: `OUTCOME` is the closing phase. The additive scoped
admission below leaves that phase unchanged and therefore does not take this transition. Re-running verification without a newer exact
implementation report is always illegal. A report for another guide, a stale order, a missing
previous chain head, or a non-target card fails closed.

### Full-pipeline closing re-audit

Construct the initial oracle with `requires_closing_reaudit=True`. When outcomes drain, leave it in
`outcome`; `declare_success` must fail until the fresh closing re-audit is accepted. Run
`/redo-code-review` in a no-history agent and record every exact `CR-nn` from its report in the next
global ledger observation. The report must be the next immutable `code-review-report-vN` after the
opening/previous accepted audit. The initial full oracle stores one exact `SeverityFloor` from the
cycle package. For every fresh `CR-nn`, pass one exact typed `FreshCRSeverity` row with its
normalised `critical`, `medium`, or `low` classification. The rows must cover the report's CR refs
exactly once; the oracle, never the caller, derives the target subset as all rows at or above that
stored floor. The supplied snapshot must name that derived set exactly.

- With no target CR, call `accept_full_reaudit` without a guide. It records the exact closing report
  and transitions to `success`; that branch still requires an explicit classified row for every
  below-floor CR, which remains visible as global legacy.
- With target CRs, first run `/impl-guide {exact fresh code-review report} {floor}{PROFILE}`.
  For this invocation, `{PROFILE}` is the empty suffix when Start profile is `default` and exactly
  ` --runtime-profile promoted` when Start profile is `promoted`; resolve it before the planner
  runs. The placeholder never reaches the planner, whose input stays runtime- and vendor-neutral.
  Its Handoff source set must be exactly that fresh report. Pass its exact cards and complete
  card-source mapping to `accept_full_reaudit`. Also pass one `PriorOpenRefAccounting` subject row for
  every CR in the oracle's stored preceding `O(n-1)`, including unrelated prior CRs. The oracle joins
  those typed rows to the fresh entering-ref accounting and derives every required same-subject pair;
  `PriorOpenRecurrenceLink` must cover that derived pair set exactly. Subject identity is NFC-normalized
  with all Unicode whitespace collapsed, so presentation-only spacing cannot evade a pair. Every public
  boundary requires exact typed row values and rebuilds their canonical copies; attribute-compatible
  objects are rejected before pointers or ledger state can mutate. Each pair must occur together in at
  least one card-source row, every card must retain a fresh target, and no other legacy ref may enter.
  Omitted, extra, duplicate, non-open, subject-mismatched, or legacy-only recurrence evidence fails
  before the observation is consumed. A validated same-subject pair is itself a recurrence terminator:
  its snapshot is committed and the run blocks rather than starting another guide/implementation
  attempt. Otherwise, the oracle validates all non-terminal guide evidence atomically before consuming
  the ledger observation, then replaces the root/current/closure guide and returns to `implement` while
  preserving the cycle-wide `delivery_round`, ledger iteration, stall streak, and recurrence accounting.
  After that delivery's outcomes drain, another fresh re-audit checkpoint is required.

Only exact CR refs belonging to that one fresh report receive this declared scope exception. A
simultaneous outside ref still stops at the scope gate; a missing report row, partially planned target
set, missing/duplicate/malformed severity evidence, reused old guide, skipped immutable report version,
or nested delivery-round accounting fails closed.
Legal recurrence and stall observations are committed before their immutable blocked handovers are
frozen; rejected non-terminal evidence leaves the report, snapshot, counters, and pointers reusable
for one corrected atomic retry.

When a verification emits a target `IV-nn`, record its exact entering-ref accounting in `O(n)`.
Cumulatively dirty cards take precedence: admit their exact same-guide repair and carry every open
target IV through the new verification (`references/review-lifecycle.md`, Card verification). Only
after no target card is cumulatively dirty, admit the required IV guide rooted in the current
verification head; an older IV is projected there by its original exact ref in Carried target IVs,
never re-emitted. `TargetIVReplanEvidence.carried_target_ivs` binds that projection. Admission
replaces the guide, target cards and local verification chain, but spends no round until
`begin_implementation_attempt` admits that guide's `/start-impl`. Open IVs then block further
same-guide implementation; the ordering never drops their required replan. Explicit holistic IVs follow the same path:
empty card binding, exact original ref, still open even when all cards verify (see
`review-lifecycle.md`). Each `IV-nn` row carries one typed `VerificationIVSeverity` with its
normalised `critical`, `medium`, or `low` classification; the oracle, never the caller, derives the
target IVs as all rows at or above the stored `SeverityFloor`, plus every IV naming a card the same
verification downgrades. A below-floor IV remains visible as global legacy: it owes no replan or
carry and keeps its classification when carried, until an observation names it in the target subset,
which promotes it to target work from that observation on.

One finite direct-origin route lets that first target-IV guide retain the OP needed for direct
Markdown closure without adding a second guide root. Its frozen evidence names exactly the current
dirty head and its sole current IV, the one still-targeted card named by that IV, and the one open
`docs/audits/` OP that is the card's sole source. The current head remains the singleton direct
`source_reports` value; every admitted repair card cites exactly `{current IV, origin OP}`. Both
refs must already be in global `O(n)`, and the OP must remain in the active target findings and
target-open subset. Only then does admission reset `target_findings`, `target_open_refs`, and the
target subset to exactly those two refs. Missing, multiple, stale, foreign, cross-guide, or expanded
relations fail before reset or implementation admission. This is a separate typed finite form, not
a general ancestry collection; the direct-only, carried, and re-carried routes are unchanged.

### Adjudicated measurement repair on the current guide

A current independent `Probe defect` IV may authorize a reader correction while its card is dirty;
it does not need to wait for the IV replan or for a previously verified correction card.
`references/measurement-corrections.md` owns the immutable supplement and artifact reader.
Pass its `RepairMeasurementCorrection` rows into the ordinary
`begin_implementation_attempt(measurement_corrections=...)`. The oracle requires the exact current
head, the IV's admitted card, the unchanged target source and a selected cumulatively dirty card.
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

## Cumulative closure and selective repair

Fold the verification chain in order. `not checked` is an abstention: it changes neither the latest
measured outcome nor cumulative closure. `verified` remains cumulative closure even if a later report
abstains. A later `partial`, `failed`, or `blocked` observation cannot erase that optimistic Markdown
union; it must carry a target `IV-nn` naming the downgraded card, and that open IV blocks closing outcome.

After a dirty pass, select exactly:

1. target cards whose latest non-abstaining measurement is `partial`, `failed`, or `blocked`; plus
2. previously measured target cards whose declared file scope actually changed.

Nothing else may enter the implementation attempt. The following verification measures that
attempted set plus its declared re-measured set (`VerificationEvidence.remeasured_cards`: previously
verified target cards whose declared file scope changed since their verified measurement), records
each measured outcome truthfully, and writes `not checked` for every other card. A measured downgrade
of a verified card keeps its cumulative `verified` and carries its target `IV-nn`. The full
regression suite, complete quality-gate block, and holistic consistency audit remain global; none
may be scoped to the selected cards.

Canonical closure example:

```text
verify-1: A=verified, B=partial
implement-2: B
verify-2: A=not checked, B=verified
cumulative: A=verified, B=verified
```

This chain may enter closing outcome only when `verify-2` names `implement-2`, names `verify-1` as its
previous head, records all three global checks as complete, and the current target-IV set is empty.
`implement-1 → verify-1` is round 1 and `implement-2 → verify-2` is round 2: a dirty repair never
shares the earlier attempt's delivery-round budget.

## Target lineage and open-set ledger

Derive target lineage to a fixed point from exact Markdown links:

1. seed it with the declared target source findings;
2. add every guide card whose exact `Source:` intersects that set; and
3. add an `IV-nn` only when its naming cell names one of those cards.

Everything else stays legacy integrity evidence. For open-set ledger observation `n` (not a delivery
round):

```text
left(n) = O(n-1) - O(n)
entered(n) = O(n) - O(n-1)
```

Print the exact identities in all four sets; counts never replace them. A legacy ref already present
in `O(n-1)` remains visible and outside target planning. A newly entered legacy ref fires the scope
gate before carding and ends the run as `blocked` unless the operator explicitly changes scope.

The public `round_close.py observe` writer validates the proposed target subset before changing
the ledger or retaining a snapshot. It uses the same executable target-retention rule as resume:
every still-open member of the admitted target lineage remains present, including held target IVs
until their typed closure evidence releases them. Omitting `--target-subset` is valid only when
that required set is empty. Neither all globally open findings nor the current guide alone is a
replacement for the cycle's admitted lineage.

Observe and resume share one counted `finding_guard.py open` reader. A successful
`open findings: 0 / N` with `N > 0` and a consistent empty table is a confirmed zero; a command
failure, malformed summary/table, inconsistent row count or absent source findings refuses.
Deleting the only source report is not a closure. Actual independently verified closure may move
the recorded set from sixteen refs to zero and continue through the ordinary outcome admission.

### Observation metadata correction

An already committed observation with a completely omitted target subset can be repaired by
`round_close.py correct-observation --root <repo> --ledger <absolute-ledger-path> --guide
<current-guide> --verification <exact-current-head> --iter <original-iteration> --reason
<explanation>`. This is a narrow correction of unchanged observation metadata: the original and
preceding snapshots must have the same open set, no departure or entry, the same guide and a
nonempty preceding target subset. The command derives that subset from the original committed
state and validates the projected history through ordinary resume before writing.

The command appends one typed `Observation metadata correction` evidence block to the existing
Markdown ledger. It binds the original commit, ledger bytes, exact row and snapshots by SHA-256,
records the reason and derived subset, and leaves every original row and snapshot byte intact.
Resume validates raw digests/deltas before applying the correction in memory. Physical iteration
identities remain the anchors for historical decisions; only the in-memory observation sequence
can change. The correction creates no finding disposition, implementation, verification, measured
progress, cost reset or successor Goal package. One ledger admits one such correction, never a
chain of corrections.

An adjacent historical row incorrectly appended solely to supply the omitted metadata may be
identified with `--redundant-iter <next-original-iteration> --confirm-no-execution`. The latter is
an explicit operator declaration that there was no separate implementation attempt, measurement
or state change; obtain that decision on the retained evidence before invoking it. Also supply
`--native <absolute-original-Codex-record> --message <user-message-id>`. The whole original user
message, after whitespace normalization, must equal:

```text
Authorize observation metadata correction: {ledger-relative-path}; original {full-original-commit}; redundant {full-duplicate-commit}. I confirm no separate implementation attempt, measurement, or state change occurred between these observations.
```

An assistant message, an unrelated approval or a denial merely mentioning those identities cannot
authorize suppression. The writer reads the native source and embeds only this bound user message
and minimal session provenance in the ledger; committed replay validates that immutable proof
without requiring the host-local native file. This is original runtime-source provenance, not a
cryptographic signature. The declaration alone is insufficient: the tool also requires original
committed observation provenance, a direct
parent-child commit pair, exactly the ledger and redundant snapshot as the changed paths, identical
cost/phase/guide/progress/gate cells, an otherwise unchanged ledger and an identical snapshot except
for its observation number. It binds these proofs and the original provenance into the correction.
Equal finding sets alone never permit suppression. Git cannot establish the absence of undocumented
transient actions; uncertainty about a separate execution leaves the redundant row uncorrected.

Without proven redundancy the original observation still counts toward STALL. Real failed attempts,
new measurements, altered scope or closures without independent verification or typed decision
evidence refuse. Round bounds, held IVs, recurrence, scope gates and independent-verdict admission
remain those of ordinary replay. A projected real STALL remains BLOCKED; later history after it
refuses. Commit the reviewed correction through the ordinary ledger gate before public resume.
Never edit, delete or renumber the retained observation rows or snapshots.

## Projection and package-admission binding

A merge is a presentation projection only. It preserves active native `OP-nn`, `IV-nn`, and
`EFF-nn` refs (and every established review type), is never copied into `root_sources` or
`effect_source`, and may be the initial `entry_projection`/`work_source` only. The guide records
the ordered original report paths and exact target refs; this executable oracle receives those
Markdown-derived facts and no projection state.

Package admission likewise contributes its ordinary emitted `OP-nn` report, not the package. A
combined guide can retain that OP report beside other original reports, but no package stable ID,
projection row, or admission helper becomes an outcome source. No caller recreates an executor or
queue: `DeliveryPhaseMachine` remains the only conditional dispatch model.

## Scoped outcome admission

After verification, `begin_scoped_outcome` binds one exact source, the current accepted verification
report, the complete current guide card-source map, selected finding refs, a fresh outcome-report
path and the measured commit. Every covering card must be `verified` in that report, or `not checked`
there with `UnchangedScopeEvidence`: chain outcome `verified` and no declared scope file changed
since it was measured `verified`. The refusal names any blocking card and its recorded outcome.
No verification, an empty subset, a foreign ref, stale report,
or missing covering card refuses before admission changes state.

The returned admission supplies the exact `/outcome-review {source} {current verification}
--scoped {exact refs}` invocation and scope metadata. It freezes the evidence a fresh reviewer
reads in a pinned separate checkout. It neither advances a delivery round nor consumes an original
root. It may coexist with same-guide dirty repair in either admission order; repair may advance its
head without invalidating completion of the already admitted measurement. Runtime isolation and
host gate serialization still apply. New scoped admissions always bind the then-current report.

`finish_scoped_outcome` reconciles the exact measured and achieved refs against the admission and
opens no effect branch. The closing outcome freshly measures every non-achieved scoped finding.
Completion leaves the active repair, guide, phase and closing root queue intact. Scoped
reports identify their mode, verification, commit, exact findings/cards and declared scope evidence;
these committed Markdown facts reconstruct the ephemeral admissions/results on resume.

Closing waits for pending scoped runs to join. For each original root, its closing selection
partitions eligible findings into fresh readings and carried achievements, retaining explicit
exclusions for every other source finding. A scoped `achieved` finding is
re-measured if and only if a file in any covering card's declared scope changed since the measured
commit named by that scoped report. Derive the same `changed_declared_scope` card facts used by
selective repair, separately for each named commit, and pass them to the oracle; no second predicate
or store is added. Missing provenance/change facts refuses reuse. Closing records exact reused
report/ref/commit evidence, reconciles the whole root, and freshly measures every other eligible
finding. Open, rejected, and out-of-target findings keep their named exclusions.

Pass these facts as `begin_next_outcome(head, scope_changes=(ScopedScopeChange(...), ...))`.
Each row names its scoped outcome report, `measurement_commit`, closing verification report and
`changed_declared_scope`. Supply exactly the latest achieved baselines for that source.
`current_closing_scope` exposes `fresh_refs`, `reused` provenance and their complete `finding_refs`
union. With scoped history, `finish_outcome(..., measured_refs=...)` must name exactly `fresh_refs`;
an all-reused root supplies the empty set and still produces its closing report.

## Outcome queue

For a combined-source delivery, the closing outcome covers every ordered original root separately
in a fresh session, only after cumulative conformance is clean. Every closing admission supplies the exact closing
verification-chain head; missing, stale, or different evidence is rejected, and all original roots
use the same head. Scoped results never satisfy this root-queue obligation by themselves. The entry projection and package are not measured. An achieved effect emits no
row and never enters a queue. An outcome report that emits `EFF-nn` rows contributes one ordered
effect branch.

After every original root has been accounted for by a closing report, process effect branches one at a time. The dequeued
outcome report becomes both `work_source` and `effect_source`; its plan, implementation, and selective
verification target only its own emitted EFF refs. Its next outcome measures only that latest effect
source after the branch has its own clean conformance chain. A newly emitted EFF report replaces only
that branch in its original queue position and is processed before the next sibling; it cannot
replace a root or sibling branch. An achieved measurement removes that branch without emitting
anything. No later batch can restore an already achieved effect. Every emitted EFF supplies its own
subject, prior-cycle count, and current-cycle cost before it enters the snapshot.

The public read-only reconstruction is `round_close.py resume` with ordered repeated
`--outcome <committed-report>` arguments and `--outcome-accounting <json>` for emitted EFF.
`references/continuous-mode.md` owns its input shape and historical-snapshot validation.
Later EFF enters through `finish_outcome` after the authentic historical observations;
neither a caller-supplied empty open set nor a new synthetic observation replaces that boundary.
Committed EFF guide chains replay those outcomes before `accept_effect_guide`, then replay the
branch's ordinary implementation, verification and fresh outcome in order. Public resume and the
protected terminal owner share that reconstruction, including the original emission cost and
authenticated observation corrections; neither can replace the branch with a success bootstrap.

`finish_not_read_recovery` accepts validated `NotReadRecoveryEvidence` for the exact first
unavailable batch from `EFFECT_PLAN`, after all original roots complete. It removes only achieved
refs and preserves identity, cost, observations and stop counters. Read
`references/outcome-measurement-recovery.md` for admission and proof; an empty queue ends the cycle at
its achieved closing outcomes, and an independent terminal assessment runs only on operator request.

EFF-plan admission receives one immutable guide/source/card map: every target card belongs to the
proposed guide, maps only to the first queued outcome report's EFF rows, and the target-card union
covers that exact batch. Invocation-interface cards remain a separately verified signature gate; they
do not expand the EFF plan's target lineage. The proposed IV/EFF guide is a new canonical path, never
the current or an earlier guide; evidence, card maps, checks, snapshots, and target-card sets are
rebuilt at each public phase boundary before state changes.
An effect branch may enter its own outcome when its target refs are closed even while later sibling
branches remain queued; only terminal success requires the whole target-open set to be empty.

## Invocation-interface gate

Carry the exact `invocation_interface_cards` in every phase printout. The gate is open in the
current chain: every named card is independently `verified` and the phase-contract test is green, so
the three-argument repair and two-argument verification forms —
`/start-impl {guide} {repair IDs} {exact verify report}` and
`/impl-verify {guide} {exact impl report}` — are the active invocations. The bootstrap preludes they
replaced printed a path the caller already held; the path is now an argument a validator reads.
Documentation or passing tests without independent card verification never open a gate.

## Blocked ledger

The cycle-wide plan-selected bound `N` (default 5) is executable **implementation →
fresh-verification attempts**, not guides, guide execution waves, workstreams, phases, outcomes, or
`O(n)` observations. Initial implementation → verify is round 1; every dirty repair → fresh verify is
another round. A target-IV or EFF guide itself does not consume one; its first implementation attempt
does. The `N`th verify and its legitimate cumulative-clean outcome are allowed; only `/start-impl`
attempt `N + 1` stops on the bound. Two consecutive open-set ledger observations with globally empty
`left(n)`, subject recurrence,
a scope or operator gate, a material unresolved decision, or any incomplete regression, quality-gate,
or consistency-audit result immediately ends the current run as `blocked`. Once a stop fires, do not
implement, verify, measure outcome, or declare success.

The executable oracle returns one frozen `BlockedHandover`; write it as one new immutable,
minute-stamped ledger artifact. It contains the complete mandatory phase
printout above, stop reason and triggering evidence, unresolved target refs and queues, every failed
global gate, exact latest evidence paths, and one concrete next action or operator question. A binary
Goal evaluator may stop after seeing this handover; that evaluator result does not convert `blocked`
into success.

## Terminal states

Round bound, two-observation global stall, subject recurrence, scope, material-decision, operator, and
global-check gates are terminal `blocked` states with the immutable handover above. They are not
successful exhaustion. Once any fires, no later `declare_success` call is legal. Success requires a
clean cumulative chain, an empty target OP/IV/EFF set, all global checks, every original root outcome,
no pending scoped measurement,
and a fully drained effect queue whose latest measurement on every branch emits no further EFF.
Unrelated legacy refs may remain in global `O(n)`; they are reported, not adopted and not a success
condition. `round_close.py resume` reconciles only the cycle's own refs, lists any other open ref as
`open_outside_cycle`, and reports `cycle_complete` at a clean chain plus drained, achieved outcomes.

## Frozen v1 terminal attestation

The cycle ends at `cycle_complete`; this attestation is optional and runs only when the operator
requests one. The full terminal artifact remains authoritative. After the oracle first reaches
`success` or `blocked`, the protected phase owner writes exactly one new immutable terminal ledger. A SUCCESS
ledger contains the complete phase snapshot, exact report inventory, routing/admission receipt, all
BC and global-gate rows, target proof, and four-dimension cost evidence. A BLOCKED ledger is the
complete `BlockedHandover` plus the same retained evidence. Stage-role check and commit that ledger,
then digest-read it and every report before constructing `TerminalAttestationEvidence`. No terminal
compact output or marker for that terminator, and no evaluator verdict, may precede those steps;
earlier committed nonterminal projections remain legal.

`DeliveryPhaseMachine.mint_terminal_attestation` is the only mint. Its frozen v1 payload binds the
protected final owner and admission HEAD/Goal, ledger and exact phase-report SHA-256 inventory,
canonical BC inventory/results, canonical global gates, and exact target/open-target proof. It
rejects a nonterminal phase, missing/extra report, red SUCCESS row, open SUCCESS target, stale Goal
or admission HEAD, weak owner, and a BLOCKED proof differing from the frozen handover. Repeating the
call with identical evidence deterministically returns the same marker; it authorizes neither a
second ledger nor another lifecycle artifact. The machine stores no attestation registry or cache.

In v1, `target_refs` is the immutable cycle-wide union of every admitted OP/IV/EFF/CR identity,
including the original roots; an IV/EFF/full replan may change the active guide but never replaces
that lineage. `target_open_refs` is the exact terminal open snapshot within the union. The terminal
ledger and compact `target_refs_and_counts` derive total/open/closed counts from those two values, so
a branch-local replan cannot make an original root disappear from closure evidence.

Only after that mint may the reply carry the eight-field compact projection and exact marker. The
direct phase driver retains the sealed in-memory `TerminalAttestation` just long enough to call
`terminal_goal_handoff(expected, observed_marker, required_state)`, which first calls
`match_terminal_attestation`; it then discards the object. Only a successful call emits the reserved
`review-cycle-terminal-goal-handoff/v1:<state>:<digest>` line into the transcript. Agents never
author that line, and a raw or well-shaped fabricated marker cannot satisfy Goal. The cheap evaluator
exact-matches only this driver-emitted line and interprets no report/projection. BLOCKED can end the
binary loop only as BLOCKED and never matches required SUCCESS. This is process-local handoff, not a
registry, cache, sidecar, or lifecycle artifact.

### Public terminal-owner driver

`python3 <resolved-toolkit>/tools/round_close.py terminal --context <launch-context.json>`
runs a fresh independent owner in the orchestrator's actual runtime family: Claude Code uses its
native CLI; Codex uses its app-server transport. Both receive native completion before publication.
Declare the actual host and executor; Claude→Codex and Codex→Claude remain refused by the existing
protected capability rule. Obtain writer collections through the existing runtime procedures, plus
the current catalogue for Codex. Keep launch inputs outside the frozen target checkout:

```json
{
  "task_class": "verification",
  "orchestrator_runtime": "codex",
  "execution_runtime": "codex",
  "catalogue": "/absolute/current-model-list.json",
  "record": "/absolute/new-terminal-native.json",
  "calls": "/absolute/new-terminal-calls.json",
  "terminal_owner": {
    "schema": "review-cycle-terminal-owner-v1",
    "root": "/absolute/target",
    "guide": "docs/impl-guides/current-guide.md",
    "verification": "docs/impl-guides/current-guide-verify-report-YYYYMMDD-HHMM.md",
    "ledger": "docs/impl-guides/current-cycle-ledger-YYYYMMDD-HHMM.md",
    "expected_base": "<full current HEAD>",
    "orchestrator_owner": "<actual current runtime session id>",
    "collected": ["/absolute/current-writer-collection.json"],
    "outcomes": [],
    "output": "docs/impl-guides/current-cycle-ledger-YYYYMMDD-HHMM.md",
    "message_file": "/absolute/terminal-commit-message.txt"
  }
}
```

`outcomes` names the ordered committed closing reports. With emitted EFF, include
`outcome_accounting` using the same object as public resume. Reconstruction preserves original
roots before effect work and never turns a `not read` measurement into an achievement.

For a consumed one-measurement permission, `operator_gate` may name existing evidence:

```json
{
  "schema": "consumed-measurement-authorization-v1",
  "authorization": {"path": "docs/cycle-state/evidence/authorization.json", "sha256": "<digest>"},
  "measurement": {"path": "docs/cycle-state/evidence/measurement.json", "sha256": "<digest>"},
  "outcome_report": "docs/audits/outcome-review-source-YYYYMMDD-HHMM.md",
  "native": "/absolute/original-codex-record.jsonl"
}
```

The driver checks committed bytes, original native question/reply, exact command, actual child
start, protected measurement owner/base, outcome linkage and unchanged attempt accounting.
It binds permission, consumption and subsequent native user messages into the protected task and
published evidence. Cumulative outcome accounting and its field provenance remain bound to the
instruction, envelope and terminal artifact after later roots finish; the owner must adjudicate
those exact subject/cycle/cost inputs against their sources. The fresh owner must independently
assess whether this is a single-use
permission, whether it was consumed, and whether later messages extended it. Context text alone
cannot establish an operator gate; changed evidence at collection refuses. An open EFF and this
proved gate can support `BLOCKED` with the real cost, never a fabricated stall or bound.

For an operator decision that transfers the cycle's remaining work elsewhere, `operator_gate` takes
the exact `committed-operator-decision-v1` shape: `schema` plus `decision.path`, `decision.entry`,
and `decision.sha256`. The decision path is a committed cycle-state decision register
(`docs/cycle-state/…-decisions-….md`, or the same path under `docs/plumbrule/`), the entry is one
`D-nn`, and its SHA-256 must match the register. The same exact row must already be committed at
`expected_base` and unchanged at the terminal owner's HEAD. The row identity column is `#`; the
other row columns the gate reads are `The exact question`, `Status`, `Transfer cards`,
`Target-open refs`, and `Destination`. `Status` must begin with `answered`; `Transfer cards` and
`Target-open refs` are comma-separated code spans of canonical refs that must exactly match the
replayed dirty cards and open target refs. `Destination` must be one code-spanned
repository-relative `.md` path under `docs/audits/`, `docs/impl-guides/` or `docs/cycle-state/`
(or the same roots under `docs/plumbrule/`) and outside this cycle's own artifacts. The register's
package fields `Goal doc`, `First guide`, and `Parent cycle` must match the terminal package. A
valid row attests a committed material decision and ends the run as blocked; it does not authorize
the terminal owner to carry out the transfer.

This finite adapter supports those two kinds of operator gate, a consumed one-measurement
authorization and a committed operator decision; other kinds of operator decisions require their own
supported evidence route. Existing replayed stops remain valid. `SUCCESS` still requires achieved
effects and an empty root/effect queue.

For Claude Code set `orchestrator_runtime` to `claude` or `claude-code`, set `execution_runtime` to
one of those aliases, and omit `catalogue`. `orchestrator_owner` is the real hosting Claude session
ID; the driver generates a different fresh child session UUID. The public command is unchanged:

```bash
python3 <resolved-toolkit>/tools/round_close.py terminal --context <claude-context.json> --timeout 60
python3 <resolved-toolkit>/tools/round_close.py terminal --context <same-file.json> --collect
```

`--timeout` is runtime-specific; its default is 3600 seconds. For Claude it bounds the caller's
wait: the detached CLI session continues after that wait expires, and collection reads the same
session. For Codex it bounds the owned app-server execution, including its admission/tool broker.
Expiry closes that transport and can interrupt the native turn; it is not a detached polling
interval. Do not copy the Claude 60-second wait example into a Codex launch expecting background
continuation. Codex collection can still recover a completion recorded before the transport closed.
An interrupted turn needs the distinct, bounded recovery below; leaving an app-server alive without
its admission/tool broker is not a supported continuation.

Claude's model family and effort come from the existing advisory table's first high arm (`default`)
or promoted standard arm. `tools/claude_models.py` resolves only the release, to the newest-in-family
one, from a fresh `~/.claude/cache/model-catalog` cache, else the probe file the launch context
names under `claude_probes`; with neither, it refuses `CLAUDE_MODEL_EVIDENCE_REQUIRED`. The CLI pins
both and keeps `--restricted --safe-mode`, `dontAsk`, no
permission prompts, MCP, inherited settings, skills or delegated agents. `Read,Glob,Grep` can read
the checkout and canonical toolkit references. Three bound bootstrap checks recheck protocol/source
SHA256, HEAD and cleanliness separately.
Bash runs in a required OS sandbox with bounded original/runtime reads, no network or unsandboxed
fallback. Only a fresh private runtime scratch directory and runtime I/O devices are writable;
the CLI needs its cwd receipt there. Source trees, Git administration, the toolkit and home stay
write-protected. Those checks and bound `context_packet.py read-source` are preapproved;
collection checks each bound `--source` and optional `--selector` under the
ID-or-quoted-heading grammar and rejects any other Bash command; native defaults are OS-bound. Native tool results must prove all three checks,
including every original's hash; merely returning verdict JSON cannot skip bootstrap.
Authentication remains the installed CLI's own; no credential or permission configuration is
changed. The native session transcript must expose the accepted model, effort, timestamp and UUID.
Collection verifies its sole actual user task against the exact bound payload, every assistant's
session/model/effort, native completion and returned JSON; it rejects continued or delegated verdicts.
A textual owner refusal is returned with its real reason, without a ledger, attestation or handoff.
Pass the same process-only `CLAUDE_CONFIG_DIR` to controller, children and collection when using
an explicit authentication profile; do not change Keychain or global settings. Missing runtime/authentication,
unavailable native evidence or an unsupported CLI flag is an environment refusal, not a product
verdict; account-free protocol tests do not establish a successful live Claude execution.

The input ledger and new output ledger are different exact paths; output uses the existing parent
cycle (or standalone First guide) stem and a fresh minute stamp. The driver reconstructs the current
verification chain, derives an exhausted dirty/open-target stop as BOUND, and never admits another
attempt. A stop the replay itself returns (a stall) stays BLOCKED under its own reason, even with the
budget spent; it consumes no closing outcome, and an observation, round or replan after it refuses. For a cumulative clean chain, `outcomes` must give the exact committed closing outcome
reports in root order; their protected admissions and complete `achieved` measurements are checked
before ordinary outcome transitions and `declare_success`. Missing or unsupported closing evidence
refuses; it cannot be replaced by an asserted SUCCESS. The public reconstruction follows same-guide
chains and committed direct-only target-IV replans (a guide whose Source is exactly one verification report of an
earlier guide in the same package): it replays the predecessor chain, admits the replan through
`accept_target_iv_guide` from the committed guide, keeps spent rounds, and binds every guide of the
chain in the owner's source inventory. Typed direct-origin, carried and re-carried replans, EFF and
full-audit replans are not reconstructed and refuse.

The driver creates the protected prompt/binding in the launch-input directory, resolves the protected
pair from its runtime's advisory resolution and frozen profile, with read-only tools and approvals disabled. The owner
may read and return an assessment; it cannot edit the product, mint markers, change approvals, or
consume budget. Its exact native completion supplies BC/gate rows and evidence. Caller
JSON, an old writer receipt, an orchestrator-owned run, missing results and a contradictory state
cannot substitute for that return. Terminal-role readiness is admitted only for the exact reconstructed
source inventory and driver-authored terminal instruction; it is no implementation-verifier bypass.

The orchestrator mechanically publishes that returned assessment with the phase snapshot, digest
inventory, native admission and costs, runs the existing staged-role gate, and commits exactly the
new ledger. Only after reading back the committed bytes does it mint the terminal evidence and
emit the driver-owned Goal handoff. A BOUND result has `product_success: false` and a `blocked`
handoff. It changes no finding or card verdict. `terminal --context <same file> --collect` receives a
completed native launch without spending another launch, or deterministically rechecks the same
committed ledger. After a transport timeout, collection recovers only the exact completed Codex
thread from its retained log/rollout or the same Claude CLI session from its retained stdout/native
transcript. It never launches another owner. Another launch with the original context refuses.
After a staged-gate refusal, retry only the unchanged pending ledger from that return. Source drift
or altered evidence refuses publication. No replacement verdict is fabricated.

For a Codex transport diagnosis, use the retained original context:

```bash
python3 <resolved-toolkit>/tools/round_close.py terminal --context <original-context.json> --status
```

This read-only status distinguishes a completed turn, an explicitly aborted/interrupted turn,
pending execution supported by retained runtime evidence, and unknown/lost transport. An absent
terminal event alone is not proof that the owner is still running. Status does not publish a ledger,
attestation or handoff and does not grant recovery. Collection of a proven aborted turn reports that
terminal transport state instead of recommending indefinite collection. Missing, malformed or
contradictory evidence does not authorize a new owner.

Exactly one exception permits a fresh protected Codex owner after a proven native abort with no
completed verdict or terminal ledger. Prepare a separate, unused launch-context JSON with the same
terminal subject (`root`, `guide`, `verification`, input `ledger` and `outcomes`), actual current
orchestrator identity, current clean `expected_base`, fresh external record/calls paths and writer
collections that reach that exact HEAD. Its output must be a new valid terminal-ledger path. Do not
copy an old `protected_dispatch`, admission, launch record or generated payload into the new context.
Retain the original context and all its evidence unchanged, then invoke:

```bash
python3 <resolved-toolkit>/tools/round_close.py terminal \
  --context <new-context.json> --recover-aborted <original-context.json> --timeout 3600
```

The driver verifies the original ownership/admission chain, its one native aborted turn and absence
of a completed result or conflicting output. It requires the same reconstructed terminal subject,
exact source inventory and unchanged bound source bytes. A later documentation-only HEAD is not an
automatic exemption: the committed subject must remain identical and fresh writer integration
evidence must account for the additional bytes. Dirty trees, changed implementation or budget/card
state, running/unknown/completed owners, substituted evidence, duplicate recovery and conflicting
outputs refuse before a replacement launch.

The driver exclusively records the recovery transition in the original protected evidence directory
before launching. That one recovery remains consumed if the replacement fails; recovery-of-recovery
is refused. The replacement uses a fresh protected admission and native identity, never conversation
continuation or the old owner's admission. Retained failed-run evidence and its measured cost remain
bound in the replacement's protected envelope and terminal ledger. Its runtime receipt counts both
launches and the one retry; prompt/context bytes and wall time cover the new owner, with the prior
native token snapshot and interval exposed separately as a breakdown, not complete billing. This is transport recovery, not
another product delivery round: spent rounds, finding/card verdicts and the derived terminal reason
are unchanged. In particular an exhausted 2/2 BOUND subject remains exhausted and cannot admit attempt
3, mark a blocked card verified or become SUCCESS through recovery. Ordinary collection of the new
context remains the path after its successful native completion; if its staged gate refuses, retry
that same returned ledger. All other replacement-owner launches remain prohibited.
