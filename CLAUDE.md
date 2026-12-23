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
references/runtime-execution.md  runtime adapter: task routing, profiles, workspace mode, HEAD precondition
references/gate-depth.md          fail-closed fast/wave/full test-depth membership and recall admission
docs/audits/                   versioned reports
docs/impl-guides/              guides, implementation and verification reports
docs/learnings/                evidence-only session retrospectives; outside the lifecycle graph
brain-memory/setup/            portable memory bootstrap
tools/gate_depth.py            declared test-depth reader used by the concurrent runner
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
operator decided against work that was in fact done, and `discharged` needs card refs a cardless
repair has none of. Measured in `szallasappsource` as `IV-04` — three correctly-fixed
findings reported `unplanned … no guide` indefinitely, and the only escape was a retroactive guide
plus implementation report plus a third verification. `landed` is the third decision word for it,
authorized by the vocabulary clause that already said a new word "need[s] their own measured failure
first". This remains part of the decision closure, not a separate closure. Its bar is what separates
it from `rejected`: three mandatory tail cells, a `Delivery commit` the checker **resolves** (`defaced` is seven hex characters, so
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
there is no generic ancestry list, artifact discovery, or second lifecycle state store. An open
historical reader-adjudication IV (entered by observation, naming an earlier guide's card) keeps the
chain dirty and is carded by that direct-only replan through `HistoricalTargetIVProvenance`, one
card sourcing only it (a typed replan carries it forward uncarded); the card's own verification
closes it, with no operator row required.

An independently adjudicated reader defect blocking a dirty card uses the same-guide committed
supplement in `references/measurement-corrections.md`. Its full IV recommendation constrains the
reader-only edit; the executable attempt records the correction. A dependency or historical
correction is checked by the next independent verifier, a dirty card's own reader by the one that
verifies it. This permission is not a verified correction or a product closure. Keep other
acceptance conjuncts intact (round-12 OP-54's `recalc` product failure survives its `work` correction).
Never edit an immutable guide to grant this permission.

Reader adjudications bind exact source/card/IV/scope in a validated report table, never by the first
identifier in Problem prose. Immutable legacy reports use their matching Expected effects observable
and selector. A verified card's reader can support a selected dirty card only through the independent
dependency supplement; preflight checks prerequisites before dispatch and fresh verification checks
the reader plus affected behavior without changing cumulative status. Global-check rows distinguish
PASS/FAIL/NOT RUN from format/evidence errors; legacy descriptive annotations do not change verdicts.
Carried IVs retain original exact refs. Explicit historical copies are reconciled in memory by the
guard, and raw ledger digests are validated before the canonical identity projection used by resume.

`round_close.py replay` is cost-only bootstrap. Once current-guide reports exist, use `resume`
with the exact verification head and ledger; it replays their normal phase transitions and retains
verified/dirty cards, open IVs and spent rounds. A committed direct-only target-IV replan (guide Source = one
verification report of the earlier guide) is followed back through its predecessor chain and
re-admitted from Markdown, so public resume, repair-preflight and the terminal owner need no direct
driver and the cost never restarts. Alias folding belongs to identity comparisons and
open-set digests; Git reads use the uniquely resolved physical artifact path through `tools/lifecycle_paths.py`; `tests/test_lifecycle_path_census.py` requires every sink to be typed or classified. A report explicitly
superseding the same implementation attempt does not consume another delivery round.

Before an implementation verifier launches, compare collected receipts with the report's attempted
cards as well as the Git writer union. A union starting at the last wave cannot prove earlier cards
were collected. Integration writers cover integration/report changes and cannot fill absent card
receipts. The existing before-verifier readiness input also gates protected dispatch before its
record/socket call. Scope planning traces each source requirement through its production caller
and observable result with named dependency/integration owners; Scope/Agents syntax alone is
insufficient, and wiring an existing module is not by itself an architecture rewrite.

Every emitted finding carries an expected effect (`references/review-lifecycle.md`): the observable,
how to read it, and its value at emission. An inadmissible expected effect is a defect of the
finding, not the implementation, and ordinary `outcome-review` measures it without closing or mutating
any prior outcome.

A merge projection and a prototype implementation package are evidence/plan inputs, never effect
sources. A combined delivery keeps its exact ordered original report paths, reaches one clean common
verification-chain head for closing outcome and then accounts for each root in a fresh session.
Closing reuses a verification report's `## Effect readings` row iff none
of its cards' declared scope files changed since its named measured commit, under the existing card
re-measurement rule
(cited `reused: <report> at <commit>`; the report reader refuses one after a covering scope change). Any
emitted `EFF-nn` replaces only its own branch; `references/prototype-delivery-phase-machine.md` owns
that queue and its blocked gates, so no skill or package adds a second executor or state store.

## Skill map

| Group | Skill | Responsibility |
|---|---|---|
| unassigned | kickstart / learn-project | establish project structure and context |
| unassigned | pr-export | prepare a clean local PR branch from a private copy |
| review | extended-code-review / redo-code-review / latest-changes-review | full, delta, and fast code review |
| review | pragmatic-review | subtractive review: whether a thing deserves to exist at all |
| review | tests-review | the test suite as the subject: pyramid shape, flakiness, per-test cost, host reproducibility, lane assignment |
| experience | product-review | capability and roadmap gaps |
| experience | ux-review | operability, recovery, accessibility, responsive behavior |
| experience | conversion-review | funnel and revenue mechanics |
| experience | legal-review | regulatory exposure and counsel handoff |
| memory | vault-review | Obsidian-vault quality and bot root causes |
| review | merge-reviews | presentation-only consolidation of explicit reports |
| review | open-threads | derived snapshot of work still open in text artifacts |
| delivery | operator-brief | author a reviewable specification, then promote it to one source report |
| delivery | impl-guide / start-impl / impl-verify | plan, implement, independently verify |
| delivery | outcome-review | verify that a closed finding's expected effect actually landed |
| delivery | review-cycle | orchestrate the bounded review-to-delivery cycle; explicit `plan-only` stops before implementation |
| delivery | add-to-cycle | admit, queue or refuse new scope for a running cycle, by a stated condition per outcome |
| delivery | toolkit-repair | route a toolkit defect from report to release in ten steps, and hand the consumer its resume commands |
| delivery | progress-status | one read-only derived table locating a guide: wave, rounds, cards done of total |
| unassigned | toolkit-help / session-learnings | answer toolkit questions or capture an evidence-only session retrospective; neither starts delivery |
| delivery | guide-me | walk the operator through pending decisions and operator-side work, with consequences |
| delivery | ingest-learnings | derive learning decisions from Markdown and promote eligible entries through an ordinary source report |
| memory | session-wrap-up / brain-memory | preserve project and personal operational context |
| memory | handover | park unfinished work on a WIP branch and print the next session's prompt |
| memory | memory-curate | index, deduplicate and reconcile the vault's `AI/` folder, by proposal only |

Ownership boundaries matter: product asks whether a capability exists; UX whether it is understandable
and operable; conversion what it costs in a funnel; legal what exposure it creates; code review whether
the implementation is sound; tests review whether the suite tells the truth and what it costs to hear
it, with removal proposals left to `pragmatic-review`.

## Design prototype boundary

`design-prototype` moved to its own repository, `github.com/mkoslacz/design-prototype-skill`, on
2026-09-07 (`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-01`): its 115
tracked files, Node test suite, coverage ratchet, npm-audit policy, browser dependency and `.fig`
pipeline were a second project living inside this one. This toolkit no longer builds, tests, or
ships it; a validated `IMPLEMENTATION_READY` package produced there still enters `/impl-guide` for
web/Flutter implementation as evidence, never as production code or a lifecycle/effect source.

## Shared memory

`brain-memory` resolves its local vault from the `brain_memory` namespace in
`${XDG_CONFIG_HOME:-~/.config}/plumbrule/config.json`, with the legacy
`brain-memory/config.json` fallback handled by setup and doctor. Read the vault's `AI/__manifest.md`,
`AI/Working-Agreement.md`, and `AI/Owner-Profile.md` when the task requires them. Durable outcomes
are consciously distilled, routed to their canonical source, and recorded once under `AI/Sessions/`.
Never write to `Drafts/`, `Quicknotes/`, or `Dashboards/`; `Bot/Inbox/` is deliberate dispatch.
Local vault availability never implies MCP/network health.

The session reader uses safe YAML and checks role-specific committed report paths before
claiming verification. Setup persists a qualified private Python interpreter, including PyYAML,
for later shells. Bounded retrieval derives reverse supersession from notes and labels unresolved
provenance; it does not repair historical notes or rebuild the index. Write-time validation uses
`doctor.sh --session-quality --note BASENAME` so unrelated invalid notes cannot block wrap-up.
Full audits retain historical YAML diagnostics. Node probes use the same test-path predicate for
scratch inventory and execution, and require complete TAP summaries with every unique failed title.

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
- Installed skills resolve through symlinks to this checkout. Edit the toolkit in an isolated
  worktree and integrate after its required local gate passes; active runs retain their pinned version.
- For large reviews or guide execution, follow the skill's explicit parallelization plan.
- Keep linter and type-checker caches outside the repository when practical; persistent checkouts, clones, scratch
  directories and evidence runs live under the ignored project work root `.plumbrule/tmp.noindex/`.
- `references/gate-depth.md` owns the `fast`, `wave` and `full` test-depth contract. The concurrent
  runner defaults to `full`; a shallower depth requires its recall admission, and an undeclared
  module belongs to `full`. Guide-recorded target-repository commands are inert data unless the
  invocation explicitly opts into package-script execution; malformed or missing declarations fall
  back to `full` with the reason retained.
- Implementation-guide cards record their whole-tree test baseline (count, exact command and
  measurement commit), while `/start-impl` falls back to the existing test command for legacy
  guides. Its execution-plan template records the target repository and all three test-depth
  commands; the guide header and plan are checked before immutable delivery evidence is accepted.
  The guide-plan checks read one guide (operator decisions D2-A and D3-A): the staged guide in the
  staged-role gate, otherwise the newest guide of the composed scope — committed additions **plus**
  any guide-shaped path staged as new in the index, never an untracked, unstaged one — by its own
  minute stamp (`newest_guide_subjects` in `tests/test_runtime_execution_contract.py`, over
  `tests.gate_scope.gate_document_subjects`). That guide must carry no plan, wave-dependency
  (`guide_wave_dependency_reading`), removal, modification, creation-owner or guide-time-reading
  defect, stay inside the composed scope and match the full execution-plan template header; a
  newest guide older than a rule's boundary skips by name. No historical guide is swept and no
  per-guide ceiling exists.
- Prune a `.claude/settings.json` allowlist entry once the file it names retires — the entry
  keeps granting execution to anything later planted at that path.
- Runtime task-class routes, authority/capability floors, live launch-coordinate resolution,
  profiles, workspace/recovery mechanics, retry rungs, and fail-closed fallback are owned solely by
  `references/runtime-execution.md`. Top-level entrypoints remain neutral pointers; live adapter
  enumeration wins, and no vendor/model/effort or retry matrix is duplicated here.
- The coordinator may use a cheaper model; `runtime-execution.md`'s independent judgment route
  selects same-runtime planning, review and verdict owners. Original requirements reach those
  owners unchanged. Code enforces the floor in exactly four places: `protected_runtime_record.py
  --preflight` blocks a below-floor call; `produce_record` refuses every new admission (the
  producer CLI and the Codex admission broker, both runtimes) below the floor
  `_admit_judgment_pair` derives from the launch context it is handed, never below the
  runtime's own, judging a Codex pair against the launch's live catalogue, admitting a newer
  release of a listed Claude family at a listed effort and refusing a floor family's alias as
  native evidence (any other non-`claude-*` string stays unjudged), while a bare call is the
  reproduction of a retained admission and adds no envelope or Codex check (a reader pins which
  call sites are new);
  `protected_codex.protected_pair` refuses a Codex owner before its thread exists; and the
  terminal owner reads a retained owner at the floor it launched under. Planning, synthesis,
  gate and inline main-session ownership stay an instruction no executable checks
  (`review-lifecycle.md` `## Action-rule enforcement`,
  disposition 3). Historical evidence is never rewritten.
- **A model release needs no toolkit edit.** A listed Claude identifier is its family's minimum:
  `launch_preconditions.claude_model` is the one ID reader (a dated suffix is a snapshot, never a
  minor version) and `model_at_or_above` the one predicate that tier honouring, the operator-pair
  and cardless-rung validators and the protected floor (`floor_efforts`) apply. Canonical launch
  IDs and per-model effort evidence resolve through `tools/claude_models.py`, under
  `references/runtime-execution.md` → `### Advisory calibration`; aliases do not prove freshness.
  The Codex resolver
  takes the newest release of each advisory line that the live catalogue offers at or above the
  calibrated one (`codex_line_version`, `_newest_offered`). The 12 exact Codex grants in `.claude/settings.json`
  stay exact by operator decision (G-GRANTS A), so a new Codex ID still asks for permission once.
- Operator gate answers and planning-owner criteria reach a writer only through
  `wave_driver.py prepare --decisions <decisions.json>` (or `codex_wave.py --decisions`): the path
  of a JSON file mapping each card id to a non-empty list of one-line strings, never inline JSON
  or a bare string, rendered as the brief's `## Operator decisions and approved criteria` section
  and bound by digest in `writer_dispatch`. Never hand-edit a generated brief.
- `tools/concurrent_test_run.py` defaults to one job per **physical** core (`physical_cores()`,
  falling back to half the logical count); `--jobs` still overrides and the module bound stays
  1,800 s. Slow modules are split by `TestCase` into `_2` shards that reach the original module by
  attribute — importing a `TestCase` by name collects it twice (`SplitShardCollectionTests`).
- Lifecycle layout checks use `tests/artifact_layout.py`'s selector and `identity()`; `--layout-differential`
  runs the lane in `full` and reports `DIFFERENTIAL` or `HELD`. Finding records use the
  `First found by:` clause in `references/finding-class.md`, which `tools/report_preflight.py`
  `finding_classes` enforces in the staged gates; `tools/first_found_by.py` only counts it.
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
  and never add a list of accepted effort values — `references/runtime-execution.md` Step 2 carries
  none on purpose, because a stale list silently downgrades work. That file owns the branch.
- Mutation probes use `references/scratch_workspace.py`: one lazy detached worktree per explicit
  owner, a pinned full SHA, declared overlays, per-command `-c core.symlinks=true`, Git registry +
  typed lock reason only, exact cleanup/recovery, and a read-only bloat audit. The canonical
  operational boundary is `references/managed-probe-worktrees.md#managed-mutation-probe-worktrees`; never
  retain a full-clone backend or modify shared Git administration from a probe child.
- An autonomous loop's termination contract has four required elements — `review-cycle/SKILL.md`
  is where the pattern first landed, and any future autonomous loop in this toolkit owes it too:
  the progress measure is two reads, not one — the open **set** `finding_guard.py open` returns,
  not just its count, because a round can close as much work as it opens, and beside it the
  read-only parked-delivery read (`git branch --no-merged HEAD` plus `git rev-list --count
  HEAD..<branch>`), because delivery parked on an unmerged branch is invisible to the working-tree
  guard and would otherwise be re-planned; a stall condition (K consecutive iterations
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
- A `tools/*.py` CLI that a documented route starts as `python3 tools/<name>.py` and that imports
  `tools.`, `references.` or `tests.` anywhere, a lazy import inside a function included, carries the
  module-level `if __package__ in {None, ""}: sys.path.insert(0, str(Path(__file__).resolve().parents[1]))`
  its siblings use. Script mode puts only `tools/` on `sys.path`. Measured on 2026-10-04:
  `context_packet.py protected-payload` crashed with `No module named 'tools'` on every
  `/impl-verify` instruction. Every test imported the module in-process, and a test imports `tools`
  from the repository root, so no test could see it. A CLI's own regression test therefore runs the
  script as a real subprocess, with the repository root filtered out of `PYTHONPATH`. On this host,
  `~/.zshenv` resets `PYTHONPATH`, so a `zsh`-run reading ignores an exported value.
- A gate whose input includes the round's own artifacts is measured with those artifacts staged,
  never only before they exist on disk: a content-level gate reads tracked Markdown, so an unstaged
  report is invisible to it and a defect inside the report itself would ship uncaught. Stage the
  report by exact path (`git add`), then run the staged-role dispatcher `python3
  <resolved-toolkit>/tools/lifecycle_gate_dispatch.py --root <target-repository> --path <report>
  --execute`. `references/review-lifecycle.md` `### Staged role gate` owns that contract; it derives
  the index-blob role, retains the mandatory lossless check, refuses foreign or unstaged work before
  a subprocess, and never executes Markdown. `start-impl/SKILL.md` and `impl-verify/SKILL.md` each
  say "Stage this report by exact path, then run" that same dispatcher at their report step.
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
- A guide execution wave is bounded by four **wave relations** that file ownership cannot see, and
  never by tier: a card records a measurement over another card's bytes; a card extends an artifact
  a sibling creates this round; and a card's edit moves a value recorded elsewhere. The second puts
  both cards in the **same agent**, never a later
  wave, because a later wave means committed and a committed lifecycle artifact is immutable — which
  is what keeps a round's one `docs/audits/operator-decisions-YYYYMMDD-HHMM.md` of record
  (`impl-guide/SKILL.md` Step 6) creatable once and extendable at all. The third is derived by
  running the reader that writes the value, because no card's prose names the byte counts, fixtures
  and baselines this repository binds to a card's files. A pair whose relation cannot be derived
  fails closed into one agent or an ordered wave. `impl-guide/SKILL.md` `### Step 4` owns the text
  and `step_four_relation_reading` in `tests/test_runtime_execution_contract.py` is its reader — key
  `binds_a_recorded_measurement` is the third relation, `same_agent_packing_rule` the second.
- **Tier is a per-agent property, never a wave boundary.** One wave may carry agents of different
  tiers; the wave row's named tiers must be an ordered subsequence of its agents' tiers, and an
  agent running a sequence of cards carries one tier because that sequence resolves to one model and
  one effort. Reader: `ordered_subsequence` in `tests/test_runtime_execution_contract.py`, used by
  the execution-plan reader that compares each wave row against its own agent lines.
- A gate reader module declares which gate runs each of its tests with the `gate_scope(...)`
  decorator from `tests/gate_scope.py`, carried by the test or by its `TestCase`; membership is
  declared and never inferred from a test body, so a helper rename cannot silently reclassify a
  test. The three declared classes are `staged-artifact` (the subject is one artifact's own text),
  `corpus-sweep` (the subject is a document class of live tracked paths — **one** check that runs
  in both gates over two subjects, the staged subject alone in the staged gate and, for a lifecycle
  document, only the newest committed document of its role in the whole-tree gate, never the
  historical corpus, which is why it is a declarable class and not a selector a gate may ask for) and
  `whole-tree` (the subject is the reader itself). An **undeclared** test runs in both gates, never
  neither, so an incomplete migration is safe and a wrong one is visible in a module's own census.
  `tools/lifecycle_gate_dispatch.py` narrows a sweep only through its frozen, code-owned `env`
  overlay — `LIFECYCLE_GATE_SCOPE` plus the already-validated subject in
  `LIFECYCLE_GATE_STAGED_PATHS` — and `staged_subject_paths` refuses a hand-written value rather
  than obeying it. The class is closed over the dispatcher's own `GATE_COMMANDS` rather than a
  written list: `_unscoped_markdown_readers` in `tests/test_lifecycle_gate_dispatch.py` imports
  every `markdown-*` reader and exercises its real `load_tests`, so an eighth reader shipped without
  the mechanism is caught the first run after it exists.
- `tests-review`'s `### 6. Gate scope` subject in `references/tests-review-areas.md` derives the
  gate set from the target repository's own declaration, in that repository's own names; a
  hand-written list of module names is the answer that subject exists to refuse, and it may not
  impose this toolkit's identifiers on a repository the toolkit did not write. Reader:
  `gate_scope_lens_defects` in `tests/test_tests_review_contract.py`, with `TOOLKIT_ONLY_IDENTIFIERS`
  naming what the subject may not borrow from here.
- **A delegated runtime's returned values are a claim set, not evidence**, and only the
  orchestrator's own independent re-measurement is an admissible reading — exit status `0` and
  well-formed output are not admission. `## Delegated execution` in
  `references/runtime-execution.md` owns that rule, its four clauses, and the launch whose pinned
  sandbox its **task class** decides: `--sandbox read-only` for a question or a probe,
  `--sandbox workspace-write` for artifact-producing execution, the widest value for neither. The
  same section owns the rule that a delegated runtime **never commits** — a linked worktree's index
  lock resolves under the primary checkout, outside what `workspace-write` makes writable, so `git
  add` exits 128 by construction and the orchestrating session commits on its behalf. Reader:
  `delegated_execution_defects` in
  `tests/test_runtime_execution_contract.py`, which reads the rule and each clause separately so
  hollowing out any one of them reddens by name; the settings-side grants — one per admitted value —
  are read apart from it by
  `test_the_delegated_grant_pins_a_sandbox_and_carries_no_absolute_path` in
  `tests/test_lightweight_contract.py`.
- Gate execution is bounded to **once per artifact**, and the orchestrator's integrated run is the
  verdict of record — an agent's green run on its own worktree never is. The bound, that verdict and
  the breadth permission are one rule stated in both `references/worker-execution-protocol.md` and
  `start-impl/SKILL.md`; `gate_repetition_defects` (class `GateRepetitionBoundTests` in
  `tests/test_lightweight_contract.py`) reads both copies, so deleting the sentence from either one
  reddens.
- Every guide execution wave records the wave gate's own exit status in the round record, under the
  `**Wave gate exit status:**` field `start-impl/SKILL.md` publishes. A wave with no entry is
  *missing* exactly as a missing worker record is; `wave {N}: blocked — {exact reason}` is the only
  legal absence, while a bare `blocked` or a chained invocation's status is *malformed*. The gate is
  `tools/worker_terminal_record.py`, which emits one canonical `worker-terminal-receipt-v1` per
  worker. Readers: `published_wave_gate_field` and `wave_gate_record_defects` in
  `tests/test_worker_terminal_record.py` — the field label is read out of the shipped template and
  never typed into the module, so renaming the field in the skill moves the reader's subject with it
  instead of silently disarming it.
- The whole-tree test reading is a **precondition of the implementation report**, not any card's
  business: an absent, blank or `unavailable` `Final tests:` is rejected under its own name, and the
  figure must name its own measurement commit, which must be an ancestor of the reported result.
  Reader: `whole_tree_reading_errors` in `tests/test_report_content_contract.py`.
- An expected effect whose `Read how` reaches its observable through a substring, a regex or an
  ordinal occurrence must declare that inside the same cell, after the command, as
  `proxy: {what it matches}; negative control: {named input} -> {result}` — the control executed at
  emission with its result recorded. An exact structural reading is exempt from both halves, and a
  control the reading does match is a defect of the row. Reader: `proxy_declaration_defect` in
  `tests/test_falsifiable_card_contract.py`. The rule is prospective by its author's decision and
  sweeps no committed report, so an older row's undeclared proxy stays undeclared.
- `CR-`, `LCR-` and `IV-` findings declare a class and read its population; staged-source and staged-verification readers check the clause, cards, writer sweeps and verifier controls per `references/finding-class.md` and `finding_class_errors`, `class_card_errors` and `class_sweep_errors` in `tools/report_preflight.py`. The boundary is prospective; readers do not run sweeps.

## Quality gates

```bash
# Python 3.12+ (pyproject's requires-python) must resolve first, with the pinned ruff and coverage installed for it.
# An inherited VIRTUAL_ENV or PYTHONPATH from another project silently swaps that interpreter: clear both, then
# confirm `python3 -c "import markdown_it, coverage"` still resolves and restore them if it does not — where the
# project virtualenv is empty, that inherited PYTHONPATH is what supplies markdown_it, coverage, ruff and mypy.
# One process per test module, each its own coverage run --branch, combined into one dataset.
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
```

Run any command of this block as `tools/plumbrule-env <command>` to get its environment: no `PYTHONPATH` or `VIRTUAL_ENV`, and the skills runtime and Homebrew first on `PATH`. The block's `shellcheck` line reads only `*.sh`, so `shellcheck --severity=error tools/plumbrule-env` reads the wrapper by name.

The full `python3 tools/concurrent_test_run.py` run includes the layout-differential lane.

Diff `tools/concurrent_test_run.py`'s own failing-record-set block against the previous integration
commit's block before trusting an unchanged count — a count is not a reading.

**The published local block is the permanent release gate.** The operator confirmed on
2026-09-09 that GitHub Actions billing for this private repository is unpaid. No CI run has
executed this block: recorded `.github/workflows/tests.yml` runs fail immediately with zero jobs.
The Python-matrix and force-push-exemption questions have no executing CI subject under this policy.
Read CI workflow-scoped with `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs`,
never whole-account `gh run list`, which counts `Dependabot Updates` successes alongside this
workflow's own failures.

The 229-byte path-component ceiling (`test_no_tracked_path_component_exceeds_the_write_path_ceiling`
in `tests/test_lightweight_contract.py`) reads the staged subject, or every tracked path outside
`docs/` plus the newest `docs/` artifact (operator decisions D2-A and D3-A, 2026-11-27). Historical
lifecycle names are never re-read, so the ancestry exemptions and the 2026-09-17 filename exception
are retired; every new name retains the 229-byte limit.

This block answers whether a line executed, never whether anything would notice if it stopped
working: every floor above is scoped to a source path, so a dead assertion inside a test body moves
none of them and a green run does not prove the assertion is alive.

`SKILL.md` target: 48,000 bytes, raised from 43,900 on 2026-09-07
(`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-04`), re-derived once
`design-prototype`'s `TARGET_EXEMPTIONS` entry left with its skill's extraction: the largest
surviving skill, `start-impl/SKILL.md` at 43,350 B, is what the formula now reads —
43,350 x 1.10 = 47,685, rounded up to 48,000. Holding 43,900 (its 550 B of headroom) was weighed
and rejected because two findings of the same round grow that exact file, which the full
derivation, recorded beside `TARGET_BYTES`, states explicitly. `tests.test_version_consistency`
fails when this figure and `TARGET_BYTES` disagree, so no copy of it is hand-maintained any more.
Hard cap: 50,000 bytes, no waivers. The target's reviewed exemptions are recorded with their
measurement and reason in `tools/skill_payload_budget.py` (`TARGET_EXEMPTIONS`) — currently
empty — that file, not this paragraph, is the source of truth for which skills are exempt and
their current byte counts. The tool fails when a recorded exemption goes stale. Multi-area
checklist detail belongs in contiguous on-demand `references/{skill}-areas-{NN}-{NN}.md` files.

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

- Version: `16.13.12`.
- The release notes and delivery history this section carried until 16.12.26 are in
  `docs/current-state-history.md`; `CHANGELOG.md` records every release.
- A repair verification closes a prior **card-bound** `IV-nn` directly when every card it names is
  freshly `verified` in that same report: list it under `## Resolved prior IVs`
  (`| Finding | Cards | Evidence |`) instead of `## Carried target IVs`, never in both. The phase
  oracle (`VerificationEvidence.resolved_target_ivs`), `finding_guard.py` (`open`/`closed`) and
  `round_close.py resume` read the one table; a silent drop, a holistic IV and an unverified bound
  card still refuse, so no record-only replan round is spent (16.12.78).
- A staged-gate reader test belongs to `staged-artifact` (or `corpus-sweep`) only if its outcome
  depends on the bound staged subject; synthetic fixtures and sweeps over this repository's own
  files are `whole-tree` (16.12.78: 835 → 184; 16.12.79: 184 → 67 staged-selected tests). Measure
  it, never infer it from the body — and stage a **defective** subject of the test's role too: a
  validator that passes vacuously on a foreign subject never skips, so a skip-based probe misreads
  it as synthetic (the 16.12.79 round-1 IMPL-1 `partial`). Some stay staged by census, not rule:
  `misdeclared_corpus_sweeps`, `ReceiptRoleCensusTests`' known-reader pins, the live-subject guard of
  `GateScopeDeclarationTests`, and one test per reader gate (an empty selection exits 5 and fails
  the dispatch). A whole-tree test that statically reaches `git log`/`git ls-files` over reports
  needs a true-reason `RECEIPT_ROLE_EXEMPTIONS` entry (`tests/test_round_evidence.py`). The six
  newest-guide content readers of `tests/test_runtime_execution_contract.py` are `corpus-sweep`
  (16.12.79 had moved them to `whole-tree`, so a defective guide failed only after it was
  immutable); `test_the_newest_guide_readers_run_in_the_staged_gate` pins them (16.12.80).
- A final `close-round` admits its own `context` step's commits: the committed re-record paths join
  the effective `--integration-path`/`--integration-repair` set (reason `context_budget_rerecord.py
  apply --advance-provenance`), the capture is refreshed and `integration_head` moves before
  `collect`/`readiness`; a resumed close re-reads them from `<run_dir>/context-committed-paths.json`.
  Its `handover.md` keeps `## Next command` and appends `## Post-close sequence` — the resolved
  `report-kit` → signer Workflow (`args.launchedAt`) → `report-author` → `round_close.py report` →
  `launch-verify` → verification commit → `observe`/`resume` → `launch-outcome` commands; follow it
  rather than re-deriving them (16.12.79, extended in 16.12.84). In that sequence
  the signer's facts skeleton carries `<...>` placeholders that `round_close.py draft` refuses
  until filled; `report-author --decisions` names `signer_run_id` = the signer's Workflow agent id
  (its `agent-<id>.jsonl`); `round_close.py report --facts` takes the signed facts plus key
  `authorship` = `report-author`'s stdout JSON. `launch-outcome` needs `--collection` for every
  close-round `collect.json` of the guide's waves plus `launch-verify/collect-final.json`, a
  `--head` equal to the repository's HEAD (the committed post-verification observation) and a
  required `--target`: a clean checkout of that head outside the repository (for a Claude
  orchestrator only the owner's `canonical_cwd`; a plain clone under the run directory works), and
  `package-preflight` runs its full check (`--ledger`/`--stages`) only after `ledger-init`.
  `close`/`close-round` refuse unpaired `--integration-path`/`--integration-repair` (or an
  uncommitted declared path without `--message-file`) before any step (16.12.80).
- Both full code reviews run `tools/review_facts.py --root .` once (current tree only; stateless,
  stdlib-only, ≤ 16,000 B, `perf_hotspots` from `tools/review_perf_facts.py`, review limits as named
  constants); `redo-code-review` still reads no
  prior audit. Its `import_cycles` resolves a Python import by tracked dotted path first; only a
  bare name (`import b`) falls back to a stem match, so a stdlib, third-party or `src/`-layout
  dotted import adds no edge — never a guess (16.12.84). The expected-effect proxy reader lives once in `tools/report_preflight.py` and
  `finding_guard.py check` refuses an undeclared proxy in a report not active at HEAD.
  `attempt_identity.dispatch_holders(..., record=)` scopes holders to one cycle's ledger (16.12.82).
  Package B-9's `OP-02` reclaimed the `review` window; before editing a review mandatory path,
  use the family one-liner in the Gotchas section to read its live window.
- A Claude→Codex delegated wave is two-stage (16.12.81): `prepare` stamps `"runner": "direct"`,
  emits `[integrator, fix]` and writes a `launch.workflow.js` that throws `DELEGATED_EXECUTOR_NOT_RUN`;
  run its `executor_runner` (`workflow_codex.py run-wave --run-dir <run_dir>`) as a background shell
  command first — it starts the executors, waits in Python and renders the real script — then launch
  that script. `collect`/close read `.out`/`.done` from disk (`launcher_model: direct-runner`),
  `executor_choice_proof` reads the session from `executor.integrator.jsonl`; a spec without
  `runner` and a call carrying `launcher` keep the historical three-stage rules. Tests needing the
  historical shape request it with `include_launcher=True`.
  A card the verifier keeps `partial` advances one calibrated Codex rung through `prepare
  --routing-retries <json>` (`{"Agent 1": {"record": "<prior run>/records/agent1-….jsonl", "reason": …}}`,
  the next calibrated rung of the same line); tier honouring rechecks it against the launch record's
  own cards (16.12.85). An executor running past the Claude model cache's freshness makes `run-wave`
  end `CLAUDE_MODEL_EVIDENCE_REQUIRED`: `claude_models.py refresh`, then rerun `run-wave`, which picks
  up the finished executors and renders the script.
- `impl-guide`, `impl-verify` and `start-impl` keep static templates and checklists in on-demand
  `references/{skill}-templates.md`, cited where the text left. Keep the largest skill at or above
  45,455 B: below that, `tests.test_skill_payload_budget`'s live-tree re-derivation test fails
  (the re-derived target stops exceeding the 50,000 B hard cap).

- Workflow transcripts may end with harness `attachment` rows (`prompt_snapshot`) after the final
  reply; retain and the delegated launcher readers take the final reply through
  `wave_driver._workflow_final_reply` (16.1.2), never the last row.
- Ordinary measurement capture survives process-group and workspace cleanup failures. The broker
  retains bounded streams, exact native argv, observed status and primary/cleanup failures separately;
  unproved cleanup or an unperformed snapshot check still makes the reading invalid. Available
  PGID/status diagnostics explain the refusal without weakening ownership or signal ordering.
- Public `resume --outcome ... --outcome-accounting ...` reconstructs pre-outcome observations from
  their own committed snapshot/row provenance, then replays protected closing outcomes and exact EFF
  accounting through the phase oracle. It reconciles the complete result with the current guard;
  history, spent attempts and original-root ordering remain unchanged. Missing outcomes, admission,
  provenance or accounting refuse rather than producing another observation.
- The protected terminal owner can assess a consumed one-measurement authorization with an open EFF.
  Its exact permission, native question/reply and later user messages, consumed measurement and
  outcome are bound into admission and terminal evidence. A fresh owner must adjudicate that the
  permission was single-use, consumed and not extended; arbitrary context stop text cannot establish
  `BLOCKED`. An open effect still forbids `SUCCESS`, regardless of remaining implementation budget.
- Observation admission now validates target retention before writing, through the same oracle
  rule as resume; post-bootstrap findings must come from committed lifecycle bytes. Both paths
  accept counted, source-backed zero and refuse malformed or absent-source reads.
- Codex terminal transport now diagnoses native abort separately from a missing completion.
  `terminal --status` reads retained evidence without publication; `--recover-aborted OLD --context NEW`
  admits one fresh protected replacement after an authenticated one-turn abort, preserving the
  original admission/cost and the exhausted delivery budget. The exclusive transition belongs to
  the original evidence directory; a replacement cannot be replaced again. Documentation-only HEAD
  advances require unchanged bound originals/semantic subject and fresh integration evidence.
  See `docs/diagnostics/20260930-1810-terminal-abort-recovery.md`; no consumer recovery or global
  activation is implied by these toolkit changes.
- Two heavy gate blocks never overlap on one host: `tools/host_gate_lock.py` keeps a FIFO pool
  of `N` `flock` slots (`light` 1, `medium` 2, `heavy` all). A repository's gate, its class and
  its time limit are one committed declaration, `.plumbrule/integration-gate.json`, read by
  `round_evidence.integration_gate` (`references/full-measurements.md` `## The gate
  declaration`); `gate-run` and the staged and targeted gates take the class
  `whole_gate_class` gives the command (an unrecognised one `medium`) and no limit unless
  that file says otherwise for the argv they run. A consumer's `close-round` without
  `--gate-command` runs the argv declared at the round's oldest base (`gate-run --declared-at`),
  behind the project opt-in. A typed `--gate-command` takes its class and limit from that same
  base. The runner at `--depth full` and protected
  `gate`/`acceptance` measurements take `heavy`; a shell-started full gate runs under
  `run --lock-class heavy --`. A gate a holder starts passes through, or is refused at once when
  its class needs slots the pool cannot give. Exit 75/78/130 with a `HOST_GATE_*` line means it
  did not run; exit 124 with `HOST_GATE_LIMIT:` means it ran past its declared limit and was
  ended with its whole session (only what took its own session escapes): no pass and no record.
  The suite outside a real gate uses its own temporary lock. Writers run targeted checks through `tools/writer_checks.py`, which measures
  capabilities in the writer's own sandbox and leaves unrunnable checks pending for
  `final-integration`. See the
  [repair record](docs/diagnostics/20260929-1500-writer-environment-checks-and-host-gate-lock.md).
- A held target IV that a committed operator decision closed before the terminal leaves at the
  first observation, verification or replan guide that omits it. `resume_machine` hands the phase
  contract a typed `TargetIVDecisionClosure` only for a decision row the canonical reader admitted,
  read from a lifecycle corpus identical to HEAD, whose report held its bytes at the commit that
  first wrote that artifact. That commit is read from history
  (`git log --follow -M100% --diff-merges=first-parent`), never from blame; a shallow clone, a
  move with an edit and an entry hidden from `git status` refuse. Any other omission still
  refuses. The IV stays in the lineage, a later stale carry neither reopens it nor excuses a
  downgrade, and no card is verified or round refunded. A writer check reads an environment refusal
  only from an error record's structure:
  - a traceback's final `[Errno 1] … operation not permitted` record, or pytest's first `E` line;
  - Node's own print of an error Node raised (stackless or a core first frame) — uncaught (after
    the caret, ended by `Node.js v…`), a `node --test` failing-tests entry (`test at …` + `✖`), or
    a failing TAP point — whose own `code` is `'EPERM'` or whose message is libuv's;
  - a check the sandbox refuses to start (`OSError` errno EPERM).

  A quoted signature, a mocked Node EPERM object and mocha/vitest/jest output stay the check's
  failure. See the
  [repair record](docs/diagnostics/20260929-2005-quoted-refusals-and-decisions-before-terminal.md).
  It pends only when **every** record read at those places is a refusal, and a refusal counts
  only as the runtime or runner reports it: a unittest `ERROR:`/`FAIL:` block (a docstring line
  allowed), a section under pytest's `FAILURES`/`ERRORS` banner or an `E` line, a `node --test`
  entry or point, or the report that ends the output of a process that exited 1 (it died of it) —
  never one CPython says it ignored, a thread died of, a `weakref` finalizer raised at exit or
  asyncio's handler logged, never after a signal. A refusal a program
  handled and printed (`print_exc`, a logger) before failing its own way is no refusal, and an
  error's `[cause]` is never read. It also reads a group member CPython never raised and counts an
  unreadable failing-tests entry as a failure. Not records: progress rows, TODO/SKIP (a `# reason` after Node's own duration), TAP
  `subtestsFailed`, a never-started `cancelledByParent`, a nested group's own record, a never-raised
  member's chain root. See the
  [residual repair](docs/diagnostics/20260930-0007-a-refusal-must-be-the-only-failure-record.md) and
  the [attribution repair](docs/diagnostics/20260930-1026-attributed-refusals-and-chain-head-correction.md).
- An implementation report's Source second member and `Previous verification-chain head` name its
  own guide's chain head (`none` while the guide has no verification, a target-IV replan's first
  pass included; a pre-admission-blocked head is read from its Handoff Source);
  `Verification feedback` is the execution feedback (the replan source on that first pass).
  `report_preflight.chain_head_errors` reads committed verifications only, as `progress` reads
  them, refuses a forked chain and an attempt the chain moved past, binds a re-measured report to
  its first verification and trusts a `## Superseded report` claim only once proven. It runs in `preflight --root`, publication, `--before-verifier`, `codex_thread`
  readiness and `context_packet.py protected-payload` for every `/impl-verify` payload, and
  `inner_redispatch` feeds a replan guide's later passes by its own head. A committed wrong head is
  corrected by `round_close.py correct-head`: a same-attempt successor changing only that head to
  the one the chain reads, refused once one exists, committed or not; `_guide_links` and progress read the attempt through it, with the same
  round, cost and outcomes. See the attribution repair.
- A stop the ledger replay itself returns (a stall) is terminal truth: `resume` keeps the machine
  BLOCKED with that reason (`stop_reason`, `next_attempt: null`), refuses any observation, round,
  replan or implementation report after it, and `round_close.py terminal` attests it as that stop —
  never BOUND or SUCCESS, also with the budget spent. `progress` joins reports by their explicit
  Source/`Source guide`/`Impl guide` link, knows a guide by its `### IMPL-nn:` card heading, follows
  exact target-IV replans both ways, and prints `unavailable — {reason}` (rounds and budget too) for a
  fork, cycle, foreign Goal package or unlinked namesake — never the newest file. A review report
  answered by the compact projection embeds its receipt with `round_close.py cost-receipt` and checks
  it with `preflight --require-cost-receipt` before publication. See the
  [repair record](docs/diagnostics/20260925-1920-stall-terminal-progress-links-cost-receipt.md).
- A legacy historical attestation admits one Goal change: a committed diff that only replaces the
  integer of the whole `**Round bound:** N` line (an operator budget amendment). Every other Goal
  or bound-source byte still refuses; put the amendment's provenance in the parent plan's
  `**Budget decision:**` and the decision register. See the
  [repair record](docs/diagnostics/20260925-0817-legacy-attestation-budget-amendment.md).
- Full-gate reuse is a committed-tree comparison with a declared boundary plus a recorded run
  identity. `tools/round_evidence.py gate-run` runs a whole-tree gate on a clean checkout and prints
  one `full-gate-run-v1` record (argv, measured commit, exit status, log digest, resolved
  executables, declared Python interpreters with a digest of their installed distributions, and a
  fixed environment-selector set stored as SHA-256 digests); the implementation report carries it
  under `## Full-gate runs`. `gate-reuse` (`full-gate-reuse-v2`) treats every changed tracked path
  as a gate input; a lifecycle path leaves the inputs only under a prefix the target gate's owner
  declares unread in a committed `.plumbrule/full-gate-boundary.json`
  (`plumbrule-full-gate-boundary-v1`), read at the compared head and unchanged since the run. With
  `--implementation-report --gate --command` it is `full-gate-reuse-v3`: the committed report must
  hold exactly one exit-0 record at `<R>` with the same argv, and re-probing its executables,
  interpreters and selectors must return identical values. Nothing runs a recorded argv: only a
  recorded interpreter named like `python*` starts the toolkit's identity snippet, through its own
  path and from an empty directory. Draft preflight repeats that comparison for every Global checks
  `reused from` claim from the Verification moment's `Implementation report`; resume of
  committed history passes no root and is unchanged. This repository's whole-tree gate reads
  lifecycle documents (the newest of each role), so its v2 boundary declares no `unread` prefix,
  only `receipt_roles` `implementation` and `verification`: a lifecycle-only commit the dispatcher's
  `--execute --then-commit` makes carries a `Gate-Receipt` trailer, and gate-reuse keeps a report
  path out of the gate inputs when the receipt's digest re-derives from that commit's own diff, the
  role re-derives from the committed blob and its gates cover that role. `ReceiptRoleCensusTests`
  in `tests/test_round_evidence.py` pins every whole-tree reader of report paths inside those
  roles' staged gates. `gate-run` writes the run's environment values beside its log,
  `launch-verify --gate-environment` hands them over, and the verifier reuses the run whenever
  `gate-reuse` v3 with `--environment` admits it, naming that file and its SHA-256 in each reused
  Global checks row, which draft preflight re-checks under its values; a run
  record also binds `git`, `node`, `shellcheck` and every argv file outside the repository. So a
  verifier reruns no whole-tree gate across a report commit (measured on the cut-3 delivery's own
  verification). See the
  [first repair](docs/diagnostics/20260925-0122-gate-reuse-and-committed-report-repair.md) and the
  [identity repair](docs/diagnostics/20260925-1315-full-measurement-ownership-and-gate-identity.md).
- A target's whole-set acceptance sweep has one owner per round, the verifier by default:
  `references/full-measurements.md` owns the rule and is cited only conditionally. `start-impl` and
  its workers run targeted reproductions, the tests their change reaches and the `Final tests:` run
  and quality gates; a new guide records `**Acceptance sweep:**` with its owner, and cards never
  repeat the sweep's total. A project requirement moves the sweep to the implementer, and the
  verifier then reruns it only when reuse is inadmissible; its readings, negative controls,
  falsifiability samples, audit and verdicts never move. Measured: a consumer round ran the same
  78-probe sweep twice, 2,032 s and 2,014 s, over byte-identical code, tests and probes.
- The round bound is fixed for a run and changes only by an explicit operator budget amendment
  (`references/package-intake.md`), which keeps the package identity, spent rounds and decisions.
  An orchestrator-facing protected launch passes explicit model and effort after
  `protected_runtime_record.py --preflight` reads `ready`: the Workflow tool's `agent()` inherits
  the session when they are omitted, and admission then refuses `accepted_model`.
- The `Attempted card subset` contract (field problems plus the three-way equality) binds only a
  report not active at HEAD: untracked, staged-new, a draft, a committed Handoff-less stub, or any
  report when no HEAD exists. A report active at HEAD is immutable history, and its attempted set
  is its Card results (`finding_guard.effective_attempted_cards`, which `round_close.py` resume
  uses). Base-free `open`, `cards` and `closed` stay lenient derivations. The helper's docstring
  enumerates every reader, and `test_every_reader_of_the_attempted_contract_is_enumerated` fails on
  an unlisted one.
- Delivery-flow repairs from the operator's 2026-09-09 answers are executable:
  `resolve_head` compares HEAD without moving it, and durable cost projection accepts
  the template's Cost vector bullet only beside a valid digest-matched receipt.
  `round_close` selects the greatest Iter across repeated and headerless register blocks;
  display, replay and append use that same selection. An omitted wave/admission step
  refuses unless its exact `--skip step=reason` records the intentional omission.
  Both cycle-state roots enter the lifecycle commit dispatcher, whose report reader checks
  new or changed failure rows for a falsifying command and literal result when they claim
  impossibility. Existing rows remain immutable. Guide content readers share the composed
  committed-plus-staged scope: own-card reading paths, guide-time source severity coverage,
  and module-scope AST imports against per-wave ownership. Report-cell readers cover both
  implementation and verification tables; Probe results claims belong to that section.
  Protected admission names the actual orchestrator runtime separately from the executor;
  same-family Codex and Claude routes work, while cross-runtime verification refuses.
  Session notes follow the vault's selective qualification rule; setup owns the generated
  global blocks, and vault manifests are not rewritten to fit the skills.
- **The V3 optimization work is cut over: every candidate mechanic is now the executed default or
  is deleted, and no third state remains.** The `candidate-*` census in `references/*.py` +
  `tools/*.py` reads `0` (from 9); the three shadow tools and their three test modules are gone
  along with `role_d2_integration.py` and the admission-fixtures module (17,332 lines); five routes
  cut over by deleting their control, `candidate-memoized-v3` and `candidate-node-reuse-v3` were
  deleted on measurement, and `candidate-compact-transport-v3` was repaired, measured and deleted —
  its packet carried 9,174 B to transport 2,076 B of originals, 4.42x the material. The non-route
  refusal reason no longer wears the prefix. Mandatory per-invocation context fell with it and both
  ceilings were **lowered** at the cutover — legal only because the derivation that made the ceiling
  an equality was deleted first. Both have since grown back and been re-floored: commit `3d8e8bf`
  raised four family ceilings on an operator decision
  (`docs/audits/operator-findings-20260903-1121-context-ceilings-limit-capability.md#OP-01`) and
  the delegated-launch round (`IMPL-1`/`IMPL-2`/`IMPL-3` of
  `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md`) last
  re-recorded the maxima from a live re-derivation, so `review` is 193,537 B against
  a 214,000 B ceiling and `delivery` is 239,558 B against a 266,000 B ceiling. Every figure in that
  sentence is checked against `tests/fixtures/skill-behaviour/context-budget.json` — the source of
  truth for all five families — by `tests.test_version_consistency`, which also fails when the
  raise commit named here is not the one that fixture's `headroom_rule` names. That rule is now a
  floor, ceiling >=
  measured maximum * 1.10 rounded up to the next 1,000 B, and no longer the equality it once stated. `references/optimization-shadow-contract.md` holds what survived, cited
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
- Protected ordinary measurements request `external-temporary-storage` and `process-inspection`
  explicitly through `plumbrule_workspace` `run-measurement`; the default stays unchanged.
  `references/full-measurements.md` owns the cheap native prerequisite command. The existing
  worktree lease binds a physical outside-Git temp sibling by device/inode and accounts for its
  capacity and cleanup. Only the genuine `/bin/ps` child receives an exact execution exception;
  its caller and other executables retain the write boundary. Host integration readings do not
  replace fresh protected admission or independent verdicts.
  The operator granted two further internal repair cycles without resetting the original
  package or Asystent acceptance counter. Sequential same-card writer admission now requires
  actual Git delivery proof, retaining both receipts; the existing ledger owns finite budget
  amendments. Native sandbox self-tests use fresh same-HEAD host gate evidence bound into
  protected admission, never a broader verifier executor. Fresh protected Astra/ultra verification
  at `f384f85b9073b65647112ed22ce61c1d5a3ab839` verified IMPL-1 (7/7 DoD; full gate 4496 tests,
  12/12 stages); a different protected outcome owner freshly measured all three effects achieved.
  Both independently ran the four unchanged consumer selectors successfully. Verified activation
  at `8443cbf0cf6f8e44a47aa950239fe584f15d782a` ran `./install.sh` from the primary checkout;
  all 60 skill links resolve there. Current delivery and exact consumer commands are in
  `docs/handover/2026-10-01-protected-prerequisites-verified-handover.md`. Asystent remains clean
  at `6841109ca9b6e72e5cc13decaaf6500f4a50917b`, with 14 refs open, 0/2 new acceptance attempts,
  and the unrelated historical 77/78 cause unknown. The old blocked handover retains history;
  the 9-byte skill-headroom reading is an exit-zero warning. No push, release or deployment.
- The managed child boundary is **macOS-only** and says so in `references/review-lifecycle.md`,
  `start-impl` and `impl-verify`. Off Darwin the route refuses before allocation and the card records
  that refusal; the entrypoint contract suite carries a platform guard so a Linux run skips rather
  than failing eight assertions for the wrong reason.
- 31 discovered skills; review areas: code 24, UX 18, conversion 28, legal 24, pragmatic 9. Review state is
  Markdown-authoritative; `finding_guard.py` derives its graph and Git retains history.
- New Codex hooks require manual trust; MCP DNS/Tailscale/SSH status is independent from local memory.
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
- Open review work is derived by `finding_guard.py open`, never stored as a second lifecycle state.
  The [release wrap-up snapshot](docs/context/session-wrap-up-20261213-0928.md) preserves this
  session's exact refs; derive them again before acting. `/open-threads` gives the prioritized view.
- `tests/test_foreign_repo_gate.py` is the end-to-end guard for an external repository; extend it
  when a finding concerns what a target repository encounters.
  Add each consumer-reported chain defect to `CHAIN_MATRIX` in `tests/test_consumer_chain_e2e.py`, with its evidence report as provenance; `unshaped_consumer_reports` enforces the newest-release rule, and `NO_CHAIN_SHAPE` records explicit exemptions.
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
- A context receipt's `previous_ceiling_bytes` is read from the base commit's **own** fixture through
  `git show`, never copied from the predecessor's copy of it, so one wrong link can no longer be
  carried forward for ever behind a green suite. Reader: the `successor_ceiling_commit` argument of
  `context_remeasurement_defects`, with `fixture_ceilings_at_commit`, in
  `tests/test_skill_behaviour.py`.
- `tools/concurrent_test_run.py`'s `child_environment` now builds each child's environment
  explicitly and pops `LIFECYCLE_GATE_SCOPE`, so an operator who exported the staged gate's selector
  in their shell can no longer silently narrow the one gate that must never narrow. Reader:
  `test_the_whole_tree_run_never_inherits_a_gate_scope_selector` in
  `tests/test_concurrent_test_run.py`, which asserts both directions in one test — the selector
  absent, and `COVERAGE_FILE` still pointing at this module's own shard.
## Gotchas

- After publishing the first implementation report on a direct IV replan, reuse the writer
  collection from the result commit. Cover the report and stage commits with
  `round_evidence.round_gaps(..., include_trailing_gap=True)` and validate the union with
  `merge_collections` and `admitted_probe`. Replaying first-attempt admission at this point
  refuses because the attempt is already committed. Bind fresh host evidence at the resulting HEAD.

Detailed operational gotchas are preserved in [`docs/pipeline-notes.md`](docs/pipeline-notes.md).
Shared AI memory currently has eight open findings in
[`docs/audits/vault-review-report-v1.md`](docs/audits/vault-review-report-v1.md); a structurally
valid session receipt is not implementation or verification proof until its repository-local
provenance resolves.
- **A mandatory-path file's binding context-budget family is live-derived.** Pass the file being
  grown as the final argument; the command derives reached families from `invocation_files()` and
  their current maxima from `invocation_bytes()`, with no family or skill selected in advance:
  `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_files,invocation_bytes,load_fixture;t=__import__('pathlib').Path(sys.argv[1]).resolve();f=load_fixture('families.json')['families'];b=load_fixture('context-budget.json')['families'];c=sorted((b[n]['ceiling_bytes']-max(invocation_bytes(s) for s in p['skills'] if t in invocation_files(s)),n) for n,p in f.items() if any(t in invocation_files(s) for s in p['skills']));print(c[0] if c else [])" references/review-lifecycle.md`
- A downgrade is `failed`, `partial`, or `blocked` and needs an `IV-nn` row that names the
  downgraded card in a cell that *is* that ref or ID by itself — any column, never a sentence
  containing it — on a row whose own ID carries the `IV-` prefix; the guard checks coverage per
  card, so an unrelated finding row does not lift it, and prose inside `## Findings` creates no
  identity and never counts. `not checked` is an abstention, not a contradiction, and is
  deliberately outside the rule.
- **The pre-commit hook consults the dispatcher on every commit and fails closed.** Since
  round 29 it asks `lifecycle_gate_dispatch.py` for the staged plan and refuses any path the
  plan classifies `executable` — the toolkit's own source — naming the two admitted routes,
  `--execute --then-commit` and `--commit-index --message-file`. The plan is derived by
  `PLUMBRULE_PYTHON`, else the `python3` on PATH; an interpreter that cannot import the
  toolkit refuses the commit by name instead of admitting it blind. Measured on the bot host:
  `/usr/bin/python3` (3.9) cannot import `markdown_it`, so export `PLUMBRULE_PYTHON` there.
  Merging `main` into a delivery branch before a release (`git merge --no-commit main`) is
  refused for `.claude/settings.json`; commit the merge with `--commit-index --message-file`,
  which keeps both parents.
- **A non-login SSH shell on the bot host has `PATH=/usr/bin:/bin:/usr/sbin:/sbin`.** Its
  global `filter.lfs.required` then finds no `git-lfs`, and every `git add` of an LFS-attributed
  path exits 128 — the managed-probe LFS estimator test errors for a reason that reads like a
  toolkit regression. Prepend `/usr/local/bin` (git-lfs, shellcheck) and `~/.local/bin` (codex)
  before measuring anything there; the host's default `node` on `PATH` is used.
- **The native CLI smoke's 10 s timeout was a macOS first-launch scan, not a hang.**
  `tests/test_terminal_bootstrap_sandbox.py` starts the real `claude` CLI. The first exec of a
  newly written binary waits for the OS security scan, and npm reinstalled the same version every
  30 minutes: 29 scans measured up to 11.92 s, and both retained gate failures coincided with
  10.45 s and 11.92 s scans. Its start bound, shared with the production `--version` check, is
  `terminal_owner.CLAUDE_START_BOUND_SECONDS`; a hang still fails. Keep agents idle while a gated
  commit runs.
- **A behavioural test that reads fixture text is still checked as prose.** A test method that calls
  `read_text` (directly or through a class/module helper) and then `assertIn`/`assertRegex` with a
  literal needle counts as a new prose-presence assertion, and the whole-tree gate fails it
  (`ProseAssertionSubjectTests`). Compare exact values with `assertEqual` (a whole stderr line, the
  one display line), or declare `@assertion_subject(PROSE_CONTRACT_SUBJECT)` when the text itself is
  the subject.
- **Under `--execute --then-commit`, keep each mandatory-path file byte-neutral.** Any
  byte change there moves recorded context figures. `context_budget_rerecord.py apply
  --advance-provenance` can only re-record them from inputs already committed, so a gated commit
  that changes those bytes cannot also pass `tests.test_skill_behaviour`. Otherwise plan the
  two-pass re-record as separate commits.
- **The full gate is throughput-bound, not long-pole-bound.** At 18 jobs its elapsed time is about
  total module-seconds / 18; halving the longest module (608 → 302 s) moved 16.12.78 only 670 →
  656 s, while cutting staged-gate work inside E2E `dispatcher_commit()` calls took 16.12.79 from
  629.8 s to ~380 s (11,333 → 7,041 module-seconds). A speedup must cut work, not shard further. The
  `timestamp` of `~/.local/state/plumbrule/gate-timings.jsonl` is when the log is written, not when a
  module ended — read elapsed time from the runner's own `Ran … in X s` line.
- **Plan ownership assigns a `_2` shard with its base module** (`round_evidence.py plan-admission`):
  `tests/test_finding_guard.py` and `tests/test_finding_guard_2.py` must share one agent. An agent
  line names its cards as `IMPL-a, IMPL-b` only — prose such as `IMPL-2, then IMPL-3` parses as no
  cards; put the order in the wave relations.
- **Multi-wave and EFF closing mechanics.** A non-final `close-round`'s `reach-new` runs
  `default ∩ LANE` of `tests/artifact_layout.py` (16.12.82), so it passes at a green base; modules
  outside the lane that are red under the new layout no longer fail it. The final close takes `--collection` for every earlier wave's `collect.json`, and its
  `--integration-path`/`--integration-repair` pairs must name every path any repair commit of the
  round touched, earlier waves' repairs included, or `collect` refuses "changed outside guide
  ownership". `wave_driver.py prepare` reserves the dispatch itself; a separate
  `inner_redispatch --reserve` first makes it refuse "dispatch already reserved".
  `launch-outcome` refuses while the latest `O(n)` has a non-empty target subset: an IV at or above
  the floor needs its direct target-IV replan (fresh planner, guide Source = the verification
  report, `prepare --verification <it> --cards …`) and a verified round before the closing outcome. A closing outcome that emits an EFF needs `--outcome-accounting`
  (`outcome-entering-ref-accounting-v1`, rows `ref`/`subject`/`prior_cycle_count`/
  `current_cycle_cost`/`provenance`) on `observe` and `resume`, `observe --target-subset` must list
  every still-open target ref, and after a decision row write the next `O(n)` before `resume`.
- **An integration repair to a file the writer commit also touches cannot ride the first close.**
  `round_close.py integrate` refuses a pending declared path any picked writer touches. Let
  `close-round --final` integrate first, then re-run it with the `--integration-path`/
  `--integration-repair` pairs and `--message-file` (a second full gate; B-9 round 3, `27501b78`).
- **A stalled subject closes through a fresh one-card package**, whose card cites the stalled
  `OP-nn` and its card-bound `IV-nn` as additional `**Source:**` refs; its verification closes them
  (B-9b: one round after B-9's stall).
- **Bash-tool commands run under zsh**, where `"$c:tools/x.py"` applies the `:t` modifier to `$c`;
  write `"${c}:tools/x.py"` in `git show` paths.
- **A round that changes `tools/wave_driver.py` still closes with the old code.** `close-round`
  loads the module before it integrates the writers, so a fix to its own steps takes effect from
  the next invocation; a first-run failure the fix addresses is expected and a re-run passes.
- **`writer_checks.py` normally puts `TMPDIR` outside the writer's worktree** at
  `<temp>/plumbrule-writer/<16 hex digits of the toplevel's SHA-256>`, per worktree and outside Git.
  It falls back to the in-worktree scratch only when that directory is unwritable or inside the
  toplevel; tests that need a directory outside Git (`tests.test_finding_guard`,
  `tests.test_round_evidence`'s `decisions.md` case) then fail there and pass on a plain run; treat
  those as harness refusals, never card failures. A whole suite started inside an agent's sandbox
  fails ~7 modules with `Operation not permitted` (writes
  to the primary checkout's `.plumbrule/tmp.noindex/scratch/`) and can leave an empty
  `.git/worktrees/<name>/index.lock` that blocks `git add`; the run of record is `close-round`'s.
- **A heuristic card under `exhaust-all-defects` does not converge on prose requirements.** B-10's
  lexical `perf_hotspots` detector (`IMPL-1`) met all 15 readings from round 2 on, yet each verifier
  pass found new shapes across seven languages (keyword-led `if f(x) {` read as a definition in
  Go/Rust/Swift, Rust `impl Trait for Type` read as a loop, pooled multi-language fixtures letting
  cross-file call sites satisfy a control) until the stall fired and OP-01 was `discharged` (G-452).
  Plan such a card as a finite list of supported shapes, each pinned by a test, with byte room to
  stay readable; never a byte cap within a few bytes of the delivered size.
- **Verifier evidence spelling.** `launch-verify --gate-environment` (and `gate-reuse` v3) needs the
  implementation report's `## Full-gate runs` to hold `full-gate-run-v1` records, not prose, or the
  verifier reruns the whole tree. A probe row whose set difference is empty writes `none` in
  `Reddened`; `none — <reason>` is legal only on a `refused`/`skipped`/`restore-failed` verdict.
  `scratch_workspace.py run-probes` stops a multi-spec call at the first singleton mismatch.
- **A Claude-orchestrated round launches writers only through `wave_driver.py prepare`.** Writers
  started with the plain Agent tool leave no wave capture, so `launch-verify`'s protected admission
  has no writer rows and the verifier stops `pre-admission-blocked-v1`; the only recovery is an
  operator act for `round_evidence.py capture --unadmitted` plus a superseding implementation report
  (B-17 round 1). That blocked report form itself cannot be published today: the report reader
  requires `## Diff review evidence`, which `tools/pre_admission_report.py` forbids — a
  `toolkit-repair` defect. Sign a report only after the staged dispatcher (without commit) shows
  `REPORT_UNSIGNED_DRAFT` as its sole refusal; every byte change after signing costs a new signer.
- **`./install.sh` rewrites the shared `core.hooksPath`** to the relative `hooks` even under an
  isolated `HOME`; in a linked worktree restore the absolute primary-checkout value afterwards.
- **Anti-bloat rule for toolkit repairs and tests.** Consumer-side false refusals default to
  subtractive repair (delete the check, demote non-invariant procedural checks from `REFUSE` to
  `WARN` per `tools/refusal_route.py`, or delete the duplicate reader) rather than adding bypasses.
  Do not add new cross-module census tests that pin literal English refusal or `Next:` prose; test
  error codes and behaviour instead. Internal self-delivery friction below 15 min / 50M tokens per
  cycle closes as `wontfix — below cost threshold`. Consumer repositories run the lightweight
  consumer-core validation profile rather than toolkit self-audit test suites.
