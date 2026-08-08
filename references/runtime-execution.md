# Runtime execution adapter

Read this when a guide is about to be executed by more than one agent, or when a card declares a
capability requirement. A card states what the work *needs*; this file decides how the active runtime
*provides* it. The mapping rules here name no vendor model — model names age, and a stale list
silently downgrades work. The one deliberate exception is the dated advisory calibration table
below, which says when it was measured and never overrides what the runtime enumerates.

**Delivery-round boundary.** Runtime guide execution waves schedule one `/start-impl` attempt; they
never define or consume a Review Cycle `delivery_round` by themselves. That round is the whole
implementation attempt plus its fresh independent verify: the first attempt after a guide and each
dirty repair attempt count separately, while a clean outcome does not.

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
- A verification card resolves at a tier at least as strong as the tier the card it verifies was
  implemented at, and never at `economy`.
- A **mixed-tier agent** is a plan defect the planner is required not to emit (`impl-guide/SKILL.md`
  Step 4). A bundle a plan knowingly kept and said so runs at the strongest tier among its cards —
  the `max()` a bare tier range hides — and the implementation report names the cards that were
  uplifted and the guide-execution-wave boundary the split would have cost. This is the only home of that rule;
  planner and executor cite it.
- **Choosing between launch calls is part of the mapping.** Where the session offers both a call
  that carries a per-agent effort behind an explicit user opt-in to multi-agent orchestration and
  one that does not: the turn already carries the opt-in → use the finer call and resolve effort per
  card; no opt-in and the plan spans **more than one tier** → **stop and ask** for it, naming
  exactly which cards resolve off-table without it; no opt-in and the guide execution wave is single-tier →
  proceed on the simpler call and **ask for nothing**, because nothing is lost. The opt-in is per
  turn and is never carried over from a previous guide execution wave.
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
- **A card that fails is re-attempted one step up, once.** The step is the next tier while one
  exists (`economy` → `standard` → `high`); at `high` there is no fourth tier, so the step is the
  within-row alternative named under *Advisory calibration*, where a prior `failed` outcome is
  itself a named escalation reason. One step per card per guide execution wave, never a retry loop: a card that
  fails at the top of its ladder stays `failed` and is reported exactly as today. A verification
  card's ladder starts at its floor (the verification-card rule above). The ladder answers
  *difficulty* only — a failure caused by a plan defect (a missing dependency, a wrong path) goes
  back to the guide, not up a tier. The implementation report names the failed attempt, the step
  taken, and the failure as the escalation reason in its `Reasoning tier applied` field.
- Where a mapping is genuinely unknown, resolve it at run time or ask. Do not invent a capability
  this repository cannot verify.

Capability requirements work the same way. `**Requires:** isolated workspace` means the card's files
would otherwise be written by two agents at once; if the runtime cannot provide isolation, satisfy the
requirement with the shared-directory path below or move the card into its own guide execution wave — do not ignore it.

## Advisory calibration (measured 2026-08-03)

The mapping rules above stay model-name-free; this table is the one deliberate exception — dated
advisory calibration for the two families this toolkit runs on today. The runtime's enumerated
values always win: consult the table only after Step 2 has listed what the session actually
accepts, pick the strongest available match, and record any degradation in the implementation
report (the existing rule). Revisit the table when either vendor ships a new family.

| Tier | Claude family ($/MTok in/out) | GPT-5.6 family ($/MTok in/out) |
|---|---|---|
| `high` | Opus 5 at `xhigh` ($5/$25) or Fable 5 at `xhigh`/`high` ($10/$50) | Sol at `xhigh`/`max` ($5/$30) |
| `standard` | Sonnet 5 at `xhigh` ($3/$15) or Opus 5 at `medium` | Sol at `high` or Luna at `xhigh` ($1/$6) |
| `economy` | Haiku 4.5 ($1/$5) — **no `effort` parameter; sending one errors** — or Sonnet 5 at `low` | Luna at `xhigh`/`medium` |

- Terra ($2.50/$15) is deliberately skipped: Luna and Sol sit on the Pareto frontier ahead of it,
  so every Terra configuration has an equal-or-better Luna or Sol setting.
- Luna at `xhigh` beats Opus 4.8 on the Artificial Analysis Coding Agent Index at roughly a quarter
  of the cost — that, not Terra, is the economical implement-tier pick.
- A runtime exposing neither family follows the generic rule unchanged: strongest available option,
  degradation recorded.
- **Within a row, the first-listed combination is the default.** Both options are usually available
  in the same session, so availability alone does not decide. Pick the alternative only for a named
  reason, and record that reason with the resolved combination in the implementation report. The
  primary reason is evidence, not prediction: **a prior attempt at this tier produced a `failed`
  outcome** — that buys `Fable 5 xhigh/high` over `Opus 5 xhigh` for the re-attempt alone, **and
  only at `high`**: below `high` the ladder's own tier step already carries a failed card to the
  next tier, so a prior failure there is the escalation itself, never a within-row reason — the
  same scoping applies to the `economy` row's alternative. The only other route to either
  alternative is a card that is genuinely architectural or structurally unusual, or that carries
  complexity a careful reading cannot dissolve — redesigning a guard or a lifecycle contract is the
  worked example; being important, being depended on, or verifying someone else's work is not. A
  reason that matches most of a guide execution wave's cards is evidence the reason is too loose, not that the
  guide execution wave is hard: record that and re-measure the wording. `Opus 5 medium` over `Sonnet 5 xhigh`
  answers a short, latency-sensitive workstream — never a prior failure, which escalates to `high`
  instead. `Luna xhigh` over `Sol high` is a cost move rather than an escalation: take it when the
  card sits near the `economy` boundary and cost dominates. No named reason → first-listed.
- **A launch call with a model selector but no effort selector** collapses each combination to its
  model. Step 2 governs the effort half; here only the within-row default applies, so the cheaper
  first-listed model wins unless a named reason escalates.

## Step 3 — choose the workspace mode

| Runtime provides | Mode | Who commits |
|---|---|---|
| parallel agents **and** workspace isolation | isolated workspace | each agent, then the orchestrator merges |
| parallel agents, no isolation | shared working directory | the orchestrator only |
| no parallel agents | single-agent sequential | the single agent |

**Never fake isolation.** An agent told it is isolated will commit, tag, reset, and clean — in a
shared tree that destroys the other agents' work. State the real mode in every agent prompt, and
record the mode used in the implementation report.

## Isolated workspace

Each agent gets its own checkout, so agents may share file scope.

Every agent prompt must carry the commit rule:

> You are running in an isolated git worktree. When all your work is done you MUST commit it with
> `feat: {workstream summary} [{card IDs}]`. Then:
> 1. `git status` — the tree must be clean; if a hook rejected the commit, fix and retry.
> 2. `git rev-parse HEAD` — note the hash.
> 3. `git tag impl-save/{workstream-letter} HEAD` — worktree cleanup deletes branches but not tags,
>    so this is what keeps the commit reachable.
> 4. Report the hash under `Commit:`. Never report a hash while `git status` is dirty.

Recovery order when an agent finishes, times out, or crashes:

1. `git tag -l "impl-save/*"` — survives cleanup, most reliable.
2. The reported hash — `git cat-file -t <hash>`.
3. The agent's worktree branch — `git log <branch> --oneline`, salvage what is there.
4. The worktree directory — copy changed files out while it still exists.
5. Nothing found → declare the loss immediately and re-implement; do not wait for the merge phase.

Merge with `git cherry-pick impl-save/A` (or the raw hash). On conflict: prefer the agent's version
inside its own card scope, reconcile shared files by hand, resolve architectural disagreements before
merging the next agent. After the guide execution wave, run the full suite, commit
`chore: merge guide-execution-wave {N} [{card IDs}]`, then delete the `impl-save/*` tags. The wave
commit is mandatory before the next guide execution wave starts. A wave that dies before its cleanup leaves tags behind:
sweep any leftover `impl-save/*` tags at the start of the next guide execution wave — confirm each tagged commit
is merged or superseded, then delete it — before creating new ones.

Report a lost worktree prominently and immediately — agent id, workstream, cards, what it reported
doing, the recovery attempted, and the wasted duration — rather than burying it in a summary.

## Shared working directory

The safe path for a runtime without isolation. It is **first-class, not degraded**: it front-loads
the same file-ownership discipline that makes an isolated guide execution wave mergeable at all.

1. **Declare disjoint ownership before launch.** Every agent receives an explicit list of the files
   it owns. No path appears in two lists. Cards whose scopes cannot be split go to the same agent or
   to different guide execution waves.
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

## Mandatory HEAD precondition

Applies to every mode, including the isolated one.

1. The orchestrator names the **expected base commit** in every agent prompt.
2. Each agent's **first action**, before reading or writing anything else, is
   `git -C <repo> rev-parse HEAD`, and it reports that commit.
3. The orchestrator compares. On a mismatch that agent **stops** until the base is resolved; it does
   not start work on a tree that is not the one planned against.

Why it is mandatory rather than advisory: in the 2026-08-02 delivery attempt, two of three agents were
provisioned worktrees checked out at `8c86eae` — a lineage-era commit in which the guide being
implemented and `references/finding_guard.py` do not exist. Both detected it only because they
happened to look. A stale base produces plausible work against the wrong code and is very hard to
notice afterwards; the check costs one command.

## What the implementation report and verification report must record

- the detected runtime, and how it was detected (or that the user was asked);
- which sub-agent launch call was used, and why, when the session offered more than one;
- the workspace mode actually used;
- the tier applied per workstream, resolved to a **named model and a named effort**, and whether
  that effort was per-agent or inherited — never the word "inherited" alone;
- any tier that degraded, any card that resolved off-table, and the cards uplifted by a
  knowingly-kept mixed bundle, each with what it resolved to;
- the HEAD each agent reported, and any mismatch and its resolution;
- a verification report additionally records the implementing tier it read from the
  implementation report — `not stated` where that report is missing or omits it; an unreadable
  tier is an abstention, not a failure.
