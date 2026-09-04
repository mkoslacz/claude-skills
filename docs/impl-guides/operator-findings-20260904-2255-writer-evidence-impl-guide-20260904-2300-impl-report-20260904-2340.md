*plumbrule v12.0.1*

# Implementation Report — writer evidence binds provenance, and the barrier is published

**Delivery round:** 2 of 5
**Source:** `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300.md`, `none`

## Summary
- **Source guide:** `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300.md`
- **Source report:** `docs/audits/operator-findings-20260904-2255-writer-evidence-is-unreachable.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300.md#IMPL-1`, `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300.md#IMPL-2`
- **Worker terminal receipts:** `blocked — the wave gate refused this round's own shape. python3 tools/worker_terminal_record.py --manifest … --terminal-records … --changed-inventory … --expected-base ace79f793c435a211f7d6af97602ad8e07bc72a9 --root . --workspace-mode isolated exited 1 with "worker terminal receipt blocked: writer 'codex:A' provenance changed paths differ from terminal commit", and re-running it with --workspace-mode shared --shared-serial returned the identical refusal. The delegated writer did not commit, as references/runtime-execution.md now requires of a delegated runtime, so its final_head is the expected base and the new provenance check compares the base against itself: tools/worker_terminal_record.py:597 computes _tree_paths(before, after) over base and head, which is the empty set for a non-committing writer while the record claims twelve changed paths.`
- **Ownership result:** `codex:A owned twelve paths and changed exactly those twelve. Derived independently of the delegated runtime's claim from git diff --name-status -z ace79f79… HEAD and compared against the declared owned set: identical, and the set difference outside the owned set is empty. The global changed-path union equals that validated set: one writer, no overlap possible. The delegated runtime's uncommitted diff applied to the primary checkout with git apply --check clean.`
- **Wave gate exit status:** `wave 1: blocked — tools/worker_terminal_record.py exited 1 with "writer 'codex:A' provenance changed paths differ from terminal commit" in both isolated and shared modes; the provenance check this round's own IMPL-1 introduced admits a writer that committed and refuses one that did not`
- **Installation:** `tracked 31; agent 31` — `./install.sh` exit 0, `62 link(s) across 2 agent(s)`. `start-impl/SKILL.md` changed.
- **Result commit:** `3bb6811b922ba58d409245d62ed4f2e307975353`
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** **delegated Codex runtime.** `codex-cli 0.153.3`, invoked as `codex exec --cd . --sandbox workspace-write --json -` with the brief on stdin, inside the detached worktree `/Users/botmateusz/workspaces/claude/claude-skills-codex-r2` cut at the expected base. The launch is inside the granted prefix `Bash(codex exec --cd . --sandbox workspace-write*)` that this cycle's preceding round added. **The delegated runtime authored no plan, wrote no report and did not commit**; the orchestrating session authored the guide, integrated with `git apply`, committed, and dispatches the independent verification.
- **Reasoning tier applied:** Workstream A — tier `high`, profile `default`, default rung. Resolved to model **`gpt-6-astra`** and effort **`xhigh`**, both read from the runtime's **own native session rollout**, not from the caller: `~/.codex/sessions/2026/09/04/rollout-2026-09-04T23-01-06-01a06e39-….jsonl`. `python3 tools/tier_honouring.py report --guide … --records …` exits **0** with `Agent 1 · wave 1 · IMPL-1,IMPL-2 · high · default · gpt-6-astra · xhigh · agree`, `agents=1 agree=1 mismatch=0 unassigned=0 unmatched=0 refused=0 half-pair=0`. **This is the first agreeing tier row this cycle has produced**, and it is agreeing on the delegated runtime specifically: `F-04` measured that the harness's own launch record carries the model and not the effort, and a Codex rollout carries both. No degradation, no mixed bundle, no off-table card.
- **Agent bases:** the delegated runtime reported `ace79f793c435a211f7d6af97602ad8e07bc72a9` as its first action, equal to the expected base with no recovery needed — the orchestrator cut the worktree at that exact commit rather than letting a provisioning harness pick a ref. **Re-measured rather than accepted:** `git -C <worktree> rev-parse HEAD` returned that same SHA after the run, and `git -C <worktree> status --porcelain` listed exactly the twelve owned paths as modified and nothing else.
- **Routing receipt:** one delegated action. Sources: the guide's `IMPL-1` and `IMPL-2`, the source report, and the round-1 verification report the guide exists to unblock, all transported as complete originals (full-read route; no context packet was built, so no packet admission is claimed). Assertions: the two cards' own `Read how` cells with their emission values, plus the exact four commit SHAs and two refusal messages of round 1 that `IMPL-1`'s first DoD bullet requires a test to reproduce. Seeded defects: none. Open set at launch: 179. Route/authority/capability: `implementation` / `advisory`, isolated workspace required and provided. Tier/profile/rung: `high` / `default` / default. Actual call: `codex exec --cd . --sandbox workspace-write --json -`, model `gpt-6-astra`, effort `xhigh`. Expected base `ace79f793c435a211f7d6af97602ad8e07bc72a9`; started HEAD identical; workspace `/Users/botmateusz/workspaces/claude/claude-skills-codex-r2`. Execution owner: the delegated Codex runtime. Verdict owner: the orchestrating session and, separately, the independent verification that follows. Fallback/escalation: none fired.
- **Cost vector:** tokens — `unavailable`; the delegated runtime reports no token count to the caller and its `--json` stream carries none, which is the figure a delegated round structurally cannot verify about itself. Money: `unavailable`. Wall clock: the delegated run 2026-09-04T23:01:06 to 23:22 (about 21 minutes, from the session-rollout stamp to the marker file); the orchestrator's integration and re-measurement about 15 minutes, of which the whole-tree run is 277.1 s and the two sandbox-suspect modules 159.8 s; the critical path is the delegated run plus the whole-tree run. Coordination: 1 launch, 0 handoffs, 1 wait, 0 retries, 2 gate re-runs against round 1's preserved inputs as the fix's own end-to-end check. Prompt/context bytes: **35,318 B** — the delegated brief, of which 25,376 B is the canonical `full-prefix` transport and 9,942 B this round's own task text; every local action remains separately countable beside it.
- **Baseline tests:** the recorded baseline was **admitted** — `Ran 2735 tests in 294.8s across 55 modules (2 failed)`, exact command `python3 tools/concurrent_test_run.py`, measured at `8669d926987c187e31c4e5b2557ca5e5c529aecf`. Both admission conditions hold: the command is byte-equal to the whole-tree command this invocation ran, and `git merge-base --is-ancestor 8669d92 HEAD` exits 0. A live run was taken anyway as the final reading and does not contradict it.
- **Final tests:** 2746 (+11 new), measured at `3bb6811b922ba58d409245d62ed4f2e307975353` — `Ran 2746 tests in 277.1s across 55 modules (2 failed)`, `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`. The two failing modules are exactly the operator-reserved `tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract`; **no third module fails.** The delegated runtime reported **four** failing modules and named the two extra ones as sandbox artifacts; re-measured outside its sandbox, `python3 -m unittest tests.test_scratch_workspace_contract tests.test_managed_probe_entrypoint_contract` exits **0** with `Ran 130 tests in 159.837s OK`. Its diagnosis was correct and its count was not, which is exactly what the claim-set rule exists for.
- **Branch coverage (changed files):** the delegated runtime reported a scoped run of `protected_runtime_record 82%, worker_terminal_record 69%, tier_honouring 96%`. **Not re-measured by the orchestrator and therefore recorded as a claim, not as evidence.** None of the four recorded coverage floors covers `tools/protected_runtime_record.py`, `tools/worker_terminal_record.py` or `tools/tier_honouring.py` individually; the `tools/*` floor of 83% is read from the combined whole-tree dataset and is not this figure.
- **Mutation score (changed files):** N/A — no mutation configuration applies to this repository's Python tier.
- **Managed-probe capacity evidence:** `not applicable` — no card named a managed mutation probe. The delegated runtime reports that a probe diagnostic it attempted refused before allocation and reported a clean owner closeout; no probe row is claimed anywhere in this report.
- **Managed-probe owner closeout:** `not applicable`
- **Source-integrity evidence:** worktrees beyond the primary checkout **24** (`git worktree list | wc -l` minus one; 23 before this round added `claude-skills-codex-r2`, which is retained as the delegated runtime's workspace and its evidence). `impl-save/*` tags **0** (`git tag -l 'impl-save/*' | wc -l`); the delegated runtime committed nothing and tagged nothing, so this round created none. `worktree-wf_*` branches **79** (`git branch --list 'worktree-wf_*' | wc -l`), unchanged by this round. Untracked paths at the end of the round **1** (`git status --porcelain | grep -c '^??'`), this round's own preserved delegated worker report, committed with this report. Tracked bytes moved by the delivery: `git diff --shortstat ace79f79 3bb6811` reads 12 files changed, 593 insertions, 54 deletions. Index clean before and after every gate; nothing was staged that this session did not create. Local and shared Git config, refs and Git administration unmodified — no `git config` ran and no ref was written or deleted.
- **Final post-join global audit:** `python3 references/finding_guard.py check --root . --base HEAD~1` exit 0.
- **Total cards:** 2 | ✅ 2 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300.md#IMPL-1` | implemented | `3bb6811b922ba58d409245d62ed4f2e307975353`. The card's own reading, re-run by the orchestrator, returns `start_impl_states_the_writer_barrier: True` against `False` at emission, with `blocked_on_writer_owners` unchanged at 9 as the card requires. **The end-to-end check the DoD asks for was run against round 1's own preserved wave-gate inputs**: the identical manifest, records, NUL-safe inventory and expected base that exited 1 now exit **0** and emit a canonical `worker-terminal-receipt-v1`. The guarantee is not given away: substituting a commit the writer did not produce still exits 1 with `writer 'worker:A' provenance HEAD is unreachable from expected base`. |
| `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300.md#IMPL-2` | implemented | `3bb6811b922ba58d409245d62ed4f2e307975353`. The card's own reading, re-run by the orchestrator, returns `tool_names_a_half_pair_runtime: True` against `False` at emission, with `records_carrying_effort` still `0` and `records_carrying_model` still `545` — the card puts no field into a record written outside this repository. The tool's summary line now carries a `half-pair` counter, and the delegated runtime recorded its decision that a half-pair comparison **fails** the gate rather than reporting. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `edge 1 — a writer row naming a commit whose tree no admitted writer produced is refused` | `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300.md#IMPL-1` | `tests.test_worker_terminal_record` | round 1's preserved records with `final_head` replaced by `6a973ff1f7f0713beee2a9e495f2a8dab842aef9`, a commit that writer did not produce → the true `f113f6ca…` | `match` — exit 1, `writer 'worker:A' provenance HEAD is unreachable from expected base`, executed by the orchestrator against the delivered tool |
| `edge 2 — deleting the barrier paragraph reddens a named test` | `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300.md#IMPL-1` | `tests.test_runtime_execution_contract` | the barrier text is now read by a named clause reader → nothing read it | `match` — the module exits 0 on the delivered text and the card's own reading returns `start_impl_states_the_writer_barrier: True` |
| `edge 3 — the nine already-blocked verification reports are immutable and their count does not move` | `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300.md#IMPL-1` | the card's own `Read how` | no change to any file under `docs/` → n/a | `match` — `blocked_on_writer_owners` reads 9 before and after |
| `edge 4 — a wave with two or more writers still requires the union of changed paths to account for the delivered tree` | `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300.md#IMPL-1` | `tests.test_worker_terminal_record` | the per-writer provenance comparison is `_tree_paths(before, after) != set(paths)` per writer, and the global union check is retained → the single equality | `cited, not covered` — the orchestrator's own end-to-end replay used one writer, so the multi-writer arm is held by the delivered unit tests alone and was not independently exercised here. An independent verification should exercise it. |
| `edge 5 — a record carrying neither coordinate is distinct from one carrying the model alone` | `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300.md#IMPL-2` | `tests.test_tier_honouring` | the summary line gained a `half-pair` counter beside `refused` → one undifferentiated `refused` | `match` — the orchestrator drove both cases against the delivered tool: the Codex `--json` stream, which carries neither coordinate, prints `launch record states no model, effort` and `refused=1 half-pair=0`; round 1's harness record, which carries the model alone, printed `states no effort` before this change |
| `edge 6 — a half-pair outcome that silently exits 0 is the failure, not a fix` | `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300.md#IMPL-2` | `tests.test_tier_honouring` | the named half-pair outcome exits 1 → `refused` exited 2 without naming the case | `match` — the delegated runtime recorded the decision explicitly and the counter is present in the delivered summary line |
| `edge 7 — no default or inferred effort is substituted` | `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300.md#IMPL-2` | `tests.test_tier_honouring` | absent effort is preserved as null → n/a | `match` — the Codex `--json` record resolves to `-` for both coordinates rather than to a default, printed verbatim in the orchestrator's own run |

## Probe results

No card named a mutation probe, so this table has zero rows and claims nothing.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Architectural changes

**Protected admission binds what a writer produced, not the SHA it produced it at.** The delegated
runtime chose Reading A of `IMPL-1` and recorded why it rejected Reading B: no documented commit
sequence preserves HEAD equality, so naming a workspace mode in which the old rule is reachable was
not available. A writer row is now checked by its terminal receipt plus Git ancestry plus an exact
changed-path comparison against the commit it names. The guarantee survives — an arbitrary commit is
still refused, by name.

**`start-impl/SKILL.md` publishes the barrier it was violating.** It ordered a wave commit and a
report commit after the writer's terminal event and stated the barrier nowhere; an integrator broke
a rule it had never been shown.

**A mandatory gate distinguishes "cannot read half its subject" from "cannot read its subject".**
`tools/tier_honouring.py` carries a `half-pair` outcome and counter, and fails on it.

## Warnings

- **The provenance fix admits a writer that commits and refuses one that does not**, and the
  non-committing shape is the one `references/runtime-execution.md` now mandates for a delegated
  runtime — the shape this very round used. `tools/worker_terminal_record.py:597` compares
  `_tree_paths(before, after)` where `before` and `after` are both the expected base for a
  non-committing writer, so the comparison is the empty set against the writer's real changed paths.
  Measured in both `isolated` and `shared --shared-serial` modes with identical refusals. This is
  recorded here rather than repaired: the orchestrator does not repair its own delivery, and an
  independent verification is the right place for it to become a finding.
- The `Branch coverage` figures in this report are a delegated claim the orchestrator did not
  re-measure, and are labelled as such rather than dropped.

## CLAUDE.md Changes Made

The `## Current state` context-ledger sentence was re-recorded from a live re-derivation: `review`
147,299 → **148,906 B** against its 214,000 B ceiling, `delivery` 175,693 → **178,234 B** against
255,000 B. Ceilings unchanged. The delegated runtime records that its first re-record omitted the
top-level maxima and the mandated-round totals and that it corrected them; the corrected values are
what the whole-tree run then accepted, since
`test_the_recorded_family_maximum_matches_a_live_remeasure` asserts a byte-exact equality.

## Deviations from plan

1. **The delegated runtime reported both cards `FAILED` and the orchestrator records both
   `implemented`.** Its own summary reads "0 implemented to full DoD, 2 failed acceptance; both code
   changes delivered", and the acceptance it failed was the whole-tree gate reading **four** failing
   modules. Two of those four are `tests.test_scratch_workspace_contract` and
   `tests.test_managed_probe_entrypoint_contract`, which it named as sandbox artifacts
   (`PermissionError: [Errno 1] Operation not permitted: 'ps'`). Re-measured outside the sandbox
   they exit 0 with `Ran 130 tests in 159.837s OK`, and the integrated whole-tree run reads 2 failed,
   both operator-reserved. **The delegated runtime's diagnosis was right and its verdict was wrong**,
   which is precisely the case `## Delegated execution`'s claim-set rule exists for.
2. **The wave gate refused this round's own shape** (see `Warnings`), so `Worker terminal receipts`
   records the exact blocked reason and `Wave gate exit status` records
   `wave 1: blocked — {exact reason}`, the only legal absence.
3. **The pre-launch tier-resolution record carried a mistyped `declared_at`.** It stated
   `2026-09-04T23:05:00+02:00` while the file was written at `23:01:05` and the launch started at
   `23:01:06`; `tools/tier_honouring.py` correctly refused with `declared resolution is not earlier
   than the launch it describes`. The field was corrected **to the file's own recorded write time**,
   read from its mtime — not backdated to make a check pass — and the check then exits 0 with
   `agree`. The ordering it asserts was true throughout; only the typed value was wrong.
4. **The delegated runtime could not write a session note**: "the local vault is outside writable
   roots. Memory MCP requires approval, unavailable under policy never." Nothing in this round
   depended on it, and no memory was written on its behalf.
5. The delegated runtime reports that an earlier full run read 5 failing modules and that it repaired
   the extra one by declaring the new test's gate scope, and that intermediate targeted runs had 2
   and 13 failures which it repaired. Only the final integrated run is the verdict of record.

## Failed / skipped cards

None. Both requested cards are `implemented`.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300.md docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300-impl-report-20260904-2340.md`

## Handoff
- Source: `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300.md`
- Scope: `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300.md#IMPL-1`, `docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300.md#IMPL-2`
- State: `implemented`
- Evidence: `3bb6811b922ba58d409245d62ed4f2e307975353`; `python3 tools/concurrent_test_run.py` → `Ran 2746 tests in 277.1s across 55 modules (2 failed)`, both operator-reserved; round 1's preserved wave-gate inputs replayed against the delivered tool exit 0.
- Next: `/impl-verify docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300.md docs/impl-guides/operator-findings-20260904-2255-writer-evidence-impl-guide-20260904-2300-impl-report-20260904-2340.md`
