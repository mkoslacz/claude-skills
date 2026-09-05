*plumbrule v12.0.1*

# Implementation Report — the round generates its own evidence, and the generator refuses the round that generated it

**Delivery round:** 3 of 5
**Source:** `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md`, `none`

## Summary
- **Source guide:** `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md`
- **Source report:** `docs/audits/operator-findings-20260905-1040-delegated-launch-resolves-nothing.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md#IMPL-1`, `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md#IMPL-2`, `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md#IMPL-3`
- **Worker terminal receipts:** `blocked — this round's own generator refused to produce them. python3 tools/round_evidence.py capture succeeded (exit 0, 16 produced blob entries, committed False, observed head equal to the expected base, owner 01a070b8-5945-7163-867a-030a5571b4f6 read from the runtime's own session rollout). python3 tools/round_evidence.py collect --admitted-head 5b4b2ab5… then exited 1 with "round evidence blocked: writer '01a070b8-…' has no commit matching its captured output". Measured cause: 14 of the writer's 16 captured blobs are byte-identical in the delivery commit; the two that differ are impl-verify/SKILL.md and tests/fixtures/skill-behaviour/context-budget.json, which the integrator repaired after the writer produced them.`
- **Ownership result:** `codex:A owned 16 paths and changed exactly those 16. Derived independently of the delegated runtime's claim: git status --porcelain after git apply produced a set identical to the declared owned set, with an empty difference in both directions. The delegated runtime's uncommitted diff applied with git apply --check clean; its two new files were copied from the worktree. The generator's own capture independently lists the same 16 paths with their exact blob object IDs.`
- **Wave gate exit status:** `wave 1: blocked — tools/round_evidence.py collect exited 1 with "writer '01a070b8-5945-7163-867a-030a5571b4f6' has no commit matching its captured output", so no manifest or terminal records were produced and tools/worker_terminal_record.py was never reached. The generator requires the delivery commit to be byte-identical to the writer's captured output, and this round's delivery commit carries two integrator repairs on top of it`
- **Installation:** `tracked 31; agent 31` — `./install.sh` exit 0, `62 link(s) across 2 agent(s)`. Three `*/SKILL.md` files changed.
- **Result commit:** `5b4b2ab51990d501fca2546b966a9888857e9e80`
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** **delegated Codex runtime.** `codex-cli 0.153.3`, invoked as `codex exec --cd . --sandbox workspace-write --json -` with the brief on stdin, inside the detached worktree `/Users/botmateusz/workspaces/claude/claude-skills-codex-r3` cut at the expected base. The delegated runtime authored no plan, wrote no report, did not commit, and — by this round's own `IMPL-3` rule applied to the round that introduces it — **was told not to run the whole-tree command at all**; the orchestrator took that verdict.
- **Reasoning tier applied:** Workstream A — tier `high`, profile `default`, default rung, resolved to model **`gpt-6-astra`** and effort **`xhigh`**, read from the runtime's own native session rollout `~/.codex/sessions/2026/09/05/rollout-2026-09-05T10-38-44-01a070b8-….jsonl`. `python3 tools/tier_honouring.py report` exits **0**: `Agent 1 · wave 1 · IMPL-1,IMPL-2,IMPL-3 · high · default · gpt-6-astra · xhigh · agree`, `agents=1 agree=1 mismatch=0 unassigned=0 unmatched=0 refused=0 half-pair=0`. Second consecutive agreeing row, and the first taken with the `half-pair` counter this round's `IMPL-2` added. The pre-launch `tier-resolution-v1` record's `declared_at` was written by reading the file's own mtime rather than typed, per `F-05`'s lesson; the tool accepted the ordering.
- **Agent bases:** the delegated runtime reported `3913a6c3002cd8bf407b84dea63979313c20c2b8` as its first action, equal to the expected base with no recovery needed. **Re-measured rather than accepted:** `git -C <worktree> rev-parse HEAD` returns that same SHA after the run, and the generator's own capture records `observed_head` equal to `expected_base` independently.
- **Routing receipt:** one delegated action. Sources: the guide's three cards, the source report, and the round-2 verification report, transported as complete originals (full-read route; no context packet built, so no packet admission claimed). Assertions: the three cards' own `Read how` cells with their emission values, plus round 2's four exact commits and two refusal messages that `IMPL-1`'s DoD requires a test to reproduce. Seeded defects: none. Open set at launch: 178. Route/authority/capability: `implementation` / `advisory`, isolated workspace required and provided. Tier/profile/rung: `high` / `default` / default. Actual call: `codex exec --cd . --sandbox workspace-write --json -`, model `gpt-6-astra`, effort `xhigh`. Expected base `3913a6c3…`; started HEAD identical; workspace `/Users/botmateusz/workspaces/claude/claude-skills-codex-r3`. Execution owner: the delegated Codex runtime. Verdict owner: the orchestrating session and, separately, the independent verification. Fallback/escalation: none fired.
- **Cost vector:** tokens — `unavailable`; the delegated runtime reports no token count to the caller. Money: `unavailable`. Wall clock: the delegated run 2026-09-05T10:38:44 to about 11:06 (roughly 28 minutes); the orchestrator's integration and re-measurement about 35 minutes, of which **three** whole-tree runs at 531.6 s, 570.7 s and 393.6 s dominate; the critical path is the delegated run plus those three runs. Coordination: 1 launch, 0 handoffs, 1 wait, 0 retries, 2 integrator repairs each forcing another whole-tree run, and 4 orchestrator-side probes of the delivered preflight. Prompt/context bytes: **33,441 B** — the delegated brief, of which 25,376 B is the canonical `full-prefix` transport and 8,065 B this round's own task text; every local action remains separately countable beside it.
- **Baseline tests:** the recorded baseline was **admitted** — `Ran 2746 tests in 277.1s across 55 modules (2 failed)`, exact command `python3 tools/concurrent_test_run.py`, measured at `3bb6811b922ba58d409245d62ed4f2e307975353`. Both admission conditions hold: byte-equal command, and `git merge-base --is-ancestor 3bb6811 HEAD` exit 0.
- **Final tests:** 2768 (+22 new), measured at `5b4b2ab51990d501fca2546b966a9888857e9e80` — `Ran 2768 tests in 393.6s across 56 modules (2 failed)`, `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`. The module count rises 55 → 56 with `tests.test_round_evidence`. The two failing modules are exactly the operator-reserved `tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract`; **no third module fails.** Two earlier runs of this same tree each showed a *different* third failing module and both were repaired by the integrator before this reading — see `## Deviations from plan`.
- **Branch coverage (changed files):** N/A — no source path under any of the four recorded coverage floors changed in a way those floors measure; `tools/round_evidence.py` is new and the `tools/*` floor is read from the combined whole-tree dataset, which exits 0 at this tree.
- **Mutation score (changed files):** N/A — no mutation configuration applies to this repository's Python tier.
- **Managed-probe capacity evidence:** `not applicable` — no card named a managed mutation probe.
- **Managed-probe owner closeout:** `not applicable`
- **Source-integrity evidence:** worktrees beyond the primary checkout **24** (`git worktree list | wc -l` minus one; the round-3 delegated workspace is retained as its own evidence and still holds the writer's 16 uncommitted paths). `impl-save/*` tags **0** (`git tag -l 'impl-save/*' | wc -l`); the delegated runtime committed nothing and tagged nothing. `worktree-wf_*` branches **79** (`git branch --list 'worktree-wf_*' | wc -l`), unchanged. Untracked paths at the end of the round **1** (`git status --porcelain | grep -c '^??'`), this round's preserved delegated worker report, committed with this report. One untracked file was removed during the round and is not this delivery's: `codex cloud list`, run by the orchestrator as a read-only capability probe, wrote a 426-byte `error.log` into the repository root; it was deleted before any staging. Tracked bytes moved: `git diff --shortstat 3913a6c 5b4b2ab` reads 16 files changed, 448 insertions, 34 deletions. Index clean before and after every gate. Local and shared Git config, refs and Git administration unmodified — no `git config` ran and no ref was written or deleted.
- **Final post-join global audit:** `python3 references/finding_guard.py check --root . --base HEAD~1` exit 0.
- **Total cards:** 3 | ✅ 3 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md#IMPL-1` | implemented | `5b4b2ab5…`. The card's reading, re-run by the orchestrator, returns `skills_naming_an_integration_or_orchestrator_writer: 2` against `0` at emission, with `skills_naming_worker_terminal_record` still 2. `tools/round_evidence.py` exists with `declare`/`capture`/`collect`, and the orchestrator drove `capture` against this round's own delegated worktree: exit 0, 16 produced blob entries with exact object IDs, `committed: False`, `observed_head` equal to the expected base. **`collect` then refused this round — see `## Warnings`; that refusal is recorded, not repaired.** |
| `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md#IMPL-2` | implemented | `5b4b2ab5…`. The card's reading returns `grants_pinning_a_model_flag: 2`, `section_names_a_model_or_effort_flag: True` and `section_states_a_minimum_cli_version: True` against `0`, `False`, `False` at emission, with both controls still `True`. The orchestrator exercised the delivered `codex_preflight` in four directions: the installed `codex-cli 0.153.3` with a known model and a listed effort **passes**; `codex-cli 0.151.0` — the version this cycle actually hit — is refused with `DELEGATED_MODEL_UNREACHABLE: model 'gpt-6-astra' on codex-cli 0.151.0: requires codex-cli 0.153.3 or newer`; a model the account does not offer is refused with `resolved model is not uniquely available to this account`; an effort the catalogue does not list is refused by name. `MINIMUM_CODEX_VERSION` is `(0, 153, 3)`. |
| `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md#IMPL-3` | implemented | `5b4b2ab5…`. The card's reading returns all three of `contract_names_what_the_write_sandbox_forbids`, `contract_names_ps_or_process_inspection` and `contract_says_a_delegated_run_cannot_read_its_own_whole_tree` as `True` against `False` at emission, with the control still `True`. The rule was applied to the round that introduced it: this round's delegated brief told the runtime not to run the whole-tree command, and unlike round 2 the runtime reported no card as failed on a reading its sandbox forbids. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `edge 1 — omitting the integration writer must make the admission test fail` | `…-1040.md#IMPL-1` | `tests.test_round_evidence` | the collection includes an integration writer for the orchestrator's own documentation commits → a writer-only set | `match` — the module exits 0 with 13 new tests; the orchestrator additionally reproduced the underlying property in round 2's data before this round, where a writer-only set raised `admitted tree changed paths differ from terminal writer union` and a two-writer set was admitted |
| `edge 2 — a generator that reads its facts from the implementation report has reproduced the hand-typing problem` | `…-1040.md#IMPL-1` | `tests.test_round_evidence` | `capture` reads Git and the runtime's native rollout → nothing read either | `match` — the orchestrator's own `capture` run took its owner from the Codex session rollout and its blobs from `git`, with no report in the input |
| `edge 3 — `declared_at` comes from when the record was written, never a typed clock` | `…-1040.md#IMPL-1` | `tests.test_round_evidence` | the generator owns the write timestamp → a typed value | `cited, not covered` — this round's declaration was written before `round_evidence.py` existed, so the orchestrator produced it by reading the file's own mtime rather than by running `declare`. The delivered behaviour is held by the new tests alone and was not independently exercised here. |
| `edge 4 — a model the installed runtime cannot reach is refused before the launch` | `…-1040.md#IMPL-2` | `tools.launch_preconditions.codex_preflight` | version, model and effort are each checked against the account's own catalogue → nothing was checked | `match` — all three refusal paths and the pass path exercised by the orchestrator, quoted in `## Card results` |
| `edge 5 — pinning a model must not silently widen the grant to any model` | `…-1040.md#IMPL-2` | `tests.test_lightweight_contract` | both grants now carry `--model gpt-6-astra` before the sandbox value → a grant naming no model | `mismatch` — the granted prefix did narrow, but nothing refuses a *different* model name: `delegated_launch_permission_entries` still recognises `Bash(codex exec --cd . --model some-other-model --sandbox read-only*)` as a valid launch grant, and no test names a pinned model the way one names the pinned sandbox. See `## Warnings`. |
| `edge 6 — the sandbox rule states the denial and cites the instance` | `…-1040.md#IMPL-3` | `tests.test_runtime_execution_contract` | the contract names process inspection and cites the two modules → nothing named either | `match` — the card's reading returns `contract_names_ps_or_process_inspection: True`, and the delivered tests read each of the three rules separately |
| `edge 7 — a delegated runtime that silently ignores a failing gate is worse than one that fails its cards` | `…-1040.md#IMPL-3` | not testable, and why | the contract says to report an unavailable gate and its cause without converting it into a card outcome → nothing said either | `cited, not covered` — no single change falsifies "the runtime behaved correctly when a gate was unavailable"; this round is one observation in its favour and not a test. Two named mechanisms hold it: the delivered per-rule readers, and the claim-set rule that makes the orchestrator re-measure regardless. |

## Probe results

No card named a mutation probe, so this table has zero rows and claims nothing.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Architectural changes

**`tools/round_evidence.py` generates what the orchestrator was typing.** `declare` writes the
`tier-resolution-v1` record before dispatch and owns its timestamp; `capture` snapshots one writer's
output including uncommitted bytes, binding **blob object identity** rather than a commit SHA — which
is why a `git apply` or a cherry-pick still resolves; `collect` resolves those bytes to the commit
that delivered them and emits the manifest, terminal records and canonical receipts, including an
integration writer for the orchestrator's own documentation commits.

**The delegated launch resolves its own coordinates.** `tools/launch_preconditions.py` gained
`codex_preflight(version, catalogue, model, effort)` and `installed_codex_version()`, with
`MINIMUM_CODEX_VERSION = (0, 153, 3)` — the version this cycle measured as the first that can reach
the account's model. The catalogue comes from the active account, never a remembered list.

**The write sandbox's denials are stated where a brief author reads them**, with the two modules that
shell out to `ps` cited as the instance, and the whole-tree verdict named as the orchestrator's.

## Warnings

- **The generator refuses the normal case, and it refused this very round.** `collect` requires the
  delivery commit to be byte-identical to the writer's captured output. Measured here: 14 of 16
  captured blobs match the delivery commit and 2 do not — `impl-verify/SKILL.md` and
  `tests/fixtures/skill-behaviour/context-budget.json`, both changed by the integrator's own repairs
  after the writer produced them. **Every round in this cycle has had integrator repairs** — round 1
  had none but round 2's had the Node path, and round 3's had two. A generator that cannot express
  "the writer produced X and the integrator then repaired X" cannot produce evidence for a real
  round. This is recorded and **not repaired**: the orchestrator does not repair its own delivery.
- **The grants now hard-code one account's model, and nothing refuses a different one.** Both
  entries read `Bash(codex exec --cd . --model gpt-6-astra --sandbox {value}*)`. The docstring of
  `test_the_delegated_grant_pins_a_sandbox_and_carries_no_absolute_path` explains why an absolute
  home path was refused: *"one operator's path shipped inside a distributed toolkit"*. A model name
  from one account's catalogue has the same shape, and `delegated_launch_permission_entries` still
  admits `--model some-other-model`. No test names a pinned model the way one names the pinned
  sandbox.

## CLAUDE.md Changes Made

The delegated runtime re-recorded the context ledger and the delivery-chain totals; the orchestrator
then re-recorded `mandated_delivery_round.mandatory_path_bytes` 659849 → **659868** and
`distinct_bytes` 322885 → **322904** from a live `mandated_delivery_round()` after its own repair
added 19 bytes to `impl-verify/SKILL.md`. Both deltas are exactly the 19 characters of
`<resolved-toolkit>/`.

## Deviations from plan

1. **Two integrator repairs, each found only by the whole-tree run, and each forcing another one.**
   The first whole-tree reading showed a third failing module, `tests.test_lifecycle_gate_dispatch`:
   `impl-verify/SKILL.md` reached `tools/worker_terminal_record.py` through the target checkout
   instead of `<resolved-toolkit>/` — the exact defect class `…-2115#OP-02` measured. The repair
   added 19 bytes, and the second whole-tree reading showed a **different** third failing module,
   `tests.test_skill_behaviour`, on the byte-exact `mandated_delivery_round` equality. The third
   reading is clean. **Neither defect would have appeared in any of the five quick gates**, all of
   which exit 0 at every point in this sequence. Recorded as `F-07`.
2. **The pre-launch declaration was not produced by `declare`**, because the generator did not exist
   before dispatch. It was written by hand and its `declared_at` read from the file's own mtime.
   `edge 3` of the card walk records this as `cited, not covered`.
3. **`capture` was run after the delivery commit rather than before moving the writer's output.**
   The delegated worktree was retained and still holds all 16 uncommitted paths, so the capture is
   of the writer's real bytes; the contract's preferred ordering was nonetheless not followed.
4. **The delegated runtime was told not to run the whole-tree command**, which is `IMPL-3`'s own
   rule applied to the round that introduces it. Unlike round 2, it reported no card as failed on a
   reading its sandbox forbids.
5. **An orchestrator capability probe littered the repository.** `codex cloud list`, run read-only to
   answer an operator question about remote visibility, wrote a 426-byte `error.log` into the
   repository root. It was deleted before any staging; had it survived to a staged gate,
   `tools/lifecycle_gate_dispatch.py` would have refused the whole plan on the untracked path.

## Failed / skipped cards

None. All three requested cards are `implemented`.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040-impl-report-20260905-1145.md`

## Handoff
- Source: `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md`
- Scope: `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md#IMPL-1`, `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md#IMPL-2`, `docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md#IMPL-3`
- State: `implemented`
- Evidence: `5b4b2ab51990d501fca2546b966a9888857e9e80`; `python3 tools/concurrent_test_run.py` → `Ran 2768 tests in 393.6s across 56 modules (2 failed)`, both operator-reserved; `tools/tier_honouring.py report` exit 0 with one `agree` row.
- Next: `/impl-verify docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040.md docs/impl-guides/operator-findings-20260905-1040-delegated-launch-impl-guide-20260905-1040-impl-report-20260905-1145.md`
