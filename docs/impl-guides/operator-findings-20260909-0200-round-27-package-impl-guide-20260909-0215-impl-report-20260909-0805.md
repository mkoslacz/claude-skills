*plumbrule v14.0.0*

# Implementation Report — the round-27 package

**Delivery round:** 27 of 50 (`D-12`)
**Source:** `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md`, `none`

> **This report was written by the round's independent verifier, not by its implementer.**
> Round 27 was delivered across three waves on 2026-09-09 and its implementation report was never
> written: the round went straight from integration into the round-28 repair sequence because 35
> tests were red. This document is reconstructed **after the fact, from the evidence retained on
> disk** — the four writer commits, the four writer captures, the three per-wave records
> directories, the four worker briefs, and the round's final collection — plus measurements the
> author took himself at `2704e1e`. Every figure below is either a measurement taken by this author
> or a quotation of a retained artifact named beside it; nothing is recalled from a session this
> author did not run. It is weaker evidence than an implementer's own report, and the fields it
> could not recover are recorded as `blocked` with their exact reason rather than filled in.

## Summary
- **Source guide:** `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md`
- **Source report:** `docs/audits/operator-findings-20260909-0200-round-27-package.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-1`, `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-2`, `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-3`, `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-4`
- **Worker terminal receipts:** two canonical `worker-terminal-receipt-v1` records exist and are retained verbatim in the round's final collection `…/scratchpad/round27/collected-final.json` — the wave-3 writer `01a083d0-a245-73e3-8b5d-c2bd79e370a2` (`cards: ["IMPL-4"]`, `expected_base 1067350`, `final_head 75d667d`, `terminal_state complete`, `workspace_closeout clean`) and the integration writer `orchestrator:integration-r27` (`cards: []`, `expected_base 40dcac7`, `final_head 2704e1e`). For the wave-1 and wave-2 writers: **blocked — no collection was generated for those waves at the time, and none can be generated now.** `round_evidence.py collect` requires an integration capture covering each wave's admitted union; waves 1 and 2 were cherry-picked onto `main` without their own integration capture, and the only integration captures retained (`capture-src.json` at `3bd6bf0`, `capture-guide.json` at `3453398`, `capture-int-final.json` at `40dcac7`) cover the source commit, the guide commit and the final admission, never wave 1 or wave 2. What does exist for those writers is their raw captures — `capture-w1-1.json` (Agent 1, base `9ef3905`, 2 produced entries), `capture-w1-2.json` (Agent 2, base `9ef3905`, 10 entries), `capture-w2-3.json` (Agent 3, base `45d9039`, 3 entries) — each `terminal_state`-complete in its own `records-w{N}/agent-{n}-native.jsonl`.
- **Integration writer:** `python3 tools/round_evidence.py capture --root . --expected-base 40dcac78334cd6bc282249cbfcbb224b81edf2c1 --integration-owner orchestrator:integration-r27`, retained as `…/scratchpad/round27/capture-int-final.json`; its `final_head` is `2704e1e`, this report's result commit.
- **Ownership result:** validated by `round_evidence.py` at `2704e1e` for the wave-3 writer and the integration writer: the wave-3 writer's 26 changed paths are exactly the subset of `IMPL-4`'s declared Scope it touched, and the integration writer's 10 paths are exactly the round's `integration_declaration`, each carrying a nonempty `integration_repair` reason. For waves 1 and 2 the ownership union was re-derived by this author from Git rather than from a collection: `git show --stat` gives `db486ca` = `tools/round_evidence.py`, `tests/test_round_evidence.py` (both in `IMPL-1`'s Scope, 2 of 2); `45d9039` = the ten files `IMPL-2`'s Scope names, 10 of 10; `49726c9` = `impl-guide/SKILL.md`, `references/impl-guide-areas-10-18.md`, `tests/test_skill_behaviour.py`, 3 of 3. No writer changed a path outside its card's declared Scope.
- **Wave gate exit status:** wave 1: blocked — no `python3 tools/worker_terminal_record.py` run was captured for this wave and none can be reconstructed: the round retained only the `codex-wave-v1` launch record (`launch-w1.out`, `WAVE_EXIT=0`, both agents `terminal_state: complete`) and the two writer captures, and the per-wave collection the gate consumes cannot be generated (see **Worker terminal receipts**). wave 2: blocked — same reason; `launch-w2.out` records `WAVE_EXIT=0` and Agent 3 `terminal_state: complete`. wave 3: blocked — same reason, and the launcher itself exited non-zero: `launch-w3.out` records `WAVE_EXIT=1` with `launch-w3.err` reading `codex wave blocked: [Errno 17] File exists: '…/round27/wave3.json'`, a bookkeeping collision on the wave file after the agent thread `01a083d0-a245-73e3-8b5d-c2bd79e370a2` had already run to `terminal_state: complete`; the retained `wave3-stale-0335.json` is the earlier file that caused it.
- **Installation:** tracked 30; Agent-1 not-recorded-during-the-round; Agent-2 not-recorded-during-the-round; Agent-3 not-recorded-during-the-round; Agent-4 not-recorded-during-the-round. `./install.sh` was not recorded by the round and this author did not run it, because running it writes into the tree under verification. The tracked count is this author's own measurement at `2704e1e`: 30 tracked `*/SKILL.md`, each with its `references` symlink present.
- **Result commit:** `2704e1e` — the four writer commits (`db486ca`, `45d9039`, `49726c9`, `40dcac7`), the wave-2 integration commit `618784b`, and the ten declared integration repairs above them.
- **Toolkit version:** 14.0.0
- **Runtime and workspace mode:** **Codex**, `--sandbox workspace-write`, one detached worktree per card under `…/scratchpad/round27/worktrees-w{N}/`, launched by `tools/codex_wave.py` (`schema: codex-wave-v1`). Isolated workspace; the delegated runtime committed nothing — the orchestrating session committed the returned bytes.
- **Reasoning tier applied:** all four cards `high` / profile `default`, each resolved live to **`gpt-5.6-sol` at effort `ultra`** (`resolution_reason: resolved: gpt-5.6-sol/ultra from high/default`) and recorded before dispatch in `records-w{N}/tier-resolution.json` (`schema: tier-resolution-v1`; `declared_at` 2026-09-08T22:52:51Z, 2026-09-09T00:35:31Z, 2026-09-09T01:38:03Z). `python3 tools/tier_honouring.py check --guide <this guide> --records <records-w{N}>` re-run by this author at `2704e1e`: **exit 0 for all three waves**.
- **Agent bases:** Agent 1 and Agent 2 at `9ef3905`; Agent 3 at `45d9039`; Agent 4 at `1067350`. Each equals its wave's declared base (`base-w1.txt`, `base-w2.txt`, `base-w3.txt`); no mismatch and no recovery.
- **Routing receipt:** delegated implementation, Codex, `--sandbox workspace-write`, four launches through `codex_wave.py` with per-wave `calls.json`, `model-list.json` and `tier-resolution.json`; expected base per wave as above; started HEAD equal to expected base in every case; workspace isolated; execution owner the four Codex threads, verdict owner the orchestrating session; no fallback and no escalation recorded.
- **Cost vector:** tokens `unavailable` and money `unavailable` — the retained wave records carry no token or spend totals. Prompt/context bytes: **157,370 B** measured — **130,391 B** of worker briefs (`briefs/agent1-IMPL-1.brief.txt` 31,307 B, `agent2-IMPL-2.brief.txt` 32,588 B, `agent3-IMPL-3.brief.txt` 31,302 B, `agent4-IMPL-4.brief.txt` 35,194 B) plus the 26,979 B shared prefix (`prefix.txt`) each of them carries; 4 delegated launches, 3 waves, 1 re-launch of wave 3's bookkeeping, 0 handoffs. Wall clock from the records' own timestamps: wave 1 `2026-09-09T00:52 → 02:33` (≈101 min, two agents in parallel), wave 2 `02:35 → 03:16` (≈41 min), wave 3 `03:38 → 04:56` (≈78 min); critical path ≈220 min excluding integration and the round-28 repair sequence.
- **Baseline tests:** the guide's recorded baseline, **admitted without a re-run**: `Ran 3426 tests in 277.2s across 57 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `802f536`. Both admission conditions hold and were re-checked here: the command is byte-identical to the whole-tree command this round runs, and `git merge-base --is-ancestor 802f536 9ef3905` exits 0.
- **Final tests:** 3436 (+10 against the 3426 baseline) — `Ran 3436 tests in 289.3s across 57 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, exit 0, measured at `2704e1e`, which is this report's result commit. **This reading was taken by the author of this report on 2026-09-09, not during the round.** At the last writer commit `40dcac7` the tree was red on 35 tests; the ten declared integration repairs above it are what made the reading green, and they are recorded as this round's integration work.
- **Branch coverage (changed files):** all five declared floors exit 0 from the combined dataset of that same run — `references/finding_guard.py` 93% (floor 91), `tools/*` 87% (83), `references/scratch_workspace.py` 88% (83), `references/review-cycle-phase-contract.py` 87% (85), `references/learning_report_guard.py` 98% (95).
- **Mutation score (changed files):** `unavailable` — no mutation tooling is configured in this repository; falsifiability is measured through `references/scratch_workspace.py run-probes` instead, and this round's probes are recorded in the verification report rather than here, because no probe was run while the round was in flight.
- **Managed-probe capacity evidence:** `not applicable` — no card declared a managed probe and none was allocated during the round.
- **Managed-probe owner closeout:** `not applicable`
- **Source-integrity evidence:** measured by this author at `2704e1e`, before the reports below were written: `git status --porcelain` empty (0 paths); tracked bytes `git ls-files -z | xargs -0 wc -c` = 37,005,670; index tree `1ee57d50a74463be2a2d3f572933bd8013ac0dfd`; `git for-each-ref | wc -l` = 170; `git worktree list | wc -l` = 70; `git config --local --list` digest `c8aa227867a0173d1d976cf4ab5d4955bd107d78`; `git tag -l 'impl-save/*' | wc -l` = 0; `git branch --list 'worktree-wf_*' | wc -l` = 86.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` exits 0 with `managed_registered_count: 0`, `managed_path_count: 0`, `violations: []`, `private_object_stores: []`.
- **Total cards:** 4 | ✅ 4 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-1` | implemented | At this report's result commit `2704e1e`, from Codex writer commit db486ca. `generate_round` gained a distinct integration-owner branch: a path outside guide ownership is admitted only when it appears in **both** `--integration-path` and a nonempty `--integration-repair` reason, and the collection then records `integration_repair`. The named-writer branch is untouched, so a writer outside its Scope is still refused. Card reading re-run at `2704e1e`: ``{'refusal_exists': True, 'integration_owner_has_its_own_branch': True}`` against the emission value ``{'refusal_exists': True, 'integration_owner_has_its_own_branch': False}``. Three new tests, all green. Integration scenario measured on round 26's retained captures at `2704e1e`: declaring the path with a reason clears ownership, while declaring it without one, and not declaring it at all, both refuse with `writer 'orchestrator:integration-r26' changed outside guide ownership: ['tests/test_operator_intake_research_contract.py']`. |
| `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-2` | implemented | At this report's result commit `2704e1e`, from Codex writer commit 45d9039. All three candidate recovery commands were measured in a linked worktree under `--sandbox workspace-write` and every one failed before moving HEAD; the literal results are pinned in `tests/test_runtime_execution_contract.py` as `WORKSPACE_WRITE_RECOVERY_MEASUREMENT` (each exit `128`, empty stdout, `Operation not permitted` on `ORIG_HEAD.lock` or `index.lock`, `head_after == started_head`, `status_after == ""`). The clause therefore became a stop, which is step 4 of the card's own `What to do`: `When HEAD is the expected base and the tree is CLEAN, PROCEED; otherwise STOP and report blocked. Never run Git recovery or discard work.` It is defined once in `tools/context_packet.py` and read from there by `tools/wave_driver.py`, `references/worker-execution-protocol.md`, `references/runtime-execution.md` and `references/goal-loop.md`. Card reading re-run at `2704e1e`: ``{'live_carriers': [], 'split_literal_carriers': ['tools/context_packet.py', 'tools/wave_driver.py']}`` against the emission value ``{'live_carriers': ['references/goal-loop.md', 'references/runtime-execution.md', 'references/worker-execution-protocol.md', 'tools/wave_driver.py'], 'split_literal_carriers': ['tools/context_packet.py']}``. |
| `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-3` | implemented | At this report's result commit `2704e1e`, from Codex writer commit 49726c9. Rules 10-18 of the package route moved into the new on-demand `references/impl-guide-areas-10-18.md`, cited explicitly at both sites they left (`read Rules 10-15 moved to …` in `## INPUT`, `read Rules 16-18 moved to …` in `### Package-admission route`). Card reading re-run at `2704e1e`: ``{'impl_guide_bytes': 47009, 'areas_file_exists': True, 'headroom_warns': False}`` against the emission value ``{'impl_guide_bytes': 47716, 'areas_file_exists': False, 'headroom_warns': True}`` — headroom 991 B against the 48,000 B target, back above the 500 B floor, with the target unchanged and no exemption added. `python3 tools/skill_payload_budget.py` exits 0 at `2704e1e` and prints no `headroom:` line. |
| `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-4` | implemented | At this report's result commit `2704e1e`, from Codex writer commit 40dcac7. Every lifecycle writer now resolves its save destination through `references/artifact-roots.md` before allocating a path. Card reading re-run at `2704e1e`: ``{'root_reference_bytes': 2011, 'skills': 30, 'resolving': 19, 'migrate_refuses': True}`` against the emission value ``{'root_reference_bytes': 1834, 'skills': 30, 'resolving': 2, 'migrate_refuses': True}``. The 19 resolvers are exactly the 19 skills `tests/test_artifact_roots.py` classifies as lifecycle writers; the other 11 are its `NON_WRITER_SKILLS`, and the classification is complete (`19 + 11 == 30`, no overlap). Step 2 of the card's `What to do` — *make `migrate` work rather than refuse* — produced **no change to `references/finding_guard.py`**, which is unmodified between 802f536 and this result commit; see `## Deviations from plan`. |

Fix level: shared mechanism (`IMPL-2`, one constant with four readers); inline (`IMPL-1`, `IMPL-3`, `IMPL-4`).

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `DoD 1` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-1` | `tests.test_round_evidence` | integration owner shared the writer refusal → integration owner has its own branch keyed on declaration **and** reason | `match` — the card's reading moves `integration_owner_has_its_own_branch` False → True at `2704e1e` |
| `DoD 2` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-1` | `tests.test_round_evidence.RoundEvidenceTests.test_an_integration_repair_requires_and_records_a_nonempty_reason` | no reason recorded → reason required and recorded under `integration_repair` | `match` — re-run green; round 26's real captures refuse without a reason and clear ownership with one |
| `DoD 3` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-1` | `tests.test_round_evidence.RoundEvidenceTests.test_an_integration_repair_does_not_admit_a_relabelled_writer` | declaration ignored for named writers → still ignored, relabelling the owner does not admit | `match` — re-run green at `2704e1e` |
| `DoD 4` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-1` | `tests.test_round_evidence` | 66 tests → 69 tests | `match` — 69 tests, 0 failed, inside the whole-tree run at `2704e1e` |
| `DoD 1` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-2` | `tests.test_runtime_execution_contract.…test_isolated_workspace_reader_excludes_unexecutable_candidates` | four live carriers named `git merge --ff-only` → none does | `match` — the card's reading returns `'live_carriers': []` at `2704e1e` |
| `DoD 2` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-2` | `tests.test_runtime_execution_contract.…test_workspace_write_measurement_rejected_every_candidate` | the sandbox claim was argued → three commands measured, each exit 128 with its literal stderr | `match` — the constant is pinned and the reader is green |
| `DoD 3` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-2` | `tests.test_runtime_execution_contract.…test_exact_base_stop_negative_control_rejects_mismatch_proceed` | a divergent or dirty tree stopped → any mismatch, dirty tree included, stops and reports blocked | `match` — the live reader rejects a permissive `proceeds after changing HEAD` clause |
| `DoD 4` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-2` | `tests.test_context_packet`, `tests.test_goal_loop_contract`, `tests.test_review_cycle_phase_contract`, `tests.test_runtime_execution_contract`, `tests.test_skill_behaviour` | five pinning modules pinned the old clause → all five pin the measured one | `match` — all five green inside the whole-tree run at `2704e1e` |
| `DoD 1` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-3` | `tests.test_skill_payload_budget` | 284 B of headroom → 991 B | `match` — `48000 - 47009 = 991`, above the 500 B floor |
| `DoD 2` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-3` | `tests.test_skill_behaviour.ImplGuidePackageAreaSplitTests` | rules inline → rules 10-18 in the reference, cited at both departure sites | `match` — every removed sentence is present in the reference or in the slimmed skill; none is lost |
| `DoD 3` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-3` | `python3 tools/skill_payload_budget.py` | headroom line warned → no headroom line | `match` — exit 0 at `2704e1e`, target 48,000 B unchanged, no exemption added |
| `DoD 4` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-3` | `python3 tools/concurrent_test_run.py` | — | `match` — 0 failed at `2704e1e` |
| `DoD 1` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-4` | `tests.test_artifact_roots.…test_all_lifecycle_writers_resolve_before_allocating_new_paths` | 2 of 30 skills resolved → 19 of 30, exactly the lifecycle writers | `match` — the reading returns `'resolving': 19` at `2704e1e` and the reader's own defect list is empty |
| `DoD 2` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-4` | `python3 references/finding_guard.py migrate --root <fresh single-artifact repository>` | `migrate_to_toolkit_root`'s four-line rename loop plus `return Migration(planned, ())` → `return Migration((), ())` | `match` — unmutated the command prints `docs/audits/review.md -> docs/plumbrule/audits/review.md` and `migrated 1 artifacts`; mutated it prints `migrated 0 artifacts` and the file stays under `docs/audits/`; restored byte-identical, 0 dirty paths. **No change was made by this card**: `references/finding_guard.py` is byte-identical between `802f536` and `2704e1e`, so the point is satisfied by code that predates the round. See `## Deviations from plan` |
| `DoD 3` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-4` | `tests.test_artifact_roots.…test_lossless_check_accepts_all_repository_shapes_without_moving_artifacts` | one shape covered → all three shapes covered and unmoved | `match` — green at `2704e1e`, and the test asserts the on-disk artifact set is identical before and after |
| `DoD 4` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-4` | `tests.test_artifact_roots` | 3 tests → 3 tests, two of them rewritten | `match` — 3 tests, 0 failed at `2704e1e` |

## Probe results

No probe was run while the round was in flight, and no card's Definition of Done names one. The
falsifiability sampling this round owes was run by the verifier at `2704e1e` and is recorded in the
verification report that names this report, not here; recording it here would claim an
implementation-time measurement that never happened.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Architectural changes

One shared mechanism, from `IMPL-2`: the worker recovery contract is a single constant,
`context_packet.RECOVERY_CONTRACT`, and `tools/wave_driver.py` interpolates it rather than holding a
second copy. `references/worker-execution-protocol.md`, `references/runtime-execution.md` and
`references/goal-loop.md` carry the same sentence verbatim and are pinned to the constant by five
test modules. `F-120` recorded that the previous round's card missed two of these carriers because
its Scope was derived by inspection; this round's Scope was derived by running the card's own
reading, and the reading now returns an empty live-carrier set.

`IMPL-1` adds no abstraction: it splits one existing ownership check into a named-writer branch and
an integration-owner branch, and the second admits a path only on the conjunction of a declaration
and a nonempty reason, with the two sets required to be equal.

## Warnings

**The round's wave gate was never run.** Three waves, three `blocked` entries above. The launcher
record proves each agent reached `terminal_state: complete`, and the round's final collection proves
ownership for the wave-3 writer and the integration writer, but waves 1 and 2 have no gate evidence
at all and none can now be produced. This is the second consecutive round whose gate evidence is
incomplete (`F-122` was round 26's) and the first where the report itself was missing.

**Ten integration repairs, all outside every card's ownership.** They are declared with reasons in
the round's final collection and admitted by the mechanism `IMPL-1` delivered — the first round in
which that route carried real weight. Their size is the warning: `CLAUDE.md`, a cycle-state register,
two fixtures, four test modules and `tools/context_budget_rerecord.py`. Wave relation four keeps
producing repairs a card cannot own.

**`references/finding_guard.py` was not touched by a round that carded a change to it.** `IMPL-4`'s
Scope names the file and its `What to do` step 2 asks for behaviour change there; the file is
byte-identical across the whole round.

## CLAUDE.md Changes Made

`CLAUDE.md` was rewritten during integration by `python3 tools/context_budget_rerecord.py apply`,
which owns the family figures it carries, and is one of the ten declared integration repairs
(`F-111` records why it is not edited by hand). No hand edit was made by the author of this report.

## Deviations from plan

**`IMPL-4`, `What to do` step 2 — *MAKE `migrate` work rather than refuse*.** No change was made for
this step. `references/finding_guard.py` is byte-identical between the round's baseline `802f536`
and the result commit `2704e1e` (`git log --oneline 802f536..2704e1e -- references/finding_guard.py`
is empty). The writer recorded a refusal instead, and that refusal became register row `F-123`
(*automigration is forbidden by immutability, not missing*). Measured by the author of this report at
`2704e1e`: `migrate` **does** move artifacts and reports what it moved. In a fresh repository holding
one committed `docs/audits/review.md` that nothing cites, `python3 references/finding_guard.py
migrate --root .` exits 0 and prints `docs/audits/review.md -> docs/plumbrule/audits/review.md` /
`finding guard: migrated 1 artifacts to docs/plumbrule/; stage the moves and commit them yourself`,
and the file is on disk at the new path. It refuses only where a committed citation would be
rewritten, which is the immutability contract and correct. So the DoD point is satisfied at the
result commit, by code that predates the round, and `F-123`'s claim is over-stated. The verification
report that names this report carries the finding.

**`IMPL-2`, `What to do` step 2 — *MIGRATE the clause … keeping the semantics*.** The semantics were
deliberately not kept, under step 4 of the same card: a clean tree behind the expected base used to
fast-forward and proceed, and now stops. The card authorises this only if no candidate command works,
and the recorded measurement shows all three failing, so the deviation is the card's own fallback
rather than a departure from it. The cost moves to the launcher, which must provision the worktree at
the exact base; `references/runtime-execution.md` `## Isolated workspace` now says so.

**The wave gate and the whole-tree verdict were taken out of order.** The round's whole-tree reading
that is green was taken at `2704e1e`, after ten integration repairs, not at the last writer commit
`40dcac7`, where 35 tests were red. The repairs are recorded and declared; the ordering is stated
here rather than hidden by quoting only the green figure.

## Failed / skipped cards

None. All four cards were attempted and all four are recorded `implemented`; `IMPL-4` carries the
step-2 deviation above.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215-impl-report-20260909-0805.md`
  using this exact implementation-report path; never discover or substitute it.
- Run `/redo-code-review` after a major wave

## Handoff
- Source: `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md`
- Scope: `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-1`, `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-2`, `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-3`, `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-4`
- State: `implemented`
- Evidence: `2704e1e` and `python3 tools/concurrent_test_run.py` — `Ran 3436 tests in 289.3s across 57 modules (0 failed)`, exit 0
- Next: `/impl-verify docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215-impl-report-20260909-0805.md`
