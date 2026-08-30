# plumbrule

## Purpose

This repository is a 29-skill, review-driven toolkit for Claude Code and Codex. Review state is
plain Markdown linked by exact paths and stable IDs. A checker reading Markdown with an implementation of
CommonMark (`markdown-it-py`, a runtime dependency) derives the graph
in memory and rejects silent loss; there is no persisted graph, event store, sidecar, or receipt.

## Structure

```text
{skill}/
  SKILL.md
  references -> ../references
references/                    shared and on-demand procedures
references/finding_guard.py    in-memory lifecycle derivation and integrity gate
references/runtime-execution.md  runtime adapter: tier mapping, workspace mode, HEAD precondition
docs/audits/                   versioned reports
docs/impl-guides/              guides, implementation and verification reports
docs/learnings/                evidence-only session retrospectives; outside the lifecycle graph
design-prototype/tools/        executable prototype pipeline
design-prototype/templates/    reusable prototype assets
brain-memory/setup/            portable memory bootstrap
tools/skill_payload_budget.py  raw invocation-size gate
version.txt                    single semver source
```

Every skill directory must have the `references -> ../references` symlink. Run `./install.sh`
after adding or renaming a skill.

## Lifecycle

`references/review-lifecycle.md` is the only shared state contract:

1. A review report owns stable finding IDs.
2. A guide cites exact report paths and finding IDs.
3. An implementation report cites the guide, card IDs, result commit, tests, and deviations.
4. A verification report independently records one outcome per card.
5. Only verification may say resolved.

A finding fixed by a direct commit fits neither closure the toolkit had: `rejected` states the
operator decided against work that was in fact done, and `discharged` needs exactly two card refs a
cardless repair has none of. Measured in `szallasappsource` as `IV-04` — three correctly-fixed
findings reported `unplanned … no guide` indefinitely, and the only escape was a retroactive guide
plus implementation report plus a third verification. `landed` is the third decision word for it,
authorized by the vocabulary clause that already said a new word "need[s] their own measured failure
first". Still two closures, not three. Its bar is what separates it from `rejected`: three mandatory
tail cells, a `Delivery commit` the checker **resolves** (`defaced` is seven hex characters, so
shape alone would let every cell be typed from memory), a `Read how` a third party re-runs, and a
`Value at decision` that `outcome-review` re-reads — which is what makes those cells structural
rather than a claim nobody checks. It is no exception to the planned-work rule, so it can never drop
planned work. Forbidding direct commits instead was weighed and rejected: the measured session fixed
a money-relevant defect minutes after the verification found it, and a rule correct behaviour breaks
within one turn is the wrong rule.

`finding_guard.py` checks that every emitted finding remains addressable, every downstream ref
resolves, every verification covers its guide, and committed artifacts are not rewritten. It builds
an in-memory graph and writes no state. Do not add a registry, event log, hidden Git refs, generated
manifest, or duplicate JSON without a measured failure this check cannot expose.

Closure is an optimistic union: `verified` closes a card even when another report assigns a worse
outcome, because the union has no ordering. Git supplies the missing temporal order, so a changed
report that downgrades a card an unchanged committed report marked `verified` must emit an `IV-nn`
finding row naming each downgraded card — that row, not a mutated outcome, carries the regression
forward as open work.

The union's other direction is the closure path for a card that was `partial` for a reason a later
round repaired: run `impl-verify` on the **original** guide a second time, re-measuring that card's
own DoD against the current tree. It writes a new minute-stamped report — never an edit of the
earlier one, and never a decision row, which `discharged` would not authorize for a card that can
still converge. Measured on the `…-1108` guide: `IMPL-3` and `IMPL-4` moved `partial` → `verified` on
re-measurement, closing `OP-01` and `OP-02`, and no `IV-nn` row was owed because an upgrade is not a
downgrade. Such a pass necessarily **reuses** the implementation report its predecessor consumed —
there is no newer one by construction — so the two-argument contract's "reusing the same
implementation report … is an operator gate" clause does not bite here; both the `…-1108` and
`…-0805` re-measurements did exactly that.

A direct target-IV replan may retain its originating OP only through the finite typed provenance
form in `references/review-cycle-phase-contract.py`: one dirty verification head, one IV, one active
original guide card, and that card's sole OP source. The direct head remains the only guide root;
there is no generic ancestry list, artifact discovery, or second lifecycle state store.

Every emitted finding carries an expected effect (`references/review-lifecycle.md`): the observable,
how to read it, and its value at emission. An inadmissible expected effect is a defect of the
finding, not the implementation, and `outcome-review` measures it without closing or mutating any
prior outcome.

A merge projection and a prototype implementation package are evidence/plan inputs, never effect
sources. A combined delivery keeps its exact ordered original report paths, reaches one clean common
verification-chain head, and only then conditionally measures each root in a fresh session. Any
emitted `EFF-nn` replaces only its own branch; `references/prototype-delivery-phase-machine.md` owns
that queue and its blocked gates, so no skill or package adds a second executor or state store.

## Skill map

| Group | Skill | Responsibility |
|---|---|---|
| unassigned | kickstart / learn-project | establish project structure and context |
| review | extended-code-review / redo-code-review / latest-changes-review | full, delta, and fast code review |
| review | pragmatic-review | subtractive review: whether a thing deserves to exist at all |
| experience | product-review | capability and roadmap gaps |
| experience | ux-review | operability, recovery, accessibility, responsive behavior |
| experience | conversion-review | funnel and revenue mechanics |
| experience | legal-review | regulatory exposure and counsel handoff |
| memory | vault-review | Obsidian-vault quality and bot root causes |
| design | design-prototype | clickable, brand-accurate prototype and editable `.fig` export |
| review | merge-reviews | presentation-only consolidation of explicit reports |
| review | open-threads | derived snapshot of work still open in text artifacts |
| delivery | operator-brief | author a reviewable specification, then promote it to one source report |
| delivery | impl-guide / start-impl / impl-verify | plan, implement, independently verify |
| delivery | outcome-review | verify that a closed finding's expected effect actually landed |
| delivery | review-cycle | orchestrate the bounded review-to-delivery cycle; explicit `plan-only` stops before implementation |
| delivery | progress-status | one read-only derived table locating a guide: wave, rounds, cards done of total |
| unassigned | toolkit-help / session-learnings | answer toolkit questions or capture an evidence-only session retrospective; neither starts delivery |
| delivery | guide-me | walk the operator through pending decisions and operator-side work, with consequences |
| delivery | ingest-learnings | derive learning decisions from Markdown and promote eligible entries through an ordinary source report |
| memory | session-wrap-up / brain-memory | preserve project and personal operational context |
| memory | handover | park unfinished work on a WIP branch and print the next session's prompt |
| memory | memory-curate | index, deduplicate and reconcile the vault's `AI/` folder, by proposal only |

Ownership boundaries matter: product asks whether a capability exists; UX whether it is understandable
and operable; conversion what it costs in a funnel; legal what exposure it creates; code review whether
the implementation is sound.

## Design prototype boundary

`design-prototype` is intentionally richer than the Markdown-only review skills. Preserve its
tools, templates, stakeholder-comment loop, HTML ↔ `.fig` pipeline, Node tests, coverage ratchet,
formatter, linter, and npm-audit policy. It is both a reviewable running artifact and technical
handoff: its canonical product contract generates implementation spec/behaviour tests; only a
validated `IMPLEMENTATION_READY` package enters `/impl-guide` for web/Flutter implementation.
The package is evidence, not production code or a lifecycle/effect source.

## Shared memory

`brain-memory` resolves its local vault only from
`${XDG_CONFIG_HOME:-~/.config}/brain-memory/config.json`. Read the vault's `AI/__manifest.md`,
`AI/Working-Agreement.md`, and `AI/Owner-Profile.md` when the task requires them. Durable outcomes
are consciously distilled, routed to their canonical source, and recorded once under `AI/Sessions/`.
Never write to `Drafts/`, `Quicknotes/`, or `Dashboards/`; `Bot/Inbox/` is deliberate dispatch.
Local vault availability never implies MCP/network health.

## Conventions

- Skill instructions and repository-facing artifacts are English. Product copy may use its product language.
- Read shared references before duplicating cross-skill rules.
- A skill citing `references/version-display.md` must name its display target on that citation —
  the reference requires it, and a Markdown soft wrap counts as one line. All 20 now do;
  `tests/test_skill_behaviour.py` sweeps every `SKILL.md` that cites the reference, so a skill
  added later is covered the moment it exists.
- Reports live in `docs/audits/`; plans and delivery evidence in `docs/impl-guides/`.
- Never overwrite an older report; increment its version.
- Commit new lifecycle artifacts after the lossless check, staging no unrelated work.
- Prefer an explicit artifact path. Discovery may suggest candidates but does not manufacture identity.
- A persisting finding gets a new identity in every audit version. A card addressing one cites every
  still-open recurrence as an additional `**Source:**` ref; enumerate them with `finding_guard.py open`.
- A repeatable artifact carries a minute stamp, never a day stamp — a same-day rerun would otherwise
  rewrite a committed artifact and deadlock against the immutability guard.
- Preserve user changes in a dirty worktree and avoid broad destructive Git commands.
- For large reviews or guide execution, follow the skill's explicit parallelization plan.
- Keep generated caches outside the repository when practical.
- Prune a `.claude/settings.json` allowlist entry once the file it names retires — the entry
  keeps granting execution to anything later planted at that path.
- Runtime task-class routes, authority/capability floors, live launch-coordinate resolution,
  profiles, workspace/recovery mechanics, retry rungs, and fail-closed fallback are owned solely by
  `references/runtime-execution.md`. Top-level entrypoints remain neutral pointers; live adapter
  enumeration wins, and no vendor/model/effort or retry matrix is duplicated here.
- A Review Cycle owns one stable Goal package: exact Goal doc, First guide, Parent cycle, severity
  floor, and Start profile. The first guide and every IV/EFF/full replacement guide plus its
  implementation and verification reports copy that identity; a parent plan need not pre-name
  future immutable guides. A second-generation mismatch blocks resume instead of discovering or
  minting another package. `references/goal-loop.md` owns the contract.
- Asked for the live session effort, the orchestrator can get back an answer the chosen call's
  effort parameter does not accept — a session-mode name rather than a point on the scale. That is
  **not a resolution**: record it verbatim, name it explicitly as off-scale, resolve the effort half
  to the strongest available option with the degradation stated, and resolve and name the model half
  independently. Never fold the off-scale answer into the model half to make the row look resolved,
  and never add a list of accepted effort values — `references/runtime-execution.md:51` carries none
  on purpose, because a stale list silently downgrades work. That file owns the branch.
- Mutation probes use `references/scratch_workspace.py`: one lazy detached worktree per explicit
  owner, a pinned full SHA, declared overlays, per-command `-c core.symlinks=true`, Git registry +
  typed lock reason only, exact cleanup/recovery, and a read-only bloat audit. The canonical
  operational boundary is `references/review-lifecycle.md#managed-mutation-probe-worktrees`; never
  retain a full-clone backend or modify shared Git administration from a probe child.
- An autonomous loop's termination contract has four required elements — `review-cycle/SKILL.md`
  is where the pattern first landed, and any future autonomous loop in this toolkit owes it too:
  the progress measure is the open **set** `finding_guard.py open` returns, not just its count,
  because a round can close as much work as it opens; a stall condition (K consecutive iterations
  with no ref leaving the open set) ends the loop rather than iterating on a set that will not
  move; a hard round bound stops it regardless; and an optional severity floor makes the loop
  reachable at all. "Until zero" is not the default terminator because it is unreachable by
  construction — measured: the 2140 round closed 13 cards and emitted 7 new findings.
- A CLI assertion that needs a patched `subprocess.run` uses the in-process harness
  `run_guard_in_process` in `tests/test_finding_guard.py`, not `run_guard`. `run_guard` launches the
  guard as a real subprocess, so a `patch.object(GUARD.subprocess, "run", …)` made in the test
  process never reaches it — an exit code under a wedged git can only be asserted in-process. Both
  shapes stay: `run_guard` remains right wherever a real subprocess is what is being tested. The
  harness patches `sys.argv` and redirects stderr/stdout through context managers so no state leaks
  into the next test; `wedged_git("diff", …)` is the companion that times out only named git
  subcommands and passes every other call through.
- A gate whose input includes the round's own artifacts is measured with those artifacts staged,
  never only before they exist on disk: `tracked_markdown_records()` reads `git ls-files`, so an
  unstaged report is invisible to a content-level gate and a defect inside the report itself would
  ship uncaught. `start-impl/SKILL.md` and `impl-verify/SKILL.md` both state this at their report
  step — stage the report (`git add`) and run, once staged, the modules `grep -l
  tracked_markdown_records tests/*.py` names (skip `tests/contract_support.py`; `unittest discover`
  can't collect it) — because `REPORT_ROLE_NAME` matches `-impl-report-` and `-verify-report-`
  alike, so both report kinds are equally a subject of `NamedModelInReportsTests`.
- Conditional whole-block reuse is owned by
  `references/protected-delivery-evidence.md#whole-block-evidence-reuse`: it binds exact subject
  digests, runtime/tool/environment, terminal writers, producer route/authority and separate
  execution/verdict ownership. Missing or partial evidence reruns the full block; it creates no
  cache, registry, or second state store. Each report still owns its staged reader.
  Verification dispatch follows `references/runtime-execution.md` Step 3: real runtime isolation or
  serialization, never a probe checkout.
- Durable full evidence and compact chat projection are owned by
  `references/review-lifecycle.md#durable-evidence-and-compact-projection`; protected terminal
  ordering and frozen v1 attestation are owned by
  `references/prototype-delivery-phase-machine.md#frozen-v1-terminal-attestation` and its executable
  oracle. A projection never becomes lifecycle authority.
- **All Node gates rerun fully.** The `### Node gate carry-forward` split and its
  `tools/node_gate_evidence.py` harness were retired together by the cutover's decision D6; the
  heading no longer exists and nothing carries a prior Node result forward. Node falls under
  `references/protected-delivery-evidence.md#whole-block-evidence-reuse`, whose live-input rule
  reruns the block, plus `start-impl`'s "Run the **full tier**". The Python whole-tree rule is
  unchanged.

## Quality gates

```bash
# One process per test module, each its own coverage run --branch, combined into one dataset.
# Node 22 must be on PATH: this suite shells out to node and refuses any other major.
python3 tools/concurrent_test_run.py
python3 -m coverage report --include='references/finding_guard.py' --fail-under=91
python3 -m coverage report --include='tools/*' --fail-under=83
python3 -m coverage report --include='references/scratch_workspace.py' --fail-under=83
python3 -m coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85
python3 -m coverage report --include='references/learning_report_guard.py' --fail-under=95
python3 references/finding_guard.py check --root . --base HEAD
python3 tools/skill_payload_budget.py
python3 -m ruff format --check .
python3 -m ruff check .
python3 -m mypy
git ls-files -z -- '*.sh' | xargs -0 --no-run-if-empty shellcheck --severity=error
cd design-prototype/tools
npm ci
npm_audit_evidence_dir="$(mktemp -d)"
NPM_AUDIT_RAW="${npm_audit_evidence_dir}/audit.raw.json"
NPM_AUDIT_STDERR="${npm_audit_evidence_dir}/audit.stderr.log"
NPM_AUDIT_STATUS="${npm_audit_evidence_dir}/audit.status"
NPM_AUDIT_NORMALIZED="${npm_audit_evidence_dir}/audit.normalized.json"
set +e
npm audit --json > "$NPM_AUDIT_RAW" 2> "$NPM_AUDIT_STDERR"
npm_audit_status=$?
set -e
printf '%d\n' "$npm_audit_status" > "$NPM_AUDIT_STATUS"
node quality/check-npm-audit.js "$NPM_AUDIT_RAW" \
  --stderr "$NPM_AUDIT_STDERR" \
  --exit-status "$NPM_AUDIT_STATUS" \
  --normalized-output "$NPM_AUDIT_NORMALIZED"
# On Node 22 this command spawns a nested full-suite coverage run bounded at 300000 ms; every other major skips it.
npm run test
# Node.js 22 must be selected on PATH for comparable native coverage.
npm run test:coverage
npm run format:check
npm run lint
```

This block answers whether a line executed, never whether anything would notice if it stopped
working: every floor above is scoped to a source path, so a dead assertion inside a test body moves
none of them and a green run does not prove the assertion is alive.

`SKILL.md` target: 33,000 bytes, raised from 30,000 by `IMPL-28` with the measurement that
justified it recorded beside `TARGET_BYTES`. Hard cap: 50,000 bytes, no waivers. The target's reviewed
exemptions are recorded with their measurement and reason in `tools/skill_payload_budget.py`
(`TARGET_EXEMPTIONS`) — that file, not this paragraph, is the source of truth for which skills are
exempt and their current byte counts. `design-prototype/SKILL.md`'s scaffold/complete routes,
stakeholder loop, refresh workflow and use-case sections are pinned inside named phase sections
by two phase-scoped contract-test suites, so its over-target mass cannot move to on-demand
references. The tool fails when a recorded exemption goes stale. Multi-area checklist detail
belongs in contiguous on-demand `references/{skill}-areas-{NN}-{NN}.md` files.

- **An expected-effect observable can be invalidated by a *sibling card in its own package*.**
  The git-fan-out counting recipe says "put that directory first on `PATH`"; after the same round's
  entry-point card made `tests/__init__.py` prepend its own shim, the recorded recipe measured
  **0** — a non-measurement that reads like a spectacular success. `inherited_git_shim()` yields
  only to a leading directory whose basename starts `plumbrule-suite-git-` and whose `git` is an
  executable **symlink**, with nothing else inside it; put the counting log outside the directory.
  Check sibling cards, not just the fix under test, before trusting a recorded reading.
- **`"review": {` appears in several dicts in `tests/test_skill_behaviour.py`.** A regex that walks
  from `"<family>": {` to the next `    },` will hit `B0_CONTEXT_REMEASUREMENT_HISTORY` first and
  silently rewrite recorded history. Slice the one constant you mean by index before substituting.
  Measured: an integrator did exactly this and
  `test_retained_b0_b2_history_rejects_coordinated_predecessor_rewrite` plus six siblings caught it
  within one run — the guard works, but it is cheaper to scope the edit.

## Current state

- Version: `12.0.1`.
- **The V3 optimization work is cut over: every candidate mechanic is now the executed default or
  is deleted, and no third state remains.** The `candidate-*` census in `references/*.py` +
  `tools/*.py` reads `0` (from 9); the three shadow tools and their three test modules are gone
  along with `role_d2_integration.py` and the admission-fixtures module (17,332 lines); five routes
  cut over by deleting their control, `candidate-memoized-v3` and `candidate-node-reuse-v3` were
  deleted on measurement, and `candidate-compact-transport-v3` was repaired, measured and deleted —
  its packet carried 9,174 B to transport 2,076 B of originals, 4.42x the material. The non-route
  refusal reason no longer wears the prefix. Mandatory per-invocation context fell with it: `review`
  139,252 -> 110,112 B and `delivery` 149,190 -> 122,168 B, with both ceilings **lowered** (154,000
  -> 124,000 and 165,000 -> 137,000) — legal only because the derivation that made the ceiling an
  equality was deleted first. `references/optimization-shadow-contract.md` holds what survived, cited
  conditionally and on no mandatory path, pinned by membership-shape assertions so a relocation
  cannot be replaced by a reclassification.
- The published Python gate starts through `tools/concurrent_test_run.py`: one process per test
  module, each its own `coverage run --branch` writing a shard named after that module, unioned by
  `coverage combine` before the four floors read it. A module that produces **no** shard is a
  refusal naming it, never a lower floor — an anonymous lost worker under-reports exactly the
  modules it covered and is indistinguishable from a real regression, which is why the shards carry
  module names instead of `--parallel-mode`'s random suffixes. The `skipped` count `coverage
  combine` prints is duplicate-hash elision (`DataFileClassifier.classify`), not loss. Measured
  back to back on the delivered tree, Node 22, nothing else running: serial `unittest discover`
  400.08 s, the runner 140.78 s (2.84x), both `Ran 1667 tests` green, all four floors exit 0 from
  the combined dataset. The 2,162 s the plan was written against belongs to `1172a18` —
  `IMPL-01`..`IMPL-08` of this same package had already cut the serial run to ~400 s before the
  runner existed, so 2.84x is on top of that and not on top of 2,162 s.
- The checkout estimator **bounds** what changes materialized size instead of refusing it, for every
  shape it currently reads — no shape is turned away by name any more. A declared checkout filter is not
  bounded but **removed**: the estimate names the drivers every materializing command neutralizes,
  and the raw blob it then measures is exact rather than a worst case. `core.sparseCheckout` is
  **admitted**: the full-tree estimate stays a truthful upper bound even when the real checkout
  materializes only a cone of it, and `ScratchWorkspace._assert_required_paths_materialized` is what
  actually flags a sparse checkout's real risk — a probe input that never lands on disk — *after*
  allocation, not the estimator refusing before it.

### Checkout estimator dispositions

One claim per shape production reads, derived by AST and floored at 8 by
`tests/test_binding_behaviour_claim_contract.py`, which classifies each differentially against a
control repository rather than trusting this list — never edit these words without re-running that
guard.

- `filter`: neutralized
- `text`: bounded
- `eol`: bounded
- `working-tree-encoding`: bounded
- `ident`: bounded
- `core.autocrlf`: bounded
- `core.eol`: bounded
- `core.sparseCheckout`: admitted

- `references/finding_guard.py`'s own Git calls now deny hooks and lazy fetch **structurally**
  rather than naming one execution surface at a time: every call carries a `core.hooksPath`
  override to the platform null device (reaching a submodule's hooks too, via
  `GIT_CONFIG_PARAMETERS`) plus `GIT_NO_LAZY_FETCH=1`, closing the hook and lazy-fetch classes
  regardless of which future Git version adds a new key to either. What configuration cannot close
  ends the run by name instead: a guarded path (`docs/audits/**`, `docs/impl-guides/**`) that
  carries a declared `filter` attribute, and a nested repository (a gitlink) under a guarded tree.
- The managed probe child prepends a child-local directory holding **only** a `git` symlink, never
  the whole developer `bin`. Prepending that directory shadowed the operator's `python3` with
  Xcode's 3.9 and turned every documented `python3 -m unittest …` probe into
  `refused / baseline-uncollected` — an error naming the probe author rather than the host. If a
  probe refuses for a reason that sounds like the author's fault, check what the child's `PATH`
  resolves first.
- `ScratchWorkspace.run()`'s bound now reaches the whole process group the probe child starts, not
  only its direct pid: on expiry it signals the group SIGTERM, waits
  `CHILD_TERMINATION_GRACE_SECONDS`, then SIGKILL, and reaps with a bounded drain before `close()`
  runs. A `close()` failure on that path is chained into the raised error instead of being
  swallowed, so a stranded lease is never reported as a cleanly enforced bound.
- The nested `npm run test:coverage` that `npm run test` spawns on Node 22 now carries a named
  `COVERAGE_PACKAGE_BUDGET_MS` (300000 ms) bound; on expiry its whole process group is killed and
  the failure names the budget and the kill rather than a bare `spawnSync npm ETIMEDOUT`.
- The managed child boundary is **macOS-only** and says so in `references/review-lifecycle.md`,
  `start-impl` and `impl-verify`. Off Darwin the route refuses before allocation and the card records
  that refusal; the entrypoint contract suite carries a platform guard so a Linux run skips rather
  than failing eight assertions for the wrong reason.
- `design-prototype`'s refresh template **publishes**; it never pushes. One chain, two jobs,
  `contents: read` / `pages: write` / `id-token: write`, an explicit package include list, and the
  `.fig` inside the package. The three "loop guards" the skill used to tell operators to keep intact
  guard the workflow against re-triggering *itself* and never reached the Pages build — which is why
  one push published twice for as long as that template shipped. `tests/test_prototype_refresh_workflow_contract.py`
  parses the YAML and is the first test that ever read it; migration for an existing prototype needs
  a **repository setting** change (Pages source → GitHub Actions) that no file in the prototype can
  carry, which is what makes 7.0.0 breaking.
- 29 discovered skills; review areas: code 24, UX 18, conversion 28, legal 24, pragmatic 9. Review state is
  Markdown-authoritative; `finding_guard.py` derives its graph and Git retains history.
- New Codex hooks require manual trust; MCP DNS/Tailscale/SSH status is independent from local memory.
- Production gates preserve `npm audit` stdout, stderr, and exit-status evidence and fail closed on
  unavailable or invalid input; native coverage is a Node 22 measurement contract.
  `firebase-admin@^14` retains the `uuid ^11.1.1` override until `npm ls uuid` is clean without it;
  audit-policy exceptions remain reviewed and empty by default.
- `references/review-lifecycle.md` owns decision-row closure and expected-effect/outcome rules.
- Managed mutation probes use one detached, exact-SHA Git worktree per typed owner, not clones:
  registry/lock evidence drives conservative stale recovery and read-only audit, while foreign
  roots and legacy temporary paths remain untouched.
- The invocation-interface gate is **open** and its bootstrap scaffolding is retired. Its own
  written condition — `merged-review-v2-impl-guide-20260808-1514.md#IMPL-02` and `#IMPL-03`
  independently `verified`, plus `tests.test_review_cycle_phase_contract` green — was met on
  2026-08-08 and went unnoticed for four days while five files still named the closed arm as active.
  A gate that retires itself is only retired when someone runs its condition; check one before
  arguing about what it enforces. `/start-impl {guide} {repair IDs} {verify report}` and
  `/impl-verify {guide} {impl report}` are the invocations, and `plan_*_invocation` emits no prelude
  when the gate is open — the path is an argument a validator reads, not a line a caller prints.
- `finding_guard.py open` prints `Emitted` and `Severity` columns plus an oldest/newest line.
  Severity is read from each table's **own header** (an `OP-nn` table heads it `Sev` at index 1, an
  `IV-nn` table `Severity` at index 2) and carried verbatim, never ordered. The date comes from the
  report's own minute stamp — no clock, no mtime, no Git call — so the same tree prints the same
  table on any day. It closes and expires nothing: an age- or severity-based auto-close still needs
  its own measured failure, and this is the display that would make one visible.
- A `rejected`/`landed` row conflicting with a planned card is now **stripped** from
  `artifact.decisions`, not merely errored. The comment on the discharge path below it already
  stated that rule ("a refusal never doubles as the closure it refuses"); the plain conflict path
  did not apply it. Latent rather than live — both CLI paths fail closed on the error — but fixed.
- `references/design-prototype-review-pages.md` owns review chrome and comment-loop documentation;
  reviewer-facing chrome is English. Configured reviewer domains render into Firestore rules
  (exact DNS-domain matching); exact verified owner identity alone may delete. Screen-comment
  controls mount only through `protoTools`' closed panel capability; its generation-bound layer
  prevents stale init/listeners and mobile panel overlap.
- Open review backlog lives in the graph, not here — `finding_guard.py check` prints the open
  count on every run; `open` lists the exact refs.
- `tests/test_foreign_repo_gate.py` is the end-to-end guard for an external repository; extend it
  when a finding concerns what a target repository encounters.
- Lifecycle identity has one reader-visible representation: CommonMark first identifies quoted
  blocks, then `_reader_visible` masks HTML comments and strikethrough without moving source-line
  positions. Every identity parser and naming-cell residue consumes it; never add a separate
  comment/strike stripper at one call site.
- A preview command read from either `prototype.json` or `package.json` is project-supplied
  execution. Containment and a pinned Node executable narrow the manifest route but do not replace
  per-invocation opt-in (`--allow-package-scripts` or `REFRESH_ALLOW_PACKAGE_SCRIPTS`); the single
  refresh execution site enforces the marker on both plans.
- `test_ci_runs_the_lossless_guard` derives the named workflow step and fail-closed extracts each
  physical `base=` assignment without executing shell text. Keep the four approved values together
  with mutation cases; a new shell form must be rejected, not ignored by a narrower regular expression.
- **CI is red on every push and has been since at least 2026-08-07** (v7.1.1, v7.2.0, v7.3.0,
  v8.0.0, v9.0.0, v11.0.0). Re-measured 2026-08-25 (`docs/audits/code-review-report-v15.md#CR-01`):
  0 of the newest 20 runs succeeded, latest `2026-08-25T17:32:48Z`. The workflow **file** is
  eliminated as the cause — it parses cleanly under `yaml.safe_load` (`name: tests`, 2 jobs) and its
  record is `state: active`. Every recorded `tests.yml` run concludes `failure` in the same second it
  started, with jobs `total_count: 0` and the check suite's `latest_check_runs_count: 0`;
  check-runs for HEAD is 0. Workflow-scoped, 0 of the newest 40 `tests.yml` runs concluded
  success. **Actions billing on this private repo is a still-unconfirmed hypothesis, not a
  measured cause.** Confirming it needs `gh api /users/mkoslacz/settings/billing/actions`, which
  returns `404` with `needs the "user" scope` under the active token's `gist, read:org, repo,
  workflow` scopes; unblocking it needs an operator running `gh auth refresh -h github.com -s
  user`, which has not been run. What the current token DOES reach: Actions is `enabled: true`
  with `allowed_actions: all`, the workflow's own record is `state: active` (so neither Actions
  nor the workflow is disabled), and `Dependabot Updates` concludes `success` on this same repo
  while every `tests.yml` run concludes `failure`. The `tests.yml` workflow record's `name` is its
  own path (`.github/workflows/tests.yml`) even though the file declares `name: tests`, while
  `Dependabot Updates`'s record carries a real name — evidence GitHub has never parsed this
  workflow's `name:` at all. Re-read CI with the workflow-scoped `gh api
  repos/:owner/:repo/actions/workflows/tests.yml/runs`, never the whole-account `gh run list
  --limit 40 --json conclusion` — that command counts `Dependabot Updates` successes alongside
  `tests.yml` failures and reads 6 successes when `tests.yml` itself has 0. **Green local gates
  therefore do not imply green CI**; run the documented block locally before trusting a merge.
- Medium debt: split `design-prototype/tools/comments.js` (1,622 LOC) and
  `design-prototype/templates/proto-comments.js` (1,903 LOC, the larger of the two); the project
  allowlist is constrained and tested.

## Gotchas

- A verdict or finding table a skill writes into a target project's `docs/audits/` either mints a
  permanently open finding with a Handoff or is an INACTIVE artifact without one; write claim
  verdicts under `docs/context/` instead. [OP-04]
- Long chained report names exhaust filesystem component limits; after several re-plans start from
  a short `operator-findings` report and guard the longest component.
- Under PEP 668, use a dedicated venv with `markdown-it-py` rather than global pip or
  `--break-system-packages`.
- `## Finding decisions` belongs only in `docs/audits/`; the parser refuses it elsewhere.
- Moving the repository leaves installed symlinks dangling; rerun `./install.sh` — it replaces
  dangling links regardless of origin and still refuses foreign links that resolve.
- `install.sh` is idempotent and does not replace foreign same-named links that resolve.
- In a Git worktree `check` defaults to `HEAD`; outside Git it warns, while a Git timeout is an
  error. `open` stays a base-free derivation.
- Git status and diff paths are read as `-z` NUL records. Reverting to line splitting silently
  reintroduces bogus keys for renames and for any path with a space or non-ASCII character — a
  Polish report filename was the measured case, and the miss is silent, not an error.
- Materialize tracked symlinks in managed worktrees with per-command `git -c core.symlinks=true`;
  never change shared Git config or use `core.symlinks=false` as a reason to retain clone ownership.
- Every non-test `.js` on disk under `design-prototype/` needs a floor entry in
  `executable-quality-baseline.json` — the coverage checker fails `INVENTORY_UNFLOORED` otherwise.
  The only exclusions are one named list in `check-node-coverage.js` (config, `node_modules/`,
  `test/**`), matched at any depth so the same three entries cover `tools/` and `templates/`
  alike. The root is the exported `INVENTORY_ROOT`; import it rather than recomputing a root
  locally, which is how `run-node-coverage.js` silently narrowed the sweep back to `tools/`
  after IMPL-19 widened it.
- Comment message writes use Firestore server time, not client ISO strings: browser and Admin
  writers must use `serverTimestamp()`, and emulator fixtures that create a message must update
  the parent thread's `updatedAt` in the same batch. The rules compare both fields to
  `request.time`; a standalone message fixture is therefore expected to fail.
- The Python contract gate derives the exact `optional-dependencies.dev` pins and reports host
  drift as `DEV_DEPENDENCY_MISMATCH` (or skips with `DEV_DEPENDENCY_MISSING`). Run it in the
  project's pinned venv rather than treating a green system package set as evidence.
- Ruff's root docs exclusion is `./docs`, not `/docs`.
- **An expected-effect observable must never be pinned to an absolute line range in a file the fix
  will edit.** Measured as `EFF-02` of the 2146 review: three rows used `sed -n <start>,<end>p` into
  `references/scratch_workspace.py`, the round's own edits moved the code, and two of the three then
  returned a value *byte-identical to the one recorded at emission* — while watching unrelated lines.
  That is a false negative indistinguishable from "the fix never landed", and `outcome-review` is
  where it surfaces, one round too late. Anchor on a symbol, a derived count, or an executable
  behaviour. The same round produced three other inadmissible shapes worth recognising: an observable
  reading a host property no repository change can move, one pinning a single spelling of a call
  rather than the behaviour, and one reading the very object its own recommendation forbids changing.
- A rule about what a **report says** needs an assertion that opens a report.
  `NamedModelInReportsTests` in `tests/test_report_content_contract.py` is the shape to copy: derive
  the subject set from `tracked_markdown_records()` (narrowed by report-role name shape *and* by
  carrying a real field bullet), exclude the pre-rule corpus by deriving ancestry against
  `TIER_RULE_COMMIT` rather than by listing paths — those reports are immutable, so an ungated sweep
  deadlocks with no legal repair — and make any already-committed waiver **self-invalidating**, so
  it fails the day its row becomes compliant. `POST_RULE_REPORT_FLOOR`, `POST_RULE_TIER_ROW_FLOOR`
  and `PRE_RULE_REPORT_FLOOR` are floors, not equalities, because the post-rule set grows every
  round; what a floor still catches is a parser that quietly stops matching. Four ways to defang
  this silently, all closed and all worth remembering: lower a floor, empty the exception dict, move
  the boundary commit (`PROBE-B1`/`-B2`/`-B3` are the recorded reverts), or leave a waiver prefix
  unconstrained — `"row": ""` satisfies `startswith` for every row, so `row` is now asserted
  non-blank and a prefix of exactly one row, checked over all rows.
- `latest-changes-review` skips context-only commits and reviews the current diff.
- Skills normally hand off rather than invoke one another, and exactly two exceptions exist.
  `review-cycle` is the sole bounded orchestrator: a target plus checkable outcomes defaults to
  `run`, invokes the planning/delivery/verification/outcome steps, and needs no second prompt; explicit `plan-only` builds the complete
  guide/Goal package and stops before `/start-impl`. Conversational `/impl-guide` and `review-cycle`
  `capability`/`direct-change` must first clear
  `references/operator-intake-research.md`; one English `OP-nn` report follows only after its
  material gates clear. `capability` needs reference evidence; `direct-change` does not. A
  `delivery_round` is an admitted `/start-impl` → fresh independent `/impl-verify`, never a guide,
  wave, phase, outcome, or `O(n)` observation; the phase machine enforces the plan-selected bound
  (default five attempts).
  The second exception orchestrates nothing: `session-wrap-up`'s Phase 3d calls `session-learnings`
  once, **terminally and unlooped**, when that skill is installed, and skips silently when it is
  not. It starts no cycle, drives no loop and returns to its own finalize step, which is why it
  needs no bound — a skill that can invoke a second time is an orchestrator and owes one.
- A missing finding in a later review is not evidence of resolution.
- A quick review with actionable findings must save them; clean quick reviews stay chat-only.
- `### IMPL-nn:` with a colon creates card identity, so only a guide may use it. A report that
  discusses a card writes `### IMPL-nn — …`; the colon form made the documented `impl-verify`
  template fail the check that same skill mandates. The template test now pins this both ways.
- A downgrade is `failed`, `partial`, or `blocked` and needs an `IV-nn` row that names the
  downgraded card in a cell that *is* that ref or ID by itself — any column, never a sentence
  containing it — on a row whose own ID carries the `IV-` prefix; the guard checks coverage per
  card, so an unrelated finding row does not lift it, and prose inside `## Findings` creates no
  identity and never counts. `not checked` is an abstention, not a contradiction, and is
  deliberately outside the rule.
- The skill payload budget caps one file; `tests/test_skill_behaviour.py` caps what one invocation
  actually costs. `conversion-review` passes the 30 KB per-file target and still reads ~100 KB per
  run through its area files — the per-invocation ceiling is the gate that sees that.
- Derive a contract guard's subject set and assert the invariant, never a literal count or a
  plural that the derived set can outgrow. A number in an assertion over computed subjects is a
  regression smell.
- **An agent that runs only the gates its card names misses the ones it broke.** Measured twice in
  one round: a card scoped to `design-prototype/templates/` reddened three Python contract tests and
  reported `blocked: none`, because it ran only the Node block; a card scoped to Python reddened a
  Node contract test, because the Node suite reads `design-prototype/SKILL.md`. The two suites read
  each other's files. An orchestrator gating a round with one language's block will commit the other
  language's breakage — which is what happened here at a round boundary, and cost a whole extra
  integration pass to find.
- Derive a regression guard from the invariant, then prove it with a non-inert revert probe:
  test both halves of a two-sided change; assert constants against the artifact; validate the
  fixture and payload; record the reddened **set difference**, not a raw count. The integrator,
  not the author, executes the probe.
- **A mandatory-path file's binding context-budget family is live-derived.** Pass the file being
  grown as the final argument; the command derives reached families from `invocation_files()` and
  their current maxima from `invocation_bytes()`, with no family or skill selected in advance:
  `python3 -c "import pathlib,sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_files,invocation_bytes,load_fixture;t=pathlib.Path(sys.argv[1]).resolve();f=load_fixture('families.json')['families'];b=load_fixture('context-budget.json')['families'];print(sorted((b[n]['ceiling_bytes']-max(invocation_bytes(s) for s in p['skills'] if t in invocation_files(s)),n) for n,p in f.items() if any(t in invocation_files(s) for s in p['skills']))[0])" references/review-lifecycle.md`
  Change only the final path for another file; re-run after every mandatory-path edit instead of
  trusting a recorded winner or rationale.
- The routing sweep thresholds on a **ratio** to the winner, so a new skill's description can push
  unrelated skills over 0.5 without any of their scores changing. A description that legitimately
  reuses one real token doubles that token's document frequency, halving every contribution from
  it; when the token was carrying the top scorer, the winner collapses and every runner-up's ratio
  rises on arithmetic alone. `outcome-review` keeping "fix" compressed the delivery roadmap brief
  from 1.0 to 0.567 and pulled four score-unchanged skills over threshold. The fix is a named
  `allowances` entry per skill, never a threshold change — and check whether a new claim is a real
  overlap or just this compression before rewording anything.
- A documented template that self-references its own report path needs a `TEMPLATE_SUBSTITUTIONS`
  entry in `tests/test_lightweight_contract.py`, or `DocumentedTemplateTests` materializes it to a
  fixed fixture path and every row reads as an effect claimed for another report's finding. The
  template must also carry one `## Expected effects` row per documented finding — `impl-verify`
  shipped three findings against one row and taught exactly the half-filled table the check exists
  to catch.
- Each prospective `impl-verify` IV `Read how` is self-contained: an exact command or named
  manual reader, plus the fresh fixture/root setup when needed. Its live-template contract is
  `ImplVerifyExpectedEffectReadHowContractTests`; never rewrite a committed historical report to
  manufacture that evidence.
- Never hardcode the vault's session-contract version. `doctor.sh` reads the contract and cutover
  from `AI/Sessions/__manifest.md`; a vault ahead of this repository warns and skips rather than
  failing, and pre-cutover notes are never validated against a contract written after them.
- `finding_guard` takes quoted regions only from markdown-it-py's CommonMark block tokens; it owns
  no fence grammar and has no fallback parser. Treat fence-shaped regressions as parser-oracle or
  consumer issues, then test the selected token types against the renderer.
- **A probe's command must be executable as written, and "it failed" is not evidence that it
  measured anything.** The runner now refuses a non-measurement on both sides —
  `baseline-uncollected:` when the run before the mutation never reached the tests,
  `probed-uncollected:` when the mutation is what collapsed it. Measured: five probes spelled
  `python3 -m unittest …` against an interpreter lacking `markdown_it`, so both runs reported one
  synthetic import failure, the difference was empty, and five non-measurements printed as
  `mismatch`. The probed half is the worse one and the half a reproduction-derived fix misses: only
  that side collapses, so the difference is non-empty and names `unittest.loader._FailedTest` as
  though it were an assertion. **The refusal only recognises how `unittest` announces a collapse** —
  a Node probe is still on you, and `node --test test/refresh/` (the directory form) dies with
  `MODULE_NOT_FOUND` identically with and without the mutation. Its correct verdict is `refused`.
  A Node probe cannot be validated by the runner at all, since predicted names must resolve under
  `tests/`; measure it by hand, check the baseline run first, and never hand-roll a driver — one
  reading `✖ test/refresh` as a *test name* reports a confident mismatch about its own parsing.
- **Trimming is the only failure branch left; re-flooring was deleted.** `on_failure` used to rank
  "move detail off the mandatory path" ahead of "record a new ceiling", and one round produced both
  answers within an hour. The second branch is gone: a ceiling is now an ordinary pinned constant,
  the equality that derived it from the measurement it bounds is deleted, and raising one is an
  operator gate. The history below is why the branch existed and why it went. An integrator's 670 B explanatory paragraph on
  `references/review-lifecycle.md` breached `memory` and was cut to 141 B — prose that could shrink
  without losing a rule. `IMPL-9`'s +344 B on `references/untrusted-content.md` breached the same
  family and the ceiling moved instead — that text *is* the capability the card exists to add, on
  the one file all 29 skills read. Ask which of the two you have before reaching for either.
- The npm-audit policy CLI tests use a temp empty-policy fixture, never the live
  `npm-audit-policy.json` — a real reviewed exception is UNMATCHED against fixture audits, so
  coupling the tests to the live file reddens the suite exactly when the policy is doing its job.
- A revert probe whose target sits on a **mandatory invocation path** also reddens
  `test_the_recorded_family_maximum_matches_a_live_remeasure`, because that test compares
  `invocation_bytes()` against the recorded fixture byte-exactly and the probe's own mutation moves
  the bytes. A prediction naming only the guard under test is therefore *incomplete*, and the runner
  reports it as a `mismatch` — measured: `PROBE-B2` reverting `references/review-lifecycle.md`
  predicted one test and reddened two. Two ways out, and the second is better: include the budget
  test in the predicted set, or **scope the probe's command** to the module that carries the guard,
  which is what the same round's `ran=68` and `ran=20` probes did and why they matched. The guard
  itself was proven either way; only the prediction was wrong.
- `tools/probe_runner.py` resolves predicted test names **only under `tests/`** — it is
  Python/unittest-only. A Node-side card's probe is `refused` with `predicted-test-unknown`, and the
  refusal is correct rather than a bug to route around: do not fabricate a Python test name to get
  the spec accepted. Measure it by hand instead — snapshot, apply the byte-exact payload, run the
  Node command, record the reddened set, restore, and `cmp` the restore — and say in the report that
  the runner could not validate it. Both `design-prototype` cards in the v11 round were measured
  that way and matched.
- The quality-gate block is mirrored in **three** files — `CLAUDE.md`, `AGENTS.md` and `README.md` —
  and `test_every_documented_gate_block_copy_is_identical` requires them byte-identical. Changing a
  coverage floor in one is a red suite, not a doc nit; `.github/workflows/tests.yml` is the fourth
  copy and `test_ci_runs_the_coverage_commands_the_docs_publish` ties it to the other three.
- A CLI exercised **only through a real subprocess is invisible to coverage**, so it scores as dead
  code while being fully tested. `tools/probe_runner.py` grew a CLI and kept only the subprocess
  harness, and `main()`/`report()` read as uncovered — which is what pushed `tools/*` from 83% to
  77% and breached the floor after the round added code. The fix is the second harness, not a lower
  floor: an in-process runner that patches `sys.argv` and redirects stdout/stderr, exactly the shape
  `run_guard_in_process` already has for the guard. Both shapes stay — the subprocess tests prove
  the shipped entry point runs, the in-process ones prove what it returns and prints.
- `git merge-base origin/main HEAD` is **not** a safe universal CI base: on a push to `main` the
  remote-tracking ref already equals `HEAD`, so the base resolves to `HEAD`, the diff is empty, and
  every Git-backed guard has no subject. Keep `github.event.before` as the push path and use
  merge-base only for the cases where `before` is unavailable (branch creation's all-zero SHA, a
  force-push, `workflow_dispatch`). A base that does equal `HEAD` is announced with a `::notice::`
  rather than passing silently — an unannounced empty range is indistinguishable from a guard that
  ran and found nothing.
- **Node 22 is mandatory for the full Python and native-coverage gates.** Node 26 changes the
  `node --test` reporter contract; select `node@22` on PATH before either suite.
- Use the configured Python venv for `ruff`, `mypy`, `coverage`, `markdown-it-py` and `PyYAML`;
  Homebrew Python is externally managed and missing `yaml` surfaces as import-test failures.
  **Nothing checks that the running toolchain is the pinned one** — CI installs `[dev]`'s exact pins
  while a drifted local `ruff` formats differently, so local green and CI green are not the same
  measurement (`docs/audits/code-review-report-v15.md#CR-05`).
- **An isolated agent worktree is cut from `origin/main`, never from local `HEAD`.** Git's own
  reflog says `branch: Created from origin/main`. Since `git push` is excluded from every allowlist
  tier, local `main` ahead of the remote is this repository's normal state — so every isolated
  launch starts stale by default, and a guide committed this session does not exist on the agent's
  disk at all. Put the contract's one authorised recovery in the agent prompt **verbatim**: a clean
  tree whose HEAD is an ancestor of the expected base runs `git merge --ff-only <base>`, reports the
  new HEAD and **proceeds**; only a divergent or dirty tree stops. A bare "STOP" is narrower than
  the contract and burned six agents and 468,184 tokens here — the third recorded instance, after
  2026-08-02 and 2026-08-17's 547,175.
- **Admission is a launched-agent boundary.** `impl-verify` must run through a freshly launched
  sub-agent with explicit accepted model and effort selectors; an inline top-level session has no
  launch receipt. Read the runtime-specific JSONL record map for those coordinates and writer
  terminal facts, name one missing coordinate in a blocked report, and land no commit between the
  last writer terminal event and admission. The pre-boundary blocked report remains immutable by
  ancestry-derived subject selection. The Codex `economy` row remains a tier and uses runtime-neutral
  strongest-accepted-effort wording; the Claude cell and `standard` row stay byte-unchanged.
- **A report saying no revert probe was specified still trips the probe-claim detector**, which
  matches the phrase wherever it appears — including in a sentence measuring that none exist and in
  a quoted `grep` for the heading. Write an **empty** `## Probe results` table carrying the seven
  mandated columns. That is also the better artifact: an omitted section and a section nobody wrote
  read identically, and those are the two states a reader must be able to tell apart. Cost three
  separate fixes in one session before being written down.
- **Every `## Card results` row needs the full guide path in its ref.** Abbreviating it with an
  ellipsis makes the guard read the row as recording no outcome, so a report that looks complete
  registers nothing. Same for `Handoff Scope` in a *source* report, which takes bare IDs instead —
  the two shapes are opposite and both are checked.
- **`$?` after a pipe is the exit code of the last pipeline element, not the command you care
  about.** `ruff format --check . | tail -1` reported a red gate as green here. Redirect to a file
  and read the exit code from it — and note this is the same rule the skills now state for reading
  test output, for the same reason. **The obvious workaround is shell-specific and fails silently
  in this repository's shell:** `${PIPESTATUS[0]}` is bash's spelling, and zsh's array is
  1-indexed, so in zsh index `0` expands to the empty string and `EXIT=${PIPESTATUS[0]}` records
  no exit code at all while looking like it did. Measured here on a `git push`. Use
  `${pipestatus[1]}` under zsh, or avoid the pipe and read `$?` directly — and when a command's
  result matters, confirm it with an independent measurement rather than a captured variable.
- **Run the quality-gate block as `CLAUDE.md` currently spells it, never from memory.** The
  block's first command changed from `python3 -m coverage run --branch -m unittest discover -s
  tests -t .` to `python3 tools/concurrent_test_run.py`, and the four `coverage report
  --fail-under` commands below it read the dataset that runner combines. Running the old line
  still executes the suite, so every exit code reads `0` and nothing announces that the published
  gate was not the gate that ran. Measured at the 11.0.0 release: the block was started from
  recall, and only a diff of the documented block against `v10.0.0` caught it. `sed -n '/^##
  Quality gates/,/^```$/p' CLAUDE.md` is the cheap check.
- **A defect repaired by an action that produces no commit has no closure word.** `rejected` says
  the work was declined; `landed` demands a `Delivery commit` the checker resolves; `discharged`
  demands the finding be planned by an active guide. A reclamation, a `./install.sh`, or a host
  setting fits none of them. Two such cases in one session. Naming an unrelated commit to fill the
  cell is exactly what that contract exists to prevent — leave the finding open and say why.
