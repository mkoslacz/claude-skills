# Optimization shadow contract

Read this only when a card proposes replacing a default route with a cheaper candidate. No ordinary
invocation reads it. `references/runtime-execution.md`'s `## Cycle economics receipt and admission`
states the B0 rule that governs every launch and names the one thing it defers — actually observing
a candidate against its control. This file is that on-demand procedure.

## What survives the V3 round

Eight candidate routes were declared under `schema = optimization-shadow-v3` and **zero**
observations were ever recorded. The apparatus that would have produced them — the shadow envelope,
its role and generic B0 inventory readers, the review-route and Node receipt producers, and the
paired comparator — is deleted, and each of those eight candidates was either enabled by deleting
its control or deleted on measurement. There is no helper to call and no scenario table to choose
from. What survives is the rule: what a declaration must freeze before a candidate runs, what an
observation must bind, and who may say a revision is eligible. A future candidate implements this
procedure; it inherits no running mechanism from here.

An observation created under this contract is transport for evidence.
It creates evidence only; it does not admit a candidate, switch a selector, or change a default.

## The prospective B0 declaration

Before either arm starts, the implementation report freezes and commits one prospective B0
declaration with `schema = optimization-shadow-v3`, its `scenario`, `revision`, the exact
`source_b64`/`source_sha256`, `assertion_b64`/`assertion_sha256`, and `seed_b64`/`seed_sha256`,
`route = {control, candidate}`, the ordered `argv_sha256 = {control, candidate}`, one closed
`primary_metric = {id, evidence_extractor, noise = 0, strictly_lower = true}`, a closed
`semantic_projection = {schema, adapter, input}`, `comparison = shadow-cost-comparison-v2`,
`tolerances`, and `one_shadow`. The declaration deliberately omits execution `head`, `head_tree`,
`index_tree`, `base_clean_before_seed`, and `base_detached`: a report cannot prospectively contain
the hash of its own future commit.

The four `tolerances` name exactly `tokens`, `money`, `wall clock`, and `coordination`; every one is
either `{kind: unavailable}` (only genuinely unavailable tokens or money) or
`{kind: delta, absolute, relative_ppm}`. Wall clock and coordination are always `delta`. For a
measured dimension the fixed allowance is `max(absolute, ceil(control * relative_ppm / 1_000_000))`;
it is never inferred after the run. Tokens or money that the runtime does not emit are literally
`unavailable`; they never conceal a measured regression. A missing field, non-zero primary noise,
arbitrary metric/extractor/adapter, implicit value, or result-selected field refuses.

`seed_b64` is not an opaque patch: it is canonical `optimization-shadow-seed-v3` JSON with
non-empty, path-ordered safe repository-relative `replace` entries. Each entry binds its exact
report-HEAD bytes as `expected_base_sha256` and its staged bytes as `staged_b64`/`staged_sha256`;
unsafe paths, another action, an unordered entry, or a bare arbitrary seed refuses.

Once that exact implementation report is committed, its commit is objectively the B0 execution
`head`. One declaration permits exactly one control/candidate pair for its unchanged `scenario` and
`revision`: a clean detached checkout starts at that report `head`, then both arms use the same
deliberately seeded `index_tree`, produced from the frozen `seed_b64` bytes and required to differ
from `head_tree`. There is no retry, replacement arm, or second observation. The declaration is
immutable before the candidate command; an observation cannot add, replace, or relax its source,
assertion, seed, revision, route, argv, semantic input, primary metric/noise, or tolerance. Only a
changed revision or an operator-recorded repeat decision can make a new B0 declaration.

## The observation

The one JSON observation has `schema`, `scenario`, `declaration`, and `observation`. Its observation
binds `scenario`, `revision`, `route_sha256`, `head`, `head_tree`, `index_tree`, `seed_sha256`, both
named arms, candidate-attributed overhead, and `cleanup`. Each arm repeats the exact
`head`/`head_tree`/`index_tree`/`seed_sha256` and its frozen `argv_sha256`; it records raw and
normalized stdout/stderr digests, exit, counters, the three directly observed costs (`tokens`,
`money`, `wall_clock_ns`), a code-derived `semantic_projection`, and a `primary_evidence` object
using that scenario's closed metric/extractor. `coordination` is absent from the caller cost map: it
is derived as `processes + actions + aborted_actions + cleanup_actions`. The only dynamic overhead
shape is `overhead = {candidate_attributed: {counters, costs}}`; for every measured dimension the
comparator uses `candidate_total = candidate + candidate_attributed_overhead`. A free-form command,
manual coordination, a different arm tree/seed/route/revision/argv, malformed or missing
output/evidence, or a repeated observation is refused; zero values are never fabricated.

`primary_evidence = {id, evidence_extractor, value, raw_sha256}` is only a pointer to that arm's raw
stdout: the value is re-extracted from the closed producer output, and a self-authored evidence
payload, a raw-SHA mismatch, or a caller value that differs from the extraction is refused.

A producer-owned raw stream, never a generic counter, carries the primary. Two such streams still
exist in code and are the shape any future producer copies. `finding_guard.py check --observer-json`
appends one exact `optimization-observer-v3` parser-count line and
`split_optimization_observer_output` strips it; `tools/lifecycle_gate_dispatch.py --execute
--observer-json` appends its tagged GateId/exit line and `split_executed_gate_observer_output`
strips that one. Each refuses a missing, duplicate, lookalike, or malformed observer line and
retains every other byte, so a lower count is allowed while raw output provenance remains intact; it
is not hidden or falsely treated as a parity failure. Semantic comparison then runs on a digest of
the normalized observer-stripped stdout plus normalized stderr.

## Semantic projection is never an admission bit

`semantic_parity_b64` and `semantic_parity_sha256` are not an admission input. A prospective
declaration chooses one closed adapter and each arm carries only
`semantic_projection = {schema, adapter, binding_sha256, projection_sha256, admission_ready = false}`.
`binding_sha256` is rederived from adapter, scenario, route, exact raw stdout hash, and the observed
head/tree/index/seed facts; `projection_sha256` is rederived from the adapter's canonical
projection. Copying an arbitrary JSON assertion, changing a digest, or setting
`admission_ready = true` by hand is `BLOCKED`. No adapter can return an admission bit: every
serialized arm remains evidence-only even when its code-derived projection matches. An adapter
receives one canonical producer payload plus `route`, `head`, `head_tree`, `index_tree`,
`seed_sha256`, declared `seed_entries`, and the declaration's frozen scenario input, and produces a
canonical projection.

## Provenance is proved by the fresh verifier, not by the declaration

The fresh no-history protected verifier, not the declaration or economy helper, proves Git
provenance: it locates the commit containing the frozen B0 declaration, requires observation `head`
to equal that exact report commit, recomputes `head_tree` as `HEAD^{tree}`, and deterministically
applies the declared seed manifest: it reads every named report-HEAD blob, checks each
`expected_base_sha256`, applies the exact staged bytes, and recomputes the distinct staged
`index_tree`. A missing path/base mismatch, unsafe action, or seed replay mismatch is `BLOCKED`. It
then requires both arms to bind those same facts. Thus there is no parent-head loophole and no
post-commit declaration reseal.

## Result transport

The result transport is mandatory and ephemeral for every successful observed envelope: create one
external `mktemp -d` directory, write exactly one mode-0600 result file atomically and fsync it,
then let the fresh protected verifier copy the raw JSON and its SHA-256 verbatim into the immutable
verification report before deleting that exact directory. `external_result.used` must be `true`; a
missing, unreadable, malformed, or SHA-mismatched handoff is `BLOCKED` and retains the full route.
The result may never live in the repository and is neither a lifecycle store, registry, sidecar, nor
cache. The external result's `declaration_sha256` must match the committed report declaration before
it is accepted; an arm substitution or post-result resealing is `BLOCKED`. An economy runner may
collect mechanics but cannot issue the economy verdict, an admission, or a default claim.

## Comparison, and what a passing observation still does not do

Only that fresh protected verifier can say a revision is eligible for a later selector-only re-plan.
A mechanical comparison returns only `preliminary` or `blocked`, never an eligibility decision:
`preliminary` means the closed primary, four-dimensional cost rule, and projection hashes
mechanically match. It neither proves semantic admission nor selects a route. Raw logs retain
provenance but need not be byte-identical. The primary passes only when `candidate < control` under
the frozen zero-noise rule, and each measured cost passes only when
`candidate + candidate_attributed_overhead - control <= max(absolute, ceil(control * relative_ppm / 1_000_000))`.
Unavailable token/money dimensions stay explicitly unavailable; they are never guessed. The fresh
verifier also accounts for the required control, candidate, planner, transport, pilot, cleanup, and
verification work in the appropriate arm or candidate-attributed overhead before reading that
result. A missing, malformed, neutral, retrying, mismatched, semantically-unready, or materially
regressive observation is `BLOCKED` for admission and retains the full route. Even a passing
protected observation does not cut over the current default: a separate later guide may change only
the admitted selector.
