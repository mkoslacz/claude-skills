# Runtime execution adapter

Read this before any multi-agent launch, not only guide execution, or when a card declares a
capability requirement. A card states what the work *needs*; this file decides how the active runtime
*provides* it. The mapping rules here name no vendor model — model names age, and a stale list
silently downgrades work. The one deliberate exception is the dated advisory calibration table
below, which says when it was measured and never overrides what the runtime enumerates.

**Delivery-round boundary.** Runtime guide execution waves schedule one `/start-impl` attempt; they
never define or consume a Review Cycle `delivery_round` by themselves. That round is the whole
implementation attempt plus its fresh independent verify: the first attempt after a guide and each
dirty repair attempt count separately, while a clean outcome does not.

## Task-class routing policy

Steps 1–2 resolve each class's route, authority, and capability. `evidence-only`, `advisory`, and
`final` are routing roles, not lifecycle states.

| Task class | Minimum route, authority, capability |
|---|---|
| planning | `standard/promoted`, `final`; `high` for architecture/security/lifecycle redesign. |
| implementation | card route, `advisory`; economy only for bounded mechanics; verification closes. |
| mechanical evidence gathering | `economy`, `evidence-only`; preserve exact input/command/output/exit. |
| semantic review | `standard/promoted`, `final`, domain-capable; seeded-defect miss requires fresh stronger review. |
| independent verification | `max(standard/promoted, strongest judged rung)`, `final`, never economy. |
| outcome measurement | `max(standard/promoted, strongest closing rung)`, `final`, never economy. |
| synthesis/integration | `standard/promoted`, `final`; preserve stronger parent/input. |
| gates | economy runner; `standard/promoted`, `final` owner; failure-preserving output. |

Never downshift a stronger parent/judged rung. Economy never signs `clean`, `verified`, `achieved`,
security, lifecycle closure, synthesis, or gate meaning. Duration/price never select a tier.
Missing protected freshness/independence/observation/competence/gate capacity means `BLOCKED`,
never downgrade; only equivalent mechanics may fall back.

## Cycle economics receipt and admission

Every launch/inline protected action records sources/assertions/seeded defects/open set,
actions/critical path; class, authority, neutral tier/profile/capability; actual call/model/effort,
workspace, expected/started HEAD, execution/verdict owners, fallback/escalation:

| Dimension | Value |
|---|---|
| tokens | Runtime uncached/cached input and output, or literal `unavailable`. |
| money | Runtime spend including cached pricing/retries, or literal `unavailable`; never estimate. |
| wall clock | Local timings/critical path; never a reasoning signal. |
| coordination | Local launches, handoffs, waits, retries. |

Always count installs/builds/suites/baselines/mutations/retries/readers/aborted actions,
prompt/context bytes, timings/exits. Missing telemetry erases none. Never score, omit retry, or route by price.

Before optimization, B0 (no production-edit claim) fixes revision, same commit/defect, one closed
primary metric with **zero** primary noise as its primary noise rule, one code-owned semantic adapter,
and a written materiality tolerance for **every** reported cost dimension. A candidate must recover
same-run overhead: its total includes its own dynamic cost plus every candidate-attributed dynamic
overhead. Coordination is derived from local launches and actions, never typed as a convenient manual
zero. A default needs one controlled shadow per unchanged revision; repeat only after revision
change/operator decision. Post-result primary-metric/noise/tolerance selection refuses; changing the
semantic adapter after the result refuses too. A failed pilot/shadow keeps full route.

The B1/B2 observations made before a durable B0 receipt are historical and inadmissible for
cutover. The former `candidate-memoized-v2` and `candidate-role-aware-v2` observations remain
historical rather than becoming evidence for a successor revision. Neither a legacy candidate, its
shadow, nor this implementation changes a default. Any later cutover is a distinct observed and
admitted transition backed by its own prospectively written same-commit receipt; until then
full/no-cache and full staged remain lossless defaults.

### V3 prospective B0 shadow contract

This is the one contract for the V3 observation helper and its later protected reading. It creates
evidence only; it does not admit a candidate, switch a selector, or change a default. The helper
accepts only these closed scenario identifiers, arms, primary measurements, and evidence extractors:

| Scenario | Retained full control/default route | Explicit candidate arm | Closed primary metric | Closed evidence extractor |
|---|---|---|---|---|
| `memoized-reader-v3` | `full-no-cache-v2` | `candidate-memoized-v3` | `parser_calls` | `finding-guard-parser-observer-v3` |
| `executed-role-gate-v3` | `full-staged-v2` | `candidate-role-aware-v3` | `executed_gate_actions` | `lifecycle-gate-dispatch-observer-v3` |
| `compact-transport-v3` | `full-prefix` plus complete originals | `candidate-compact-transport-v3` | `transport_bytes` | `context-packet-transport-bytes-v3` |
| `grouped-probes-v3` | `full-singleton` | `candidate-grouped-v3` | `command_actions` | `probe-runner-command-actions-v3` |
| `extended-review-route-v3` | `full-extended-review-v2` (full semantic coverage) | `candidate-extended-review-route-v3` | `review_route_bytes` | `extended-review-route-bytes-v3` |
| `redo-review-route-v3` | `full-redo-review-v2` (full fresh semantic coverage) | `candidate-redo-review-route-v3` | `review_route_bytes` | `redo-review-route-bytes-v3` |
| `latest-review-route-v3` | `full-latest-review-v2` (complete relevant-area coverage) | `candidate-latest-review-route-v3` | `review_route_bytes` | `latest-review-route-bytes-v3` |
| `deterministic-node-reuse-v3` | `full-node-execution-v2` (ordinary deterministic Node execution) | `candidate-node-reuse-v3` | `node_actions` | `deterministic-node-actions-v3` |

Before either arm starts, the implementation report freezes and commits one prospective B0 declaration
with `schema = optimization-shadow-v3`, its `scenario`, `revision`, the exact `source_b64`/
`source_sha256`, `assertion_b64`/`assertion_sha256`, and `seed_b64`/`seed_sha256`,
`route = {control, candidate}`, the ordered `argv_sha256 = {control, candidate}`, one closed
`primary_metric = {id, evidence_extractor, noise = 0, strictly_lower = true}`, a closed
`semantic_projection = {schema, adapter, input}`, `comparison = shadow-cost-comparison-v2`, `tolerances`,
and `one_shadow`. The declaration deliberately omits execution `head`, `head_tree`, `index_tree`,
`base_clean_before_seed`, and `base_detached`: a report cannot prospectively contain the hash of its
own future commit. The four `tolerances` name exactly `tokens`, `money`, `wall clock`, and
`coordination`; every one is either `{kind: unavailable}` (only genuinely unavailable tokens or
money) or `{kind: delta, absolute, relative_ppm}`. Wall clock and coordination are always `delta`.
For a measured dimension the fixed allowance is
`max(absolute, ceil(control * relative_ppm / 1_000_000))`; it is never inferred after the run.
Tokens or money that the runtime does not emit are literally `unavailable`; they never conceal a
measured regression. A missing field, non-zero primary noise, arbitrary metric/extractor/adapter,
implicit value, or result-selected field refuses.
`seed_b64` is not an opaque patch: it is canonical `optimization-shadow-seed-v3` JSON with non-empty,
path-ordered safe repository-relative `replace` entries. Each entry binds its exact report-HEAD bytes
as `expected_base_sha256` and its staged bytes as `staged_b64`/`staged_sha256`; unsafe paths, another
action, an unordered entry, or a bare arbitrary seed refuses.
For compact transport, `semantic_projection.input` is canonical
`{schema: compact-transport-requests-v3, requests, sha256}`: it freezes the exact ordered Markdown
request tuple before either arm. Both transport `argv_sha256` values are code-derived closed
`compact-transport-action-plan-v3` hashes over their route, that tuple, the two build/verify actions,
and the required index/seed binding; a raw receipt cannot select a different target.

The seven non-role declarations use one separate strict inventory marker:
`<!-- optimization-shadow-generic-b0-inventory-v1:start -->`, one lowercase `json` fence, and
`<!-- optimization-shadow-generic-b0-inventory-v1:end -->`. Its canonical UTF-8,
duplicate-key-refusing JSON is exactly
`{schema: optimization-shadow-generic-b0-inventory-v1, marker: optimization-shadow-generic-b0-inventory-marker-v1, declarations, vector_sha256}`.
`declarations` is exactly the ordered list memo, compact transport, grouped probes, extended review,
redo review, latest review, and deterministic Node—never the role scenario—where every entry is
`{scenario, declaration}` and each full declaration is revalidated with the existing V3 route, seed,
and `argv_sha256` rules. `vector_sha256` binds only that ordered
`{scenario, declaration_sha256}` list. Missing, duplicate, malformed, noncanonical, extra, or
reordered facts refuse. The role-only `<!-- optimization-shadow-b0-v1:start -->` marker remains
separate and continues to be validated only by its direct-capture path.

`read_generic_b0_inventory(root, literal_report_head, report_path=...)` is a read-only seam for a
fresh verifier-owned checkout and lifecycle-selected report. It uses the same literal-commit
blob/index/worktree binding as the role marker, then exposes only immutable root/Git/report facts,
the vector digest, and `scenario → declaration_sha256`. It returns no full declaration, admission
flag, eligibility result, reservation, lease, runner, seed replay, observation, D2 result, or default
change; it cannot itself authorize any later action.

Once that exact implementation report is committed, its commit is objectively the B0 execution
`head`. One declaration permits exactly one control/candidate pair for its unchanged `scenario` and
`revision`: a clean detached checkout starts at that report `head`, then both arms use the same
deliberately seeded `index_tree`, produced from the frozen `seed_b64` bytes and required to differ
from `head_tree`. There is no retry, replacement arm, or second observation. The declaration is
immutable before the candidate command; an observation cannot add, replace, or relax its source,
assertion, seed, revision, route, argv, semantic input, primary metric/noise, or tolerance. Only a changed revision
or an operator-recorded repeat decision can make a new B0 declaration.

The one JSON observation has `schema`, `scenario`, `declaration`, and `observation`. Its observation
binds `scenario`, `revision`, `route_sha256`, `head`, `head_tree`, `index_tree`, `seed_sha256`, both
named arms, candidate-attributed overhead, and `cleanup`. Each arm repeats the exact
`head`/`head_tree`/`index_tree`/`seed_sha256` and its frozen `argv_sha256`; it records raw and
normalized stdout/stderr digests, exit, counters, the three directly observed costs
(`tokens`, `money`, `wall_clock_ns`), a code-derived `semantic_projection`, and a
`primary_evidence` object using that scenario's closed metric/extractor. `coordination` is absent
from the caller cost map: the helper derives it as
`processes + actions + aborted_actions + cleanup_actions`. The only dynamic overhead shape is
`overhead = {candidate_attributed: {counters, costs}}`; for every measured dimension the comparator
uses `candidate_total = candidate + candidate_attributed_overhead`. The helper rejects a free-form
command, manual coordination, different arm tree/seed/route/revision/argv, malformed or missing
output/evidence, or a repeated observation; it never fabricates zero values.
`primary_evidence = {id, evidence_extractor, value, raw_sha256}` is only a pointer to that arm's raw
stdout: the helper re-extracts the value from the closed producer output and rejects a self-authored
evidence payload, a raw-SHA mismatch, or a caller value that differs from the extraction.

`semantic_parity_b64` and `semantic_parity_sha256` are not an admission input. A prospective
declaration chooses one closed adapter and each arm carries only
`semantic_projection = {schema, adapter, binding_sha256, projection_sha256, admission_ready = false}`.
The helper rederives `binding_sha256` from adapter, scenario, route, exact raw stdout hash, and the
observed head/tree/index/seed facts; it rederives `projection_sha256` from the adapter's canonical
projection. Thus copying an arbitrary JSON assertion, changing a digest, or setting
`admission_ready = true` by hand is `BLOCKED`. No generic adapter can return an admission bit:
every serialized arm remains evidence-only even when its code-derived projection matches. A scenario
adapter receives one canonical producer payload plus `route`, `head`, `head_tree`, `index_tree`,
`seed_sha256`, declared `seed_entries`, and the declaration's frozen scenario input, and produces a
canonical projection. The compact transport adapter additionally returns exactly
`{projection: <canonical object>, replay_ready: true}` after its protected replay; `replay_ready`
means only that replay completed, never that a candidate is admitted.

For `memoized-reader-v3`, raw stdout retains its one real `optimization-observer-v3` parser-count
line. The helper calls `split_optimization_observer_output`, refuses a missing, duplicate, lookalike,
or malformed observer line, binds its count to `primary_evidence`, and compares a digest of the
normalized observer-stripped stdout plus normalized stderr. Therefore a lower parser count is allowed
while raw output provenance remains intact; it is not hidden or falsely treated as a parity failure.
For the other scenarios it likewise reads a producer-owned raw stream, not a generic counter: the role
gate uses `split_executed_gate_observer_output` and binds its exact GateIds/launched exit prefix. Every
generic scenario—including memoization, Node reuse, compact transport, grouping, all three review
routes, and the static `role-gate-fixture-v3` JSON—keeps `admission_ready = false`; a hand-made `true`
receipt is `BLOCKED` even when it carries the exact seeded report-reader `Start profile` transcript,
stderr, hashes, and checkout facts. The role fixture's sole protected exception is a same-process
`compare_role_d2_direct_captures` pair of live dispatcher-issued
`capture_role_d2_fixture(root, route)` handles. That capture accepts only the trusted root and the
closed `full-staged-v2` or `candidate-role-aware-v3` route; it derives the seed, head/tree/index, and
closed action plan itself, invokes the exact dispatcher CLI internally with `capture_output=True` and
`shell=False`, owns the direct stdout/stderr/exit, monotonic interval/cost, and counters, and rechecks
the checkout after launch. The direct-capture root is a verifier-owned disposable checkout resolved
from the committed B0 report, never an envelope, serialized receipt, or caller-selected path; its
same-process API assumes protected verifier authority. Immediately before and after launch it requires the exact
`git status --porcelain=v1 -z --untracked-files=all --ignored=matching` allowlist (only the canonical
staged seed), and `git ls-files -v -z` must name every tracked entry with normal `H` prefix (no `h`
assume-unchanged or `S` skip-worktree). Every capture/proof Git call uses a verified regular
code-owned `/usr/bin/git`, no replacement objects, and a source-owned clean allowlist environment
(`PATH=/usr/bin:/bin`, no inherited `HOME`/`XDG_*`/loader/`PYTHON*` values, with system/global/attribute
Git configuration disabled). Every protected Git argv carries exact resolved `--git-dir` and
`--work-tree` coordinates; a normal `.git` directory or an exact one-line linked-worktree `gitdir:`
marker is accepted, `core.worktree` must be absent, `core.bare` false, and `rev-parse --show-toplevel`/`--absolute-git-dir` must prove those coordinates. The same boundary requires that the dispatcher child starts with its trusted toolkit
root as `cwd`, never the target or ambient caller directory. It receives only code-derived
`GIT_DIR`/`GIT_WORK_TREE` coordinates for its external guard. Its `PYTHONPATH` is rebuilt only from
verified absolute no-symlink parents of already-loaded `markdown_it` and `mdurl`; ambient
`PYTHONPATH` and user site never pass. Those Git coordinates apply only to the fixed external
lossless guard; every later fixed unittest GateId receives the same clean dependency bootstrap
without `GIT_DIR` or `GIT_WORK_TREE`. Before it claims either handle,
`compare_role_d2_direct_captures` requires an opaque same-process `CommittedB0DeclarationProof` issued
*before either capture* by
`issue_role_d2_committed_b0_proof(root, <literal full commit SHA>, report_path=<trusted lifecycle-selected safe docs/impl-guides/*-impl-report-YYYYMMDD-HHMM.md>)`.
The fresh protected verifier, never an envelope/raw JSON/comparator caller, chooses that path. The issuer
uses only `git --no-replace-objects show <literal commit>:<safe path>`/`cat-file` (no symbolic `HEAD`,
worktree fallback, or replacement object), verifies matching index and worktree report bytes, and extracts
exactly one `<!-- optimization-shadow-b0-v1:start -->` + `json` fence +
`<!-- optimization-shadow-b0-v1:end -->` marker. Its enclosed strict UTF-8, duplicate-key-refusing,
canonical JSON carries the full V3 declaration and internal SHA; the issuer revalidates the closed role
scenario/adapter/routes/static seed/action plans. The issuer state binds canonical root, report
commit/tree/path/blob digest, declaration digest, seed, and both action plans; at claim its report commit
and tree must equal both capture heads, and the proof must predate both capture intervals. A bare digest,
late reseal, duplicate/malformed marker, substituted path/root/head, or reconstructed JSON is `BLOCKED`.
The protected comparator requires exact equality between each generic arm
and its issued fact: raw stdout/stderr/exit, route, seed, head/tree/index, action-plan/gate prefix,
primary, counters, timing/cost, and zero candidate-attributed overhead. It accepts no caller
command, runner, raw stream, argv, counters, declaration digest, or report path. Handles and B0 proofs
cannot serialize, pickle, copy, reconstruct, swap arms/routes/roots, or cross processes; a completed
direct comparison consumes its pair and proof. The named disposable test commits a fixture-only Markdown
B0 report before its seed and captures; it is not a persistent sidecar or lifecycle artifact. Production
proofs bind the real selected implementation-report blob. Its protected
`mechanically-eligible` result is only an ephemeral same-process mechanical prerequisite, never an
official D2 decision, default, or cutover. The fresh protected verifier must still independently bind
Git provenance and require an evidence-grounded model or human semantic review before it can record an
official D2 result. External JSON remains evidence, never a durable proof, admission, default, or
cutover.

Any change to the role adapter, dispatcher direct capture, static role seed, or B0 role procedure must
run `python3 -m unittest -v tests.role_d2_integration`. This named target is deliberately
non-discover because it runs the actual disposable full/candidate CLI pair; it creates only its
fixture-only B0 report, never a durable B0 report, external handoff, admission record, selector change,
or default cutover.

Grouping validates canonical `probe_runner --json` selection, hash, counters, and economics; and Node accepts
only the closed `node-gate-evidence-v3` receipt: its parser derives exactly four fixed control
actions or two candidate actions, requires the canonical full action-plan argv hash plus equal
output/binding fingerprints, and refuses caller counters or the old slim shape. Its frozen argv hash
is prospective only (closed route/fixed argv/two consumer IDs/batch protocol); raw binding separately
retains the actual seeded paths/index and matching worktree bytes, and the fresh verifier proves
terminal workers rather than trusting the tool's supplied-writer claim. Compact transport's
replay-evidence adapter is `compact-transport-index-v3`: it accepts only final
`context-packet-transport-index-v3` `transport_index_receipt` evidence, verifies the build-to-verify
chain, the frozen ordered request tuple, the declared staged index/seed with no extra changed path,
rederives the semantic packet from index bytes, and reopens every full-read path against the live
index/worktree before returning its canonical projection plus `replay_ready = true`. The fresh verifier
passes its trusted detached target-worktree root directly to this adapter; it is never read from raw
JSON, and a missing or different target checkout is `BLOCKED`. The transport primary is likewise rederived by
rebuilding the exact final build-to-verify manifest from that root/index/protocol; raw prefix,
original, packet, or total byte fields cannot manufacture a saving. The older manifest-only adapter remains
mechanically valid but returns `false`; it cannot
admit a transport candidate. Every review route
(extended, redo, and latest)
requires separate canonical full-arm and candidate-arm all-in accounting receipts from the same
declared delivery input and ordered `path`/SHA-256/byte-count source inventory: grouped briefs,
per-brief prefix components, prompt bytes, and the applicable planner accounting are all bound before
its primary metric is read. Legacy `route_bytes`-only planner output is `BLOCKED`; it never reuses a
candidate receipt as control evidence. A missing producer parser or malformed producer output is
`BLOCKED`, not a reason to admit a free-form substitute.
Every such raw review payload carries canonical `delivery_input = {full_prefix_bytes_per_brief,
control_routes}` and its SHA-256; control paths are ordered and fully expanded C1–C5. Its non-empty,
ordered `briefs` map each cluster exactly to the route-row source hashes. The full receipt contains
only `{control, control_brief_count, control_prefix, control_prompt,
full_prefix_bytes_per_brief}`; the candidate receipt contains only `{candidate,
candidate_brief_count, candidate_prefix, candidate_prompt, full_prefix_bytes_per_brief,
planner_stdout}`. The helper recomputes the input hash, brief fan-out, prefix and prompt arithmetic,
and the candidate's fixed-point canonical stdout length, then requires the two arm inputs and source
inventories to match.

The fresh no-history protected verifier, not the declaration or economy helper, proves Git provenance:
it locates the commit containing the frozen B0 declaration, requires observation `head` to equal that
exact report commit, recomputes `head_tree` as `HEAD^{tree}`, and deterministically applies the
declared seed manifest: it reads every named report-HEAD blob, checks each `expected_base_sha256`,
applies the exact staged bytes, and recomputes the distinct staged `index_tree`. A missing path/base
mismatch, unsafe action, or seed replay mismatch is `BLOCKED`. It then requires both arms to bind
those same facts through `verify_report_provenance(report_head, report_head_tree,
replayed_index_tree, report_head_files)`. Thus there is no parent-head loophole and no post-commit
declaration reseal.

The result transport is mandatory and ephemeral for every successful observed envelope: create one
external `mktemp -d` directory, write exactly one mode-0600 result file atomically and fsync it,
then let the fresh protected verifier copy the raw JSON and its SHA-256 verbatim into the immutable
verification report before deleting that exact directory. `external_result.used` must be `true`;
a missing, unreadable, malformed, or SHA-mismatched handoff is `BLOCKED` and retains the table's
full route. The result may never live in the repository and is neither a lifecycle store, registry,
sidecar, nor cache. The CLI and verifier match the external result's `declaration_sha256` to the
committed report declaration before accepting it; an arm substitution or post-result resealing is
`BLOCKED`. An economy runner may collect mechanics but cannot issue the economy verdict, an admission,
or a default claim.

Only that fresh protected verifier can say a revision is eligible for a later selector-only re-plan.
Generic `compare_envelope` returns only `preliminary` or `blocked`, never an eligibility decision:
`preliminary` means the closed primary, four-dimensional cost rule, and projection hashes mechanically
match. It neither proves semantic admission nor selects a route. For the static role fixture, the
separate same-process direct-capture comparison is only an additional protected prerequisite, never a
generic JSON flag or official D2. Raw logs retain provenance but need not be byte-identical. The primary
passes only when `candidate < control` under the frozen zero-noise rule, and each measured cost passes only when
`candidate + candidate_attributed_overhead - control <= max(absolute, ceil(control * relative_ppm / 1_000_000))`.
Unavailable token/money dimensions stay explicitly unavailable; they are never guessed. The fresh
verifier also accounts for the required control, candidate, planner, transport, pilot, cleanup, and
verification work in the appropriate arm or candidate-attributed overhead before reading that result.
A missing, malformed, neutral, retrying, mismatched, semantically-unready, or materially regressive
observation is `BLOCKED` for admission and retains the table's full route. Even a passing protected
observation does not cut over the current default: a separate later guide may change only the admitted
selector.

## Protected independent admission

Before `impl-verify`, `outcome-review`, or closing `redo-code-review` reads implementation meaning,
the protected verdict owner recomputes and reports this complete ephemeral envelope:

```text
task_class
route
authority
capability
reasoning_tier
required_reasoning_tier
start_profile
resolved_model
resolved_effort
workspace_mode
expected_base
started_head
recovered_head
canonical_cwd
worktree_git_dir
head
head_tree
index_tree
staged_paths
tracked_worktree_diff
untracked_paths
no_history_run_id
no_history_semantic_inputs
mechanical_launch_envelope
writer_terminal_evidence
execution_owner
verdict_owner
fallback
escalation
```

The immutable pre-recovery `started_head` equals `expected_base` or is its proven clean ancestor;
only the latter fast-forwards. `recovered_head == head == expected_base`, `head_tree == index_tree`,
all three dirty-path sets are empty, and cwd/Git-dir identify the physical checkout. The fresh
unique run's semantic inputs exactly equal the current package's ordered invocation and complete
ordered path tuple plus the untrusted-content rule and ban on implementation reasoning; a merely
nonempty, wrong-actor, or truncated tuple blocks. Its separate mechanical envelope carries base/recovery, routing,
owners, workspace, fallback, and escalation. Every duplicate-free writer is terminal before
admission. Class, route, final authority, subject capability, and rung are exact and at least
`standard/promoted` and `required_reasoning_tier`, which is derived as the maximum of that floor and
the authoritative judged/closing/seeded-defect-required rung. A direct fresh protected verifier may
also execute; evidence-only/economy execution or reuse instead requires a distinct protected
verdict owner. Missing/stale capability, freshness, independence, checkout, writer, rung, or
envelope evidence is `BLOCKED`, never abstention or degradation; unavailable observables are legal
only after admission. This derives no store, registry, sidecar, or cache.

### Direct protected-admission record

A direct protected admission retains one complete **Markdown** record in the verification report's
exact `## Protected independent admission` section; it is not a sidecar, cache, registry, or an
inferred session property:

```text
schema = direct-protected-admission-v1
verifier_resolved_model
verifier_resolved_effort
admission_started_at
direct_launch_receipt = {accepted_effort, accepted_model, admitted_writer_owners, execution_owner, expected_base, issued_at, no_history_run_id, verdict_owner}
admitted_writer_rows = [{owner, terminal_state, final_head, joined_at, workspace_closeout}, ...]
```

That section contains exactly one lower-case `json` fence holding one canonical compact object:
duplicate keys, another fence, or prose substituted for a field is `BLOCKED`. Its sorted top-level
keys are `admission_started_at`, `admitted_writer_rows`, `direct_launch_receipt`, `schema`,
`verifier_resolved_effort`, and `verifier_resolved_model`; `schema` is exactly
`direct-protected-admission-v1`. The receipt's sorted keys are `accepted_effort`, `accepted_model`,
`admitted_writer_owners`, `execution_owner`, `expected_base`, `issued_at`, `no_history_run_id`, and
`verdict_owner`; each writer row's sorted keys are `final_head`, `joined_at`, `owner`,
`terminal_state`, and `workspace_closeout`.

`direct_launch_receipt` is the verbatim code-owned receipt of the direct launch, not report prose or
an implementation report. It supplements, never narrows or replaces, the existing complete
`mechanical_launch_envelope`. Its `accepted_model` and `accepted_effort` equal the separate
verifier fields; its nonempty `admitted_writer_owners` is the sorted, duplicate-free complete set of
launched implementation/evidence writers. `admitted_writer_rows` are sorted uniquely by `owner` and
their owner set equals that receipt set exactly: no missing, extra, duplicate, or shared row can
stand in for another writer, and no writer may be the execution or verdict owner. `expected_base`
and every `final_head` are full lowercase 40-character commit SHAs; every row has terminal state
`complete` or `blocked`, `final_head` equals the receipt `expected_base` and the verifier's admitted
HEAD, an RFC 3339 `joined_at` strictly before `admission_started_at`, and clean
`workspace_closeout`.

The existing `Protected admission` line carries exactly one parseable, backticked value for each of
`resolved_model`, `resolved_effort`, `expected_base`, `no_history_run_id`, `execution_owner`, and
`verdict_owner`. Those six values exactly equal the direct record/current complete envelope; its
code-owned RFC 3339 `issued_at` exactly equals `admission_started_at`. A prior or copied receipt is
not reusable.

Launch the fresh verifier with explicit model and effort selectors accepted by that launch call, and
retain its launch receipt. A configuration default, inherited session setting, implementation rung,
or prose assertion never proves either verifier coordinate. If the runtime cannot expose the accepted
model, effort, receipt, writer set, or any equality/timing/HEAD fact, the report is `BLOCKED` before
semantic verification; it does not infer or degrade the missing value.

A later R2 verifier cites immutable R1 B0 only as prior evidence; it never copies, re-seals, or
treats it as its direct-admission record.

### Pre-admission blocked disposition

Before semantics, unavailable direct facts permit only:

```markdown
- **Protected admission:** `pre-admission-blocked-v1`
```

No direct section/JSON; real 40-hex `Commit`. Only nonempty `Card verification` table, empty
`Probe results`, nonempty `Falsifiability samples`, and Handoff follow. Card Outcome/Handoff State:
`blocked`; Evidence is `Admission facts unavailable.`; samples use one canonical no-measurement
row/card. No other heading/prose, `IV-nn`, nonempty `Findings`, expected effect, or semantic verdict.
Unmarked reports use direct record above.

Closing redo's pre-freeze semantic tuple contains only the current tree and review checklist; any
prior-audit path/content blocks until fresh findings freeze. Later comparison is a distinct
post-freeze input, never smuggled into the fresh review launch.

All implementation/evidence writers join in a terminal state before protected measurement begins.
After that writer barrier, global gates that read one checkout's tree/index run serially on that
same tree: no same-tree global gate overlaps a writer or another global gate. Their exact ordered
logs remain evidence; an economy runner still cannot own their meaning or final verdict.

Every generated worker prompt's mechanical envelope carries this exact sentence verbatim:

```text
a CLEAN tree whose HEAD is an ANCESTOR of the expected base runs git merge --ff-only <base> and PROCEEDS; only a divergent or dirty tree stops.
```

## Step 1 — detect the runtime

Inspect what this session actually exposes, in this order:

1. **Every call that launches a sub-agent** — not "the agent API": a session may expose several,
   with different parameter sets. Enumerate them and record, per call, whether it accepts a
   **workspace-isolation** parameter, a **per-agent model** selector, and a **per-agent
   reasoning-effort** selector, plus the values each accepts right now. The choice of call is itself
   a tier-resolution lever: the weaker call silently drops a coordinate from every tier in the
   guide execution wave, and a finer one may charge for the control it adds — an explicit user opt-in, a different
   execution model, a different failure mode — a cost to state and weigh, never to avoid silently.
   Claude Code today exposes two: `Agent` — per-agent `model` and workspace isolation, **no**
   `effort` — and `Workflow` — per-agent `model` **and** `effort`, plus deterministic
   orchestration, gated on an explicit user opt-in to multi-agent orchestration. Verify both against
   the live session, not against this sentence; parameter sets change without notice. One call is
   the common case and answers all of this in a line.
2. **The install path this skill was loaded from** — `~/.claude/skills/…` or `~/.codex/skills/…`.
   Corroborating evidence only; a symlinked skill can be read from either.
3. **The repository's entry file** is not a runtime signal here. This toolkit ships both `CLAUDE.md`
   and `AGENTS.md`, so their presence proves nothing about who is running.

If detection stays ambiguous after (1), **ask the user one question** and record the answer in the
implementation report. Never guess a capability — a wrong guess is discovered only after agents have
already written to the wrong place.

## Step 2 — map the reasoning tier

Cards carry `**Reasoning tier:** high | standard | economy`, never a model name. A tier resolves to
**two coordinates — a model and an effort — and both resolve per card**, because the calibration
table below specifies combinations, not models. Resolve them against the options the launch call
chosen in Step 1 offers **in this session**:

Every guide records `**Start profile:** default | promoted`, even with zero `standard` cards.
`promoted` starts every present or future standard card at the next ordered rung. Only a standard
card projects `**Starting profile:** promoted`; disagreement with the guide, use on another tier,
or inference from difficulty is invalid.

| Runtime | Where both coordinates are applied |
|---|---|
| Claude Code | the chosen launch call's per-agent model and reasoning-effort parameters, using the values that call accepts right now |
| Codex | the collaboration or agent API's per-agent model and reasoning-effort selectors, using the values they accept right now |
| any other | the equivalent per-agent selectors on its agent API |

A coordinate the chosen call cannot carry falls to the rules below, never to silence.

Rules:

- Enumerate the accepted values at run time; do not carry a list in this file.
- `high` maps to the strongest generally available option, `standard` to the default one.
- `economy` maps to a cheap-but-capable option and exists only for well-specified, tightly scoped
  work — exact DoD, ≤3 files, revert-checkable tests — where the guide's precision and independent
  verification carry the quality burden. Never use it for planning or verification cards; when
  uncertain, keep `standard`.
- A verification card resolves at a rung at least as strong as the final tier/profile/model/effort rung
  used to implement the card, and never at `economy`.
- A **mixed-tier agent** is a plan defect the planner is required not to emit (`impl-guide/SKILL.md`
  Step 4). A bundle a plan knowingly kept and said so runs at the strongest tier among its cards —
  the `max()` a bare tier range hides — and the implementation report names the cards that were
  uplifted and the guide-execution-wave boundary the split would have cost. This is the only home of that rule;
  planner and executor cite it.
- A mixed-start-profile agent is the same plan defect: one agent resolves to one tier/profile
  combination. Default and `promoted` standard cards are distinct pairs. With per-agent model and
  reasoning-effort selectors, those pairs use separate agents in the same guide execution wave.
  Only a call with one session-wide tier puts them in separate guide execution waves.
- **Choosing between launch calls is part of the mapping.** Where the session offers both a call
  that carries a per-agent effort behind an explicit user opt-in to multi-agent orchestration and
  one that does not: the turn already carries the opt-in → use the finer call and resolve effort per
  card; no opt-in and the plan spans **more than one tier** → **stop and ask** for it, naming
  exactly which cards resolve off-table without it; no opt-in and the guide execution wave is single-tier →
  proceed on the simpler call and **ask for nothing**, because nothing is lost. The opt-in is per
  turn and is never carried over from a previous guide execution wave. An active Review Cycle
  `run` directive explicitly authorizing bounded multi-agent orchestration is part of every driven
  turn and supplies that turn's opt-in. Merely emitting a condition in `plan-only` or standalone
  goal mode never does; a later explicit operator activation is a new run request and supplies the
  opt-in from that point.
- **A call that accepts a per-agent effort resolves the effort from the card's tier, exactly as it
  resolves the model.** Never a model picked per card against an effort picked per guide execution wave.
- **An inherited effort is a resolution decision, not a degradation.** Where the chosen call carries
  no effort parameter, the orchestrating session's own effort *becomes* the effort half of every
  agent it launches, and the orchestrator picks that session's effort. **That effort is a live
  value** — the one the session is actually running at, which the orchestrator reports and never
  infers from a configuration file: `~/.claude/settings.json` and its equivalents record a default,
  and the one measured resolution read `high` there while the session was running at `max`. Where
  the live value cannot be observed directly, **ask the operator** before launching (*Where a
  mapping is genuinely unknown*, below). **An operator answer that is not a value the chosen
  call's effort parameter accepts is not a resolution**: it is recorded verbatim and named
  explicitly as **off-scale**, the effort half then resolves to the strongest available option
  with the degradation stated — the same treatment an unmappable tier already gets — and the
  model half is resolved and named independently; an off-scale answer is never folded into the
  model half to make the row look resolved. Run the session at the effort the strongest tier in the
  plan requires; otherwise every agent at or above that tier resolves one coordinate below its
  calibrated combination while the report still lists a compliant-looking model. **A coordinate the
  chosen call cannot carry stays missing and is recorded; it never licenses substituting a different
  model to restore an on-table pair** — the within-row default and the collapse rule under
  *Advisory calibration* govern the model half. It applies only to models that accept an effort —
  one that rejects `effort` never acquires an implied value from this rule.
- **One session-wide effort is a constraint to check, not a default to accept.** Before launching,
  confirm its single value can express every tier in the guide execution wave; a single-tier guide
  execution wave needs no check.
  When it cannot, name which cards resolve off-table and to what — running off-table is an outcome
  the orchestrator states, not a failure that stops the guide execution wave.
- A tier that cannot be mapped **degrades to the strongest available option** and the degradation is
  recorded in the implementation report. A missing tier never fails the guide execution wave.
- **A card that fails is re-attempted one calibrated rung up, once.** `economy` advances to
  `standard/default`; `standard/default` uses a same-tier promoted rung when the advisory declares
  one, otherwise `high`; `standard/promoted` advances to `high`; and `high` uses its within-row
  alternative when one exists. One step per card per guide execution wave, never a retry loop: a card that fails at
  the top stays `failed` and is reported exactly as today. A verification card's ladder starts at
  its final implementation rung (the verification-card rule above). The ladder answers
  *difficulty* only — a failure caused by a plan defect (a missing dependency, a wrong path) goes
  back to the guide, not up a tier. The implementation report names the failed attempt, the step
  taken, and the failure as the escalation reason in its `Reasoning tier applied` field.
- Where a mapping is genuinely unknown, resolve it at run time or ask. Do not invent a capability
  this repository cannot verify.

Capability requirements work the same way. `**Requires:** isolated workspace` means the card's files
would otherwise be written by two agents at once; if the runtime cannot provide isolation, satisfy the
requirement with the shared-directory path below or move the card into its own guide execution wave — do not ignore it.

## Advisory calibration (measured 2026-08-03; Codex route amended 2026-08-15)

The mapping rules above stay model-name-free; this table is the one deliberate exception — dated
advisory calibration for the two families this toolkit runs on today. The runtime's enumerated
values always win: consult the table only after Step 2 has listed what the session actually
accepts, pick the strongest available match, and record any degradation in the implementation
report (the existing rule). Revisit the table when either vendor ships a new family.

| Tier | Claude family ($/MTok in/out) | GPT-5.6 family ($/MTok in/out) |
|---|---|---|
| `high` | Opus 5 at `xhigh` ($5/$25) or Fable 5 at `xhigh`/`high` ($10/$50) | Sol at its strongest accepted effort (active 2026-08-15 Codex API: `ultra`; $5/$30) |
| `standard` | Sonnet 5 at `xhigh` (`default`; $3/$15) → Opus 5 at `medium` (`promoted`) | Luna at its strongest accepted effort (`default`) → Terra at its strongest accepted effort (`promoted`) |
| `economy` | Haiku 4.5 ($1/$5) — **no `effort` parameter; sending one errors** — or Sonnet 5 at `low` | Luna at `xhigh`/`medium` |

- Both `standard` arrows are ordered, never alternatives. Claude: default Sonnet 5 `xhigh` → sole
  retry Opus 5 `medium`; promoted starts on Opus 5 `medium` → sole retry high/Opus 5 `xhigh`.
  Codex: default Luna → sole retry Terra; promoted starts on Terra → sole retry high/Sol.
- The active Codex collaboration API on 2026-08-15 exposed Luna through `max` and Terra/Sol through
  `ultra`. Enumerate again before launch: operator shorthand such as “ultra” means the strongest
  accepted profile, not permission to send a literal value the selected model rejects. Record the
  actual effort token used.
- A runtime exposing neither family follows the generic rule unchanged: strongest available option,
  degradation recorded.
- **Within a row, the first-listed combination is the default unless an ordered promoted rung is
  shown.** Pick another alternative only for a named reason and record it with the resolved
  combination. A prior `failed` attempt is evidence, not prediction: it selects the next calibrated
  rung described above. At `high`, that buys `Fable 5 xhigh/high` over `Opus 5 xhigh`; for Sol it
  buys the strongest accepted effort only when the initial call was constrained below it. A Sol
  call already at the strongest accepted effort is the top and has no retry rung. The only other route to either high-row
  alternative is a card that is genuinely architectural or structurally unusual, or that carries
  complexity a careful reading cannot dissolve — redesigning a guard or a lifecycle contract is the
  worked example; being important, being depended on, or verifying someone else's work is not. A
  reason that matches most of a guide execution wave's cards is evidence the reason is too loose,
  not that the guide execution wave is hard: record that and re-measure the wording. No named
  reason or profile → first-listed.
- **A launch call with a model selector but no effort selector** collapses each combination to its
  model. Step 2 governs the effort half; the default/profile/failure ladder still selects the model,
  and the missing effort is reported rather than silently repaired.

## Step 3 — choose the workspace mode

| Runtime provides | Mode | Who commits |
|---|---|---|
| parallel agents **and** workspace isolation | isolated workspace | each agent, then the orchestrator merges |
| parallel agents, no isolation | shared working directory | the orchestrator only |
| no parallel agents | single-agent sequential | the single agent |

**Never fake isolation.** An agent told it is isolated will commit, tag, reset, and clean — in a
shared tree that destroys the other agents' work. State the real mode in every agent prompt, and
record the mode used in the implementation report.

The mode decision binds every parallel dispatch, verification included. A verification's mandated
staged re-run makes that checkout's index its measurement state, so two `/impl-verify` agents never
share one checkout: give each an isolated workspace or run them sequentially. State that choice in
the dispatch brief.

A launched agent inherits none of the orchestrator's environment knowledge. Its brief carries how
to resolve the required toolchain on `PATH`, each mandated gate's measured wall clock, and any
explicit command bound needed above the harness default; otherwise the agent re-derives those facts
before running a gate. A bound-kill is not a gate failure.

## Isolated workspace

Each agent gets its own checkout, so agents may share file scope. That worktree is provisioned from
a possibly stale ref — measured at 30 of 54 agents in one session — so reading its own HEAD and
performing the clean-ancestor fast-forward is the normal first step, not an exception. The worktree
does not exist before launch, so it has no pre-launch workspace check.

Every agent prompt must carry the `## Mandatory HEAD precondition` block below and this isolated
setup/commit rule:

> A fresh worktree materializes tracked files only. Gitignored build inputs such as `node_modules`,
> virtualenvs, and caches do not come with it. The launch brief names the project's own install
> command; an install failure is a reported blocker. Never copy or symlink those directories from
> the source checkout.
>
> You are running in an isolated git worktree. When all your work is done you MUST commit it with
> `feat: {workstream summary} [{card IDs}]`. Then:
> 1. `git status` — the tree must be clean; if a hook rejected the commit, fix and retry.
> 2. `git rev-parse HEAD` — note the hash.
> 3. `git tag impl-save/{workstream-letter} HEAD` — worktree cleanup deletes branches but not tags,
>    so this is what keeps the commit reachable.
> 4. Report the hash under `Commit:`. Never report a hash while `git status` is dirty.

On finish, timeout, or crash recover in order: tag `git tag -l "impl-save/*"` (survives cleanup),
a hash `git cat-file -t <hash>`, branch `git log <branch> --oneline`, then directory; otherwise
declare loss/reimplement.

Merge with `git cherry-pick impl-save/A` (or hash); resolve conflicts in card scope before the next
merge. After the wave run the full suite, commit `chore: merge guide-execution-wave {N} [{card IDs}]`,
then delete tags. Before the next wave, sweep leftover tags: confirm each is merged or superseded,
then delete it. Report loss promptly with agent, workstream, cards, recovery, and wasted duration.

Never wait for the merge phase. The wave commit remains mandatory before the next guide execution wave starts.

## Shared working directory

The safe path for a runtime without isolation. It is **first-class, not degraded**: it front-loads
the same file-ownership discipline that makes an isolated guide execution wave mergeable at all.

1. **Declare disjoint ownership before launch.** Every agent receives an explicit list of the files
   it owns. No path appears in two lists — checked by `tools/launch_preconditions.py`. Cards whose
   scopes cannot be split go to the same agent or to different guide execution waves.
2. **Ownership is a hard boundary.** Each agent prompt states its list and forbids creating or
   modifying anything outside it, including tests and docs it would otherwise be tempted to fix.
3. **Shared files stay with the orchestrator** — `version.txt`, `CHANGELOG.md`, `CLAUDE.md`,
   `AGENTS.md`, and anything else no single card owns.
4. **Agents do not commit, stash, checkout, branch, or reset.** They edit their own files, run only
   the checks scoped to their own work, and report.
5. **The orchestrator integrates serially** in a stated order, running the gates between
   integrations, and makes every commit.

## Single-agent sequential fallback

A runtime with no agent API still executes the guide: one agent takes the workstreams in dependency
order, one card at a time. The implementation report must say the guide execution wave ran sequentially, so a later
reviewer does not read the absent parallelism as lost work.

It covers **implementation waves only**. It never covers `/impl-verify`, `/outcome-review`, or
`/redo-code-review`: each of those is an independent measurement executed by a launched
no-history agent, and where the runtime exposes no such executor the run ends `BLOCKED` rather
than measuring inline.

## Mandatory HEAD precondition

The expected base is common to every mode; when its workspace can be checked differs by mode.
Inside an isolated worktree the sandbox refuses command substitution (`$(…)`) and Git's
directory-redirection flag (`-C`), so every command handed to an agent is plain and single-purpose.

1. **Before launching work in any mode**, the orchestrator obtains the
   **expected base commit** as the verbatim stdout of `git rev-parse HEAD` in that dispatching turn,
   pastes it without re-typing or expanding an abbreviation, and proves it resolves with
   `git cat-file -e <expected base>^{commit}`. Bare `git rev-parse --verify <40-hex>` is not proof:
   it exits 0 and echoes a well-formed SHA even when that object does not exist. The resolution
   command may print Git's failure diagnostic; its exit status is authoritative.
2. For shared-directory or sequential work, the orchestrator verifies the existing workspace
   before launch. For isolated work, no agent workspace exists until launch; the agent's first
   action there is plain `git rev-parse HEAD`, run inside and reporting its own workspace rather
   than the shared checkout. `tools/launch_preconditions.py` enforces the existing-workspace path.
3. On a mismatch, run `git status --porcelain`; only an empty result is **clean**. Then run
   `git merge-base --is-ancestor HEAD <expected base>`; when it succeeds, run
   `git merge --ff-only <expected base>`, report the new HEAD, and proceed. A **divergent or dirty**
   tree **stops** until its base is resolved and **never** recovers automatically. These are wrapped
   continuations of this one recovery step, not shell substitution or sub-steps.

Why mandatory, not just detected: in the 2026-08-02 attempt two of three agents sat at
`8c86eae` — a lineage-era commit missing the guide and `references/finding_guard.py` — and noticed
only because they looked. On 2026-08-17 it recurred: detection fired, yet three of four workstreams
still wasted 547,175 subagent tokens because the procedure only said "stop"; the fourth fast-forwarded
a clean tree and finished. A stale base produces plausible work against the wrong code.

## What the implementation report and verification report must record

- the detected runtime, and how it was detected (or that the user was asked);
- which sub-agent launch call was used, and why, when the session offered more than one;
- the workspace mode actually used;
- the tier applied per workstream, resolved to a **named model and a named effort**, and whether
  that effort was per-agent or inherited — never the word "inherited" alone;
- any tier that degraded, any card that resolved off-table, and the cards uplifted by a
  knowingly-kept mixed bundle, each with what it resolved to;
- the HEAD each agent reported, and any mismatch and its resolution;
- a verification report additionally records the final implementing rung it read from the
  implementation report — tier, start profile, named model, and named effort — with `not stated`
  for each missing component; an unreadable rung is an abstention, not a failure.
