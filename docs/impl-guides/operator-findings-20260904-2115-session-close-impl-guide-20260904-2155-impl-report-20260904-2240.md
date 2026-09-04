*plumbrule v12.0.1*

# Implementation Report — a delegated launch that may write, and the gate that decides after a wave

**Delivery round:** 1 of 5
**Source:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`, `none`

## Summary
- **Source guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Source report:** `docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md#IMPL-1`, `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md#IMPL-2`
- **Worker terminal receipts:** `blocked — the wave gate refused before emitting any receipt. python3 tools/worker_terminal_record.py --manifest … --terminal-records … --changed-inventory … --expected-base 0f8dfd5dfcd0eb5b851844b67beb35807ce25687 --workspace-mode isolated exited 1 with "worker terminal receipt blocked: worker 'worker:A' final HEAD differs from expected base". The worker obeyed references/runtime-execution.md's isolated-worktree rule and committed, so its final head is f113f6caf727347173159190c2e28a3ea10097fa and cannot equal the base. Recorded as F-03.`
- **Ownership result:** `worker:A owned ten paths and changed exactly those ten. Derived independently of the worker's claim from git diff --name-status -z 0f8dfd5dfcd0eb5b851844b67beb35807ce25687 f113f6caf727347173159190c2e28a3ea10097fa: .claude/settings.json, CLAUDE.md, references/baseline-allowlist.md, references/runtime-execution.md, references/worker-execution-protocol.md, start-impl/SKILL.md, tests/fixtures/skill-behaviour/context-budget.json, tests/test_lightweight_contract.py, tests/test_runtime_execution_contract.py, tests/test_skill_behaviour.py. The global changed-path union equals that validated set: one worker, no overlap possible. The worker commit's parent is exactly the expected base.`
- **Wave gate exit status:** `wave 1: blocked — tools/worker_terminal_record.py exited 1, "worker terminal receipt blocked: worker 'worker:A' final HEAD differs from expected base"; the gate requires final_head == expected_base (tools/worker_terminal_record.py:581) and the isolated-worktree rule requires the worker to commit, so the two contracts cannot both hold`
- **Installation:** `tracked 31; agent 31` — `./install.sh` exit 0, `31 skill(s) linked`, `62 link(s) across 2 agent(s)`. `start-impl/SKILL.md` changed, so the set was reinstalled.
- **Result commit:** `8669d926987c187e31c4e5b2557ca5e5c529aecf`
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** Claude Code. Two launch calls were available — the `Agent` tool and `Workflow(script) -> agent(prompt, {model, effort, isolation})`. The Workflow call was used because it is the only one that takes a per-agent `effort` and an `isolation` selector, and this guide's plan assigns a tier. **Isolated workspace:** one git worktree per agent, `.claude/worktrees/wf_78c2fd53-9a8-1`.
- **Reasoning tier applied:** Workstream A — tier `high`, profile `default`, default rung. Resolved to model **`opus`** (the harness alias; the session's exact model id is `claude-opus-5`) and effort **`xhigh`**, both passed **per-agent** on the launch call, not inherited from the orchestrating session. The pre-launch `tier-resolution-v1` record declared them before the launch. **The harness's own launch record carries the model and not the effort**, so `tools/tier_honouring.py check` could compare only half the pair and returned `refused` rather than `agree`; that is a property of the record the harness writes, not a degradation of this launch, and it is recorded as F-04. No card resolved off-table, no mixed bundle, no uplift.
- **Agent bases:** Agent 1 reported `ad535d725f7b1cf7d554490ba93410717676c511` as its first own-workspace HEAD — a clean ancestor of the expected base, the documented normal case for a worktree cut from a stale ref. It ran `git merge --ff-only 0f8dfd5dfcd0eb5b851844b67beb35807ce25687` and reported the new HEAD as exactly the expected base, then proceeded. **Re-measured by the orchestrator rather than accepted:** `git log -1 --format='%P' f113f6ca…` returns `0f8dfd5dfcd0eb5b851844b67beb35807ce25687`, so the delivered commit's parent *is* the expected base.
- **Routing receipt:** one worker action. Sources: this guide's `IMPL-1` and `IMPL-2` plus `docs/audits/operator-findings-20260904-2115-session-close-what-is-not-yet-planned.md`, transported as complete originals (full-read route; no context packet was built, so no packet admission was claimed). Assertions: the two cards' own `Read how` cells, carried verbatim with their emission values. Seeded defects: none. Open set at launch: 177. Route/authority/capability: `implementation` / `advisory`, isolated workspace required and provided. Tier/profile/rung: `high` / `default` / default. Actual call: `Workflow(script) -> agent(prompt, {model: 'opus', effort: 'xhigh', isolation: 'worktree'})`. Expected base `0f8dfd5dfcd0eb5b851844b67beb35807ce25687`; started HEAD `ad535d72…` then fast-forwarded to the base. Workspace `.claude/worktrees/wf_78c2fd53-9a8-1`. Execution owner: the launched worker. Verdict owner: the orchestrating session and, separately, the independent verification that follows. Fallback/escalation: none fired.
- **Cost vector:** tokens — 243,872 subagent tokens for the wave (runtime-reported), 95 tool uses; the orchestrator's own tokens are not separately reported by this runtime and are `unavailable`. Money: `unavailable` — this runtime reports no monetary figure. Wall clock: wave 1 agent 1,140,033 ms (19 min 0 s); orchestrator integration and re-measurement about 14 min, of which the whole-tree run is 294.8 s; the critical path is the single agent plus the whole-tree run. Coordination: 1 launch, 0 handoffs, 1 wait, **2 discarded launches** — one stopped because its brief was passed as the literal string `SEE_FILE` through the `args` channel, one stopped to re-route the wave to Codex — plus 1 delegated launch attempt that failed on the runtime (see `## Deviations from plan`). Prompt/context bytes: **33,850 B** — the worker brief, of which 24,899 B is the canonical `full-prefix` transport and 8,951 B this round's own task text; every local action remains separately countable beside it.
- **Baseline tests:** the **recorded baseline was admitted** — `Ran 2728 tests in 296.2s across 55 modules (2 failed)`, exact command `python3 tools/concurrent_test_run.py`, measured at `6a973ff1f7f0713beee2a9e495f2a8dab842aef9`. Both admission conditions hold: that command is byte-equal to the whole-tree command this invocation ran, and `git merge-base --is-ancestor 6a973ff HEAD` exits 0. A live whole-tree run was taken anyway as the final reading, and it does not contradict the baseline.
- **Final tests:** 2735 (+7 new), measured at `8669d926987c187e31c4e5b2557ca5e5c529aecf` — `Ran 2735 tests in 294.8s across 55 modules (2 failed)`, `python3 tools/concurrent_test_run.py` with Node 22 (`v22.22.3`) on `PATH`. The two failing modules are exactly the operator-reserved `tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract`; **no third module fails**. Of the 17 `FAIL:` lines, **none names an artifact this round produced** — every `docs/` path they name is a pre-existing committed artifact. Neither module was widened, baselined or narrowed.
- **Branch coverage (changed files):** N/A — the only `.py` files changed are test modules, and no source path under any of the four recorded coverage floors was touched.
- **Mutation score (changed files):** N/A — no mutation configuration applies to this repository's Python tier.
- **Managed-probe capacity evidence:** `not applicable` — no card named a managed mutation probe.
- **Managed-probe owner closeout:** `not applicable`
- **Source-integrity evidence:** worktrees beyond the primary checkout **23** (`git worktree list | wc -l` minus one; 24 before this round removed the probe checkout and ran `git worktree prune`). `impl-save/*` tags **0** (`git tag -l 'impl-save/*' | wc -l`; 3 before — `impl-save/A` from this wave plus the leftovers `impl-save/B1` and `impl-save/B2`, each confirmed present in `main` by its own `cherry picked from commit <sha>` annotation before deletion). `worktree-wf_*` branches **79** (`git branch --list 'worktree-wf_*' | wc -l`), a count this round did not change; the parked-delivery read at `O(0)` established that all 79 are content-integrated. Untracked paths at the end of the round **1** (`git status --porcelain | grep -c '^??'`), this round's own preserved workstream report, committed with this report. Tracked bytes moved by the delivery: `git diff --shortstat 0f8dfd5 8669d92` reads 10 files changed, 401 insertions, 105 deletions. Index clean before and after every gate; nothing was staged that this session did not create. Local and shared Git config, refs and Git administration unmodified — no `git config` ran and no ref outside `refs/tags/impl-save/*` was written or deleted.
- **Final post-join global audit:** `python3 references/finding_guard.py check --root . --base HEAD~1` exit 0 — `finding guard: ok (1003 findings, 955 cards, 177 open); 883 artifacts in scope, 883 Git-visible, 0 changed since the base`.
- **Total cards:** 2 | ✅ 2 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none — the two cards share a file set and an agent, not a root cause.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md#IMPL-1` | implemented | `8669d926987c187e31c4e5b2557ca5e5c529aecf`; the card's own reading, re-run by the orchestrator on the integrated tree, returns `{'codex_grants': 2, 'pinned_sandboxes': ['read-only', 'workspace-write'], 'any_can_write': True}` against `{'codex_grants': 1, 'pinned_sandboxes': ['read-only'], 'any_can_write': False}` at emission, with `read-only` still present. `delegated_execution_defects(references/runtime-execution.md)` returns `[]`. `python3 -m unittest tests.test_lightweight_contract tests.test_runtime_execution_contract tests.test_skill_behaviour tests.test_version_consistency` exits 0. |
| `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md#IMPL-2` | implemented | `8669d926987c187e31c4e5b2557ca5e5c529aecf`; the card's own reading, re-run by the orchestrator, returns `{'files_naming_the_whole_tree_run_as_deciding': 2, 'control_verdict_vocabulary_exists': True, 'scanned': 83}` against `0` at emission, and the two hits are exactly `references/worker-execution-protocol.md` and `start-impl/SKILL.md`. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `edge 1 — a grant pinning danger-full-access is refused by the admitted set, not merely absent` | `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md#IMPL-1` | `tests.test_lightweight_contract` `delegated_grant_defects` | the worker extracted `delegated_grant_defects(entries)` so the planted entry `Bash(codex exec --cd . --sandbox danger-full-access*)` is actually executed against the reader → previously the assertions read only the live settings file and the planted entry was unreachable | `match` — reported by the worker and re-run green by the orchestrator inside the four-module run; the helper exists at `tests/test_lightweight_contract.py` and the module exits 0 |
| `edge 2 — a launch naming no --sandbox still falls outside every granted prefix` | `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md#IMPL-1` | `tests.test_lightweight_contract.AllowlistContractTests.test_a_delegated_launch_omitting_the_pinned_sandbox_is_not_granted` | the test's `len(granted) == 1` became one grant per admitted value, each refusing a sandbox-less launch → the two-grant world | `match` — module exits 0 with both grants present |
| `edge 3 — deleting the never-commits rule reddens a named reader` | `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md#IMPL-1` | `tests.test_runtime_execution_contract` `delegated_execution_defects` via `DELEGATED_NEVER_COMMITS` | the clause was added to the reader's per-clause list → a deletion now returns a non-empty defect list | `match` — `delegated_execution_defects` returns `[]` on the shipped text and the clause is one of the constants it reads separately |
| `edge 4 — growing references/runtime-execution.md without re-recording the review maximum reddens with a byte figure` | `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md#IMPL-1` | `tests.test_skill_behaviour.test_the_recorded_family_maximum_matches_a_live_remeasure` | review 146,602 → 147,299 B and delivery 173,555 → 175,693 B re-recorded once after both cards' edits were final, across the fixture, the `FLOW_SPEED_CONTEXT_REMEASUREMENT_HISTORY` mirror and the `CLAUDE.md` ledger sentence → the stale values | `match` — `tests.test_skill_behaviour` and `tests.test_version_consistency` both exit 0, which they cannot do on a stale figure because the assertion is a byte-exact equality |
| `edge 5 — a sentence naming the whole-tree run as deciding but listing no quick gate does not satisfy the reader` | `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md#IMPL-2` | `tests.test_lightweight_contract` `whole_tree_verdict_defects` | the new reader reads **both** halves — the deciding sentence and the named quick gates → nothing read either | `match` — the reader exists and the module exits 0; six new tests accompany it |
| `edge 6 — the existing verdict-of-record sentence and gate_repetition_defects stay intact in both files` | `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md#IMPL-2` | `tests.test_lightweight_contract` `gate_repetition_defects` (`GateRepetitionBoundTests`) | nothing was removed; the new rule sits beside the old sentence → n/a | `match` — `gate_repetition_defects` stays green in the same module run, and the `IMPL-2` reading's negative control `control_verdict_vocabulary_exists` is still `True` |
| `edge 7 — the new sentence must not contradict the recorded Fast lane paragraph five lines below` | `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md#IMPL-2` | not testable, and why | a closing clause was added that calls a fast lane a fast signal, which is what the new rule already names it → an unqualified "the whole-tree run decides" that would read as contradicting the opt-in paragraph | `cited, not covered` — two named independent mechanisms hold it: the new reader requires the quick-gate half of the sentence, and `references/gate-depth.md` `## Admission and demotion` independently records that no gate point earned a depth below `full`. No single change falsifies the *absence of a contradiction* between two paragraphs, so this is deliberately not a runner verdict. |

## Probe results

No card named a mutation probe, so this table has zero rows and claims nothing.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Architectural changes

Two shared mechanisms landed, both named in the guide's `New Patterns` table.

**A delegated launch's admissible sandbox is now chosen by task class rather than pinned to one
value.** `.claude/settings.json` carries one grant per admitted value — `read-only` for a question
or probe, `workspace-write` for artifact-producing execution — and `danger-full-access` is
admissible for neither and still refused by name in `references/baseline-allowlist.md`'s
`## NOT included`. The admitted set replaced a scalar constant in `tests/test_lightweight_contract.py`
(`DELEGATED_PINNED_SANDBOX` → `DELEGATED_PINNED_SANDBOXES`), and the grant reader was extracted into
`delegated_grant_defects(entries)` so a planted grant can actually be executed against it.

**A delegated runtime never commits; the orchestrating session commits on its behalf.** The reason
is structural and was measured before this round: a linked worktree's index lock resolves under the
primary checkout, outside what `--sandbox workspace-write` makes writable, so `git add` exits 128.
The rule is now in `references/runtime-execution.md` with its own reader clause.

**The whole-tree run is the gate that decides a wave; a green quick gate is a fast signal, never a
verdict.** Carried in the same words by `start-impl/SKILL.md` and
`references/worker-execution-protocol.md`, with the `c619a3d` measurement and the five quick gates
named, and read by the new `whole_tree_verdict_defects` over both copies.

## Warnings

- **Two gates on the integrator's mandatory path refuse the shape this repository documents**, and
  each has now been observed once. `tools/worker_terminal_record.py` requires
  `final_head == expected_base` while the isolated-worktree rule requires the worker to commit
  (F-03); `tools/tier_honouring.py check` needs an `effort` the harness's launch record does not
  carry (F-04). Neither is a two-occurrence refactor yet, but both are on every future wave's path.
- The `#### Reading at guide time` of `IMPL-1` is a fragile regular expression:
  `--sandbox (\S+?)\*?\)` requires the sandbox value to be the last token before the trailing `*`.
  A future grant that appends a flag after it makes the finding's own observable raise
  `AttributeError` rather than report a wider sandbox. The card's `What to do` names this; the
  constraint now binds every later grant.

## CLAUDE.md Changes Made

The `## Current state` context-ledger sentence was re-recorded from a live re-derivation: `review`
146,602 → **147,299 B** against its 214,000 B ceiling, `delivery` 173,555 → **175,693 B** against
255,000 B. The sentence previously attributed the last live re-derivation to commit `94310f2`, which
this re-record falsifies and which a worker cannot replace with its own unmade commit; it now names
this guide's `IMPL-1`/`IMPL-2` instead of a hash. `CONTEXT_LEDGER_RAISE`, which reads only the
ceiling-raise commit `3d8e8bf`, is untouched. The published bullet naming the delegated launch's
pinned sandbox follows the new task-class rule.

## Deviations from plan

1. **The wave was not delegated to Codex, and the reason is not the one every artifact in this
   repository names.** Both `references/runtime-execution.md` and
   `docs/cycle-state/HANDOVER-20260904-2125.md` record the `read-only` sandbox grant as the single
   blocker on delegated implementation. Measured at `0f8dfd5` in a worktree cut for the purpose:
   `codex exec --cd . --sandbox workspace-write --json -` exited **1** with
   `The 'gpt-6-astra' model requires a newer version of Codex`. `~/.codex/config.toml` pins
   `model = "gpt-6-astra"`, the installed CLI was `codex-cli 0.151.0`, and eight alternative model
   names probed under the **granted** `--sandbox read-only` prefix each returned
   `is not supported when using Codex with a ChatGPT account`. **A round that had already fixed the
   sandbox grant would still not have run.** Recorded as F-02 and D-05. The wave therefore ran on
   the harness executor, which is a change of executor identity and not of the role split: the
   orchestrating session authored the guide, committed, and verifies. The operator upgraded the CLI
   during this round — `codex-cli 0.153.3`, probe now prints `model: gpt-6-astra` then `OK` — so
   every wave from the next one on is delegated.
2. **The wave gate produced no receipt** (F-03), so `Worker terminal receipts` records the exact
   blocked reason rather than a canonical `worker-terminal-receipt-v1`. `Wave gate exit status`
   records `wave 1: blocked — {exact reason}`, which the protocol names as the only legal absence.
3. **`tools/tier_honouring.py check` returned `refused`, not `agree`** (F-04). The comparison ran
   and its full row is recorded above; the coordinate it could not read is absent from the record
   the harness writes.
4. **Context-budget families were live-derived rather than taken from the card's bullet 8.** The
   bullet names `review` and `delivery`. `references/baseline-allowlist.md` also binds the `memory`
   family, but `vault-review` — memory's maximum carrier — does not read it, so the memory maximum
   did not move and no memory re-record was owed. Derived, not assumed.
5. **`tests/test_runtime_execution_contract.py::test_recovery_block_proceed_anchor_rejects_the_wrong_iv23_occurrence`
   pins byte and line offsets into `references/runtime-execution.md`**, and `IMPL-1`'s added lines
   sit above them. That test's own docstring requires the offsets be re-derived rather than assumed;
   they were re-derived from the shipped text — `(32543, 461, [614])` → `(33240, 470, [623])` — and
   the docstring's prose updated to match. The file is inside the workstream's owned set.
6. **A competing reading inside `IMPL-1`, resolved toward the falsifiable half.** Bullet 2 asks the
   contract to say `--sandbox danger-full-access` is admissible for neither; bullet 3 asks to keep
   `danger-full-access` in the `assertNotIn(f"--sandbox {wider}", reference)` loop, which the literal
   string would break. The contract reads "the widest value, `danger-full-access`, is admissible for
   neither" — the rule stated, the launch spelling still absent — and the loop arm survives as a
   single `assertNotIn("--sandbox danger-full-access", reference)`. The rejected reading was to write
   the literal and drop the arm, which bullet 3 forbids.
7. **`DELEGATED_PINNED_SANDBOX` was renamed `DELEGATED_PINNED_SANDBOXES`.** The card requires it
   become the admitted set and a set under a singular name reads as a scalar. Nothing outside that
   module referenced it.
8. **Node on the default `PATH` is v26.0.0 and the suite refuses any major but 22**, so both the
   worker's and the orchestrator's whole-tree runs prepended `/usr/local/opt/node@22/bin`
   (`v22.22.3`). No file changed for it. `PYTHONPATH` and `VIRTUAL_ENV` were left untouched
   throughout; `python3` is 3.14.5.
9. **Two launches were started and discarded before the one that ran.** The first passed the worker
   brief as the literal string `SEE_FILE` through the `args` channel and was stopped within seconds;
   the second was stopped deliberately to re-route the wave to Codex, before the attempt in
   deviation 1. Neither wrote to the repository. They are counted in the cost vector.

## Failed / skipped cards

None. Both requested cards are `implemented`.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-impl-report-20260904-2240.md`

## Handoff
- Source: `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- Scope: `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md#IMPL-1`, `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md#IMPL-2`
- State: `implemented`
- Evidence: `8669d926987c187e31c4e5b2557ca5e5c529aecf`; `python3 tools/concurrent_test_run.py` → `Ran 2735 tests in 294.8s across 55 modules (2 failed)`, both operator-reserved.
- Next: `/impl-verify docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-impl-report-20260904-2240.md`
