# Operator guide — quality-lossless Review Cycle economics

**Toolkit version:** 10.0.0
**Status:** accepted operator guide; independently reviewed and promoted on 2026-08-21 to
`docs/audits/operator-findings-20260821-1949-review-cycle-economics.md`; this document remains the
readable record, not lifecycle authority
**Generated:** 2026-08-21 12:53:23 +0200
**Repository:** `/Users/botmateusz/workspaces/claude/claude-skills-mutation-evidence-1011`
**Branch:** `wip/20260821-1011-mutation-evidence-cycle`
**Analyzed HEAD:** `b17e4341118cf529a2435a28f695dfae802ca14d`
**Delivery mode:** plan only
**Independent plan review:** performed 2026-08-21 against base `b17e434` and `main` at `eb20a11`;
non-material corrections applied in place, three operator decisions pending under
`## Proposed (not asked for)`
**Related draft:**
`docs/audits/operator-findings-20260821-1222-review-quality-floor-and-delivery-envelope.md`

This guide broadens the existing routing, gate-economy, mutation-evidence, and concurrency package
into one quality-constrained economics plan. It does not edit or supersede any committed finding,
guide, report, or Goal package. The current requirements are accepted operator intent; independent
review may challenge them, but any material addition must return for operator acceptance before
`operator-brief` promotes one ordinary operator-findings source.

## Operator summary

The problem is not that Review Cycle uses strong reasoning for decisions. The waste is that the
same expensive context and strong runtime are also used to inventory files, wait for installs,
collect gate output, execute mutation commands, repeat already measured baselines, and restate full
artifacts in chat. The plan moves those bounded mechanical actions to economy workers or ordinary
tools while keeping every meaning-bearing decision at `standard/promoted` or stronger.

What becomes cheaper: exact inventory, lossless evidence extraction, deterministic command
execution, log normalization, installs/builds/full-suite waiting, mutation application and result
collection, and bounded candidate diffs. What does not become cheaper: cross-cutting planning,
semantic review, security judgment, lifecycle closure, independent implementation verification,
outcome achievement, synthesis/integration, and interpretation of gate meaning. A Review Cycle
started on a stronger parent remains at least that strong for all protected work.

`references/runtime-execution.md` is the single shared policy source because every skill launches
the same task classes and must resolve tier/profile/capability consistently in whichever runtime is
active. Cards stay runtime- and vendor-neutral. `review-cycle/SKILL.md` only sequences phases,
propagates the strongest-parent floor, requests the declared task class, and records receipts; it
does not own another effort/model table. This is how the scope broadens beyond `start-impl` without
multiplying effort resolution.

Unknown, unstaged, foreign, or ambiguous artifact roles never qualify for a cheaper gate. The
planner first selects a known safe full/superset route and stops when no safe route exists. This is
the agreed fail-closed behavior.

Mutation sampling stays unchanged: preserve raw assertion count `A`, the named
`ceil(sqrt(A))` sample, serial apply/run/restore, and a fresh independent verifier sample. The
optimization packs assertions only when one measured product mutation and its red set genuinely
discriminate every member, reuses a baseline/build cache only inside a verified-safe spec, and
falls back to singleton probes at the first ambiguity. It does not rebuild from absolute zero for
every mutation inside one spec; a new managed spec currently resets the worktree and ignored build
outputs.

The accepted economics rule replaces the earlier undefined three-cycle threshold. It does not
decide whether this plan may be implemented. It decides whether an implemented optimization may
become the default route: a dynamic extra action must repay its own overhead in that same run, and
a repository-wide mechanism must first pass one controlled same-commit, same-defect shadow
comparison. Quality parity is mandatory; at least one predeclared cost dimension must improve
beyond its predeclared noise rule, with no material unapproved regression in another dimension.
No token, time, and currency values are collapsed into one score.

This document stops at the plan. The next step is an independent architectural review. Only after
the operator accepts any resulting additions may `operator-brief` promote one source report and a
future Review Cycle build the direct multi-root first guide.

## Asked for

1. Optimize the current skills, especially Review Cycle and every phase it orchestrates, across
   four budgets that must not be conflated:
   - input and output tokens;
   - model spend, including cached-input pricing and retries when the runtime exposes them;
   - tool and wall-clock time, including installs, builds, full suites, and mutation probes; and
   - coordination overhead, including duplicated context, dispatches, retries, and serial phase
     boundaries.
2. Preserve quality. Cheap workers may inventory, extract exact evidence, execute deterministic
   commands, normalize logs, or prepare bounded candidate diffs. They may not be the sole authority
   for semantic correctness, security, lifecycle closure, independent verification, outcome
   achievement, synthesis, or final gate meaning.
3. Keep semantic review at `standard/promoted` or stronger. With the current dated Codex adapter
   this resolves to Terra rather than Luna; those concrete names remain adapter evidence, not card
   policy. A Review Cycle already started on any stronger live rung must not be downshifted. Savings
   must come from smaller lossless context, fewer duplicate mechanical actions, and cheaper evidence
   runners, not from weakening the final reviewer.
4. Reuse the existing `high | standard | economy`, `default | promoted`, capability, authority, and
   runtime-resolution mechanism. Do not introduce a task-by-model-by-effort matrix or a second
   model resolver.
5. Explain and optimize mutation evidence without reducing raw assertion coverage, selected sample
   identities, attribution, independent verification, or restoration guarantees.
6. Produce one future executable package in the sense already established by the related draft:
   one explicitly authorized outer run may drive multiple immutable phase lineages in order, but it
   must not fabricate one Goal identity for work that already belongs to the frozen Cycle A tuple.
7. Do not implement, stage, commit, push, merge, tag, create worktrees, start `/start-impl`, activate
   Goal, run a full quality block, or modify the original worktree.
8. Include all six optimization mechanisms detailed below. The operator accepted A–F on
   2026-08-21.
9. Treat an unknown artifact role conservatively: first select a known safe full/superset gate;
   stop only when no safe route can be determined. Never infer a cheaper gate from an unknown,
   unstaged, foreign, or ambiguous path.
10. After the full durable artifact has been saved, make its compact chat projection the default.
    The compact projection never replaces or truncates the artifact itself.
11. Replace the undefined three-cycle payback shorthand with the accepted same-run plus controlled
    shadow rule: an added dynamic action repays its own overhead within that run; a repository-wide
    mechanism becomes default only after a same-commit, same-defect comparison preserves quality,
    improves a predeclared cost dimension beyond a predeclared noise rule, and causes no material
    unapproved regression in another dimension.
12. Re-source the staged-index artifact-role gate: Cycle A closed `verified` on `main` and
    `session-waste.md#OP-03` is measured `achieved`, so the gate design enters as target refs of
    the one source report promoted from this guide, the Stage A / Stage B split collapses into one
    direct multi-root package, and the "within the exact frozen Cycle A attempt" clause is
    dropped. Accepted on 2026-08-21 after independent plan review.
13. Before a D2 shadow, a written materiality tolerance is predeclared for every reported cost
    dimension, not only the primary one, and recorded in the B0 baseline receipt. Accepted on
    2026-08-21.
14. One D2 shadow per mechanism revision; a repeat requires a changed mechanism or an explicit
    operator decision recorded in the receipt. Accepted on 2026-08-21.

## Current measured baseline

The figures below are measurements of the current WIP, not token estimates. Bytes and tokens are
not interchangeable, and tokens and money are not interchangeable. Actual input/output/cache-token
and monetary fields must come from the runtime or read `unavailable`; consumers must not guess them.

| Invocation | Current mandatory-path bytes | Quality boundary |
|---|---:|---|
| `review-cycle` | 106,410 B | orchestrates phases; should not resolve models locally |
| `impl-guide` | 107,335 B | planning authority; source and project context still required |
| `start-impl` | 105,570 B | implementation plus copied worker protocol |
| `impl-verify` | 108,313 B | fresh semantic authority; strongest delivery invocation measured |
| `outcome-review` | 54,861 B per source root | one fresh run per root remains the semantic boundary |
| `extended-code-review` | 74,513 B | full semantic audit |
| `redo-code-review` | 69,077 B | fresh full audit plus prior-audit comparison |
| `latest-changes-review` | 59,577 B | scoped audit but currently loads the full area checklist |

One ordinary bootstrap (`review-cycle` plus `impl-guide`) therefore names about 213.7 kB of
mandatory instruction material before source artifacts. One implementation-to-verification attempt
names about 213.9 kB before guide, source, report, code, and logs. These are upper-bound bytes, not a
claim about what a particular runtime tokenized or billed.

`python3 references/finding_guard.py open --root .` took 19.40 seconds warm on this WIP. A fresh
profiling run on this WIP observed 2,203 `_read_markdown` calls while parsing 662 artifacts;
`_read_markdown` consumed 37.08 seconds of the instrumented 47.97-second analysis. The subject is
already owned by `docs/audits/code-review-report-v14.md#CR-06`, whose committed figures are 1,926
calls across 1,541 distinct contents and 14.3 seconds of a 17.1-second analyze run — the figures in
this paragraph are this WIP's re-measurement, not CR-06's own. The finding must be included by
exact ref rather than emitted again.

The current cost formula in `review-cycle/SKILL.md` counts sessions and implementation agents. It
does not expose input/output/cache tokens, actual model spend, critical-path wall clock, command
actions, retry/escalation cost, or the cost saved by evidence reuse. Consequently it cannot decide
whether an extra cheap scout is a saving or merely another full context copy.

## Non-negotiable quality invariant

Optimization is constrained, not scored, by quality:

- The protected semantic authority starts at `standard/promoted` and never below the strongest
  relevant parent or judged rung.
- Independent `impl-verify`, `outcome-review`, and closing re-review stay fresh, no-history,
  independently identified, pinned to one exact clean integrated commit, and free of active writers.
- A cheap worker produces evidence or an advisory candidate only. It never prints the authoritative
  `clean`, `verified`, `achieved`, security-safe, lifecycle-closed, or final-gate verdict.
- Wall-clock and tool cost never select a reasoning tier. Installs, builds, full suites, baselines,
  mutation commands, and waiting are execution cost an economy runner may carry; only a protected
  authority interprets what their results mean.
- Every optimized route must kill the same seeded intended defects as the control route. One missed
  intended defect invalidates a clean result, records the miss, and escalates to a fresh stronger
  reviewer.
- Full regression meaning, raw mutation evidence, exact refs, source intent, and observable outcome
  readings are retained. Compression may remove duplication, never information required to decide.
- Unknown structure, an unresolved cross-reference, missing token/cost telemetry, stale evidence,
  live/time-sensitive input, changed subject bytes, or an unavailable protected capability fails to
  the existing stronger/full route. It never selects a cheaper guess.

### Shared routing policy for every task class

This table is the required policy shape, stated as a planning consumption of the committed routing
source; it does not replace the canonical policy that implementation must put in
`references/runtime-execution.md`. Cards declare only tier, start profile, authority, and
capability. The active adapter in `references/runtime-execution.md` resolves those neutral fields to
available model/effort coordinates and records the result, escalation, or fallback.

| Task class | Neutral starting route | Required capability and authority | Escalation / fallback |
|---|---|---|---|
| planning | `high`, or at least `standard/promoted` for a bounded non-architectural plan | full relevant source intent, dependency design, falsifiable DoD; planner owns the plan | unresolved architecture, security, lifecycle, or cross-cutting conflict goes to `high`; unavailable capability uses the strongest available route and is recorded |
| implementation | existing card tier/profile; strongest parent is sticky | exact files/DoD, revert-checkable tests, isolated workspace when writers overlap | one calibrated rung on genuine task difficulty; plan defects return to planning; no silent downshift |
| mechanical evidence gathering | `economy` when bounded and deterministic | command execution, exact logs/digests, inventory, extraction; explicitly no semantic verdict | incomplete, stale, ambiguous, live, or contradicted evidence reruns or escalates to the protected owner |
| semantic review | at least `standard/promoted`; `high` for cross-cutting or security-sensitive scope | source-aware judgment, defect-sensitive probes, contradiction resolution, clean/security meaning | missed seeded defect or inert probe invalidates clean, records the miss, and launches a fresh stronger reviewer |
| independent implementation verification | at least `max(standard/promoted, final judged implementation rung)` | fresh context, exact clean integrated commit, no active writers, independent probes | unavailable freshness/isolation stops; an unavailable rung abstains and the phase ends `BLOCKED` — verification never runs below the judged rung and never at economy |
| outcome measurement | at least `max(standard/promoted, strongest work whose effect is judged)` | fresh context, original effect source, current observable, live/manual access when required | missing or stale observable is `not measured`, not achieved; unavailable capability stops or records a non-achievement |
| synthesis / integration | at least `standard/promoted`, and no weaker than the strongest protected input | whole evidence coverage, conflict resolution, final lifecycle/gate meaning | contradiction, uncovered file/card/effect, or child miss escalates to fresh `high` review |
| gates | `economy` may execute deterministic commands and collect complete evidence | exact commit/index/environment, complete stdout/stderr/status, role-aware gate plan | protected integrator/verifier interprets meaning; unknown role selects safe full/superset or stops |

The table does not create eight model matrices. Every consumer cites the task class and shared
policy; only `references/runtime-execution.md` resolves what the current runtime can actually
launch. A missing protected capability can never be replaced with a cheaper nominally available
model merely to keep the cycle moving.

Every generated worker prompt, regardless of tier or workspace mode, retains this recovery
contract verbatim:

```text
a CLEAN tree whose HEAD is an ANCESTOR of the expected base runs git merge --ff-only <base> and PROCEEDS; only a divergent or dirty tree stops.
```

## Existing source ownership to reuse

The future package must not duplicate these subjects:

| Existing source | Exact subject retained |
|---|---|
| `docs/audits/operator-findings-20260820-1600-cross-cutting-routing-policy.md#OP-01`–`#OP-07` | all task classes, authority separation, fresh strength, fallback, recovery, one policy home, and non-inert routing probes |
| `docs/audits/operator-findings-20260821-1222-review-quality-floor-and-delivery-envelope.md#OP-01` | `standard/promoted` protected semantic floor and stronger-parent preservation |
| `docs/audits/operator-findings-20260821-1013-mutation-evidence-granularity.md#OP-01`–`#OP-03` | evidence groups, raw `A` and `ceil(sqrt(A))`, command/baseline plan, and compile-safe pilots |
| `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-01`–`#OP-17` | exact Cycle A attempt, gate reuse, prompt knowledge placement, host facts, Node carry-forward, and workstream receipts |
| `docs/audits/operator-findings-20260819-1713-launch-and-concurrency.md#OP-01`–`#OP-04` | inter-invocation scheduling, machine contention, worktree isolation, and mandatory recovery |
| `docs/audits/operator-findings-20260819-1044-gate-economy-and-node-pin.md#OP-02` | profile the expensive finding-guard tests before optimizing them |
| `docs/audits/code-review-report-v14.md#CR-06` | memoize `_read_markdown` for one process run with corpus equivalence and call-count evidence |

Cycle A remains the exact 19-card attempt 7/12. This draft does not authorize a singleton
`IMPL-02` start or a partial merge. After Cycle A receives a fresh legal verification, the later
direct multi-root package may select exact refs from the sources above plus one accepted source
promoted from this brief, with `entry_projection: none` and a narrow target subset — only refs the
lossless graph still reports open at that package's own base; a ref closed in the meantime cannot
re-enter cards without the normal operator scope gate. Global open-set, regression, and gate checks
remain whole. Root availability is a precondition that run must re-verify: at this draft's base the
1013 mutation source is committed only on `wip/20260821-1011-mutation-evidence-cycle`, the 1222
report and this guide are not committed anywhere, and `main` has moved ahead with its own committed
lifecycle work — the branches must be reconciled onto one base whose tree contains every cited root
before any package resolves these refs.

The Stage B bootstrap is a Review Cycle-generated direct multi-root first guide. The standalone
`/impl-guide` grammar does not accept an arbitrary partial list of refs across source reports, and a
partial `merge-reviews` projection would be contract-invalid even if a structural guard happened to
stay green. Do not use either as a shortcut.

### Reviewer verification note — repository state after this draft's base (2026-08-21)

Facts measured on `main` at `eb20a11` during independent plan review. The plan text above is
retained as written at base `b17e434`; the consequences are operator decisions listed under
`## Proposed (not asked for)`.

- Cycle A attempt 7/12 is complete and closed on `main`: the implementation report
  (`docs/impl-guides/session-learnings-impl-guide-20260819-1620-impl-report-20260821-1200.md`,
  13:06) and a fresh verification
  (`docs/impl-guides/session-learnings-impl-guide-20260819-1620-verify-report-20260821-1404.md`,
  14:30) record all 19 cards `verified`, no target IV emitted, and Handoff `State: verified`.
  Waves A0–A2 below therefore describe work that is already done.
- `IMPL-02` was verified with the committed lexical Markdown-reader union — the verifier's probes
  pin the exact `grep -l tracked_markdown_records tests/*.py` derivation this plan replaces — so
  the role-aware gate was not implemented inside the attempt, and `session-waste.md#OP-03` is
  closed and measured `achieved`
  (`docs/audits/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441.md`).
  The staged-index artifact-role gate consequently no longer has an open source finding to ride.
- An EFF repair round this plan predates is active on `main`:
  `docs/impl-guides/outcome-review-operator-findings-20260819-1230-session-waste-20260821-1441-impl-guide-20260821-1530.md`
  owns `references/review-lifecycle.md`, `impl-guide/SKILL.md`, `impl-verify/SKILL.md`,
  `start-impl/SKILL.md`, `tests/test_report_content_contract.py`, and
  `tests/test_runtime_execution_contract.py`, with its implementation sitting uncommitted in
  `main`'s worktree. It is a real serial-ownership predecessor for the collision files named below.
- On `main`, `finding_guard open` reports 104/708: every `session-waste.md` OP ref is closed, the
  20260820-1600 routing `OP-01`–`OP-07` remain open (`unplanned`), and the 1013 mutation
  `OP-01`–`OP-03` exist only on the WIP branch that carries their report.

### Documentation and guide economics already owned by Cycle A

The role-aware staged-index gate planned for the existing `session-waste.md#OP-03` remains part of
this package and is the direct optimization for adding documentation and guides:

- a source OP report runs the lossless guard, the source-specific structure/content reader,
  verification that every `Read how` has a recorded emission value and provenance, and the
  explicit-path commit gate;
- an implementation or verification report runs the lossless guard, its exact staged content
  reader, and the explicit-path commit gate;
- a guide, Goal doc, cycle plan, decision, merge, or outcome artifact runs the lossless guard plus
  its role-specific structural/content reader;
- executable code, tool, test, shell, fixture, or skill behavior changes run the relevant targeted
  tests and lint/type/format gates derived from owned paths, plus the final integration block when
  behavior changed; and
- mixed roles take the de-duplicated union, while unknown, unstaged, foreign, or ambiguous roles
  fail closed: first select a known safe full/superset route, stop when no safe route exists, and
  name every unresolved path and reason.

The gate planner emits closed code-owned identifiers and never executes a command found in
Markdown. This removes irrelevant test work without weakening the lossless graph check or allowing
documentation to choose its own gate.

## Accepted additions to the asked-for package

The operator accepted all six additions and the replacement economics rule on 2026-08-21. No
three-cycle or other fixed package-payback horizon remains.

### Proposal A — four-budget cycle receipts and break-even admission

**Operator decision:** accepted on 2026-08-21.

Extend the existing runtime receipt and Review Cycle cost section rather than creating a cost
service or state store. Record for every launched action, and for protected work the orchestrating
session executes inline — planning, synthesis/integration, gate interpretation, outcome
measurement, and chat-only clean review, the coverage committed routing `OP-05` already requires:

- task class, authority, neutral tier/profile/capability, actual model and effort, and escalation;
- uncached input tokens, cached input tokens, output tokens, and runtime-reported monetary cost;
- start/end, active command time, wait time, critical-path contribution, and exit status;
- prompt/context bytes from the existing measurement tools;
- mechanical action counts: installs, builds, suites, baselines, mutations, retries, and report
  readers; and
- `unavailable` for any runtime field that cannot be read, never a guessed price or tokenizer.

Runtime-priced fields — tokens and monetary cost — are recorded when the runtime exposes them and
`unavailable` otherwise. Locally countable fields — action counts, prompt/context bytes, timing,
and exit status — are always recorded; a locally countable field is never `unavailable`, and an
added retry is never legitimately unrecorded.

Keep the result as a vector. Do not convert wall clock into currency or treat fewer tokens on a
costlier model as automatically worse. A route is admissible only after the quality invariant; then
prefer a Pareto improvement. A trade where one cost rises and another falls is printed for the
operator rather than collapsed into a fabricated score.

Use observed total cost, including retries. A promoted reviewer with a smaller exact packet can be
cheaper than an economy reviewer that rereads the corpus, misses the control, and retries. Unit
model price alone is never the route selector.

### Proposal B — stateless lossless context packets and stable worker protocol

**Operator decision:** accepted on 2026-08-21 with the fail-full fallback in Asked for item 9.

Create a stateless extractor that reads existing committed artifacts and writes only to stdout. It
does not persist a cache, manifest, registry, receipt, or lifecycle state. A packet contains exact
source bytes, not an LLM summary:

- exact repository-relative path, commit, whole-file digest, section anchors, and extracted-byte
  digest;
- every requested card/finding row, its exact expected-effect row, every directly cited evidence
  row, Handoff identity, and required package tuple;
- a coverage list proving every requested identity appears exactly once; and
- unresolved links, ambiguous or cross-file structure, a legacy format, a changed digest, or
  otherwise unsupported structure as a refusal that selects the full-file read.

The consumer recomputes the whole-file and extracted-byte digests against its own pinned checkout
before use; any mismatch discards the packet and selects the full-file read.

Move the stable implementation-worker protocol now copied into every launch prompt into one
canonical on-demand reference. A worker brief carries the exact recovery contract, stable protocol
path/digest, task-specific packet, files owned, base, toolchain facts, and gate bounds. Sequential
fallback reads the same reference. Stable material precedes volatile task data so a runtime that
supports prompt-prefix caching may use it, but correctness and admission may not depend on caching.

Fresh semantic authorities still open the original exact source rows that decide intent, security,
closure, or outcome. Packets remove repeated transport and parsing; they do not turn a cheap
summary into source truth.

### Proposal C — evidence-first execution with promoted semantic authority

**Operator decision:** accepted on 2026-08-21.

Use the existing mechanical-evidence task class for a bounded first pass when the scope is large
enough to repay another dispatch:

- inventory files, symbols, refs, changed paths, tests, commands, and exact raw observations;
- run installs, builds, full suites, deterministic `Read how` commands, coverage, and mutation
  commands;
- retain complete failure blocks and exact logs; and
- produce no semantic or lifecycle verdict.

Then launch the fresh `standard/promoted` or stronger authority on the exact packet plus the
critical originals. It re-reads evidence, runs a defect-sensitive probe, resolves contradictions,
and owns the report.

For full and redo code review, assign every source file to at least one semantic area cluster and
fail on an unassigned or ambiguously sensitive file. Cluster workers read their exact source files
and relevant checklist sections. The promoted synthesis reviewer reopens cross-cluster hotspots and
owns deduplication and clean/security meaning.

For redo review, reverse the current anchoring order: freeze the fresh current-tree audit before any
semantic reviewer reads the previous audit. An economy comparison pass may then map candidate
findings to prior identities; promoted synthesis adjudicates the full committed comparison taxonomy
in `redo-code-review/SKILL.md` — `PERSISTS`, `WORSENED`, `IMPROVED`, `NOT OBSERVED AT THIS REF`,
`REMOVED WITH CODE`, `VERIFIED RESOLVED`, `REGRESSION`, `NEW (in new code)`, `NEW (in old code)`,
and `ADOPTED`. This both reduces strong-model prior-report context and improves independence.

For small scopes, keep one promoted worker. Do not add a scout when its stable protocol plus packet
cost is greater than the context or wall clock it would remove.

### Proposal D — durable full artifacts, compact chat and Goal projections

**Operator decision:** accepted on 2026-08-21; compact chat is the default only after the full
artifact is durably saved.

Write the full immutable guide/report/ledger once. Chat returns a compact operator projection:
artifact path, exact commit, target refs, counts, highest-severity rows, gate state, cost receipt,
and next action. Do not duplicate the complete report body into model output when the durable file
already contains it.

The first verification report retains full per-card narrative. A selective re-measurement retains
one compact row for every guide card but writes detailed narrative only for re-measured cards,
regressions, and new `IV-nn` rows. `not checked` rows keep their cumulative closure through the
existing chain and do not replay old prose.

After the Goal evaluator becomes the mechanical matcher already owned by the routing source, shorten
the repeated condition and transcript surface. The protected phase owner derives the full snapshot
and prints one versioned terminal attestation only after the phase machine, reports, gates, and BCs
support it. The inexpensive evaluator matches that attestation; it cannot mint it or interpret
evidence. Non-terminal replies print a compact exact delta and evidence paths. A terminal run still
writes the complete immutable ledger/handover. This creates no lifecycle state: Markdown/Git and
the phase machine remain authoritative.

### Proposal E — adaptive fan-out and payback rule

**Operator decision:** accepted on 2026-08-21, including the same-run plus controlled-shadow
replacement for the withdrawn three-cycle shorthand.

Before launching an extra per-run action or making an optimization mechanism the default route,
compare — per cost dimension, in that dimension's own unit, never through a common score:

```text
expected saving = duplicate strong-context cost removed
                + redundant command actions removed
                + critical-path wait removed
                - extra dispatch/protocol/context cost
                - expected retry and failed-pilot cost
```

Proceed only when the quality invariant holds and a predeclared dimension has a positive expected
saving from measured inputs without a material unapproved regression elsewhere. Unknown inputs
select the simpler full/strong route. After the first pilot, replace estimates with observed
duration and action counts and stop an uneconomic series.

The earlier draft proposed amortizing the one-time implementation cost of all new optimization
machinery within three "ordinary" Review Cycles. That proposal is not decision-ready: Review Cycles
vary materially in scope, the four cost dimensions deliberately have no fabricated common unit,
and the current receipt does not price operator time. It is withdrawn and replaced with two
falsifiable admissions:

1. **Per-run dynamic action.** An extra scout, packet build, worker dispatch, or pilot is launched
   only when its own protocol/context/retry overhead is expected to be recovered within that run.
   The first pilot records the actual vector and disables the remaining series when recovery is not
   observed.
2. **Repository-wide default route.** The implemented mechanism stays behind the existing full
   fallback until one controlled shadow comparison uses the same commit, sources, selected
   assertions, seeded defects, and acceptance criteria. It becomes default only when quality is
   equal or better, at least one predeclared cost dimension improves beyond its predeclared noise
   rule, and no other dimension materially regresses without explicit operator acceptance.

Before the shadow, declare the primary dimension and noise method, and write that declaration into
the B0 shadow-baseline receipt before the optimized route runs; the economics-cutover probe
compares the claimed dimension and tolerance against that recorded declaration, so a post-hoc
substitution is detectable. Exact counters such as command
actions, input bytes, and runtime-reported tokens require a strict improvement. Wall-clock claims
use repeated control observations or a written tolerance fixed before observing the optimized
result. Missing telemetry stays `unavailable`; it neither passes nor fails another dimension.
Implementation cost is reported separately and is not converted into a fictional number of
"ordinary cycles". This rule governs cutover of an optimization, not permission to create or review
the implementation package.

### Proposal F — include the previously excluded parser memoization

**Operator decision:** accepted on 2026-08-21.

Include `docs/audits/code-review-report-v14.md#CR-06` in the later exact target subset. It was
deliberately excluded from an earlier guide and remains open; this request now makes runtime economy
material. Memoization is process-local, keyed on byte-identical content, and disappears at exit. It
creates no cache store and changes no parsing semantics. The corpus-equivalence test plus a
call-count mutation must prove both halves.

## Phase-by-phase target behavior

| Phase | Cheaper work | Protected work unchanged or stronger | Lossless control |
|---|---|---|---|
| intake / planning | economy inventory and exact evidence extraction | final planner remains promoted/high for cross-cutting architecture | full source rows, conflicts, assumptions, exact refs, and probes retained |
| `impl-guide` | stateless packet construction, file/test inventory | planner owns cards, dependencies, tiers, waves, and DoD | unsupported packet falls back to full reports |
| `start-impl` | bounded mechanical cards, installs, scoped commands, logs, mutation execution | semantic integration at promoted/high; stronger parent preserved | exact ownership, recovery, non-inert probes, one global integrated gate block |
| integration gates | economy runner may execute and wait | promoted/stronger integrator interprets relevance and lifecycle consequence | exact commit/index/environment/log digest; stale or partial evidence reruns |
| `impl-verify` | economy pre-collector may gather deterministic evidence after all writers are terminal | fresh verifier at least as strong as the judged work, never economy | independent semantic walk and probes; same-tree writers forbidden |
| `outcome-review` | deterministic, repository-local identical readings may be collected once per exact batch | one fresh promoted/stronger verdict per original root/effect source | live/manual/network/time-sensitive readings rerun per root; `not read` is not success |
| full / redo review | mechanical inventory, metrics, and prior-identity mapping | fresh promoted/stronger audit and synthesis | every file assigned, prior report hidden until fresh findings freeze |
| Goal / orchestration | mechanical terminal-marker match and compact deltas | phase owner owns terminal attestation and all gates | full terminal ledger, exact paths/digests, no cheap closure |

## Evidence reuse and invalidation

Reuse is allowed only for raw mechanical evidence. It extends the current whole-block contract; it
does not create a new cache.

An evidence item is reusable inside one batch only when all of these match exactly: command argv and
order, canonical cwd/Git-dir, commit and tree, index/staged/untracked state, relevant subject paths
and digests, runtime/tool versions, environment selectors, start/end bounds, complete stdout/stderr,
zero exit, and directly read log digest. The verifier recomputes the key from current facts.

Always invalidate and rerun on a changed subject, changed environment, missing/partial/nonzero log,
wrong checkout, live input, time-sensitive input, audit-policy input, security observation,
manual product observation, or ambiguous attribution. Never reuse semantic conclusions, security
judgment, lifecycle closure, outcome classification, or a non-inert verifier probe.

One economy gate producer may run a deterministic whole block after all writers are terminal. A
promoted verifier may directly read and independently validate that complete block under the
existing whole-block reuse contract, then run its own report-staged reader and defect-sensitive
probes. If any reuse predicate is missing, the verifier reruns the block rather than downgrading.

## Mutation behavior after the planned repair

The repair does not reduce the raw sample. If a card has `A = 121` new or changed assertions, the
verifier still selects `S = ceil(sqrt(121)) = 11` named assertions. The change is from one run per
selected assertion to one run per independently discriminating product mutation group.

Let:

- `S` be the selected assertion count;
- `G` be the number of valid evidence groups after attribution checks;
- `C` be the number of command-and-target groups that need a measured baseline; and
- `F` be failed or discarded pilot actions.

With safely packed groups, expected command actions are approximately `C + G + F`, rather than
`2S` for isolated one-probe specs or `C + S` for already well-packed singleton mutations. Grouping
is legal only when one applied product change and its measured red set discriminate every mapped
assertion. Any overlap, neutral result, uncollected run, compile failure, mismatched predicted red
set, or ambiguous member splits the group or falls back to singleton measurement.

Mutations remain serial inside one mutable checkout: apply one change, run, restore byte-identically,
then continue. Parallel mutation writers are still forbidden. Independent verification still runs
its own sample in a fresh verifier workspace; implementation evidence is not semantic verification.

The current managed route creates one fresh linked worktree per owner/batch. Inside one spec,
successive probes share the checkout and build outputs; the first command may be cold and later
commands may use the build system's incremental cache. Consecutive probes currently inherit a
baseline only when both command and target are equal and the prior restore was verified. Before each
additional `--spec`, `scratch_workspace.py` resets and runs `git clean -ffdx`, so ignored build
artifacts and the child cache are removed. Therefore the plan must:

1. put a command/target group into one spec where attribution permits;
2. order equal command/target probes consecutively;
3. count spec resets and cold baselines before launch;
4. use the first one or two valid groups as compile-safe pilots that count as final evidence when
   they match; and
5. stop and re-plan before the remaining expensive runs on the first mismatch.

It does not perform a clean build from absolute zero for every mutation inside one spec unless the
test command itself cleans or the build system invalidates that much. It does start from a fresh
managed worktree per worker/integrator/verifier batch, and crossing a spec boundary currently drops
the local ignored cache. Source recompilation for each genuinely changed product file is expected
and is not reasoning cost.

Mutation ROI is good when `G` is materially below `S`, several points share one causal product
change, and compile/test time dominates planning. It is poor when groups are mostly singletons,
commands or targets differ, or pilots show unstable attribution. The adaptive stop rule bounds the
bad case at one or two pilots and then uses the existing singleton route. No claimed percentage is
valid before the batch prints `S`, `G`, `C`, action counts, and measured durations.

## Decision-ready implementation surface

Exact line numbers and context budgets must be rebound at the future implementation base. Byte
headroom is a binding constraint on this surface: at the analysis base, `start-impl/SKILL.md`
(32,921 B) and `impl-verify/SKILL.md` (32,934 B) sit 79 B and 66 B under the 33,000-byte per-file
target `tools/skill_payload_budget.py` enforces (hard cap 50,000 B, no waivers; the target's only
current exemption is `design-prototype`), so any net addition to either file must first move detail
to on-demand references or record a reviewed exemption with a live measurement, and every
integration wave runs that gate. File ownership is planned as follows:

| Ownership group | Exact files | Planned change |
|---|---|---|
| Stage A artifact-role gate | `references/finding_guard.py`, `references/review-lifecycle.md`, `tools/lifecycle_gate_dispatch.py` (new), `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `tests/test_runtime_execution_contract.py` | within the exact frozen Cycle A attempt, replace the lexical Markdown-reader union with staged-index role derivation, closed code-owned gate IDs/argv, mixed-role union, exact-path boundary, lossless validation, and named fail-closed refusal; the test module's committed contract pins the exact lexical `grep -l tracked_markdown_records tests/*.py` derivation and must move with the replacement |
| canonical policy and economics | `references/runtime-execution.md`, `review-cycle/SKILL.md` | `references/runtime-execution.md` owns the four-budget receipt/admission schema and stronger-parent preservation; `review-cycle/SKILL.md` only consumes and cites it, without another resolver |
| stateless packet and stable protocol | `tools/context_packet.py` (new), `references/worker-execution-protocol.md` (new), `impl-guide/SKILL.md`, `start-impl/SKILL.md` | exact artifact slicing, full-read fallback, stable prompt prefix, dynamic task tail, exact recovery |
| delivery and independent measurement | `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `outcome-review/SKILL.md`, `references/review-lifecycle.md` | evidence runner versus verdict owner, whole-block reuse/invalidation, compact repair narrative, one-root authority |
| review lenses | `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, `latest-changes-review/SKILL.md`, `learn-project/SKILL.md`, `vault-review/SKILL.md`, `references/review-areas.md` | file-to-cluster coverage, relevant checklist loading (`references/review-areas.md` serves the three code-review lenses; `vault-review` loads its own `references/vault-review-areas-*.md`; `learn-project` consumes no area checklist and takes only the promoted-synthesis floor), fresh-first redo, promoted synthesis, and no economy-owned clean verdict |
| Goal and transcript projection | `references/goal-loop.md`, `review-cycle/SKILL.md`, `references/prototype-delivery-phase-machine.md` | mechanical terminal attestation, compact non-terminal delta, full terminal ledger, no local routing matrix |
| mutation planning and evidence | `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `tools/probe_runner.py`, `references/scratch_workspace.py` | evidence groups, command/spec packing, pilots, actual baseline/mutation/reset/duration counters; preserve serial ownership and restore |
| handover intent precedence | `handover/SKILL.md`, `operator-brief/SKILL.md`, `review-cycle/SKILL.md`, `tests/fixtures/skill-behaviour/routing-briefs.json` | a request for a handover prompt for a future Review Cycle selects handover only; preserve wrap-up-first/urgent exception and forbid admission and spec/source/guide/Goal/parent-cycle/decision-report/gate side effects before the receiving session |
| stateless graph performance | `references/finding_guard.py` | implement existing `code-review-report-v14.md#CR-06` process-local memoization; coordinate with the staged-role gate work already planned for this file |
| top-level integration | `CLAUDE.md`, `AGENTS.md`, `tests/fixtures/skill-behaviour/context-budget.json` | neutral pointers only, remeasure mandatory paths, no vendor table or new exemption without live evidence |

`start-impl/SKILL.md` (four groups), `review-cycle/SKILL.md` (three), `impl-verify/SKILL.md`
(three), and `references/review-lifecycle.md` (two) are shared collision points and cannot have two
concurrent owners. `references/finding_guard.py` also collides between Stage A role routing and
Stage B memoization. The committed EFF repair round named in the reviewer verification note is a
real predecessor already owning four of these collision files plus both contract-test modules; its
round must be terminal before any wave here takes ownership. Stage A freezes and receives fresh
verification first; then the stateless packet/protocol wave freezes before delivery, mutation,
handover/orchestration, and Goal consumers take serial ownership of shared files.

## Dependency-safe waves for the future authorized run

Per accepted item 12, waves A0–A2 are historical: Cycle A closed `verified` on `main` before this
plan could run (see the reviewer verification note), and the artifact-role gate enters as target
refs of the promoted source report. The B-waves apply to the single direct multi-root package.

| Wave | Work | Exit condition |
|---|---|---|
| A0 — continuation admission | derive the live open set; rehydrate the retained Cycle A tuple and exact 19-card attempt 7/12 | any identity/base/scope mismatch stops; a singleton `IMPL-02` run is rejected |
| A1 — current attempt and artifact-role gate | one serial implementation owner plus economy command runner; emit honest outcomes for all 19 cards and implement `IMPL-02` differently without editing its immutable source/card | closed gate dispatcher, role plan, lossless guard, targeted tests, reversible probes, and implementation report agree |
| A2 — Cycle A integration and verification | promoted/high integrator, then fresh verifier at least as strong as the strongest implementation rung on a clean committed SHA | verifier alone selects verified / exact same-guide repair / target-IV successor; no premature Stage B |
| B0 — shadow baseline | no production edits; record current context bytes, runtime token fields if available, command actions, critical path, seeded-defect results, the exact open set, and the predeclared primary cost dimension with its written noise rule | baseline receipt complete before any optimized run; unknown fields explicitly unavailable |
| B1 — canonical routing/economics and packet contracts | policy owner, packet-tool owner, independent test owner on disjoint files | no second resolver/store; packet is exact and fails full; four budgets remain separate |
| B2 — planner/executor/reviewer consumers | disjoint skill groups; serial ownership for shared skills | economy evidence only; promoted semantic floor and recovery present on every launch surface |
| B3 — mutation and graph runtime | mutation contract/counters plus existing CR-06 memoization | selected identities unchanged; grouped action count and call-count improvements measured; restoration green |
| B4 — Goal/output projection | Goal, phase, and report/chat contracts | cheap evaluator cannot mint terminator; full artifacts remain complete; compact projection is sufficient to locate all evidence |
| B5 — serial integration | one promoted/high integrator; economy runner may execute gates | exact role-aware gate plan, targeted tests, complete repository gate block, install, context remeasurement, and probes on one clean commit |
| B6 — independent verification and outcomes | fresh no-history authority at least as strong as judged work; no active writer | seeded-defect parity, cumulative conformance clean, effect measurement per ordered root, and observed economics receipt |

## Test plan

Extend existing modules and add only the focused modules required by genuinely new code seams.
Proposed classes are
acceptance names, not authorization to implement:

- `tests/test_finding_guard.py::StagedArtifactRoleGatePlanTests`
  - exact staged role for source, guide/Goal/plan, implementation, verification, outcome, code, and
    mixed changes;
  - unknown, unstaged, foreign, ambiguous, or parser-failed paths name the reason and select a safe
    full/superset route or refuse before dispatch;
  - restoring the generic Markdown-reader union reddens the role-specific assertion.
- `tests/test_lifecycle_gate_dispatch.py::LifecycleGateDispatchTests` (new)
  - every closed gate ID maps to one code-owned argv tuple; missing, unknown, duplicate, or
    free-form input refuses before any subprocess;
  - a marker-writing Markdown `Read how` or code fence cannot alter argv or create the marker;
  - lossless validation remains in every lifecycle-artifact route.
- `tests/test_runtime_execution_contract.py::CycleEconomicsReceiptTests`
  - four separate budgets; no duration-to-tier inference; no guessed token/currency values;
  - retry/escalation counted; stronger parent preserved; economy cannot sign a verdict;
  - the per-run action stops when its overhead is not recovered, while repository default cutover
    requires the predeclared same-commit shadow and noise rule.
- `tests/test_context_packet.py::LosslessContextPacketTests` (new)
  - exact bytes/digests and one occurrence per requested ref;
  - cited evidence and package tuple included;
  - unresolved, ambiguous, cross-file, legacy, changed-digest, or unsupported structure selects full
    read before a worker is launched;
  - Markdown commands remain data.
- `tests/test_skill_behaviour.py::StableWorkerProtocolTests`
  - canonical protocol appears once; every dynamic worker prompt carries path/digest, task fields,
    exact expected base, and the complete recovery contract;
  - volatile card content follows stable protocol content; cache availability is optional.
- `tests/test_skill_behaviour.py::HandoverIntentPrecedenceTests` and
  `tests/test_review_cycle_change_brief_contract.py::HandoverExclusionContractTests`
  - exact English and Polish “handover prompt for a future Review Cycle” collisions select handover;
  - removal of the no-admission/no-artifact/no-Goal/no-gate boundary reddens even when the ranking
    fixture remains handover-first;
  - existing wrap-up-first and urgent-exception behavior remains unchanged.
- `tests/test_report_content_contract.py::CycleCostAndProjectionTests`
  - persisted reports retain full required evidence and routing/cost receipts;
  - chat projection is not the lifecycle artifact; selective reports detail every walked card and
    retain `not checked` rows without replaying old narrative.
- `tests/test_skill_behaviour.py::WholeBlockReuseBehaviourTests` (extended — the class already
  exists as the committed IMPL-12 whole-block contract; extend it, never mint a sibling)
  - every reuse predicate in `## Evidence reuse and invalidation` invalidates: a changed commit,
    index, command argv, runtime version, subject digest, or single log byte forces a rerun rather
    than reuse, and a promoted verifier revalidates an economy-produced block before any reuse.
- `tests/test_goal_loop_contract.py::MechanicalTerminalAttestationTests`
  - only a protected phase owner can emit the versioned terminal attestation;
  - the cheap evaluator only matches it; a fabricated marker, missing report/digest, red gate, or
    open target cannot end success;
  - full blocked/success ledger remains emitted once.
- `tests/test_skill_behaviour.py::ReviewClusterCoverageTests`
  - every source file maps to at least one cluster; ambiguous security/data/build files fail to the
    full checklist;
  - final synthesis is promoted and reopens cross-cluster conflicts.
- `tests/test_skill_behaviour.py::RedoFreshFirstTests`
  - prior audit content is unavailable to semantic audit workers until current findings freeze;
  - prior mapping is evidence-only and cannot erase a current finding.
- `tests/test_falsifiable_card_contract.py::{CardWalkEvidenceGroupTests,FalsifiabilitySampleGroupingTests,ProbePlanCostAndPilotTests}`
  - reuse the exact classes already named by the mutation source; preserve `A`, selected identities,
    formula, groups, action counts, pilot stop, and split-on-ambiguity.
- `tests/test_probe_runner.py::ProbeBatchEconomicsTests`
  - one measured baseline plus grouped mutations inside one safe command/target spec;
  - visible inherited baseline, action/duration counts, reset after unsafe boundary, and no reuse
    after failed restoration.
- `tests/test_managed_probe_entrypoint_contract.py::ManagedSpecPackingTests`
  - one worktree per owner batch, serial mutation, cache/build marker available inside a spec and
    removed at the documented next-spec reset; no source-tree or shared-cache fallback.
- `tests/test_finding_guard.py::MarkdownReadMemoizationTests`
  - output byte-identical with and without process-local caching; calls bounded by distinct content;
    a changed byte gets a different cache key; cache disappears with the process.
- Existing staged-role, routing, recovery, concurrency, and non-inert probe tests from the related
  draft remain mandatory and are not renamed here.

## Reversible probes

| Probe | Reversible defect | Required red or refusal |
|---|---|---|
| artifact-role gate | stage a source report and restore the generic lexical Markdown-reader union | role-specific plan differs and the source gate contract reddens |
| untrusted gate text | add a marker-writing command to Markdown `Read how` while leaving code-owned gate IDs unchanged | marker remains absent and dispatcher argv is unchanged |
| context completeness | omit one selected finding/effect/evidence row while keeping the packet digest syntactically valid | packet refuses and full-read fallback is selected |
| semantic floor | change a review authority from `standard/promoted` to `standard/default` | protected-route test reddens; current dated Codex adapter would otherwise try Luna |
| cheap authority | let an evidence scout emit `clean` after a planted contradiction | clean rejected and fresh stronger escalation required |
| redo anchoring | expose the previous audit before current findings freeze | fresh-first contract reddens |
| chat versus artifact | delete a required row from the saved report but leave it in the chat summary | report/lossless contract reddens |
| Goal authority | let the binary evaluator invent or emit the terminal marker | terminal-attestation contract reddens |
| evidence reuse | alter commit, index, command, runtime, subject digest, or one log byte | whole-block reuse refuses and reruns |
| graph memoization | key `_read_markdown` on path or object identity rather than exact content | corpus/call-count/change-byte probe reddens |
| mutation grouping | map three assertions to one mutation whose red set discriminates only two | group rejected and singleton split required |
| batch packing | place equal command/target groups in separate specs while claiming one cold baseline | economics/packing test reddens |
| pilot stop | continue after mismatch, neutral, uncollected, or compile failure | no remaining expensive action may start |
| economics cutover | choose the improved dimension/noise rule after seeing the optimized result, or hide one added retry | admission refuses and the full route remains default |
| handover intent | remove the no-lifecycle-side-effect boundary while leaving “future Review Cycle” routing scores green | exclusion contract reddens because a forbidden admission, spec, source, guide, Goal, parent cycle, decision report, or gate becomes reachable |
| recovery | remove the clean-ancestor fast-forward sentence from one generated prompt | only that prompt's recovery test reddens |

Every probe records target, byte-exact mutation, command, predicted red set, observed red set,
restoration, owner, route, and actual action cost. Execution may be economy; interpretation remains
protected.

## Acceptance and ROI measurement

Run one shadow pilot on a representative non-trivial cycle before cutover. The control and optimized
route use the same exact commit, sources, selected assertions, seeded defects, and acceptance
criteria. The optimized route is accepted only if:

1. every seeded intended defect detected by control is detected by the optimized semantic authority;
2. finding/card/effect identity coverage and terminal state are equal, except for explicitly
   explained extra true findings;
3. independent verification and outcome floors, freshness, and writer barriers are unchanged;
4. no mutation sample identity, raw assertion count, expected-effect reading, or required global
   gate is lost;
5. at least one measured cost dimension improves after extra dispatch, retry, and pilot overhead;
6. no other cost dimension regresses materially without an explicit operator trade decision; and
7. the accepted D2 admission rule is satisfied: the per-run action recovers its own overhead, and
   the repository-wide default has passed the controlled shadow comparison under a noise rule fixed
   before the result was observed.

Report baseline and optimized values side by side. When runtime monetary data is unavailable,
compare input/output/cache tokens by neutral route and model receipt separately; do not synthesize a
currency number. When token data is unavailable, retain bytes, action counts, duration, and model
route as separate evidence.

## Proposed (not asked for)

None open. Proposals A–F, fail-closed role handling, compact chat after durable output, and the D2
same-run plus controlled-shadow admission rule were accepted on 2026-08-21. The three post-review
proposals recorded here earlier the same day — Stage A re-sourcing after Cycle A's closure,
non-primary materiality predeclaration, and a shadow-repetition bound — were accepted by the
operator in conversation on 2026-08-21 and moved to `## Asked for` items 12–14. A future reviewer
may add newly discovered gaps here, clearly labelled as proposals; they do not become accepted or
lifecycle authority without a later operator decision.

## Open questions

None. Independent plan review completed on 2026-08-21 left no silent choices; the three
post-review decisions it surfaced were taken by the operator the same day and are recorded as
`## Asked for` items 12–14.

## Independent plan-review brief

The next reviewer should treat this as a cross-cutting architectural plan, not as implementation
authority. It should independently challenge routing coverage, protected-authority floors,
strongest-parent inheritance, unavailable-capability fallback, fresh verification, gate-role
selection, handover intent precedence and its negative-side-effect boundary, context-packet
losslessness, mutation attribution, evidence invalidation, lifecycle
legality, exact file ownership, waves, tests, reversible probes, and the economics admission rule.

The reviewer may correct non-material ambiguity directly in this same guide. A correction that
changes scope, quality, lifecycle authority, or operator trade-offs belongs under `Proposed (not
asked for)` and requires operator acceptance. The reviewer must not promote this guide, mint a
source report or Goal, create an implementation guide, run lifecycle phases, or implement changes.

After a ready verdict and acceptance of any new proposals, the legal sequence is:

1. promote the accepted text through `operator-brief` into one ordinary source report;
2. first complete and freshly verify the frozen Cycle A tuple;
3. let the phase result choose verified, legal same-guide repair, or target-IV successor;
4. build one Review Cycle-generated direct multi-root first guide with exact selected refs and
   `entry_projection: none`; and
5. stop for explicit implementation authorization.

Do not pass this specification directly to `/impl-guide`, use a partial `merge-reviews` projection,
mint a duplicate `session-waste#OP-03`, or create a second lifecycle state store.

## Out of scope

- Any implementation, stage, commit, push, merge, tag, release, worktree creation, cleanup, Goal
  activation, `/impl-guide`, or `/start-impl` in this planning turn.
- Replacing Markdown/Git authority, adding a lifecycle graph store, cache database, routing ledger,
  receipt sidecar, daemon, or vendor-specific consumer layer.
- New reasoning tiers, start profiles, task-by-model-by-effort combinations, or consumer-owned model
  prices.
- Lowering the promoted semantic floor, weakening independent verification/outcome review, sharing a
  mutable verification tree with writers, or treating a cheap clean review as assurance.
- Reusing semantic verdicts, live observations, security conclusions, or mutation attribution across
  changed subjects.
- Claiming a universal mutation speedup, token percentage, or monetary saving before the shadow and
  per-batch receipts exist.
- Editing immutable reports/guides or duplicating their findings to make package selection easier.
