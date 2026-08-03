# Runtime execution adapter

Read this when a guide is about to be executed by more than one agent, or when a card declares a
capability requirement. A card states what the work *needs*; this file decides how the active runtime
*provides* it. The mapping rules here name no vendor model — model names age, and a stale list
silently downgrades work. The one deliberate exception is the dated advisory calibration table
below, which says when it was measured and never overrides what the runtime enumerates.

## Step 1 — detect the runtime

Inspect what this session actually exposes, in this order:

1. **The agent API.** Is there a call that launches a sub-agent at all? Read its parameter list.
   Two questions decide everything below: does it accept a **workspace-isolation** parameter, and
   does it accept a **model or reasoning-effort** selector — and which values does that selector
   accept right now?
2. **The install path this skill was loaded from** — `~/.claude/skills/…` or `~/.codex/skills/…`.
   Corroborating evidence only; a symlinked skill can be read from either.
3. **The repository's entry file** is not a runtime signal here. This toolkit ships both `CLAUDE.md`
   and `AGENTS.md`, so their presence proves nothing about who is running.

If detection stays ambiguous after (1), **ask the user one question** and record the answer in the
implementation report. Never guess a capability — a wrong guess is discovered only after agents have
already written to the wrong place.

## Step 2 — map the reasoning tier

Cards carry `**Reasoning tier:** high | standard | economy`, never a model name. Resolve the tier
against the options the runtime offers **in this session**:

| Runtime | Where the tier is applied | If no selector exists |
|---|---|---|
| Claude Code | the sub-agent launch call's model / reasoning parameter, using the values that call accepts right now | run at the session's own setting and record it |
| Codex | the collaboration or agent API's reasoning-effort selector, using the values it accepts right now | run at the session's own setting and record it |
| any other | the equivalent selector on its agent API | run at the session's own setting and record it |

Rules:

- Enumerate the accepted values at run time; do not carry a list in this file.
- `high` maps to the strongest generally available option, `standard` to the default one.
- `economy` maps to a cheap-but-capable option and exists only for well-specified, tightly scoped
  work — exact DoD, ≤3 files, revert-checkable tests — where the guide's precision and independent
  verification carry the quality burden. Never use it for planning or verification cards; when
  uncertain, keep `standard`.
- A verification card resolves at a tier at least as strong as the tier the card it verifies was
  implemented at, and never at `economy`.
- A tier that cannot be mapped **degrades to the strongest available option** and the degradation is
  recorded in the implementation report. A missing tier never fails the round.
- Where a mapping is genuinely unknown, resolve it at run time or ask. Do not invent a capability
  this repository cannot verify.

Capability requirements work the same way. `**Requires:** isolated workspace` means the card's files
would otherwise be written by two agents at once; if the runtime cannot provide isolation, satisfy the
requirement with the shared-directory path below or move the card into its own round — do not ignore it.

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
  reason, and record that reason with the resolved combination in the implementation report:
  `Fable 5 xhigh/high` over `Opus 5 xhigh` only when the card creates a pattern other cards depend
  on, redesigns a guard or lifecycle contract (the twice-burned narrow-guard class), resolves
  genuine design ambiguity the guide left to the executor, or adversarially verifies `high`-tier
  work; `Opus 5 medium` over `Sonnet 5 xhigh` when the workstream is short and latency-sensitive or
  leans on base-model judgment across modules rather than reasoning volume; `Luna xhigh` over
  `Sol high` when the card sits near the `economy` boundary and cost dominates. No named reason →
  first-listed.
- **A runtime with a model selector but no effort selector** (e.g. an agent API whose launch call
  accepts only a model name) collapses each combination to its model: the effort half degrades to
  the session's own setting and is recorded as degradation (the existing rule), and the model
  choice becomes the only lever — the within-row default still applies, so the cheaper first-listed
  model wins unless a named reason escalates.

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
merging the next agent. After the round, run the full suite, commit
`chore: merge round {N} [{card IDs}]`, then delete the `impl-save/*` tags. The round commit is
mandatory before the next round starts. A round that dies before its cleanup leaves tags behind:
sweep any leftover `impl-save/*` tags at the start of the next round — confirm each tagged commit
is merged or superseded, then delete it — before creating new ones.

Report a lost worktree prominently and immediately — agent id, workstream, cards, what it reported
doing, the recovery attempted, and the wasted duration — rather than burying it in a summary.

## Shared working directory

The safe path for a runtime without isolation. It is **first-class, not degraded**: it front-loads
the same file-ownership discipline that makes an isolated round mergeable at all.

1. **Declare disjoint ownership before launch.** Every agent receives an explicit list of the files
   it owns. No path appears in two lists. Cards whose scopes cannot be split go to the same agent or
   to different rounds.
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
order, one card at a time. The implementation report must say the round ran sequentially, so a later
reviewer does not read the absent parallelism as lost work.

## Mandatory HEAD precondition

Applies to every mode, including the isolated one.

1. The orchestrator names the **expected base commit** in every agent prompt.
2. Each agent's **first action**, before reading or writing anything else, is
   `git -C <repo> rev-parse HEAD`, and it reports that commit.
3. The orchestrator compares. On a mismatch that agent **stops** until the base is resolved; it does
   not start work on a tree that is not the one planned against.

Why it is mandatory rather than advisory: in the 2026-08-02 round, two of three agents were
provisioned worktrees checked out at `8c86eae` — a lineage-era commit in which the guide being
implemented and `references/finding_guard.py` do not exist. Both detected it only because they
happened to look. A stale base produces plausible work against the wrong code and is very hard to
notice afterwards; the check costs one command.

## What the implementation report must record

- the detected runtime, and how it was detected (or that the user was asked);
- the workspace mode actually used;
- the tier applied per workstream and any degradation;
- the HEAD each agent reported, and any mismatch and its resolution.
