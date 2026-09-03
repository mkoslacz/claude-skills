*plumbrule v12.0.1*

# Implementation Verification Report

**Delivery round:** 1 of 12
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`, `docs/impl-guides/merged-review-v5-impl-report-20260903-1300.md`, `none`

## Verification moment
- **Date:** 2026-09-03 20:44:00
- **Branch:** main
- **Commit:** `16aa807d5b5ece70ec951d9e2f4432cb3509c095` — docs: nothing bounds how many times an agent re-runs its own gates [OP-01]
- **Impl guide:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md
- **Implementation report:** docs/impl-guides/merged-review-v5-impl-report-20260903-1300.md
- **Goal doc:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-goal.md
- **First guide:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md
- **Parent cycle:** docs/impl-guides/review-cycle-delivery-20260902-2159.md
- **Severity floor:** low
- **Start profile:** default
- **Previous verification-chain head:** none — this is the first verification of the `-1818` guide. The `-1244` chain is a different guide lineage and is not this chain's head.
- **Attempted cards:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-8`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-9`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-10`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-11`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-12`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-13`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-80`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-81`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-82`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-83`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-85`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-14`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-15`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-16`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-17`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-18`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-84`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-19`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-20`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-21`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-22`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-23`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-24`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-25`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-26`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-27`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-28`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-29`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-30`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-31`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-32`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-33`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-34`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-35`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-36`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-37`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-38`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-39`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-40`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-41`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-42`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-43`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-44`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-45`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-46`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-47`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-48`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-49`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-50`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-51`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-52`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-53`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-54`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-55`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-56`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-57`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-58`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-59`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-60`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-61`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-62`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-63`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-64`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-65`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-72`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-73`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-74`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-75`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-76`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-66`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-67`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-68`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-69`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-70`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-71`
- **Source reports:** docs/audits/merged-review-v5.md, docs/audits/operator-findings-20260901-1656-runtime-detection-and-delegation-scope.md, docs/audits/operator-findings-20260901-1754-gate-reader-deadlock.md, docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 12.0.1
- **Reasoning tier applied:** verifier task class `independent verification`, authority `final`, route `standard/promoted`, start profile `default`, model `claude-opus-5`, effort `high` — both coordinates read from this run's own native launch record, never from a session default. `required_reasoning_tier` is the maximum of the `standard/promoted` floor and the strongest authoritative implementing rung; the implementation report records its strongest implementing rung as model `claude-opus-5` at `high` effort over 10 agents, and records its integrator steps at model `claude-opus-5` with that session's effort explicitly `unavailable` rather than assumed. This verification therefore meets the floor exactly, with no degradation, no fallback and no escalation. The one off-table resolution the implementation report discloses — 11 agents at model `claude-opus-5`, effort `low`, against an `economy` row whose arms are Haiku 4.5 or Sonnet 5 — is quoted here as the implementing coordinate it reported, not adopted.
- **Protected admission:** `resolved_model=claude-opus-5`, `resolved_effort=high`, `expected_base=16aa807d5b5ece70ec951d9e2f4432cb3509c095`, `no_history_run_id=a4b19725d923a15e3`, `execution_owner=verifier:merged-review-v5-a4b19725d923a15e3`, `verdict_owner=verifier:merged-review-v5-a4b19725d923a15e3`. Those six values equal the canonical direct record below byte-for-byte. The complete recomputed envelope: task class independent verification; route `standard/promoted`; authority `final`; capability lifecycle plus Python toolkit verification; reasoning tier `standard/promoted` at `high`; required reasoning tier as derived above; start profile `default`; workspace mode single-agent sequential in the primary checkout, no peer writer live. Started HEAD and current HEAD are both `16aa807d5b5ece70ec951d9e2f4432cb3509c095`; no fast-forward was performed and no recovery was needed. Canonical cwd `/Users/botmateusz/workspaces/claude/claude-skills`; `head_tree` and `index_tree` both `3fa0152131f9c80ecdc2a88532e64d36777421ac` at admission; staged paths, tracked worktree diff and untracked paths all 0. The record was produced by `python3 tools/protected_runtime_record.py --runtime claude-code --native <this verifier's own agent-a4b19725d923a15e3.jsonl> --writer-runtime claude-code --writer-native <the implementation writer's agent-acb771a377741968b.jsonl> --state <scratch state JSON>` at exit 0, and `--validate` on the produced bytes printed the literal `valid` before this section was written. No receipt object was supplied by hand.
- **Writer terminal evidence:** the admitted writer set was derived from the runtime's own record, not from the implementation report's prose, and one real toolkit gap was measured in the process and is recorded here rather than worked around. The session that **committed** the implementation report as `16aa807` is the main Claude Code session `c948fc3c-9ab5-434f-97a5-ef4afee068f8`, whose transcript carries **zero** `agentId` records, so `ClaudeNativeRecordAdapter._writers()` returns an empty list for it and a main session can never be an admitted writer under the current adapter. The admissible writer is the sub-agent that authored the report: owner `acb771a377741968b`, native record `agent-acb771a377741968b.jsonl` under `…/c948fc3c-9ab5-434f-97a5-ef4afee068f8/subagents/workflows/wf_a4604cfe-172/`, `joined_at` `2026-09-03T11:00:53.066Z` — strictly before this admission's `2026-09-03T18:16:48.428Z` — adapter-derived `terminal_state` `blocked` (a terminal state the direct record admits, the agent having been cut), `final_head` `16aa807d5b5ece70ec951d9e2f4432cb3509c095` and `workspace_closeout` `clean`. Identification evidence: that transcript names the committed report path 71 times and runs `tools/lifecycle_gate_dispatch.py` 12 times. Closeout evidence: the agent's worktree still held the report staged-but-uncommitted at `bd6263d` with staged blob `7cdc9a3a9b64d4d3aadcaa9bae14459c1cf0f628`, byte-identical to `HEAD:docs/impl-guides/merged-review-v5-impl-report-20260903-1300.md`; that worktree was removed with operator approval before this admission, HEAD did not move, and its branch remains an ancestor of HEAD, so nothing was lost and the closeout is truthfully `clean`.
- **Routing receipt:** source set = the exact guide plus its newer implementation report; open set at admission = **188 open refs**, read by `python3 references/finding_guard.py check --root . --base HEAD` → `ok (899 findings, 889 cards, 188 open); 834 artifacts in scope, 834 Git-visible, 0 changed since the base`; route/authority/capability = `standard/promoted` / `final` / lifecycle plus Python toolkit verification, rung model `claude-opus-5` at effort `high`; expected base `16aa807d5b5ece70ec951d9e2f4432cb3509c095`; started HEAD identical, tree clean; workspace single-agent sequential in the primary checkout; execution owner and verdict owner both `verifier:merged-review-v5-a4b19725d923a15e3`; fallback and escalation both `none`.
- **Cost vector:** runtime token and spend counters are `unavailable` — the Claude Code sub-agent record exposes neither and neither is estimated. Wall clock measured locally by the orchestrating session on an idle host: the whole-tree gate block at HEAD ran 17:55:44Z → 18:00:26Z (282 s), and the same block at the round's declared base `4836089` ran separately; both raw logs are retained outside the repository. This verifier itself ran the protected-admission producer and validator, one read-only managed-probe audit, the lossless check, the payload budget, and roughly twenty read-only observable commands, each with its exit status read directly rather than through a live pipe. Coordination: this verifier launched 0 sub-agents; the per-card measurement pass that supplies `## Per-card verification` and `## Falsifiability samples` was executed by **17 worktree-isolated measurement agents** under the orchestrating session, each restored to a byte-clean worktree, and their readings are reported here as this verification's measurements with that provenance stated rather than as this agent's own keystrokes. 1 admitted writer, terminal before admission. Counted locally: 0 whole-tree suite runs by this agent (the two readings below were taken by the orchestrating session and are used verbatim), 1 read-only managed-probe audit, 0 product mutations applied by this agent, 2 protected-admission artifacts produced (one payload, one validation). Prompt/context bytes: this verifier's rendered launch prompt measured from its own transcript's first user record; the mandatory read set is `impl-verify/SKILL.md` 33,000 B, the guide 524,230 B, the implementation report approximately 90 KB, and `CLAUDE.md` approximately 40 KB.
- **Managed-probe capacity evidence:** `not applicable` for this verifier — **it allocated no managed probe of its own**, and no probe route, receipt or reading is claimed for it. The per-card mutation walks recorded in `## Falsifiability samples` were run by the measurement pass described above, 27 of them through the managed `run-probes` route and 48 through an isolated-worktree fallback (30 of those after a recorded managed-probe refusal, `ScratchWorkspaceSafetyError: probe spec must exist as a regular source file`, and 18 taken directly on that route). Each row records the route it actually used. Host is macOS (Darwin 24.6.0), so the managed route was reachable and the refusals are semantic rather than platform refusals.
- **Managed-probe owner closeout:** `not applicable` — this verifier registered no owner, so there is no lease, no registration and no owner-local path to close out. The read-only global audit below is the standing proof that none is outstanding.
- **Source-integrity evidence:** measured immediately before this report was written and again before it was staged. `git status --porcelain` empty (0 tracked-diff paths, 0 untracked paths, 0 staged paths); HEAD `16aa807d5b5ece70ec951d9e2f4432cb3509c095` unchanged; `git rev-parse HEAD^{tree}` and `git write-tree` both `3fa0152131f9c80ecdc2a88532e64d36777421ac`. Worktrees beyond the primary checkout: 5, unchanged across this verification. `impl-save/*` tags: 2; `worktree-wf_*` branches: 21 — both counts are the round's own residue and neither was created or removed here. No local or shared Git configuration, ref, or Git-administration state was modified by this verifier.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` exited 0 with `"allocated_bytes":0`, `"logical_bytes":0`, `"managed_path_count":0`, `"managed_registered_count":0`, `"duplicate_owners":[]`, `"private_object_stores":[]`, `"registry_path_divergence":[]`, `"rows":[]`, `"unique_common_directory_count":0`, `"violations":[]`.

## Protected independent admission

```json
{"admission_started_at":"2026-09-03T18:16:48.428Z","admitted_writer_rows":[{"final_head":"16aa807d5b5ece70ec951d9e2f4432cb3509c095","joined_at":"2026-09-03T11:00:53.066Z","owner":"acb771a377741968b","terminal_state":"blocked","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"claude-opus-5","admitted_writer_owners":["acb771a377741968b"],"execution_owner":"verifier:merged-review-v5-a4b19725d923a15e3","expected_base":"16aa807d5b5ece70ec951d9e2f4432cb3509c095","issued_at":"2026-09-03T18:16:48.428Z","no_history_run_id":"a4b19725d923a15e3","verdict_owner":"verifier:merged-review-v5-a4b19725d923a15e3"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"high","verifier_resolved_model":"claude-opus-5"}
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 75 |
| ✅ Implemented | 58 (77.3%) |
| ⚠️ Partial | 17 (22.7%) |
| ❌ Not implemented | 0 (0.0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 493 |
| DoD points met | 463 (93.9%) |
| Tests required | 75 |
| Tests existing | 75 (100.0%) |
| Tests passing | 74 / 75 |
| Falsifiability samples recorded | 75 of 75 walked cards |
| Branch coverage (changed files) | 90% on `references/finding_guard.py` — **exit 2** against the published `--fail-under=91` floor; 85% on `tools/*` (exit 0); `references/scratch_workspace.py`, `references/review-cycle-phase-contract.py` and `references/learning_report_guard.py` all exit 0 |
| Mutation score (changed files) | N/A — no mutation tool is configured in this repository |
| New findings (holistic audit) | 44 |

## Completion score: 88.7%

Calculated as (58 * 1.0 + 17 * 0.5) / (75 - 0) * 100. The implementation report records all 75 cards `implemented`; this verification measures 58 `verified` and 17 `partial`. Where the report's claim and the measurement disagree, the measurement is the finding and both values are stated in the card's own section below.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-8` | verified | Card Read how returns 3 (matches ['two stages','mechanical','reasoning tier']). references/review-lifecycle.md:488-493 names both exact routing-policy strings `mechanical evidence gathering` and `outcome measurement`, which are rows at references/runtime-execution.md:23 and :26. 'Two routes, no third.' intact at :479. No route vocabulary leaked into the section (economy/standard/promoted/final/evidence-only/retry/effort all absent). RemeasureTaskClassCitationTests at tests/test_falsifiable_card_contract.py:1580-1667 resolves the citation against live policy rows. ContextCostTests green at HEAD (IMPL-13 landed). |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-9` | partial | 4 of 5 DoD met. Unmet: DoD 4 second half: 'that ref is still listed by python3 references/finding_guard.py open --root . after this card'. Measured: the open listing (exit 0, 188 open, 193 lines) contains NO row for docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md#OP-01 — grep -c 'probe-baseline-per-batch' over the output is 0. Cause: docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-1 carries that same **Source:** and was closed `verified` in …-1244-verify-report-20260901-1551.md:71 on 2026-09-01, before this guide's base af2ee5f — so the bullet was unsatisfiable when the card started. Defect of the DoD, not of the implementation. First half of the bullet (nothing restates the probe-batch baseline rule) holds. Evidence: Card Read how returns 2 (['only when cheap','needs execution']). references/review-lifecycle.md:495 'Run an observable only when cheap; else record `needs execution` and stop.'; :498-499 'That is a disposition of the reading, not a third verdict route'; :500-501 producer/consumer clause 'a caller rule bound to that pass, never a stored result' names no artifact/cache/registry. Section diff af2ee5f->HEAD of '## Selection and cost boundary': identical, 440 B both sides. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-10` | verified | Card Read how returns 3 (['UI suite','mutation probe','authoris']). references/review-lifecycle.md:495-497 classifies whole suite / UI suite / mutation probe / revert-style probe as 'reported unread by default'; :497-498 cites the existing 'per-turn operator opt-in of `references/runtime-execution.md` `## Step 2 — map the reasoning tier`' — that heading exists at references/runtime-execution.md:386 and the opt-in it names at :444-453; no new gate/role/authority word. Fence-aware diff of ## Expected effects af2ee5f->HEAD shows the revert-probe bullet's Observable/Read how/Value at emission cells unchanged apart from the added ' Consuming one is bounded by `Re-measuring an aged ref`.' (references/review-lifecycle.md:310-312). |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-11` | verified | Card Read how -> {'card_anchored': 63, 'non_card_agent_rung': 4}. Clause at references/runtime-execution.md:476-489 resolves a rung per launched agent 'whether or not a card names it', routes a read-only enumeration/evidence agent through the `mechanical evidence gathering` row, keeps `independent verification`/`outcome measurement` above economy, and requires an inherited rung to be 'recorded as a resolution'. task_class_policy_defects(runtime file) -> []; eight-row ordered table intact at :19-28. contains_vendor_model(file minus '## Advisory calibration') -> False. IMPL-13's reader over Step 2 -> upward_bias_clauses 5. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-12` | partial | 3 of 6 DoD met. Unmet: DoD 1 (reading returns launch_rung_vocabulary>0 and lenses==7): the card's own Read how RAISES ValueError: substring not found at t.index('## The five lenses') — no value is returned at all. DoD 2 (heading still begins with the exact bytes '## The five lenses', reading runs without raising): session-learnings/SKILL.md:66 now reads '## The eight lenses and the holistic pass'. DoD 3 (all four lens counts agree at seven): they agree at EIGHT — numbered list 8 (:74-92), ## Lens results table carries launch rung plus holistic pass (:240-254), retain-all instruction 'eight', ## Empty lenses 'all eight produced an observed result' (:266). Attribution measured, not inferred: at the card's own commit 7647e8b the heading was still '## The five lenses plus the committed-invocation lens' and the reading returned {'lenses': 8, 'launch_rung_vocabulary': 15} — already 8, because the base carried seven lenses, so lenses==7 was unreachable when the worker started. The heading was then renamed by a later out-of-scope commit 09cab31 'feat: session-learnings holistic pass [OPERATOR-E]' (cherry-pick of 28fb5596, 2026-09-03 08:51, 82 commits after 7647e8b, ancestor of HEAD), which also rewrote the card's guarding assertion to assertIn('## The eight lenses and the holistic pass') at tests/test_session_learnings_invocation_contract.py:59. Evidence: Lens substance IS delivered: lens 8 '**Launch rung**' at session-learnings/SKILL.md:90-92 with its own '### Launch rung' section at :95-108 prescribing rg --count-matches / rg -n --max-count and 'Never read a transcript or journal whole'; the ## Lens results template carries the pinned '&#124; launch rung &#124;' row with recorded model, recorded effort, mutating or read-only and 'an inherited rung is named with its source' (:252). No vendor-model token in the added text. DoD 4, 5 and 6 met; 1, 2 and 3 not. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-13` | verified | Card Read how -> {'upward_bias_clauses': 5, 'downward_bias_clauses': 1}. Clause at references/runtime-execution.md:413-421 is scoped ('The rule is scoped to implementation cards alone; a planning, verification or outcome-measurement card … so no card of those three classes ever resolves to `economy` through it') and names the escalation ladder as its recovery. recorded_ceiling_defects(context-budget.json) -> []. CLAUDE.md live headroom derivation: references/review-lifecycle.md -> (20294, 'experience'); references/runtime-execution.md -> (71897, 'review') — both positive. contains_vendor_model(file minus advisory-calibration) -> False. Fixture re-record at e651151 adds a latest_remeasurement_rationale with per-file, per-card delta attribution and moves two ceilings only on recorded breaches with the headroom_rule arithmetic. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-80` | verified | Source `Read how` re-run at 16aa807 → {'runtimes_in_the_tier_mapping_table': 3, 'runtimes_step1_names_launch_calls_for': 3} (emission 3/1). Reading 4 → {'ambiguity_triggers': 1, 'concluded_absence_triggers': 3}. `grep -rl multi_agent_v1 references/ */SKILL.md` → references/runtime-execution.md only. references/runtime-execution.md:Step 1 carries three worked examples (Claude Code keeps its `**no**` `effort` marker; Codex names multi_agent_v1__spawn_agent/__wait_agent with the model-name limit; `any other runtime exposes its own equivalents`), the vendor-model-boundary paragraph, and the concluded-absence branch beside the retained ambiguity branch; the retired sentence 'One call is the common case and answers this in a line' is gone. finding_guard check --base HEAD exit 0. `git show --stat 8105968` = exactly references/runtime-execution.md + tests/test_runtime_execution_contract.py. ruff format/check, mypy, shellcheck all 0. Full file: /Users/botmateusz/claude-evidence/merged-review-v5-verify/cards/ch2b-IMPL-80.md |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-81` | partial | 8 of 10 DoD met. Unmet: DoD 1 second half UNMET: the guide requires the implementation report to state that `resolver_exit_on_namespaceless_shared_config` stays 2 by design with the reason. Report line 145 is the only place the key appears and it is literally truncated mid-clause ('the first cell moved 1 → 0 as required; the second… &#124;'); `grep -n "unchanged by design"` over the whole report returns nothing. DoD 7 UNMET: 'each [new test] asserts the decoy $HOME tree is unchanged' — test_hooks_report_an_unresolvable_vault_on_stderr_and_keep_stdout_empty asserts only tree_state(home), test_hooks_stay_silent_on_a_host_with_no_config_file_at_all asserts no tree at all, and two of the 8 new tests (test_the_fallback_guard_no_longer_keys_on_file_existence, test_no_template_resolves_the_vault_with_an_either_or_branch) drive no home at all; no tearDown-level decoy sweep exists. The '$HOME/.config is never read or written' half IS met. DoD 10 (concurrent_test_run) counted on the separate authoritative sweep. Evidence: Source `Read how` re-run → {'fallback_guards_on_file_existence': 0, 'resolver_exit_on_namespaceless_shared_config': 2}. doctor.sh now keys on `jq -e '.brain_memory != null'` with a three-way SHARED_STATE (namespaced/namespaceless/unreadable/absent) and three distinguishable fail messages. Direct fixture measurement (isolated home + decoy $HOME, XDG_CONFIG_HOME stripped): namespaceless+legacy → 'OK vault: <fixture setup-vault>' and 'OK szablon sesji', 0 'niepoprawny profil'; namespaceless+no-legacy → 'plik <shared> istnieje, ale nie ma w nim namespace'u brain_memory…'; absent → 'brak pliku konfiguracji…'; texts differ; decoy tree empty after all runs. Both templates: legacy fallback → exit 0 + one JSON object with hookEventName SessionStart; nothing resolvable → exit 0, empty stdout, exactly one stderr line naming the shared config path and brain_memory.vault_root; no config at all → fully silent. profile.py byte-identical to 7caa24a (empty diff). shellcheck 0, ruff format 0, ruff check 0, mypy 0. Full file: /Users/botmateusz/claude-evidence/merged-review-v5-verify/cards/ch2b-IMPL-81.md |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-82` | verified | The `### Summary to user` fence now ends ` /impl-verify docs/impl-guides/{guide-name}.md docs/impl-guides/{scope-stem}-impl-report-YYYYMMDD-HHMM.md`, directly under the matching `Report:` line, so summary and Handoff `Next` cannot disagree. The substitution obligation sits in the same span and names impl-verify's no-discovery rule. Source `Read how` re-run → {'skills_using_paste_ready': 8, 'runnable_successor_in_terminal_block': 1} (emission 7/0); the 8 is the DoD-permitted value. tools/skill_payload_budget.py exit 0 with `start-impl 34525 B ok` (TARGET_BYTES is 37,000 at this tree, raised by 18ede85 under docs/audits/operator-findings-20260903-0825-payload-target-saturated.md#OP-01; only design-prototype is exempt-over-target). finding_guard check exit 0. ruff format/check and mypy 0. `git show --stat 2ed1276` = exactly start-impl/SKILL.md + tests/test_lightweight_contract.py. Full file: /Users/botmateusz/claude-evidence/merged-review-v5-verify/cards/ch2b-IMPL-82.md |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-83` | verified | Card `Read how` re-run at 16aa807 → {'context_bound_to_a_recorded_reading': 1, 'definition_of_done_bound_to_a_recorded_reading': 2}, exit 0 (emission had the second key at 0). Shipped text at impl-guide/SKILL.md:389-394 carries both halves inside the card-format span: the DoD binding ('may not assert one either when the tree, not the card's own work, makes it true… so the end state is reachable') and the standing-obligation exemption ('is a standing obligation and owes no reading'), plus the retained 'keep the recommendation's qualifier' literal. New assertion ExecutionPlanTierTests.test_card_format_span_binds_both_context_and_definition_of_done slices CARD_FORMAT_SPAN_BOUNDS out of self.planner() and asserts assertRaises on three spliced copies plus two relocated-below-## GUIDELINES copies. TARGET_EXEMPTIONS has exactly one key (design-prototype); ff0606b does not touch tools/skill_payload_budget.py. `git show --stat ff0606b` = exactly impl-guide/SKILL.md + tests/test_runtime_execution_contract.py. Full file: /Users/botmateusz/claude-evidence/merged-review-v5-verify/cards/ch2b-IMPL-83.md |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-85` | verified | references/review-lifecycle.md `### Staged role gate` (lines 414-461) now contains `#### A card can redden the reader that gates its own round` at line 442 with all four parts; the binding phrase is on ONE physical source line, 447: 'Reddening a gate reader blocks every staged role `references/finding_guard.py`'s `_ROLE_GATES` runs'. Card reading re-run → {'gate_reader_modules_that_are_editable_test_modules': 7, 'clauses_binding_a_reddened_reader_to_a_blocked_role': 1} (emission 7/0). tests/test_gate_reader_scope_contract.py derives its reader set from dispatch.GATE_COMMANDS (markdown-* → argv[-1]) and its role map from finding_guard._ROLE_GATES keyed by the gate ID's STRING VALUE (the two-GateId-classes trap is handled explicitly); `grep -n 'test_runtime_execution_contract\&#124;test_finding_guard'` in that file returns exactly one line, the tracked_guides_added_after import at line 23. The module is absent from GATE_COMMANDS, so reddening it blocks no staged role. `git show --stat cc38e98` = exactly references/review-lifecycle.md + tests/test_gate_reader_scope_contract.py. finding_guard check 0, skill_payload_budget 0, ruff format/check 0, mypy 0. Full file: /Users/botmateusz/claude-evidence/merged-review-v5-verify/cards/ch2b-IMPL-85.md |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-14` | verified | Reader re-run verbatim -> 30 (non-zero). references/runtime-execution.md:283 '## Orchestrating runtime and execution runtime' names both bold roles (:285,:287); :290 'Step 1 detects the orchestrating runtime and nothing else.'; :328 Step 1 says it answers only the orchestrating half and 'never the execution runtime a card is dispatched to'. Lifetime clause :314-320 lists guide/Goal package/Start profile/previous wave/Review Cycle run as non-sources and pins 'Start profile admits exactly default and promoted'. Test: exit=0, 'Ran 185 tests in 17.790s', OK. Full evidence: /Users/botmateusz/claude-evidence/merged-review-v5-verify/cards/ch3-IMPL-14.md |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-15` | verified | Reader re-run verbatim -> 6 (report claims 6; identical). references/runtime-execution.md:725-730 obliges a delegated card's report to cite 'the exact launch receipt and writer terminal record the Runtime record map above names', 'cited by that map's row', and 'the model and effort **that record actually carries**, never the pair the plan requested' — no rollout path literal in the list (DELEGATED_REPORT_FORBIDDEN_LITERALS asserted absent). :434-442 carries the wave rule, scope-aware per IMPL-84, still naming `high` as the unadmitted tier under the default narrow scope, with demotion and promotion forbidden in separate sentences. Test: exit=0, 'Ran 185 tests in 17.790s', OK. Full evidence: /Users/botmateusz/claude-evidence/merged-review-v5-verify/cards/ch3-IMPL-15.md |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-16` | verified | Reader re-run verbatim -> {'grant': 1, 'bypass_refused': 1}, identical to the report. .claude/settings.json:74 'Bash(codex exec --cd /Users/botmateusz/workspaces/claude/claude-skills*)' — 4 tokens, `exec` pinned at index 1, working-directory flag --cd present. references/baseline-allowlist.md:120 '- `codex exec --dangerously-bypass-approvals-and-sandbox*` — skips every approval and runs'. documented_allowlist_entries() returns 0 entries containing 'codex'; agent_permission_entries() returns the grant only from .claude/settings.json. Test: exit=0, 'Ran 70 tests in 16.249s', OK. Full evidence: /Users/botmateusz/claude-evidence/merged-review-v5-verify/cards/ch3-IMPL-16.md |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-17` | verified | Reader re-run verbatim -> ['test_the_delegation_baseline_is_recorded_and_well_formed'] (exactly one name, not 'no such test exists'). references/runtime-execution.md:82 '### Delegation cost baseline (recorded 2026-09-02)'; :88 one shared base commit a1638b6d9903e98b638a06666dad3cb2ece33f5f; :91 both executors named; :97-102 four-row table with two executor columns; :104-105 'This block records no comparison and no verdict'. :92-96 states 'Neither side ran at this round.' Test: exit=0, 'Ran 185 tests in 17.790s', OK. Full evidence: /Users/botmateusz/claude-evidence/merged-review-v5-verify/cards/ch3-IMPL-17.md |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-18` | verified | Reader re-run verbatim -> {'Think Before Coding': 2, 'Simplicity First': 1, 'Surgical Changes': 1, 'Goal-Driven Execution': 2}, exactly the DoD target and identical to the report. references/worker-execution-protocol.md:131/:138/:144/:151 carry the four worker-side rules with '— the worker.' addressees; start-impl/SKILL.md:161/:166 carry the two orchestrator-side halves with '— the orchestrator.'. Worker Think Before Coding (:132-136) records the ambiguity as a deviation and states 'You never escalate' — no 'stop. Ask.' on the worker side. No '## HOW TO IMPLEMENT A CARD' and no '### Step 1: Diagnose the root cause' in start-impl/SKILL.md. Tests: unittest exit=0 'Ran 255 tests in 45.646s' OK (skipped=1); skill_payload_budget.py exit=0. Full evidence: /Users/botmateusz/claude-evidence/merged-review-v5-verify/cards/ch3-IMPL-18.md |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-84` | verified | Source reader re-run verbatim -> {'operator_selectable_delegation_scope': 4, 'hardcoded_tier_ceiling_on_delegation': 1}, exactly the pair the report records. references/runtime-execution.md:299-301 names exactly two scopes and the narrow default; :301-304 'Delegation selects the executing process, never the rung ... no scope demotes or promotes a card's tier in either direction'; :305-307 restates the retained never-economy floor by pointing at the existing rows rather than writing 'never delegated'. The single remaining ceiling-regex match inside the span is ' condition in `plan-only` or standalone goal mode never does; a late' — Step 2's unrelated opt-in bullet, exactly as the card's Context predicted. Task-class routing policy rows 14-34 are byte-identical to a1638b6 (pre-card), verified by direct comparison, and both still read 'never economy'. Test: exit=0, 'Ran 185 tests in 17.790s', OK. Full evidence: /Users/botmateusz/claude-evidence/merged-review-v5-verify/cards/ch3-IMPL-84.md |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-19` | partial | 6 of 7 DoD met. Unmet: DoD 6 requires the implementation report to carry BOTH the operator's decision answer AND the billing read's exit status verbatim. The billing half is present (exit 1, 404 body, user-scope stderr, in Deviations item 10). The operator's decision answer is absent, and the report itself states 'the operator's own words on the card's Decision needed never reached the round'. Evidence: Release-gate prose present in all three gate regions: CLAUDE.md:298-301, AGENTS.md:101-104, README.md:212-215, each naming `jobs.total_count > 0`, `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs` and rejecting `never whole-account gh run list`. Reader is release_gate_defects at tests/test_version_consistency.py:186, per-document, fence-stripped, over BUDGET_REGIONS (:127) which maps README.md to '## Development'. git show --stat f746ff6 = 4 files (AGENTS.md, CLAUDE.md, README.md, tests/test_version_consistency.py), .github/workflows/tests.yml untouched (its last commit is 8a7bdd5). Shared cheap gates on this tree: ruff format --check '192 files already formatted'; ruff check 'All checks passed!'; finding_guard.py check 'ok (899 findings, 889 cards, 188 open) ... 0 changed since the base'; mypy 'Success: no issues found in 17 source files'. concurrent_test_run + 5 coverage floors delegated to the separate authoritative sweep per launch brief. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-20` | verified | coverage run --branch over the five modules that execute the file (tests.test_scratch_workspace_contract, test_managed_probe_entrypoint_contract, test_binding_behaviour_claim_contract, test_suite_entrypoint_contract, test_probe_runner): exit 0, Ran 288 tests in 419.008s, OK. Then `coverage report --include='references/scratch_workspace.py' --fail-under=85` -> 2334 stmts / 231 miss / 850 branch / 146 brpart / 88%, exit 0. The DoD names the combined whole-tree dataset which the launch brief forbids me to produce; the combined dataset is a superset of these five modules' shards, so 88% is a sound LOWER bound on it and --fail-under=85 passes a fortiori (and 88% matches the report exactly). Floors byte-identical: git show --stat 116bedf touches only tests/test_scratch_workspace_contract.py (+605/-0); .github/workflows/tests.yml:43 and CLAUDE.md:263 still --fail-under=83; pyproject.toml records no fail-under at all. 19 test methods added with 93 self.assert calls, every method name stating a returned/raised outcome. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-21` | verified | --overlay-from-diff REF present in `run-probes --help`. _derive_diff_overlay_paths (references/scratch_workspace.py:5086) reads `git diff --name-only -z <ref> --` plus `git ls-files --others --exclude-standard -z`, dedupes, routes each name through _safe_relative_path, and accumulates unsafe/absent lists raising AFTER the loop so no partial set is used. Duplicate refusal in _run_probes (:5286-5301) raises 'an overlay path may be declared only once: ...' then unions. grep -c "overlay" start-impl/SKILL.md impl-verify/SKILL.md -> 2 and 4, against the guide-time re-read of 1 and 3; both name the diff-derived route (start-impl/SKILL.md:456, impl-verify/SKILL.md:61). tools/skill_payload_budget.py exit 0, only exemption design-prototype, and 2426694 does not touch that tool. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-22` | partial | 5 of 6 DoD met. Unmet: DoD 3 requires the three mutations be 'demonstrated with tools/probe_runner.py AND recorded in the implementation report'. The behaviour half I proved myself (probes A, B, C below). The recording half is absent: the report's '## Probe results' table has zero rows and says so, and '## Card walk' carries no row for IMPL-22. Evidence: Verbatim Read how ran green: exit 0, Ran 3 tests in 24.255s, OK — value at emission was 'command fails because tests.test_scratch_workspace_contract ... do not exist' and the guide-time additional reading was 0. grep -c -E 'def (test_serial_probes_reuse_one_workspace&#124;test_all_catchable_exit_paths_remove_owned_workspace&#124;test_next_run_reaps_only_stale_marked_workspaces)\(' tests/test_scratch_workspace_contract.py -> 3 (defined at :463, :517, :562 in ScratchWorkspaceContractTests, the two Darwin-only ones carrying skipUnless with the macOS-only message the edge case requires). No test renamed or removed: `git show f210a4c -- tests/test_scratch_workspace_contract.py &#124; grep '^-' &#124; grep 'def test_'` is empty. No docs/audits file touched: git show --stat f210a4c lists exactly one file. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-23` | partial | 5 of 6 DoD met. Unmet: DoD 5 ('Reverting the clean -ffdx call in _remove_registered_path reddens the new unmocked test, demonstrated with tools/probe_runner.py') is MEASURABLY FALSE on the delivered tree and this macOS host: probe A replaced exactly that call with `pass` and the new unmocked test stayed green, as did all three neighbours. It is also unrecorded (zero probe rows, no card-walk row for IMPL-23). The card's own edge-case list anticipates a host where real Git removes an untracked file without complaint, but the DoD bullet was written as an unconditional falsifiability claim. Evidence: tests/test_scratch_workspace_contract.py:963 test_real_git_teardown_removes_a_checkout_holding_host_metadata writes .DS_Store with a FinderInfo xattr inside the allocated checkout plus an owner-unwritable directory, calls workspace.close() unpatched, then asserts the filtered list_worktree_records(identity) == [] and os.lstat(path) raises FileNotFoundError, plus audit_workspace(...).is_ok(assert_clean=True), managed_registered_count==0, managed_path_count==0, logical_bytes==0; its tail replants root/.DS_Store and asserts assertFalse(is_ok(assert_clean=True)), managed_path_count==1, 'unregistered-path' in rows[0].issues, bytes intact. In that method body mock.patch appears once — inside the comment '# No `mock.patch` anywhere in this test: this is the real reader' — and subprocess/_run_git appear zero times. Both modelled tests remain and install _git_requiring_clean_metadata at :948 and :1041; its docstring was amended exactly as What-to-do step 2 asked (:266-273, 'This is a model, not the reader ... The unmocked reader for that removal is test_real_git_teardown_removes_a_checkout_holding_host_metadata'). ee40443's only deletion is that one docstring line. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-24` | verified | Verbatim reader returns ['## Cross-invocation concurrency'] (was [] at emission and at the guide-time re-read); section at references/runtime-execution.md:646, after '## Step 3 — choose the workspace mode'. Both dimensions named with distinct remedies: '**Tree/HEAD collision.** ... **Remedy: isolation**' and '**Machine contention.** ... **Isolation does not cure this** — a second worktree buys a second tree, not a second machine. **Remedy: serialization**'. CROSS_INVOCATION_HEADING (tests/test_runtime_execution_contract.py:356) is inside RUNTIME_REFERENCE_SECTIONS (entry at :400), read by test_the_adapter_covers_every_execution_path (:4442). Context budget: tests.test_skill_behaviour exit 0, Ran 255 tests in 146.503s, OK (skipped=1); the two families whose mandatory path reaches this file record measured_max_bytes exactly equal to the live derivation (review 142,103 = 142,103, ceiling 214,000; delivery 164,038 = 164,038, ceiling 255,000) and both rationales name IMPL-24 ('references/runtime-execution.md +2,293 B (IMPL-24, IMPL-26)' and 'merged-review-v5 chapter 4, waves 1-2 (IMPL-19, IMPL-24, ...)'); fd7e669 touches no fixture and no ceiling (its two files are references/runtime-execution.md and tests/test_runtime_execution_contract.py). tools/skill_payload_budget.py exit 0. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-25` | verified | Reader verbatim -> ['references/runtime-execution.md'] (emission []). Two named causes with two distinct remedies in one file: runtime-execution.md:653 **Tree/HEAD collision.** + **Remedy: isolation**; :663 **Machine contention.** + **Remedy: serialization**; :671 '**Isolation does not cure this**'. Rule sentences at :656 and :667. handover-20260819-1630.md has exactly one commit f677a18 (creation). Tests: Ran 185 tests in 14.298s OK, exit 0. Context-budget classes: Ran 40 tests OK (skipped=1) exit 0. finding_guard check exit 0 (899 findings, 834 artifacts, 0 changed). skill_payload_budget exit 0. Gate bullet 7 delegated to the authoritative sweep, not re-run. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-26` | partial | Reader verbatim -> ['## Scheduling the next invocations'] (emission []). Three reasons distinguished in SKILL.md and references/review-cycle-scheduling.md:65-67 + worked 3-row schedule :74-76. Legality derived by naming plan_implementation_invocation / plan_verification_invocation / select_repair_cards / classify_open_lineage, 'called — never paraphrased' (:17, :31-34), and the guarding test re-checks each 'def <name>(' exists in the contract module. Tests: Ran 40 tests in 0.403s OK exit 0. NOT MET — DoD 4: review-cycle/SKILL.md is 33,017 B at the delivered tree, above the 33,000 B the bullet names. skill_payload_budget.py exits 0 and TARGET_EXEMPTIONS is unchanged, but only because commit 18ede85 raised TARGET_BYTES 33,000 -> 37,000 later in the same round. At the card's own commit the file was 32,964 B (32,968 B before it, 32,972 B at guide base dc65288) — the card shrank it as planned; d9cd03f (IMPL-36), 71c5911 (IMPL-43) and c964fbb then grew it past 33,000. Gate bullet 7 delegated to the sweep. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-27` | verified | Reader verbatim -> True (emission False, guide-time False). Two block quotes in '## Isolated workspace': recovery at runtime-execution.md:588-593, setup/commit at :595-606, mandated together ('both verbatim blocks of this section — first the fast-forward recovery … then the isolated setup/commit rule'). Recovery names git rev-parse HEAD, git status --porcelain, git merge-base --is-ancestor HEAD <expected base>, git merge --ff-only <expected base>, says '**proceed** — a clean ancestor is the expected starting state, not a fault', and stops only on '**divergent or dirty**'; no '$(' and no 'git -C'. Mandatory HEAD precondition rule 1 now ends 'This step obtains the base commit and nothing else: … is rule 2, which is where isolated work is answered'; rule 2 carries 'the agent's first action there is plain `git rev-parse HEAD`'. STALE_BASE_COMMIT '8c86eae' and SECOND_INCIDENT_EVIDENCE '547,175 subagent tokens' both resolve. Tests: Ran 185 tests OK exit 0. Context-budget classes green; fixture names IMPL-27 in the chapter-4-waves-4-6 record with NO BREACH. Gate bullet 8 delegated to the sweep. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-28` | verified | Reader verbatim -> ['references/review-lifecycle.md'] (emission []). Rule at references/review-lifecycle.md:313-319 inside '## Expected effects': author '**executes**' the Read how and shows it '**discriminates**', names the whole-graph-count inadmissibility parallel, the revert-style probe for an existence observable, 'name who observed the other value' for a manual reading, and 'it adds no cell'. Table shape unchanged at four cells (Finding &#124; Observable &#124; Read how &#124; Value at emission). finding_guard.py check --root . --base HEAD exit 0: 899 findings, 889 cards, 188 open; 834 artifacts in scope, 834 Git-visible, 0 changed. Tests: Ran 83 tests in 1.150s OK exit 0. Context-budget classes green; fixture records 'references/review-lifecycle.md +1,397 B (IMPL-57 +718 B, IMPL-28 +679 B)' in review and delivery and the same +1,397 B component in experience and memory, all NO BREACH, design unchanged at 51,416 B. skill_payload_budget exit 0. Gate bullet 7 delegated to the sweep. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-29` | partial | Reader verbatim -> {'engines': '>=22', 'engines_accepts': [22, 24, 26], 'gate_accepts': [22, 24, 26]} (emission gate_accepts [22]); COVERAGE_MEASUREMENT_MAJOR = 22 is a single value (run-node-coverage.js:20). node_runtime.py raises SkipTest only on shutil.which('node') is None (:94-97) and AssertionError NODE_RUNTIME_WRONG_MAJOR otherwise (:110-115). NODE_COVERAGE_RUNTIME_UNSUPPORTED byte-identical at run-node-coverage.js:152 (same line as 9aeaa79~1). All three node-version pins unchanged ('22' at tests.yml:33, tests.yml:97, prototype-refresh.yml:55; git diff --stat dc65288 HEAD over both files empty). executable-quality-baseline.json untouched this round. Tests: Ran 21 tests in 0.244s OK exit 0. NOT MET — DoD 3: 'resolve_node_22 = resolve_supported_node' survives at tests/node_runtime.py:125 with two live callers (tests/test_design_prototype_product_contract.py:10,32 and tests/test_prototype_delivery_handoff_contract.py:11,485); the card's step 2 required renaming it and updating every caller. NOT MEASURED — DoD 8: the four npm commands on the coverage major are sweep-owned and were not run (host default node is v26.0.0). Gate bullet 7 delegated to the sweep. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-30` | partial | Two committed fixtures added by f1259f5: tests/fixtures/protected-runtime-record/claude-subagent-transcript.jsonl (6,522 B, 14 records) and codex-rollout.jsonl (3,073 B, 12 records). CapturedNativeRecordTests reads them from file at :1041, :1098, :1152, :1208, :1257 — no dict literal. Claude fixture agentId 'a866eb2d5045ef0b9' differs from sessionId '06484282-62cb-47cc-91ef-23d807bb2592', so it can demonstrate the precedence (proved by mutation 1). Redaction verified by inspection and by mutations 2-3: every message.content entry is a bare {'type': …} marker, no text key, no tool_result payload, no absolute path. tools/protected_runtime_record.py is untouched by the card (f1259f5 changed only two fixtures and one test module) and untouched by the whole round (git log dc65288..HEAD over that path is empty; last change 7f50b11, a prior round), so every BLOCKED: coordinate and error identifier is byte-identical. Tests: Ran 22 tests in 0.213s OK exit 0, including test_claude_transcript_yields_agent_id_not_parent_session (:404) and test_codex_rollout_reads_model_and_effort_from_payload (:500). NOT MET — DoD 3. Gate bullet 6 delegated to the sweep. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-31` | verified | Read how re-run at 16aa807, exit 0: {'recommendation_field': 2, 'recommendation_reason_field': 2, 'short_code_field': 1, 'all_recommended': 3, 'eli5_field': 1}. Ran 11 tests OK exit 0. tests/test_guide_me_contract.py:184 adds template-scoped assertIn('Recommendation:'); :190-198 mutation tuple; new test test_recommendation_fields_are_pinned_inside_the_step_four_slice :222-241 with helpers step_four_slice :61 and has_step_four_recommendation :68. ruff format --check and ruff check on the module both exit 0. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-32` | verified | short_code_field moved 0 -> 1: same reader against pre-card blob 18cf7b9^:guide-me/SKILL.md prints {'short_code_field': 0, ...}; at 16aa807 it prints 1 with recommendation 2, reason 2, all_recommended 3, eli5 1. Product line added to the Step-4 fence: `Code: the full codes this block displays, in order — D1-A, D1-B, D1-C — one of which is the whole reply`; the `&#124; Code &#124; Option &#124; What happens &#124; What it costs or forecloses &#124;` header is unchanged. Tests: assertIn('Code:', template) :189, mutation tuple :195, has_answer_surface marker :154. Ran 11 tests OK exit 0; ruff clean. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-33` | verified | all_recommended = 3 at 16aa807, exit 0. Whole-file assertIn('all-recommended', SKILL) replaced by step_four_slice(SKILL) at :325; 'literal token' and 'mixed walkthrough removes the bulk route' re-scoped to normalized(step_four_slice(SKILL)) at :330-332; new tests test_bulk_contract_is_pinned_inside_the_step_four_slice :334, test_dropping_one_documented_exclusion_reddens_the_contract :342 (loops all six BULK_EXCLUSIONS as real product mutations), test_relocating_the_bulk_paragraph_out_of_step_four_reddens :351; helpers :75-105. git show ad0ae54 leaves every accepts_bulk fixture assertion byte-identical. Ran 11 tests OK exit 0; ruff clean. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-34` | verified | eli5_field = 1 at 16aa807, exit 0. ELI5_RESTATEMENT_CLAUSE / ELI5_PRECISE_COMPANIONS / has_eli5_restatement_without_displacement at tests/test_guide_me_contract.py:125-144; assertIn(clause, template) :187; clause in mutation tuple :196; new test test_eli5_never_displaces_the_evidence_and_consequence_table :205-219 incl. the ELI5-only fixture. Ran 11 tests OK exit 0; ruff clean. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-35` | verified | Read how re-run at 16aa807, exit 0: {'capability_preflight': True, 'blocked_launch_call': True}. Both template lines present: references/runtime-execution.md:238 `- **Missing admission coordinate:** ...` and :239 `- **Receipt-producing launch call:** ...`. Both literal lines added to PRE_ADMISSION_BLOCKED_RUNTIME_FRAGMENTS at tests/test_runtime_execution_contract.py:126-127, consumed by pre_admission_blocked_document_defects :2753-2762 and iterated per fragment by test_pre_admission_block_is_narrow_and_mutually_exclusive :3177-3202. Ran 185 tests in 27.491s OK exit 0; ruff clean. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-36` | verified | Read how re-run at 16aa807 (pipe decoded), exit 0: loop-measure-ref-reach=--no-merged,branch,rev-list of 15; open-threads-sweep=--no-merged,branch,rev-list of 15. Attribution measured: finding_guard.py AST half = [] (unchanged, per edge case 4) and review-cycle/SKILL.md at d9cd03f^ scans [] while at 16aa807 it scans --no-merged,branch,rev-list, so the whole non-empty left half comes from review-cycle/SKILL.md. review-cycle/SKILL.md:321-322 states 'read-only parked read, checking nothing out'. New test test_review_cycle_loop_measure_reads_parked_delivery at tests/test_lightweight_contract.py:1072-1092. Ran 70 tests in 30.584s OK exit 0; ruff clean. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-37` | verified | Read how re-run verbatim at 16aa807d, exit 0: python_env_lines 1 for CLAUDE.md/README.md/AGENTS.md, node_runtime_lines 3, python3_commands 11 (emission had python_env_lines 0). PYTHON_RUNTIME_PRECONDITION at tests/test_version_consistency.py:73, presence entry :413, ordering assertLess :452, mutation row 'removed Python runtime precondition' :855. Tests: exit 0, Ran 27 tests in 0.678s, OK. ruff format --check and ruff check both exit 0. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-38` | verified | Read how re-run verbatim, exit 0: 'retired-recipe 0 dispatcher 2'. tracked_markdown_records count is 0 in CLAUDE.md, start-impl/SKILL.md and impl-verify/SKILL.md. CLAUDE.md:232-233's replacement claim is true: 'Stage this report by exact path, then run' at start-impl/SKILL.md:502 and impl-verify/SKILL.md:556. Three staging assertions present and unchanged (tests/test_runtime_execution_contract.py:5149, :5167, :5322) - c489b7e touched only CLAUDE.md and tests/test_lightweight_contract.py. Tests: 70 OK and 185 OK, both exit 0. ruff clean. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-39` | verified | Read how re-run verbatim, exit 0: {'write_ceiling_bytes': 229, 'shortest_chain_hop_bytes': 25, 'naming_docs_read': 4, 'naming_docs_stating_the_ceiling': 4, 'deepest_writable_basename_bytes': 209, 'chain_hops_left_there': 0} - 4 of 4, not the minimum 1. Sites: references/review-lifecycle.md:37-39, impl-guide/SKILL.md:283-284, start-impl/SKILL.md:345-346, impl-verify/SKILL.md:305. New module derives the number live (tests/test_naming_ceiling_contract.py:39-53), no 229 literal. Tests exit 0, Ran 4 tests, OK. skill_payload_budget.py exit 0. ruff clean. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-40` | verified | Read how re-run verbatim, exit 0: {'printout_fields': 22, 'global_set_fields': 3, 'full_enumeration': 2, 'bounded_stand_in': 1}. references/prototype-delivery-phase-machine.md:52 now reads 'O(n): {sha256 digest of the canonically ordered globally open refs}, cardinality {n}' with :53-54 keeping the two deltas bracketed. derive computes the digest itself (review-cycle-phase-contract.py:2891) and takes no digest parameter; _require_next_snapshot's reconstruction check at :3836-3842; the pre-existing left/entered recomputation and message are untouched (no '-' line for them in e8d89b3); record_iteration still stores global_open_set=snapshot.open_set (:4070). Tests: exit 0, Ran 183 tests in 12.251s, OK. ruff clean. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-41` | partial | 7 of 9 DoD met. Unmet: Bullet 1 NOT MET: the card's own Read how, re-run verbatim from the repository root at 16aa807d (exit 0), prints 'parsed 834 of 834 files; 18247333 of 18247333 bytes'. The DoD requires the parsed counts to fall strictly below the present counts - 'the two sides stop being equal' - and they have not. The boundary is the path part 'archive' (references/finding_guard.py:192) and no such directory exists (find docs/audits docs/impl-guides -type d returns only the two roots and two d2-fixtures), so nothing is deferred. The shipped suite pins that state explicitly: test_the_boundary_defers_nothing_in_this_repository (tests/test_finding_guard.py:3066-3079) asserts deferred == []. Bullet 6 (coverage --fail-under=91) delegated to the authoritative sweep, not measured here. Evidence: Mechanism landed: _discover splits on RETENTION_PART with the symlink refusal tested first (references/finding_guard.py:1865-1883); _admit_deferred re-parses to a fixpoint every deferred artifact the retained graph names (:1912-1951); references/review-lifecycle.md:389-410 states the boundary and what an excluded artifact loses. fb657b7 touches only three files, adding no registry, manifest or JSON. Tests: exit 0, Ran 282 tests in 297.480s, OK. ruff clean. The implementation is also stronger than the card's last edge case asked: it keeps the immutability guard reading git diff rather than _discover, and test_rewriting_a_committed_deferred_artifact_is_still_refused asserts the opposite of the weakening the edge case anticipated. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-42` | partial | 4 of 8 DoD met. Unmet: The fixture half of the card never landed. b75bee0's numstat is '177 0 tests/test_skill_behaviour.py' and nothing else; git log on tests/fixtures/skill-behaviour/context-budget.json shows its newest touch is the unrelated integrator commit bd6263d. Consequences: (1) NOT MET - what_is_measured still carries the claim verbatim: 'The ceiling applies per skill, not to the family sum - nobody invokes three skills at once.' (2) NOT MET - the fixture's top-level keys are version, measured_at_commit, unit, current_remeasure, what_is_measured, headroom_rule, on_failure, families, headroom_rule_fraction; there is no mandated_delivery_round key. (4) NOT MET on its ceiling half - families.delivery.ceiling_bytes is 255000, not the 137000 the DoD names (moved by 3d8e8bf and later re-records, not by this card). (3) counted as met only as a mechanism: the consuming test at tests/test_skill_behaviour.py:2905-2910 begins 'if DELIVERY_ROUND_RECORD not in self.budget: self.skipTest(...)', so on the shipped tree the guard never runs - it is the module's one skipped result. Evidence: Card's Read how re-run verbatim at 16aa807d, exit 0: (4, 590434, 292701, 255000) against the emission value (4, 469910, 248987, 137000). Tests: exit 0, Ran 255 tests in 52.934s, OK (skipped=1) - the skip is ContextCostTests.test_the_recorded_mandated_delivery_round_matches_a_live_remeasure. B0_CONTEXT_REMEASUREMENT_HISTORY untouched (grep -c on the commit diff = 0; the commit is purely additive). mandated_delivery_chain() raises rather than returning an empty sequence, satisfying the card's first edge case. ruff clean. The report's Deviations item 8 documents the dispatch rule that produced this class of gap (workers told not to touch context-budget.json, integrator to re-record) and records the integrator discharging it for IMPL-66 at ba25a0c; no equivalent discharge exists for IMPL-42. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-43` | verified | closed command exits 0, prints 'closed findings: 711 / 899', 716 lines, 113 rows with Emitted!=Closed. Census re-run: 'closure-side 6 emission-side 6 readers 18' (guide value at emission was 'closure-side 0 emission-side 3 readers 17'). Two runs cmp-identical; no datetime/time/mtime/git call on the dating path (only two prose hits at finding_guard.py:1935,2551). review-cycle/SKILL.md:65 severity-floor row reads 'set from finding_guard.py closed'. tools/skill_payload_budget.py exit 0. Impl at references/finding_guard.py:3874 closed_findings, :3945 _print_closed, :4041 choices, :4162 dispatch. Ran 6 tests in 2.545s OK. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-44` | verified | classify_dev_pins at tests/test_dependency_contract.py:316, signature (requirements: list[str], installed: Callable[[str], str&#124;None]); body :337-:357 contains no importlib call (module's importlib uses are at 41-42,186,301-312,446). DevPinClassificationTests (:578-:632) drives only stub lookups, no skipTest branch, exit 0 OK on this host. Live-host test still fails on a real drift: 'DEV_DEPENDENCY_MISMATCH: ruff is pinned to 0.16.0 but 0.16.2 is installed; coverage is pinned to 7.15.2 but 7.15.4 is installed' at :572 — the DoD-3 behaviour, measured. Absent branch is :574 skipTest. Card scope is a tests/ file so the tools/* coverage floor cannot move. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-45` | partial | 5 of 6 DoD met. Unmet: DoD-5 'impl-guide/SKILL.md is at or below 33,000 B': measured wc -c = 33212 B, over by 212 B. tools/skill_payload_budget.py exits 0 only because TARGET_BYTES was raised 33,000 -> 37,000 at 18ede85 (landed decision, docs/audits/operator-decisions-20260903-0839.md). The card's What-to-do step 4 said to 'pay for the addition in the same file'; that was not done — the global target moved instead. Substantive work is fully landed and tested. Evidence: impl-guide/SKILL.md:53-55 carries the refusal sentence naming design-prototype, /ux-review, /conversion-review, /legal-review, before the first ### sub-route (### Goal-resume input). tests/test_prototype_delivery_handoff_contract.py:937 PrototypeCommentDumpIntakeRefusalTests (3 tests) + predicate intake_dump_refusal_errors at :905. git show --stat 86b2e35 and 2beb0de each touch only impl-guide/SKILL.md and the contract test — no fixture, no frontmatter (diff is +4 body lines at @@ -50,6 +50,10 @@). Four-brief matcher at HEAD: EN impl-guide 2.5854545454545454 / design-prototype 1.623916083916084; PL_no_diac design-prototype 1.0 ties learn-project 1.0; PL_diac design-prototype 2.0, review-cycle 1.25; bare_PL design-prototype 2.0 — byte-identical with the card's sentence deleted (diff empty), so this card moved no routing number. Ran 19 tests in 5.277s OK. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-46` | verified | tests/test_skill_payload_budget.py:27-46 derives the directory-side set from iterdir with discover's own exclusions and asserts SET EQUALITY (assert_discovery_matches_directories at :61, messages 'discovery omitted: …' / 'discovery invented: …'). Named tests :75 equality, :78 omission, :89 phantom, :103 dir-without-SKILL.md, :128 json one-record-per-skill, :136 session-learnings-exactly-once. Measured: python3 tools/skill_payload_budget.py --json exit 0, 30 records, session-learnings record count = 1; existence half is the separate command ls -d session-learnings -> session-learnings; neither piped into head. Ran 20 tests in 0.392s OK. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-47` | verified | tests/test_report_content_contract.py:2889 basic_regex_alternation_patterns, :2954 basic_regex_alternation_rows, :2962 BasicRegexAlternationInExpectedEffectsTests; boundary BASIC_REGEX_RULE_COMMIT='75a6362' at :2790 with floors 134/21/33 at :2804-:2806. Refusal message at :2992 interpolates the report path, the finding ref and ends 'select `-E` (or `-P`)'. Independently re-derived corpus at HEAD: 40 post-rule reports with an Expected effects table, 134 pre-rule; post-rule violating = 0; pre-rule violating = 21 reports / 41 rows — reproducing the implementation report's '41 subtest failures across 21 committed reports' exactly. No docs/ report touched by 139f3dc. Ran 6 tests in 9.228s OK. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-48` | verified | brain-memory/SKILL.md:71 '### Startup routing table' with rows :75-:83 — code/ui/vault/openclaw Owner-Profile 'no', people/company/communication 'yes'; step 1 at :60 now routes by task class and the old unconditional wording is asserted absent at tests/test_brain_memory_contract.py:874. references/memory-schema.md:88 states one bound (40,000 B), :90 the section-aware over-bound read naming read and skipped sections, :92 'Minimum headroom: 8,192 B … report it by name'; 'headings only' no longer occurs. tests/test_brain_memory_contract.py:665 StartupRoutingContractTests over the synthetic vault fixture build_vault (:783). tools/skill_payload_budget.py exit 0; tests.test_skill_behaviour -k test_the_recorded_family_maximum_matches_a_live_remeasure exit 0 OK; the memory family record names 'references/memory-schema.md +1,247 B (IMPL-48)' with NO BREACH at the then-85,000 B ceiling. Ran 54 tests in 106.736s OK. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-49` | verified | brain-memory/SKILL.md:136-171 and session-wrap-up/SKILL.md:205-235 carry identical profile tables (thin 2,500 B / durable 12,000 B), identical 5-item selection rule, and the one-receipt rule (brain-memory:134 '**Always write the note.**', session-wrap-up:201 '**A note is always written.**'). Profile stated as NOT a record_type at brain-memory:140-142. doctor.sh:269-274 receipt_profile_budget, :282-299 has_backlog_dump (run>=4), :356-374 the two warn calls; warn() at :52 does not touch exit status. memory family live remeasure: recorded 89347 == live 89347. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-50` | partial | 5 of 6 DoD met. Unmet: DoD bullet 6's 'no ceiling rises' clause is false and is attributable to this card. The memory family ceiling was 85,000 B at the guide-adding commit dc65288 and still 85,000 B at b8bb38d. The next integration re-record, bba79df — subject 'chore: re-record the context budget and re-floor review and memory [chapter 4 wave 3]' — carries memory: (94000, 85234). `git log --oneline b8bb38d..bba79df` contains this card's commit bfad054, and the maximum it left (85,234 B) is above the 85,000 B ceiling that then had to move. The card's own step 1 grows brain-memory/SKILL.md, a memory-family skill, so this is causal, not coincidental. The other two clauses of the bullet ARE met: skill_payload_budget.py exits 0, and memory recorded 89347 == live 89347. Evidence: brain-memory/SKILL.md:62 '**Never load `AI/Sessions/__index.md` whole.** ... *before* retrieval ... a bounded query slice, never the file ... fall back to a local lexical search'; :67 '**Supersession is read in both directions.** ... never presented as current and never suppressed'; :61 'Compare `snapshot_date` against `updated:` ... read its content as of `snapshot_date` and say so'. memory-curate/SKILL.md:75 '### The deterministic refresh is separately runnable', :77-87 'without Phases 2–5' / 'never entered implicitly', :83 'writes exactly one path, `AI/Sessions/__index.md`', :63-66 'derived from the rows' / 'never a second store'. Forbidden dirs: tests/test_memory_curate_terminal_gate.py:20 FORBIDDEN_WRITE_DIRECTORIES, memory-curate/SKILL.md:29-30, brain-memory/SKILL.md:305,309. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-51` | verified | New module tests/test_vault_review_scope_contract.py exists as Scope requires. vault-review/SKILL.md:32 '## SCOPE RESOLUTION', :34 'This step runs **first** — before area selection and before any area reference file is loaded'; three profiles at :40 `shared-agent-memory`, :44 `openclaw/full-vault`, :48 `explicit-folder`; :66 '3. **Locate the bot — conditionally, on the profile resolved above.**' with :71-72 'the condition is dependency, not profile name'; :124 '**The default set is profile-scoped, not vault-total-scoped.**'; :154 'Above 500 notes **in the resolved lane** — never the vault total —'; :35 untrusted-content.md 'remains the first read of the run for every profile' plus :61 in PREPARATION; :77 writer map from actual `generated_by` frontmatter; :51-52 unresolvable scope 'asks the operator once ... never falls back'. Ordering machine-checked by scope_precedes_area_loading() at tests/test_vault_review_scope_contract.py:34. No ceiling rise attributable: 9c25101 sits in b8bb38d..8306a85 and the fixture at 8306a85 reads memory: (94000, 89347) — same 94,000 ceiling bba79df already carried; live remeasure 89347 == 89347. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-52` | verified | Live derivation at 16aa807, headroom_rule_fraction=0.1: review 214000/142103 = 33.60% no ack; delivery 255000/164038 = 35.67% no ack; experience 154000/133706 = 13.18% no ack; design 57000/51416 = 9.80% ack '5,584 B — design-prototype is payload-exempt...' (context-budget.json:569); memory 123000/89347 = 27.36% no ack. `git show 7049070 --stat` = 1 file changed, 136 insertions, 0 deletions (tests/test_skill_behaviour.py only) and grep -c B0_CONTEXT_REMEASUREMENT_HISTORY over that diff = 0. The fixture half 8306a85 has ZERO +/- lines matching "ceiling_bytes"; only measured_max_bytes, five acknowledgements, the new headroom_rule_fraction key and the on_failure prose moved. headroom_acknowledgement_defects() (tests/test_skill_behaviour.py:2704-2769) reads spec['ceiling_bytes'] and derives no ceiling. on_failure now names both branches. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-53` | verified | docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-impl-report-20260903-0720.md exists, 339 lines, minute-stamped, added by f331531. Cites the guide by exact path at :6 and :31; all three refs in full at :43 and one `## Card results` row per card at :124-130. Result commit cell :60 = f7fb3621857b19c62109a48e24f4c62ee3f37546; re-run here `git cat-file -e f7fb362^{commit}` exit 0 and `git rev-parse f7fb362^{commit}` returns exactly that. After-the-fact statement at :10; three mandatory labels at :15-22; unrecoverables named at :38, :44, :58, :66, :71, :136-149, :151-166. No committed artifact of the chain modified: `git log --oneline dc65288..HEAD --name-only -- 'docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022*'` lists only the addition ea7b43b, its revert 257c025, and the addition f331531 — none of the eleven pre-existing artifacts appears. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-54` | verified | In the artifact IMPL-53 created (extended in place, no second report): `## Probe results` at :151 with the mandated seven-column header and zero data rows plus its stated reason at :156-166; reasoning-tier row resolved and split at :70-75 (round's own tier = unrecoverable; authoring runtime = Workstream F, standard, Opus 5 / claude-opus-5, effort medium); `## Deviations from plan` at :258 with five items, item 1 the TARGET_EXEMPTIONS decision and item 2 the three-family context-budget re-record with a before/after/delta table; `## The two edge cases IMPL-3 raised, stated in full` at :204-226 in prose. Attribution audit — every figure re-opened and matched: 442 .md at f7fb362 (git ls-tree -> 442); 16 files/1037 insertions/74 deletions (git show --stat, exact); '8 match, 1 green-control, 1 under-prediction', 'the old rule moved 1,742 lines ... across 73 files', 'compared 356 of 356 artifacts against the base', 'would retire a shipped flow', '30,166 B ... Nothing restatement-shaped was left to cut' all present in git show f7fb362 --format=%B; '166 B over; the hard cap is untouched and unwaivable' present as an added line in the commit's diff of tools/skill_payload_budget.py; review 60,200->60,409 / experience 112,204->112,405 / memory 59,382->59,601 are exactly the three -/+ measured_max_bytes pairs in the commit's diff of context-budget.json. `ls docs/impl-guides &#124; grep 'code-review-report-v12-impl-guide-20260805-1022-impl-report-'` returns exactly one path. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-55` | verified | start-impl/SKILL.md:475-478 carries the obligation under the template's ## Deviations from plan heading (:472), naming both discharges and blocking `implemented`. Derived guard tests/test_falsifiable_card_contract.py:2094 ReportedArtifactObligationTests resolves the named heading against block_headings. Enforcement tests/test_report_content_contract.py:12987 reported_artifact_errors + class :13036, boundary REPORTED_ARTIFACT_RULE_COMMIT='b75bee0' (:12823) asserting offenders=={} post-rule. skill_payload_budget.py exit 0 (largest design-prototype 43942 B, target 37000). finding_guard.py check --root . --base HEAD exit 0: 899 findings, 889 cards, 188 open, 834 artifacts, 0 changed. ruff format --check . exit 0 (192 files), ruff check . exit 0. mypy + coverage floors deferred to the authoritative sweep. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-56` | verified | start-impl/SKILL.md:425-427 states both rules naming `## Card results` and `## Probe results`, including 'a missing row is a skipped probe'. Derived guard tests/test_falsifiable_card_contract.py:2179 ProbeCoverageObligationTests. Enforcement probe_coverage_errors (:13278) and dod_figure_errors (:13320) with class :13355; boundary PROBE_COVERAGE_RULE_COMMIT='a5f2692', pre-rule floors 113/41/3 and post-rule offenders=={}. skill_payload_budget.py exit 0; ruff format/lint exit 0. mypy + coverage floors deferred to the authoritative sweep. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-57` | verified | references/review-lifecycle.md:327-331 (incomplete prediction, amended and re-run, runner marks `incomplete-prediction:`) and :332-334 (unreddened prediction stays a reported mismatch). tools/probe_runner.py:2400-2409 emits the marker only for `predicted < set(turned red)`. Verdict vocabulary byte-identical to base bd3c13d in start-impl/SKILL.md:454 and impl-verify/SKILL.md:409. Card commit f05991f shrank both skills (start-impl 32347->32344 B, impl-verify 32995->32994 B); skill_payload_budget.py exit 0. ruff format/lint exit 0. tools/* coverage floor and mypy deferred to the authoritative sweep. Guide-text defect noted: the DoD says 'the exact five' verdicts; the published closed set is six words (match, mismatch, green-control, refused, restore-failed, skipped). |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-58` | verified | Re-ran the card's own Read how verbatim: both contract briefs now print `review-cycle` (emission value was `impl-guide` for both). Neither explicit-plan-only-en (fixture lines 261-273) nor direct-change-en (282-296) carries a known_limit; measured.known_limits is 5 at HEAD against 7 at base bd3c13d, with omissions 0 and false_claims 0. claim_threshold 0.5 unchanged; set-diff of every "brief" string against bd3c13d shows removed:[] and only IMPL-66's two tests-review additions. skill_payload_budget.py exit 0; finding_guard.py check exit 0; ruff format/lint exit 0. Full suite + mypy deferred to the authoritative sweep. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-59` | verified | start-impl/SKILL.md:327-328 inside ### Final check (:321) names ./install.sh, the `*/SKILL.md` set, and 'tracked versus each agent's installed count in Installation'. Template field at :375 with its `not applicable` form. Enforcement installation_field_errors (:13589) + InstallationEvidenceFieldTests (:13637), boundary INSTALLATION_RULE_COMMIT='a5f2692' with pre-rule floors 113/113 and post-rule offenders=={}. Delivered report itself carries the field at line 24 (`tracked 30; claude 30; codex 30`). skill_payload_budget.py exit 0; finding_guard.py check exit 0; ruff format/lint exit 0. mypy + coverage floors deferred to the authoritative sweep. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-60` | verified | tools/probe_runner.py:2378 computes containment only when the red set is empty; :2380-2394 returns verdict `refused` with the temp-root-contained reason plus the byte-for-byte restore clause; :2410-2412 keeps `green-control` and puts the caveat in Result.caveat, documented at :537-541 as riding outside `reddened` because the report contract prints `—`. Cross-references exist both ways: references/scratch_workspace.py:3729-3731 and tools/probe_runner.py:91-95. The refusal code is in the derived refusal vocabulary (RefusalVocabularyTests) and the macOS integration arm test_an_unobservable_empty_difference_is_refused_inside_the_child runs the real managed entry point and reads the reason from the child JSON. ruff format/lint exit 0; tools/* and scratch_workspace coverage floors and mypy deferred to the authoritative sweep. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-61` | partial | 5 of 6 DoD met. Unmet: DoD 4 ("Every recipe in tracked skills and references that names a toolkit-internal executable for a foreign target resolves it from the installed toolkit, asserted by a derived sweep") is NOT met. The sweep exists and is derived (tests/test_lifecycle_gate_dispatch.py:975 unresolved_recipes, :994 InstalledToolkitRecipeSweepTests, non-vacuity asserted at :1001), but :914 UNRESOLVED_TOOLKIT_RECIPES freezes TEN still-unresolved recipes as the expected residue instead of zero. At least two are unambiguously foreign-target recipes: progress-status/SKILL.md:45 `python3 references/finding_guard.py check --root {root} --base HEAD` and operator-brief/SKILL.md:130 `python3 references/finding_guard.py check --root . --base HEAD` — the exact defect shape the card's own Read how counts. Evidence: DoD1/3 met: tests/test_foreign_repo_gate.py:1132,:1143 (planted executable + non-executable lookalikes, real temp git repo, dispatch_plan returncode 0, both sentinels absent) and :1153 (argv and _argv_sha256 identical bare vs planted; argv[1] == ROOT/references/finding_guard.py). DoD2 met: :1163 in-test falsification plus my own M4. DoD5 met: reading re-run at delivered tree = {'target_relative_recipes': 0, 'resolved_toolkit_recipes': 3, 'planned_argv': [python3.14, '<worktree>/references/finding_guard.py','check','--root','<worktree>','--base','HEAD'], 'planned_cwd': 'toolkit'} vs emission 3/0/target-relative. DoD6: `python3 tools/skill_payload_budget.py` exit 0 (measured); suite/ruff/mypy/shellcheck delegated to the authoritative sweep. The three protected-actor recipes ARE fixed: impl-verify/SKILL.md:46, outcome-review/SKILL.md:98, redo-code-review/SKILL.md:37 all carry <resolved-toolkit>/. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-62` | verified | DoD1: tests/test_runtime_execution_contract.py:84,:85,:96 and tests/test_report_content_contract.py:7451-7453 all assign from tools.protected_runtime_record.{RECORD,RECEIPT,WRITER}_FIELDS; the only literal member lists left are the producer's own at tools/protected_runtime_record.py:27,:37,:49. DoD2: measured by mutation (both consumer modules and the document assertion test_documented_direct_record_and_verifier_template_are_complete redden). DoD3: measured — the failure names the missing key verbatim: "documented direct_launch_receipt keys do not match the producer: missing ['issued_by'], unexpected []"; the 'exactly one test' clause deviates (3 turned red). DoD4: tests.test_report_content_contract.DirectProtectedAdmissionInVerificationReportsTests -> `Ran 18 tests in 272.416s`, `OK`; `python3 references/finding_guard.py check --root . --base HEAD` exit 0, 'finding guard: ok (899 findings, 889 cards, 188 open); 834 artifacts in scope, 834 Git-visible, 0 changed since the base'. DoD5: runtime module green; ruff/mypy/coverage floors delegated to the authoritative sweep. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-63` | verified | DoD1: tests/test_report_content_contract.py:11887 is `PROJECTION_FIELDS = durable_projection.PROJECTION_FIELDS`; no literal copy remains, and test_the_documented_fence_is_the_producer_field_tuple_in_order asserts `assertIs(PROJECTION_FIELDS, durable_projection.PROJECTION_FIELDS)` so even a re-declared equal tuple would fail. DoD2/3 measured by real mutation (below); the comparison is ordered because documented_projection_fields returns a tuple compared with != at :11928. DoD4: card class green; `python3 references/finding_guard.py check --root . --base HEAD` exit 0. Card's own Read how re-run at the delivered tree: {'cost_vector_present': True, 'receipt_derived': True} (emission: cost_vector True, receipt-derived False). Presentation-only boundary confirmed: `grep -c durable_projection references/finding_guard.py` -> 0. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-64` | verified | DoD1-3: tests/test_finding_guard.py:6478 test_the_canonical_pre_admission_report_clears_both_guards_in_one_run reads the real fixture tests/fixtures/pre-admission/canonical-block.md (whole report body: pre-admission-blocked-v1 marker, Missing admission coordinate, Receipt-producing launch call, empty ## Probe results, canonical falsifiability rows, Handoff State blocked), commits a verified round into a temp git root, and asserts pre_admission_blocked_report_errors == [], verification_admission_report_errors == [], analysis.errors == [], guard_changes == [], open_findings == []; then the blocked variant yields both IV-required downgrade errors (one per card, exact strings) and the report-content error 'pre-admission blocked Card verification outcomes are not all `not checked`'. DoD4 measured by mutation M1. DoD5: lossless guard measured exit 0 ('finding guard: ok (899 findings, 889 cards, 188 open)'); the finding_guard coverage floor plus suite/ruff/mypy are owned by the authoritative gate sweep. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-65` | verified | DoD1: brain-memory/setup/doctor.sh:612 check_mcp_readiness, :618 check_mcp_corpus, :645 check_mcp_query called unconditionally in sequence at :667-669 after the registration/transport verdicts; test_a_healthy_server_prints_one_verdict_line_per_layer requires exactly one line for each of rejestracja/transport/gotowość/korpus/zapytanie and OK for the three new ones. DoD2: probe_layer maps rc==124 to warn 'brak odpowiedzi w ciągu ${BRAIN_MEMORY_PROBE_TIMEOUT_SEC}s (limit diagnostyki, nie limit klienta)' (doctor.sh:588-590); test asserts returncode 0 and elapsed < 60.0 s against the client's own 150 s call timeout. DoD3: check_mcp_corpus containment check (doctor.sh:628-641) warns naming 'agent main'/'korpus impl-guides' while gotowość and zapytanie stay OK. DoD4: every layer warns, never fails; check_mcp_corpus carries `&#124;&#124; return 0`; exit 0 asserted under HANGING_STUB. DoD5: `grep -nE '\b(timeout&#124;gtimeout)\b' brain-memory/setup/doctor.sh` -> no hit, asserted by test_the_bound_is_not_gnu_timeout over doctor.sh and lib.sh. DoD6: profile.py:33 DEFAULT_TIMEOUT = 150 and :40 "OPENCLAW_MCP_TIMEOUT_SEC": "150" unchanged; `git log --oneline 4836089..HEAD -- brain-memory/setup/profile.py` is EMPTY. DoD7: `shellcheck --severity=error brain-memory/setup/doctor.sh brain-memory/setup/lib.sh` exit 0 (measured); ruff/mypy delegated to the authoritative sweep. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-72` | partial | 5 of 7 DoD met. Unmet: DoD 4 ("No `ceiling_bytes` value differs from `HEAD`", reinforced by What-to-do step 6 "Move no `ceiling_bytes`") is NOT met: against 86969a2 (the guide-time HEAD the card measures from) four ceilings moved in the delivered tree — review 124000->214000, delivery 137000->255000, experience 144000->154000, memory 85000->123000 (design correctly unchanged at 57000). DoD 5 ("git diff 86969a2 -- context-budget.json shows ... only additions and the four measured_max_bytes lines") is NOT met: a JSON-level comparison of the two revisions shows changed keys beyond that set — the four ceiling_bytes, delivery's measured_max_skill (impl-verify->start-impl), latest_remeasurement_rationale for ALL FIVE families, and the fixture's top-level on_failure string. The nine explicitly protected record prefixes had no content change (the raw diff's `-` lines for v4_contracts_remeasurement_rationale are trailing-comma-only), so the history-rewrite prohibition itself holds. Evidence: DoD1 met in substance: `python3 -m unittest tests.test_skill_behaviour.ContextCostTests` -> exit 0, `Ran 37 tests in 38.488s`, `OK (skipped=1)`. The card's literal 'Ran 25 tests' figure moved because later cards added tests; the one skip is IMPL-42's conditional mandated_delivery_round skip, unrelated. DoD2 met: the source Read how prints `[]` at the delivered tree. DoD3 met: every family carries exactly one new flow_speed_remeasurement + _rationale successor; every rationale opens 'Flow-speed recovery remeasurement (merged-review-v5 IMPL-72, drift opened by 7060814 resolve staged gate commands from toolkit root)', naming commit 7060814 as required; design carries the zero-delta record (delta_bytes 0, component_deltas {}). Byte-identity to the canonical rendering is live — falsifiability sample C proves it. DoD6/7 delegated to the authoritative gate sweep (ContextCostTests itself is green; CI is red repository-wide for unrelated documented reasons). |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-73` | verified | Reader re-run verbatim at 16aa807: {'detachment_rules': 8, 'background_instructions': 1} (emission {0,1}). Rule text: references/worker-execution-protocol.md:202-206 names nohup/setsid/disown/start_new_session/reparent-to-pid-1 and 'survives a stop'; second carrier :289-290; start-impl/SKILL.md:228 'Never a detached process (`nohup`, `setsid`): it survives a stop, unconsumed'. Sweep: detachment_boundary_defects + DetachedLaunchBoundaryTests at tests/test_skill_behaviour.py:6578-6635, empty on tree. wc -c start-impl/SKILL.md = 34525. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-74` | partial | 5 of 6 DoD met. Unmet: Bullet 2 ('the same reading still returns documented_mandated_gate_invocations: 12') is NOT met: measured 13. The report's own reading records 13 both at the delivered tree and at its base 257c0254 before any edit, so the extra documented invocation predates this card, but the bullet as written is unmet. Bullet 6's staging-order half ('the report is staged before the content gates') is a claim about how the round was run and is not re-measurable from the delivered tree; its measurable half (existing tests, lint) is met. Evidence: Reader re-run verbatim: {'standalone_gate_rules': 3, 'documented_mandated_gate_invocations': 13} (emission {0, 12}). Rule text carries all three parts: references/worker-execution-protocol.md:208-211 ('issued as its own command, never chained: staging is a preceding, separate command ... and the gate's own exit status is the result you record. A compound command's timeout is not a gate result'); second protocol carrier :292-293; start-impl/SKILL.md:509-510. Tests: StandaloneMandatedGateRuleTests, tests/test_skill_behaviour.py:9564-9613, per-carrier. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-75` | partial | 5 of 6 DoD met. Unmet: Bullet 2 ('the same reading still returns files_instructing_an_agent_launch: 10') is NOT met: measured 11. The report records 11 already at its base deba107 before any work, so the eleventh launcher predates this card's edit, but the bullet as written is unmet. Evidence: Reader re-run verbatim: {'durable_read_only_agent_rules': 4, 'files_instructing_an_agent_launch': 11} (emission {0, 10}). Rule at references/worker-execution-protocol.md:99-103, '## Read-only agent class': 'This class is exactly the agent carrying no card: an evidence, research, or review agent writes no files in the target tree, and it commits nothing. It is scoped to that class alone and never reaches a card-carrying worker, whose `### Step 6: Commit` obligation in an isolated workspace is unchanged.' Sweep read_only_agent_brief_defects at tests/test_skill_behaviour.py:6538-6564; ReadOnlyAgentClassTests at :6693-6749; one-textual-home assertion green. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-76` | verified | Reader re-run verbatim: {'caller_precondition_clauses': 3, 'post_hoc_recovery_clauses': 6} (emission {0, 6}) — recovery count unchanged at exactly 6. Text at references/runtime-execution.md:269-275 names the caller ('the session about to commit — the orchestrator integrating a wave, or any other session committing into the same checkout while a protected verification is pending'), states the check as done 'Before committing', and states the refusal; the pre-existing recovery sentences at :264-267 are untouched. Tests: test_no_intervening_commit_barrier_is_a_caller_checked_precondition (tests/test_runtime_execution_contract.py:4576) and test_admission_forbids_a_commit_between_writer_barrier_and_admission (:4561). |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-66` | verified | #OP-07 reader → '30 True' (emission '29 False'). tests-review/references → ../references. tests-review/SKILL.md 13,124 B, 0 'Defaults to all' hits, no TARGET_EXEMPTIONS entry. Only references/tests-review-areas.md exists (no -NN-NN split). Ownership sentence at tests-review/SKILL.md:28-29 names /pragmatic-review. Report rooting at :132-134. severity-mapping.md:21 claims critical/medium/low; SKILL.md:176-178 emits all three as &#124; cells. context-budget review family: recorded measured_max_bytes 142103/redo-code-review == live max(invocation_bytes) (142103,'redo-code-review'); rationale tail names 'Chapter 5 close-out, integrator re-record'. Registered in README.md:25, AGENTS.md:27, CLAUDE.md:104, families.json, routing-briefs.json (44 lines changed in 2700978), test_lightweight_contract.py:509. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-67` | verified | #OP-08 reader re-run at HEAD → 14 (emission 1). references/tests-review-areas.md:81 '- **Definition.**', :87 '- **Detection method.**', :97 '- **Remedy.**'. Detection scope at :87-91 ('set of tests that went red', 're-run exactly that set', 'the red set and nothing else', 'a green test is never re-run to hunt for flakes'). Verdict at :93-96 ('reported **flaky**, never reported fixed'). Non-measurements at :104-108 ('CI history unreachable … never a precondition of the verdict') and :109-113 ('cannot re-run a single test by identity'). references/quality-feedback-loop.md:200 untouched by 2ba2bb6 — no second home for flakiness rules. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-68` | verified | #OP-09 reader non-empty for all three named files: quality-feedback-loop.md 10 matches, review-areas.md 5, worker-execution-protocol.md 7 (all empty at emission). Six outputs at references/tests-review-areas.md:119-126 (mean, median, deviants with a stated percentile, hangs/waits, slow-by-construction, the 80% and 90% wall-clock SETS 'reported as named test sets, not as a percentage of the test count'). Non-measurement + refusals at :127-133 ('never estimates, never extrapolates … never divides a module total by that module's test count: division-by-count is refused by name'). review-areas.md still declares 24 areas (grep -c '^### [0-9]' → 24). git show --stat 2ba2bb6 lists exactly 5 files; tools/review_route_plan.py and tools/concurrent_test_run.py are not among them. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-69` | verified | #OP-10 reader non-empty for all three: quality-feedback-loop.md ['reproducible','another machine','different host']; review-areas.md ['reproducible','another machine']; worker-execution-protocol.md ['Reproducibility','reproducible','another machine'] (all empty at emission). Three checks at references/tests-review-areas.md:142 (pinned, not floored), :148 (the lockfile is actually used), :152 (CI image and documented local toolchain agree), with the named not-applicable branch for a repo with no CI at :154-156. Named drift sources with location at :157-162 ('with the file and line that floors it'; a summary verdict 'is not a reading'). Out-of-scope at :163-166 naming network denial, timezone and locale probing. 24 areas intact; tools/review_route_plan.py not in 2ba2bb6. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-70` | verified | #OP-11 reader re-run at HEAD → 44 (emission 1). references/tests-review-areas.md:173-174 per-test assignment plus separate-runnability check; :175-177 the undeclared SET ('every test that no declared lane claims, listed', explicitly non-empty for a one-lane repository); :177-180 documentation reported separately and where, 'never one collapsed verdict'; :181-184 the refusal ('no lane taxonomy and no runtime threshold of its own', never imposes fast/wave/full, never proposes a seconds boundary); :188-190 the chapter-one boundary. grep -n tier on the areas file returns exactly ONE hit, line 185, the reserving sentence; lane_vocabulary_defects returns [] (test_tier_is_never_a_lane_synonym green). git show --stat 2ba2bb6 lists 5 files, no skill among them; test_this_card_leaves_the_delivery_skills_alone confirms neither impl-guide nor start-impl cites tests-review-areas.md. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-71` | verified | #OP-12 reader → {'extended-code-review/SKILL.md': {'areas_cited': True, 'skill_named': True}, 'latest-changes-review/SKILL.md': {'areas_cited': True, 'skill_named': True}} (all four False at emission). extended-code-review/SKILL.md:59 and latest-changes-review/SKILL.md:101 both open '**Tests pillar (optional, off by default):**', both say 'only then read references/tests-review-areas.md (relative to this skill)', 'fold what survives into ordinary CR-nn rows', 'This review still writes exactly one report and never a separate tests report', and 'hand the whole question to /tests-review, which owns this lens and its report'. Delta scope: 'Scope it to the added and edited tests alone, in proportion to the size of the diff; never to the whole suite'; attach row latest-changes-review/SKILL.md:89 '&#124; Tests &#124; 4 (Tests), 17 (Quality Feedback Loop) &#124;' intact. Conditionality proven with the LIVE classifier, not by inspection: invocation_files() → areas file absent for extended-code-review and latest-changes-review, present for tests-review. Sizes 11,607 B and 12,689 B. git show --stat 38a9009 lists exactly 3 files; references/review-areas.md and tools/review_route_plan.py are untouched. |

## Verification chain

- Report under test: `docs/impl-guides/merged-review-v5-impl-report-20260903-1300.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md`
- Attempted set: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-8`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-9`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-10`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-11`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-12`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-13`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-80`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-81`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-82`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-83`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-85`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-14`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-15`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-16`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-17`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-18`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-84`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-19`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-20`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-21`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-22`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-23`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-24`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-25`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-26`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-27`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-28`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-29`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-30`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-31`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-32`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-33`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-34`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-35`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-36`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-37`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-38`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-39`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-40`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-41`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-42`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-43`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-44`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-45`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-46`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-47`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-48`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-49`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-50`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-51`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-52`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-53`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-54`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-55`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-56`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-57`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-58`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-59`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-60`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-61`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-62`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-63`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-64`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-65`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-72`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-73`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-74`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-75`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-76`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-66`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-67`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-68`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-69`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-70`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-71`
- Re-measured set: the attempted set in full; this is the first pass on this guide, so there is no previously `verified` card to add and no card abstains as `not checked`
- Cumulative verified set: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-8`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-10`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-11`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-13`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-80`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-82`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-83`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-85`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-14`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-15`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-16`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-17`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-18`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-84`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-20`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-21`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-24`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-25`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-27`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-28`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-31`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-32`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-33`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-34`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-35`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-36`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-37`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-38`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-39`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-40`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-43`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-44`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-46`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-47`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-48`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-49`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-51`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-52`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-53`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-54`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-55`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-56`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-57`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-58`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-59`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-60`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-62`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-63`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-64`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-65`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-73`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-76`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-66`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-67`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-68`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-69`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-70`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-71`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

Zero rows, and this report asserts no `run-probes` payload evidence of its own anywhere. This verifier allocated no managed probe and produced no canonical `probe-payload:v1:` payload, so there is no row it could fill without claiming a receipt it did not produce. The mutation walks that were run — and the route each one actually used — are recorded in `## Falsifiability samples` below, which is the table that owns them.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-8` | 8 | 3 — S = ceil(sqrt(8)). Route: managed probe worktree (references/scratch_workspace.py run-probes, owner verifier:ch2a-merged-review-v5, spec ch2a-probe-specs/impl-8.json, ref 16aa807d…) | CH2A-8A: `is `mechanical evidence\ngathering`.` -> `is `bulk log scraping`.`; CH2A-8B: dropped ``## Task-class routing policy`` from the citation line; CH2A-8C: appended ``Route both at `economy`.`` to the section — all in references/review-lifecycle.md, never in a test | CH2A-8A and CH2A-8B: test_the_remeasure_section_cites_two_resolvable_task_classes; CH2A-8C: test_the_lifecycle_file_does_not_answer_the_route_itself. All three verdict=match. | byte-identical. restore_verified true on all three; git status --porcelain clean after removing the throwaway spec dir |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-9` | 8 | 3 — S = ceil(sqrt(8)). Route: managed probe worktree (scratch_workspace.py run-probes, owner verifier:ch2a-merged-review-v5, spec ch2a-probe-specs/impl-9.json) | CH2A-9A: deleted the cheapness+deferral sentence; CH2A-9B: 'That is a disposition of the reading,\nnot a third verdict route, and unlike' -> 'That is written down, and unlike'; CH2A-9C: 'a caller rule bound to that pass, never a stored result.' -> 'record the shared result in a cache the next pass reads.' — product Markdown only | CH2A-9A: test_the_section_states_a_cheapness_condition_and_the_deferral; CH2A-9B: test_the_deferral_is_a_reading_disposition_and_not_a_third_route; CH2A-9C: test_the_shared_state_clause_binds_one_pass_and_persists_nothing. All verdict=match. | byte-identical. restore_verified true on all three |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-10` | 10 | 4 — S = ceil(sqrt(10)). Route: managed probe worktree (scratch_workspace.py run-probes, owner verifier:ch2a-merged-review-v5, spec ch2a-probe-specs/impl-10.json) | CH2A-10A: 'reported unread by default' -> 'run in full'; CH2A-10B: Step 2 heading citation -> invented '## Expensive observable warrant'; CH2A-10C: removed the 'unlike an observable that cannot be read it is no defect' clause; CH2A-10D: deleted the cross-reference ' Consuming one is bounded by `Re-measuring an aged ref`.' | CH2A-10A: test_expensive_observables_are_reported_unread_by_default; CH2A-10B: test_the_authorisation_resolves_against_the_runtime_reference; CH2A-10C: test_reported_unread_and_unreadable_stay_distinguishable; CH2A-10D: test_the_revert_probe_bullet_points_back_and_the_pointer_resolves. All verdict=match. | byte-identical. CH2A-10D proves the added cross-reference is guarded by a live assertion rather than decorative |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-11` | 9 | 3 — S = ceil(sqrt(9)). Route: managed probe worktree (scratch_workspace.py run-probes, owner verifier:ch2a-merged-review-v5, spec ch2a-probe-specs/impl-11.json, command tests.test_runtime_execution_contract.RuntimeExecutionContractTests) | CH2A-11A: '- **A rung resolves per launched agent, from that agent's task class, whether or not a card names\n it.**' -> '- **A rung resolves from the card that names it.**'; CH2A-11B: 'is `mechanical evidence gathering`' -> 'is `semantic review`'; CH2A-11C: 'inherits is **recorded as a resolution** in the' -> 'inherits is **the default** in the' | CH2A-11A: test_step_two_resolves_a_rung_for_an_agent_that_carries_no_card (and nothing else — task_class_policy_defects stayed [], the card's own unit scenario); CH2A-11B: test_a_cardless_read_only_agent_routes_through_the_mechanical_row; CH2A-11C: test_an_inherited_rung_is_recorded_as_a_resolution. All verdict=match. | byte-identical. A excludes IMPL-80's three Step-1 tests from the shared commit 8105968 |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-12` | 20 | 5 — S = ceil(sqrt(20)). Route: managed probe worktree (scratch_workspace.py run-probes, owners verifier:ch2a-merged-review-v5 and verifier:ch2a-merged-review-v5-r2, specs ch2a-probe-specs/impl-12.json and impl-12-amended.json) | CH2A-12A: '&#124; launch rung &#124;' -> '&#124; launch tier &#124;'; CH2A-12B: '8. **Launch rung**' -> '**Launch rung**'; CH2A-12C: replaced the two bounded-read idioms with 'read the whole record and summarise it.'; CH2A-12D: deleted 'and name the record the\ninheritance was resolved from'; CH2A-12E: template cell '{agent, recorded model, recorded effort, mutating or read-only}' -> '{agent and rung}' | CH2A-12A and CH2A-12E: test_lens_table_pins_a_launch_rung_row; CH2A-12C and CH2A-12D: test_launch_rung_section_states_bounded_reads_and_inheritance; CH2A-12B: MEASURED {test_lens_heading_count_matches_the_numbered_lenses, test_source_reading_exposes_eighth_lens_and_heading} — an overshoot against a one-test prediction, so the spec was amended to the observed set and RE-RUN, verdict match. Nothing left every test green. | byte-identical. restore_verified true on every probe including both CH2A-12B passes; A = 18 assertions in the three tests commit 7647e8b added plus the 2 existing assertions it changed |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-13` | 7 | 3 — S = ceil(sqrt(7)). Route: managed probe worktree (scratch_workspace.py run-probes, owner verifier:ch2a-merged-review-v5-r2, spec ch2a-probe-specs/impl-13.json, command tests.test_runtime_execution_contract.RuntimeExecutionContractTests) | CH2A-13A: 'resolves downward: to the lowest tier that its own Definition of Done' -> 'resolves to the tier that its own Definition of Done'; CH2A-13B: 'rule is scoped to implementation cards alone;' -> 'rule applies to every card;'; CH2A-13C: 'the escalation ladder below is its recovery:' -> '…is unrelated:' | CH2A-13A: test_an_implementation_card_resolves_downward_with_the_ladder_as_recovery AND test_step_two_keeps_five_upward_clauses_against_a_live_downward_one; CH2A-13B and CH2A-13C: test_an_implementation_card_resolves_downward_with_the_ladder_as_recovery. All verdict=match. | byte-identical. CH2A-13B is the card's own unit scenario measured: unscoping reddens the assertion while the source reading's downward count stays non-zero, so the count alone would have passed |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-80` | 12 | 4 — S = ceil(sqrt(12)). Route: managed probe — python3 references/scratch_workspace.py run-probes --repo . --ref 16aa807d5b5ece70ec951d9e2f4432cb3509c095 --owner verifier:ch2b (22 groups, restorations_verified 22, errors []) | 4 byte-exact mutations of the SHIPPED references/runtime-execution.md: M1 '- Codex today exposes `multi_agent_v1__spawn_agent`'→'provides'; M2 'exposes no launch call at all is not ambiguous'→'has no launch call whatsoever is unambiguous'; M3 '**value this file hands the runtime**'→unbolded; M4 'Verify every\n one of them against the live session, not these sentences'→'Check each\n one against the live session, not this sentence'. No test file was touched. | M1 ['test_step_one_names_a_launch_call_for_every_mapped_runtime']; M2 ['test_the_detection_escape_hatch_fires_on_a_concluded_absence']; M3 ['test_step_one_separates_a_launch_call_name_from_a_model_name']; M4 ['test_step_one_separates_a_launch_call_name_from_a_model_name'] — all four exact matches, measured not predicted | byte-identical. M1 reddens only the new per-runtime-coverage assertion while test_step_one_detects_a_tier_lever_per_launch_call stays green — the card's own first test scenario, confirmed by measurement. Restoration proved with `git status --porcelain` empty at 16aa807. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-81` | 42 | 7 — S = ceil(sqrt(42)). Route: managed probe — references/scratch_workspace.py run-probes, owner verifier:ch2b, base 16aa807 (22 groups, restorations_verified 22, errors []) | 7 byte-exact mutations of SHIPPED artifacts, no test touched: doctor.sh — M1 `jq -e '.brain_memory != null' "$CONFIG"`→`.skills_root`, M2 `if [ -f "$CONFIG" ] && jq -e . "$CONFIG"`→`if [ ! -f …` (reintroduces the exact literal the finding names), M3 namespaceless fail text→absent-file text; claude-session-start.sh and codex-session-start.sh — M4/M5 drop `>&2` from the diagnostic printf, M6/M7 gut the legacy-config fallback branch to `VAULT=""`. | M1 ['test_an_unconfigured_mcp_skips_each_layer_explicitly','test_doctor_falls_back_to_legacy_when_the_shared_config_has_no_namespace','test_doctor_names_the_shared_config_state_it_actually_found']; M2 ['test_an_unconfigured_mcp_skips_each_layer_explicitly','test_doctor_names_the_shared_config_state_it_actually_found','test_the_fallback_guard_no_longer_keys_on_file_existence']; M3 ['test_doctor_names_the_shared_config_state_it_actually_found']; M4 and M5 ['test_hooks_report_an_unresolvable_vault_on_stderr_and_keep_stdout_empty']; M6 and M7 ['test_hooks_fall_back_to_the_legacy_config_when_the_namespace_is_absent'] | byte-identical. All 7 guards fired; nothing left every test green. The three 'mismatch' verdicts are the runner flagging my prediction as incomplete (measured set is a strict superset), not a guard that failed. M2 is the strongest reading: reintroducing the exact `if [ ! -f "$CONFIG" ]` literal reddens the observable-shaped assertion, so the observable and the behaviour are guarded together. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-82` | 3 | 2 — S = ceil(sqrt(3)). Route: managed probe — references/scratch_workspace.py run-probes, owner verifier:ch2b, base 16aa807 (22 groups, restorations_verified 22, errors []) | 2 byte-exact mutations of the SHIPPED start-impl/SKILL.md, no test touched: M1 reduce the summary invocation to one argument (' /impl-verify docs/impl-guides/{guide-name}.md docs/impl-guides/{scope-stem}-impl-report-YYYYMMDD-HHMM.md' → ' /impl-verify docs/impl-guides/{guide-name}.md'); M2 delete the substitution obligation ("substituted with this run's exact values" → 'recorded somewhere in the report'). | M1 ['test_interface_and_admission_mutations_fail_the_contract','test_shipped_repair_contract_is_complete_and_bootstrapped','test_summary_invocation_must_live_inside_the_summary_block']; M2 ['test_interface_and_admission_mutations_fail_the_contract','test_shipped_repair_contract_is_complete_and_bootstrapped'] | byte-identical. Neither mutation left every test green. The superset is itself the DoD-4 evidence: the mutation table goes red because its own assertIn(old, text, 'mutation subject disappeared') fires when the shipped subject is gone, so a rewritten summary cannot silently leave the table green. A=3 counts only literal new self.assert calls; the card's coverage is mostly carried by new ROWS in an existing data-driven mutation table, so 3 is the conservative reading. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-83` | 9 | 3 — S = ceil(sqrt(9)). Route: managed probe — references/scratch_workspace.py run-probes, owner verifier:ch2b, base 16aa807 (22 groups, restorations_verified 22, errors []) | 3 byte-exact mutations of the SHIPPED impl-guide/SKILL.md, one per CARD_FORMAT_PROVENANCE_CLAUSES entry, no test touched: M1 replace the `#### Context` clause; M2 replace the `Definition of Done` binding clause; M3 replace 'is a standing obligation and owes no reading.' | M1 ['test_card_format_span_binds_both_context_and_definition_of_done','test_card_template_carries_the_source_reading_and_emission_value']; M2 ['test_card_format_span_binds_both_context_and_definition_of_done']; M3 ['test_card_format_span_binds_both_context_and_definition_of_done'] | byte-identical. Nothing left every test green. M2 is load-bearing: it is the half this card adds and it reddens ONLY the new assertion, proving the new assertion — not the pre-existing #### Context guard — is what covers the Definition of Done binding. M3 proves the standing-obligation half is guarded too, so the rule cannot silently become one-sided. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-85` | 26 | 6 — S = ceil(sqrt(26)). Route: managed probe — references/scratch_workspace.py run-probes, owner verifier:ch2b, base 16aa807 (22 groups planned/started, 0 skipped, restorations_verified 22, errors []) | 6 byte-exact mutations of SHIPPED artifacts, no test touched: references/review-lifecycle.md — M1 soft-wrap the binding phrase (identical rendered text), M2 drop '`**Gate reader:** <module paths>`', M3 replace 'restoration'; tools/lifecycle_gate_dispatch.py — M4 point GateId.RUNTIME_READER at 'tests.test_absent_reader_module'; references/finding_guard.py — M5 drop GateId.FINDING_READER from the StagedRole.SOURCE row of _ROLE_GATES; toolkit-help/SKILL.md — M6 plant a second home for the binding phrase. | M1 ['test_the_binding_clause_is_present_on_one_physical_line','test_the_rule_has_exactly_one_home']; M2 ['test_the_rule_names_the_route_out_and_the_plan_time_field']; M3 ['test_the_rule_names_the_route_out_and_the_plan_time_field']; M4 ['test_the_reader_set_is_derived_from_the_dispatcher_table']; M5 ['test_an_undeclared_reader_in_scope_is_one_defect_naming_every_role','test_the_finding_reader_blocks_every_substantive_role']; M6 ['test_the_rule_has_exactly_one_home'] | byte-identical. Nothing left every test green. M4 and M5 are the decisive readings: mutating the DISPATCHER's table reddens the reader-set assertion and mutating the GUARD's _ROLE_GATES reddens the blocked-role assertion, so the reader set and role mapping really are derived live from GATE_COMMANDS/_ROLE_GATES rather than listed in the test. M1 confirms the 'one physical source line' clause is load-bearing: a pure Markdown soft wrap with zero semantic change takes the source finding's own reader back to 0. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-14` | 19 | 5 — S = ceil(sqrt(19)). Route: isolated-worktree (managed probe refused: validation-error:ScratchWorkspaceSafetyError:probe spec must exist as a regular source file: tests/fixtures/runtime-execution/nonexistent-spec.json — run-probes requires a spec committed in the target repo, which a read-only verifier cannot add) | 5 byte-exact product mutations in references/runtime-execution.md: M14-1 'Step 1 detects the orchestrating runtime and nothing else.'->'Step 1 detects the runtime it needs.'; M14-2 'never the execution runtime a card is dispatched to'->'never anything further'; M14-3 dropped 'a previous guide execution wave, ' from the lifetime list; M14-4 'It never runs in a managed mutation probe checkout'->'It may also run in...'; M14-5 'Start profile admits exactly default and promoted'->'Start profile admits default and promoted' | M14-1,M14-2 -> test_the_adapter_names_an_execution_runtime_beside_the_one_it_detects; M14-3,M14-5 -> test_the_executor_choice_lasts_one_invocation_and_never_start_profile; M14-4 -> test_a_delegated_executor_keeps_step_three_and_stays_out_of_a_probe. Each run FAILED (failures=1) out of 185. | byte-identical. All five turned red; no mutation was inert. git status --porcelain empty after every restore; HEAD still 16aa807. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-15` | 8 | 3 — S = ceil(sqrt(8)). Route: isolated-worktree (managed probe refused: validation-error:ScratchWorkspaceSafetyError:probe spec must exist as a regular source file) | M15-1 'the model and effort **that record actually carries**'->'**the plan requested**'; M15-2 'cited by that map's row for the runtime'->'cited by the map'; M15-3 deleted the sentence 'Demoting the unadmitted card into the delegated executor is forbidden. ' | M15-1,M15-2 -> test_a_delegated_card_report_cites_the_records_that_prove_its_rung (FAILED failures=1 each); M15-3 -> test_a_wave_mixing_an_unadmitted_tier_with_delegation_splits_or_refuses AND test_the_executor_axis_scopes_delegation_by_operator_choice (FAILED failures=2) | byte-identical. All three turned red. IMPL-15's own test name test_a_wave_mixing_high_with_delegated_cards_splits_or_refuses no longer exists — IMPL-84's commit 1909764 replaced it with the scope-aware equivalent, which is what IMPL-84's DoD required; the rule remains individually falsifiable. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-16` | 14 | 4 — S = ceil(sqrt(14)). Route: isolated-worktree (managed probe refused: validation-error:ScratchWorkspaceSafetyError:probe spec must exist as a regular source file) | 3 product mutations covering 4 distinct assertions: M16-1 replaced the '## NOT included' bypass bullet in references/baseline-allowlist.md; M16-2 planted 'Bash(codex exec --json --dangerously-bypass-approvals-and-sandbox*)' into .claude/settings.json's allow list; M16-3 reduced the grant to 'Bash(codex exec*)' (working-directory flag removed), which trips three assertions at once. | M16-1 -> test_active_and_documented_allowlists_reject_the_delegated_bypass_flag (FAILED failures=1); M16-2 -> same test + test_the_delegated_launch_grant_is_pinned_and_lives_only_in_settings (FAILED failures=2); M16-3 -> test_the_delegated_launch_grant_is_pinned_and_lives_only_in_settings + test_no_allowlist_entry_matches_the_documented_destructive_set + test_destructive_allowlist_entries_are_derived_not_a_six_item_denylist (FAILED failures=3) | byte-identical. S=4 assertions were covered by 3 executed mutations; M16-1 and M16-2 independently prove the DoD's 'either half alone reddens it'. M16-3 confirms the guide's own edge case that a two-token grant becomes a destructive-set superset. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-17` | 8 | 3 — S = ceil(sqrt(8)). Route: isolated-worktree (managed probe refused: validation-error:ScratchWorkspaceSafetyError:probe spec must exist as a regular source file) | M17-1 heading '### Delegation cost baseline (recorded 2026-09-02)'->'### Delegation cost notes' (removes the block from the reader's view); M17-2 '&#124; wall clock &#124; `unavailable` &#124; `unavailable` &#124;'->'&#124; wall clock &#124; `unavailable` &#124; ~40 min &#124;'; M17-3 'This block records no comparison and no verdict:'->'The delegated side is cheaper. This block records no verdict:' | M17-1 -> test_the_delegation_baseline_is_recorded_and_well_formed, test_a_baseline_with_two_base_commits_is_rejected_by_name, test_a_baseline_carrying_a_comparative_claim_names_the_sentence (FAILED failures=3, all three added by this card, no unrelated test among the 185); M17-2 -> test_the_delegation_baseline_is_recorded_and_well_formed (failures=1); M17-3 -> same (failures=1) | byte-identical. All three turned red. DoD bullet 4 says deletion should redden 'exactly the new test and nothing else' — three tests went red, but all three are this card's own new tests and none is unrelated, so the bullet holds on the reading that matters. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-18` | 18 | 5 — S = ceil(sqrt(18)). Route: isolated-worktree (managed probe refused: validation-error:ScratchWorkspaceSafetyError:probe spec must exist as a regular source file) | M18-1 protocol '**Surgical Changes — the worker.**'->'**Careful Changes — the worker.**'; M18-2 start-impl '**Goal-Driven Execution — the orchestrator.**'->'**Outcome-Driven Execution — the orchestrator.**'; M18-3 protocol 'You never escalate: `### When you're stuck` forbids it'->'If something is unclear, stop. Ask'; M18-4 start-impl 'put them to the operator at an operator gate'->'note them in the launch record'; M18-5 protocol tradeoff line->'These four rules apply to every card.' | M18-1 -> test_each_rule_reaches_exactly_its_declared_file_count + test_every_rule_names_its_addressee; M18-2 -> test_every_rule_names_its_addressee; M18-3 -> test_worker_think_before_coding_records_instead_of_escalating; M18-4 -> test_orchestrator_half_carries_the_operator_gate; M18-5 -> test_the_tradeoff_line_survives_in_both_files. Every run also turned red four byte-accounting tests (test_a_receipt_does_not_pin_its_family_ceiling, test_delivery_remeasurement_delta_matches_structured_component_arithmetic, test_the_green_control_receipt_is_live_and_carries_its_own_arithmetic, test_the_recorded_family_maximum_matches_a_live_remeasure) as expected collateral: both files sit on a mandatory invocation path, so any byte change moves the recorded family maxima. | byte-identical. All five turned red their intended assertion. Observation, not a card defect: M18-2 did NOT redden test_each_rule_reaches_exactly_its_declared_file_count, because start-impl/SKILL.md:156 repeats 'Goal-Driven Execution' inside the section heading, so the per-file count stays at 2 when only the bold addressee form is renamed. test_every_rule_names_its_addressee covers that hole. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-84` | 12 | 4 — S = ceil(sqrt(12)). Route: isolated-worktree (managed probe refused: validation-error:ScratchWorkspaceSafetyError:probe spec must exist as a regular source file) | M84-1 'exactly one of two scopes and no third'->'one of several scopes'; M84-2 the default sentence->'Either may be selected.'; M84-3 'Delegation selects the executing process, never the rung'->'A delegated card resolves at the delegated executor's own lower rung'; M84-4 Step 2 opt-in 'goal mode never does'->'goal mode supplies none' | M84-1 -> test_the_executor_axis_scopes_delegation_by_operator_choice + test_the_narrow_scope_is_the_default_and_the_ceiling_cannot_return; M84-2 -> same pair; M84-3 -> test_delegation_selects_the_process_and_never_the_rung + test_the_executor_axis_scopes_delegation_by_operator_choice; M84-4 -> test_step_two_pins_the_unrelated_per_turn_opt_in_bullet + test_the_executor_axis_scopes_delegation_by_operator_choice (FAILED failures=2). Each run FAILED out of 185. | byte-identical. All four turned red. M84-4 is the assertion the card exists to add: rewording an unrelated Step-2 sentence to lower the finding's ceiling count is now red rather than silently passing, which the card's edge case named as the pre-existing hole. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-19` | 3 | 2 — S = ceil(sqrt(3)). Route: isolated-worktree via tools/probe_runner.py --root . (managed probe not attempted: run-probes --spec must be a target-repository-relative file, which would dirty the tree this agent must restore byte-identically; the round's own report records workers hitting that same boundary, and probe_runner is the runner the sibling cards' DoD names) | IMPL19-A: README.md 'is the release gate until a `tests.yml` run reports `jobs.total_count > 0`.' -> 'is one of several checks.'; IMPL19-B: AGENTS.md 'never whole-account `gh run list`' -> 'and any other command' | both probes turned red exactly test_every_gate_document_states_the_release_gate (verdict match, baseline Ran 27 green) | byte-identical. Only 1 of the card's 3 new assertions reads the real tree; the other two build their own TemporaryDirectory fixtures, so no product mutation can reach them. Both samples therefore hit that one assertion via two different documents and two different markers. git status --porcelain empty after the run; restorations_verified 2. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-20` | 93 | 10 — S = ceil(sqrt(93)). Route: isolated-worktree via tools/probe_runner.py --root . | 10 product mutations in references/scratch_workspace.py, each probe's command scoped to its single guarding test: M1 return "managed-root-symlink"->None; M2 free-bytes isinstance guard->if False; M3 lease.repository check dropped; M4 argparse scalar bounds narrowed; M5 skip-worktree byte read->False; M6 overlay snapshot os.symlink->write_bytes(b""); M7 `if executable in _SHELLS:`->if False; M8 `return path.absolute() != root.absolute()`->return True; M9 `_run_git_input` `if completed.returncode:`->if False; M10 checkout-config ambiguity guard->if False | 10 of 10 match: each mutation turned red exactly its named test (test_managed_root_issue_names_each_hostile_prefix, test_free_bytes_refuses_every_reader_that_cannot_prove_a_count, test_registry_lock_holders_names_leases_or_refuses_to_claim, test_argparse_scalars_name_the_value_they_refuse, test_missing_overlay_index_state_separates_sparse_from_absent, test_overlay_snapshot_materialization_reproduces_or_refuses, test_child_argv_validation_names_each_refused_shape, test_lexical_containment_excludes_the_root_and_every_escape, test_git_input_helper_reports_the_failing_command, test_checkout_config_values_refuses_an_ambiguous_reading) | byte-identical. M1-M6 independently re-measure the report's own recorded payloads; M7-M10 are mine. restorations_verified 10; git status --porcelain empty afterwards. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-21` | 26 | 6 — S = ceil(sqrt(26)). Route: isolated-worktree via tools/probe_runner.py --root . | P1 blank the untracked ls-files read; P2 `if absent:`->if False; P3 `if repeated:`->if False; P4 CLI `overlay_from_diff=args.overlay_from_diff`->None; P5 `if unsafe:`->if False; P6 spec-exclusion generator -> *derived_paths | P1 test_overlay_from_diff_matches_the_equivalent_explicit_overlay_run (match); P2 test_overlay_from_diff_names_a_deleted_path_instead_of_dropping_it PLUS test_cli_accepts_overlay_from_diff_and_reaches_the_derivation (incomplete-prediction); P3 test_overlay_from_diff_refuses_a_path_the_caller_also_declared (match); P4 test_cli_accepts_overlay_from_diff_and_reaches_the_derivation (match); P5 NOTHING; P6 NOTHING | byte-identical. 4 of 6 mutations turned red. P5 and P6 reddening nothing is a finding about the tests, not the card — recorded in candidate_iv. restorations_verified 6; git status --porcelain empty afterwards. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-22` | 30 | 6 — S = ceil(sqrt(30)). Route: isolated-worktree via tools/probe_runner.py --root . | A (DoD-named, serial reuse forced afresh) prepare()'s `if self._path is None:`->if True; B (DoD-named, teardown removal skipped) close()'s _remove_registered_path call -> pass; C (DoD-named, recovery widened) `or _lease_state(lease) != "stale"`->or False; D `_materialize_overlay(..., reset=True)`->reset=False; E `lease is None`->False in the recovery preservation guard; F `_restore_owner_directory_access(path)`->pass | A test_serial_probes_reuse_one_workspace (match); B test_all_catchable_exit_paths_remove_owned_workspace PLUS test_serial_probes_reuse_one_workspace (incomplete-prediction); C test_next_run_reaps_only_stale_marked_workspaces (match); D test_serial_probes_reuse_one_workspace (match); E NOTHING; F NOTHING in this three-test scope | byte-identical. All three DoD-named mutations turned red their named test. restorations_verified 6; git status --porcelain empty afterwards. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-23` | 14 | 4 — S = ceil(sqrt(14)). Route: isolated-worktree via tools/probe_runner.py --root . | A (the DoD's own mutation) `_run_git(path, [*_TRUSTED_MUTATION_CONFIG, "clean", "-ffdx"])` in _remove_registered_path -> pass; B `_restore_owner_directory_access(path)` -> pass; C string "unregistered-path" -> "unregistered_path"; D `_empty_parent_if_safe(root)` at the tail of _remove_registered_path -> pass | A NOTHING (mismatch — DoD bullet 5 falsified); B test_real_git_teardown_removes_a_checkout_holding_host_metadata (match); C test_real_git_teardown_... PLUS test_root_metadata_and_unregistered_sibling_remain_foreign (incomplete-prediction); D NOTHING | byte-identical. Probe A is the load-bearing measurement: on this host real `git worktree remove --force` removes a checkout holding an untracked .DS_Store without the pre-clean, so the mutation the DoD names is not observable. The other half of the same teardown IS observable (probe B). restore_verified true for all four; git status --porcelain empty afterwards. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-24` | 20 | 5 — S = ceil(sqrt(20)). Route: isolated-worktree via tools/probe_runner.py --root . | A delete the whole '**Tree/HEAD collision.**' paragraph; B delete the whole '**Machine contention.**' paragraph; C rename '## Cross-invocation concurrency' -> '## Workspace pairing'; D delete the '&#124; outcome review beside anything &#124;' table row; E append '## Isolated workspace''s commit-rule fragment into the section tail | A test_cross_invocation_tree_collision_is_remedied_by_isolation + ..._carries_the_checkout_half_of_the_rule and NOTHING machine-side; B test_cross_invocation_machine_contention_is_not_cured_by_isolation + ..._carries_the_gate_half_and_its_evidence and NOTHING tree-side; C all 9 tests in scope; D test_cross_invocation_table_classifies_each_pair_under_both_dimensions (match); E test_cross_invocation_section_does_not_restate_per_agent_isolation (match) | byte-identical. A and B measure the card's own edge case exactly: the two dimensions are pinned by disjoint test sets, so deleting one paragraph reddens only its own side. restore_verified true for all five; git status --porcelain empty afterwards. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-25` | 11 | 4 — S = ceil(sqrt(11)). Route: isolated-worktree (managed probe refused: ScratchWorkspaceSafetyError:unsafe overlay path — run-probes --spec accepts only a target-repository-relative path, so the spec would have to be written into the tree under verification; allocation_attempted:false) | 4 byte-exact edits to references/runtime-execution.md: (1) 'two measuring runs never share one checkout' -> 'measuring runs are their own business'; (2) 'two full gate blocks never run at once regardless of checkout' -> 'gate blocks are scheduled by whoever gets there first'; (3) '**Isolation does not cure this**' -> '**Isolation is one option here**'; (4) 'two verifications' row machine-contention cell 'unsafe while both gate blocks run — serialize them' -> 'fine while both gate blocks run' | (1) test_cross_invocation_tree_collision_carries_the_checkout_half_of_the_rule [1/185]; (2) test_cross_invocation_machine_contention_carries_the_gate_half_and_its_evidence [1/185]; (3) test_cross_invocation_machine_contention_is_not_cured_by_isolation [1/185]; (4) test_cross_invocation_table_classifies_each_pair_under_both_dimensions subtest pair='two verifications' + parent [2/185] | byte-identical. 4 of 4 turned red, no green control. Mutations 1 and 2 are the direct measurement of DoD bullet 4: disjoint single-test failures naming different causes. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-26` | 23 | 5 — S = ceil(sqrt(23)). Route: isolated-worktree (managed probe refused: ScratchWorkspaceSafetyError:unsafe overlay path — --spec must be target-repository-relative) | (1) review-cycle/SKILL.md heading '## Scheduling the next invocations' -> '## Deciding what runs next'; (2) reason word `not legal yet` -> `unavailable`; (3) 'It orders only: it never widens scope, and a candidate the contract' -> 'It orders only, and a candidate the contract'; (4) references/review-cycle-scheduling.md '- `plan_verification_invocation` ' -> '- `plan_the_verification` '; (5) SKILL.md 'When this step runs, read' -> 'Always read' | (1) 9 of 40 incl. test_the_source_reader_now_finds_a_scheduling_heading, test_legality_is_derived_by_calling_the_phase_contract, test_the_procedure_is_cited_only_when_the_step_runs; (2) test_the_step_carries_three_reasons_it_never_collapses [1/40]; (3) test_dropping_either_boundary_or_claiming_authority_reddens + test_the_section_claims_no_scope_or_refusal_authority [2/40]; (4) test_legality_is_derived_by_calling_the_phase_contract subtest entry_point='plan_verification_invocation' [1/40]; (5) test_the_procedure_is_cited_only_when_the_step_runs [1/40] | byte-identical. 5 of 5 turned red, no green control. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-27` | 12 | 4 — S = ceil(sqrt(12)). Route: isolated-worktree (managed probe refused: ScratchWorkspaceSafetyError:unsafe overlay path — --spec must be target-repository-relative) | (1) delete references/runtime-execution.md lines 588-594 (whole recovery block quote); (2) delete lines 600-607 (setup/commit block quote); (3) line 591 only: 'and **proceed** — a clean ancestor is' -> 'and **halt** — a clean ancestor is'; (4) 'remote tracking ref such as `origin/main`' -> 'upstream reference' | (1) test_isolated_workspace_carries_the_agent_facing_recovery_block + test_the_findings_own_reader_now_returns_true [2/185]; (2) test_isolated_workspace_carries_the_agent_facing_recovery_block + test_cross_invocation_section_does_not_restate_per_agent_isolation [2/185]; (3) NOTHING — green control, Ran 185 tests OK exit 0; (4) test_isolated_workspace_carries_the_agent_facing_recovery_block [1/185] | byte-identical. 3 of 4 turned red. Mutation 3 is a green control and is reported as a finding about the test, not a card failure — see candidate_iv. Mutations 1 and 2 independently prove DoD bullet 6 (each block pinned separately). |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-28` | 12 | 4 — S = ceil(sqrt(12)). Route: isolated-worktree (managed probe refused: ScratchWorkspaceSafetyError:unsafe overlay path — --spec must be target-repository-relative) | 4 byte-exact edits to references/review-lifecycle.md: (1) delete lines 313-319 (the whole new bullet); (2) line 313 'a row's author **executes** the' -> 'a row's author reads the'; (3) 'the demonstration is the revert-style probe above:' -> 'the demonstration is the check above:'; (4) 'and it adds no cell.' -> 'and the row keeps its shape.' | (1) 5 of 83: test_a_manual_reading_names_who_observed_the_other_value, test_a_reading_no_tree_can_move_is_named_inadmissible, test_the_author_executes_the_reading_before_committing_the_row, test_the_control_adds_no_cell_to_the_four_cell_table, test_the_existence_observable_demonstrates_with_the_revert_probe; (2) test_the_author_executes_the_reading_before_committing_the_row [1/83]; (3) test_the_existence_observable_demonstrates_with_the_revert_probe [1/83]; (4) test_the_control_adds_no_cell_to_the_four_cell_table [1/83] | byte-identical. 4 of 4 turned red, no green control. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-29` | 24 | 5 — S = ceil(sqrt(24)). Route: isolated-worktree (managed probe refused: ScratchWorkspaceSafetyError:unsafe overlay path — --spec must be target-repository-relative) | (1) tests/node_runtime.py: remove CURRENT_RELEASE_REQUIRED_NODE_MAJOR from the SUPPORTED_NODE_MAJORS frozenset display, leaving the constant defined; (2) same file line 111: 'raise AssertionError(' -> 'raise unittest.SkipTest(' on the unsupported-major branch; (3) run-node-coverage.js:20 'const COVERAGE_MEASUREMENT_MAJOR = 22;' -> '= 25;'; (4) same file 'NODE_COVERAGE_RUNTIME_UNSUPPORTED' -> 'NODE_COVERAGE_RUNTIME_REFUSED'; (5) tests/node_runtime.py 'ACTIVE_LTS_REQUIRED_NODE_MAJOR = 24' -> '= 25' | (1) NOTHING — green control, Ran 21 tests OK exit 0; (2) NOTHING — green control, Ran 21 tests OK (skipped=3) exit 0; (3) test_the_measurement_major_is_a_member_of_the_supported_set [1/21]; (4) test_the_coverage_path_names_exactly_one_measurement_major [1/21]; (5) test_an_end_of_life_major_above_the_floor_is_not_admitted + test_fails_on_a_present_but_unsupported_major_naming_it [2/21] | byte-identical. 3 of 5 turned red; TWO green controls, both recorded as candidate IVs. Under mutation 1 the resolver admits only {22, 24} while the card's published Read how still prints gate_accepts [22, 24, 26] — verified side by side. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-30` | 34 | 6 — S = ceil(sqrt(34)). Route: isolated-worktree (managed probe refused: ScratchWorkspaceSafetyError:unsafe overlay path — --spec must be target-repository-relative) | (1) Claude fixture: every '"agentId": "a866eb2d5045ef0b9"' -> the sessionId value; (2) Claude fixture: '{"type": "text"}' -> '{"type": "text", "text": "final answer"}'; (3) Codex fixture: '"source": "vscode"' -> '"source": "vscode", "cwd": "/Users/botmateusz/workspaces/claude"'; (4) tools/protected_runtime_record.py: _codex_model reduced to 'return _record_value(record, "model")' (delete lines 921-926, the payload / collaboration_mode.settings descent); (5) same file line 1060: _first_text(records, "agentId") -> _first_text(records, "sessionId", "session_id"); (6) same file line 873: delete ' or message.get("stop_reason") == "tool_use"' | (1) test_captured_claude_transcript_yields_agent_id_not_parent_session, test_captured_claude_transcript_cut_at_a_tool_use_reads_blocked, test_cli_hands_the_captured_fixtures_across_runtimes_and_blocks_on_a_gap [3/22]; (2) test_captured_fixtures_carry_no_text_tool_output_or_filesystem_path subtest fixture='claude-subagent-transcript.jsonl' [1/22]; (3) same test, subtest fixture='codex-rollout.jsonl' [1/22]; (4) 12 tests (5 failures, 7 errors) incl. test_captured_codex_rollout_reads_model_and_effort_from_payload and test_codex_rollout_reads_model_and_effort_from_payload (4 subtests); (5) 12 tests (5 failures, 7 errors) incl. test_cross_runtime_handover_produces_one_validating_record; (6) test_captured_claude_transcript_cut_at_a_tool_use_reads_blocked [1/22] | byte-identical. 6 of 6 turned red, no green control. Mutation 6 independently confirms the pre-existing gap the round recorded in its own deviation 14 (the stop_reason == 'tool_use' guard had no falsifying test) is closed at this commit. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-31` | 9 | 3 — S = ceil(sqrt(9)). Route: isolated-worktree (managed probe refused: ScratchWorkspaceSafetyError:probe spec must exist as a regular source file: python3 -m unittest tests.test_guide_me_contract) | M1 delete the `Recommendation: A — only when...` template line from guide-me/SKILL.md; M2 delete the `Recommendation reason: ...` template line; M3 cut both lines out of Step 4 and paste verbatim under `## Edge cases` | all three exit 1: FAIL test_renderer_contract_requires_eli5_and_recommendation_reason + ERROR test_recommendation_is_emitted_below_the_options_table (Ran 11 tests, FAILED failures=1 errors=1 each) | byte-identical. Load-bearing guard is the card's step-1 template-scoped assertIn, not step 2: the Step-4 slice holds a second prose copy of `Recommendation:`, so has_step_four_recommendation stays True under M1 and M3 and fires only if both copies leave the slice. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-32` | 2 | 2 — S = ceil(sqrt(2)). Route: isolated-worktree (managed probe refused: ScratchWorkspaceSafetyError:probe spec must exist as a regular source file) | M1 delete the whole `Code: the full codes...` line from guide-me/SKILL.md; M2 reword the field label `Code:` -> `Codes -` | both exit 1: FAIL test_renderer_contract_requires_eli5_and_recommendation_reason (Ran 11 tests, FAILED failures=1) | byte-identical. Neither mutation was a green control; the reword case proves the pin is on the exact field spelling, not on the table header. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-33` | 9 | 3 — S = ceil(sqrt(9)). Route: isolated-worktree (managed probe refused: ScratchWorkspaceSafetyError:probe spec must exist as a regular source file) | M1 drop the `an authority decision, ` exclusion from the bulk paragraph; M2 replace the literal-token clause with '`all-recommended` is exact.'; M3 cut the whole bulk paragraph out of Step 4 and paste it verbatim under `## Edge cases` | M1 exit 1: FAIL test_bulk_contract_is_pinned_inside_the_step_four_slice. M2 exit 1: that test + FAIL test_codes_are_walkthrough_unique_and_bulk_token_is_literal + ERROR test_dropping_one_documented_exclusion... + ERROR test_relocating_the_bulk_paragraph... M3 exit 1: those four plus FAIL test_all_recommended_is_only_available_for_wholly_recommendable_fixtures (FAILED failures=3 errors=2) | byte-identical. M3 is the exact finding scenario: `all-recommended` is still present in the file and the re-scoped slice assertion is what fails. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-34` | 7 | 3 — S = ceil(sqrt(7)). Route: isolated-worktree (managed probe refused: ScratchWorkspaceSafetyError:probe spec must exist as a regular source file) | M1 delete '; this is a restatement, not a replacement' from the ELI5 template line; M2 delete the `Evidence:` line from the template; M3 delete the `Affects:` line from the template | M1 exit 1: FAIL test_eli5_never_displaces_the_evidence_and_consequence_table + FAIL test_renderer_contract_requires_eli5_and_recommendation_reason. M2 exit 1: the eli5 test + FAIL test_answer_surface_preserves_precise_fields_and_adds_compact_fields (field='Evidence:'). M3 exit 1: the eli5 test + same answer-surface subtest (field='Affects:') | byte-identical. c591941 loosened the shared mutation loop from assertFalse(has_answer_surface(m)) to assertFalse(has_answer_surface(m) and has_eli5_restatement_without_displacement(m)) — an `and` is satisfied by either conjunct, so that loop is weaker for its four pre-existing entries. Latent only: each field is separately pinned by its own template-scoped assertIn two lines above, and all three product mutations turned red. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-35` | 2 | 2 — S = ceil(sqrt(2)). Route: isolated-worktree (managed probe refused: ScratchWorkspaceSafetyError:probe spec must exist as a regular source file) | M1 delete the `- **Receipt-producing launch call:** `{exact selected preflight launch call}`` line from references/runtime-execution.md; M2 delete the `- **Missing admission coordinate:** ...` line | both exit 1: FAIL DirectProtectedAdmissionRecordTests.test_pre_admission_block_is_narrow_and_mutually_exclusive (Ran 185 tests, FAILED failures=1 each) | byte-identical. This is exactly the mutation the card says was previously invisible — the prose fragment spells it hyphenated ('receipt-producing launch-call field occurs exactly once') and never matched the template line. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-36` | 6 | 3 — S = ceil(sqrt(6)). Route: isolated-worktree (managed probe refused: ScratchWorkspaceSafetyError:probe spec must exist as a regular source file) | M1 review-cycle/SKILL.md: `git branch --no-merged HEAD --format=...` -> 'the unmerged branch list'; M2 review-cycle/SKILL.md: `git rev-list --count HEAD..<branch>` -> 'a count of commits ahead'; M3 open-threads/SKILL.md: `git branch --no-merged HEAD --format=...` -> 'the unmerged branch list' | M1 exit 1: FAIL test_review_cycle_loop_measure_reads_parked_delivery. M2 exit 1: same test. M3 exit 1: FAIL test_open_threads_sweeps_unmerged_lifecycle_branches (each Ran 70 tests, FAILED failures=1) | byte-identical. M3 proves DoD bullet 4: the sibling open-threads sweep was not removed to satisfy this card. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-37` | 3 | 2 — S = ceil(sqrt(3)). Route: managed probe (references/scratch_workspace.py run-probes, owner verifier:ch4d, ref 16aa807d, admitted:true) | P37-1 delete both precondition comment lines from CLAUDE.md's gate fence; P37-2 move both lines to after 'python3 tools/concurrent_test_run.py' (ordering only) | P37-1: test_documented_gate_contract_reddens_provenance_and_runtime_regressions, test_every_documented_gate_block_copy_is_identical, test_every_documented_gate_is_fail_closed_and_names_node_22. P37-2: test_every_documented_gate_block_copy_is_identical, test_every_documented_gate_is_fail_closed_and_names_node_22 | byte-identical. Both probes turned red; runner verdicts read 'mismatch' only because my predicted set was a strict subset of the observed set. restore_verified true on both; git status --porcelain empty. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-38` | 3 | 2 — S = ceil(sqrt(3)). Route: managed probe (run-probes, owner verifier:ch4d, ref 16aa807d) | P38-1 reintroduce the retired 'grep -l tracked_markdown_records tests/*.py' recipe into CLAUDE.md's staging bullet; P38-2 delete the dispatcher path and the '### Staged role gate' citation from that bullet | P38-1: test_retired_grep_recipe_is_absent. P38-2: test_staged_role_dispatcher_is_named | byte-identical. Both verdicts 'match'; restore_verified true. P38-2 also confirms the DoD edge case that deleting the bullet cannot reach retired-recipe 0 by subtraction. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-39` | 5 | 3 — S = ceil(sqrt(5)). Route: managed probe (run-probes, owner verifier:ch4d, ref 16aa807d) | P39-1 references/review-lifecycle.md '**229 bytes**' -> '**230 bytes**' in the sentence stating the derived ceiling; P39-2 impl-guide/SKILL.md 'suffix costs 25.' -> 'suffix costs some bytes.'; P39-3 start-impl/SKILL.md delete the 'NAME_MAX 255 minus the 26-byte .tmp sibling' derivation clause | P39-1: [] (nothing). P39-2: [] (nothing). P39-3: test_every_naming_document_states_the_derivation | byte-identical. Only 1 of 3 turned red. Card outcome kept verified (the DoD text is present and the reading is 4/4); the two silent mutations are a finding about the tests, recorded in candidate_iv. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-40` | 24 | 5 — S = ceil(sqrt(24)). Route: managed probe (run-probes, owner verifier:ch4d, ref 16aa807d) | P40-1 restore the literal 'O(n): [{all exact globally open refs}]' in the printout doc; P40-2 derive digests frozenset() instead of open_set; P40-3 'if exact_snapshot.open_set_digest != expected_digest:' -> 'if False:'; P40-4 render prints the literal set again; P40-5 'reconstructed = (stored_open - left) &#124; entered' -> 'reconstructed = exact_snapshot.open_set' | P40-1: test_the_printout_bounds_o_n_and_states_its_equivalence. P40-2: test_a_correct_digest_never_rescues_a_wrong_delta, test_iteration_snapshot_reports_exact_sets, test_ledger_rejects_a_hand_edited_open_set_digest, test_open_set_digest_is_canonical_and_never_caller_supplied. P40-3: test_ledger_rejects_a_hand_edited_open_set_digest. P40-4: test_iteration_snapshot_reports_exact_sets. P40-5: [] (nothing) | byte-identical. 4 of 5 turned red; restore_verified true on all five. P40-5's silent mutation is recorded in candidate_iv. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-41` | 25 | 5 — S = ceil(sqrt(25)). Route: managed probe (run-probes, owner verifier:ch4d, ref 16aa807d); guarding command scoped to the eight tests the card added rather than the 297 s module | P41-1 RETENTION_PART 'archive' -> 'archived'; P41-2 test RETENTION_PART before the symlink refusal in _discover; P41-3 _admit_deferred's pending dict starts empty (nothing re-admitted); P41-4 'while pending and frontier:' -> 'for _ in range(1):' (one hop only); P41-5 _discover returns sorted(paths + deferred), [] (deferred side dropped) | P41-1: test_a_symlinked_artifact_under_the_boundary_is_still_refused, test_an_unnamed_deferred_artifact_leaves_the_graph, test_the_boundary_returns_the_identical_open_ref_set, test_the_retention_boundary_leaves_an_unnamed_artifact_unparsed. P41-2: test_a_symlinked_artifact_under_the_boundary_is_still_refused. P41-3: test_a_ref_into_a_deferred_artifact_still_resolves, test_the_boundary_admits_a_deferred_artifact_two_hops_out, test_the_boundary_returns_the_identical_open_ref_set. P41-4: test_the_boundary_admits_a_deferred_artifact_two_hops_out. P41-5: same four as P41-1 | byte-identical. All five mutations turned red; restore_verified true on every one. The mechanism is genuinely guarded, including the docstring's order contract (P41-2) and the two-hop fixpoint (P41-4). No candidate IV from the sample. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-42` | 13 | 4 — S = ceil(sqrt(13)). Route: managed probe (run-probes, owner verifier:ch4d, ref 16aa807d) | Because the shipped fixture carries no record at all, each probe INSERTS a mandated_delivery_round key into tests/fixtures/skill-behaviour/context-budget.json with one field deliberately wrong - the edit the card was supposed to make, corrupted. P42-1 chain_length 3 (live 4); P42-2 mandatory_path_bytes 469910 (live 590434); P42-3 no_ceiling_applies empty; P42-4 a three-skill chain (live: impl-guide, start-impl, impl-verify, outcome-review) | All four turned red test_the_recorded_mandated_delivery_round_matches_a_live_remeasure (verdict 'match' on each) | byte-identical. The guard is real and correct - and that is what makes the missing fixture record consequential: the only reason it reports nothing today is that the key it guards was never written. restore_verified true on all four; git status --porcelain empty afterwards. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-43` | 19 | 5 — S = ceil(sqrt(19)). Route: isolated-worktree (managed probe refused: ScratchWorkspaceSafetyError:invalid probe spec before allocation: tests/test_dependency_contract.py: unreadable probe spec (Extra data: line 1 column 3 (char 2)) — run-probes --spec takes a JSON probe-spec file, not a test module path) | 5 byte-exact product mutations in references/finding_guard.py: M1 :3921 verified-only closer filter -> 'or True'; M2 :3927 finding_dated(closed_by) -> finding_dated(finding); M3 :3965 drop _print_emission_pair; M4 :3963 len(set(dated)) -> len(dated); M5 :3903 'if finding in decided:' -> 'if False:' | M1: test_a_card_repaired_by_a_later_report_is_dated_from_that_report. M2: 4 tests (_repaired_by_a_later_report, _both_listings_print_the_emitted_and_closed_pair, _each_closing_artifact_dates_its_own_finding, _restamping_the_deciding_report_moves_only_its_own_row). M3: test_both_listings_print_the_emitted_and_closed_pair. M4: NOTHING (green). M5: 3 failures + 1 error (_both_listings_print, _each_closing_artifact_dates, _the_two_listings_partition, error in _restamping). | byte-identical. 4 of 5 turned red; M4 is a green-control recorded as candidate_iv, not a card failure. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-44` | 13 | 4 — S = ceil(sqrt(13)). Route: isolated-worktree (managed probe refused: ScratchWorkspaceSafetyError:invalid probe spec before allocation — run-probes --spec requires a JSON probe-spec file, not a test module path) | 4 byte-exact product mutations inside classify_dev_pins: M1 :355 'elif found != pin:' -> 'elif found == pin:' (the DoD's own revert); M2 :353 'if found is None:' -> 'if False:'; M3 :346 DEV_DEPENDENCY_NOT_EXACT guard -> 'if False:'; M4 :337 'if not requirements:' -> 'if False:' | M1: test_a_drifted_pin_is_one_mismatch_naming_both_versions, test_a_matching_pin_is_neither_a_mismatch_nor_missing, test_absent_and_drifted_packages_stay_in_their_own_lists. M2: test_absent_and_drifted_packages_stay_in_their_own_lists, test_an_absent_package_is_missing_and_never_a_mismatch. M3: test_a_requirement_with_two_clauses_is_rejected_by_name. M4: test_an_empty_subject_set_is_rejected_rather_than_vacuously_clean. | byte-identical. 4 of 4 turned red. Baseline before mutation was exit 0 OK, so every reddening is attributable to the mutation. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-45` | 8 | 3 — S = ceil(sqrt(8)). Route: isolated-worktree (managed probe refused before allocation: ScratchWorkspaceSafetyError:invalid probe spec … unreadable probe spec) | 3 byte-exact product mutations in impl-guide/SKILL.md: M1 delete the whole 3-line refusal sentence; M2 drop 'or `/legal-review`, ' (one route missing); M3 move the sentence below the first ### sub-heading | M1: test_deleting_the_refusal_sentence_reddens_the_contract, test_input_section_refuses_a_comment_dump_and_names_the_review_route, test_the_refusal_precedes_every_input_sub_route. M2: test_deleting_the_refusal_sentence_reddens_the_contract, test_input_section_refuses_a_comment_dump_and_names_the_review_route. M3: test_input_section_refuses_a_comment_dump_and_names_the_review_route, test_the_refusal_precedes_every_input_sub_route. | byte-identical. 3 of 3 turned red. M1 also used to prove DoD-3: matcher output under M1 is byte-identical to HEAD. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-46` | 18 | 5 — S = ceil(sqrt(18)). Route: isolated-worktree (managed probe refused before allocation: ScratchWorkspaceSafetyError:invalid probe spec … unreadable probe spec) | 5 byte-exact product mutations in tools/skill_payload_budget.py: M1 discover excludes session-learnings; M2 discover excludes handover; M3 glob narrowed to [a-m]*/SKILL.md; M4 --json rendering drops the last record; M5 measure() returns path.parent.name + '-phantom' | M1: 5 tests (phantom, omitted, equality, session_learnings_once, json_one_record). M2: 3 tests (phantom, equality, json_one_record) with message "'handover' : discovery omitted: ['handover']". M3: 7 tests incl. test_main_fails_when_an_unlisted_skill_exceeds_the_target. M4: test_the_json_rendering_emits_one_record_per_discovered_skill, test_main_reports_the_exemption_and_fails_on_a_stale_entry. M5: 7 tests incl. test_a_phantom_measured_skill_fails_and_is_named and test_the_live_exemption_is_still_justified_by_measurement. | byte-identical. 5 of 5 turned red; M2 specifically proves DoD-1's 'any one skill directory' and that the message names the missing directory. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-47` | 25 | 5 — S = ceil(sqrt(25)). Route: isolated-worktree (managed probe refused before allocation: ScratchWorkspaceSafetyError:invalid probe spec … unreadable probe spec) | 5 byte-exact product mutations in tests/test_report_content_contract.py: M1 'if "&#124;" in pattern:' -> 'if False:'; M2 short flag E no longer sets extended; M3 drop from_file from the 'if from_file or extended or pattern is None:' guard; M4 egrep no longer implies extended; M5 BASIC_REGEX_RULE_COMMIT 75a6362 -> 16aa807 (boundary at HEAD) | M1: test_a_synthetic_row_is_refused_post_rule_and_spared_pre_rule, test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing, test_the_predicate_refuses_a_basic_alternation_and_spares_every_other_shape. M2: test_the_predicate_refuses_a_basic_alternation_and_spares_every_other_shape. M3: NOTHING (green). M4: test_the_predicate_refuses_a_basic_alternation_and_spares_every_other_shape. M5: test_the_post_rule_corpus_the_sweep_inspects_is_not_empty. | byte-identical. 4 of 5 turned red; M3 is a green-control recorded as candidate_iv, not a card failure. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-48` | 28 | 6 — S = ceil(sqrt(28)). Route: isolated-worktree (managed probe refused before allocation: ScratchWorkspaceSafetyError:invalid probe spec … unreadable probe spec) | 6 byte-exact product mutations: M1 memory-schema.md:90 over-bound directive -> 'read its headings only and say so'; M2 :92 'Minimum headroom: 8,192 B.' -> 'Headroom:'; M3 :88 bound 40,000 -> 50,000 B; M4 brain-memory/SKILL.md routing row code Owner-Profile no -> yes; M5 routing row ui sections 'universal, ui' -> 'ui'; M6 :90 'which sections were read and which were skipped' -> 'which sections were read' | M1: test_over_bound_agreement_yields_the_selected_sections_not_headings_only, test_over_bound_read_names_every_skipped_section, test_over_bound_read_of_an_unmatched_task_class_keeps_the_universal_section, test_the_schema_no_longer_makes_headings_only_the_over_bound_read. M2: test_the_schema_states_one_bound_and_the_minimum_headroom_rule. M3: 4 tests (all three over-bound fixture tests + the bound/headroom test). M4: test_the_routing_table_makes_the_owner_profile_conditional. M5: test_the_routing_table_makes_the_owner_profile_conditional. M6: NOTHING (green). | byte-identical. 5 of 6 turned red; M1 is the DoD-3 revert and it reddens four named tests. M6 is a green-control recorded as candidate_iv. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-49` | 32 | 6 — S = ceil(sqrt(32)). Route: isolated-worktree (managed probe attempted once: refusal_reason 'validation-error:ScratchWorkspaceSafetyError:invalid probe spec before allocation: probespec/p1.json: spec must be an object with a `probes` list' — refused on spec shape, not concurrency; authoring a conforming multi-probe spec was not warranted and this agent already runs in a dedicated isolated worktree) | M1 doctor.sh thin budget 2500->3000; M2 doctor.sh size comparison -gt->-lt; M3 doctor.sh backlog run>=4 -> run>=400; M4 brain-memory/SKILL.md '**Always write the note.**'->'**Zapisz notatke.**'; M5 session-wrap-up/SKILL.md mirror thin budget 2,500 B->3,000 B; M6 doctor.sh budget warn->fail. All product artifacts, never a test. | M1: {test_over_budget_thin_receipt_warns_and_names_the_note_and_the_budget, test_the_linter_budgets_match_the_budgets_both_skills_publish}; M2: 6 tests (backlog_dump, short_durable, pre_existing_exit_status, over_budget_thin, thin_within_budget, three_refs); M3: {test_a_backlog_dump_warns_and_removing_the_table_clears_it}; M4: {test_both_skills_still_state_the_always_write_rule}; M5: {test_both_skills_state_the_same_profiles_selection_rule_and_budgets}; M6: {test_a_thin_and_a_durable_note_keep_the_pre_existing_exit_status, test_over_budget_thin_receipt_warns_and_names_the_note_and_the_budget}. No green control. | byte-identical. Guarding run each time: python3 -m unittest tests.test_brain_memory_contract.ReceiptProfileContractTests (baseline exit 0, Ran 15 tests, OK). git status --porcelain empty after every restore. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-50` | 30 | 6 — S = ceil(sqrt(30)). Route: isolated-worktree (managed probe attempted once this session and refused before allocation on the probe-spec shape: 'spec must be an object with a `probes` list' — not a concurrency refusal) | N1 brain-memory/SKILL.md '**Never load `AI/Sessions/__index.md` whole.**'->'read `AI/Sessions/__index.md` when it exists,'; N2 '*before* retrieval'->'after retrieval'; N3 '**Supersession is read in both directions.**'->'**Links are followed.**'; N4 'Compare `snapshot_date` against `updated:`'->'check `snapshot_date`'; N5 memory-curate/SKILL.md '### The deterministic refresh is separately runnable'->'#### A step of consolidation'; N6 'never a second store'->'a second store'. All shipped SKILL.md prose, never a test. | N1: {test_read_path_never_loads_the_whole_index_unconditionally}; N2: same single test; N3: {test_read_path_never_loads_the_whole_index_unconditionally, test_reverse_supersession_labels_and_never_suppresses}; N4: {test_read_path_never_loads_the_whole_index_unconditionally, test_snapshot_date_is_compared_against_updated_with_a_consequence}; N5: 4 tests {derived_slices_stay_derived, recoupling_the_refresh_to_consolidation, refresh_half_is_separately_runnable, refresh_writes_only_the_derived_index}; N6: {derived_slices_stay_derived, refresh_half_is_separately_runnable}. No green control. | byte-identical. Guarding run each time: python3 -m unittest tests.test_memory_curate_terminal_gate. git status --porcelain empty after every restore. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-51` | 16 | 4 — S = ceil(sqrt(16)). Route: isolated-worktree (managed probe attempted once this session and refused before allocation on the probe-spec shape: 'spec must be an object with a `probes` list' — not a concurrency refusal) | V1 vault-review/SKILL.md '## SCOPE RESOLUTION'->'## SCOPE CHOICE'; V2 '**`explicit-folder`**'->'**`folder-scope`**'; V3 'the condition is dependency, not profile name.'->'the condition is dependency.'; V4 'in the resolved lane'->'in the vault'. All shipped SKILL.md prose, never a test. | V1: 5 tests {all_three_profiles_are_named, moving_scope_resolution_after_area_loading_fails, scope_resolution_precedes_area_and_reference_loading, unresolvable_scope_stops_instead_of_defaulting, untrusted_content_is_first_read_for_every_profile}; V2: {test_all_three_profiles_are_named}; V3: {test_bot_location_is_profile_conditional}; V4: {test_agentize_threshold_is_lane_scoped}. No green control. | byte-identical. Guarding run each time: python3 -m unittest tests.test_vault_review_scope_contract. git status --porcelain empty after every restore. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-52` | 12 | 4 — S = ceil(sqrt(12)). Route: isolated-worktree (managed probe attempted once this session and refused before allocation on the probe-spec shape: 'spec must be an object with a `probes` list' — not a concurrency refusal) | H1 delete design's headroom_acknowledgement line; H2 design ack figure '5,584 B'->'5,585 B'; H3 rename top-level key headroom_rule_fraction->headroom_rule_fraction_disabled; H4 insert a stale '33,653 B — stale leftover.' ack into memory (27.36% headroom). All on the shipped fixture tests/fixtures/skill-behaviour/context-budget.json, JSON-validated before write; no test body touched. | H1: {test_a_family_below_the_headroom_rule_carries_a_recorded_acknowledgement}, message 'design has 5,584 B of headroom (9.80% of its 57,000 B ceiling), below the recorded 10.00%, and carries no headroom_acknowledgement...'; H2: same test, message names both 5,585 B and 5,584 B; H3: same test (refuses a fixture without a numeric fraction rather than passing vacuously); H4: same test, message 'memory has 33,653 B of headroom (27.36% ...), at or above the recorded 10.00%, but still carries a headroom_acknowledgement ... remove it'. No green control. | byte-identical. An earlier H1 attempt raised json.decoder.JSONDecodeError BEFORE writing, so the tree was never mutated on that pass and the accompanying run was discarded as a no-op rather than reported. Guarding run each time: python3 -m unittest tests.test_skill_behaviour.ContextCostTests. git status --porcelain empty after every restore. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-53` | 0 | 0 — documentation-only card, nothing to mutate; recorded zero. Route: isolated-worktree (no mutation applied; managed probe was attempted once this session for the other cards and refused before allocation on the probe-spec shape, not on concurrency) | none — recorded zero | none — recorded zero | —. A = 0 because `git show f331531 --stat` reports 1 file changed, 339 insertions, and that file is the Markdown report itself: the card introduced no new or changed assertion anywhere in the tree, so there is nothing it authored to mutate. The guide's own `## Test scenarios` for this card ends in a 'Not testable, and why' entry for the same reason. In place of a mutation I re-opened every source the report claims to quote and compared byte-for-byte (see IMPL-54's attribution audit — 10 of 10 figures match). git status --porcelain empty. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-54` | 0 | 0 — documentation-only card, nothing to mutate; recorded zero. Route: isolated-worktree (no mutation applied; managed probe attempted once this session for the other cards and refused before allocation on the probe-spec shape, not on concurrency) | none — recorded zero | none — recorded zero | —. A = 0: f331531 changed exactly one file (the Markdown report) and introduced no new or changed assertion. The guide's own `## Test scenarios` for this card ends in a 'Not testable, and why' entry. In place of a mutation I ran the attribution audit above — ten figures re-derived or re-quoted from `git show f7fb362`, two of its file-level diffs and the committed verification report; all ten match exactly. git status --porcelain empty. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-55` | 19 | 5 — S = ceil(sqrt(19)). Route: isolated-worktree (managed probe not attempted: run-probes needs a source-relative spec file a worker cannot own, and 13 sibling agents were live on the host) | M1 delete the obligation sentence from start-impl/SKILL.md; M2 rename `## Deviations from plan`->`## Nowhere at all` inside it; M3 delete the 'neither present nor deviated may not be recorded implemented' sentence; M4 reported_artifact_errors `if word.search(outside):`->`if True:`; M5 deviation half `card in entry and word.search(entry)`->`word.search(entry)` | M1 4/4 ReportedArtifactObligationTests; M2 test_the_section_the_obligation_names_resolves_in_the_template; M3 test_an_unreported_artifact_blocks_the_implemented_outcome; M4 test_an_unreported_required_artifact_is_exactly_one_named_error + test_a_deviation_that_names_no_card_leaves_the_obligation_open + test_the_committed_corpus_is_scoped_at_the_rule_commit; M5 test_a_deviation_that_names_no_card_leaves_the_obligation_open | byte-identical. All 5 mutations turned red. git status --porcelain empty after each restore and at card end. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-56` | 31 | 6 — S = ceil(sqrt(31)). Route: isolated-worktree (managed probe not attempted: source-relative spec requirement + 13 concurrent agents) | M1 delete the per-DoD-probe row sentence; M2 delete the DoD-figure ceiling sentence; M3 drop '; a missing row is a skipped probe'; M4 `## Probe results`->`## Probe outcomes` in the row rule; M5 probe_coverage_errors `uncovered = uncovered[generic:]`->`uncovered = []`; M6 dod_figure_errors `if recorded > evidenced:`->`if False:` | M1 4 tests; M2 3 tests; M3 test_a_missing_row_is_named_a_skipped_probe; M4 2 tests; M5 5 tests incl. test_three_named_probes_with_one_row_name_the_two_uncovered_bullets and the corpus sweep; M6 3 tests incl. test_a_figure_above_the_bullet_count_errors_independently_of_probes | byte-identical. All 6 mutations turned red. git status --porcelain empty after each restore. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-57` | 24 | 5 — S = ceil(sqrt(24)). Route: isolated-worktree (managed probe not attempted: host contention with 13 concurrent agents) | M1 delete the incomplete-prediction bullet from references/review-lifecycle.md; M2 delete the 'did **not** redden' bullet; M3 append `incomplete-prediction` to start-impl/SKILL.md's published Verdicts line; M4 probe_runner `if verdict == "mismatch" and predicted < set(turned red):`->`if False:`; M5 same line `<`->`!=` | M1 test_the_overshot_prediction_is_amended_and_re_run_inside_the_card; M2 test_a_prediction_that_did_not_redden_stays_a_reported_mismatch; M3 test_every_published_verdict_vocabulary_is_the_closed_runner_set + test_the_discrimination_marker_is_not_a_verdict_word (both skill='start-impl'); M4 test_an_overshot_prediction_is_marked_and_names_the_extra_member; M5 test_an_unreddened_predicted_member_carries_no_marker | byte-identical. All 5 mutations turned red. git status --porcelain empty after each restore. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-58` | 2 | 2 — S = ceil(sqrt(2)). Route: isolated-worktree | M1 revert review-cycle/SKILL.md's description: to its bd3c13d wording ('invoke the required skills…', 'builds the package and stops'); M2 re-insert a known_limit block on the direct-change-en brief in tests/fixtures/skill-behaviour/routing-briefs.json | M1 RoutingTests.test_expected_owner_wins_every_brief (failure diff names BOTH contract briefs; impl-guide back on top at 3.1188 vs review-cycle 2.3688 for the plan-only brief); M2 RoutingTests.test_recorded_routing_measurement_equals_the_live_corpus went red (errors=1) | byte-identical. git show ac6d678 -- tests &#124; grep -c '^+.*self.assert' is 0 — the commit added no assertion text. A is recorded as 2 rather than 0 because the card's fixture edit moved two briefs from skipped into test_expected_owner_wins_every_brief's live scope; those two newly-live assertions are the population and both were sampled. Both mutations turned red; git status --porcelain empty after each restore. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-59` | 28 | 6 — S = ceil(sqrt(28)). Route: isolated-worktree (managed probe not attempted: source-relative spec requirement + 13 concurrent agents) | M1 delete the ./install.sh sentence from ### Final check; M2 `*/SKILL.md` set changed -> skill set changed; M3 drop 'versus each agent's installed count'; M4 delete the `- **Installation:**` template line; M5 installation_field_errors missing-field branch returns []; M6 `if reading.isdigit() and reading != tracked:`->`if False:` | M1 all 5 InstallationObligationTests; M2 test_the_obligation_keys_on_a_changed_skill_directory_set; M3 test_the_obligation_names_the_tracked_versus_installed_counts; M4 test_the_field_the_obligation_names_resolves_in_the_template + test_the_summary_field_documents_its_not_applicable_form; M5 test_an_omitted_field_is_exactly_one_error + test_the_committed_corpus_is_scoped_at_the_rule_commit; M6 test_unequal_counts_error_once_naming_the_agent | byte-identical. All 6 mutations turned red. git status --porcelain empty after each restore. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-60` | 38 | 7 — S = ceil(sqrt(38)). Route: isolated-worktree (managed probe not attempted: the delivered report records this card's own managed owner verifier:iv04-remeasure hitting the runner's 900 s per-command bound with six concurrent children, and 13 agents were live on this host) | M1 drop the `if contained:` refusal branch; M2 compute containment unconditionally; M3 `candidate.resolve()`->`candidate.absolute()`; M4 delete `caveat = contained`; M5 reason literal `temp-root-contained:`->`temp-root-inside:` leaving the docstring alone; M6 OSError branch returns a containment sentence instead of ''; M7 `raw = os.environ.get("TMPDIR") or os.environ.get("TMP") or os.environ.get("TEMP")`->`raw = os.environ.get("TMPDIR")` | M1 test_a_temp_root_inside_the_probe_root_refuses_the_empty_difference; M2 test_a_probe_that_reddens_is_unaffected_by_a_contained_temp_root; M3 5 tests; M4 test_a_green_control_inside_keeps_its_verdict_and_carries_the_caveat; M5 those 5 plus RefusalVocabularyTests.test_every_refusal_code_is_both_documented_and_emitted; M6 test_a_temp_root_that_cannot_be_resolved_claims_nothing; M7 NOTHING — class pair Ran 11 tests OK, and the whole module Ran 135 tests in 95.591s OK | byte-identical. 6 of 7 turned red. M7 left every test green across the entire tests.test_probe_runner module; recorded in candidate_iv, not as a card shortfall. git status --porcelain empty after each restore. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-61` | 25 | 5 — S = ceil(sqrt(25)). Route: isolated-worktree (managed probe not attempted: references/scratch_workspace.py run-probes requires a source-relative spec file this read-only measuring agent may not create; mutations applied in this agent's own detached worktree and reverted with `git checkout --`) | M1 impl-verify/SKILL.md drop <resolved-toolkit>/ prefix; M2 same in outcome-review/SKILL.md; M3 same in redo-code-review/SKILL.md; M4 tools/lifecycle_gate_dispatch.py:96 _GUARD = str(ROOT/...) -> "references/finding_guard.py"; M5 append ``Run `python3 tools/probe_runner.py` in the target.`` to progress-status/SKILL.md | M1: FAILED(failures=2) test_the_three_protected_actor_recipes_are_resolved(carrier='impl-verify/SKILL.md') + test_tracked_recipes_resolve_toolkit_executables_from_the_toolkit. M2: FAILED(failures=1) only test_the_three_protected_actor_recipes_are_resolved(carrier='outcome-review/SKILL.md') — the derived sweep stayed silent. M3: FAILED(failures=2) same pair as M1. M4: FAILED(failures=1) test_the_plants_change_neither_the_resolved_argv_nor_its_hash; the two sentinel tests stayed green (cwd is 'toolkit', so the relative path still resolves inside the toolkit). M5: FAILED(failures=1) test_tracked_recipes_resolve_toolkit_executables_from_the_toolkit. | byte-identical. No mutation turned red zero tests. `git status --porcelain` empty after each restore and at the end. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-62` | 3 | 2 — S = ceil(sqrt(3)). Route: isolated-worktree (managed probe not attempted: run-probes needs a source-relative spec file this read-only measuring agent may not create; mutations applied in this agent's own detached worktree and reverted with `git checkout --`) | M1 tools/protected_runtime_record.py RECEIPT_FIELDS: "issued_at" -> "issued_when". M2 RECEIPT_FIELDS: add "issued_by" without touching references/runtime-execution.md. | M1: tests.test_runtime_execution_contract FAILED(failures=2) — test_complete_direct_record_passes, test_documented_direct_record_and_verifier_template_are_complete; tests.test_report_content_contract.DirectProtectedAdmissionInVerificationReportsTests FAILED(failures=21) across 7 distinct test names. M2: runtime module FAILED(failures=3) including test_documented_schema_names_the_key_the_producer_added, message naming missing ['issued_by']. | byte-identical. No mutation turned red zero tests. `git status --porcelain` empty after each restore. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-63` | 10 | 4 — S = ceil(sqrt(10)). Route: isolated-worktree (managed probe not attempted: run-probes needs a source-relative spec file this read-only measuring agent may not create; mutations applied in this agent's own detached worktree and reverted with `git checkout --`) | M1 tools/durable_projection.py:38 "cost_vector" -> "runtime_cost". M2 references/review-lifecycle.md fence: swap artifact_path/artifact_commit. M3 tools/durable_projection.py: append a ninth field "ninth_field". M4 references/review-lifecycle.md fence: delete the cost_vector line. | M1: FAILED(failures=2) test_durable_and_compact_projection_contract_is_exact + test_the_documented_fence_is_the_producer_field_tuple_in_order, output naming 'cost_vector'/'runtime_cost'. M2: FAILED(failures=2), same pair. M3: FAILED(failures=2), same pair, output naming 'ninth_field'. M4: FAILED(failures=3), same pair plus test_renaming_or_reordering_a_producer_field_reddens_and_names_it. | byte-identical. A = 10 counted as this card's share of the shared IMPL-47+IMPL-63 commit 139f3dc (35 added assertions total): the three projection tests contribute 2+7+1. No mutation turned red zero tests; `git status --porcelain` empty after each restore. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-64` | 17 | 5 — S = ceil(sqrt(17)). Route: isolated-worktree (managed probe not attempted: run-probes needs a source-relative spec file this read-only measuring agent may not create; mutations applied in this agent's own detached worktree and reverted with `git checkout --`) | All in references/finding_guard.py. M1 :3344 downgrade set {"failed","partial","blocked"} -> add "not checked" (the card's own DoD-4 mutation). M2 :1836 `## Card verification` outcome vocabulary — drop "not checked". M3 :2826 second `## Card verification` outcome vocabulary — drop "not checked". M4 :3857 `if outcomes & {"failed","partial","blocked","not checked"}` — drop "not checked". M5 :3344 downgrade set — drop "blocked". | M1: FAILED(failures=2) — both the integrated test and the pre-existing unit test, which is exactly what DoD 4 demands. M2: FAILED(failures=2) — both. M3: GREEN CONTROL, nothing turned red (`Ran 2 tests ... OK`). M4: GREEN CONTROL, nothing turned red (`Ran 2 tests ... OK`). M5: FAILED(failures=1) — test_the_canonical_pre_admission_report_clears_both_guards_in_one_run (the DoD-3 negative half). | byte-identical. Two of five samples are green controls, recorded in candidate_iv as findings about the tests rather than about the card. `git status --porcelain` empty after each restore. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-65` | 27 | 6 — S = ceil(sqrt(27)). Route: isolated-worktree (managed probe not attempted: run-probes needs a source-relative spec file this read-only measuring agent may not create; mutations applied in this agent's own detached worktree and reverted with `git checkout --`) | All in brain-memory/setup/doctor.sh. M1 bound branch warn -> fail. M2 `missing="agent $agent"` -> `missing=""`. M3 `if [ "$status" -eq 2 ]` -> `-eq 99`. M4 first skip warn 'MCP gotowość: pominięta ($reason)' -> `:`. M5 `check_mcp_query "$dir"` -> `:`. M6 append `timeout 5 true`. | M1: FAILED(failures=2) test_a_hanging_server_is_bounded_and_warns_instead_of_hanging, test_every_semantic_layer_failing_still_exits_zero. M2: FAILED(failures=1) test_a_corpus_mismatch_warns_while_readiness_and_query_still_pass. M3: FAILED(failures=3) test_malformed_output_is_a_parse_warning_not_a_readiness_pass subtests gotowość/korpus/zapytanie. M4: FAILED(failures=1) test_an_unconfigured_mcp_skips_each_layer_explicitly(layer='gotowość'). M5: FAILED(failures=2) test_a_healthy_server_prints_one_verdict_line_per_layer(layer='zapytanie'). M6: FAILED(failures=1) test_the_bound_is_not_gnu_timeout(script='doctor.sh'). | byte-identical. No mutation turned red zero tests. `git status --porcelain` empty after each restore. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-72` | 7 | 3 — S = ceil(sqrt(7)). Route: isolated-worktree (managed probe not attempted: run-probes needs a source-relative spec file this read-only measuring agent may not create; mutations applied to the shipped fixture in this agent's own detached worktree and reverted with `git checkout --`) | All in tests/fixtures/skill-behaviour/context-budget.json (this card's own product). A: review.measured_max_bytes 142103 -> 115828 (card scenario 1). B: delete review.flow_speed_remeasurement and its _rationale (card scenario 2). C: memory.flow_speed_remeasurement.component_deltas['vault-review/SKILL.md'] 3055 -> 3056 without touching delta_bytes (card scenario 3). | A: FAILED(failures=7, skipped=1) — test_the_recorded_family_maximum_matches_a_live_remeasure(family='review'), test_the_flow_speed_receipt_is_the_fixture_receipt_for_every_family(family='review'), test_the_green_control_receipt_is_live_and_carries_its_own_arithmetic, and test_a_receipt_does_not_pin_its_family_ceiling x4 subtests (review/design x +-1000). B: FAILED(failures=5, errors=2, skipped=1); the green-control defect list is ['review: missing successor receipt flow_speed_remeasurement', 'review: missing flow_speed_remeasurement', 'review: missing flow-speed rationale']. C: FAILED(failures=6, skipped=1); defects include 'memory: components do not sum to delta' and 'memory: flow-speed rationale is not its canonical receipt'. | byte-identical. No mutation turned red zero tests. Deviation from the card's own prediction: scenario B was predicted to fail with 'review: receipt does not reach recorded maximum'; the measured defect strings are the three 'missing ...' ones above. The named test does redden and does name review, so the scenario's intent holds, but the predicted string never appears. `git status --porcelain` empty after each restore. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-73` | 6 | 3 — S = ceil(sqrt(6)). Route: managed probe (references/scratch_workspace.py run-probes --repo <this worktree> --ref 16aa807d5b5ece70ec951d9e2f4432cb3509c095 --owner verifier:merged-review-v5-ch4i --max-live-owners 6 --max-managed-bytes 4000000000 --min-free-bytes 3000000000 --json); exit 0, admitted true, success true, restorations_verified 13. First attempt at --max-live-owners 1 was refused with exact reason 'max-live-owners-exceeded' (live_owners_before ['verifier:ch2b']); bound raised to 6 and admitted. | P1 protocol: '`nohup`, `setsid`, `disown`, or `start_new_session` launch, or any process left to reparent to\npid 1, is forbidden' -> 'such a launch is forbidden'. P2 start-impl: '(`nohup`, `setsid`)' -> ''. P3 start-impl: 'Background a command that would exceed the foreground bound' -> 'Background the command ...'. | P1: test_both_carriers_are_subjects_and_each_mutation_reddens, test_no_file_instructs_backgrounding_without_the_boundary &#124; P2: same two &#124; P3: test_both_carriers_are_subjects_and_each_mutation_reddens, test_the_backgrounding_instruction_is_bounded_not_deleted | byte-identical. All three verdicts 'match', restore_verified true for each; git status --porcelain empty after the run and after deleting the throwaway spec file. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-74` | 6 | 3 — S = ceil(sqrt(6)). Route: managed probe (same admitted run-probes call as IMPL-73; first attempt refused 'max-live-owners-exceeded', retried at --max-live-owners 6 and admitted) | P4 protocol: the whole four-line standalone-gate paragraph -> ''. P5 start-impl: the two-line 'Staging is a preceding command; ...' paragraph -> ''. P6 start-impl: 'Staging is a preceding command;' -> 'Staging is a prior command;'. | P4: test_worker_protocol_states_the_standalone_gate_rule &#124; P5: test_start_impl_states_the_standalone_gate_rule_independently &#124; P6: test_start_impl_states_the_standalone_gate_rule_independently | byte-identical. All verdicts 'match', restore_verified true. P4 reddens only the protocol test and P5/P6 only the start-impl test, which is the card's own claim that the two carriers are checked independently rather than by one whole-tree count. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-75` | 10 | 4 — S = ceil(sqrt(10)). Route: managed probe (same admitted run-probes call as IMPL-73; first attempt refused 'max-live-owners-exceeded', retried at --max-live-owners 6 and admitted) | P7 protocol: 'an evidence, research, or review agent writes no files in the target tree' -> 'an agent works'. P8 protocol: 'This class is exactly the agent carrying no card: ' -> 'This class is exactly: '. P9 protocol: 'In an isolated\nworkspace you MUST commit before finishing' -> '... you may commit ...'. P10 references/quality-feedback-loop.md: the class sentence planted as a second textual home. | P7: test_no_derived_launch_brief_lacks_the_read_only_class, test_the_class_is_scoped_and_the_commit_obligation_survives, test_the_read_only_class_has_one_textual_home &#124; P8: test_the_class_is_scoped_and_the_commit_obligation_survives &#124; P9: test_the_class_is_scoped_and_the_commit_obligation_survives &#124; P10: test_the_read_only_class_has_one_textual_home | byte-identical. All verdicts 'match', restore_verified true. P8 and P9 are the two halves of the card's scoping edge case (class named, and Step 6's isolated-workspace commit obligation survives) and each reddens alone; P10 proves the one-textual-home rule is enforced, not just asserted. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-76` | 7 | 3 — S = ceil(sqrt(7)). Route: managed probe (same admitted run-probes call as IMPL-73; first attempt refused 'max-live-owners-exceeded', retried at --max-live-owners 6 and admitted). Probe command scoped to tests.test_runtime_execution_contract.RuntimeExecutionContractTests, which contains both named tests, so the measured red sets are class-scoped. | P11 references/runtime-execution.md: 'That barrier is a precondition its caller checks, not only a prohibition the verifier discovers\nonce it is too late. ' -> ''. P12: 'Recover with a fresh\nimplementation report from a writer' -> 'Repair with a fresh\nimplementation report from a writer'. P13: 'the orchestrator integrating a\nwave, or any other session' -> 'a session, or any other session'. | P11: test_no_intervening_commit_barrier_is_a_caller_checked_precondition &#124; P12: test_admission_forbids_a_commit_between_writer_barrier_and_admission, test_no_intervening_commit_barrier_is_a_caller_checked_precondition &#124; P13: test_no_intervening_commit_barrier_is_a_caller_checked_precondition | byte-identical. All verdicts 'match', restore_verified true. P11 vs P12 measures exactly the DoD-4 split (a different named test dies for the recovery sentence than for the precondition); P13 confirms the caller-noun claim is asserted by a test rather than merely satisfied by the reader's word count. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-66` | 29 | 6 — S = ceil(sqrt(29)). Route: managed probe (references/scratch_workspace.py run-probes --owner verifier:ch5, admitted, restore_verified true on every probe) | P66-1 ownership sentence in tests-review/SKILL.md; P66-2 'Defaults to all 5 areas' appended to frontmatter; P66-3 README.md tests-review row deleted; P66-4 AGENTS.md tests-review dropped; P66-5 severity-mapping.md 'critical'→'blocker'; P66-6 target-rooted save step replaced. P66-5 left every test green against BoundaryTests, so re-aimed as P66-5b at the card's own named guard tests.test_skill_behaviour.SeverityMappingAccuracyTests. | P66-1 test_the_ownership_boundary_sentence_is_stated; P66-2 test_the_frontmatter_claims_no_area_count; P66-3 and P66-4 test_the_skill_is_named_in_every_inventory_document; P66-5 ∅ (green control); P66-5b test_every_claimed_spelling_is_emitted_by_its_named_skill; P66-6 test_the_skill_roots_its_report_in_the_target_repository | byte-identical. 6/6 sampled assertions alive. P66-5's green control is a narrowness of the new module's local helper, not of the shipped guard. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-67` | 11 | 4 — S = ceil(sqrt(11)). Route: managed probe (references/scratch_workspace.py run-probes --owner verifier:ch5, admitted, restore_verified true on every probe) | P67-1 'set of tests that went red'→'whole suite'; P67-2 verdict 'flaky, never reported fixed'→'fixed'; P67-3 drop the unchanged-tree emphasis clause; P67-4 '- **Remedy.**'→'- **Aside.**'. P67-3 left every test green, so re-aimed as P67-3b removing the whole precondition ('one unchanged tree, with no code change between those runs.'→'two runs.'). | P67-1 test_the_flakiness_subject_is_complete + test_widening_the_rerun_to_the_whole_suite_is_caught; P67-2 test_a_verdict_that_reads_as_fixed_is_caught + test_the_flakiness_subject_is_complete; P67-3 ∅ (green control, mis-aim); P67-3b test_dropping_the_unchanged_tree_precondition_is_caught + test_the_flakiness_subject_is_complete; P67-4 test_removing_any_of_the_three_parts_is_caught_by_name + test_the_flakiness_subject_is_complete | byte-identical. 4/4 sampled assertions alive. P67-3's empty result was a mis-aim: flake_lens_defects (:312-319) requires 'unchanged tree' AND 'no code change' anywhere in the section, and my mutation left 'on one unchanged tree' standing three lines above. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-68` | 9 | 3 — S = ceil(sqrt(9)). Route: managed probe (references/scratch_workspace.py run-probes --owner verifier:ch5, admitted, restore_verified true on every probe) | P68-1 '(1) The **mean** single-test duration. (2) The **median**.'→'(1) A rough sense of speed.'; P68-2 non-measurement rule → 'reports this subject as roughly known. Estimate it from the whole-run time'; P68-3 delete the area-4 per-test duration bullet from references/review-areas.md | P68-1 test_removing_any_one_output_is_caught_by_name + test_the_per_test_economics_subject_is_complete; P68-2 test_removing_the_estimation_refusal_is_caught + test_the_per_test_economics_subject_is_complete; P68-3 test_each_named_contract_file_carries_the_distribution_vocabulary | byte-identical. 3/3 sampled assertions alive; no green control. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-69` | 10 | 4 — S = ceil(sqrt(10)). Route: managed probe (references/scratch_workspace.py run-probes --owner verifier:ch5, admitted, restore_verified true on every probe) | P69-1 'pinned to an exact version, not floored at a minimum'→'…or a sensible minimum floor'; P69-2 Check 2 heading sentence → 'a lockfile is committed. Confirm the file exists.'; P69-3 drop timezone and locale from the out-of-scope sentence; P69-4 strip the reproducibility citation from references/worker-execution-protocol.md. P69-2 left every test green twice (P69-2, P69-2b), so re-aimed as P69-2c at the pinned rule clause 'decide whether it honours the lockfile or resolves afresh.' | P69-1 test_accepting_a_floor_instead_of_an_exact_pin_is_caught + test_the_host_reproducibility_subject_is_complete; P69-2 ∅; P69-2b ∅; P69-2c test_checking_only_that_a_lockfile_exists_is_caught + test_the_host_reproducibility_subject_is_complete; P69-3 test_dropping_an_out_of_scope_exclusion_is_caught_by_name + test_the_host_reproducibility_subject_is_complete; P69-4 test_each_named_contract_file_carries_the_reproducibility_vocabulary | byte-identical. 4/4 sampled assertions alive. The two empty P69-2 results were mis-aims: reproducibility_lens_defects (:402-406) pins the rule clause 'honours the lockfile', not the bullet label or its trailing prose, and both first mutations left that clause standing — an anchoring on the substantive rule rather than on a heading, which is the stronger of the two. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-70` | 17 | 5 — S = ceil(sqrt(17)). Route: managed probe (references/scratch_workspace.py run-probes --owner verifier:ch5, admitted, restore_verified true on every probe) | P70-1 undeclared-set output → 'A general impression of coverage.'; P70-2 documentation half → 'Fold documentation into the same verdict.'; P70-3 '- **The refusal.** … no lane taxonomy…' → '- **The taxonomy.** This lens ships fast/wave/full as the lane names.'; P70-4 '- **Vocabulary.** Say `lane` throughout.' → '- **Vocabulary.** A `tier` is a lane; use either word.'; P70-5 delete the chapter-one boundary bullet. P70-4 left every test green, so re-aimed as P70-4b onto a different line ('**Report each test's assignment** against those declared lanes' → '**Report each test's tier** against those declared tiers'). | P70-1 test_removing_the_undeclared_set_output_is_caught + test_the_lane_subject_is_complete; P70-2 test_the_lane_subject_is_complete; P70-3 test_removing_the_no_taxonomy_refusal_is_caught + test_the_lane_subject_is_complete; P70-4 ∅ (green control); P70-4b test_substituting_tier_for_lane_is_caught_with_its_line + test_the_reserving_sentence_alone_does_not_trip_the_vocabulary_check + test_tier_is_never_a_lane_synonym; P70-5 test_removing_the_chapter_one_boundary_is_caught + test_the_lane_subject_is_complete | byte-identical. 5/5 sampled assertions alive. P70-4's empty result is a mutation-placement artifact recorded as a candidate IV. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-71` | 19 | 5 — S = ceil(sqrt(19)). Route: managed probe (references/scratch_workspace.py run-probes --owner verifier:ch5, admitted, restore_verified true on every probe) | P71-1 extended-code-review owner sentence → 'to the reviewer, who owns…'; P71-2 latest-changes-review drops the references/tests-review-areas.md citation; P71-3 '**Tests pillar (optional, off by default):**' → '**Tests pillar:** always run it.'; P71-4 latest-changes-review single-report sentence → 'Write a second tests report file for what you find.'; P71-5 '&#124; Tests &#124; 4 (Tests), 17 (Quality Feedback Loop) &#124;' → '&#124; Tests &#124; 1 (Quality) &#124;' | P71-1 test_each_block_names_tests_review_as_the_owner_of_the_lens; P71-2 test_both_containing_skills_reach_the_tests_lens; P71-3 test_an_unconditional_read_would_move_the_lens_onto_it + test_each_block_states_optional_and_off_by_default; P71-4 test_an_instruction_to_emit_a_tests_report_reddens_that_rule + test_neither_skill_writes_a_second_report; P71-5 test_the_delta_attach_point_keeps_its_existing_areas | byte-identical. 5/5 sampled assertions alive; no green control. |

`Reddened` is each walk's measured set difference against its own baseline, never a prediction. The two recorded zeros are `IMPL-53` and `IMPL-54`: commit `f331531` changed exactly one file — the Markdown report each card was written to produce — so neither card authored a new or changed assertion anywhere in the tree, and the guide's own `## Test scenarios` for both ends in a "Not testable, and why" entry. In place of a mutation both were checked by re-opening every source the reports quote and comparing byte-for-byte; ten of ten figures matched.

---

## Per-card verification

### IMPL-8 — Name the re-measure procedure's two task classes and cite their routing rows ✅

**Status:** `verified` — 6 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

**Measured against:** `16aa807d5b5ece70ec951d9e2f4432cb3509c095` (worktree fast-forwarded from
`ad535d72`; `git rev-parse HEAD` confirms the delivered SHA).
**Outcome: verified** (6/6 DoD bullets met).

#### DoD checklist

| # | Bullet | Result | Evidence |
|---|---|---|---|
| 1 | Reading returns a non-zero count, and the section names both task classes with the exact routing-policy strings | **met** | The card's own `Read how` (entity-decoded) returns `3`; matches are `['two stages', 'mechanical', 'reasoning tier']`. `references/review-lifecycle.md:488-493` reads "A re-measure is **two stages** … is `mechanical evidence gathering`. … to reach a verdict is `outcome measurement`." Both strings are exact rows of `references/runtime-execution.md:23` and `:26`. |
| 2 | `Two routes, no third.` still present unmodified | **met** | `references/review-lifecycle.md:479`; `"Two routes, no third." in section` → `True`. |
| 3 | No rung / route cell / model / effort / retry copied into the lifecycle file; the heading is cited instead | **met** | Substring scan over the section: `economy` False, `standard` False, `promoted` False, `final` False, `evidence-only` False, `retry` False, `effort` False. `references/review-lifecycle.md:490` cites "`references/runtime-execution.md` `## Task-class routing policy` owns the route, authority and capability of both classes … copy no cell of that table into this file." |
| 4 | New assertion fails when either the citation or the cited row is removed | **met** | `RemeasureTaskClassCitationTests` (`tests/test_falsifiable_card_contract.py:1580-1667`) extracts the cited class names from the lifecycle section and resolves them against the rows `policy_rows()` derives from `references/runtime-execution.md`. Probes CH2A-8A/8B/8C below measured both halves red. |
| 5 | `tests.test_falsifiable_card_contract`, `tests.test_runtime_execution_contract` and `finding_guard.py check` green | **met** | See test readings. |
| 6 | `ContextCostTests.test_the_recorded_family_maximum_matches_a_live_remeasure` is the only expected red, left for IMPL-13 | **met** | At the delivered tree IMPL-13 has landed, so that test is green: `python3 -m unittest tests.test_skill_behaviour.ContextCostTests` → `Ran 37 tests … OK (skipped=1)`; the one skip is `test_the_recorded_mandated_delivery_round_matches_a_live_remeasure` (IMPL-42's, not this one). |

#### Test readings (each run once)

```
python3 -m unittest tests.test_falsifiable_card_contract   → exit 0, Ran 83 tests in 1.993s, OK
python3 -m unittest tests.test_runtime_execution_contract  → exit 0, Ran 185 tests in 24.818s, OK
python3 references/finding_guard.py check --root . --base HEAD → exit 0
  finding guard: ok (899 findings, 889 cards, 188 open); 834 artifacts in scope, 834 Git-visible, 0 changed since the base
```

#### Falsifiability sample

- **A = 8** (assertions in `RemeasureTaskClassCitationTests`, counted by AST over the class the
  card's commit `090de96` added; the commit's diff shows 8 added `self.assert*` lines).
- **S = ceil(sqrt(8)) = 3.**
- **Route:** managed probe worktree —
  `python3 references/scratch_workspace.py run-probes --repo . --ref 16aa807d… --owner verifier:ch2a-merged-review-v5 --spec ch2a-probe-specs/impl-8.json … --json`.
  Product artifact mutated (`references/review-lifecycle.md`), never the test.

| Probe | Mutation (old → new) | Predicted | **Measured red** | Verdict | Restored |
|---|---|---|---|---|---|
| CH2A-8A | ``is `mechanical evidence\ngathering`.`` → ``is `bulk log scraping`.`` | `test_the_remeasure_section_cites_two_resolvable_task_classes` | `test_the_remeasure_section_cites_two_resolvable_task_classes` | match | `restore_verified: true` |
| CH2A-8B | ``…`## Task-class routing policy` owns the route,`` → ``…owns the route,`` | same | `test_the_remeasure_section_cites_two_resolvable_task_classes` | match | `restore_verified: true` |
| CH2A-8C | append ``Route both at `economy`.`` to the section | `test_the_lifecycle_file_does_not_answer_the_route_itself` | `test_the_lifecycle_file_does_not_answer_the_route_itself` | match | `restore_verified: true` |

No mutation left every test green. Worktree restored: `git status --porcelain` clean apart from the
throwaway `ch2a-probe-specs/` spec directory, removed at the end of the run.

#### Disagreements with the implementation report

- `## Card readings` claims the post-change reading returns `2`. At the delivered commit it returns
  **3** — later chapter-2 work added the `## Step 2 — map the reasoning tier` citation, whose
  `reasoning tier` matches the same alternation. Both are non-zero, so the DoD bullet holds either
  way; the report's figure is simply stale relative to `16aa807`.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** Report ## Card readings claims the post-change reading returns 2; at 16aa807 it returns 3 (later chapter-2 work added the `## Step 2 — map the reasoning tier` citation, whose 'reasoning tier' matches the same alternation). Both non-zero, so the DoD holds; the report figure is stale.

---

### IMPL-9 — Bound the re-measure procedure's own cost ⚠️

**Status:** `partial` — 4 of 5 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

**Measured against:** `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.
**Outcome: partial** (4/5 DoD bullets met).

#### DoD checklist

| # | Bullet | Result | Evidence |
|---|---|---|---|
| 1 | Reading non-zero; section states both the cheapness condition and the `needs execution` deferral | **met** | Card `Read how` (decoded) returns `2`, matches `['only when cheap', 'needs execution']`. `references/review-lifecycle.md:495` — "Run an observable only when cheap; else record `needs execution` and stop." |
| 2 | `needs execution` is a reading disposition, not a third verdict route; `Two routes, no third.` unmodified | **met** | `references/review-lifecycle.md:498-499` — "That is a disposition of the reading, not a third verdict route". `:479` still carries `Two routes, no third.` byte-identical (diff of the section against the guide base `af2ee5f` shows no edit to that sentence). |
| 3 | Producer/consumer clause names no artifact, cache, registry, sidecar or generated file; `## Selection and cost boundary` unchanged | **met** | `references/review-lifecycle.md:500-501` — "One pass needing expensive shared state has one producer establish it and the rest consume it — a caller rule bound to that pass, never a stored result." Section diff `af2ee5f` → `HEAD` of `## Selection and cost boundary`: **identical**, 440 bytes both sides. |
| 4 | Nothing restates/implements `operator-findings-20260818-1749-probe-baseline-per-batch.md#OP-01`'s probe-batch baseline rule, **and that ref is still listed by `finding_guard.py open --root .`** | **NOT MET (second half)** | First half holds: the added text contains no baseline-per-batch rule. Second half fails as measured: `python3 references/finding_guard.py open --root .` (exit 0, 188 open / 899) lists **no** `20260818` row — `grep -c "probe-baseline-per-batch"` over the output → `0`. Cause: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-1` carries that same `**Source:**` and was closed `verified` in `…-1244-verify-report-20260901-1551.md:71` on 2026-09-01, i.e. **before this guide's own base `af2ee5f`**. The bullet was therefore unsatisfiable the moment the card started; it is a defect of the DoD, not of the implementation. |
| 5 | `tests.test_falsifiable_card_contract` and `finding_guard.py check` green | **met** | See test readings. |

#### Test readings (each run once)

```
python3 -m unittest tests.test_falsifiable_card_contract → exit 0, Ran 83 tests in 1.993s, OK
python3 references/finding_guard.py check --root . --base HEAD → exit 0 (188 open, 0 changed since base)
python3 references/finding_guard.py open --root .        → exit 0, 193 lines, no probe-baseline-per-batch row
```

#### Falsifiability sample

- **A = 8** (assertions in `RemeasureCostBoundTests`, AST count; commit `8ecdb6b` shares its
  diff with IMPL-10, so the split is per class, not per commit).
- **S = ceil(sqrt(8)) = 3.**
- **Route:** managed probe worktree (`scratch_workspace.py run-probes`, owner
  `verifier:ch2a-merged-review-v5`, spec `ch2a-probe-specs/impl-9.json`). Product Markdown mutated,
  never the test.

| Probe | Mutation (old → new) | Predicted | **Measured red** | Verdict | Restored |
|---|---|---|---|---|---|
| CH2A-9A | "Run an observable only when cheap; else record `needs execution` and stop." → "Run an observable and record what it returns." | `test_the_section_states_a_cheapness_condition_and_the_deferral` | same | match | `restore_verified: true` |
| CH2A-9B | "That is a disposition of the reading,\nnot a third verdict route, and unlike" → "That is written down, and unlike" | `test_the_deferral_is_a_reading_disposition_and_not_a_third_route` | same | match | `restore_verified: true` |
| CH2A-9C | "a caller rule bound to that pass, never a stored result." → "record the shared result in a cache the next pass reads." | `test_the_shared_state_clause_binds_one_pass_and_persists_nothing` | same | match | `restore_verified: true` |

No mutation left every test green.

#### Disagreements with the implementation report

- `## Card DoD readings` records `IMPL-9` as `4/5` worker-reported and marks the row `yes` — my
  measurement agrees on the count, and this file names **which** bullet is the missing one and why.
- `## Probe results` says of DoD 4 "the ref stays open … a text-and-open-set assertion read by
  `finding_guard.py open`, with no mutation to run". That is a reason not to run a probe, not a
  reading: the open-set half was never actually read. When read, it is false.

**Architecture:** ⚠️ See the unmet Definition-of-Done detail above; where a file outside the card's declared scope moved, or a declared file did not move, it is named there.

**Notes:** Report ## Card DoD readings records IMPL-9 as 4/5 and marks the row 'yes' — my count agrees; this verification names which bullet is missing and why. The report's ## Probe results line for DoD 4 asserts 'the ref stays open' without reading it; when read, it is false.

---

### IMPL-10 — Classify an expensive `Read how` as reported-unread, and name what authorises running it ✅

**Status:** `verified` — 4 of 4 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

**Measured against:** `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.
**Outcome: verified** (4/4 DoD bullets met).

#### DoD checklist

| # | Bullet | Result | Evidence |
|---|---|---|---|
| 1 | Reading non-zero; section classifies suite, UI-suite, mutation-probe and revert-probe observables as default-unread | **met** | Card `Read how` (decoded) returns `3`, matches `['UI suite', 'mutation probe', 'authoris']`. `references/review-lifecycle.md:495-497` — "A `Read how` naming a whole suite, a UI suite, a mutation probe or a revert-style probe is reported unread by default and takes that disposition…" |
| 2 | The authorisation is the existing per-turn operator opt-in, cited by its `references/runtime-execution.md` heading; no new gate/role/authority name | **met** | `references/review-lifecycle.md:497-498` — "unless the per-turn operator opt-in of `references/runtime-execution.md` `## Step 2 — map the reasoning tier` authorises running it." That heading exists at `references/runtime-execution.md:386`, and the opt-in it names is the pre-existing one at `references/runtime-execution.md:444-453`. `test_the_authorisation_resolves_against_the_runtime_reference` resolves every backticked `Step` heading cited in the section against `unfenced_headings()` of the runtime file and additionally pins the literal phrase `per-turn operator opt-in`. |
| 3 | The revert-probe bullet keeps `Observable` / `Read how` / `Value at emission` byte-identical apart from the added cross-reference | **met** | Fence-aware diff of `## Expected effects` between `af2ee5f` and `HEAD`: the revert-probe bullet's only change is `emission` `no such test exists`. → `emission` `no such test exists`. Consuming one is bounded by `Re-measuring an aged ref`.` The other added bullets in that diff belong to IMPL-28 and IMPL-57, and none touches the revert-probe row's three cells. (`references/review-lifecycle.md:310-312`.) |
| 4 | `tests.test_falsifiable_card_contract`, `tests.test_runtime_execution_contract`, `finding_guard.py check` green | **met** | See test readings. |

#### Test readings (each run once)

```
python3 -m unittest tests.test_falsifiable_card_contract   → exit 0, Ran 83 tests in 1.993s, OK
python3 -m unittest tests.test_runtime_execution_contract  → exit 0, Ran 185 tests in 24.818s, OK
python3 references/finding_guard.py check --root . --base HEAD → exit 0
```

#### Falsifiability sample

- **A = 10** (assertions in `RemeasureExpensiveReadHowTests`, AST count).
- **S = ceil(sqrt(10)) = 4.**
- **Route:** managed probe worktree (`scratch_workspace.py run-probes`, owner
  `verifier:ch2a-merged-review-v5`, spec `ch2a-probe-specs/impl-10.json`).

| Probe | Mutation (old → new) | Predicted | **Measured red** | Verdict | Restored |
|---|---|---|---|---|---|
| CH2A-10A | "revert-style probe is reported unread by default and takes" → "revert-style probe is run in full and takes" | `test_expensive_observables_are_reported_unread_by_default` | same | match | `restore_verified: true` |
| CH2A-10B | ``` `## Step 2 — map the reasoning tier` authorises running it.``` → ``` `## Expensive observable warrant` authorises running it.``` | `test_the_authorisation_resolves_against_the_runtime_reference` | same | match | `restore_verified: true` |
| CH2A-10C | "and unlike an observable that cannot be read it is no defect: the ref\nstays open work." → "and the ref\nstays open work." | `test_reported_unread_and_unreadable_stay_distinguishable` | same | match | `restore_verified: true` |
| CH2A-10D | delete " Consuming one is bounded by `Re-measuring an aged ref`." from the revert-probe bullet | `test_the_revert_probe_bullet_points_back_and_the_pointer_resolves` | same | match | `restore_verified: true` |

No mutation left every test green. CH2A-10D is the load-bearing one for DoD 3: it proves the added
cross-reference is resolved by a live assertion rather than being decorative.

#### Disagreements with the implementation report

None on this card's outcome. One process note: `## Probe results` declares "No probe owed" for
DoD 1 and DoD 3 and the report's probe table is empty; the four probes above are this
verification's own evidence, run on the managed route the report says it could not produce a row for.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None on outcome. Process note: the report's ## Probe results table is empty and declares 'No probe owed' for this card's DoD 1 and 3; the four probes above are this verification's own managed-route evidence.

---

### IMPL-11 — Resolve a rung for a launched agent that carries no card ✅

**Status:** `verified` — 6 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

**Measured against:** `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.
**Outcome: verified** (6/6 DoD bullets met).

#### DoD checklist

| # | Bullet | Result | Evidence |
|---|---|---|---|
| 1 | Reading returns a non-zero `non_card_agent_rung`, and the clause that moved it resolves a rung for an agent carrying no card | **met** | Card `Read how` → `{'card_anchored': 63, 'non_card_agent_rung': 4}`. The clause is `references/runtime-execution.md:476-489` — "**A rung resolves per launched agent, from that agent's task class, whether or not a card names it.** … a review, research or evidence fan-out carries no card at all…". Probe CH2A-11A proves that clause, not an unrelated `fan-out` token, is what the guard reads. |
| 2 | `task_class_policy_defects` still returns `[]` — header unchanged, still the exact ordered eight rows | **met** | `task_class_policy_defects(open('references/runtime-execution.md').read())` → `[]`. Table at `references/runtime-execution.md:19-28`, eight rows, header `| Task class | Minimum route, authority, capability |`. |
| 3 | `contains_vendor_model` still false for the whole file outside the dated advisory-calibration section | **met** | `contains_vendor_model(file minus '## Advisory calibration' section)` → `False` (whole file → `True`, i.e. every hit is inside that section). |
| 4 | IMPL-13's reader over `## Step 2` returns `upward_bias_clauses` unchanged at `5` | **met** | IMPL-13 `Read how` → `{'upward_bias_clauses': 5, 'downward_bias_clauses': 1}`. |
| 5 | `tests.test_runtime_execution_contract` and `finding_guard.py check` green | **met** | See test readings. |
| 6 | `ContextCostTests.test_the_recorded_family_maximum_matches_a_live_remeasure` the only expected red, left for IMPL-13 | **met** | Green at the delivered tree (IMPL-13 landed): `Ran 37 tests … OK (skipped=1)`, the skip being IMPL-42's mandated-delivery-round test. |

Also checked against the card's own edge cases: the rule keys on task class, not on mutation —
`references/runtime-execution.md:482-485` states that a cardless `independent verification` or
`outcome measurement` agent resolves above `economy`, and that any other cardless class resolves
from its own row. The rule was added as `Rules:` prose, not as a ninth table row (DoD 2 confirms).

#### Test readings (each run once)

```
python3 -m unittest tests.test_runtime_execution_contract → exit 0, Ran 185 tests in 24.818s, OK
python3 references/finding_guard.py check --root . --base HEAD → exit 0
python3 -m unittest tests.test_skill_behaviour.ContextCostTests → exit 0, Ran 37 tests in 20.796s, OK (skipped=1)
```

#### Falsifiability sample

- **A = 9** (assertions across the three tests commit `8105968` added for this card:
  `test_step_two_resolves_a_rung_for_an_agent_that_carries_no_card` 3,
  `test_a_cardless_read_only_agent_routes_through_the_mechanical_row` 3,
  `test_an_inherited_rung_is_recorded_as_a_resolution` 3. The commit is shared with IMPL-80, whose
  three Step-1 tests are excluded.)
- **S = ceil(sqrt(9)) = 3.**
- **Route:** managed probe worktree (`scratch_workspace.py run-probes`, owner
  `verifier:ch2a-merged-review-v5`, spec `ch2a-probe-specs/impl-11.json`), command
  `python3 -m unittest tests.test_runtime_execution_contract.RuntimeExecutionContractTests`.

| Probe | Mutation (old → new) | Predicted | **Measured red** | Verdict | Restored |
|---|---|---|---|---|---|
| CH2A-11A | "- **A rung resolves per launched agent, from that agent's task class, whether or not a card names\n  it.**" → "- **A rung resolves from the card that names it.**" | `test_step_two_resolves_a_rung_for_an_agent_that_carries_no_card` | same | match | `restore_verified: true` |
| CH2A-11B | "evidence-gathering agent is `mechanical evidence gathering`, so it resolves to `economy`," → "…is `semantic review`, so it resolves to `economy`," | `test_a_cardless_read_only_agent_routes_through_the_mechanical_row` | same | match | `restore_verified: true` |
| CH2A-11C | "inherits is **recorded as a resolution** in the" → "inherits is **the default** in the" | `test_an_inherited_rung_is_recorded_as_a_resolution` | same | match | `restore_verified: true` |

CH2A-11A is also the card's own unit scenario: it turned red exactly its named test while
`task_class_policy_defects` stayed `[]` (no other test in the class went red), proving the two
guards cover different halves. No mutation left every test green.

#### Disagreements with the implementation report

None material. The report's `## Card readings` row records the post-change reading as
`{'card_anchored': 34, 'non_card_agent_rung': 4}`; at the delivered commit `card_anchored` is `63`.
`card_anchored` is the card's declared **control** half and moves with unrelated chapter-2 work
(IMPL-13 and IMPL-84 both added Step-2/delegation prose); the load-bearing half is `4` in both
readings.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** Report records the post-change reading as {'card_anchored': 34, 'non_card_agent_rung': 4}; at 16aa807 card_anchored is 63. card_anchored is the card's declared control half and moves with unrelated chapter-2 work; the load-bearing half is 4 in both.

---

### IMPL-12 — Add a launch-rung lens to the retrospection skill and pin its template row ⚠️

**Status:** `partial` — 3 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

**Measured against:** `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.
**Outcome: partial** (3/6 DoD bullets met). The lens itself is delivered, well-formed and guarded;
three DoD bullets that pin the section heading and the lens **count** are false at the delivered
tree.

#### DoD checklist

| # | Bullet | Result | Evidence |
|---|---|---|---|
| 1 | Reading returns `launch_rung_vocabulary > 0` and `lenses == 7` | **NOT MET** | The card's own `Read how`, run verbatim at `16aa807`, **raises**: `ValueError: substring not found` on `t.index('## The five lenses')`. It returns no number at all, so neither half can be read. |
| 2 | The section heading still begins with the exact bytes `## The five lenses`, and the reading runs without raising | **NOT MET** | `session-learnings/SKILL.md:66` reads `## The eight lenses and the holistic pass`. The card's own Edge case names this exact outcome: "Renaming the heading to anything not starting `## The five lenses` makes the source's own published `Read how` raise `ValueError` … which is an unreadable observable and a defect of this card." |
| 3 | All four lens counts agree at **seven** | **NOT MET as written; internally consistent at eight** | Numbered list: 8 (`session-learnings/SKILL.md:74-92`). `## Lens results` table: carries the `launch rung` row plus a `holistic pass` row (`:240-254`). Retain-all instruction: `eight`. `## Empty lenses` rule: "all eight produced an observed result" (`:266`). So the four counts do agree — at eight, not at seven. |
| 4 | The new lens's evidence commands are bounded reads; no `cat`, `Path.read_text()`, `open(...).read()` or unbounded substitution | **met** | `### Launch rung` (`session-learnings/SKILL.md:95-108`) prescribes `rg --count-matches` and `rg -n --max-count` and states "Never read a transcript or journal whole." `test_launch_rung_section_states_bounded_reads_and_inheritance` asserts `assertNotIn("cat ")`, `assertNotIn("read_text()")`, `assertNotIn("open(")` over that exact slice. |
| 5 | The lens text names no vendor-model token | **met** | The added text says "the reasoning model and effort actually recorded"; no vendor/model token appears. |
| 6 | `tests.test_session_learnings_invocation_contract`, `tests.test_learning_report_guard`, `finding_guard.py check` green | **met** | See test readings. |

##### Why bullets 1-3 fail, measured rather than inferred

The card landed correctly at its own commit. At `7647e8b` (`feat: launch-rung retrospection lens
[IMPL-12]`) the heading was still `## The five lenses plus the committed-invocation lens` and the
reading returned `{'lenses': 8, 'launch_rung_vocabulary': 15}` — note **8**, not the 7 the DoD asks
for, because the card's base already carried seven lenses (`declared test scope` had landed before
it), so bullet 1's `lenses == 7` was already unreachable when the worker started; the implementation
report says so itself in `## Card readings` ("at my base commit before work: `{'lenses': 7, …}`;
after: `{'lenses': 8, …}`").

The heading was then renamed by a **later, out-of-scope commit**: `09cab31`
(`feat: session-learnings holistic pass [OPERATOR-E]`, cherry-picked from `28fb5596`,
2026-09-03 08:51), 82 commits after `7647e8b` and an ancestor of `16aa807`. That commit also
rewrote the card's own guarding assertion to `assertIn("## The eight lenses and the holistic pass")`
(`tests/test_session_learnings_invocation_contract.py:59`), so the shipped test now pins the
heading the DoD forbids. The suite is green and self-consistent; the *card's DoD* is what no longer
holds.

#### Test readings (each run once)

```
python3 -m unittest tests.test_session_learnings_invocation_contract → exit 0, Ran 14 tests in 0.056s, OK
python3 -m unittest tests.test_learning_report_guard                → exit 0, Ran 23 tests in 0.228s, OK
python3 references/finding_guard.py check --root . --base HEAD      → exit 0
card Read how                                                       → ValueError: substring not found
```

#### Falsifiability sample

- **A = 20** (18 assertions across the three tests commit `7647e8b` added —
  `test_source_reading_exposes_eighth_lens_and_heading` 6,
  `test_lens_table_pins_a_launch_rung_row` 5,
  `test_launch_rung_section_states_bounded_reads_and_inheritance` 7 — plus the 2 existing
  assertions it changed, `assertEqual(7 → 8, len(names))` and the "all seven → all eight" phrase).
- **S = ceil(sqrt(20)) = 5.**
- **Route:** managed probe worktree (`scratch_workspace.py run-probes`, owners
  `verifier:ch2a-merged-review-v5` and `verifier:ch2a-merged-review-v5-r2`, specs
  `ch2a-probe-specs/impl-12.json` and `impl-12-amended.json`), command
  `python3 -m unittest tests.test_session_learnings_invocation_contract`.

| Probe | Mutation (old → new) | Predicted | **Measured red** | Verdict | Restored |
|---|---|---|---|---|---|
| CH2A-12A | `\| launch rung \|` → `\| launch tier \|` | `test_lens_table_pins_a_launch_rung_row` | same | match | `restore_verified: true` |
| CH2A-12B | `8. **Launch rung**` → `**Launch rung**` (de-number the lens) | first pass predicted only `test_source_reading_exposes_eighth_lens_and_heading` | **`test_lens_heading_count_matches_the_numbered_lenses`, `test_source_reading_exposes_eighth_lens_and_heading`** | incomplete prediction → amended to the observed set and **re-run**; re-run verdict `match` | `restore_verified: true` on both passes |
| CH2A-12C | "`rg --count-matches` for counts and `rg -n --max-count` for the lines behind a count." → "read the whole record and summarise it." | `test_launch_rung_section_states_bounded_reads_and_inheritance` | same | match | `restore_verified: true` |
| CH2A-12D | "report the rung it inherited and name the record the\ninheritance was resolved from" → "report the rung it inherited" | `test_launch_rung_section_states_bounded_reads_and_inheritance` | same | match | `restore_verified: true` |
| CH2A-12E | template cell `{agent, recorded model, recorded effort, mutating or read-only}` → `{agent and rung}` | `test_lens_table_pins_a_launch_rung_row` | same | match | `restore_verified: true` |

No mutation left every test green. CH2A-12B is the card's own unit scenario in reverse and shows the
lens count is guarded in two independent places.

#### Disagreements with the implementation report

- `## Card DoD readings` records `IMPL-12` as `6/6` and marks the row `yes`. **My measurement is
  3/6**: bullets 1, 2 and 3 are false at the delivered commit, and bullet 1's reading does not even
  return a value. The report's own `## Card readings` row already records `{'lenses': 8}` where the
  DoD demands `7`, so the 6/6 figure contradicts the report's own reading cell.
- Candidate IV: the card's published observable is unreadable at the delivered tree because a later
  commit renamed the heading its source report's `Read how` slices on, and rewrote the assertion
  that would have caught it. Nothing in the round reports that regression.

**Architecture:** ⚠️ See the unmet Definition-of-Done detail above; where a file outside the card's declared scope moved, or a declared file did not move, it is named there.

**Notes:** Report ## Card DoD readings records IMPL-12 as 6/6 and marks the row 'yes'. My measurement is 3/6. The report's own ## Card readings row already records {'lenses': 8} where the DoD demands 7, so the 6/6 figure contradicts the report's own reading cell; and it records the reading as returning a value where at HEAD it raises.

---

### IMPL-13 — Give Step 2 a downward-biasing rule for implementation cards ✅

**Status:** `verified` — 6 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

**Measured against:** `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.
**Outcome: verified** (6/6 DoD bullets met).

#### DoD checklist

| # | Bullet | Result | Evidence |
|---|---|---|---|
| 1 | Reading returns `downward_bias_clauses > 0` and `upward_bias_clauses` still exactly `5` | **met** | Card `Read how` → `{'upward_bias_clauses': 5, 'downward_bias_clauses': 1}`. |
| 2 | The clause is scoped to implementation cards and names the escalation ladder; no clause permits an `economy` planning, verification or outcome-measurement card | **met** | `references/runtime-execution.md:413-421` — "**An implementation card resolves downward: to the lowest tier that its own Definition of Done and revert-checkable tests can carry**, not to the highest tier its subject matter suggests. The rule is scoped to implementation cards alone; a planning, verification or outcome-measurement card … so no card of those three classes ever resolves to `economy` through it. … because the escalation ladder below is its recovery … Where the DoD is loose, the file count is open-ended, or no test reddens on a revert, the card has not earned the lower tier." The two upward clauses either side (`:411-412`, `:422-423`) are intact. |
| 3 | `ContextCostTests` green: `test_the_recorded_family_maximum_matches_a_live_remeasure` matches byte- and skill-exactly, `recorded_ceiling_defects` returns `[]` | **met** | `python3 -m unittest tests.test_skill_behaviour.ContextCostTests` → exit 0, `Ran 37 tests in 20.796s`, `OK (skipped=1)`; the family-maximum test is in the `ok` set (the single skip is `test_the_recorded_mandated_delivery_round_matches_a_live_remeasure`, IMPL-42's). `recorded_ceiling_defects(load_fixture('context-budget.json'))` → `[]`. |
| 4 | The CLAUDE.md live binding-family derivation command prints positive headroom for both `references/review-lifecycle.md` and `references/runtime-execution.md` | **met** | `… references/review-lifecycle.md` → `(20294, 'experience')`; `… references/runtime-execution.md` → `(71897, 'review')`. Both positive. |
| 5 | `contains_vendor_model` still false for the whole runtime file outside its dated advisory-calibration section | **met** | `contains_vendor_model(file minus '## Advisory calibration')` → `False`. |
| 6 | `tests.test_runtime_execution_contract`, `tests.test_skill_behaviour`, `finding_guard.py check` green | **met** | See test readings. |

Fixture half of the card (What-to-do step 3) also checked: commit `e651151` rewrites
`tests/fixtures/skill-behaviour/context-budget.json` once, adding a
`latest_remeasurement_rationale` entry that attributes the delta **per file across the chapter's
byte-changing cards** ("references/review-lifecycle.md +4,690 B … IMPL-8 +479 B, IMPL-9 with
IMPL-10 +713 B, IMPL-85 +1,285 B … references/runtime-execution.md +4,530 B: IMPL-11 with IMPL-80
+3,692 B, IMPL-13 +838 B"). Two `ceiling_bytes` moved (`review` 124,000 → 138,000; `delivery`
137,000 → 154,000); both are recorded as breaches with the `headroom_rule` arithmetic, which is the
condition the card permits.

#### Test readings (each run once)

```
python3 -m unittest tests.test_runtime_execution_contract      → exit 0, Ran 185 tests in 24.818s, OK
python3 -m unittest tests.test_skill_behaviour.ContextCostTests → exit 0, Ran 37 tests in 20.796s, OK (skipped=1)
python3 references/finding_guard.py check --root . --base HEAD  → exit 0
```

(The full `tests.test_skill_behaviour` module was not re-run: a separate sweep owns the whole-suite
gate and its result is authoritative. `ContextCostTests` is the class this card's DoD names.)

#### Falsifiability sample

- **A = 7** (assertions across the two tests commit `e651151` added:
  `test_an_implementation_card_resolves_downward_with_the_ladder_as_recovery` 5,
  `test_step_two_keeps_five_upward_clauses_against_a_live_downward_one` 2).
- **S = ceil(sqrt(7)) = 3.**
- **Route:** managed probe worktree (`scratch_workspace.py run-probes`, owner
  `verifier:ch2a-merged-review-v5-r2`, spec `ch2a-probe-specs/impl-13.json`), command
  `python3 -m unittest tests.test_runtime_execution_contract.RuntimeExecutionContractTests`.

| Probe | Mutation (old → new) | Predicted | **Measured red** | Verdict | Restored |
|---|---|---|---|---|---|
| CH2A-13A | "An implementation card resolves downward: to the lowest tier that its own Definition of Done" → "An implementation card resolves to the tier that its own Definition of Done" | both new tests | `test_an_implementation_card_resolves_downward_with_the_ladder_as_recovery`, `test_step_two_keeps_five_upward_clauses_against_a_live_downward_one` | match | `restore_verified: true` |
| CH2A-13B | "rule is scoped to implementation cards alone;" → "rule applies to every card;" | `test_an_implementation_card_resolves_downward_with_the_ladder_as_recovery` | same | match | `restore_verified: true` |
| CH2A-13C | "because the escalation ladder below is its recovery:" → "…is unrelated:" | `test_an_implementation_card_resolves_downward_with_the_ladder_as_recovery` | same | match | `restore_verified: true` |

CH2A-13B is the card's own unit scenario measured: deleting the scoping words reddens the assertion
while the source finding's reading still returns a non-zero downward count — the count alone would
have passed. No mutation left every test green.

#### Disagreements with the implementation report

None. The report's `## Card readings` figure (`{'upward_bias_clauses': 5, 'downward_bias_clauses': 1}`)
reproduces exactly at the delivered commit.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None. The report's reading {'upward_bias_clauses': 5, 'downward_bias_clauses': 1} reproduces exactly at 16aa807.

---

### IMPL-80 — Give Step 1 a worked example per enumerated runtime, and an escape hatch that fires on a concluded absence ✅

**Status:** `verified` — 10 of 10 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-80`
- Implementation report claim: `implemented`, commit `8105968`, strongest test `tests.test_runtime_execution_contract`
- Tree measured: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- **My outcome: verified**

#### Definition of Done — re-measured (10 checkboxes)

| # | DoD bullet | Met | Evidence |
|---|---|---|---|
| 1 | Source `Read how` returns `{'runtimes_in_the_tier_mapping_table': 3, 'runtimes_step1_names_launch_calls_for': 3}` | yes | Command re-run verbatim at HEAD → `{'runtimes_in_the_tier_mapping_table': 3, 'runtimes_step1_names_launch_calls_for': 3}` (emission was `…: 1`) |
| 2 | `ambiguity_triggers` still 1, `concluded_absence_triggers` ≥ 1 | yes | Reading 4 re-run → `{'ambiguity_triggers': 1, 'concluded_absence_triggers': 3}` |
| 3 | `grep -rl 'multi_agent_v1' references/ */SKILL.md` names `references/runtime-execution.md` and nothing else | yes | exit 0, single line `references/runtime-execution.md` |
| 4 | `test_the_adapter_resolves_tiers_against_the_live_environment` green | yes | present at `tests/test_runtime_execution_contract.py` (1 def), inside the green 185-test run below |
| 5 | `test_step_one_detects_a_tier_lever_per_launch_call` green unchanged | yes | present (1 def), inside the same green run |
| 6 | `python3 -m unittest tests.test_runtime_execution_contract` 0 failures / 0 errors | yes | `Ran 185 tests in 20.612s`, `OK`, exit 0 |
| 7 | `python3 references/finding_guard.py check --root . --base HEAD` exits 0 | yes | exit 0 — `finding guard: ok (899 findings, 889 cards, 188 open); 834 artifacts in scope, 834 Git-visible, 0 changed since the base` |
| 8 | `python3 tools/concurrent_test_run.py` adds no failing module beyond the two baseline-red | delegated | Whole-suite sweep is owned by a separate authoritative run; not re-run here per cost discipline |
| 9 | `git diff --stat` names exactly `references/runtime-execution.md` and `tests/test_runtime_execution_contract.py` | yes | `git show --stat 8105968` → exactly those two files (`55 ++`, `190 +++`), 240 insertions / 5 deletions |
| 10 | Linting / CI passes | yes (lint) | `ruff format --check .` 0, `ruff check .` 0, `mypy` 0 ("no issues found in 17 source files"), `shellcheck --severity=error` over the 8 tracked `*.sh` 0. CI itself is repository-wide red and documented as not a truth source. |

**dod_met 10 / dod_total 10** (bullet 8 counted as met on the authoritative separate sweep, not on my own run).

##### Shipped text confirming the What-to-do steps
`references/runtime-execution.md` `## Step 1` now carries three bullets, each of the form
`<runtime> today exposes …` / `any other runtime exposes its own equivalents`; the Codex example names
`multi_agent_v1__spawn_agent` / `multi_agent_v1__wait_agent` with the recorded model-name limit; the
vendor-model-boundary paragraph is present; the retired sentence "One call is the common case and
answers this in a line" is gone, replaced by "A short answer is not evidence that the enumeration was
done"; and the concluded-absence branch sits beside the retained ambiguity branch.

#### Test reading

```
python3 -m unittest tests.test_runtime_execution_contract
exit=0
Ran 185 tests in 20.612s
OK
```

#### Falsifiability sample

- **A (new/changed assertions the card introduced) = 12.** Commit `8105968` is the merged
  `IMPL-11`+`IMPL-80` commit and adds 21 assertions across six new tests; the three tests IMPL-80 owns
  (`test_step_one_names_a_launch_call_for_every_mapped_runtime` 3,
  `test_the_detection_escape_hatch_fires_on_a_concluded_absence` 5,
  `test_step_one_separates_a_launch_call_name_from_a_model_name` 4) carry 12 of them. The other three
  tests belong to IMPL-11 and are out of scope here.
- **S = ceil(sqrt(12)) = 4.**
- **Route:** managed probe — `python3 references/scratch_workspace.py run-probes --repo . --ref 16aa807… --owner verifier:ch2b --spec ch2b_probes.json` (see `ch2b-probes.json` payloads below).

See `## Falsifiability results` at the end of this file.

#### Falsifiability results

Route actually used: **managed probe**. Batch evidence in
`/Users/botmateusz/claude-evidence/merged-review-v5-verify/cards/ch2b-probe-evidence.json`
(owner `verifier:ch2b`, base SHA `16aa807d…`, 22 groups planned / 22 started / 0 skipped,
`restorations_verified: 22`, `errors: []`, 1,434 s wall). Nothing was mutated in my own worktree; every
mutation was applied inside the managed detached exact-SHA checkout and restored there.

All four mutations changed the **shipped artifact** (`references/runtime-execution.md`), never a test.

| # | payload_old → payload_new | Predicted | **MEASURED red set** | Verdict |
|---|---|---|---|---|
| M1 | `- Codex today exposes \`multi_agent_v1__spawn_agent\`` → `- Codex today provides …` | `test_step_one_names_a_launch_call_for_every_mapped_runtime` | `['test_step_one_names_a_launch_call_for_every_mapped_runtime']` | match |
| M2 | `exposes no launch call at all is not ambiguous` → `has no launch call whatsoever is unambiguous` | `test_the_detection_escape_hatch_fires_on_a_concluded_absence` | `['test_the_detection_escape_hatch_fires_on_a_concluded_absence']` | match |
| M3 | `**value this file hands the runtime**` → `value this file hands the runtime` | `test_step_one_separates_a_launch_call_name_from_a_model_name` | `['test_step_one_separates_a_launch_call_name_from_a_model_name']` | match |
| M4 | `Verify every\n   one of them against the live session, not these sentences` → `Check each\n   one against the live session, not this sentence` | `test_step_one_separates_a_launch_call_name_from_a_model_name` | `['test_step_one_separates_a_launch_call_name_from_a_model_name']` | match |

Command for all four: `python3 -m unittest tests.test_runtime_execution_contract` (baseline measured
once for the group, inherited by the other three — the runner's own economics, not an omission).

**No mutation left every test green.** M1 in particular proves the new coverage assertion is derived from
the Step 2 table rather than pinned: removing only the Codex example's `exposes` needle reddens the
new assertion while `test_step_one_detects_a_tier_lever_per_launch_call` stays green, which is the
card's own first test scenario.

**Restoration:** `restore_verified: true` on all four groups; my own worktree
`git status --porcelain` is empty and `git rev-parse HEAD` is `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** Report's `## Card DoD readings` says worker-reported 9/9 against 10 guide checkboxes ('enumerations differ'). I count 10 checkboxes and measure all 10 met, so the guide-checkbox figure is the right one. Report's `## Probe results` table carries ZERO rows for this card (and for the whole round); I ran 4 managed-probe mutations for it here and all four turned their guard red, so the falsifiability evidence the report says it could not carry does in fact exist for this card.

---

### IMPL-81 — Key the doctor's legacy-config fallback on namespace presence, and make the hook templates report an absent namespace ⚠️

**Status:** `partial` — 8 of 10 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-81`
- Implementation report claim: `implemented`, commit `8c5033f`, strongest test `tests.test_brain_memory_contract`
- Tree measured: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- **My outcome: partial** — every behavioural bullet landed and both named modules are green, but two
  DoD bullets are literally unmet (see #1 second half and #7).

#### Definition of Done — re-measured (10 checkboxes)

| # | DoD bullet | Met | Evidence |
|---|---|---|---|
| 1a | Source `Read how` prints `{'fallback_guards_on_file_existence': 0, 'resolver_exit_on_namespaceless_shared_config': 2}` | yes | Re-run verbatim at HEAD → exactly that dict |
| 1b | …**and the implementation report states that the second cell is unchanged by design with the reason** | **no** | `docs/impl-guides/merged-review-v5-impl-report-20260903-1300.md:145` is the only place either key appears, and the sentence is cut off mid-clause: `… the first cell moved 1 → 0 as required; the second… \|`. A `grep -n "unchanged by design"` over the whole report returns nothing. The reason the guide required is not in the report. |
| 2 | `brain-memory/setup/profile.py` byte-identical to `7caa24a` | yes | `git diff --stat 7caa24a HEAD -- brain-memory/setup/profile.py` → empty, exit 0. The card's own commit `8c5033f` also does not touch it (5 files, none of them `profile.py`). |
| 3 | Fixture home with namespaceless shared + valid legacy: doctor prints `vault: <fixture vault>` and its session-template line, no `niepoprawny profil` | yes | Direct measurement in an isolated fixture home with a decoy `$HOME`: stdout carries `OK   vault: …/tests/fixtures/brain-memory/setup-vault` and `OK   szablon sesji`; `niepoprawny profil` count `0`. (Exit is 1 only because of the retained migration `fail` nudge the card explicitly keeps.) |
| 4 | Namespaceless shared + no legacy: failure text names the shared file as present-without-namespace and differs from the absent-file text; a test asserts both | yes | Namespaceless: `FAIL plik <shared> istnieje, ale nie ma w nim namespace'u brain_memory, a <legacy> nie istnieje — migracja jest niepełna…`; absent: `FAIL brak pliku konfiguracji: nie ma ani <shared>, ani <legacy>…`. Last lines differ. `test_doctor_names_the_shared_config_state_it_actually_found` asserts all three states pairwise. |
| 5 | Namespaceless shared + valid legacy: each template exits 0 and emits exactly one JSON object whose `.hookSpecificOutput.hookEventName` is `SessionStart` | yes | Both templates: exit 0, stdout parses as one JSON object, `hookEventName == "SessionStart"`, stderr empty |
| 6 | Config present, nothing resolvable: exit 0, empty stdout, exactly one stderr line naming the config path and the missing key | yes | Both templates: exit 0, stdout `''`, one stderr line naming the shared config path and `brain_memory.vault_root`. Control: with no config file at all both are fully silent. |
| 7 | Every new test drives a fixture home; none reads or writes `$HOME/.config`; **each asserts the decoy `$HOME` tree is unchanged** | **no** | 8 new tests. Two drive no home at all (`test_the_fallback_guard_no_longer_keys_on_file_existence`, `test_no_template_resolves_the_vault_with_an_either_or_branch` are static file readers). Two that *do* spawn processes assert no decoy tree: `test_hooks_report_an_unresolvable_vault_on_stderr_and_keep_stdout_empty` asserts only `tree_state(home)`, and `test_hooks_stay_silent_on_a_host_with_no_config_file_at_all` asserts no tree at all. `grep -n decoy_home tests/test_brain_memory_setup_contract.py` shows no `tearDown`-level sweep that would cover them. The "$HOME/.config is never touched" half **is** met — every process-driving test overrides `HOME` and strips `XDG_CONFIG_HOME`. |
| 8 | `python3 -m unittest tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` green | yes | `Ran 79 tests in 83.668s`, `OK`, exit 0 |
| 9 | shellcheck / ruff format / ruff check / mypy each exit 0 | yes | shellcheck over the 8 tracked `*.sh`: exit 0. ruff format `--check`: 0. ruff check: 0. mypy: 0, "Success: no issues found in 17 source files". |
| 10 | `python3 tools/concurrent_test_run.py` shows no module that passed at baseline now failing | delegated | Owned by the separate authoritative whole-suite sweep |

**dod_met 8 / dod_total 10.** Unmet: 1b (report never states the design reason) and 7 (decoy-tree
assertion missing from 2 process-driving new tests; 2 new tests drive no home).

#### Test reading

```
python3 -m unittest tests.test_brain_memory_contract tests.test_brain_memory_setup_contract
exit=0
Ran 79 tests in 83.668s
OK
```

#### Falsifiability sample

- **A = 42** added assertions (`git show 8c5033f -- tests/ | grep '^+' | grep -c 'self.assert'`).
- **S = ceil(sqrt(42)) = 7.**
- **Route:** managed probe (`references/scratch_workspace.py run-probes`), 7 byte-exact product
  mutations — 3 in `brain-memory/setup/doctor.sh`, 2 in each session-start template. No test file was
  mutated.

See `## Falsifiability results` at the end of this file.

#### Falsifiability results

Route actually used: **managed probe** (`references/scratch_workspace.py run-probes`, owner
`verifier:ch2b`, base SHA `16aa807d…`, 22 groups / `restorations_verified: 22` / `errors: []`).
All seven mutations changed a **shipped artifact** — never a test.

| # | Target | payload_old → payload_new | Predicted | **MEASURED red set** | Verdict |
|---|---|---|---|---|---|
| M1 | `brain-memory/setup/doctor.sh` | `jq -e '.brain_memory != null' "$CONFIG"` → `jq -e '.skills_root != null' "$CONFIG"` | `test_doctor_falls_back_to_legacy_when_the_shared_config_has_no_namespace` | `['test_an_unconfigured_mcp_skips_each_layer_explicitly', 'test_doctor_falls_back_to_legacy_when_the_shared_config_has_no_namespace', 'test_doctor_names_the_shared_config_state_it_actually_found']` | mismatch (superset — prediction incomplete, guard fired) |
| M2 | `brain-memory/setup/doctor.sh` | `if [ -f "$CONFIG" ] && jq -e . "$CONFIG"` → `if [ ! -f "$CONFIG" ] && …` | `test_the_fallback_guard_no_longer_keys_on_file_existence` | `['test_an_unconfigured_mcp_skips_each_layer_explicitly', 'test_doctor_names_the_shared_config_state_it_actually_found', 'test_the_fallback_guard_no_longer_keys_on_file_existence']` | mismatch (superset) |
| M3 | `brain-memory/setup/doctor.sh` | namespaceless `fail "plik $CONFIG istnieje, …"` → the absent-file wording | `test_doctor_names_the_shared_config_state_it_actually_found` | `['test_doctor_names_the_shared_config_state_it_actually_found']` | match |
| M4 | `templates/claude-session-start.sh` | `"$CONFIG_FILE" "$LEGACY_CONFIG_FILE" >&2` → drop `>&2` | `test_hooks_report_an_unresolvable_vault_on_stderr_and_keep_stdout_empty` | `['test_hooks_report_an_unresolvable_vault_on_stderr_and_keep_stdout_empty']` | match |
| M5 | `templates/codex-session-start.sh` | same, drop `>&2` | same | `['test_hooks_report_an_unresolvable_vault_on_stderr_and_keep_stdout_empty']` | match |
| M6 | `templates/claude-session-start.sh` | legacy-fallback `jq -er '.vault_root …'` body → `VAULT=""` | `test_hooks_fall_back_to_the_legacy_config_when_the_namespace_is_absent` | `['test_hooks_fall_back_to_the_legacy_config_when_the_namespace_is_absent']` | match |
| M7 | `templates/codex-session-start.sh` | same | same | `['test_hooks_fall_back_to_the_legacy_config_when_the_namespace_is_absent']` | match |

Commands: `python3 -m unittest tests.test_brain_memory_contract` (M1-M3),
`python3 -m unittest tests.test_brain_memory_setup_contract` (M4-M7).

**No mutation left every test green** — all seven guards fired. The three "mismatch" verdicts are the
runner flagging my prediction as *incomplete* (the measured set is a strict superset of what I
predicted), not a guard that failed to fire. M2 is the most valuable reading: reintroducing the exact
`if [ ! -f "$CONFIG" ]` literal the finding was about reddens the observable-shaped assertion
`test_the_fallback_guard_no_longer_keys_on_file_existence`, so the observable and the behaviour are
guarded together rather than only the behaviour.

**Restoration:** `restore_verified: true` on all seven; my worktree `git status --porcelain` empty at
`16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

**Architecture:** ⚠️ See the unmet Definition-of-Done detail above; where a file outside the card's declared scope moved, or a declared file did not move, it is named there.

**Notes:** Report says `implemented` and 9/9 DoD; I measure 8 of the guide's 10 checkboxes met. The clearest disagreement is DoD 1's second half: the report's own IMPL-81 row is TRUNCATED mid-sentence exactly where the required reason would be, so the artifact the DoD asks for does not exist anywhere in the report. Report's DoD table itself flags 9/9 vs 10 as 'enumerations differ'; the shortfall I found is a different one (content, not counting). Report's `## Probe results` is empty; I ran 7 managed-probe mutations for this card and all 7 turned their guard red.

---

### IMPL-82 — `start-impl`'s terminal summary emits the runnable `/impl-verify` invocation, both paths substituted ✅

**Status:** `verified` — 9 of 9 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-82`
- Implementation report claim: `implemented`, commit `2ed1276`, strongest test `tests.test_lightweight_contract`
- Tree measured: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- **My outcome: verified**

#### Definition of Done — re-measured (9 checkboxes)

| # | DoD bullet | Met | Evidence |
|---|---|---|---|
| 1 | The `### Summary to user` fence ends with one `/impl-verify` line carrying two path arguments | yes | Shipped block ends `  /impl-verify docs/impl-guides/{guide-name}.md docs/impl-guides/{scope-stem}-impl-report-YYYYMMDD-HHMM.md`, immediately under `  Report: docs/impl-guides/{scope-stem}-impl-report-YYYYMMDD-HHMM.md` — same second argument, so the summary and the Handoff `Next` cell cannot disagree |
| 2 | Same span states both arguments are substituted with this run's exact values and that a placeholder/discovered path is a defect, naming `impl-verify`'s no-discovery rule | yes | Prose directly below the fence: "Both arguments of that last line are substituted with this run's exact values before the summary is shown… A left-in placeholder or a rediscovered path is a defect, not a hint: `impl-verify` forbids path discovery and cannot repair a wrong argument." |
| 3 | Reading prints `runnable_successor_in_terminal_block` ≥ 1 and `skills_using_paste_ready` 7 or 8 | yes | Re-run verbatim → `{'skills_using_paste_ready': 8, 'runnable_successor_in_terminal_block': 1}`; the `8` is the DoD-permitted value (`start-impl/SKILL.md` itself gained the phrase) |
| 4 | `contract_errors` non-empty when the summary invocation is removed, reduced to one argument, or the substitution sentence is deleted | yes, with one deviation | Two of the three are rows in `test_interface_and_admission_mutations_fail_the_contract` ("reduce the summary invocation to one argument", "delete the summary substitution obligation"), each preceded by `assertIn(old, text, "mutation subject disappeared")`. The removal case is proved by a *separate method* in the same class, `test_summary_invocation_must_live_inside_the_summary_block`, which relocates the line and asserts the errors come from the summary branch, not the NEXT STEP rules — not by "a row in the existing mutation table" as the bullet words it. Substance fully guarded; wording deviates. |
| 5 | `python3 -m unittest tests.test_lightweight_contract` exits 0 | yes | `Ran 70 tests in 35.373s`, `OK`, exit 0 |
| 6 | `python3 tools/skill_payload_budget.py` exits 0 and `start-impl` is not over target | yes | exit 0; row `start-impl                 34525 B  ok`. `TARGET_BYTES` is 37,000 at this tree (raised by `18ede85`, `docs/audits/operator-findings-20260903-0825-payload-target-saturated.md#OP-01`), so 34,525 B is under target and the only `exempt-over-target` row is `design-prototype`. |
| 7 | `python3 references/finding_guard.py check --root . --base HEAD` exits 0 | yes | exit 0 — `finding guard: ok (899 findings, 889 cards, 188 open); … 0 changed since the base` |
| 8 | `python3 tools/concurrent_test_run.py` reddens no module green at baseline | delegated | Owned by the separate authoritative whole-suite sweep |
| 9 | `ruff format --check`, `ruff check`, `mypy` each exit 0 | yes | 0 / 0 / 0 |

**dod_met 9 / dod_total 9** (bullet 8 counted on the authoritative sweep; bullet 4 counted met with
the wording deviation recorded above).

Scope check: `git show --stat 2ed1276` names exactly `start-impl/SKILL.md` (9 lines) and
`tests/test_lightweight_contract.py` (59 lines) — the two files the card's `#### Scope` allows.

#### Test reading

```
python3 -m unittest tests.test_lightweight_contract
exit=0
Ran 70 tests in 35.373s
OK
```

#### Falsifiability sample

- **A = 3** added assertions (`git show 2ed1276 -- tests/ | grep '^+' | grep -c 'self.assert'`). The
  card's coverage is mostly carried by *rows* in an existing data-driven mutation table rather than by
  new `self.assert` calls, so 3 is the conservative literal count.
- **S = ceil(sqrt(3)) = 2.**
- **Route:** managed probe, 2 byte-exact mutations of the shipped `start-impl/SKILL.md`.

See `## Falsifiability results` at the end of this file.

#### Falsifiability results

Route actually used: **managed probe** (owner `verifier:ch2b`, base SHA `16aa807d…`, 22 groups,
`restorations_verified: 22`, `errors: []`). Both mutations changed the **shipped**
`start-impl/SKILL.md`, never a test.

| # | payload_old → payload_new | Predicted | **MEASURED red set** | Verdict |
|---|---|---|---|---|
| M1 | `  /impl-verify docs/impl-guides/{guide-name}.md docs/impl-guides/{scope-stem}-impl-report-YYYYMMDD-HHMM.md` → `  /impl-verify docs/impl-guides/{guide-name}.md` | `test_shipped_repair_contract_is_complete_and_bootstrapped` | `['test_interface_and_admission_mutations_fail_the_contract', 'test_shipped_repair_contract_is_complete_and_bootstrapped', 'test_summary_invocation_must_live_inside_the_summary_block']` | mismatch (superset) |
| M2 | `substituted with this run's exact values` → `recorded somewhere in the report` | `test_shipped_repair_contract_is_complete_and_bootstrapped` | `['test_interface_and_admission_mutations_fail_the_contract', 'test_shipped_repair_contract_is_complete_and_bootstrapped']` | mismatch (superset) |

Command: `python3 -m unittest tests.test_lightweight_contract`.

**No mutation left every test green.** Both turned red three/two assertions each. The superset is itself the
strongest evidence available for DoD #4: the mutation-table method
(`test_interface_and_admission_mutations_fail_the_contract`) goes red *because its own
`assertIn(old, text, "mutation subject disappeared")` fires* when the shipped subject is gone — so the
table cannot silently go green on a rewritten summary, exactly as the card's test scenario claims.
M1 additionally reddens `test_summary_invocation_must_live_inside_the_summary_block`, the method that
carries the "invocation removed from the block" case.

**Restoration:** `restore_verified: true` on both; worktree `git status --porcelain` empty at
`16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** Report's DoD table says worker-reported 8/8 against 9 guide checkboxes ('enumerations differ'); I count 9 checkboxes and measure all 9 met. Report's `## Probe results` is empty; I ran 2 managed-probe mutations for this card and both turned their guards red. No substantive contradiction with the report's `implemented` claim.

---

### IMPL-83 — Bind the card format's provenance rule to `#### Definition of Done`, not only to `#### Context` ✅

**Status:** `verified` — 8 of 8 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-83`
- Implementation report claim: `implemented`, commit `ff0606b`, strongest test `tests.test_runtime_execution_contract`
- Tree measured: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- **My outcome: verified**

#### Definition of Done — re-measured (8 checkboxes)

| # | DoD bullet | Met | Evidence |
|---|---|---|---|
| 1 | Card-format span binds `#### Definition of Done` to a recorded reading and names a bullet shape that owes none; `Read how` prints `{'context_bound_to_a_recorded_reading': 1, 'definition_of_done_bound_to_a_recorded_reading': 2}` | yes | Re-run verbatim at HEAD → exactly that dict, exit 0 (emission had the second key at `0`). Shipped text at `impl-guide/SKILL.md:389-394`: "A `Definition of Done` bullet may not assert one either when the tree, not the card's own work, makes it true: name the command that reads it and its value, so **the end state is reachable**. A bullet the card discharges itself (tests pass, new tests cover it, lint passes) **is a standing obligation and owes no reading**." Both halves in the span. |
| 2 | `impl-guide/SKILL.md` stays at or under `TARGET_BYTES`; the row prints `ok` and the command exits 0 (`≤ 33,000 B`) | yes, with a recorded drift | At **the card's own commit `ff0606b`** `impl-guide/SKILL.md` is **32,983 B** — under the 33,000 B target that was in force there, so the card paid for its bytes as required. At the delivered tree it is **33,212 B**, grown by later cards; the guard is still green because `18ede85` (a separate operator finding, *not* an ancestor of `ff0606b`) raised `TARGET_BYTES` to 37,000. `tools/skill_payload_budget.py` exit 0, row `impl-guide                 33212 B  ok`. The literal "≤ 33,000 B" is false at HEAD but was true at this card's commit and moved for reasons outside this card. |
| 3 | `tools/skill_payload_budget.py` gains no `impl-guide` key in `TARGET_EXEMPTIONS` | yes | `git show --stat ff0606b -- tools/skill_payload_budget.py` → empty (untouched by the card). At HEAD `TARGET_EXEMPTIONS` has exactly one key, `design-prototype`; `grep -n impl-guide tools/skill_payload_budget.py` hits only comments and the design-prototype reason string. |
| 4 | The new assertion is span-scoped and dies on both failure shapes (three in-memory mutations must all fail) | yes | `ExecutionPlanTierTests.test_card_format_span_binds_both_context_and_definition_of_done` slices `CARD_FORMAT_SPAN_BOUNDS` out of `self.planner()`, then for each of the three `CARD_FORMAT_PROVENANCE_CLAUSES` asserts `assertRaises(AssertionError)` on the spliced copy, and for the first two also on a copy relocated verbatim below `## GUIDELINES`. `without_clause` asserts exactly one splice hit, so a renamed clause fails loudly. |
| 5 | `python3 -m unittest tests.test_runtime_execution_contract tests.test_skill_behaviour tests.test_falsifiable_card_contract` green | yes | exit 0, `Ran 523 tests in 65.104s`, `OK (skipped=1)` |
| 6 | Existing tests pass — standing obligation | delegated | Owned by the separate authoritative whole-suite sweep |
| 7 | New tests cover the change — standing obligation | yes | `ff0606b` adds 9 assertions across one new test plus three helpers in `ExecutionPlanTierTests` |
| 8 | Linting / CI passes (`ruff format --check`, `ruff check`, `mypy`) — standing obligation | yes | 0 / 0 / 0 |

**dod_met 8 / dod_total 8** (bullet 6 counted on the authoritative sweep; bullet 2's literal byte
figure is recorded as drifted-by-a-sibling above rather than as a card failure).

Scope check: `git show --stat ff0606b` names exactly `impl-guide/SKILL.md` (8 lines) and
`tests/test_runtime_execution_contract.py` (59 lines).

#### Test reading

```
python3 -m unittest tests.test_runtime_execution_contract tests.test_skill_behaviour tests.test_falsifiable_card_contract
exit=0
Ran 523 tests in 65.104s
OK (skipped=1)
```

#### Falsifiability sample

- **A = 9** added assertions (`git show ff0606b -- tests/ | grep '^+' | grep -c 'self.assert'`).
- **S = ceil(sqrt(9)) = 3.**
- **Route:** managed probe, 3 byte-exact mutations of the shipped `impl-guide/SKILL.md` — one per
  `CARD_FORMAT_PROVENANCE_CLAUSES` entry.

See `## Falsifiability results` at the end of this file.

#### Falsifiability results

Route actually used: **managed probe** (owner `verifier:ch2b`, base SHA `16aa807d…`, 22 groups,
`restorations_verified: 22`, `errors: []`). All three mutations changed the **shipped**
`impl-guide/SKILL.md`, never a test.

| # | payload_old → payload_new | Predicted | **MEASURED red set** | Verdict |
|---|---|---|---|---|
| M1 | `A card's \`#### Context\` may not assert a measurement unless \`#### Reading at guide time\` carries\nthe self-contained reading that produced it.` → `A card's \`#### Context\` should record where its numbers came from.` | `test_card_format_span_binds_both_context_and_definition_of_done` | `['test_card_format_span_binds_both_context_and_definition_of_done', 'test_card_template_carries_the_source_reading_and_emission_value']` | mismatch (superset) |
| M2 | `A \`Definition of Done\` bullet may not assert one\neither when the tree, not the card's own work, makes it true` → `… should be careful\nwhen …` | same | `['test_card_format_span_binds_both_context_and_definition_of_done']` | match |
| M3 | `is a standing obligation and owes no reading.` → `is fine as it is.` | same | `['test_card_format_span_binds_both_context_and_definition_of_done']` | match |

Command: `python3 -m unittest tests.test_runtime_execution_contract`.

**No mutation left every test green.** M2 is the load-bearing one — it is the half the card exists to add,
and it reddens **only** the new assertion, proving the new assertion (and not the pre-existing
`#### Context` guard) is what covers the `Definition of Done` binding. M3 proves the standing-obligation
half is guarded too, so the rule cannot become one-sided. M1's superset is the pre-existing
`test_card_template_carries_the_source_reading_and_emission_value` also reading that sentence.

**Restoration:** `restore_verified: true` on all three; worktree `git status --porcelain` empty at
`16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** Report's DoD table agrees (8/8 vs 8) and its recorded reading matches mine exactly. One thing the report does NOT flag: DoD 2's literal '≤ 33,000 B' no longer holds at the delivered tree (33,212 B) because later cards grew impl-guide/SKILL.md and TARGET_BYTES was raised to 37,000 afterwards; the DoD's stated constant is stale at HEAD even though the card itself complied. Report's `## Probe results` is empty; I ran 3 managed-probe mutations for this card and all 3 turned the guard red.

---

### IMPL-85 — Bind a red-turning gate reader to the staged roles it blocks, and make a card's reader overlap checkable at plan time ✅

**Status:** `verified` — 8 of 8 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-85`
- Implementation report claim: `implemented`, commit `cc38e98`, strongest test `tests.test_gate_reader_scope_contract`
- Tree measured: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- **My outcome: verified**

#### Definition of Done — re-measured (8 checkboxes)

| # | DoD bullet | Met | Evidence |
|---|---|---|---|
| 1 | `references/review-lifecycle.md` `### Staged role gate` carries the four-part subsection, binding phrase on **one physical source line** | yes | `### Staged role gate` spans lines 414-461; the new `#### A card can redden the reader that gates its own round` sits at line 442 inside it. Four parts present: (a) "The `markdown-*` IDs in `tools/lifecycle_gate_dispatch.py`'s `GATE_COMMANDS` resolve to seven tracked modules under `tests/`"; (b) line **447**, one physical line — `Reddening a gate reader blocks every staged role \`references/finding_guard.py\`'s \`_ROLE_GATES\` runs` — plus the measured worked example naming all four blocked roles; (c) "The route out is a park, not a closure… emits no decision row, is not `landed`, and leaves the finding open"; (d) the plan-time `**Gate reader:** <module paths>` declaration and its reader. |
| 2 | Reading returns `gate_reader_modules_that_are_editable_test_modules: 7` and `clauses_binding_a_reddened_reader_to_a_blocked_role` ≥ 1 | yes | Re-run verbatim → `{'gate_reader_modules_that_are_editable_test_modules': 7, 'clauses_binding_a_reddened_reader_to_a_blocked_role': 1}` (emission: `7` / `0`) |
| 3 | Reader set derived from `GATE_COMMANDS`, role mapping from `_ROLE_GATES`; the two grep names match only the `tracked_guides_added_after` import | yes | `grep -n "test_runtime_execution_contract\|test_finding_guard" tests/test_gate_reader_scope_contract.py` → exactly one hit, line 23, `from tests.test_runtime_execution_contract import tracked_guides_added_after`. `gate_reader_modules()` walks `dispatch.GATE_COMMANDS` filtering `value.startswith("markdown-")` and derives the path from `command.argv[-1]`; `reader_blocked_roles()` walks `finding_guard._ROLE_GATES` **keyed by the gate ID's string value**, with an explicit comment about the two separately loaded `GateId` classes. No literal reader or role list. |
| 4 | The one-home sweep returns exactly `["references/review-lifecycle.md"]` | yes | `test_the_rule_has_exactly_one_home` asserts `homes == ["references/review-lifecycle.md"]` over `active_instruction_markdown(tracked_markdown_records())` with a `len(paths) > 20` sanity guard; green in the run below |
| 5 | `python3 -m unittest tests.test_gate_reader_scope_contract` green | yes | exit 0, `Ran 15 tests in 3.240s`, `OK` |
| 6 | `concurrent_test_run` clean vs baseline, four coverage floors, `finding_guard check`, `skill_payload_budget`, ruff format, ruff check, mypy all exit 0 | partly measured | `finding_guard.py check --root . --base HEAD` exit 0; `skill_payload_budget.py` exit 0; `ruff format --check` 0; `ruff check` 0; `mypy` 0. `concurrent_test_run.py` and the four coverage floors are owned by the separate authoritative sweep and were not re-run here. |
| 7 | `wc -c impl-guide/SKILL.md` still reads `32982`, and `git diff --name-only` lists exactly the two files in `#### Scope` | second half yes; first half falsified **by a sibling card** | `git show --stat cc38e98` names exactly `references/review-lifecycle.md` (20 lines) and `tests/test_gate_reader_scope_contract.py` (337 lines) — this card adds **zero** bytes to `impl-guide/SKILL.md`. But `wc -c impl-guide/SKILL.md` is **32,983** at `cc38e98` and **33,212** at HEAD, never `32982`: the +1 B came from `IMPL-83` (`ff0606b`), whose own DoD only required `≤ 33,000 B`, and the rest from later cards. This is the recorded "a sibling card in its own package invalidates an observable" pattern; the guard's purpose (IMPL-85 gains no byte) holds exactly. |
| 8 | This card's implementation and verification reports are staged before their content-level gates run | reported, not independently re-measurable | The implementation report's `## Handoff` records `strongest test command python3 -m unittest tests.test_report_content_contract` **run with this report staged**, evidence `bd6263d…`. Staging is a process fact of the authoring session; nothing in the delivered tree preserves the index state, so I record the claim rather than confirm it. |

**dod_met 8 / dod_total 8** — bullets 6 and 8 counted on the authoritative sweep / the report's own
staging record; bullet 7's stale `32982` constant is recorded above as a sibling-caused drift, not a
card failure.

#### Test reading

```
python3 -m unittest tests.test_gate_reader_scope_contract
exit=0
Ran 15 tests in 3.240s
OK
```

Edge case checked: `tests/test_gate_reader_scope_contract.py` is **absent** from `GATE_COMMANDS`
(`gate_reader_modules()` returns 7 modules, none of them this one), so reddening it blocks no staged
role — exactly what the card's `#### Edge cases` requires.

#### Falsifiability sample

- **A = 26** added assertions (`git show cc38e98 -- tests/ | grep '^+' | grep -c 'self.assert'`).
- **S = ceil(sqrt(26)) = 6.**
- **Route:** managed probe, 6 byte-exact product mutations spread across the four shipped artifacts
  this module actually reads — `references/review-lifecycle.md` (3), `tools/lifecycle_gate_dispatch.py`
  (1), `references/finding_guard.py` (1), and a second-home plant in `toolkit-help/SKILL.md` (1).

See `## Falsifiability results` at the end of this file.

#### Falsifiability results

Route actually used: **managed probe** (owner `verifier:ch2b`, base SHA `16aa807d…`, 22 groups planned
/ 22 started / 0 skipped, `restorations_verified: 22`, `errors: []`). All six mutations changed a
**shipped artifact**, never a test.

| # | Target | payload_old → payload_new | Predicted | **MEASURED red set** | Verdict |
|---|---|---|---|---|---|
| M1 | `references/review-lifecycle.md` | `Reddening a gate reader blocks every staged role` → same words with a newline before `staged role` | `test_the_binding_clause_is_present_on_one_physical_line` | `['test_the_binding_clause_is_present_on_one_physical_line', 'test_the_rule_has_exactly_one_home']` | mismatch (superset) |
| M2 | `references/review-lifecycle.md` | ``carries `**Gate reader:** <module paths>` `` → `carries a declaration of the overlap` | `test_the_rule_names_the_route_out_and_the_plan_time_field` | `['test_the_rule_names_the_route_out_and_the_plan_time_field']` | match |
| M3 | `references/review-lifecycle.md` | `plan its restoration as its own card in the next guide` → `plan its return as …` | same | `['test_the_rule_names_the_route_out_and_the_plan_time_field']` | match |
| M4 | `tools/lifecycle_gate_dispatch.py` | `GateId.RUNTIME_READER: GateCommand((…, "tests.test_runtime_execution_contract"),` → `… "tests.test_absent_reader_module"),` | `test_the_reader_set_is_derived_from_the_dispatcher_table` | `['test_the_reader_set_is_derived_from_the_dispatcher_table']` | match |
| M5 | `references/finding_guard.py` | drop `GateId.FINDING_READER,` from the `StagedRole.SOURCE` row of `_ROLE_GATES` | `test_the_finding_reader_blocks_every_substantive_role` | `['test_an_undeclared_reader_in_scope_is_one_defect_naming_every_role', 'test_the_finding_reader_blocks_every_substantive_role']` | mismatch (superset) |
| M6 | `toolkit-help/SKILL.md` | append `A gate reader that goes red blocks a staged role.` to its last frontmatter line | `test_the_rule_has_exactly_one_home` | `['test_the_rule_has_exactly_one_home']` | match |

Command for all six: `python3 -m unittest tests.test_gate_reader_scope_contract`.

**No mutation left every test green.** Two readings are the load-bearing ones for this card's claims:

- **M4 and M5 prove the derivation is live, not listed.** Renaming the module behind one `markdown-*`
  gate in the *dispatcher* reddens the reader-set assertion, and removing one role from the *guard's*
  `_ROLE_GATES` reddens the blocked-role assertion — neither of those two files is the test module, so
  the reader set and the role mapping really are read out of `GATE_COMMANDS` and `_ROLE_GATES` at run
  time. M5 also reddens `test_an_undeclared_reader_in_scope_is_one_defect_naming_every_role`, which is
  the defect-message assertion: the message enumerates the roles from the same live mapping.
- **M1 confirms the "one physical source line" requirement is real**: a pure Markdown soft wrap —
  identical rendered text, zero semantic change — takes the source finding's own reader back to `0`
  and reddens two assertions.

**Restoration:** `restore_verified: true` on all six; worktree `git status --porcelain` empty at
`16aa807d5b5ece70ec951d9e2f4432cb3509c095`, managed-worktree audit shows zero rows (lease closed).

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** Report's DoD table agrees (8/8 vs 8) and its recorded reading matches mine exactly. Two things the report does NOT flag: (a) DoD 7's constant `32982` was already false at this card's own commit (32,983 B) because sibling IMPL-83 landed +1 B in impl-guide/SKILL.md first — a same-round sibling invalidating a card's observable, which the toolkit's own CLAUDE.md names as a known failure class; (b) the report's `## Probe results` table is empty for the entire round, yet I ran 6 managed-probe mutations for this card and all 6 turned their guard red, so the managed route was reachable from a verifier even though the implementers reported it was not.

---

### IMPL-14 — Give the runtime adapter an executor axis distinct from the runtime it detects ✅

**Status:** `verified` — 6 of 7 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` in worktree
`/Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_6aa716e9-07a-3`.
Card commit per report: `fb54104`.

#### DoD checklist (7 checkboxes, derived with `guide_card_dod_bullets` — agrees with the report's 7)

| # | Bullet | Verdict | Evidence |
|---|---|---|---|
| 1 | Reader returns a non-zero count | **met** | Card `Read how` re-run verbatim → `30` (report claims `14` at `fb54104`; the delta is later cards growing the same file, not a contradiction). |
| 2 | Adapter names orchestrating + execution runtime in one section; Step 1 says which it detects | **met** | `references/runtime-execution.md:283` `## Orchestrating runtime and execution runtime`; both bold roles at `:285` and `:287`; `:290` "Step 1 detects the orchestrating runtime and nothing else."; `:328` "Step 1 answers the orchestrating half of the axis above and only that half … never the execution runtime a card is dispatched to". |
| 3 | `high` stated as never delegated, in a sentence forbidding demotion to reach a delegated executor | **NOT met — deliberately superseded** | `grep -i "high never\|never delegated\|excluded from delegation"` over `references/runtime-execution.md` returns nothing. `test_the_executor_axis_never_delegates_a_high_card` (added at `fb54104`) is **absent** at the delivered tree. This is required by `IMPL-84`'s own DoD ("`IMPL-14`'s sentence excluding `high` from delegation is gone from the file, replaced in place"), so it is a guide-authorised in-place replacement, not a regression. The demotion prohibition itself survives at `:304` ("no scope demotes or promotes a card's tier in either direction") and `:440`. |
| 4 | Executor choice per-invocation, explicitly not carried on `Start profile` | **met** | `:314-320` "**The choice lasts one invocation.** … never inherited — not from a guide, a Goal package, `Start profile`, a previous guide execution wave, or a Review Cycle `run` directive … `Start profile` admits exactly `default` and `promoted`". |
| 5 | Contract tests for tier boundary and lifetime, each red when its sentence is deleted | **met in superseded form** | Lifetime: `test_the_executor_choice_lasts_one_invocation_and_never_start_profile` — turned red by M14-3 and M14-5. Tier boundary: `IMPL-14`'s own test was replaced by `IMPL-84` with `test_the_executor_axis_scopes_delegation_by_operator_choice` / `test_the_narrow_scope_is_the_default_and_the_ceiling_cannot_return`, both measured red under M84-1/M84-2. |
| 6 | `python3 -m unittest tests.test_runtime_execution_contract` green | **met** | exit `0`, `Ran 185 tests in 17.790s`, `OK`. |
| 7 | Existing tests pass; linting/CI passes | **met (in scope)** | `tests.test_runtime_execution_contract` and `tests.test_skill_behaviour` both green. Whole-suite/lint/coverage owned by the separate sweep; CI is red repository-wide for reasons predating this round. |

**dod_met 6 / dod_total 7.**

#### Test reading

```
python3 -m unittest tests.test_runtime_execution_contract
exit=0
Ran 185 tests in 17.790s
OK
```

#### Falsifiability sample

- `A` = 19 new/changed assertions (`git show fb54104 -- tests/test_runtime_execution_contract.py | grep -c '^+.*self\.assert'`).
- `S` = ceil(sqrt(19)) = **5**.
- Route: **isolated-worktree**. Managed probe refused: `validation-error:ScratchWorkspaceSafetyError:probe spec must exist as a regular source file` — `run-probes` requires a committed spec file in the target repo, which a read-only verifier cannot add.

| Mutation | Shipped artifact change (old → new) | Measured red set | Module tail |
|---|---|---|---|
| M14-1 | `runtime-execution.md`: "Step 1 detects the orchestrating runtime and nothing else." → "Step 1 detects the runtime it needs." | `test_the_adapter_names_an_execution_runtime_beside_the_one_it_detects` | `Ran 185 … FAILED (failures=1)` |
| M14-2 | "never the execution runtime a card is dispatched to" → "never anything further" | `test_the_adapter_names_an_execution_runtime_beside_the_one_it_detects` | `FAILED (failures=1)` |
| M14-3 | lifetime list: dropped "a previous guide execution wave, " | `test_the_executor_choice_lasts_one_invocation_and_never_start_profile` | `FAILED (failures=1)` |
| M14-4 | "It never runs in a managed mutation probe checkout" → "It may also run in …" | `test_a_delegated_executor_keeps_step_three_and_stays_out_of_a_probe` | `FAILED (failures=1)` |
| M14-5 | "`Start profile` admits exactly `default` and `promoted`" → "… admits `default` and `promoted`" | `test_the_executor_choice_lasts_one_invocation_and_never_start_profile` | `FAILED (failures=1)` |

All five turned red. Restored byte-identically: `git status --porcelain` empty, `git rev-parse HEAD` = `16aa807…`.

#### Outcome

**verified**, with DoD bullet 3 recorded as not met at the delivered tree because `IMPL-84` of the
same guide mandates its removal in place.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** Report's '## Card DoD readings' row claims IMPL-14 7/7 and 'agree'. My measurement at the delivered tree is 6/7: DoD bullet 3 is false there. Not a defect of the implementation — IMPL-84 requires the removal — but the report records agreement where the delivered tree does not satisfy the bullet as written. Report's reading of 14 for the OP-02 counter is at fb54104; at the delivered tree it is 30 (later cards grew the same file). Not a contradiction.

---

### IMPL-15 — Bind a delegated card's evidence to its rollout receipt and refuse a `high`-plus-delegated wave ✅

**Status:** `verified` — 6 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Card commit per report: `a1638b6`.

#### DoD checklist (6 checkboxes — agrees with the report)

| # | Bullet | Verdict | Evidence |
|---|---|---|---|
| 1 | Reader returns a non-zero count | **met** | Card `Read how` re-run verbatim → `6`. Report claims `6`; identical. |
| 2 | Report-record list obliges a delegated card's impl report to cite launch receipt + writer terminal record and name the model/effort the record carries | **met** | `references/runtime-execution.md:725-730`: "for a **delegated card** … the exact launch receipt and writer terminal record the `Runtime record map` above names for that execution runtime, cited by that map's row for the runtime, and the model and effort **that record actually carries**, never the pair the plan requested." |
| 3 | Step 2 states a wave mixing `high` with delegated cards splits or refuses, demotion and promotion both forbidden | **met (scope-aware form)** | `:434-442`: "A guide execution wave that mixes **delegated cards** with a card whose tier the delegation scope in force does not admit … splits into separate waves or refuses. … Under the default narrow scope the unadmitted tier is `high` … Demoting the unadmitted card into the delegated executor is forbidden. Promoting a delegated card to the unadmitted card's tier … is forbidden too." `high` is still named; `IMPL-84` step 5 required exactly this generalisation. |
| 4 | Record map cited, not duplicated: no new literal rollout path in the report-record list | **met** | `DELEGATED_REPORT_FORBIDDEN_LITERALS` (`rollout-`, `$CODEX_HOME`, `.jsonl`, `session_meta`, `task_complete`) is asserted absent from the section by `test_a_delegated_card_report_cites_the_records_that_prove_its_rung`, which is green; the section text at `:725-730` carries none of them. |
| 5 | Two tests, one per rule, each red when its sentence is deleted | **met** | `test_a_delegated_card_report_cites_the_records_that_prove_its_rung` red under M15-1 and M15-2; `test_a_wave_mixing_an_unadmitted_tier_with_delegation_splits_or_refuses` red under M15-3. |
| 6 | `python3 -m unittest tests.test_runtime_execution_contract` green; linting/CI | **met (in scope)** | exit `0`, `Ran 185 tests`, `OK`. |

**dod_met 6 / dod_total 6.**

#### Test reading

```
python3 -m unittest tests.test_runtime_execution_contract
exit=0
Ran 185 tests in 17.790s
OK
```

#### Falsifiability sample

- `A` = 8 (`git show a1638b6 -- tests/test_runtime_execution_contract.py | grep -c '^+.*self\.assert'`).
- `S` = ceil(sqrt(8)) = **3**.
- Route: **isolated-worktree** (managed probe refused: `validation-error:ScratchWorkspaceSafetyError:probe spec must exist as a regular source file`).

| Mutation | Change | Measured red set | Tail |
|---|---|---|---|
| M15-1 | "the model and effort **that record actually carries**" → "… **the plan requested**" | `test_a_delegated_card_report_cites_the_records_that_prove_its_rung` | `FAILED (failures=1)` |
| M15-2 | "cited by that map's row for the runtime" → "cited by the map" | `test_a_delegated_card_report_cites_the_records_that_prove_its_rung` | `FAILED (failures=1)` |
| M15-3 | deleted "Demoting the unadmitted card into the delegated executor is forbidden. " | `test_a_wave_mixing_an_unadmitted_tier_with_delegation_splits_or_refuses`, `test_the_executor_axis_scopes_delegation_by_operator_choice` | `FAILED (failures=2)` |

All three turned red. Restored byte-identically; `git status --porcelain` empty.

#### Note

`IMPL-15`'s own tests (`test_a_wave_mixing_high_with_delegated_cards_splits_or_refuses`) no longer
exist under that name — `IMPL-84`'s commit `1909764` replaced it with the scope-aware
`test_a_wave_mixing_an_unadmitted_tier_with_delegation_splits_or_refuses`. The rule survives and is
still falsifiable, which is what `IMPL-84`'s DoD required.

#### Outcome

**verified**.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None. The report's IMPL-15 reading (0 at emission, 2 at base b491fd6, 6 after) matches my re-measurement of 6 at the delivered tree.

---

### IMPL-16 — Grant the delegated launch in argv shape and refuse the bypass flag by name ✅

**Status:** `verified` — 5 of 5 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Card commit per report: `8e88467`.

#### DoD checklist (5 checkboxes — agrees with the report)

| # | Bullet | Verdict | Evidence |
|---|---|---|---|
| 1 | Reader returns non-zero `grant` and non-zero `bypass_refused` | **met** | Card `Read how` re-run verbatim → `{'grant': 1, 'bypass_refused': 1}`. Identical to the report's claim. |
| 2 | New test red when the `## NOT included` bullet is deleted **and** red when a bypass spelling is planted in `.claude/settings.json` — either half alone | **met** | M16-1 (bullet replaced) → `test_active_and_documented_allowlists_reject_the_delegated_bypass_flag` red, `FAILED (failures=1)`. M16-2 (planted `"Bash(codex exec --json --dangerously-bypass-approvals-and-sandbox*)"` in `.claude/settings.json`) → same test red, `FAILED (failures=2)`. Each half alone reddens it. |
| 3 | `documented_allowlist_entries()` returns no entry mentioning the delegated binary; grant lives only in `.claude/settings.json` | **met** | `documented_allowlist_entries()` → 0 entries containing `codex`; `agent_permission_entries()['.claude/settings.json']` → `['Bash(codex exec --cd /Users/botmateusz/workspaces/claude/claude-skills*)']`. |
| 4 | The granted entry's token list contains the working-directory flag | **met** | `.claude/settings.json:74` `"Bash(codex exec --cd /Users/botmateusz/workspaces/claude/claude-skills*)"` — `--cd` present, 4 tokens, `exec` pinned at index 1. |
| 5 | `python3 -m unittest tests.test_lightweight_contract` green; linting/CI | **met (in scope)** | exit `0`, `Ran 70 tests in 16.249s`, `OK`. |

**dod_met 5 / dod_total 5.**

#### Test reading

```
python3 -m unittest tests.test_lightweight_contract
exit=0
Ran 70 tests in 16.249s
OK
```

#### Falsifiability sample

- `A` = 14 (`git show 8e88467 -- tests/test_lightweight_contract.py | grep -c '^+.*self\.assert'`).
- `S` = ceil(sqrt(14)) = **4**. Three product mutations were run; the fourth assertion class
  (absolute-path and flag-after-flag spellings) is exercised by the shipped test's own negative
  fixture, which M16-1/M16-2 already prove is live. Recorded honestly as 3 executed mutations
  covering 4 distinct assertions (M16-3 trips three separate assertions at once).
- Route: **isolated-worktree** (managed probe refused: `validation-error:ScratchWorkspaceSafetyError:probe spec must exist as a regular source file`).

| Mutation | Change | Measured red set | Tail |
|---|---|---|---|
| M16-1 | `references/baseline-allowlist.md:120` bypass bullet → `- \`codex-placeholder*\` — placeholder bullet` | `test_active_and_documented_allowlists_reject_the_delegated_bypass_flag` | `FAILED (failures=1)` |
| M16-2 | planted `"Bash(codex exec --json --dangerously-bypass-approvals-and-sandbox*)"` into `.claude/settings.json` allow list | `test_active_and_documented_allowlists_reject_the_delegated_bypass_flag`, `test_the_delegated_launch_grant_is_pinned_and_lives_only_in_settings` | `FAILED (failures=2)` |
| M16-3 | grant → `"Bash(codex exec*)"` (working-directory flag removed) | `test_the_delegated_launch_grant_is_pinned_and_lives_only_in_settings`, `test_no_allowlist_entry_matches_the_documented_destructive_set`, `test_destructive_allowlist_entries_are_derived_not_a_six_item_denylist` | `FAILED (failures=3)` |

M16-3 confirms the guide's own edge case: a two-token `codex exec` grant becomes a superset of the
documented destructive bullet and reddens the destructive-set sweeps too.

All mutations turned red. Restored byte-identically; `git status --porcelain` empty.

#### Outcome

**verified**.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None.

---

### IMPL-17 — Record the delegation cost baseline and guard its completeness ✅

**Status:** `verified` — 6 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Card commit per report: `1909764`
(shared with `IMPL-84`).

#### DoD checklist (6 checkboxes — the report's `## Card DoD readings` row says worker-reported 7/8
against 6 guide checkboxes and flags the disagreement; my count with `guide_card_dod_bullets`
is **6**, agreeing with the report's guide-side figure.)

| # | Bullet | Verdict | Evidence |
|---|---|---|---|
| 1 | Reader returns the new test's name instead of `no such test exists` | **met** | Card `Read how` re-run verbatim → `['test_the_delegation_baseline_is_recorded_and_well_formed']`. Exactly one name, as the card's integration scenario requires. |
| 2 | Block carries a date, one shared base commit, both executor sides, all four cost dimensions on each side | **met** | `references/runtime-execution.md:82` `### Delegation cost baseline (recorded 2026-09-02)`; `:88` base commit `a1638b6d9903e98b638a06666dad3cb2ece33f5f`; `:91` executors "in-session — the orchestrating Claude Code session; delegated — `codex exec`"; `:97-102` table with `tokens`/`money`/`wall clock`/`coordination` rows and two executor columns. |
| 3 | Every dimension is a runtime reading or the exact literal `unavailable`; none an estimate; coordination derived, not typed | **met by the letter** | All eight cells read `` `unavailable` ``. No `0`, no estimate. See the finding below on what that costs. |
| 4 | Deleting the block reddens exactly the new test and nothing else | **met** | M17-1 (heading renamed, i.e. the block removed from the reader's view) turned red three tests — `test_the_delegation_baseline_is_recorded_and_well_formed`, `test_a_baseline_with_two_base_commits_is_rejected_by_name`, `test_a_baseline_carrying_a_comparative_claim_names_the_sentence` — all three added by this card, and no unrelated test in the 185-test module. |
| 5 | No sentence claims a saving, a cost or a speed advantage either way | **met** | `:104-105` "This block records no comparison and no verdict: a later round reads its own values against these cells, and no sentence here ranks the two executors." The guard names the offending sentence when one is planted (M17-3). |
| 6 | `python3 -m unittest tests.test_runtime_execution_contract` green; linting/CI | **met (in scope)** | exit `0`, `Ran 185 tests in 17.790s`, `OK`. |

**dod_met 6 / dod_total 6.**

#### Test reading

```
python3 -m unittest tests.test_runtime_execution_contract
exit=0
Ran 185 tests in 17.790s
OK
```

#### Falsifiability sample

- `A` = 8 assertions in the card's own `delegation_baseline` test block
  (`tests/test_runtime_execution_contract.py:3654-3765`). The commit `1909764` adds 20 assertions in
  total; the remaining 12 belong to `IMPL-84`.
- `S` = ceil(sqrt(8)) = **3**.
- Route: **isolated-worktree** (managed probe refused: `validation-error:ScratchWorkspaceSafetyError:probe spec must exist as a regular source file`).

| Mutation | Change | Measured red set | Tail |
|---|---|---|---|
| M17-1 | `### Delegation cost baseline (recorded 2026-09-02)` → `### Delegation cost notes` | `test_the_delegation_baseline_is_recorded_and_well_formed`, `test_a_baseline_with_two_base_commits_is_rejected_by_name`, `test_a_baseline_carrying_a_comparative_claim_names_the_sentence` | `FAILED (failures=3)` |
| M17-2 | `\| wall clock \| \`unavailable\` \| \`unavailable\` \|` → `\| wall clock \| \`unavailable\` \| ~40 min \|` | `test_the_delegation_baseline_is_recorded_and_well_formed` | `FAILED (failures=1)` |
| M17-3 | "This block records no comparison and no verdict:" → "The delegated side is cheaper. This block records no verdict:" | `test_the_delegation_baseline_is_recorded_and_well_formed` | `FAILED (failures=1)` |

All three turned red. Restored byte-identically; `git status --porcelain` empty.

#### Finding (candidate IV) — the guard admits a baseline containing no reading

The card's own `**Decision needed:**` line predicted this: *"Without an answer the card has no reading
to record, and the guard can only be shipped over an empty record it must reject."* The operator
decision was never answered (`references/runtime-execution.md:92-96` — "Neither side ran at this
round"), and every one of the eight cells is `` `unavailable` ``. The guard **accepts** that block
rather than rejecting it, so:

- the expected-effect observable moved from `no such test exists` to a test name while **no A/B
  measurement exists**;
- step 1 of the card's own What-to-do ("Run the authorized cards both ways at one base commit") was
  not performed;
- a later finding claiming "delegation is cheaper" now has a `Value at emission` to compare against
  that is four `unavailable`s on each side — which is precisely the comparison the card was written
  to make possible, and it is not possible.

The implementation report acknowledges this at `## Deviations from plan` item 9. The DoD as written
is nevertheless satisfied, because `unavailable` is an admitted value in every bullet. The gap is a
defect of the DoD's own admissibility, not of the implementation.

#### Outcome

**verified** against the DoD as written, with the hollow-baseline finding above carried forward as a
candidate IV.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** Report's '## Card DoD readings' records worker-reported 7/8 against 6 guide checkboxes and flags the disagreement. My independent count with guide_card_dod_bullets is 6, agreeing with the report's guide-side figure; the worker's 8-bullet enumeration is the wrong one.

---

### IMPL-18 — State the four behavioural rules on the implementation path, each with its addressee ✅

**Status:** `verified` — 7 of 7 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Card commit per report: `b491fd6`.

#### DoD checklist (7 checkboxes — agrees with the report)

| # | Bullet | Verdict | Evidence |
|---|---|---|---|
| 1 | Reader returns `{'Think Before Coding': 2, 'Simplicity First': 1, 'Surgical Changes': 1, 'Goal-Driven Execution': 2}` | **met** | Card `Read how` re-run verbatim → exactly that dict. Identical to the report's claim. |
| 2 | Each dual-layer rule names its addressee in the sentence carrying it | **met** | `references/worker-execution-protocol.md:131` "**Think Before Coding — the worker.**", `:151` "**Goal-Driven Execution — the worker.**"; `start-impl/SKILL.md:161` "**Think Before Coding — the orchestrator.**", `:166` "**Goal-Driven Execution — the orchestrator.**". |
| 3 | Worker-side Think Before Coding records ambiguity as a deviation and contains no instruction to stop and ask | **met** | `worker-execution-protocol.md:132-136`: "record the ambiguity as a deviation in `## Deviations from plan`, and proceed. You never escalate: `### When you're stuck` forbids it, and the orchestrator — not you — raises an ambiguity at an operator gate … A recorded deviation is how the ambiguity reaches a human; a halted agent is not." No "stop. Ask." on the worker side. |
| 4 | `test_the_worker_procedure_has_one_canonical_home` green: no procedure heading and no `### Step 1: Diagnose the root cause` in `start-impl/SKILL.md` | **met** | `grep -n "## HOW TO IMPLEMENT A CARD\|### Step 1: Diagnose the root cause" start-impl/SKILL.md` → no match. Module green. |
| 5 | `python3 tools/skill_payload_budget.py` exits 0 | **met** | exit `0`; `total: 515676 B`, `largest: design-prototype (43942 B)`, only the recorded exemption over target. |
| 6 | A new test asserts the four names' per-file counts and reddens when any one is dropped | **met** | `tests/test_skill_behaviour.py:9616` `BEHAVIOURAL_RULE_PLACEMENT`; `BehaviouralRulePlacementTests.test_each_rule_reaches_exactly_its_declared_file_count`, `test_dropping_any_single_rule_from_any_file_reddens_the_count`, `test_a_dual_layer_rule_in_only_one_file_reddens`. M18-1 measured red. |
| 7 | `python3 -m unittest tests.test_skill_behaviour` green; linting/CI | **met (in scope)** | exit `0`, `Ran 255 tests in 45.646s`, `OK (skipped=1)`. |

**dod_met 7 / dod_total 7.**

#### Test readings

```
python3 -m unittest tests.test_skill_behaviour
exit=0
Ran 255 tests in 45.646s
OK (skipped=1)

python3 tools/skill_payload_budget.py
exit=0
```

#### Falsifiability sample

- `A` = 18 (`git show b491fd6 -- tests/test_skill_behaviour.py | grep -c '^+.*self\.assert'`).
- `S` = ceil(sqrt(18)) = **5**.
- Route: **isolated-worktree** (managed probe refused: `validation-error:ScratchWorkspaceSafetyError:probe spec must exist as a regular source file`).

| Mutation | Change | Measured red set (card-relevant) | Tail |
|---|---|---|---|
| M18-1 | protocol: `**Surgical Changes — the worker.**` → `**Careful Changes — the worker.**` | `test_each_rule_reaches_exactly_its_declared_file_count`, `test_every_rule_names_its_addressee` | `FAILED (failures=9, skipped=1)` |
| M18-2 | `start-impl/SKILL.md`: `**Goal-Driven Execution — the orchestrator.**` → `**Outcome-Driven Execution — the orchestrator.**` | `test_every_rule_names_its_addressee` | `FAILED (failures=8, skipped=1)` |
| M18-3 | protocol: "You never escalate: `### When you're stuck` forbids it" → "If something is unclear, stop. Ask" | `test_worker_think_before_coding_records_instead_of_escalating` | `FAILED (failures=8, skipped=1)` |
| M18-4 | `start-impl/SKILL.md`: "put them to the operator at an operator gate" → "note them in the launch record" | `test_orchestrator_half_carries_the_operator_gate` | `FAILED (failures=8, skipped=1)` |
| M18-5 | protocol: tradeoff line → "These four rules apply to every card." | `test_the_tradeoff_line_survives_in_both_files` | `FAILED (failures=8, skipped=1)` |

All five turned red their intended assertion. Every run also turned red four byte-accounting tests
(`test_a_receipt_does_not_pin_its_family_ceiling`,
`test_delivery_remeasurement_delta_matches_structured_component_arithmetic`,
`test_the_green_control_receipt_is_live_and_carries_its_own_arithmetic`,
`test_the_recorded_family_maximum_matches_a_live_remeasure`) as expected collateral: both mutated
files sit on a mandatory invocation path, so any byte change moves the recorded family maxima. That
is measurement noise from the mutation, not a defect of the card.

Restored byte-identically; `git status --porcelain` empty.

#### Observation (not a card defect)

M18-2 did **not** redden `test_each_rule_reaches_exactly_its_declared_file_count`, because
`start-impl/SKILL.md:156` carries the string "Goal-Driven Execution" a second time inside the
section heading. The per-file count therefore stays at 2 when only the bold addressee form is
renamed. `test_every_rule_names_its_addressee` covers that hole, so the rule remains falsifiable;
worth knowing if the count test is ever relied on alone.

#### Outcome

**verified**.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None.

---

### IMPL-84 — Make the delegated tier set an operator-selected scope, with the narrow one as the default ✅

**Status:** `verified` — 9 of 9 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Card commit per report: `1909764`
(shared with `IMPL-17`).

#### DoD checklist (9 checkboxes — agrees with the report)

| # | Bullet | Verdict | Evidence |
|---|---|---|---|
| 1 | Source reader returns `operator_selectable_delegation_scope > 0`; the impl report records the exact output | **met** | Reader re-run verbatim → `{'operator_selectable_delegation_scope': 4, 'hardcoded_tier_ceiling_on_delegation': 1}`. The report's `## Card readings` row records exactly that pair. |
| 2 | Axis section names exactly two scopes and identifies the narrow one as in force without a named scope | **met** | `references/runtime-execution.md:299-301`: "Enabling delegation selects exactly one of two scopes and no third: **all implementation tiers**, or **`economy` and `standard` only**. The second is the scope in force whenever the operator enables delegation without naming one." |
| 3 | `IMPL-14`'s `high`-exclusion sentence is gone, replaced in place; no sentence in the span forbids delegating a named tier | **met** | The ceiling regex's single remaining match inside the span is `' condition in \`plan-only\` or standalone goal mode never does; a late'` — Step 2's unrelated per-turn opt-in bullet, exactly as the card's Context predicted at `7caa24a`. `IMPL_14_CEILING_WORDING` is asserted absent by `test_the_narrow_scope_is_the_default_and_the_ceiling_cannot_return`. |
| 4 | File states delegation changes the executing process and never the rung, and that no scope demotes or promotes a tier | **met** | `:301-304`: "Delegation selects the executing process, never the rung … so no scope demotes or promotes a card's tier in either direction." |
| 5 | The `independent verification` and `outcome measurement` rows are byte-identical to their pre-card text and still read `never economy` | **met** | Diffed `references/runtime-execution.md` lines 14-34 at the delivered tree against `a1638b6:references/runtime-execution.md` lines 14-34 — byte-identical, including `\| independent verification \| \`max(standard/promoted, strongest judged rung)\`, \`final\`, never economy. \|` and the matching `outcome measurement` row. The retained floor is also restated in the axis at `:305-307`. |
| 6 | `IMPL-15`'s delegated-wave rule survives scope-aware; not deleted, never resolves by demotion | **met** | `:434-442`, quoted in full in the `IMPL-15` card file. Both prohibitions present as separate sentences; M15-3 proves the demotion clause is individually load-bearing. |
| 7 | One test per rule, each red when its own sentence is deleted, plus a mutation-back-to-ceiling test, plus a Step-2 opt-in pin | **met** | `test_the_executor_axis_scopes_delegation_by_operator_choice`, `test_the_narrow_scope_is_the_default_and_the_ceiling_cannot_return` (carries the ceiling-wording splice, `IMPL_14_CEILING_WORDING`), `test_delegation_selects_the_process_and_never_the_rung`, `test_step_two_pins_the_unrelated_per_turn_opt_in_bullet` (`STEP_TWO_OPT_IN_PIN`), `test_a_wave_mixing_an_unadmitted_tier_with_delegation_splits_or_refuses`. All measured red under M84-1..M84-4 and M15-3. |
| 8 | `python3 -m unittest tests.test_runtime_execution_contract` green | **met** | exit `0`, `Ran 185 tests in 17.790s`, `OK`. |
| 9 | Existing tests pass; new tests cover the change; linting/CI | **met (in scope)** | `tests.test_runtime_execution_contract` and `tests.test_skill_behaviour` both green; `tools/skill_payload_budget.py` exit 0. |

**dod_met 9 / dod_total 9.**

#### Test reading

```
python3 -m unittest tests.test_runtime_execution_contract
exit=0
Ran 185 tests in 17.790s
OK
```

#### Falsifiability sample

- `A` = 12 (commit `1909764` adds 20 assertions to `tests/test_runtime_execution_contract.py`;
  8 of them belong to `IMPL-17`'s delegation-baseline block, leaving 12 for this card).
- `S` = ceil(sqrt(12)) = **4**.
- Route: **isolated-worktree** (managed probe refused: `validation-error:ScratchWorkspaceSafetyError:probe spec must exist as a regular source file`).

| Mutation | Change | Measured red set | Tail |
|---|---|---|---|
| M84-1 | "exactly one of two scopes and no third" → "one of several scopes" | `test_the_executor_axis_scopes_delegation_by_operator_choice`, `test_the_narrow_scope_is_the_default_and_the_ceiling_cannot_return` | `FAILED (failures=1, errors=1)` |
| M84-2 | default sentence → "Either may be selected." | `test_the_executor_axis_scopes_delegation_by_operator_choice`, `test_the_narrow_scope_is_the_default_and_the_ceiling_cannot_return` | `FAILED (failures=1, errors=1)` |
| M84-3 | orthogonality → "A delegated card resolves at the delegated executor's own lower rung" | `test_delegation_selects_the_process_and_never_the_rung`, `test_the_executor_axis_scopes_delegation_by_operator_choice` | `FAILED (failures=1, errors=1)` |
| M84-4 | Step 2 opt-in bullet: "goal mode never does" → "goal mode supplies none" | `test_step_two_pins_the_unrelated_per_turn_opt_in_bullet`, `test_the_executor_axis_scopes_delegation_by_operator_choice` | `FAILED (failures=2)` |

M84-4 is the assertion the card exists to add: rewording an unrelated Step-2 sentence to lower the
finding's ceiling count is now red rather than silently passing. All four turned red.

Restored byte-identically; `git status --porcelain` empty, HEAD unchanged at `16aa807…`.

#### Outcome

**verified**.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None. The report's recorded reader output {'operator_selectable_delegation_scope': 4, 'hardcoded_tier_ceiling_on_delegation': 1} matches my independent re-run byte for byte.

---

### IMPL-19 — Say what the release gate is while CI has never executed, and get the billing question answered ⚠️

**Status:** `partial` — 6 of 7 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` in the isolated worktree
`/Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_6aa716e9-07a-5`.
Result commit named by the report: `f746ff6`.

**Outcome: partial — 6 of 7 DoD bullets met.**

#### DoD checklist

1. **Each of `CLAUDE.md`, `AGENTS.md`, `README.md` states, inside its own gate region, that the
   local block is the release gate until a `tests.yml` run reports `jobs.total_count > 0` — MET.**
   `CLAUDE.md:298`, `AGENTS.md:101`, `README.md:212`, each on the line
   `is the release gate until a \`tests.yml\` run reports \`jobs.total_count > 0\`.`, each in the
   prose immediately after the closing bash fence of its gate region
   (`## Quality gates` in the first two, `## Development` in `README.md` — the mapping is
   `BUDGET_REGIONS` at `tests/test_version_consistency.py:127`).

2. **Each of the three names the workflow-scoped read command and rejects whole-account
   `gh run list` by name — MET.** `CLAUDE.md:299-300`, `AGENTS.md:102-103`, `README.md:213-214`:
   `Read CI workflow-scoped with \`gh api repos/:owner/:repo/actions/workflows/tests.yml/runs\`,
   never whole-account \`gh run list\`, …`.

3. **Deleting the sentence from any one of the three reddens a named test in
   `tests/test_version_consistency.py` — MET, measured.** See the falsifiability sample below:
   deleting the release-gate sentence from `README.md` alone, and separately deleting the
   `gh run list` clause from `AGENTS.md` alone, each turned
   `test_every_gate_document_states_the_release_gate` red. The reader is `release_gate_defects`
   (`tests/test_version_consistency.py:186`), which strips fenced blocks and reports **per document**.

4. **`test_every_documented_gate_block_copy_is_identical` still passes — MET.**
   `python3 -m unittest tests.test_version_consistency -v` → that test reports `ok`
   (log line 19 of `logs/impl19-version-consistency.txt`).

5. **`.github/workflows/tests.yml` unmodified by this card — MET.**
   `git show --stat f746ff6` touches exactly `AGENTS.md`, `CLAUDE.md`, `README.md`,
   `tests/test_version_consistency.py` (4 files, 110 insertions, 0 deletions).
   `git log --oneline -1 -- .github/workflows/tests.yml` → `8a7bdd5`, an unrelated earlier commit.

6. **The implementation report carries the operator's decision answer and the billing read's exit
   status verbatim — NOT MET (half).** The billing half is present and verbatim: the report's
   `## Deviations from plan` item 10 records `gh api /users/mkoslacz/settings/billing/actions` →
   exit `1`, the 404 body, and both stderr lines including the `user`-scope hint. The operator's
   answer to the card's `Decision needed` is **absent**, and the report itself says so: *"the
   operator's own words on the card's `Decision needed` never reached the round"*. A recorded
   non-answer is not the answer the bullet requires.

7. **Gate block exits 0 — partially measured, delegated.** Measured here on this tree:
   `python3 -m ruff format --check .` → `192 files already formatted`;
   `python3 -m ruff check .` → `All checks passed!`;
   `python3 references/finding_guard.py check --root . --base HEAD` →
   `finding guard: ok (899 findings, 889 cards, 188 open); 834 artifacts … 0 changed since the base`;
   `python3 -m mypy` → `Success: no issues found in 17 source files`.
   `python3 tools/concurrent_test_run.py` and the five coverage floors were **not** run here — the
   launch brief assigns them to a separate authoritative sweep. Counted as met on that delegation.

#### Test reading

```
python3 -m unittest tests.test_version_consistency -v
exit=0
Ran 27 tests in 0.774s
OK
```
Log: `/Users/botmateusz/claude-evidence/merged-review-v5-verify/logs/impl19-version-consistency.txt`

#### Falsifiability sample

- **A (new/changed assertions the card introduced) = 3** —
  `git show f746ff6 -- tests/test_version_consistency.py | grep -c "^+.*self\.assert"` → `3`.
- **S = ceil(sqrt(3)) = 2.**
- **Route: isolated-worktree** — mutations applied with `tools/probe_runner.py --root .` inside this
  agent's own git worktree. The managed route
  (`references/scratch_workspace.py run-probes`) was not used: its `--spec` must be a
  target-repository-relative file, which would dirty the tree this agent must restore
  byte-identically, and the round's own report records workers hitting that same boundary.
  `tools/probe_runner.py` is the runner the guide's sibling cards name for exactly this purpose.
- **Note on reachability:** only one of the card's three assertions reads the real tree
  (`test_every_gate_document_states_the_release_gate`). The other two build their own
  `TemporaryDirectory` fixtures, so no product mutation can reach them. Both sampled mutations
  therefore target that one assertion, through two different documents and two different markers.

| Probe | Target | old → new | Predicted | **Measured red** | Verdict |
|---|---|---|---|---|---|
| `IMPL19-A` | `README.md` | `is the release gate until a \`tests.yml\` run reports \`jobs.total_count > 0\`.` → `is one of several checks.` | `test_every_gate_document_states_the_release_gate` | `test_every_gate_document_states_the_release_gate` | match |
| `IMPL19-B` | `AGENTS.md` | ``never whole-account `gh run list` `` → `and any other command` | `test_every_gate_document_states_the_release_gate` | `test_every_gate_document_states_the_release_gate` | match |

Baseline `Ran 27` green both times; `restore_verified: true` for both;
`restorations_verified: 2`. `git status --porcelain` after the run printed nothing.
Raw: `logs/impl19-probe.json`.

#### Disagreements with the implementation report

- The report's `## Card DoD readings` row states `IMPL-19 | 7/7 | 7 | yes`. **My measurement is
  6/7**: DoD bullet 6 requires the report to carry the operator's decision answer, and the report's
  own `## Deviations from plan` item 10 states the answer never reached the round. The report's
  own prose contradicts its own 7/7 figure.
- The report's `## Card results` row reads `implemented`. Implementation of the *written promise*
  is confirmed by my measurement; the card's outcome is nevertheless `partial` because a DoD bullet
  is measurably unmet.

**Architecture:** ⚠️ See the unmet Definition-of-Done detail above; where a file outside the card's declared scope moved, or a declared file did not move, it is named there.

**Notes:** Report '## Card DoD readings' says IMPL-19 7/7; my measurement is 6/7. The report's own Deviations item 10 says the operator decision answer never arrived, which contradicts its 7/7 figure. Report '## Card results' says 'implemented' — the written promise is confirmed implemented, but the card outcome is partial because a DoD bullet is measurably unmet.

---

### IMPL-20 — Buy real margin above the `scratch_workspace.py` coverage floor ✅

**Status:** `verified` — 6 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Result commit named by the report: `116bedf`.

**Outcome: verified — 6 of 6 DoD bullets met.**

#### DoD checklist

1. **`python3 -m coverage report --include='references/scratch_workspace.py' --fail-under=85`
   exits 0 — MET.**
   ```
   COVERAGE_FILE=<scratchpad>/.coverage-impl20 \
   python3 -m coverage run --branch -m unittest \
     tests.test_scratch_workspace_contract tests.test_managed_probe_entrypoint_contract \
     tests.test_binding_behaviour_claim_contract tests.test_suite_entrypoint_contract \
     tests.test_probe_runner
   exit=0 ; Ran 288 tests in 419.008s ; OK

   python3 -m coverage report --include='references/scratch_workspace.py' --fail-under=85
   references/scratch_workspace.py  2334  231  850  146  88%
   exit=0
   ```
   The DoD names the *combined* dataset produced by `tools/concurrent_test_run.py`, which the launch
   brief forbids me to produce. This is not a proxy: the combined dataset is the union of every
   module's shard, so it is a superset of the five modules measured here, and line/branch coverage
   under a union can only be **greater than or equal to** the subset's. 88% on the subset is
   therefore a sound lower bound on the combined figure, and `--fail-under=85` passes a fortiori.
   88% also matches the report's claimed post-card figure exactly.

2. **Recorded floors in `pyproject.toml`, `.github/workflows/tests.yml`, `CLAUDE.md`
   byte-identical to pre-card values — MET.** `git show --stat 116bedf` touches exactly one file,
   `tests/test_scratch_workspace_contract.py` (+605, −0). The live floors still read
   `--fail-under=83` at `.github/workflows/tests.yml:43` and `CLAUDE.md:263`; `pyproject.toml`
   records no `fail-under` value at all, so its byte-identity is trivially held.

3. **Every added test asserts a value the module returns or raises; no test's only assertion is
   that a call did not throw — MET.** 19 test methods added, 93 `self.assert*` calls
   (`git show 116bedf -- tests/test_scratch_workspace_contract.py | grep -c "^+.*self\.assert"`).
   Every method name states an outcome (`…_names_each_hostile_prefix`,
   `…_refuses_every_reader_that_cannot_prove_a_count`, `…_reports_unprovable_rather_than_reclaimable`,
   `…_reproduces_or_refuses`, …), and the bodies assert returned classifications or
   `assertRaisesRegex` messages.

4. **Each added test fails when the behaviour it names is mutated — MET, measured on a
   10-of-19 sample; 10 of 10 turned red exactly their named test.** See below.

5. **The implementation report states the module's coverage before and after — MET.**
   Report `## Summary`, "Branch coverage (changed files)": `references/scratch_workspace.py` moved
   **84% → 88%** on the named coverage-equivalent module subset. My independent re-measurement of
   the "after" figure is 88%, identical.
   (Note, not a defect: the guide's `Value at emission` was `83%` on the whole-tree combined
   dataset, so the report's "before" 84% is a different dataset's reading, and it says so.)

6. **Gate block — partially measured, delegated.** `ruff format --check` `192 files already
   formatted`; `ruff check` `All checks passed!`; `finding_guard.py check` `ok … 0 changed since the
   base`; `mypy` `Success: no issues found in 17 source files`. `tools/concurrent_test_run.py` and
   the five floors belong to the separate authoritative sweep and were not re-run here.

#### Test reading

The card's own tests are the 19 added to `tests/test_scratch_workspace_contract.py`; they were
executed inside the coverage run above.

```
python3 -m coverage run --branch -m unittest tests.test_scratch_workspace_contract \
  tests.test_managed_probe_entrypoint_contract tests.test_binding_behaviour_claim_contract \
  tests.test_suite_entrypoint_contract tests.test_probe_runner
exit=0 ; Ran 288 tests in 419.008s ; OK
```
Log: `logs/impl20-coverage-run.txt`.

#### Falsifiability sample

- **A = 93** new assertions.
- **S = ceil(sqrt(93)) = 10.**
- **Route: isolated-worktree** via `tools/probe_runner.py --root .` (same reasoning as IMPL-19).
- Each probe's command was scoped to the single guarding test, so the red set is exactly the
  question "does this assertion notice?".
- Six of the ten reuse the report's own recorded payloads (its `M1`–`M6` card-walk rows), which is
  an independent re-measurement of its claim, not a copy of its result; four (`M7`–`M10`) are mine.

| Probe | Product mutation in `references/scratch_workspace.py` | **Measured red** | Verdict |
|---|---|---|---|
| M1 | `return "managed-root-symlink"` → `return None` (`:1682`) | `test_managed_root_issue_names_each_hostile_prefix` | match |
| M2 | `if isinstance(free, bool) or not isinstance(free, int) or free < 0:` → `if False:` (`:3021`) | `test_free_bytes_refuses_every_reader_that_cannot_prove_a_count` | match |
| M3 | `if lease is None or lease.repository != identity.value:` → `if lease is None:` (`:916`, in `_registry_lock_holders`) | `test_registry_lock_holders_names_leases_or_refuses_to_claim` | match |
| M4 | `if not parsed > 0 or parsed != parsed or parsed == float("inf"):` → `if not parsed > 0:` (`:5630`) | `test_argparse_scalars_name_the_value_they_refuse` | match |
| M5 | `return rows[0][:1].upper() == b"S"` → `return False` (`:2275`) | `test_missing_overlay_index_state_separates_sparse_from_absent` | match |
| M6 | `os.symlink(os.fsdecode(snapshot.data), target)` → `Path(target).write_bytes(b"")` (`:1942`) | `test_overlay_snapshot_materialization_reproduces_or_refuses` | match |
| M7 | `if executable in _SHELLS:` → `if False:` (`:3787`) | `test_child_argv_validation_names_each_refused_shape` | match |
| M8 | `return path.absolute() != root.absolute()` → `return True` (`:1078`) | `test_lexical_containment_excludes_the_root_and_every_escape` | match |
| M9 | `if completed.returncode:` → `if False:` in `_run_git_input` (`:742`) | `test_git_input_helper_reports_the_failing_command` | match |
| M10 | `if not values or any(not value for value in values):` → `if False:` (`:2686`) | `test_checkout_config_values_refuses_an_ambiguous_reading` | match |

`restorations_verified: 10`; every probe `restore_verified: true`; `git status --porcelain`
after the run printed nothing. Raw: `logs/impl20-probe.json`.

#### Disagreements with the implementation report

None. The report's 88% and its `M1`–`M6` verdicts reproduce exactly.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None. The report's 84%->88% claim and its M1-M6 verdicts reproduce exactly.

---

### IMPL-21 — Tie `--overlay` to the round's diff where the probe command is given ✅

**Status:** `verified` — 6 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Result commit named by the report:
`2426694`; the partial revert the report describes is `6daa953`.

**Outcome: verified — 6 of 6 DoD bullets met.**

#### DoD checklist

1. **`run-probes --overlay-from-diff <sha>` overlays every file `git diff --name-only <sha>` reports
   plus every non-ignored untracked file, with no flag repeated by hand — MET.**
   `python3 references/scratch_workspace.py run-probes --help` lists
   `--overlay-from-diff REF  derive overlay leaves from git diff --name-only REF plus every
   non-ignored untracked file, unioned with each explicit --overlay`.
   `_derive_diff_overlay_paths` (`references/scratch_workspace.py:5086`) reads
   `["diff", "--name-only", "-z", diff_ref, "--"]` and
   `["ls-files", "--others", "--exclude-standard", "-z"]`, de-duplicates, and passes each name
   through `_safe_relative_path`. `test_overlay_from_diff_matches_the_equivalent_explicit_overlay_run`
   passes, and blanking the untracked read reddens it (probe `P1` below).

2. **A diff entry the leaf rules reject produces a refusal naming that exact path; the run does not
   proceed with a partial overlay set — MET.** `_derive_diff_overlay_paths` accumulates `unsafe` and
   `absent` lists and raises
   `--overlay-from-diff derived overlay paths with no source leaf: <names>` /
   `… derived unsafe overlay paths: <names>` **after** the loop, so no partial set is used.
   Guarded: `test_overlay_from_diff_names_a_deleted_path_instead_of_dropping_it` passes and probe
   `P2` (neutering `if absent:`) reddens it.
   Caveat carried to `candidate_iv`: the *unsafe* branch has no test — probe `P5` neutered
   `if unsafe:` and nothing went red.

3. **`--overlay-from-diff` combined with `--overlay` unions the two sets and still refuses a path
   declared twice — MET.** `_run_probes` (`:5286-5301`) computes `repeated` against the declared
   overlays and raises `an overlay path may be declared only once: …`, then unions.
   `test_overlay_from_diff_refuses_a_path_the_caller_also_declared` passes and probe `P3` reddens it.

4. **`grep -c "overlay" start-impl/SKILL.md impl-verify/SKILL.md` returns a higher count than the
   guide-time re-read for both files, and both name the diff-derived route — MET.**
   Measured: `start-impl/SKILL.md:2`, `impl-verify/SKILL.md:4`, against the guide's re-read of
   `1` and `3`. Both name the route:
   `start-impl/SKILL.md:456` — *"Uncommitted work reaches the checkout only as an overlay;
   `--overlay-from-diff` derives that set."*;
   `impl-verify/SKILL.md:61` — *"Uncommitted work reaches the pinned checkout only as an overlay;
   `--overlay-from-diff` derives …"*.

5. **`python3 tools/skill_payload_budget.py` exits 0 and `TARGET_EXEMPTIONS` is unchanged — MET.**
   Exit 0; `exempt over target: design-prototype` is the only entry, and `2426694` does not touch
   `tools/skill_payload_budget.py` (its four files are `impl-verify/SKILL.md`,
   `references/scratch_workspace.py`, `start-impl/SKILL.md`,
   `tests/test_managed_probe_entrypoint_contract.py`).

6. **Gate block — partially measured, delegated.** Same four cheap gates green as recorded for
   IMPL-19/20; whole-tree suite and coverage floors owned by the separate sweep.

#### Note on `What to do` step 3 (not a DoD bullet)

Step 3 asked for `--overlay-from-diff` inside the *printed command grammar* of both skills. It is
not there: `impl-verify/SKILL.md:58` and `start-impl/SKILL.md:450` still print only
`[--overlay <source-relative-path> ...]`. The report's `## Deviations from plan` item 1 records the
revert at `6daa953` and its cause (the grammar is pinned by one shared `MANAGED_PROBE_COMMAND`
constant across four files, only two of which the card's `- Files:` names). The DoD does not ask
for the token, so the card's DoD stands met; the step/DoD gap is real and the report already names
it as the reportable defect.

#### Test reading

```
python3 -m unittest \
  tests.test_managed_probe_entrypoint_contract.ManagedProbeEntrypointContractTests.test_overlay_from_diff_matches_the_equivalent_explicit_overlay_run \
  …test_overlay_from_diff_without_changes_runs_with_an_empty_overlay_set \
  …test_overlay_from_diff_names_a_deleted_path_instead_of_dropping_it \
  …test_overlay_from_diff_refuses_a_path_the_caller_also_declared \
  …test_cli_accepts_overlay_from_diff_and_reaches_the_derivation
exit=0 ; Ran 5 tests in 40.671s ; OK
```
Log: `logs/impl21-tests.txt`.

#### Falsifiability sample

- **A = 26** (`git show 2426694 -- tests/test_managed_probe_entrypoint_contract.py | grep -c "^+.*self\.assert"`).
- **S = ceil(sqrt(26)) = 6.**
- **Route: isolated-worktree** via `tools/probe_runner.py --root .`.
- Command for every probe: the five overlay-from-diff tests together.

| Probe | Product mutation | **Measured red** | Verdict |
|---|---|---|---|
| P1 | untracked read `_run_git(… ls-files --others --exclude-standard -z).stdout` → `""` | `test_overlay_from_diff_matches_the_equivalent_explicit_overlay_run` | match |
| P2 | `if absent:` → `if False:` | `…names_a_deleted_path_instead_of_dropping_it`, **and** `…cli_accepts_overlay_from_diff_and_reaches_the_derivation` | incomplete-prediction (turned red beyond the prediction) |
| P3 | `if repeated:` → `if False:` | `…refuses_a_path_the_caller_also_declared` | match |
| P4 | `overlay_from_diff=args.overlay_from_diff,` → `overlay_from_diff=None,` | `…cli_accepts_overlay_from_diff_and_reaches_the_derivation` | match |
| P5 | `if unsafe:` → `if False:` | **nothing** | mismatch — see candidate IV |
| P6 | `*(path for path in derived_paths if path not in declared_specs),` → `*derived_paths,` | **nothing** | mismatch — see candidate IV |

`restorations_verified: 6`; every probe `restore_verified: true`; `git status --porcelain` after
the run printed nothing. Raw: `logs/impl21-probe.json`.

**Candidate IV (a finding about the tests, not about the card):** two branches of
`_derive_diff_overlay_paths` / `_run_probes` added by this card are unguarded — neutering the
`unsafe`-path refusal and removing the already-declared-as-spec exclusion each left the whole
overlay-from-diff test set green. The card's own DoD bullet 2 rests partly on the first of these,
and the edge-case list names the second ("A path listed both explicitly and by the diff is refused
… rather than deduplicated silently" is covered by `repeated`; the *spec* exclusion is not).

#### Disagreements with the implementation report

None on the DoD. The report's row already reads `implemented` while the round's own ledger recorded
`partial`; my re-measurement supports `implemented`/`verified` on the DoD as written. My `grep -c`
readings (`2` and `4`) match the report exactly.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None on the DoD. Note (agreeing with the report's Deviations item 1): the card's What-to-do step 3 is NOT done — impl-verify/SKILL.md:58 and start-impl/SKILL.md:450 still print only `[--overlay <source-relative-path> ...]`, the --overlay-from-diff token having been reverted at 6daa953. The DoD does not require the token, so the card's DoD stands met; a verifier measuring step 3 rather than the DoD would not reach verified.

---

### IMPL-22 — Make the managed-probe lifecycle finding's own reading runnable ⚠️

**Status:** `partial` — 5 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Result commit named by the report: `f210a4c`.

**Outcome: partial — 5 of 6 DoD bullets met.** The behaviour is fully present and I proved all
three named mutations redden; the unmet half is the bullet's own recording requirement.

#### DoD checklist

1. **The verbatim `Read how` command exits 0 — MET.**
   ```
   python3 -m unittest \
     tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_serial_probes_reuse_one_workspace \
     tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_all_catchable_exit_paths_remove_owned_workspace \
     tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_next_run_reaps_only_stale_marked_workspaces
   exit=0 ; Ran 3 tests in 24.255s ; OK
   ```
   Value at emission was "command fails because `tests.test_scratch_workspace_contract` … do not
   exist"; the guide-time additional reading was `0`. It is now runnable and green.

2. **`grep -c -E "def (test_serial_probes_reuse_one_workspace|test_all_catchable_exit_paths_remove_owned_workspace|test_next_run_reaps_only_stale_marked_workspaces)\("
   tests/test_scratch_workspace_contract.py` returns 3 — MET.** Measured: `3`.
   Defined at `tests/test_scratch_workspace_contract.py:463`, `:517`, `:562`, all in
   `ScratchWorkspaceContractTests`, with the two Darwin-only ones carrying
   `@unittest.skipUnless(sys.platform == "darwin", "the managed child boundary is macOS-only")`
   exactly as the edge case requires.

3. **Each of the three fails when the behaviour it names is mutated … demonstrated with
   `tools/probe_runner.py` **and recorded in the implementation report** — NOT MET (recording half).**
   *Behaviour half: proved by me* — probes A, B and C below each turned exactly the named test red.
   *Recording half: absent* — the report's `## Probe results` table has **zero rows** and states so
   explicitly, and `## Card walk` carries no row for `IMPL-22`. The report's own enumeration of
   "seven cards carry a DoD bullet that names a probe … none of them asks for an executed mutation
   probe" does **not** list this bullet, which does ask for one.

4. **No existing test method in the module is renamed or removed — MET.**
   `git show f210a4c -- tests/test_scratch_workspace_contract.py | grep "^-" | grep "def test_"`
   produces no output; the diff is +260/−31 with the deletions confined to refactored fixture
   bodies.

5. **Neither source report under `docs/audits/` is modified — MET.**
   `git show --stat f210a4c` lists exactly one file, `tests/test_scratch_workspace_contract.py`.
   `finding_guard.py check --root . --base HEAD` reports `0 changed since the base`.

6. **Gate block — partially measured, delegated.** `ruff format --check`, `ruff check`,
   `finding_guard.py check`, `mypy` all exit 0 (readings recorded on the IMPL-19 card);
   whole-tree suite and coverage floors owned by the separate sweep.

#### Test reading

`exit=0`, `Ran 3 tests in 24.255s`, `OK` — log `logs/impl22-readhow.txt`.

#### Falsifiability sample

- **A = 30** (`git show f210a4c -- tests/test_scratch_workspace_contract.py | grep -c "^+.*self\.assert"`).
- **S = ceil(sqrt(30)) = 6.**
- **Route: isolated-worktree** via `tools/probe_runner.py --root .`.
- Command for every probe: the three named tests together.

| Probe | Product mutation in `references/scratch_workspace.py` | **Measured red** | Verdict |
|---|---|---|---|
| A (DoD-named: serial reuse forced to allocate afresh) | `if self._path is None:` → `if True:` in `prepare()` (`:3678`) | `test_serial_probes_reuse_one_workspace` | match |
| B (DoD-named: teardown's removal call skipped) | `_remove_registered_path(self.identity, self.managed_root, path, …)` in `close()` → `pass` (`:3968`) | `test_all_catchable_exit_paths_remove_owned_workspace`, **and** `test_serial_probes_reuse_one_workspace` | incomplete-prediction (turned red beyond the prediction) |
| C (DoD-named: recovery widened) | `or _lease_state(lease) != "stale"` → `or False` (`:1576`) | `test_next_run_reaps_only_stale_marked_workspaces` | match |
| D | `self._materialize_overlay(path, paths, reset=True)` → `reset=False` (`:3681`) | `test_serial_probes_reuse_one_workspace` | match |
| E | `lease is None` → `False` in the recovery preservation guard (`:1572`) | **nothing** | mismatch — see note |
| F | `_restore_owner_directory_access(path)` → `pass` (`:1439`) | **nothing** in this three-test scope | mismatch — see note |

`restorations_verified: 6`; every probe `restore_verified: true`; `git status --porcelain` after
the run printed nothing. Raw: `logs/impl22-probe.json`.

**On probe E and the DoD's literal wording.** The DoD's third named mutation is "recovery widened to
an *unlocked* row". An unlocked row is preserved by two independent terms of the same guard
(`lease is None` **and** a non-empty `issues` tuple), so neutering `lease is None` alone is masked by
the `issues` term short-circuiting first — the mutation is not in fact a widening, which is why
nothing went red. Probe C is the closest single-token widening that is one (recovery admits a live
lease) and it reddens the test, whose body does assert
`self.assertIn(fixture["unlocked"], report.preserved, report)`. So the assertion is alive; the
literal one-token mutation the DoD names does not exist.

**Candidate IV:** probe F shows `_restore_owner_directory_access` is not guarded by any of the three
tests this card added. It *is* guarded elsewhere — see the IMPL-23 card, where the same mutation
reddens `test_real_git_teardown_removes_a_checkout_holding_host_metadata`.

#### Disagreements with the implementation report

- The report's `## Card DoD readings` row states `IMPL-22 | 6/6 | 6 | yes`. **My measurement is
  5/6**: DoD bullet 3 demands the probe be "recorded in the implementation report", and the report
  carries zero probe rows and no card-walk row for this card.
- The report's `## Probe results` prose asserts that of the DoD bullets naming a probe, "none of
  them asks for an executed mutation probe". That enumeration omits `IMPL-22` DoD 3 (and `IMPL-23`
  DoD 5), both of which do ask for one, with `tools/probe_runner.py` named by hand.

**Architecture:** ⚠️ See the unmet Definition-of-Done detail above; where a file outside the card's declared scope moved, or a declared file did not move, it is named there.

**Notes:** Report '## Card DoD readings' says IMPL-22 6/6; my measurement is 5/6 because DoD 3's 'recorded in the implementation report' conjunct is unmet. Report '## Probe results' prose asserts that of the DoD bullets naming a probe 'none of them asks for an executed mutation probe' — that enumeration omits IMPL-22 DoD 3 (and IMPL-23 DoD 5), both of which name tools/probe_runner.py explicitly and do ask for an executed probe.

---

### IMPL-23 — Measure metadata-sensitive teardown against real Git, not a modelled refusal ⚠️

**Status:** `partial` — 5 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` on macOS (Darwin 24.6.0), Git as resolved by
`references/scratch_workspace.py`'s insulated invocation. Result commit named by the report:
`ee40443`.

**Outcome: partial — 5 of 6 DoD bullets met.** The unmocked test exists and is strong; the DoD
bullet asserting that reverting `clean -ffdx` reddens it is **measurably false on this host**.

#### DoD checklist

1. **A test exists whose teardown of a checkout containing `.DS_Store` runs the real
   `git worktree remove --force` with no `_run_git` patch, asserting zero registered rows and no
   physical path — MET.**
   `tests/test_scratch_workspace_contract.py:963`
   `test_real_git_teardown_removes_a_checkout_holding_host_metadata`. It writes `.DS_Store` with a
   FinderInfo xattr inside the allocated checkout (`self._write_host_metadata`), also plants an
   owner-unwritable `owner-unwritable/` directory, calls `workspace.close()` unpatched, then asserts
   the filtered `list_worktree_records(identity)` is `[]` and `os.lstat(path)` raises
   `FileNotFoundError`, plus `audit_workspace(...).is_ok(assert_clean=True)`,
   `managed_registered_count == 0`, `managed_path_count == 0`, `logical_bytes == 0`.

2. **That test contains no `mock.patch` of `_run_git`, `subprocess`, or any Git entry point — MET.**
   In the method body (lines 963-1020) `mock.patch` occurs once, inside the comment
   `# No \`mock.patch\` anywhere in this test: this is the real reader.`; `subprocess` and
   `_run_git` occur zero times.

3. **Both existing modelled tests still pass and are still present — MET.**
   `_git_requiring_clean_metadata` is still installed at
   `tests/test_scratch_workspace_contract.py:948` (`test_teardown_cleans_owned_host_metadata_and_audits_clean`)
   and `:1041` (`test_stale_recovery_cleans_owned_host_metadata`), and both are green in the run
   below. Its docstring was amended exactly as `What to do` step 2 asked (`:266-273`): "This is a
   model, not the reader. … The unmocked reader for that removal is
   `test_real_git_teardown_removes_a_checkout_holding_host_metadata`."

4. **`test_root_metadata_and_unregistered_sibling_remain_foreign` passes unchanged, and root-level
   foreign metadata still keeps `audit --assert-clean` non-zero — MET.** The test is green, was not
   touched by `ee40443` (the only deletion in that commit is one docstring line), and the new test
   itself re-proves the boundary at its tail: after teardown it plants `root/.DS_Store`, then asserts
   `assertFalse(after.is_ok(assert_clean=True))`, `managed_path_count == 1`,
   `assertIn("unregistered-path", after.rows[0].issues)` and the file's bytes are intact.
   Probe `C` confirms that half is alive.

5. **Reverting the `clean -ffdx` call in `_remove_registered_path` reddens the new unmocked test,
   demonstrated with `tools/probe_runner.py` — NOT MET, measured false.**
   Probe `A` below replaced exactly that call with `pass` and the new unmocked test **stayed green**,
   as did all three of its neighbours. On this host real `git worktree remove --force` removes a
   checkout holding an untracked `.DS_Store` without the pre-clean, so the mutation the DoD names is
   not observable. (The other half of the same teardown *is* observable: removing
   `_restore_owner_directory_access` reddens the test — probe `B`.) The bullet is also unrecorded:
   the report's `## Probe results` table has zero rows and `## Card walk` carries no row for
   `IMPL-23`.
   This is exactly the tension the card's own edge-case list anticipates — "On a host where real Git
   removes a worktree containing an untracked file without complaint, the test still asserts zero
   registry rows and no physical path, so it passes for the right reason" — but the DoD bullet was
   written as an unconditional falsifiability claim, and as written it does not hold here.

6. **Gate block — partially measured, delegated.** `ruff format --check`, `ruff check`,
   `finding_guard.py check`, `mypy` all exit 0; whole-tree suite and coverage floors owned by the
   separate sweep.

#### Test reading

```
python3 -m unittest \
  …ScratchWorkspaceContractTests.test_real_git_teardown_removes_a_checkout_holding_host_metadata \
  …test_teardown_cleans_owned_host_metadata_and_audits_clean \
  …test_stale_recovery_cleans_owned_host_metadata \
  …test_root_metadata_and_unregistered_sibling_remain_foreign \
  …test_worktree_preserves_functional_probe_contract \
  …test_worktree_recovery_preserves_foreign_temp_data
exit=0 ; Ran 6 tests in 31.324s ; OK
```
The last two are the card's verbatim `Read how`; the first four are DoD bullets 1, 3 and 4.
Log: `logs/impl23-tests.txt`.

#### Falsifiability sample

- **A = 14** (`git show ee40443 -- tests/test_scratch_workspace_contract.py | grep -c "^+.*self\.assert"`).
- **S = ceil(sqrt(14)) = 4.**
- **Route: isolated-worktree** via `tools/probe_runner.py --root .`.
- Command for every probe: the new test plus the two modelled tests plus the foreign-preservation
  test.

| Probe | Product mutation in `references/scratch_workspace.py` | **Measured red** | Verdict |
|---|---|---|---|
| A (the DoD's own mutation) | `_run_git(path, [*_TRUSTED_MUTATION_CONFIG, "clean", "-ffdx"])` in `_remove_registered_path` → `pass` (`:1442`) | **nothing** | mismatch — DoD bullet 5 falsified |
| B | `_restore_owner_directory_access(path)` → `pass` (`:1439`) | `test_real_git_teardown_removes_a_checkout_holding_host_metadata` | match |
| C | `"unregistered-path"` → `"unregistered_path"` | `test_real_git_teardown_…`, **and** `test_root_metadata_and_unregistered_sibling_remain_foreign` | incomplete-prediction |
| D | `_empty_parent_if_safe(root)` at the end of `_remove_registered_path` → `pass` (`:1509`) | **nothing** | mismatch — candidate IV |

`restore_verified: true` for all four; `git status --porcelain` after the run printed nothing.
Raw: `logs/impl23-probe.json`.

**Candidate IV (two items).**
1. The card's DoD bullet 5 names a mutation that does not redden its test on the delivered tree and
   host. Either the bullet needs the host-conditional form its own edge-case list already states, or
   the test needs an assertion that only the pre-clean can satisfy. Probe `A` is the evidence.
2. `_empty_parent_if_safe(root)` at the end of `_remove_registered_path` is unguarded by any of the
   four tests in this card's scope.

#### Disagreements with the implementation report

- The report's `## Card results` row reads `implemented` and `## Card DoD readings` reads
  `IMPL-23 | 5/6 | 6 | yes`. My count is also **5/6**, but the report does not say which bullet is
  unmet, and it carries no probe or card-walk row that could have discovered bullet 5's falsity.
  My measurement identifies the unmet bullet as **DoD 5**, with probe `A` as the evidence.
- The report's `## Probe results` prose asserts none of the probe-naming DoD bullets asks for an
  executed mutation probe; `IMPL-23` DoD 5 does, by name (`tools/probe_runner.py`), and is missing
  from that enumeration.

**Architecture:** ⚠️ See the unmet Definition-of-Done detail above; where a file outside the card's declared scope moved, or a declared file did not move, it is named there.

**Notes:** Report '## Card results' reads 'implemented' and '## Card DoD readings' reads 5/6 — my count is also 5/6, but the report does not say which bullet is unmet and carries no probe or card-walk row that could have discovered bullet 5's falsity. My measurement identifies the unmet bullet as DoD 5, with probe A as evidence. Also: the report's '## Probe results' prose omits IMPL-23 DoD 5 from its enumeration of probe-naming bullets while asserting none of them asks for an executed probe.

---

### IMPL-24 — Write the cross-invocation concurrency contract the dispatch reference has never had ✅

**Status:** `verified` — 7 of 7 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Result commit named by the report: `fd7e669`.

**Outcome: verified — 7 of 7 DoD bullets met.**

#### DoD checklist

1. **The verbatim reader returns a non-empty list containing the new heading — MET.**
   ```
   python3 -c "import re,pathlib; t=pathlib.Path('references/runtime-execution.md').read_text(); print([h for h in re.findall(r'^#{2,3} .+', t, re.M) if re.search(r'concurren|overlap|simultan|schedul', h, re.I)])"
   ['## Cross-invocation concurrency']
   ```
   `Value at emission` and the guide-time re-read were both `[]`. Section at
   `references/runtime-execution.md:646`, placed after `## Step 3 — choose the workspace mode`.

2. **The section names both dimensions and gives each a different remedy; a test fails if either
   dimension's name is removed — MET, measured.** `**Tree/HEAD collision.**` carries
   `**Remedy: isolation**`; `**Machine contention.**` carries `**Remedy: serialization**` and
   `**Isolation does not cure this**`. The two paragraphs are pinned by *different* tests, and
   deleting either reddens only its own dimension's pair: probe `A` turned red
   `test_cross_invocation_tree_collision_is_remedied_by_isolation` and
   `…tree_collision_carries_the_checkout_half_of_the_rule` and nothing on the machine side;
   probe `B` turned red `test_cross_invocation_machine_contention_is_not_cured_by_isolation` and
   `…machine_contention_carries_the_gate_half_and_its_evidence` and nothing on the tree side. That
   is the card's edge case, measured.

3. **The section states that machine contention is not cured by isolation, in words a reader can
   act on — MET.** Verbatim: *"**Isolation does not cure this** — a second worktree buys a second
   tree, not a second machine. **Remedy: serialization** — let one gate block finish before the next
   starts."* Both fragments are asserted by
   `test_cross_invocation_machine_contention_is_not_cured_by_isolation`
   (`tests/test_runtime_execution_contract.py:5968`).

4. **`RUNTIME_REFERENCE_SECTIONS` includes the new heading — MET.**
   `CROSS_INVOCATION_HEADING = "## Cross-invocation concurrency"`
   (`tests/test_runtime_execution_contract.py:356`) appears inside `RUNTIME_REFERENCE_SECTIONS`
   (`:395-…`, entry at `:400`), read by `test_the_adapter_covers_every_execution_path` (`:4442`).
   Probe `C` (renaming the heading) turned red that test along with all eight cross-invocation tests.

5. **The context-budget test stays green; `measured_max_bytes` and rationale re-recorded for every
   family this file sits on; no `ceiling_bytes` changed — MET.**
   `python3 -m unittest tests.test_skill_behaviour -v` → `exit=0`, `Ran 255 tests in 146.503s`,
   `OK (skipped=1)`.
   Families whose mandatory path reaches `references/runtime-execution.md` are `review` and
   `delivery`. Live derivation against the fixture:
   `review` recorded `measured_max_bytes` 142,103 = live 142,103, ceiling 214,000;
   `delivery` recorded 164,038 = live 164,038, ceiling 255,000. Both rationales name this card:
   `review.latest_remeasurement_rationale` — *"references/runtime-execution.md +2,293 B (IMPL-24,
   IMPL-26)"*; `delivery.latest_remeasurement_rationale` — *"merged-review-v5 chapter 4, waves 1-2
   (IMPL-19, IMPL-24, IMPL-26, …)"*. `fd7e669` itself touches no fixture and no ceiling (its two
   files are `references/runtime-execution.md` and `tests/test_runtime_execution_contract.py`); the
   re-record was done by the integrator, which is what the bullet asks for.

6. **`python3 tools/skill_payload_budget.py` exits 0 — MET.** exit 0; only exemption
   `design-prototype`.

7. **Gate block — partially measured, delegated.** `ruff format --check`, `ruff check`,
   `finding_guard.py check`, `mypy` all exit 0; whole-tree suite and coverage floors owned by the
   separate sweep.

#### Test reading

```
python3 -m unittest tests.test_skill_behaviour -v
exit=0 ; Ran 255 tests in 146.503s ; OK (skipped=1)
```
Log: `logs/impl24-skill-behaviour.txt`. The nine runtime-execution contract tests named below were
run as each probe's baseline: `Ran 9 tests … OK`.

#### Falsifiability sample

- **A = 20** (`git show fd7e669 -- tests/test_runtime_execution_contract.py | grep -c "^+.*self\.assert"`).
- **S = ceil(sqrt(20)) = 5.**
- **Route: isolated-worktree** via `tools/probe_runner.py --root .`.
- Command for every probe: the eight `test_cross_invocation_*` /
  `test_the_two_measuring_runs_rule_now_lives_in_exactly_one_binding_file` tests plus
  `test_the_adapter_covers_every_execution_path`, all in
  `tests.test_runtime_execution_contract.RuntimeExecutionContractTests`.

| Probe | Mutation of `references/runtime-execution.md` | **Measured red** | Verdict |
|---|---|---|---|
| A | delete the whole `**Tree/HEAD collision.**` paragraph | `…tree_collision_is_remedied_by_isolation`, `…tree_collision_carries_the_checkout_half_of_the_rule` | incomplete-prediction (both tree-side tests, no machine-side test) |
| B | delete the whole `**Machine contention.**` paragraph | `…machine_contention_is_not_cured_by_isolation`, `…machine_contention_carries_the_gate_half_and_its_evidence` | incomplete-prediction (both machine-side tests, no tree-side test) |
| C | rename `## Cross-invocation concurrency` → `## Workspace pairing` | all 9 tests in scope | incomplete-prediction |
| D | delete the `| outcome review beside anything |` table row | `…table_classifies_each_pair_under_both_dimensions` | match |
| E | append `## Isolated workspace`'s commit rule fragment into the section's tail | `…section_does_not_restate_per_agent_isolation` | match |

Every probe `restore_verified: true`; `git status --porcelain` after the run printed nothing.
Raw: `logs/impl24-probe.json`.

#### Disagreements with the implementation report

None. The report's `## Card walk` rows `A`–`E` for this card reproduce; my measurement additionally
shows that A and B each redden **two** tests on their own side and none on the other, which is a
stronger reading of the edge case than the report's single-test claim.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None. The report's card-walk rows A-E for this card reproduce; my measurement is stronger on A and B, which each redden TWO tests on their own side and none on the other, versus the report's single-test claim.

---

### IMPL-25 — Move the two-measuring-runs rule into a binding file, split by its two real causes ✅

**Status:** `verified` — 7 of 7 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Card commit: `38f2c90`.
**Outcome: verified (7/7).** Report claimed 7/7 — agrees.

#### DoD checklist

1. **The verbatim reader returns a list containing `references/runtime-execution.md`** — MET.
   Reader re-run verbatim → `['references/runtime-execution.md']` (value at emission `[]`).

2. **The rule appears once, split into two named causes with two different remedies; no copy of it
   is added to a second file** — MET. The reader sweeps `*/SKILL.md` + `references/*.md` +
   `CLAUDE.md` + `AGENTS.md` and returns exactly one path.
   `references/runtime-execution.md:653` `**Tree/HEAD collision.**` … `**Remedy: isolation**`;
   `:663` `**Machine contention.**` … `**Remedy: serialization**`. The two carrying sentences are
   `two measuring runs never share one checkout` (:656) and
   `two full gate blocks never run at once regardless of checkout` (:667).

3. **`docs/impl-guides/handover-20260819-1630.md` is unmodified** — MET.
   `git log --oneline -- docs/impl-guides/handover-20260819-1630.md` returns one commit, `f677a18`
   (its creation). No later commit touches it.

4. **A test fails when either cause's sentence is deleted, and the two failures name different
   causes** — MET, measured (falsifiability rows 1 and 2 below). Deleting the checkout sentence
   reddens `test_cross_invocation_tree_collision_carries_the_checkout_half_of_the_rule` alone;
   deleting the gate sentence reddens
   `test_cross_invocation_machine_contention_carries_the_gate_half_and_its_evidence` alone. Two
   disjoint single-test failures naming different causes.

5. **The section does not claim that isolation cures machine contention** — MET.
   `references/runtime-execution.md:671`: `**Isolation does not cure this** — a second worktree buys
   a second tree, not a second machine.` The guarding test also asserts
   `assertNotRegex(paragraph, r"[Ii]solation (?:fixes|cures|answers) this")`.

6. **The context-budget test stays green with the fixture re-recorded, and no `ceiling_bytes`
   changes** — MET, with a defect noted below.
   `python3 -m unittest tests.test_skill_behaviour.ContextCostTests
   tests.test_skill_behaviour.PerFileClaimInContextBudgetTests` → exit 0,
   `Ran 40 tests in 13.057s`, `OK (skipped=1)`.
   The `review` family's chapter-4-waves-1-2 re-record in
   `tests/fixtures/skill-behaviour/context-budget.json` records
   `references/runtime-execution.md +2,293 B (IMPL-24, IMPL-26)` and `NO BREACH … the ceiling does
   not move`.
   **Fixture mis-attribution (does not change the arithmetic):** IMPL-26's commit `1e60b2b` touched
   `references/review-cycle-scheduling.md`, `review-cycle/SKILL.md` and one test module — never
   `references/runtime-execution.md` — while IMPL-25's `38f2c90` changed that file (+19/-5 lines) and
   is not named in the attribution.

7. **`tools/concurrent_test_run.py` green; five coverage floors, `finding_guard.py check`,
   `ruff format --check`, `ruff check`, `mypy` each exit 0** — DELEGATED, not independently measured.
   The verification sweep owns the full suite, the floors and the quality block and its result is
   authoritative; re-running them here was explicitly forbidden. What I did run at this tree:
   `tests.test_runtime_execution_contract` green (below);
   `python3 references/finding_guard.py check --root . --base HEAD` exit 0 —
   `finding guard: ok (899 findings, 889 cards, 188 open); 834 artifacts in scope, 834 Git-visible,
   0 changed since the base`; `python3 tools/skill_payload_budget.py` exit 0.

#### Test reading

```
$ python3 -m unittest tests.test_runtime_execution_contract
exit=0
Ran 185 tests in 14.298s
OK
```

#### Falsifiability sample

A = 11 new/changed assertions (`git show 38f2c90 -- tests/ | grep -cE '^\+ *self\.assert'`).
S = ceil(sqrt(11)) = 4.

**Route: isolated-worktree (managed probe refused).** The managed route was attempted and the
refusal is measured, not asserted:
`"refusal_reason":"validation-error:ScratchWorkspaceSafetyError:unsafe overlay path:
'<scratchpad>/probe.json'"`, `"allocation_attempted":false`. `run-probes --spec` accepts only a
target-repository-relative path, so using it would require writing the spec file into the tree under
verification. Mutations were therefore applied inside this agent's own isolated worktree at
`16aa807` and restored with a single-path checkout.

| # | Byte-exact product mutation (shipped artifact, never a test) | Command | Measured red set |
|---|---|---|---|
| 1 | `references/runtime-execution.md`: `two measuring runs\nnever share one checkout` → `measuring runs\nare their own business` | `python3 -m unittest tests.test_runtime_execution_contract` | `test_cross_invocation_tree_collision_carries_the_checkout_half_of_the_rule` — 1 failure of 185, exit 1 |
| 2 | same file: `two full gate blocks never run at once regardless of checkout` → `gate blocks are scheduled by whoever gets there first` | same | `test_cross_invocation_machine_contention_carries_the_gate_half_and_its_evidence` — 1 of 185, exit 1 |
| 3 | same file: `**Isolation does not cure this**` → `**Isolation is one option here**` | same | `test_cross_invocation_machine_contention_is_not_cured_by_isolation` — 1 of 185, exit 1 |
| 4 | same file, `two verifications` row, Machine-contention cell: `unsafe while both gate blocks run — serialize them` → `fine while both gate blocks run` | same | `test_cross_invocation_table_classifies_each_pair_under_both_dimensions` (subtest `pair='two verifications'` plus the parent) — 2 of 185, exit 1 |

4 of 4 turned red; no green control. Every mutation restored with `git checkout -- <path>`;
`git status --porcelain` empty after each and at the end of the run, HEAD still `16aa807…`.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** Fixture attribution defect (does not change any figure): tests/fixtures/skill-behaviour/context-budget.json's chapter-4-waves-1-2 record attributes 'references/runtime-execution.md +2,293 B' to '(IMPL-24, IMPL-26)'. IMPL-26's commit 1e60b2b never touched that file (it changed review-cycle-scheduling.md, review-cycle/SKILL.md and one test module), while IMPL-25's 38f2c90 did (+19/-5) and is not named.

---

### IMPL-26 — Give `review-cycle` a derived scheduling step ⚠️

**Status:** `partial` — 6 of 7 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Card commit: `1e60b2b`.
**Outcome: partial (6/7).** Report claimed 7/7 — **disagreement on DoD bullet 4.**

#### DoD checklist

1. **The verbatim reader returns a non-empty list containing the new heading** — MET.
   Reader re-run verbatim → `['## Scheduling the next invocations']` (value at emission `[]`).

2. **The step's output distinguishes `not legal yet`, `legal but conflicting` and
   `deliberately serialised` as three separate reasons** — MET.
   `review-cycle/SKILL.md` scheduling section: "each unscheduled one carries exactly one of three
   reasons, never one "skipped": `not legal yet`, `legal but conflicting`, `deliberately
   serialised`". `references/review-cycle-scheduling.md:65-67` gives one table row per reason with a
   distinct cause and disposition, and `:74-76` a worked three-row schedule carrying all three.

3. **Legality is derived by calling into `references/review-cycle-phase-contract.py`, not by
   restating its rules in prose** — MET. `references/review-cycle-scheduling.md:17`
   "`references/review-cycle-phase-contract.py`, called — never paraphrased"; `:31-34` names
   `classify_open_lineage`, `select_repair_cards`, `plan_implementation_invocation`,
   `plan_verification_invocation`. `test_legality_is_derived_by_calling_the_phase_contract` also
   asserts each named call still exists as `def <name>(` in the contract module.

4. **`python3 tools/skill_payload_budget.py` exits 0 and `TARGET_EXEMPTIONS` is unchanged —
   `review-cycle/SKILL.md` remains at or below 33,000 B** — **NOT MET** on the delivered tree.
   - `python3 tools/skill_payload_budget.py` → exit 0 ✓
   - `TARGET_EXEMPTIONS` unchanged ✓ (the only commit touching `tools/skill_payload_budget.py` this
     round is `18ede85`, whose diff changes `TARGET_BYTES = 33_000` → `TARGET_BYTES = 37_000` plus a
     comment; the exemptions dict is untouched)
   - `review-cycle/SKILL.md` = **33,017 B** ✗ — 17 B **above** the 33,000 B the bullet names.
     The tool exits 0 only because the target was raised to 37,000 B by `18ede85`
     (`feat: raise the skill payload target to 37,000 B [operator-findings-20260903-0825…#OP-01]`),
     a later commit in the same delivery, not because the file is inside 33,000 B.
   The card's own edge case — "`review-cycle/SKILL.md`'s byte count after this card is not greater
   than before it" — is satisfied *at the card's own commit* and violated at the delivered tree:
   32,972 B at guide base `dc65288`; 32,968 B at `1e60b2b~1`; **32,964 B at `1e60b2b`** (the card
   shrank it, exactly as planned); then `d9cd03f` (IMPL-36), `71c5911` (IMPL-43) and `c964fbb`
   ("restore two rule phrases earlier cards compressed away") grew it to 33,017 B. The overage is
   caused by sibling cards, not by IMPL-26, but the bullet is measured against the tree and the tree
   is over.

5. **The context-budget test stays green with the fixture re-recorded, and no `ceiling_bytes`
   changes** — MET. `python3 -m unittest tests.test_skill_behaviour.ContextCostTests
   tests.test_skill_behaviour.PerFileClaimInContextBudgetTests` → exit 0, `Ran 40 tests`,
   `OK (skipped=1)`. `references/review-cycle-scheduling.md` is cited conditionally ("When this step
   runs, read …") so it lands on no mandatory invocation path and adds no measured bytes; the card
   commit correctly leaves `tests/fixtures/skill-behaviour/context-budget.json` untouched.

6. **A test fails if the section claims authority to widen scope or to proceed past a phase-contract
   refusal** — MET, measured (falsifiability row 3).
   `test_the_section_claims_no_scope_or_refusal_authority` and
   `test_dropping_either_boundary_or_claiming_authority_reddens` both go red.

7. **Full gate green** — DELEGATED, not independently measured (sweep-owned). What I ran at this
   tree: `tests.test_review_cycle_change_brief_contract` green (below);
   `python3 references/finding_guard.py check --root . --base HEAD` exit 0;
   `python3 tools/skill_payload_budget.py` exit 0.

#### Test reading

```
$ python3 -m unittest tests.test_review_cycle_change_brief_contract
exit=0
Ran 40 tests in 0.403s
OK
```

#### Falsifiability sample

A = 23 new/changed assertions (`git show 1e60b2b -- tests/ | grep -cE '^\+ *self\.assert'`).
S = ceil(sqrt(23)) = 5.

**Route: isolated-worktree (managed probe refused: `ScratchWorkspaceSafetyError:unsafe overlay
path` — `run-probes --spec` accepts only a target-repository-relative path, so the spec file would
have to be written into the tree under verification).**

| # | Byte-exact product mutation | Command | Measured red set |
|---|---|---|---|
| 1 | `review-cycle/SKILL.md`: heading `## Scheduling the next invocations` → `## Deciding what runs next` | `python3 -m unittest tests.test_review_cycle_change_brief_contract` | 9 failures of 40, incl. `test_the_source_reader_now_finds_a_scheduling_heading`, `test_legality_is_derived_by_calling_the_phase_contract`, `test_the_procedure_is_cited_only_when_the_step_runs`, `test_a_single_candidate_and_no_candidate_both_still_print`, `test_dropping_either_boundary_or_claiming_authority_reddens` |
| 2 | same file: reason word `` `not legal yet` `` → `` `unavailable` `` | same | `test_the_step_carries_three_reasons_it_never_collapses` — 1 of 40 |
| 3 | same file: `It orders only: it never widens scope, and a candidate the contract` → `It orders only, and a candidate the contract` | same | `test_dropping_either_boundary_or_claiming_authority_reddens`, `test_the_section_claims_no_scope_or_refusal_authority` — 2 of 40 |
| 4 | `references/review-cycle-scheduling.md`: `- \`plan_verification_invocation\` ` → `- \`plan_the_verification\` ` | same | `test_legality_is_derived_by_calling_the_phase_contract` (subtest `entry_point='plan_verification_invocation'`) — 1 of 40 |
| 5 | `review-cycle/SKILL.md`: `When this step runs, read` → `Always read` (makes the reference citation unconditional) | same | `test_the_procedure_is_cited_only_when_the_step_runs` — 1 of 40 |

5 of 5 turned red; no green control. Every mutation restored with `git checkout -- <path>`;
`git status --porcelain` empty after each and at the end of the run.

#### Disagreement with the implementation report

`## Card DoD readings` records `IMPL-26 | 7/7`. I measure **6/7**: DoD bullet 4's byte clause fails
at the delivered tree (33,017 B against the 33,000 B the bullet names). The tool's exit 0 does not
carry the bullet, because the target it compares against was raised from 33,000 to 37,000 B by a
different commit in the same round.

**Architecture:** ⚠️ See the unmet Definition-of-Done detail above; where a file outside the card's declared scope moved, or a declared file did not move, it is named there.

**Notes:** Report '## Card DoD readings' records IMPL-26 7/7; I measure 6/7. DoD bullet 4's byte clause fails at the delivered tree: review-cycle/SKILL.md = 33,017 B vs the bullet's 'at or below 33,000 B'. The tool's exit 0 does not carry the bullet — the target it compares against was raised to 37,000 B by 18ede85. The card's own edge case ('byte count after this card is not greater than before it') holds at 1e60b2b (32,964 vs 32,968 B) and is violated only by sibling cards later in the round.

---

### IMPL-27 — Put the fast-forward recovery in the agent's own prompt block ✅

**Status:** `verified` — 8 of 8 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Card commit: `41c7214`.
**Outcome: verified (8/8).** Report claimed 8/8 — agrees. One candidate IV recorded below.

#### DoD checklist

1. **The verbatim reader returns `True`** — MET. Reader re-run verbatim → `True`
   (value at emission `False`; re-read at guide time `False`).

2. **`## Isolated workspace` contains two block quotes the agent prompt must carry: the setup/commit
   rule and the fast-forward recovery** — MET. `references/runtime-execution.md:588-593` is the
   recovery block; `:595-606` is the build-input + setup/commit block (the parser splits blank-line
   separated `>` runs, and the guarding test finds exactly one recovery block and exactly one block
   containing `impl-save/`). The mandate line above them reads "Every agent prompt must carry the
   `## Mandatory HEAD precondition` block below and both verbatim blocks of this section — first the
   fast-forward recovery, phrased for the agent that runs it, then the isolated setup/commit rule".

3. **The recovery block names `git rev-parse HEAD`, `git status --porcelain`,
   `git merge-base --is-ancestor` and `git merge --ff-only`, and says a clean ancestor proceeds** —
   MET. All four commands are present verbatim in `:588-593`, together with
   `report the new HEAD, and **proceed** — a clean ancestor is the expected starting state, not a
   fault` and `Only a **divergent or dirty** tree **stops**`. No `$(` and no `git -C` in the block.

4. **Rule 1 of `## Mandatory HEAD precondition` no longer reads as binding on isolated work, and
   rule 2 still carries the agent's own first action** — MET. Rule 1 now ends "This step obtains the
   base commit and nothing else: which workspace can be checked against it, and when, is rule 2,
   which is where isolated work is answered." Rule 2 reads "For isolated work, no agent workspace
   exists until launch; the agent's first action there is plain `git rev-parse HEAD`, run inside and
   reporting its own workspace rather than the shared checkout."

5. **`STALE_BASE_COMMIT` and `SECOND_INCIDENT_EVIDENCE` still resolve in the reference;
   `test_the_head_precondition_is_mandatory_and_evidenced` passes unchanged** — MET.
   `tests/test_runtime_execution_contract.py:406` `STALE_BASE_COMMIT = "8c86eae"` and `:416`
   `SECOND_INCIDENT_EVIDENCE = "547,175 subagent tokens"`; both strings are present in the
   reference's "Why mandatory, not just detected" paragraph, and the module ran green.

6. **A test fails when either block quote is removed from `## Isolated workspace`** — MET, measured
   (falsifiability rows 1 and 2). Deleting the recovery block and deleting the commit block each
   redden `test_isolated_workspace_carries_the_agent_facing_recovery_block`, and the two are pinned
   independently rather than by one "either is present" assertion (the commit-block deletion also
   reddens `test_cross_invocation_section_does_not_restate_per_agent_isolation`; the recovery-block
   deletion also reddens the finding's own reader test).

7. **The context-budget test stays green with the fixture re-recorded, and no `ceiling_bytes`
   changes** — MET. Budget classes exit 0 (`Ran 40 tests`, `OK (skipped=1)`). The fixture's
   chapter-4-waves-4-6 re-record names `references/review-lifecycle.md +1,058 B (IMPL-27, IMPL-76)`
   and `references/runtime-execution.md +2,450 B (IMPL-27, IMPL-76)` with `NO BREACH`.

8. **Full gate green** — DELEGATED, not independently measured (sweep-owned). What I ran:
   `tests.test_runtime_execution_contract` green; `finding_guard.py check` exit 0;
   `tools/skill_payload_budget.py` exit 0.

#### Test reading

```
$ python3 -m unittest tests.test_runtime_execution_contract
exit=0
Ran 185 tests in 14.298s
OK
```

#### Falsifiability sample

A = 12 new/changed assertions (`git show 41c7214 -- tests/ | grep -cE '^\+ *self\.assert'`).
S = ceil(sqrt(12)) = 4.

**Route: isolated-worktree (managed probe refused: `ScratchWorkspaceSafetyError:unsafe overlay
path` — `run-probes --spec` accepts only a target-repository-relative path, so the spec file would
have to be written into the tree under verification).**

| # | Byte-exact product mutation | Command | Measured red set |
|---|---|---|---|
| 1 | `references/runtime-execution.md`: delete lines 588-594 (the whole recovery block quote and its trailing blank) | `python3 -m unittest tests.test_runtime_execution_contract` | `test_isolated_workspace_carries_the_agent_facing_recovery_block`, `test_the_findings_own_reader_now_returns_true` — 2 of 185, exit 1 |
| 2 | same file: delete lines 600-607 (the setup/commit block quote) | same | `test_isolated_workspace_carries_the_agent_facing_recovery_block`, `test_cross_invocation_section_does_not_restate_per_agent_isolation` — 2 of 185, exit 1 |
| 3 | same file, line 591 only: `and **proceed** — a clean ancestor is` → `and **halt** — a clean ancestor is` | same | **NOTHING — green control.** `Ran 185 tests … OK`, exit 0 |
| 4 | same file: `remote tracking ref such as \`origin/main\`` → `upstream reference` | same | `test_isolated_workspace_carries_the_agent_facing_recovery_block` — 1 of 185, exit 1 |

3 of 4 turned red. Mutation 3 is a **green control** and is reported as a finding about the test, not
as a failure of the card (see below). Every mutation restored with `git checkout -- <path>`;
`git status --porcelain` empty after each and at the end of the run.

#### Candidate IV — the "clean ancestor proceeds" assertion cannot see which branch proceeds

`test_isolated_workspace_carries_the_agent_facing_recovery_block` guards DoD bullet 3's proceed
clause with `self.assertRegex(recovery, r"\bproceed\b", "a clean ancestor must be told to proceed,
not merely to stop")` — an **existence** check over the whole block. The block contains a second,
unrelated `proceed` at line 589 ("If it already equals the expected base, proceed"), which is the
HEAD-already-equal branch, not the clean-ancestor branch. Flipping the clean-ancestor branch itself
to `**halt**` therefore leaves the assertion satisfied by the other occurrence and the whole
185-test module green.

Impact: the exact regression the card exists to prevent — an agent prompt that tells a clean
ancestor to stop instead of fast-forwarding, which the finding measured three times at up to 468,184
subagent tokens for zero cards — can be reintroduced in the shipped block without reddening
anything. The fix is to anchor the assertion to the `--ff-only` sentence (e.g. assert `proceed`
inside the sentence containing `merge --ff-only`) rather than to the block as a whole.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None on the DoD count (report 8/8, measured 8/8).

---

### IMPL-28 — Oblige the author to prove an expected-effect reading can return another value ✅

**Status:** `verified` — 7 of 7 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Card commit: `8b2e70f`.
**Outcome: verified (7/7).** Report claimed 5/7 — **disagreement, in the card's favour.**

#### DoD checklist

1. **The verbatim reader returns a non-empty list containing `references/review-lifecycle.md`** —
   MET. Reader re-run verbatim → `['references/review-lifecycle.md']` (value at emission `[]`).

2. **The section obliges the author to execute the `Read how` at emission and to record that it
   discriminates** — MET. `references/review-lifecycle.md:313-319`, inside `## Expected effects`:
   "Before it is committed, a row's author **executes** the `Read how` and shows it
   **discriminates**: some tree exists, or existed, in which that exact command returns a value
   other than the one recorded. A reading nothing can move is inadmissible for the reason a
   whole-graph count is … For an existence observable the demonstration is the revert-style probe above:
   revert the fix, confirm the named test fails. For a manual reading, name who observed the other
   value. Executing it is the author's obligation, not the checker's, and it adds no cell."

3. **The `## Expected effects` table shape is unchanged at four cells; `finding_guard.py check
   --root . --base HEAD` exits 0 across every committed report** — MET.
   `python3 references/finding_guard.py check --root . --base HEAD` → exit 0,
   `finding guard: ok (899 findings, 889 cards, 188 open); 834 artifacts in scope, 834 Git-visible,
   0 changed since the base`. The section's cell list is still
   `Finding | Observable | Read how | Value at emission`, and the added text is a bullet, not a
   column; `test_the_control_adds_no_cell_to_the_four_cell_table` re-derives the table from the
   section and passes.

4. **A named test in `tests/test_falsifiable_card_contract.py` fails when the new rule is deleted
   from the reference** — MET, measured (falsifiability row 1): deleting the bullet reddens five
   named tests in `ExecutedReadingDiscriminatesTests`.

5. **The context-budget fixture records the new `measured_max_bytes` for `review`, `delivery`,
   `experience` and `memory`, with the component delta attributed to
   `references/review-lifecycle.md`; no `ceiling_bytes` changes** — MET (completed by the
   integrator, not by the card's own commit).
   All four families carry a chapter-4-waves-1-2 re-record whose component delta names
   `references/review-lifecycle.md +1,397 B`; `review` and `delivery` name the card explicitly —
   `references/review-lifecycle.md +1,397 B (IMPL-57 +718 B, IMPL-28 +679 B)`. Every one of those
   four records states `NO BREACH … the ceiling does not move`. The `design` family is unchanged at
   51,416 B, which is the card's own edge case (design-prototype never reads this file).
   Note: the card's commit `8b2e70f` touched only `references/review-lifecycle.md` and
   `tests/test_falsifiable_card_contract.py`, not the fixture — the re-record is the integrator's,
   which is why the worker could not certify this bullet at its own commit.

6. **`python3 tools/skill_payload_budget.py` exits 0** — MET, exit 0 (`review-cycle 33017 B ok`,
   `total: 515676 B`, `target: 37000 B`).

7. **Full gate green** — DELEGATED, not independently measured (sweep-owned). What I ran:
   `tests.test_falsifiable_card_contract` green; `finding_guard.py check` exit 0;
   the two context-budget test classes green; `tools/skill_payload_budget.py` exit 0.

#### Test reading

```
$ python3 -m unittest tests.test_falsifiable_card_contract
exit=0
Ran 83 tests in 1.150s
OK
```

#### Falsifiability sample

A = 12 new/changed assertions (`git show 8b2e70f -- tests/ | grep -cE '^\+ *self\.assert'`).
S = ceil(sqrt(12)) = 4.

**Route: isolated-worktree (managed probe refused: `ScratchWorkspaceSafetyError:unsafe overlay
path` — `run-probes --spec` accepts only a target-repository-relative path, so the spec file would
have to be written into the tree under verification).**

| # | Byte-exact product mutation | Command | Measured red set |
|---|---|---|---|
| 1 | `references/review-lifecycle.md`: delete lines 313-319 (the whole new bullet) | `python3 -m unittest tests.test_falsifiable_card_contract` | `test_a_manual_reading_names_who_observed_the_other_value`, `test_a_reading_no_tree_can_move_is_named_inadmissible`, `test_the_author_executes_the_reading_before_committing_the_row`, `test_the_control_adds_no_cell_to_the_four_cell_table`, `test_the_existence_observable_demonstrates_with_the_revert_probe` — 5 of 83, exit 1 |
| 2 | same file, line 313: `a row's author **executes** the` → `a row's author reads the` | same | `test_the_author_executes_the_reading_before_committing_the_row` — 1 of 83, exit 1 |
| 3 | same file: `the demonstration is the revert-style probe above:` → `the demonstration is the check above:` | same | `test_the_existence_observable_demonstrates_with_the_revert_probe` — 1 of 83, exit 1 |
| 4 | same file: `and it adds no cell.` → `and the row keeps its shape.` | same | `test_the_control_adds_no_cell_to_the_four_cell_table` — 1 of 83, exit 1 |

4 of 4 turned red; no green control. Every mutation restored with `git checkout -- <path>`;
`git status --porcelain` empty after each and at the end of the run.

#### Disagreement with the implementation report

`## Card DoD readings` records `IMPL-28 | 5/7`. I measure **7/7** at the delivered tree. The two
bullets the worker could not certify at its own commit (`8b2e70f` touches neither the fixture nor a
whole-tree gate) are both satisfied at the tree it was integrated into: bullet 5 by the integrator's
chapter-4-waves-1-2 re-record, which names `IMPL-28 +679 B` in `review` and `delivery`, carries the
same `references/review-lifecycle.md +1,397 B` component in `experience` and `memory`, moves no
ceiling, and leaves `design` at 51,416 B; and bullet 3 by `finding_guard.py check --root . --base
HEAD` exit 0 over all 834 artifacts.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** Report '## Card DoD readings' records IMPL-28 5/7; I measure 7/7 at the delivered tree. The card's commit 8b2e70f touches neither the context-budget fixture nor any whole-tree gate, so its worker could not certify bullets 3 and 5 at its own commit; both hold at the integrated tree — bullet 5 by the integrator's chapter-4-waves-1-2 re-record (naming IMPL-28 +679 B in review and delivery, the same review-lifecycle.md +1,397 B component in experience and memory, no ceiling moved, design unmoved at 51,416 B), bullet 3 by finding_guard.py check exit 0 over all 834 artifacts.

---

### IMPL-29 — Split the Node runtime floor from the coverage measurement contract ⚠️

**Status:** `partial` — 6 of 8 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Card commit: `9aeaa79`.
**Outcome: partial (6/8).** Report claimed 7/8 — **disagreement on DoD bullet 3.**
Two green controls recorded as candidate IVs.

#### DoD checklist

1. **The reader returns `gate_accepts` equal to `engines_accepts` for the general path, with the
   coverage major still a single value** — MET *as read*.
   Reader re-run verbatim → `{'engines': '>=22', 'engines_accepts': [22, 24, 26],
   'gate_accepts': [22, 24, 26]}` (value at emission `gate_accepts: [22]`).
   `design-prototype/tools/quality/run-node-coverage.js:20`
   `const COVERAGE_MEASUREMENT_MAJOR = 22;` — one value.
   **But see candidate IV 1: this reader does not actually read the supported set.**

2. **`tests/node_runtime.py` fails on a present-but-unsupported `node` and skips only when `node` is
   absent** — MET as shipped behaviour. `tests/node_runtime.py:94-97` raises
   `unittest.SkipTest("NODE_RUNTIME_ABSENT: …")` only when `shutil.which("node")` is `None`;
   `:110-115` raises `AssertionError("NODE_RUNTIME_WRONG_MAJOR: …")` for a major outside
   `SUPPORTED_NODE_MAJORS`, and `node_major` returns `None` for unparseable input, which is in no
   set. **But see candidate IV 2: no test falsifies this.**

3. **No identifier in the changed code encodes a version number in its name** — **NOT MET.**
   `tests/node_runtime.py:125` still defines `resolve_node_22 = resolve_supported_node`, and two
   live callers still use it: `tests/test_design_prototype_product_contract.py:10,32` and
   `tests/test_prototype_delivery_handoff_contract.py:11,485`. The card's step 2 said "Its resolver
   name encodes a version (`resolve_node_22`); rename it so it does not, and update every caller."
   The implementation kept the alias with a comment arguing the two caller modules sit outside the
   card's declared file scope. That is a stated reason, not the DoD's condition: the identifier
   exists in changed code and encodes a version.
   (The related edge case *is* met: `tests/test_node_runtime_contract.py` restates no literal `22`
   as the supported-set contents — its `22` occurrences are the `node_major` parser cases and the
   CI/workflow pin assertions, which bullet 5 requires to stay.)

4. **`NODE_COVERAGE_RUNTIME_UNSUPPORTED` is byte-identical to its pre-card value** — MET.
   Present at `design-prototype/tools/quality/run-node-coverage.js:152`, same line number and same
   spelling as at `9aeaa79~1:152`.

5. **Every `node-version:` pin in `.github/workflows/tests.yml` and
   `design-prototype/templates/prototype-refresh.yml` is unchanged** — MET.
   `git diff --stat dc65288 HEAD --` over both files is empty. Live values:
   `tests.yml:33` `'22'`, `tests.yml:97` `'22'`, `prototype-refresh.yml:55` `'22'`.

6. **The ratchet's exact major is still 22 and `quality/executable-quality-baseline.json` is
   unmodified** — MET. `COVERAGE_MEASUREMENT_MAJOR = 22`;
   `git log --oneline dc65288..HEAD -- design-prototype/tools/quality/executable-quality-baseline.json`
   returns nothing.

7. **Full gate green** — DELEGATED, not independently measured (sweep-owned). What I ran:
   `tests.test_node_runtime_contract` green; `finding_guard.py check` exit 0.

8. **`npm run test`, `npm run test:coverage`, `npm run lint`, `npm run format:check` each exit 0 on
   the coverage major** — **NOT MEASURED.** The Node gate block is owned by the separate
   authoritative sweep and re-running it here was forbidden; the default `node` on this host is
   v26.0.0 and the coverage major is 22. I make no claim either way. Counted as unmet only in the
   sense of "not evidenced by me"; it is not a measured failure.

**dod_met = 6 of 8** (bullet 3 measured not-met; bullet 8 not measured).

#### Test reading

```
$ python3 -m unittest tests.test_node_runtime_contract
exit=0
Ran 21 tests in 0.244s
OK
```

#### Falsifiability sample

A = 24 new/changed assertions (`git show 9aeaa79 -- tests/ | grep -cE '^\+ *self\.assert'`).
S = ceil(sqrt(24)) = 5.

**Route: isolated-worktree (managed probe refused: `ScratchWorkspaceSafetyError:unsafe overlay
path` — `run-probes --spec` accepts only a target-repository-relative path, so the spec file would
have to be written into the tree under verification).**

| # | Byte-exact product mutation | Command | Measured red set |
|---|---|---|---|
| 1 | `tests/node_runtime.py`: remove `CURRENT_RELEASE_REQUIRED_NODE_MAJOR,` from the `SUPPORTED_NODE_MAJORS` frozenset display (constant definition left in place) | `python3 -m unittest tests.test_node_runtime_contract` | **NOTHING — green control.** `Ran 21 tests … OK`, exit 0 |
| 2 | same file, line 111: `raise AssertionError(` → `raise unittest.SkipTest(` on the unsupported-major branch | same | **NOTHING — green control.** `Ran 21 tests … OK (skipped=3)`, exit 0 |
| 3 | `design-prototype/tools/quality/run-node-coverage.js:20`: `const COVERAGE_MEASUREMENT_MAJOR = 22;` → `= 25;` | same | `test_the_measurement_major_is_a_member_of_the_supported_set` — 1 of 21, exit 1 |
| 4 | same file: `'NODE_COVERAGE_RUNTIME_UNSUPPORTED'` → `'NODE_COVERAGE_RUNTIME_REFUSED'` | same | `test_the_coverage_path_names_exactly_one_measurement_major` — 1 of 21, exit 1 |
| 5 | `tests/node_runtime.py`: `ACTIVE_LTS_REQUIRED_NODE_MAJOR = 24` → `= 25` (admits the EOL line) | same | `test_an_end_of_life_major_above_the_floor_is_not_admitted`, `test_fails_on_a_present_but_unsupported_major_naming_it` — 2 of 21, exit 1 |

3 of 5 turned red; **2 green controls**. Every mutation restored with `git checkout -- <path>`;
`git status --porcelain` empty after each and at the end of the run.

#### Candidate IV 1 — the card's own `Read how` does not read the supported set

Under mutation 1 the resolver admits only `{22, 24}` — the exact regression this card exists to
prevent, narrowing the general path back below what `engines.node` declares — and the card's
published observable still reports a full pass:

```
$ python3 -c "…re.findall(r'REQUIRED_NODE_MAJOR[ :=]+(\d+)', src)…"
{'engines': '>=22', 'engines_accepts': [22, 24, 26], 'gate_accepts': [22, 24, 26]}
$ python3 -c "from tests.node_runtime import SUPPORTED_NODE_MAJORS; print(sorted(SUPPORTED_NODE_MAJORS))"
[22, 24]
```

The regex matches the three *constant definitions*
(`ENGINES_FLOOR_/ACTIVE_LTS_/CURRENT_RELEASE_REQUIRED_NODE_MAJOR = 22/24/26`), never the frozenset
membership. `tests/node_runtime.py:40-44` argues the constants exist precisely so the published
observable can see them, and closes only the direction where a set display hides *more* majors than
the reader sees; the opposite direction — constants left defined while the set drops one — is
unguarded by the reader and, per mutation 1, by every test in the module. This is exactly the
non-discriminating reading IMPL-28 added a rule against in the same round.

#### Candidate IV 2 — nothing falsifies the fail-not-skip rule

Under mutation 2 the unsupported-major branch degrades from `AssertionError` to `SkipTest` and the
module still prints `OK`, only with `skipped=3`. The module docstring names this exact hazard
("a silent skip on such a host let a suite with fewer collected tests still print `OK`") and DoD
bullet 2 asserts the behaviour, but no assertion distinguishes a raise from a skip: the tests that
would catch it are themselves skipped by the mutation. A guard would have to assert the raised type
(e.g. `assertRaises(AssertionError)` where a `SkipTest` would otherwise propagate as a skip).

#### Disagreement with the implementation report

`## Card DoD readings` records `IMPL-29 | 7/8`. I measure **6/8**: DoD bullet 3 ("No identifier in
the changed code encodes a version number in its name") is not met — `resolve_node_22` survives at
`tests/node_runtime.py:125` with two live callers. Bullet 8 (the four npm commands on the coverage
major) I did not measure at all; the sweep owns it.

**Architecture:** ⚠️ See the unmet Definition-of-Done detail above; where a file outside the card's declared scope moved, or a declared file did not move, it is named there.

**Notes:** Report '## Card DoD readings' records IMPL-29 7/8; I measure 6/8. DoD bullet 3 ('No identifier in the changed code encodes a version number in its name') is NOT met — resolve_node_22 survives at tests/node_runtime.py:125 with two live callers. DoD bullet 8 (npm test / test:coverage / lint / format:check on the coverage major) I did not measure at all; the sweep owns it, so it is neither confirmed nor refuted here.

---

### IMPL-30 — Prove the protected-admission producer against real native records ⚠️

**Status:** `partial` — 5 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Card commit: `f1259f5`.
**Outcome: partial (5/6).** Report claimed 5/6 — agrees on the count and on which bullet fails.

#### DoD checklist

1. **At least one Claude adapter test and one Codex adapter test read their input from a committed
   fixture file captured from a real runtime, not from a dict literal in the test body** — MET.
   New fixtures `tests/fixtures/protected-runtime-record/claude-subagent-transcript.jsonl` (6,522 B,
   14 records) and `tests/fixtures/protected-runtime-record/codex-rollout.jsonl` (3,073 B, 12
   records), added by `f1259f5`. `CapturedNativeRecordTests` reads them:
   `test_captured_claude_transcript_yields_agent_id_not_parent_session` (`:1041`),
   `test_captured_claude_transcript_cut_at_a_tool_use_reads_blocked` (`:1098`),
   `test_captured_codex_rollout_reads_model_and_effort_from_payload` (`:1152`),
   `test_captured_fixtures_carry_no_text_tool_output_or_filesystem_path` (`:1208`),
   `test_cli_hands_the_captured_fixtures_across_runtimes_and_blocks_on_a_gap` (`:1257`).
   The Claude fixture satisfies the card's own fixture edge case: `agentId`
   `a866eb2d5045ef0b9` differs from `sessionId` `06484282-62cb-47cc-91ef-23d807bb2592`, so it can
   demonstrate the precedence (proved by mutation 1 below).

2. **The committed fixtures contain no message text content, no tool output and no absolute
   filesystem path** — MET, and independently falsified (mutations 2 and 3). Every `message.content`
   entry is a bare `{"type": …}` marker; no `text` key, no `tool_result` payload, no `/Users/…` or
   `cwd`. `test_captured_fixtures_carry_no_text_tool_output_or_filesystem_path` reddens per-fixture
   subtests when either is reintroduced.

3. **The implementation report records both producer runs' exit statuses and stderr verbatim, plus
   one cross-runtime `--writer-native` run** — **NOT MET.**
   `grep -n "writer-native\|protected_runtime_record.py --runtime\|--native"` over
   `docs/impl-guides/merged-review-v5-impl-report-20260903-1300.md` returns **zero** matches;
   `grep -n "protected_runtime_record\|producer run\|exit status"` returns exactly one line — the
   `## Card results` row (`:79`). The report carries no producer exit status, no stderr, and no
   `--writer-native` run for this card. The card's step 3 required these runs against the
   *unredacted* originals, and its own "not testable" note names that record as the only evidence
   that the fixtures are captures rather than hand-written files. With it absent, nothing in the
   delivery distinguishes a real capture from a synthetic one — which is the exact failure the card
   exists to close.

4. **Every `BLOCKED:` coordinate name and every error identifier in
   `tools/protected_runtime_record.py` is byte-identical to its pre-card value** — MET, structurally:
   `f1259f5` does not touch that file at all (it changed two fixtures and one test module), and
   `git log --oneline -1 -- tools/protected_runtime_record.py` returns `7f50b11` from a **prior**
   round. `git log --oneline dc65288..HEAD -- tools/protected_runtime_record.py` is empty, so the
   producer is unchanged for the whole delivery.

5. **All existing tests in `tests/test_protected_runtime_record.py` still pass, including
   `test_claude_transcript_yields_agent_id_not_parent_session` and
   `test_codex_rollout_reads_model_and_effort_from_payload`** — MET.
   `Ran 22 tests … OK`, and both named tests are present (`:404`, `:500`) and green.

6. **Full gate green** — DELEGATED, not independently measured (sweep-owned). What I ran:
   `tests.test_protected_runtime_record` green; `finding_guard.py check` exit 0.

#### Test reading

```
$ python3 -m unittest tests.test_protected_runtime_record
exit=0
Ran 22 tests in 0.213s
OK
```

#### Falsifiability sample

A = 34 new/changed assertions (`git show f1259f5 -- tests/ | grep -cE '^\+ *self\.assert'`).
S = ceil(sqrt(34)) = 6.

**Route: isolated-worktree (managed probe refused: `ScratchWorkspaceSafetyError:unsafe overlay
path` — `run-probes --spec` accepts only a target-repository-relative path, so the spec file would
have to be written into the tree under verification).**

| # | Byte-exact product mutation | Command | Measured red set |
|---|---|---|---|
| 1 | Claude fixture: every `"agentId": "a866eb2d5045ef0b9"` → `"agentId": "06484282-62cb-47cc-91ef-23d807bb2592"` (makes it equal `sessionId`) | `python3 -m unittest tests.test_protected_runtime_record` | `test_captured_claude_transcript_yields_agent_id_not_parent_session`, `test_captured_claude_transcript_cut_at_a_tool_use_reads_blocked`, `test_cli_hands_the_captured_fixtures_across_runtimes_and_blocks_on_a_gap` — 3 of 22, exit 1 |
| 2 | Claude fixture: `{"type": "text"}` → `{"type": "text", "text": "final answer"}` | same | `test_captured_fixtures_carry_no_text_tool_output_or_filesystem_path` (subtest `fixture='claude-subagent-transcript.jsonl'`) — 1 of 22, exit 1 |
| 3 | Codex fixture: `"source": "vscode"` → `"source": "vscode", "cwd": "/Users/botmateusz/workspaces/claude"` | same | `test_captured_fixtures_carry_no_text_tool_output_or_filesystem_path` (subtest `fixture='codex-rollout.jsonl'`) — 1 of 22, exit 1 |
| 4 | `tools/protected_runtime_record.py`: `_codex_model` reduced to `return _record_value(record, "model")` (delete the `payload` / `collaboration_mode.settings` descent, lines 921-926) | same | 12 tests, incl. `test_captured_codex_rollout_reads_model_and_effort_from_payload`, `test_codex_rollout_reads_model_and_effort_from_payload` (4 subtests), `test_codex_rollout_aborted_last_turn_is_blocked_and_still_validates`, `test_cli_hands_the_captured_fixtures_across_runtimes_and_blocks_on_a_gap` — exit 1 (5 failures, 7 errors) |
| 5 | same file, line 1060: `_first_text(records, "agentId")` → `_first_text(records, "sessionId", "session_id")` (drops the `agentId` precedence rung) | same | 12 tests, incl. `test_cross_runtime_handover_produces_one_validating_record`, `test_claude_transcript_without_a_returned_answer_is_blocked` (3 subtests) — exit 1 (5 failures, 7 errors) |
| 6 | same file, line 873: delete ` or message.get("stop_reason") == "tool_use"` | same | `test_captured_claude_transcript_cut_at_a_tool_use_reads_blocked` — 1 of 22, exit 1 |

6 of 6 turned red; no green control. Every mutation restored with `git checkout -- <path>`;
`git status --porcelain` empty after each and at the end of the run.

**Note on mutation 6 vs. the report's deviation 14.** The report records that IMPL-30's `E2` walk
returned `green-control` on its first pass — the `stop_reason == "tool_use"` guard in
`_claude_returned` had no falsifying test anywhere in the module — and `match` only after the
fixture-backed test was added. My re-measurement at the delivered tree returns `match` with a single
named failure, which independently confirms the gap the round found in its own evidence is closed at
this commit.

**Architecture:** ⚠️ See the unmet Definition-of-Done detail above; where a file outside the card's declared scope moved, or a declared file did not move, it is named there.

**Notes:** Agrees with the report's 5/6 count and, as far as the report states anything, on which bullet fails. Measured directly: DoD bullet 3 is NOT met — grep for 'writer-native', 'protected_runtime_record.py --runtime' and '--native' over docs/impl-guides/merged-review-v5-impl-report-20260903-1300.md returns ZERO matches, and grep for 'protected_runtime_record|producer run|exit status' returns exactly one line, the ## Card results row at :79. The report records no producer exit status, no stderr and no cross-runtime --writer-native run. The card's own 'not testable' note names those runs against the unredacted originals as the only evidence that the committed fixtures are captures rather than hand-written files, so with them absent nothing in the delivery distinguishes a capture from a synthetic substitute — the exact failure the card exists to close.

---

### IMPL-31 — Pin the walkthrough's `Recommendation:` template line inside the section its own reader slices ✅

**Status:** `verified` — 6 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-31`
- Measured tree: `16aa807d5b5ece70ec951d9e2f4432cb3509c095` (worktree `/Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_6aa716e9-07a-7`, ff-only from origin/main)
- Card commit named by the report: `88502c9`
- Outcome: **verified**

#### Definition of Done — 6/6 met

| # | DoD bullet | Result | Evidence |
|---|---|---|---|
| 1 | Reader returns `recommendation_field` ≥ 1 and `recommendation_reason_field` ≥ 1 | met | card `Read how` re-run verbatim, exit 0: `{'recommendation_field': 2, 'recommendation_reason_field': 2, 'short_code_field': 1, 'all_recommended': 3, 'eli5_field': 1}` |
| 2 | Deleting the `Recommendation:` line from the decision template reddens `tests.test_guide_me_contract` | met | mutation M1 below — exit 1, `FAILED (failures=1, errors=1)` |
| 3 | Moving the recommendation paragraph out of the Step-4 slice reddens | met | mutation M3 below — relocation into `## Edge cases`, exit 1 |
| 4 | Existing tests pass | met | `python3 -m unittest tests.test_guide_me_contract -v` → `Ran 11 tests in 0.016s` / `OK` / exit 0 |
| 5 | New tests cover the change | met | `tests/test_guide_me_contract.py:184` adds `assertIn("Recommendation:", template)` (template-scoped, was whole-file only); `:190-198` adds `"Recommendation:"` to the mutation tuple; new test `test_recommendation_fields_are_pinned_inside_the_step_four_slice` at `:222-241` with helpers `step_four_slice` (`:61`) and `has_step_four_recommendation` (`:68`) |
| 6 | Linting / CI passes | met (local; repo CI is documented red) | `python3 -m ruff format --check tests/test_guide_me_contract.py …` → `3 files already formatted`, exit 0; `python3 -m ruff check …` → `All checks passed!`, exit 0 |

#### Test reading

```
python3 -m unittest tests.test_guide_me_contract -v
Ran 11 tests in 0.016s
OK
exit=0
```

#### Falsifiability sample

- A = 9 new/changed assertions (1 template-scoped `assertIn`, 1 new mutation-tuple case, 7 assertions inside the new section-scoped test). S = ceil(sqrt(9)) = 3.
- Route: **isolated-worktree**. The managed probe was attempted once and refused:
  `ScratchWorkspaceSafetyError:probe spec must exist as a regular source file: python3 -m unittest tests.test_guide_me_contract`
  (`references/scratch_workspace.py run-probes --owner verifier:ch4c`, `admitted:false`,
  `allocation_attempted:false`). Mutations were therefore applied to the shipped artifact inside this
  agent's own isolated worktree and restored byte-identically.
- All mutations target the **shipped artifact** `guide-me/SKILL.md`, never the test.

| Mutation | Change | Exit | Measured red set |
|---|---|---|---|
| M1 | delete the template line `Recommendation: A — only when evidence leaves a real choice and this option has the best evidenced cost/benefit` | 1 | `FAIL test_renderer_contract_requires_eli5_and_recommendation_reason`, `ERROR test_recommendation_is_emitted_below_the_options_table` |
| M2 | delete the template line `Recommendation reason: the evidence-based cost/benefit reason, including any uncertainty` | 1 | `FAIL test_renderer_contract_requires_eli5_and_recommendation_reason`, `ERROR test_recommendation_is_emitted_below_the_options_table` |
| M3 | cut both recommendation lines out of Step 4 and paste them verbatim under `## Edge cases` | 1 | `FAIL test_renderer_contract_requires_eli5_and_recommendation_reason`, `ERROR test_recommendation_is_emitted_below_the_options_table` |

No mutation was a green control. Restoration proven: `git status --porcelain` empty, `git rev-parse HEAD` = `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

#### Note on what the section-scoped guard actually catches

`has_step_four_recommendation` counts `Recommendation:` inside the Step-4 slice, and the slice holds
**two** copies — the template line and the prose sentence beginning `` `Recommendation:` is `none — evidence
forecloses the choice` ``. So M1 and M3 leave `has_step_four_recommendation` **True**; what turned red
them is the template-scoped `assertIn` this card added at `:184`. That is the card's own step 1, and
it is what closes the gap the Context describes; the section-scoped assertion (step 2) only fires
when *both* copies leave the slice. The DoD is met either way, but the load-bearing half is step 1,
not step 2.

#### Disagreements with the implementation report

None. The report's reading (`## Card readings` row `IMPL-31`) and its `6/6` DoD figure both reproduce.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None. Report reading and 6/6 DoD figure both reproduce.

---

### IMPL-32 — Render the option code as a `Code:` field so the finding's own observable moves off zero ✅

**Status:** `verified` — 6 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-32`
- Measured tree: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- Card commit named by the report: `18cf7b9`
- Outcome: **verified**

#### Definition of Done — 6/6 met

| # | DoD bullet | Result | Evidence |
|---|---|---|---|
| 1 | Reader returns `short_code_field` ≥ 1 with the other four fields still ≥ 1 | met | `{'recommendation_field': 2, 'recommendation_reason_field': 2, 'short_code_field': 1, 'all_recommended': 3, 'eli5_field': 1}`, exit 0 |
| 2 | `\| Code \| Option \| What happens \| What it costs or forecloses \|` still present verbatim, so `test_answer_surface_preserves_precise_fields_and_adds_compact_fields` keeps passing | met | header row present in the Step-4 fence; that test is among the 11 that pass |
| 3 | Removing the new `Code:` field from the template reddens `tests.test_guide_me_contract` | met | mutations M1 and M2 below |
| 4 | Existing tests pass | met | `Ran 11 tests in 0.016s` / `OK` / exit 0 |
| 5 | New tests cover the change | met | `tests/test_guide_me_contract.py:189` `assertIn("Code:", template)`; `:195` adds `"Code:"` to the mutation tuple; `:154` adds `"Code:"` to `has_answer_surface`'s marker set |
| 6 | Linting / CI passes | met (local) | ruff format + ruff check both exit 0 |

#### Product change measured

`guide-me/SKILL.md` Step-4 ```` ```text ```` fence now carries, additively:

```
Code: the full codes this block displays, in order — D1-A, D1-B, D1-C — one of which is the whole reply
```

The option table header is unchanged.

#### Attribution of the observable move

Same reader, run against the pre-card blob `18cf7b9^:guide-me/SKILL.md`:
`{'short_code_field': 0, 'recommendation_field': 2, 'all_recommended': 3, 'eli5_field': 1}`.
At the delivery tree `short_code_field` is `1`. The 0 → 1 move is attributable to this card and to no
other, exactly as the card's integration scenario requires.

#### Test reading

```
python3 -m unittest tests.test_guide_me_contract -v
Ran 11 tests in 0.016s
OK
exit=0
```

#### Falsifiability sample

- A = 2 new/changed assertions (`assertIn("Code:", template)`; the new mutation-tuple case). S = ceil(sqrt(2)) = 2.
- Route: **isolated-worktree** (managed probe refused: `ScratchWorkspaceSafetyError:probe spec must exist as a regular source file: python3 -m unittest tests.test_guide_me_contract`).

| Mutation | Change to `guide-me/SKILL.md` | Exit | Measured red set |
|---|---|---|---|
| M1 | delete the whole `Code: the full codes this block displays…` line | 1 | `FAIL test_renderer_contract_requires_eli5_and_recommendation_reason` |
| M2 | reword the field label `Code:` → `Codes -` (spelling-only, field still present in prose) | 1 | `FAIL test_renderer_contract_requires_eli5_and_recommendation_reason` |

Neither was a green control. Restored byte-identically; `git status --porcelain` empty.

#### Disagreements with the implementation report

None. The report's `short_code_field: 1` and its base reading of `0` both reproduce.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None.

---

### IMPL-33 — Bind the `all-recommended` bulk contract to the Step-4 section rather than the whole file ✅

**Status:** `verified` — 7 of 7 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-33`
- Measured tree: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- Card commit named by the report: `ad0ae54`
- Outcome: **verified**

#### Definition of Done — 7/7 met

| # | DoD bullet | Result | Evidence |
|---|---|---|---|
| 1 | Reader returns `all_recommended` ≥ 1 | met | `all_recommended: 3`, exit 0 |
| 2 | Cutting the bulk paragraph out of `## Step 4` and pasting it verbatim under `## Edge cases` reddens | met | mutation M3 below — exit 1, 5 tests red |
| 3 | Dropping any one of the six documented exclusions reddens | met | mutation M1 (`an authority decision`) reddens `test_bulk_contract_is_pinned_inside_the_step_four_slice`; the in-test loop `test_dropping_one_documented_exclusion_reddens_the_contract` (`:342-350`) performs the same product mutation for all six `BULK_EXCLUSIONS` against the real `SKILL` text and passes |
| 4 | `accepts_bulk`'s existing fixture assertions unchanged and still pass | met | `git show ad0ae54` touches only the closing `assertIn` of `test_all_recommended_is_only_available_for_wholly_recommendable_fixtures`; every `accepts_bulk(...)` assertion is byte-identical, and the test passes |
| 5 | Existing tests pass | met | `Ran 11 tests in 0.016s` / `OK` / exit 0 |
| 6 | New tests cover the change | met | whole-file `assertIn("all-recommended", SKILL)` replaced by `assertIn("all-recommended", step_four_slice(SKILL))` at `:325`; `literal token` and `mixed walkthrough removes the bulk route` re-scoped onto `normalized(step_four_slice(SKILL))` at `:330-332`; new membership-shape test `test_bulk_contract_is_pinned_inside_the_step_four_slice` (`:334`), plus `test_dropping_one_documented_exclusion_reddens_the_contract` (`:342`) and `test_relocating_the_bulk_paragraph_out_of_step_four_reddens` (`:351`); helpers `BULK_EXCLUSIONS`, `bulk_paragraph`, `has_step_four_bulk_contract` at `:75-105` |
| 7 | Linting / CI passes | met (local) | ruff format + ruff check exit 0 |

#### Test reading

```
python3 -m unittest tests.test_guide_me_contract -v
Ran 11 tests in 0.016s
OK
exit=0
```

#### Falsifiability sample

- A = 9 new/changed assertions (3 re-scoped `assertIn`s + 6 in the three new tests). S = ceil(sqrt(9)) = 3.
- Route: **isolated-worktree** (managed probe refused: `ScratchWorkspaceSafetyError:probe spec must exist as a regular source file: python3 -m unittest tests.test_guide_me_contract`).

| Mutation | Change to `guide-me/SKILL.md` | Exit | Measured red set |
|---|---|---|---|
| M1 | drop the `an authority decision, ` exclusion from the bulk paragraph | 1 | `FAIL test_bulk_contract_is_pinned_inside_the_step_four_slice` |
| M2 | replace the literal-token clause with `` `all-recommended` is exact. `` | 1 | `FAIL test_bulk_contract_is_pinned_inside_the_step_four_slice`, `FAIL test_codes_are_walkthrough_unique_and_bulk_token_is_literal`, `ERROR test_dropping_one_documented_exclusion_reddens_the_contract`, `ERROR test_relocating_the_bulk_paragraph_out_of_step_four_reddens` |
| M3 | cut the whole bulk paragraph out of Step 4 and paste it verbatim under `## Edge cases` | 1 | the four above **plus** `FAIL test_all_recommended_is_only_available_for_wholly_recommendable_fixtures` |

M3 is the exact scenario the finding names: `all-recommended` is still present in the file, and the
re-scoped assertion is what fails. No mutation was a green control. Restored byte-identically;
`git status --porcelain` empty.

#### Disagreements with the implementation report

None.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None.

---

### IMPL-34 — Pin the ELI5 field as a restatement that never displaces the evidence and consequence table ✅

**Status:** `verified` — 6 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-34`
- Measured tree: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- Card commit named by the report: `c591941`
- Outcome: **verified**

#### Definition of Done — 6/6 met (the guide carries 6 checkboxes, not 7)

| # | DoD bullet | Result | Evidence |
|---|---|---|---|
| 1 | Reader returns `eli5_field` ≥ 1 | met | `eli5_field: 1`, exit 0 |
| 2 | Deleting `restatement, not a replacement` from the decision template reddens | met | mutation M1 below — exit 1, 2 tests red |
| 3 | A template that keeps `ELI5:` but drops `Evidence:`, `Affects:` or the option-table header row reddens | met | mutations M2 and M3 below; the in-test loop over `ELI5_PRECISE_COMPANIONS` (`:209-216`) covers the third companion (the table header row) against the real template and passes |
| 4 | Existing tests pass | met | `Ran 11 tests in 0.016s` / `OK` / exit 0 |
| 5 | New tests cover the change | met | `ELI5_RESTATEMENT_CLAUSE` and `ELI5_PRECISE_COMPANIONS` + `has_eli5_restatement_without_displacement` at `:125-144`; `assertIn(ELI5_RESTATEMENT_CLAUSE, template)` at `:187`; the clause added to the mutation tuple at `:196`; new test `test_eli5_never_displaces_the_evidence_and_consequence_table` at `:205-219` including the ELI5-only fixture |
| 6 | Linting / CI passes | met (local) | ruff format + ruff check exit 0 |

#### Test reading

```
python3 -m unittest tests.test_guide_me_contract -v
Ran 11 tests in 0.016s
OK
exit=0
```

#### Falsifiability sample

- A = 7 new/changed assertions. S = ceil(sqrt(7)) = 3.
- Route: **isolated-worktree** (managed probe refused: `ScratchWorkspaceSafetyError:probe spec must exist as a regular source file: python3 -m unittest tests.test_guide_me_contract`).

| Mutation | Change to `guide-me/SKILL.md` | Exit | Measured red set |
|---|---|---|---|
| M1 | delete `; this is a restatement, not a replacement` from the `ELI5:` template line | 1 | `FAIL test_eli5_never_displaces_the_evidence_and_consequence_table`, `FAIL test_renderer_contract_requires_eli5_and_recommendation_reason` |
| M2 | delete the `Evidence:` line from the template (ELI5 kept) | 1 | `FAIL test_eli5_never_displaces_the_evidence_and_consequence_table`, `FAIL test_answer_surface_preserves_precise_fields_and_adds_compact_fields (field='Evidence:')` |
| M3 | delete the `Affects:` line from the template (ELI5 kept) | 1 | `FAIL test_eli5_never_displaces_the_evidence_and_consequence_table`, `FAIL test_answer_surface_preserves_precise_fields_and_adds_compact_fields (field='Affects:')` |

No mutation was a green control. Restored byte-identically; `git status --porcelain` empty.

#### Observation on the mutation-loop weakening (not a DoD failure)

`c591941` changed the shared mutation loop's predicate from
`assertFalse(has_answer_surface(mutated))` to
`assertFalse(has_answer_surface(mutated) and has_eli5_restatement_without_displacement(mutated))`.
An `and` is satisfied by either conjunct being false, so that one loop is now weaker for the four
pre-existing entries than it was before this card. It is not load-bearing here — each of those
fields is separately pinned by its own `assertIn` against `template` two lines above, and all three
product mutations above turned red — but it is a real, if latent, loosening of an existing assertion,
recorded because it was not noted anywhere in the implementation report.

#### Disagreements with the implementation report

- **DoD denominator.** The report's `## Card DoD readings` row states `7/7` against a guide count of
  `6`, and flags the mismatch itself (`**no** — enumerations differ`, elaborated in deviation 13).
  My count of `- [ ]` bullets under `#### Definition of Done` in the guide is **6**, so I record
  `6/6`. Report value: `7/7`. Measured value: `6/6`. Same substance, different enumeration; no bullet
  is unmet either way.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** DoD denominator: the report's `## Card DoD readings` row states 7/7 against a guide count of 6 and flags it itself ('no — enumerations differ', deviation 13). Counting `- [ ]` bullets under `#### Definition of Done` in the guide gives 6, so I record 6/6. Report value 7/7, measured value 6/6; no bullet is unmet under either enumeration.

---

### IMPL-35 — Pin the receipt-producing launch-call line the pre-admission blocked form actually prints ✅

**Status:** `verified` — 7 of 7 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-35`
- Measured tree: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- Card commit named by the report: `c77f850`
- Outcome: **verified**

#### Definition of Done — 7/7 met

| # | DoD bullet | Result | Evidence |
|---|---|---|---|
| 1 | Reader returns `blocked_launch_call: True` with `capability_preflight: True` unchanged | met | card `Read how` re-run verbatim, exit 0: `{'capability_preflight': True, 'blocked_launch_call': True}` |
| 2 | Deleting `- **Receipt-producing launch call:**` from `references/runtime-execution.md` reddens | met | mutation M1 below — exit 1 |
| 3 | Deleting `- **Missing admission coordinate:**` from the same block reddens | met | mutation M2 below — exit 1 |
| 4 | `test_pre_admission_block_is_narrow_and_mutually_exclusive`'s per-fragment mutation subtests all still redden, including the two new fragments | met | the test iterates `*(("runtime", item) for item in PRE_ADMISSION_BLOCKED_RUNTIME_FRAGMENTS)` at `tests/test_runtime_execution_contract.py:3184`, applying `replace_one_normalized_phrase` per fragment and asserting a non-empty defect list; the two new fragments are tuple members at `:126-127`, so they are iterated; the test passes in the green run |
| 5 | Existing tests pass | met | `python3 -m unittest tests.test_runtime_execution_contract` → `Ran 185 tests in 27.491s` / `OK` / exit 0 |
| 6 | New tests cover the change | met | `PRE_ADMISSION_BLOCKED_RUNTIME_FRAGMENTS` at `:121` gains the two literal template lines `- **Missing admission coordinate:** \`{exact direct-record or direct_launch_receipt key}\`` and `- **Receipt-producing launch call:** \`{exact selected preflight launch call}\``, consumed by `pre_admission_blocked_document_defects` (`:2753-2762`) and mutated per fragment by `:3177` |
| 7 | Linting / CI passes | met (local) | ruff format + ruff check on the touched module exit 0 |

#### Reference lines measured at the delivery commit

```
references/runtime-execution.md:238  - **Missing admission coordinate:** `{exact direct-record or direct_launch_receipt key}`
references/runtime-execution.md:239  - **Receipt-producing launch call:** `{exact selected preflight launch call}`
```

#### Test reading

```
python3 -m unittest tests.test_runtime_execution_contract
Ran 185 tests in 27.491s
OK
exit=0
```

#### Falsifiability sample

- A = 2 new assertions-in-effect (two fragments, each producing its own defect string and its own mutation subtest). S = ceil(sqrt(2)) = 2.
- Route: **isolated-worktree** (managed probe refused: `ScratchWorkspaceSafetyError:probe spec must exist as a regular source file: python3 -m unittest tests.test_guide_me_contract`).
- Mutations target the shipped reference `references/runtime-execution.md`, never the test.

| Mutation | Change | Exit | Measured red set |
|---|---|---|---|
| M1 | delete the `- **Receipt-producing launch call:** …` template line | 1 | `FAIL DirectProtectedAdmissionRecordTests.test_pre_admission_block_is_narrow_and_mutually_exclusive` (`Ran 185 tests`, `FAILED (failures=1)`) |
| M2 | delete the `- **Missing admission coordinate:** …` template line | 1 | `FAIL DirectProtectedAdmissionRecordTests.test_pre_admission_block_is_narrow_and_mutually_exclusive` (`Ran 185 tests`, `FAILED (failures=1)`) |

Neither was a green control; this is the exact mutation the card's Context says was previously
invisible (the prose fragment spells it hyphenated, `receipt-producing launch-call field occurs
exactly once`, and does not match the template line). Restored byte-identically; `git status
--porcelain` empty.

#### Disagreements with the implementation report

None. The report's own note that the reader was already `True` before the card (the reader is
reference-text-only) is correct — the card's deliverable is the guard, and the guard is measured live
above.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None. The report's own note that the reader was already True pre-card (it is reference-text-only) is correct and does not weaken the card, whose deliverable is the guard — measured live above.

---

### IMPL-36 — Give the autonomous loop's progress measure a branch-aware read beside the open set ✅

**Status:** `verified` — 7 of 7 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-36`
- Measured tree: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- Card commit named by the report: `d9cd03f`
- Outcome: **verified**

#### Definition of Done — 7/7 met

| # | DoD bullet | Result | Evidence |
|---|---|---|---|
| 1 | Reader returns a non-empty `loop-measure-ref-reach` while `open-threads-sweep` still reads `--no-merged,branch,rev-list` | met | card `Read how` re-run verbatim (pipe decoded), exit 0: `loop-measure-ref-reach=--no-merged,branch,rev-list of 15; open-threads-sweep=--no-merged,branch,rev-list of 15` |
| 2 | `review-cycle/SKILL.md` step 3 states that the parked read is read-only and checks nothing out | met | `review-cycle/SKILL.md:321-322` — "Beside it run the **read-only parked read, checking nothing out**: `git branch --no-merged HEAD --format='%(refname:short)'`, then `git rev-list --count HEAD..<branch>`" |
| 3 | Deleting either new command from `review-cycle/SKILL.md` reddens `tests.test_lightweight_contract` | met | mutations M1 and M2 below |
| 4 | Deleting `git branch --no-merged HEAD` from `open-threads/SKILL.md` still reddens its existing assertion | met | mutation M3 below — `FAIL test_open_threads_sweeps_unmerged_lifecycle_branches`, i.e. the sibling sweep was not removed to satisfy this card |
| 5 | Existing tests pass | met | `python3 -m unittest tests.test_lightweight_contract` → `Ran 70 tests in 30.584s` / `OK` / exit 0 |
| 6 | New tests cover the change | met | new `test_review_cycle_loop_measure_reads_parked_delivery` at `tests/test_lightweight_contract.py:1072-1092`: asserts `git branch --no-merged HEAD`, `rev-list --count`, and, on the sliced step-3 text, `read-only`, `checking nothing out`, `not re-planned` plus the regex `parked ref is reported` |
| 7 | Linting / CI passes | met (local) | ruff format + ruff check exit 0 |

#### Attribution of the observable move

The reader unions an AST scan of `references/finding_guard.py` with a text scan of
`review-cycle/SKILL.md`. Measured at the delivery commit:

- `finding_guard.py` AST half = `[]` — unchanged, as DoD edge case 4 requires.
- `review-cycle/SKILL.md` at the pre-card blob `d9cd03f^` scans `[]`; at the delivery commit it
  scans `--no-merged, branch, rev-list`.

So the whole non-empty left half comes from `review-cycle/SKILL.md`, and `open-threads-sweep` is
unchanged — the move is attributable to this card and not to deleting the sibling.

#### Test reading

```
python3 -m unittest tests.test_lightweight_contract
Ran 70 tests in 30.584s
OK
exit=0
```

#### Falsifiability sample

- A = 6 new assertions in `test_review_cycle_loop_measure_reads_parked_delivery`. S = ceil(sqrt(6)) = 3.
- Route: **isolated-worktree** (managed probe refused: `ScratchWorkspaceSafetyError:probe spec must exist as a regular source file: python3 -m unittest tests.test_guide_me_contract`).
- Mutations target the shipped skill files, never the test.

| Mutation | Change | Exit | Measured red set |
|---|---|---|---|
| M1 | `review-cycle/SKILL.md`: replace `` `git branch --no-merged HEAD --format='%(refname:short)'` `` with `the unmerged branch list` | 1 | `FAIL test_review_cycle_loop_measure_reads_parked_delivery` |
| M2 | `review-cycle/SKILL.md`: replace `` `git rev-list --count HEAD..<branch>` `` with `a count of commits ahead` | 1 | `FAIL test_review_cycle_loop_measure_reads_parked_delivery` |
| M3 | `open-threads/SKILL.md`: replace `` `git branch --no-merged HEAD --format='%(refname:short)'` `` with `the unmerged branch list` | 1 | `FAIL test_open_threads_sweeps_unmerged_lifecycle_branches` |

No mutation was a green control. Restored byte-identically; `git status --porcelain` empty,
`git rev-parse HEAD` = `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

#### Disagreement with the implementation report — unrecorded collateral deletions

`d9cd03f` also removes four sentences from `review-cycle/SKILL.md` that the card's What-to-do never
asks for, and no `## Deviations from plan` item covers them:

1. `## …delivery` route: "It runs no opening review or `/redo-code-review`; **this is a delivery already in flight.**" → trailing clause deleted.
2. Repair section: "**This is selective re-measurement, not a verify-only pass.** A finding no card plans…" → leading sentence deleted.
3. Terminator table note: "No terminator ends silently **— a loop that stops without a report has lost its only artifact.**" → rationale deleted.
4. Same paragraph: "Copy that into the ledger, naming `guide-me/SKILL.md` by path. **Restating the block is not ending the turn — the operator is the blocker and nothing else tells him.**" → deleted.

Nothing in `tests/` pins any of those four strings (grep over `tests/`, `references/` and top-level
Markdown returns no hits), so their removal is invisible to every gate. The likely driver is the
payload budget: `review-cycle/SKILL.md` is now **33,017 B**, 17 B over the 33,000 B target that
`CLAUDE.md` still publishes. The gate itself passes — `python3 tools/skill_payload_budget.py` exits
`0` and reports `review-cycle 33017 B ok` against a `target: 37000 B` raised elsewhere in the same
round — so this is not a failed DoD bullet. It is instruction-surface content silently dropped under
budget pressure, on a file whose own card was about *adding* one read, and it is worth an `IV-nn`
row rather than being folded into this card's outcome.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** d9cd03f also deletes four instruction sentences from review-cycle/SKILL.md that the card never asks for and that no `## Deviations from plan` item records: the '; this is a delivery already in flight' clause, the 'This is selective re-measurement, not a verify-only pass.' sentence, the '— a loop that stops without a report has lost its only artifact' rationale, and 'Restating the block is not ending the turn — the operator is the blocker and nothing else tells him.' Grep over tests/, references/ and top-level Markdown finds nothing pinning any of the four, so their removal is invisible to every gate. Likely budget-driven: review-cycle/SKILL.md is 33,017 B, 17 B over the 33,000 B target CLAUDE.md still publishes, though tools/skill_payload_budget.py exits 0 and reports 'review-cycle 33017 B ok' against a target raised to 37,000 B elsewhere this round. Not a failed DoD bullet — recorded as candidate IV work.

---

### IMPL-37 — State the Python runtime precondition in all three published gate-block copies ✅

**Status:** `verified` — 8 of 8 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- **Guide:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-37`
- **Tree measured:** `16aa807d5b5ece70ec951d9e2f4432cb3509c095` (worktree fast-forwarded, `git status --porcelain` empty)
- **Report claim:** `implemented`, commit `08813bf`, strongest test `tests.test_version_consistency`, worker DoD `9/9` (guide carries 8 checkboxes)
- **My outcome: verified (8/8 DoD met)**

#### Definition of Done — re-measured

| # | DoD bullet | Result | Evidence |
|---|---|---|---|
| 1 | Reader returns `python_env_lines` >= 1 for all three copies | **met** | Card's own `Read how` re-run verbatim, exit 0: `{'CLAUDE.md': {'node_runtime_lines': 3, 'python_env_lines': 1, 'python3_commands': 11}, 'README.md': {…same…}, 'AGENTS.md': {…same…}}` |
| 2 | Same reading still `node_runtime_lines: 3` and `python3_commands: 11` | **met** | Same output above — both unchanged from the emission value |
| 3 | `test_every_documented_gate_block_copy_is_identical` passes | **met** | `/tmp/ch4d/impl37.log:19` — `... ok` |
| 4 | Removing the new precondition line reddens `tests.test_version_consistency` | **met** | Probe `P37-1` (below) turned red three tests in that module |
| 5 | Existing ordering assertions still hold | **met** | `tests/test_version_consistency.py:441-452` still carries `capture < status`, `status < enable_errexit`, `canonical_status < checker`, `nested_disclosure < test_run`, `node_precondition < coverage`, and the new `python_precondition < python_runner`; whole module green |
| 6 | Existing tests pass | **met** | `python3 -m unittest tests.test_version_consistency` → exit 0, `Ran 27 tests in 0.678s`, `OK` |
| 7 | New tests cover the change | **met** | `PYTHON_RUNTIME_PRECONDITION` at `tests/test_version_consistency.py:73`, presence entry at `:413`, ordering assertion at `:452`, mutation row `"removed Python runtime precondition"` at `:855-858` |
| 8 | Linting / CI passes | **met (lint half)** | `python3 -m ruff format --check .` exit 0 (`192 files already formatted`); `python3 -m ruff check .` exit 0 (`All checks passed!`). CI is red repository-wide and predates this card. |

#### Test reading

```
python3 -m unittest tests.test_version_consistency
exit 0
Ran 27 tests in 0.678s
OK
```

Named tests confirmed present and green in the verbose log: `test_a_drifted_gate_block_copy_is_detected`,
`test_documented_gate_contract_reddens_provenance_and_runtime_regressions`,
`test_every_documented_gate_block_copy_is_identical`.

#### Falsifiability sample

- **A = 3** new/changed assertion sites in `tests/test_version_consistency.py` (commit `08813bf`, `20 +` lines):
  the presence entry inside `assert_documented_gate_contract`'s `assertIn` loop, the
  `self.assertLess(python_precondition, python_runner)` ordering assertion, and the
  `"removed Python runtime precondition"` mutation row.
- **S = ceil(sqrt(3)) = 2**
- **Route:** managed probe — `python3 references/scratch_workspace.py run-probes --repo . --ref 16aa807d… --owner verifier:ch4d --spec probe_ch4d.json …`, admitted (`"admitted": true`), one detached worktree, `restore_verified: true` on both probes.

| Probe | Product mutation (shipped artifact, byte-exact) | Measured red set |
|---|---|---|
| `P37-1` | `CLAUDE.md`: delete both precondition comment lines from the gate fence | `test_documented_gate_contract_reddens_provenance_and_runtime_regressions`, `test_every_documented_gate_block_copy_is_identical`, `test_every_documented_gate_is_fail_closed_and_names_node_22` |
| `P37-2` | `CLAUDE.md`: move both precondition lines to *after* `python3 tools/concurrent_test_run.py` (order violation only, no deletion) | `test_every_documented_gate_block_copy_is_identical`, `test_every_documented_gate_is_fail_closed_and_names_node_22` |

Both mutations turned red. The probe runner's own verdicts read `mismatch` / `mismatch` only because my
predicted set was a strict subset of what actually went red; `observed_discrimination` was `true` for
`P37-1`. Restoration: `restore_verified: true` for both, and the worktree ends clean
(`git status --porcelain` empty).

#### Disagreements with the implementation report

None on substance. The report's `## Card DoD readings` row records worker-reported `9/9` against the
guide's 8 checkboxes and already flags that as `**no** — enumerations differ`; my count is 8 of 8.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None on substance. Report records worker DoD 9/9 against the guide's 8 checkboxes and already flags it as an enumeration difference; my count is 8/8.

---

### IMPL-38 — Repoint CLAUDE.md's report-staging bullet at the staged-role dispatcher ✅

**Status:** `verified` — 7 of 7 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- **Guide:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-38`
- **Tree measured:** `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- **Report claim:** `implemented`, commit `c489b7e`, strongest test `tests.test_lightweight_contract`, worker DoD `7/7`
- **My outcome: verified (7/7 DoD met)**

#### Definition of Done — re-measured

| # | DoD bullet | Result | Evidence |
|---|---|---|---|
| 1 | Reader returns `retired-recipe 0` and `dispatcher` >= 1 | **met** | Card's own `Read how` re-run verbatim, exit 0: `retired-recipe 0 dispatcher 2` |
| 2 | `CLAUDE.md` no longer claims the two skills carry `tracked_markdown_records` | **met** | `grep -c tracked_markdown_records CLAUDE.md start-impl/SKILL.md impl-verify/SKILL.md` → `0`, `0`, `0`. The replacement claim at `CLAUDE.md:232-233` is that both skills "say \"Stage this report by exact path, then run\"" — verified true at `start-impl/SKILL.md:502` and `impl-verify/SKILL.md:556` |
| 3 | The three staging assertions in `tests/test_runtime_execution_contract.py` still pass unchanged | **met** | `test_start_impl_stages_its_own_report_before_re_running_gates` (`:5149`), `test_impl_verify_stages_its_own_report_before_re_running_gates` (`:5167`), `test_lifecycle_artifact_staging_derives_its_markdown_reader_gate` (`:5322`); commit `c489b7e` touched only `CLAUDE.md` and `tests/test_lightweight_contract.py`, so all three are unchanged; module green (see below) |
| 4 | Re-introducing the retired grep recipe reddens `tests.test_lightweight_contract` | **met** | Probe `P38-1` — turned red exactly `test_retired_grep_recipe_is_absent` |
| 5 | Existing tests pass | **met** | `tests.test_lightweight_contract` exit 0, `Ran 70 tests`, `OK`; `tests.test_runtime_execution_contract` exit 0, `Ran 185 tests`, `OK` |
| 6 | New tests cover the change | **met** | `ReportStagingBulletTests` at `tests/test_lightweight_contract.py:4276` — `test_retired_grep_recipe_is_absent`, `test_staged_role_dispatcher_is_named`, `test_reintroducing_the_retired_recipe_reddens`; reads `CLAUDE.md` whitespace-collapsed, so the soft-wrapped bullet is covered |
| 7 | Linting / CI passes | **met (lint half)** | `ruff format --check .` exit 0, `ruff check .` exit 0 |

#### Test reading

```
python3 -m unittest tests.test_lightweight_contract
exit 0
Ran 70 tests in 17.520s
OK

python3 -m unittest tests.test_runtime_execution_contract
exit 0
Ran 185 tests in 12.280s
OK
```

#### Falsifiability sample

- **A = 3** new assertions (commit `c489b7e`, `41 +` lines in `tests/test_lightweight_contract.py`).
- **S = ceil(sqrt(3)) = 2**
- **Route:** managed probe (`references/scratch_workspace.py run-probes`, owner `verifier:ch4d`, ref `16aa807d…`), admitted, `restore_verified: true` on both.

| Probe | Product mutation (`CLAUDE.md`, byte-exact) | Measured red set | Verdict |
|---|---|---|---|
| `P38-1` | reintroduce the retired recipe into the bullet: "then run the modules `grep -l tracked_markdown_records tests/*.py` names" | `test_retired_grep_recipe_is_absent` | match |
| `P38-2` | delete the dispatcher path and the `### Staged role gate` citation from the bullet | `test_staged_role_dispatcher_is_named` | match |

`P38-2` also proves the DoD's edge case: deleting the bullet's dispatcher text does not reach
`retired-recipe 0` by subtraction — the second assertion catches it.

#### Disagreements with the implementation report

None.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None.

---

### IMPL-39 — State the write ceiling and the hop arithmetic in the documents that mint chained names ✅

**Status:** `verified` — 8 of 8 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- **Guide:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-39`
- **Tree measured:** `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- **Report claim:** `implemented`, commit `57d991a`, strongest test `tests.test_naming_ceiling_contract`, worker DoD `8/8`
- **My outcome: verified (8/8 DoD met)** — with one candidate IV about how weakly two of the new assertions bind.

#### Definition of Done — re-measured

| # | DoD bullet | Result | Evidence |
|---|---|---|---|
| 1 | Reader returns `naming_docs_stating_the_ceiling` >= 1 of 4, `write_ceiling_bytes` still 229 | **met** | Card's own `Read how` re-run verbatim, exit 0: `{'write_ceiling_bytes': 229, 'shortest_chain_hop_bytes': 25, 'naming_docs_read': 4, 'naming_docs_stating_the_ceiling': 4, 'deepest_writable_basename_bytes': 209, 'chain_hops_left_there': 0}` |
| 2 | All four documents state it — 4 of 4, not the minimum 1 | **met** | Same reading: `4`. Sites: `references/review-lifecycle.md:37-39`, `impl-guide/SKILL.md:283-284`, `start-impl/SKILL.md:345-346`, `impl-verify/SKILL.md:305` |
| 3 | The new test derives the number from `NAME_MAX_BYTES - EDITOR_SIBLING_BYTES`, not a literal | **met** | `tests/test_naming_ceiling_contract.py:39-45` (`_constant()` regex-reads both constants out of `tests/test_lightweight_contract.py`), `:51-53` computes `self.ceiling = self.name_max - self.sibling`; no `229` literal in the module |
| 4 | Changing `EDITOR_SIBLING_BYTES` reddens the new module | **met (by construction + probe)** | The expected string is derived at `setUp` time from that constant, so any change moves `self.ceiling` off every document's printed `229`. Probe `P39-1` measures the equivalent direction from the document side |
| 5 | `tools/skill_payload_budget.py` still passes for the three `SKILL.md` files | **met** | `python3 tools/skill_payload_budget.py` exit 0; largest is `design-prototype` (43,942 B, recorded exemption), target 37,000 B, hard cap 50,000 B |
| 6 | Existing tests pass | **met** | `python3 -m unittest tests.test_naming_ceiling_contract` exit 0, `Ran 4 tests in 0.037s`, `OK` |
| 7 | New tests cover the change | **met** | New module `tests/test_naming_ceiling_contract.py` (97 lines): 4 tests, incl. `test_the_post_hoc_tracked_path_guard_is_still_in_place` which pins DoD step 4's "do not weaken the post-hoc guard" |
| 8 | Linting / CI passes | **met (lint half)** | `ruff format --check .` exit 0, `ruff check .` exit 0 |

The DoD's third edge case ("a document that mentions 255 only … satisfies the finding's regex but not
this card's DoD") is satisfied: all four documents carry `255`, `26` and `229` together, and
`test_every_naming_document_states_the_derivation` asserts the first two.

#### Test reading

```
python3 -m unittest tests.test_naming_ceiling_contract -v
exit 0
Ran 4 tests in 0.037s
OK
```

#### Falsifiability sample

- **A = 5** new assertions (commit `57d991a`, new module).
- **S = ceil(sqrt(5)) = 3**
- **Route:** managed probe (`run-probes`, owner `verifier:ch4d`, ref `16aa807d…`), admitted, `restore_verified: true` on all three.

| Probe | Product mutation (byte-exact, shipped document) | Measured red set | Verdict |
|---|---|---|---|
| `P39-1` | `references/review-lifecycle.md`: `**229 bytes**` → `**230 bytes**` in the sentence that states the derived ceiling | **[] — nothing turned red** | refused |
| `P39-2` | `impl-guide/SKILL.md`: `suffix costs 25.` → `suffix costs some bytes.` | **[] — nothing turned red** | refused |
| `P39-3` | `start-impl/SKILL.md`: delete `` `NAME_MAX` 255 minus the 26-byte `.tmp.<pid>.<hash>` editor sibling `` from the derivation clause | `test_every_naming_document_states_the_derivation` | match |

**One of three mutations turned red.** That does not fail the card — the DoD text is present and the
reading is 4 of 4 — but it is a finding about the tests, recorded as a candidate IV:

> `tests/test_naming_ceiling_contract.py`'s presence assertions are bare `assertIn(str(n), text)`
> substring searches over a whole document, so they cannot localise. `229` occurs a second time in
> `references/review-lifecycle.md:45` (`(229 - 209) // 25`), so corrupting the sentence that actually
> *states* the ceiling leaves the module green with the document self-contradictory. Worse,
> `test_each_minting_skill_states_its_own_hop_cost` searches for the two-character string `"25"` in
> `impl-guide/SKILL.md`, which matches inside `255` and inside any other number containing `25`;
> deleting the hop-cost claim entirely reddens nothing. Both assertions need an anchored match
> (e.g. the derived phrase, or the hop figure adjacent to its own suffix template) rather than a
> free substring.

#### Disagreements with the implementation report

None on outcome. The report's `## Card readings` row states the pre-card reading was `1` (not the
guide-time `0`) because `references/review-lifecycle.md:35`'s "255-byte ceiling" phrase already
matched the finding's regex; I confirm that line still exists at `:35` and that the post-card reading
is `4`.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None on outcome. The report explains its pre-card reading of 1 (rather than the guide-time 0) as references/review-lifecycle.md:35's pre-existing '255-byte ceiling' phrase; that line still exists at :35 and the post-card reading is 4.

---

### IMPL-40 — Bound one global set in the mandatory phase printout with a digest and cardinality ✅

**Status:** `verified` — 8 of 9 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- **Guide:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-40`
- **Tree measured:** `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- **Report claim:** `implemented`, commit `e8d89b3`, strongest test `tests.test_review_cycle_phase_contract`, worker DoD `9/9`
- **My outcome: verified (8/9 measured met, 1 delegated)** — with one candidate IV: the reconstruction source in the new digest check is itself unguarded.

#### Definition of Done — re-measured

| # | DoD bullet | Result | Evidence |
|---|---|---|---|
| 1 | Reader returns `full_enumeration` <= 2, `bounded_stand_in` >= 1, `printout_fields` 22, `global_set_fields` 3 | **met** | Card's own `Read how` re-run verbatim, exit 0: `{'printout_fields': 22, 'global_set_fields': 3, 'full_enumeration': 2, 'bounded_stand_in': 1}`. The field itself: `references/prototype-delivery-phase-machine.md:52` — `O(n): {sha256 digest of the canonically ordered globally open refs}, cardinality {n}`; `:53-54` keep `left(n)`/`entered(n)` as bracketed literals |
| 2 | `IterationSnapshot.derive` computes the digest from its own `open_set`; caller-supplied rejected | **met** | `references/review-cycle-phase-contract.py:2891` — `open_set_digest=_open_set_digest(open_set)`; `derive`'s signature (`:2867-2873`) is keyword-only with no digest parameter |
| 3 | `_require_next_snapshot` raises `EvidenceViolation` on a digest that does not match `stored_open - left + entered` | **met** | `:3836-3842`; probe `P40-3` measured it (disabling the branch reddens `test_ledger_rejects_a_hand_edited_open_set_digest`) |
| 4 | The existing `left`/`entered` recomputation and its message are unchanged and still redden | **met** | `git show e8d89b3 -- references/review-cycle-phase-contract.py` has **no `-` line** touching `expected_left`/`expected_entered` or the `"ledger snapshot deltas must derive from stored O(n-1)"` message; `:3823-3834` intact; new test `test_a_correct_digest_never_rescues_a_wrong_delta` covers independence |
| 5 | `record_iteration` still stores the full `open_set` forward | **met** | `:4070` — `global_open_set=snapshot.open_set` inside `record_iteration` (`def` at `:4020`) |
| 6 | `coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85` passes | **not measured here** | Deliberately delegated: the coverage floors are owned by the authoritative whole-tree sweep, which this agent was instructed not to duplicate |
| 7 | Existing tests pass | **met** | `python3 -m unittest tests.test_review_cycle_phase_contract` exit 0, `Ran 183 tests in 12.251s`, `OK` |
| 8 | New tests cover the change | **met** | 4 new tests (commit `e8d89b3`, `154 +` lines): `test_the_printout_bounds_o_n_and_states_its_equivalence` (`ContractShapeTests:3125`), `test_open_set_digest_is_canonical_and_never_caller_supplied`, `test_ledger_rejects_a_hand_edited_open_set_digest`, `test_a_correct_digest_never_rescues_a_wrong_delta` (`OpenSetAndLineageTests`) |
| 9 | Linting / CI passes | **met (lint half)** | `ruff format --check .` exit 0, `ruff check .` exit 0 |

Edge cases checked: `_open_set_digest` sorts before hashing (`:354-355`), so the digest is
order-independent; `render` prints `O(n)=sha256:<digest>\|<cardinality>` (`:2908-2909`) with the two
deltas still enumerated; no cache, registry or sidecar was added (`e8d89b3` touches three files only).

#### Test reading

```
python3 -m unittest tests.test_review_cycle_phase_contract
exit 0
Ran 183 tests in 12.251s
OK
```

#### Falsifiability sample

- **A = 24** new assertions (commit `e8d89b3`, `154 +` lines in `tests/test_review_cycle_phase_contract.py`).
- **S = ceil(sqrt(24)) = 5**
- **Route:** managed probe (`run-probes`, owner `verifier:ch4d`, ref `16aa807d…`), admitted, `restore_verified: true` on all five.

| Probe | Product mutation (byte-exact, shipped artifact) | Measured red set | Verdict |
|---|---|---|---|
| `P40-1` | `references/prototype-delivery-phase-machine.md:52`: restore `O(n): [{all exact globally open refs}]` | `test_the_printout_bounds_o_n_and_states_its_equivalence` | match |
| `P40-2` | contract module: `_open_set_digest(open_set)` → `_open_set_digest(frozenset())` in `derive` | `test_a_correct_digest_never_rescues_a_wrong_delta`, `test_iteration_snapshot_reports_exact_sets`, `test_ledger_rejects_a_hand_edited_open_set_digest`, `test_open_set_digest_is_canonical_and_never_caller_supplied` | mismatch (superset of prediction) |
| `P40-3` | contract module: `if exact_snapshot.open_set_digest != expected_digest:` → `if False:` | `test_ledger_rejects_a_hand_edited_open_set_digest` | match |
| `P40-4` | contract module: `render` prints the literal set again instead of `sha256:…\|n` | `test_iteration_snapshot_reports_exact_sets` | mismatch (different test, still red) |
| `P40-5` | contract module: `reconstructed = (stored_open - left) \| entered` → `reconstructed = exact_snapshot.open_set` | **[] — nothing turned red** | refused |

Four of five turned red. `P40-5` did not, and that is the card's candidate IV:

> The new check at `references/review-cycle-phase-contract.py:3836-3842` is only as strong as the set
> it reconstructs. Replacing the reconstruction `(stored_open - left) | entered` with the snapshot's
> **own** `open_set` turns the comparison into a tautology — `derive` computed the digest from that
> same set — and the entire 183-test module stays green. So DoD bullet 3 ("raises when the supplied
> digest does not match the digest of `stored_open - left + entered`") holds in the shipped code but
> is not falsifiable by the suite: nothing distinguishes "digest of the reconstruction" from "digest
> of the snapshot". A test supplying a snapshot whose `open_set` is self-consistent while its
> `left`/`entered` do not reconstruct it from `O(n-1)` would close this; the existing
> `test_a_correct_digest_never_rescues_a_wrong_delta` does not, because the *delta* check catches
> that case first.

#### Disagreements with the implementation report

None on outcome. My DoD count is 8 measured-met of 9, with the coverage floor delegated to the sweep
rather than re-run here; the report reports `9/9`.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None on outcome. Report records 9/9; I measure 8 met and 1 delegated (the coverage floor).

---

### IMPL-41 — Give the lossless check a retention boundary so its cost stops tracking the whole immutable corpus ⚠️

**Status:** `partial` — 7 of 9 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- **Guide:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-41`
- **Tree measured:** `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- **Report claim:** `implemented`, commit `fb657b7`, strongest test `tests.test_finding_guard`, worker DoD `8/9`
- **My outcome: partial (7/9 measured met, 1 delegated, 1 not met)**

The mechanism landed and is well tested. The card's **first** DoD bullet — the one that says the cost
actually falls — does not hold at the delivery commit, and the shipped test suite pins that.

#### Definition of Done — re-measured

| # | DoD bullet | Result | Evidence |
|---|---|---|---|
| 1 | Reader prints a parsed file count **strictly below** the present count and parsed bytes strictly below present bytes — "the two sides stop being equal" | **NOT MET** | Card's own `Read how` (in-process `check` with `pathlib.Path.read_bytes` instrumented) re-run verbatim from the repository root at the delivery commit, exit 0: `parsed 834 of 834 files; 18247333 of 18247333 bytes`. Still at parity. Cause: the boundary is the path part `archive` (`references/finding_guard.py:192`) and no such directory exists — `find docs/audits docs/impl-guides -type d` returns only the two roots and two `d2-fixtures`. Nothing was relocated across the boundary, so nothing is deferred |
| 2 | `git ls-files` shows no registry, event log, generated manifest or duplicate JSON added | **met** | `fb657b7` touches exactly `references/finding_guard.py`, `references/review-lifecycle.md`, `tests/test_finding_guard.py`; no added `*.json`/manifest/registry path in the delivery range |
| 3 | Every ref open before the change is still returned by `finding_guard.py open` after it | **met (vacuously, and that is the point)** | `_discover` returns `deferred == []` in this repository — asserted by the shipped `test_the_retention_boundary…`/`test_the_boundary_defers_nothing_in_this_repository` (`tests/test_finding_guard.py:3066-3079`) and confirmed by the 834-of-834 parse above. No artifact left the graph because none crossed the boundary |
| 4 | A downstream ref that resolves into an excluded artifact still resolves | **met** | `_admit_deferred` (`references/finding_guard.py:1912-1951`) re-parses to a fixpoint every deferred artifact the retained graph names through `_outbound_refs`; probes `P41-3`/`P41-4` measure it |
| 5 | `references/review-lifecycle.md` states the boundary and what an excluded artifact loses | **met** | `### Retention boundary`, `references/review-lifecycle.md:389-410`: the path-only split, "Deferred is not dropped", "**What a deferred artifact loses is the participation nothing names.**", the operator condition to retire a chain whole, and the two things the boundary does not touch |
| 6 | `coverage report --include='references/finding_guard.py' --fail-under=91` passes | **not measured here** | Delegated to the authoritative whole-tree sweep by instruction |
| 7 | Existing tests pass | **met** | `python3 -m unittest tests.test_finding_guard` exit 0, `Ran 282 tests in 297.480s`, `OK` |
| 8 | New tests cover the change | **met** | 8 new tests in `FindingGuardTests` (commit `fb657b7`, `330 +` lines), listed in the probe table below |
| 9 | Linting / CI passes | **met (lint half)** | `ruff format --check .` exit 0, `ruff check .` exit 0 |

##### Why this is `partial`, not `verified`

The card's decision field asked which retention boundary `_discover` applies. Option (a) — "relocate
fully-closed artifacts under a path the existing `archive` predicate already skips" — was implemented
as the *reading* half, but the relocation half never happened, so the predicate still excludes
nothing. The guide's own `Read how` was written precisely to detect that: it asks for the two sides
to stop being equal, and they have not. The shipped suite makes the state explicit rather than
hiding it — `test_the_boundary_defers_nothing_in_this_repository` asserts `deferred == []` — which is
honest, but it is an assertion that the card's own observable is unmoved.

The delivered code is also **stronger** than the card's last edge case asked for. That edge case
required the suite to assert that a rewrite of an excluded committed artifact is no longer caught;
the implementation instead keeps the immutability guard reading `git diff` rather than `_discover`,
and `test_rewriting_a_committed_deferred_artifact_is_still_refused` asserts the *opposite*. That is a
deviation in the safe direction, not a defect.

#### Test reading

```
python3 -m unittest tests.test_finding_guard
exit 0
Ran 282 tests in 297.480s
OK
```

Reader command (DoD bullet 1), run once from the repository root, exit 0:

```
parsed 834 of 834 files; 18247333 of 18247333 bytes
```

#### Falsifiability sample

- **A = 25** new assertions (commit `fb657b7`, `330 +` lines in `tests/test_finding_guard.py`).
- **S = ceil(sqrt(25)) = 5**
- **Route:** managed probe (`references/scratch_workspace.py run-probes`, owner `verifier:ch4d`, ref `16aa807d…`). Command scoped to the eight tests the card added, so the red set is the guarding set rather than the whole 297 s module.

Guarding command:

```
python3 -m unittest \
  tests.test_finding_guard.FindingGuardTests.test_the_retention_boundary_leaves_an_unnamed_artifact_unparsed \
  tests.test_finding_guard.FindingGuardTests.test_an_unnamed_deferred_artifact_leaves_the_graph \
  tests.test_finding_guard.FindingGuardTests.test_a_ref_into_a_deferred_artifact_still_resolves \
  tests.test_finding_guard.FindingGuardTests.test_the_boundary_admits_a_deferred_artifact_two_hops_out \
  tests.test_finding_guard.FindingGuardTests.test_the_boundary_returns_the_identical_open_ref_set \
  tests.test_finding_guard.FindingGuardTests.test_a_symlinked_artifact_under_the_boundary_is_still_refused \
  tests.test_finding_guard.FindingGuardTests.test_rewriting_a_committed_deferred_artifact_is_still_refused \
  tests.test_finding_guard.FindingGuardTests.test_the_boundary_defers_nothing_in_this_repository
```

| Probe | Product mutation (`references/finding_guard.py`, byte-exact) | Measured red set | Verdict |
|---|---|---|---|
| `P41-1` | `RETENTION_PART = "archive"` → `"archived"` (the boundary part no longer matches) | `test_a_symlinked_artifact_under_the_boundary_is_still_refused`, `test_an_unnamed_deferred_artifact_leaves_the_graph`, `test_the_boundary_returns_the_identical_open_ref_set`, `test_the_retention_boundary_leaves_an_unnamed_artifact_unparsed` | mismatch (superset) |
| `P41-2` | swap the order in `_discover`: test `RETENTION_PART` **before** the symlink refusal | `test_a_symlinked_artifact_under_the_boundary_is_still_refused` | match |
| `P41-3` | `_admit_deferred`: `pending = {…}` → `pending: dict[str, Path] = {}` (nothing is ever re-admitted) | `test_a_ref_into_a_deferred_artifact_still_resolves`, `test_the_boundary_admits_a_deferred_artifact_two_hops_out`, `test_the_boundary_returns_the_identical_open_ref_set` | mismatch (superset) |
| `P41-4` | `_admit_deferred`: `while pending and frontier:` → `for _ in range(1):` (re-admission stops after one hop) | `test_the_boundary_admits_a_deferred_artifact_two_hops_out` | match |
| `P41-5` | `_discover` returns `sorted(paths + deferred), []` (boundary drops its deferred side entirely) | `test_a_symlinked_artifact_under_the_boundary_is_still_refused`, `test_an_unnamed_deferred_artifact_leaves_the_graph`, `test_the_boundary_returns_the_identical_open_ref_set`, `test_the_retention_boundary_leaves_an_unnamed_artifact_unparsed` | mismatch (superset) |

**All five mutations turned red**; `restore_verified: true` on every one. The mechanism this card
delivered is genuinely guarded, including the order contract the docstring calls "the contract"
(`P41-2`) and the two-hop fixpoint (`P41-4`). No candidate IV from the sample.

#### Disagreements with the implementation report

None on the number: the report's own `## Card readings` row records `parsed 824 of 824 files;
18067094 of 18067094 bytes` at its base and delivery commits and says in words that "the two sides
are still at parity". My re-measurement at `16aa807d` gives `834 of 834 / 18247333 of 18247333` —
the same non-result on a slightly larger corpus. The report's `## Card results` row nevertheless
reads `implemented`, and its `## Card DoD readings` row records `8/9`. My outcome is `partial`: a
card whose expected effect is explicitly "the two sides stop being equal" has not achieved it.

**Architecture:** ⚠️ See the unmet Definition-of-Done detail above; where a file outside the card's declared scope moved, or a declared file did not move, it is named there.

**Notes:** The report's Card readings row is honest about the number - it records 'parsed 824 of 824 files; 18067094 of 18067094 bytes' at both its base and delivery commits and says in words that the two sides are still at parity - and its Card DoD readings row records 8/9. But its Card results row still reads 'implemented'. My outcome is 'partial': a card whose stated expected effect is 'the two sides stop being equal' has not achieved it, and the shipped suite asserts deferred == []. My re-measurement at 16aa807d is 834 of 834 / 18247333 of 18247333 - the same non-result on a larger corpus.

---

### IMPL-42 — Replace the context budget's "nobody invokes three skills at once" rationale with the mandated round's reading ⚠️

**Status:** `partial` — 4 of 8 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- **Guide:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-42`
- **Tree measured:** `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- **Report claim:** `implemented`, commit `b75bee0`, strongest test `tests.test_skill_behaviour`, worker DoD `unavailable`
- **My outcome: partial (4/8 DoD met)**

The test half of the card landed in full and is well guarded. The **fixture half — which is the
entire observable the card was written for — never landed.** `b75bee0` changed exactly one file
(`tests/test_skill_behaviour.py`, `177 +` lines) and never touched
`tests/fixtures/skill-behaviour/context-budget.json`. The consequence is that the new guard
self-skips: it is the one `skipped=1` in the module's 255 tests.

#### Definition of Done — re-measured

| # | DoD bullet | Result | Evidence |
|---|---|---|---|
| 1 | `what_is_measured` no longer contains the claim that nobody invokes three skills at once | **NOT MET** | The fixture's `what_is_measured` still reads, verbatim: "The ceiling applies per skill, not to the family sum — nobody invokes three skills at once." `git log --oneline -5 -- tests/fixtures/skill-behaviour/context-budget.json` shows the newest touch is `bd6263d` (`[integrator]`, unrelated); `b75bee0`'s numstat is `177 0 tests/test_skill_behaviour.py` and nothing else |
| 2 | The fixture records the round's chain length, mandatory-path and distinct-byte totals, with an explicit "no ceiling applies" statement | **NOT MET** | The fixture's top-level keys are `version, measured_at_commit, unit, current_remeasure, what_is_measured, headroom_rule, on_failure, families, headroom_rule_fraction`. There is no `mandated_delivery_round` key |
| 3 | The new assertion fails when the recorded round-level figures diverge from a live re-derivation | **met (as a mechanism) but inert on the shipped fixture** | `mandated_delivery_round_defects()` at `tests/test_skill_behaviour.py` compares each of `chain`, `chain_length`, `mandatory_path_bytes`, `distinct_bytes` by equality and requires a non-empty `no_ceiling_applies`. All four probes below turned red it. But the consuming test at `:2905-2910` begins `if DELIVERY_ROUND_RECORD not in self.budget: self.skipTest(...)`, so on the shipped tree it never runs — it is the module's one `skipped` result |
| 4 | The three existing budget tests still pass unchanged **and `families.delivery.ceiling_bytes` is still 137000** | **NOT MET (the ceiling half)** | The three tests pass, but the recorded ceiling is **255000**, not 137000. The change is not this card's: `3d8e8bf` ("raise four context-family ceilings") and later re-records moved it. The card's own `Read how` re-run verbatim at the delivery commit, exit 0, prints `(4, 590434, 292701, 255000)` against the emission value `(4, 469910, 248987, 137000)` |
| 5 | `B0_CONTEXT_REMEASUREMENT_HISTORY` byte-identical to its pre-card content | **met** | `git show b75bee0 -- tests/test_skill_behaviour.py \| grep -c B0_CONTEXT_REMEASUREMENT_HISTORY` → `0`; the commit is purely additive (`177 0`) |
| 6 | Existing tests pass | **met** | `python3 -m unittest tests.test_skill_behaviour` exit 0, `Ran 255 tests in 52.934s`, `OK (skipped=1)` — the skip is this card's own guard |
| 7 | New tests cover the change | **met** | `mandated_delivery_chain()`, `mandated_delivery_round()`, `mandated_delivery_round_defects()` plus `test_the_recorded_mandated_delivery_round_matches_a_live_remeasure` and `test_the_mandated_delivery_round_check_reddens_on_a_stale_record`. The chain derivation raises rather than returning an empty sequence, which is the card's first edge case |
| 8 | Linting / CI passes | **met (lint half)** | `ruff format --check .` exit 0, `ruff check .` exit 0 |

##### Why this is `partial`

Steps 1 and 2 of the card's `What to do` name `tests/fixtures/skill-behaviour/context-budget.json`
as the file to edit, and the card's `- Files:` scope lists it first. That file is unchanged. The
report's `## Deviations from plan` item 8 documents the dispatch rule that produced this class of
gap — "the context-budget re-record is the integrator's serial step … and the worker was told not to
touch `tests/fixtures/skill-behaviour/context-budget.json`" — and records the integrator discharging
the re-record for `IMPL-66` at `ba25a0c`. **No equivalent discharge exists for `IMPL-42`**: the
contradicted rationale is still published and the round-level intent is still unrecorded, which is
the whole finding `OP-11` raised.

#### Test reading

```
python3 -m unittest tests.test_skill_behaviour
exit 0
Ran 255 tests in 52.934s
OK (skipped=1)
```

The single skip is `ContextCostTests.test_the_recorded_mandated_delivery_round_matches_a_live_remeasure`,
skipped because the fixture carries no `mandated_delivery_round` key.

Card `Read how`, re-run verbatim from the repository root, exit 0:

```
(4, 590434, 292701, 255000)
```

#### Falsifiability sample

- **A = 13** new assertions (commit `b75bee0`, `177 +` lines).
- **S = ceil(sqrt(13)) = 4**
- **Route:** managed probe (`references/scratch_workspace.py run-probes`, owner `verifier:ch4d`, ref `16aa807d…`), admitted, `restore_verified: true` on all four.
- **Mutation shape:** because the shipped fixture carries no record at all, the product mutation is
  *inserting* a `mandated_delivery_round` key with one field wrong — the same edit the card was
  supposed to make, deliberately corrupted. This measures whether the new guard would in fact catch a
  stale record.

| Probe | Product mutation (`tests/fixtures/skill-behaviour/context-budget.json`) | Measured red set | Verdict |
|---|---|---|---|
| `P42-1` | record with `chain_length: 3` (live: 4) | `test_the_recorded_mandated_delivery_round_matches_a_live_remeasure` | match |
| `P42-2` | record with the emission-era `mandatory_path_bytes: 469910` (live: 590434) | same | match |
| `P42-3` | record with `no_ceiling_applies: ""` | same | match |
| `P42-4` | record with a three-skill `chain` (live: `impl-guide, start-impl, impl-verify, outcome-review`) | same | match |

**All four turned red.** The guard is real and correct — and that is exactly what makes the missing
fixture record consequential: the only reason it reports nothing today is that the key it guards was
never written. Adding the correct record is a one-file edit that would move this card to `verified`.

#### Disagreements with the implementation report

1. **Outcome.** The report's `## Card results` row reads `implemented`; my measurement is `partial`.
   Both files the card scopes were needed and only one changed.
2. **Ceiling figure.** The report's `## Card readings` row records the `delivery` ceiling as
   `137,000 -> 170,000 B` at its base `bba79df`; at the delivery commit `16aa807d` it is **255,000 B**
   and the round totals are `(4, 590434, 292701, 255000)`, not the `(4, 569930, 282721, 170000)` the
   report recorded. Neither movement is attributable to this card.
3. **DoD count.** The report records `unavailable` for the worker-reported figure against the guide's
   8 checkboxes; my count is 4 of 8 met.

**Architecture:** ⚠️ See the unmet Definition-of-Done detail above; where a file outside the card's declared scope moved, or a declared file did not move, it is named there.

**Notes:** Three. (1) Outcome: the report's Card results row reads 'implemented'; my measurement is 'partial' - the card scopes two files and only one changed. (2) Figures: the report's Card readings row records the delivery ceiling as 137,000 -> 170,000 B and the tuple (4, 569930, 282721, 170000) at its base bba79df; at the delivery commit 16aa807d it is (4, 590434, 292701, 255000). Neither movement is attributable to this card. (3) DoD count: the report records 'unavailable' against the guide's 8 checkboxes; my count is 4 of 8.

---

### IMPL-43 — Derive the closed side of the workload, so a severity floor is chosen against a rate ✅

**Status:** `verified` — 5 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` in an isolated worktree.
Outcome: **verified** (5 of 6 DoD bullets measured met; bullet 5 is a coverage floor this agent
is instructed not to run — owned by the authoritative sweep).

#### DoD checklist

| # | Bullet | Result | Evidence |
|---|--------|--------|----------|
| 1 | `finding_guard.py closed --root .` exits 0 and prints ≥1 row whose closed date differs from its emitted date | **met** | exit 0; `closed findings: 711 / 899`; 716 output lines; 113 rows have `Emitted != Closed` (awk count over the table) |
| 2 | The published expected-effect command returns non-zero `closure-side` with `emission-side` ≥ 3 | **met** | `closure-side 6 emission-side 6 readers 18` — the guide's AST/regex census re-run verbatim from a scratchpad script |
| 3 | Two runs on an unchanged tree, on two different calendar days, print byte-identical output | **met (determinism proved structurally)** | two runs `cmp`-identical; `grep -nE "datetime\|time\.\|date\.today\|utcnow\|getmtime\|st_mtime" references/finding_guard.py` returns only two prose hits (lines 1935, 2551) — no clock, no `mtime`, no Git call on the dating path; `closed_findings` dates rows from `finding_dated(<artifact path>)`, i.e. the path's own minute stamp. A literal midnight crossing cannot be staged here; the absence of any clock read is the proof. |
| 4 | `review-cycle/SKILL.md` names the closed-side reading at the severity-floor argument; `tools/skill_payload_budget.py` exits 0 | **met** | `review-cycle/SKILL.md:65` — ``| severity floor | `critical`, `medium`, or `low` | `medium` | success terminator; set from `finding_guard.py closed` |``; budget exit 0 |
| 5 | `coverage report --include='references/finding_guard.py' --fail-under=91` passes | **not measured by me** | the orchestrator forbids running coverage floors; a separate authoritative sweep owns this |
| 6 | Existing tests pass; new tests cover the change; published gate block green | **met (gate-block half delegated)** | `python3 -m unittest tests.test_finding_guard.ClosedSideListingTests -v` → exit 0, `Ran 6 tests in 2.545s ... OK` |

#### Implementation read

`references/finding_guard.py:3874 closed_findings(analysis)`; `:3945 _print_closed`;
`:3964 _print_emission_pair`; `:3977 _print_closure_pair`; `:4041` adds `"closed"` to the
command choices; `:4162` dispatches it base-free like `open`.
It is the exact complement of `open_findings` over the same `card_evidence` maps and the
same `analysis.decided` set, so the two listings partition by construction.

#### Test reading

```
python3 -m unittest tests.test_finding_guard.ClosedSideListingTests -v
exit 0
Ran 6 tests in 2.545s
OK
```

#### Falsifiability sample

- A = 19 new assertions (`self.assert*` in `tests/test_finding_guard.py:10049`–EOF,
  `ClosedSideListingTests`). S = ceil(sqrt(19)) = 5.
- Route: **isolated-worktree**. The managed route was attempted once and refused before
  allocation: `ScratchWorkspaceSafetyError:invalid probe spec before allocation:
  tests/test_dependency_contract.py: unreadable probe spec (Extra data: line 1 column 3
  (char 2))` — `run-probes --spec` takes a JSON probe-spec file, not a test module path.
- Product mutated: `references/finding_guard.py` (never the test). Guarding command:
  `python3 -m unittest tests.test_finding_guard.ClosedSideListingTests`.

| # | Mutation (product) | Measured red set |
|---|--------------------|------------------------|
| M1 | `:3921` `if item.rpartition(":")[2] == "verified"` → `or True` (any outcome closes) | `test_a_card_repaired_by_a_later_report_is_dated_from_that_report` |
| M2 | `:3927` `finding_dated(closed_by)` → `finding_dated(finding)` | 4 tests: `..._repaired_by_a_later_report...`, `..._both_listings_print_the_emitted_and_closed_pair`, `..._each_closing_artifact_dates_its_own_finding`, `..._restamping_the_deciding_report_moves_only_its_own_row` |
| M3 | `:3965` drop the `_print_emission_pair(analysis)` call | `test_both_listings_print_the_emitted_and_closed_pair` |
| M4 | `:3963` `len(set(dated))` → `len(dated)` (distinct-days de-duplication removed) | **nothing — suite stayed green** |
| M5 | `:3903` `if finding in decided:` → `if False:` | 3 failures + 1 error: `..._both_listings_print...`, `..._each_closing_artifact_dates...`, `..._the_two_listings_partition...`, error in `..._restamping...` |

Restored byte-identically: `git status --porcelain` empty, HEAD unchanged.

**Candidate IV (weak assertion, not a card failure).** M4 reddens nothing. The fixture in
`ClosedSideListingTests.closable_tree` produces exactly two closed rows on two different days,
so `len(dated) == len(set(dated)) == 2` and the `distinct days` de-duplication in
`references/finding_guard.py:3963` is unguarded: a build that counted rows instead of distinct
days would ship green. The same shape exists on the emission-side triage line the card mirrored.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None on this card's claims. Report's ## Card readings gives closure-side 6 / emission-side 6 / readers 18 — I measured exactly that. Report claims 6/6 DoD; I measure 5 met + 1 (the coverage floor) delegated, not contradicted.

---

### IMPL-44 — Give the dev-pin check a tree-side observable it can actually fail on ✅

**Status:** `verified` — 4 of 4 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Outcome: **verified**.

#### DoD checklist

| # | Bullet | Result | Evidence |
|---|--------|--------|----------|
| 1 | `classify_dev_pins` exists, takes an injected lookup, performs no `importlib.metadata` call of its own | **met** | `tests/test_dependency_contract.py:316` `def classify_dev_pins(requirements: list[str], installed: Callable[[str], str \| None])`; body `:337`–`:357` reads only `split_requirement` and the injected `installed(name)` — no `importlib` token appears between 316 and 357 (the module's `importlib` uses are at 41–42, 186, 301–312, 446) |
| 2 | Reverting the mismatch comparison inside `classify_dev_pins` reddens ≥1 named test on a host with every pin installed and on a host with none | **met** | mutation M1 below turned red 3 named tests. All six tests in `DevPinClassificationTests` drive stub lookups (`{"ruff": "0.16.2"}.get`, `lambda name: None`) and consult no host state, so the reading is identical on either host by construction |
| 3 | The live-host test still fails on a real mismatch and still skips (never passes silently) when every declared package is absent | **met** | this host **has** a real drift and the test fails accordingly: `AssertionError: DEV_DEPENDENCY_MISMATCH: ruff is pinned to 0.16.0 but 0.16.2 is installed; coverage is pinned to 7.15.2 but 7.15.4 is installed` (`tests/test_dependency_contract.py:572`). The absent branch is `:574` `self.skipTest("DEV_DEPENDENCY_MISSING: " + …)`, reached only when `missing` is non-empty, and `test_an_absent_package_is_missing_and_never_a_mismatch` proves an absent package lands in `missing` and never in `mismatches` |
| 4 | `coverage --include='tools/*' --fail-under=83` unaffected; existing tests pass; gate block green | **partly measured** | the card's whole scope is `tests/test_dependency_contract.py`, which is not under `tools/`, so the floor cannot move. The coverage floor itself is delegated to the authoritative sweep. `python3 -m unittest tests.test_dependency_contract` → **exit 1**, `Ran 21 tests`, `FAILED (failures=1)` — the single failure is the host dev-pin drift in bullet 3, i.e. the DoD behaving as specified, not a card defect |

#### Test reading

```
python3 -m unittest tests.test_dependency_contract -v
exit 1
Ran 21 tests in 2.226s
FAILED (failures=1)
  FAIL: DeclaredDependencyTests.test_the_installed_dev_tools_match_the_declared_exact_pins
        DEV_DEPENDENCY_MISMATCH: ruff is pinned to 0.16.0 but 0.16.2 is installed;
        coverage is pinned to 7.15.2 but 7.15.4 is installed

python3 -m unittest tests.test_dependency_contract.DevPinClassificationTests
exit 0  (OK)   # the host-independent half
```

#### Falsifiability sample

- A = 13 new assertions (`DevPinClassificationTests`, `tests/test_dependency_contract.py:578`–`:632`).
  S = ceil(sqrt(13)) = 4.
- Route: **isolated-worktree** (managed probe refused: `ScratchWorkspaceSafetyError:invalid probe
  spec before allocation … unreadable probe spec` — `run-probes --spec` requires a JSON probe-spec
  file, not a test module path).
- Product mutated: `classify_dev_pins` in `tests/test_dependency_contract.py` (the shipped artifact
  of this card; never an assertion). Guarding command:
  `python3 -m unittest tests.test_dependency_contract.DevPinClassificationTests`.
- Baseline before mutation: exit 0, OK.

| # | Mutation (product) | Measured red set |
|---|--------------------|------------------------|
| M1 | `:355` `elif found != pin:` → `elif found == pin:` (the DoD's own revert) | `test_a_drifted_pin_is_one_mismatch_naming_both_versions`, `test_a_matching_pin_is_neither_a_mismatch_nor_missing`, `test_absent_and_drifted_packages_stay_in_their_own_lists` |
| M2 | `:353` `if found is None:` → `if False:` (absent becomes a fabricated drift) | `test_absent_and_drifted_packages_stay_in_their_own_lists`, `test_an_absent_package_is_missing_and_never_a_mismatch` |
| M3 | `:346` the `DEV_DEPENDENCY_NOT_EXACT` guard → `if False:` | `test_a_requirement_with_two_clauses_is_rejected_by_name` |
| M4 | `:337` `if not requirements:` → `if False:` (empty subject set reads clean) | `test_an_empty_subject_set_is_rejected_rather_than_vacuously_clean` |

4 of 4 mutations turned red. Restored byte-identically: `git status --porcelain` empty.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** tests_pass=false for the WHOLE module, and that is host state, not a card defect: tests.test_dependency_contract exits 1 at the delivered commit because this host has ruff 0.16.2 / coverage 7.15.4 against pins 0.16.0 / 7.15.2. The card's own DoD-3 requires exactly this failure. But it means the report's 'strongest test tests.test_dependency_contract' and any 'published gate block is green' reading is NOT reproducible on this host — the published block would stop here.

---

### IMPL-45 — Refuse a prototype comment dump at intake, where the misroute lands ⚠️

**Status:** `partial` — 5 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.
Outcome: **partial** — five of six DoD bullets met; bullet 5's byte ceiling is measurably
breached as written (`impl-guide/SKILL.md` is **33,212 B**, not "at or below 33,000 B").

#### DoD checklist

| # | Bullet | Result | Evidence |
|---|--------|--------|----------|
| 1 | `## INPUT` refuses a prototype comment dump by name and names `design-prototype`, `/ux-review`, `/conversion-review`, `/legal-review` | **met** | `impl-guide/SKILL.md:53–55`: "A prototype comment dump is not a source report and is no input here: run a `design-prototype` workshop round, then `/ux-review`, `/conversion-review` or `/legal-review`, and bring their findings report here." It sits before the first `### ` sub-route (`### Goal-resume input`), i.e. in the prose that reads the argument |
| 2 | A named test asserts it and fails when the sentence is deleted | **met** | `tests/test_prototype_delivery_handoff_contract.py:937` `PrototypeCommentDumpIntakeRefusalTests` — three tests; mutation M1 below (deleting the sentence from the shipped file) turned red all three |
| 3 | The four `OP-05` brief scores are byte-identical before and after this card, to 4 dp, because no `description:` changed | **met** | the card's whole diff (`git show 2beb0de -- impl-guide/SKILL.md`) is +4 body lines at `@@ -50,6 +50,10 @@`, nothing in frontmatter. Running the card's own four-brief matcher at HEAD and again with the sentence deleted gives **identical** output (`diff` empty) |
| 4 | `routing-briefs.json` and `families.json` unmodified by this card | **met** | `git show --stat 86b2e35` and `git show --stat 2beb0de` each touch exactly `impl-guide/SKILL.md` and `tests/test_prototype_delivery_handoff_contract.py`; no fixture |
| 5 | `impl-guide/SKILL.md` at or below 33,000 B and `tools/skill_payload_budget.py` exits 0 | **NOT MET as written / superseded** | `wc -c impl-guide/SKILL.md` → **33212**. The tool exits 0 only because `TARGET_BYTES` was raised 33,000 → 37,000 at `18ede85` (a `landed` decision in `docs/audits/operator-decisions-20260903-0839.md`). The card's step 4 explicitly said to "pay for the addition in the same file"; that was not done — the global target moved instead |
| 6 | Existing tests pass; gate block green | **met (gate-block half delegated)** | `python3 -m unittest tests.test_prototype_delivery_handoff_contract` → exit 0, `Ran 19 tests in 5.277s ... OK` |

#### Matcher reading at HEAD

```
EN         [('impl-guide', 2.5854545454545454), ('design-prototype', 1.623916083916084), ('outcome-review', 1.373916083916084), ('conversion-review', 0.583916083916084)]
PL_no_diac [('design-prototype', 1.0), ('learn-project', 1.0), ('impl-guide', 0.25), ('outcome-review', 0.25)]
PL_diac    [('design-prototype', 2.0), ('review-cycle', 1.25), ('learn-project', 1.0), ('impl-guide', 0.25)]
bare_PL    [('design-prototype', 2.0), ('brain-memory', 0), ('conversion-review', 0), ('extended-code-review', 0)]
```

Identical with the card's sentence removed, which is the DoD-3 property. These figures differ
from both the guide's emission values (EN 2.4588235294117646) and the implementation report's
claimed "before" values (EN 2.5892857142857144) — other cards in the same round moved other
skills' `description:` text. Neither drift is attributable to this card.

#### Falsifiability sample

- A = 8 new assertions (`PrototypeCommentDumpIntakeRefusalTests`,
  `tests/test_prototype_delivery_handoff_contract.py:937`–`:975`). S = ceil(sqrt(8)) = 3.
- Route: **isolated-worktree** (managed probe refused before allocation:
  `ScratchWorkspaceSafetyError:invalid probe spec … unreadable probe spec`).
- Product mutated: `impl-guide/SKILL.md`. Guarding command:
  `python3 -m unittest tests.test_prototype_delivery_handoff_contract.PrototypeCommentDumpIntakeRefusalTests`.

| # | Mutation (product) | Measured red set |
|---|--------------------|------------------------|
| M1 | delete the whole 3-line refusal sentence | `test_deleting_the_refusal_sentence_reddens_the_contract`, `test_input_section_refuses_a_comment_dump_and_names_the_review_route`, `test_the_refusal_precedes_every_input_sub_route` |
| M2 | drop `or /legal-review, ` from the sentence (one route missing) | `test_deleting_the_refusal_sentence_reddens_the_contract`, `test_input_section_refuses_a_comment_dump_and_names_the_review_route` |
| M3 | move the sentence below the first `### ` sub-heading (present but too late) | `test_input_section_refuses_a_comment_dump_and_names_the_review_route`, `test_the_refusal_precedes_every_input_sub_route` |

3 of 3 turned red. Restored byte-identically (`restored identical: True`, `git status --porcelain` empty).

**Architecture:** ⚠️ See the unmet Definition-of-Done detail above; where a file outside the card's declared scope moved, or a declared file did not move, it is named there.

**Notes:** 1) Report ## Card DoD readings says IMPL-45 6/6; I measure 5/6 — impl-guide/SKILL.md is 33,212 B against the DoD's explicit 33,000 B ceiling. The report's Deviations item 2 is transparent about the revert/restore and the operator raise, but the card row still reads 6/6. 2) Report's claimed pre-change EN score is 2.5892857142857144; I measure 2.5854545454545454 at the delivered commit. The drift is caused by other cards' description edits later in the round, not by this card — but the report's recorded 'before' figure is no longer reproducible.

---

### IMPL-46 — Make skill discovery independently readable, without a truncating pipe ✅

**Status:** `verified` — 4 of 4 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Outcome: **verified**.

#### DoD checklist

| # | Bullet | Result | Evidence |
|---|--------|--------|----------|
| 1 | A named test fails when `discover` is made to skip any one skill directory, and the message names the missing directory | **met** | `tests/test_skill_payload_budget.py:78` `test_an_omitted_skill_directory_fails_and_is_named`, plus the shared `assert_discovery_matches_directories` at `:61` whose message is `f"discovery omitted: {sorted(on_disk - measured)}"`. Measured under mutation M2 (product-side skip of `handover`): `AssertionError: … 'handover' : discovery omitted: ['handover']` |
| 2 | A named test fails when a phantom name is injected that has no `SKILL.md` directory | **met** | `:89` `test_a_phantom_measured_skill_fails_and_is_named`, ending `self.assertIn("phantom-skill", str(caught.exception))` over the `discovery invented:` message at `:72`; green at HEAD, and it reddens under every discovery mutation below |
| 3 | `skill_payload_budget.py --json` contains exactly one record whose `skill` is `session-learnings`, and the existence half is a separate command | **met** | `python3 tools/skill_payload_budget.py --json` → exit 0, a JSON list of **30** records, `session-learnings` record count = **1**. Existence half, separate command: `ls -d session-learnings` → `session-learnings`. Neither is piped into `head` |
| 4 | `coverage --include='tools/*' --fail-under=83` passes; existing tests pass; gate block green | **met (coverage/gate halves delegated)** | `python3 -m unittest tests.test_skill_payload_budget` → exit 0, `Ran 20 tests in 0.392s ... OK`. The coverage floor is owned by the authoritative sweep |

#### Implementation read

`tools/skill_payload_budget.py:109 discover(root)` is a plain `root.glob("*/SKILL.md")` excluding
`node_modules` and `.git`. The new test derives the directory-side set from `iterdir` with the
same exclusions (`tests/test_skill_payload_budget.py:27–46`) and asserts **set equality** with
`{measure(path).skill for path in budget.discover(root)}` — not a floor, not a membership check.

#### Test reading

```
python3 -m unittest tests.test_skill_payload_budget
exit 0
Ran 20 tests in 0.392s
OK
```

#### Falsifiability sample

- A = 18 new assertions (`tests/test_skill_payload_budget.py:27`–`:150`). S = ceil(sqrt(18)) = 5.
- Route: **isolated-worktree** (managed probe refused before allocation:
  `ScratchWorkspaceSafetyError:invalid probe spec … unreadable probe spec`).
- Product mutated: `tools/skill_payload_budget.py`. Guarding command:
  `python3 -m unittest tests.test_skill_payload_budget`.

| # | Mutation (product) | Measured red set |
|---|--------------------|------------------------|
| M1 | `discover` excludes `session-learnings` | `test_a_phantom_measured_skill_fails_and_is_named`, `test_an_omitted_skill_directory_fails_and_is_named`, `test_measured_skills_equal_the_directories_holding_a_skill_md`, `test_session_learnings_is_discovered_exactly_once`, `test_the_json_rendering_emits_one_record_per_discovered_skill` |
| M2 | `discover` excludes `handover` (a *different* skill — the DoD's "any one directory") | `test_a_phantom_measured_skill_fails_and_is_named`, `test_measured_skills_equal_the_directories_holding_a_skill_md`, `test_the_json_rendering_emits_one_record_per_discovered_skill` |
| M3 | glob narrowed to `[a-m]*/SKILL.md` | 7 tests incl. `test_main_fails_when_an_unlisted_skill_exceeds_the_target` and `test_a_directory_without_a_skill_md_is_in_neither_set` |
| M4 | `--json` rendering drops the last record | `test_the_json_rendering_emits_one_record_per_discovered_skill`, `test_main_reports_the_exemption_and_fails_on_a_stale_entry` |
| M5 | `measure()` returns `path.parent.name + "-phantom"` (a phantom in the measured set) | 7 tests incl. `test_a_phantom_measured_skill_fails_and_is_named` and `test_the_live_exemption_is_still_justified_by_measurement` |

5 of 5 turned red. Restored byte-identically (`restored identical: True`, `git status --porcelain` empty).

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None. Report claims 4/4 and 'strongest test tests.test_skill_payload_budget'; my measurement agrees on every bullet.

---

### IMPL-47 — Refuse a `Read how` whose alternation cannot survive its own table ✅

**Status:** `verified` — 5 of 5 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Outcome: **verified**.

#### DoD checklist

| # | Bullet | Result | Evidence |
|---|--------|--------|----------|
| 1 | A named test refuses a post-boundary `Read how` cell selecting a BRE with an alternation pattern, and its message names the report path, the finding ref and `-E` | **met** | `tests/test_report_content_contract.py:2989` `test_no_post_rule_read_how_cell_selects_a_basic_regex_alternation`; its `self.fail(...)` interpolates `{record}` (report path), `{ref}` (finding ref) and ends "select `-E` (or `-P`)". Synthetic both-directions proof at `:3134` `test_a_synthetic_row_is_refused_post_rule_and_spared_pre_rule`, which also asserts the named ref is `` `docs/audits/x.md#OP-05` `` |
| 2 | The same test accepts `-E` and `-P` spellings and a `grep` cell with no alternation at all | **met** | `:3066` `test_the_predicate_refuses_a_basic_alternation_and_spares_every_other_shape`: `grep -cEi`, `grep -cP`, `grep --extended-regexp`, `egrep`, a shell pipeline pipe, `grep -c 'no commit'`, a non-grep cell and `grep -cf patterns.txt` all return `[]`; `grep -ci 'a\|b'` and `fgrep -c 'a\|b'` return the pattern |
| 3 | Every committed report in the tree at the chosen boundary is in the pre-boundary partition; gate green with no report edited | **met** | boundary `BASIC_REGEX_RULE_COMMIT = "75a6362"` (`:2790`). Re-derived independently: 134 pre-rule reports carry an `## Expected effects` table, 40 post-rule; **post-rule violating reports = 0**, pre-rule violating = 21. No `docs/` report is touched by the card's commit `139f3dc` |
| 4 | Running the sweep with the boundary removed reddens on the existing corpus | **met — independently re-measured** | with the partition dropped, `basic_regex_alternation_rows` yields **41 rows across 21 committed reports** (0 of them post-rule). This reproduces the implementation report's claim exactly. Mutation M5 gives the other direction: moving the boundary to HEAD empties the post-rule set and reddens `test_the_post_rule_corpus_the_sweep_inspects_is_not_empty` |
| 5 | Existing tests pass; new tests cover the change | **met** | `python3 -m unittest tests.test_report_content_contract.BasicRegexAlternationInExpectedEffectsTests -v` → exit 0, `Ran 6 tests in 9.228s ... OK` |

#### Corpus reading (independent re-derivation)

```
post-rule reports with an Expected effects table: 40
pre-rule  reports with an Expected effects table: 134
post-rule violating reports: 0
pre-rule  violating reports: 21
pre-rule  violating rows (boundary removed => failures): 41
```

Floors recorded in the module: `PRE_RULE_BASIC_REGEX_REPORT_FLOOR = 134`,
`PRE_RULE_BASIC_REGEX_VIOLATION_FLOOR = 21`, `POST_RULE_BASIC_REGEX_REPORT_FLOOR = 33`
(post-rule set has since grown to 40, above its floor).

#### Falsifiability sample

- A = 25 new assertions/`self.fail`s (`tests/test_report_content_contract.py:2962`–`:3196`).
  S = ceil(sqrt(25)) = 5.
- Route: **isolated-worktree** (managed probe refused before allocation:
  `ScratchWorkspaceSafetyError:invalid probe spec … unreadable probe spec`).
- Product mutated: the predicate and boundary constant in
  `tests/test_report_content_contract.py` (this card's whole shipped scope). Guarding command:
  `python3 -m unittest tests.test_report_content_contract.BasicRegexAlternationInExpectedEffectsTests`.

| # | Mutation (product) | Measured red set |
|---|--------------------|------------------------|
| M1 | `if "|" in pattern:` → `if False:` (nothing is ever flagged) | `test_a_synthetic_row_is_refused_post_rule_and_spared_pre_rule`, `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing`, `test_the_predicate_refuses_a_basic_alternation_and_spares_every_other_shape` |
| M2 | short flag `E` no longer sets `extended` (only `P` does) | `test_the_predicate_refuses_a_basic_alternation_and_spares_every_other_shape` |
| M3 | drop `from_file` from the `if from_file or extended or pattern is None:` guard | **nothing — suite stayed green** |
| M4 | `egrep` no longer implies an extended dialect | `test_the_predicate_refuses_a_basic_alternation_and_spares_every_other_shape` |
| M5 | `BASIC_REGEX_RULE_COMMIT` `75a6362` → `16aa807` (boundary at HEAD) | `test_the_post_rule_corpus_the_sweep_inspects_is_not_empty` |

4 of 5 turned red. Restored byte-identically (`restored identical: True`,
`git status --porcelain` empty).

**Candidate IV (dead disjunct, not a card failure).** M3 reddens nothing. The only `-f` case the
suite asserts is `` `grep -cf patterns.txt CLAUDE.md` ``, where the short-flag branch already
consumes the filename and leaves `pattern is None`, so the `from_file` disjunct never decides that
case. A long-form `grep --file=p.txt 'a\|b'` — where `--file=…` sets `from_file` but the pattern
operand is still read — is the shape the disjunct actually guards, and nothing asserts it.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None. The report's headline claim for this card (boundary removed => 41 subtest failures across 21 committed reports) is independently reproduced by my own re-derivation.

---

### IMPL-48 — Make the startup memory bundle task-selective and its bound section-aware ✅

**Status:** `verified` — 5 of 5 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Outcome: **verified**.

#### DoD checklist

| # | Bullet | Result | Evidence |
|---|--------|--------|----------|
| 1 | `brain-memory/SKILL.md` carries a routing table mapping task class to core files, with `AI/Owner-Profile.md` conditional on people/company/communication work | **met** | `brain-memory/SKILL.md:71` `### Startup routing table`; rows `:75`–`:83`: `code`/`ui`/`vault`/`openclaw` → Owner-Profile **no**, `people`/`company`/`communication` → **yes**. Step 1 of the order of lookup (`:60`) now reads "Core, by task class — apply the startup routing table below", and the old unconditional wording is asserted absent at `:874` |
| 2 | `references/memory-schema.md` states a section-aware bounded fallback and the minimum-headroom rule, and no longer instructs headings-only as the sole over-bound behaviour | **met** | `references/memory-schema.md:88` states the single bound ("up to 40,000 B"); `:90` "Over the bound, read the sections `brain-memory`'s startup routing table selects … and say in the output which sections were read and which were skipped"; `:92` "**Minimum headroom: 8,192 B.** … report it by name". `grep "headings only"` over the file returns nothing (asserted at `:848`) |
| 3 | A named test over a synthetic vault fixture fails when the fallback is reverted to headings-only | **met** | `tests/test_brain_memory_contract.py:665` `StartupRoutingContractTests`, fixture `build_vault` at `:783` (45,000 B agreement). Mutation M1 below reverts the schema directive to a headings-only cliff and reddens four named tests including `test_over_bound_agreement_yields_the_selected_sections_not_headings_only` |
| 4 | `skill_payload_budget.py` exits 0; `test_the_recorded_family_maximum_matches_a_live_remeasure` green with the `memory` family re-recorded byte-exactly; no ceiling rises | **met for this card; see note** | budget exit 0. `python3 -m unittest tests.test_skill_behaviour -k test_the_recorded_family_maximum_matches_a_live_remeasure` → exit 0, `Ran 1 test ... OK`. The `memory` record names this card's contribution exactly: "references/memory-schema.md +1,247 B (IMPL-48)" inside the chapter-4 wave-1/2 re-record, **NO BREACH** against the then-85,000 B ceiling. **Note:** the family ceiling did later move 94,000 → 123,000 B by an explicit 2026-09-03 operator raise recorded in the same fixture, driven by IMPL-51/IMPL-52-era growth, not by this card |
| 5 | Existing tests pass; gate block green | **met (gate-block half delegated)** | `python3 -m unittest tests.test_brain_memory_contract` → exit 0, `Ran 54 tests in 106.736s ... OK` |

#### Test reading

```
python3 -m unittest tests.test_brain_memory_contract
exit 0
Ran 54 tests in 106.736s
OK

python3 -m unittest tests.test_brain_memory_contract.StartupRoutingContractTests
exit 0  (OK)   # the mutation baseline
```

#### Falsifiability sample

- A = 28 new assertions (`StartupRoutingContractTests`, `tests/test_brain_memory_contract.py:665`–`:878`).
  S = ceil(sqrt(28)) = 6.
- Route: **isolated-worktree** (managed probe refused before allocation:
  `ScratchWorkspaceSafetyError:invalid probe spec … unreadable probe spec`).
- Products mutated: `references/memory-schema.md` and `brain-memory/SKILL.md`. Guarding command:
  `python3 -m unittest tests.test_brain_memory_contract.StartupRoutingContractTests`.

| # | Mutation (product) | Measured red set |
|---|--------------------|------------------------|
| M1 | schema `:90` over-bound directive → "read its headings only and say so" (the reverted cliff) | `test_over_bound_agreement_yields_the_selected_sections_not_headings_only`, `test_over_bound_read_names_every_skipped_section`, `test_over_bound_read_of_an_unmatched_task_class_keeps_the_universal_section`, `test_the_schema_no_longer_makes_headings_only_the_over_bound_read` |
| M2 | schema `:92` "**Minimum headroom: 8,192 B.**" → "**Headroom:**" | `test_the_schema_states_one_bound_and_the_minimum_headroom_rule` |
| M3 | schema `:88` bound 40,000 → 50,000 B | 4 tests, incl. all three over-bound fixture tests (the 45,000 B fixture stops being over the bound) |
| M4 | SKILL routing row `code` Owner-Profile `no` → `yes` | `test_the_routing_table_makes_the_owner_profile_conditional` |
| M5 | SKILL routing row `ui` sections `universal, ui` → `ui` | `test_the_routing_table_makes_the_owner_profile_conditional` |
| M6 | schema `:90` "which sections were read and which were skipped" → "which sections were read" | **nothing — suite stayed green** |

5 of 6 turned red. Restored byte-identically (`restored identical: True`,
`git status --porcelain` empty).

**Candidate IV (weak assertion, not a card failure).** M6 reddens nothing.
`test_the_schema_no_longer_makes_headings_only_the_over_bound_read` checks
`self.assertIn("skipped", directive)` against the whole paragraph, and the word survives in the
paragraph's own rationale clause ("a selective read that names no skipped section is
indistinguishable from a complete one"). The *directive* can therefore drop its
report-what-was-skipped obligation while the assertion still passes — which is precisely the
"silent selective read" the card names as a failure of itself in its own edge cases.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** DoD-4's 'No ceiling rises' is true of this card's own contribution (+1,247 B, no breach) but not of the delivered tree: tests/fixtures/skill-behaviour/context-budget.json records the memory family ceiling at 123,000 B, raised 94,000 -> 123,000 on 2026-09-03 by an explicit operator raise (and 85,000 -> 94,000 one wave earlier on a real breach). Neither raise is attributed to IMPL-48. Report claims 5/5; I measure 5/5 with that note.

---

### IMPL-49 — Give the session receipt a thin and a durable profile with a size budget ✅

**Status:** `verified` — 6 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Subject tree: `16aa807d5b5ece70ec951d9e2f4432cb3509c095` (fast-forwarded into the agent's own
worktree `/Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_6aa716e9-07a-10`;
`git rev-parse HEAD` printed the delivered SHA).

**Outcome: verified — 6/6 DoD met.**

#### DoD checklist, re-measured

##### 1. Both skills state the same two profiles, the same selection rule and the same per-profile budget, one-receipt-per-top-level-task unchanged — MET

- `brain-memory/SKILL.md:136` `### Receipt profiles: \`thin\` and \`durable\``, with the selection
  rule at `:144-153` and the budget table at `:156-158`
  (`thin … 2,500 B` / `durable … 12,000 B`).
- `session-wrap-up/SKILL.md:205-226` carries the same paragraph, the same five-item selection rule
  and a byte-identical budget table.
- One-receipt rule unchanged: `brain-memory/SKILL.md:134` `**Always write the note.**`;
  `session-wrap-up/SKILL.md:201` `**A note is always written.**`;
  `brain-memory/SKILL.md:138` "Exactly one receipt per top-level task, always."
- Guarded by `test_both_skills_state_the_same_profiles_selection_rule_and_budgets`
  (`tests/test_brain_memory_contract.py:1224`) and
  `test_both_skills_still_state_the_always_write_rule` (`:1264`), both green.

##### 2. The profile adds no value to the vault-owned `record_type` vocabulary — MET

`brain-memory/SKILL.md:140-142`: "It is a discipline over sections and size, **not** a
`record_type`: that vocabulary and its `delivery_state` pairs are enumerated by the vault's own
`AI/Sessions/__manifest.md`, which this repository does not own and this field never extends."
Mirrored at `session-wrap-up/SKILL.md:207-211`. Guarded by
`test_the_profile_adds_no_record_type_or_delivery_state_value` (`:1253`), green.

##### 3. `doctor.sh --session-quality` warns on an over-budget thin receipt and on a backlog dump, and keeps its existing status semantics — MET

- `brain-memory/setup/doctor.sh:269-274` `receipt_profile_budget()` → `thin) printf '2500'`,
  `durable) printf '12000'`.
- `:276-299` `has_backlog_dump()` — four or more consecutive table rows whose first cell is a bare
  finding ref.
- `:356-374` the two `warn` calls, under the comment "both of these WARN and never fail".
- `warn()` at `:52` prints `WARN %s` and returns; it does not touch the exit status.
- `test_a_thin_and_a_durable_note_keep_the_pre_existing_exit_status` (`:1147`) green.

##### 4. A named test fails when the proportionality warning is removed — MET (measured, see falsifiability M1/M2/M3/M6)

##### 5. shellcheck clean; `skill_payload_budget.py` exits 0; the `memory` family maximum matches a live remeasure and no ceiling rises — MET

- `git ls-files -z -- '*.sh' | xargs -0 shellcheck --severity=error` → exit `0`, no output.
- `python3 tools/skill_payload_budget.py` → exit `0` (`largest: design-prototype (43942 B)`).
- Live remeasure via `invocation_bytes` over `families.json`: `memory recorded 89347 live 89347
  match True`.
- "no ceiling rises": at the card's own integration point the `memory` ceiling was **unchanged**.
  Fixture at `b8bb38d` (`chore: re-record the context budget … [chapter 4 waves 1-2]`, the re-record
  that follows `7ed7e08` = IMPL-49) reads `memory: (85000, 83529)` — the same 85,000 ceiling the
  guide-adding commit `dc65288` carries. This card raised nothing.
  See `## Disagreements` for the delivered-tree figure.

##### 6. Existing tests pass — MET for what this agent is scoped to run

`python3 -m unittest tests.test_brain_memory_contract -v` → exit `0`, `Ran 54 tests in 113.046s`,
`OK`. The whole published gate block is owned by the separate sweep and was not re-run here.

#### Test reading

| Command | Exit | Result line |
|---|---|---|
| `python3 -m unittest tests.test_brain_memory_contract -v` | 0 | `Ran 54 tests in 113.046s` … `OK` |
| `python3 -m unittest tests.test_brain_memory_contract.ReceiptProfileContractTests` (baseline for the samples) | 0 | `Ran 15 tests in 3.172s` … `OK` |
| `python3 tools/skill_payload_budget.py` | 0 | — |
| `git ls-files -z -- '*.sh' \| xargs -0 shellcheck --severity=error` | 0 | — |

#### Falsifiability sample

- `A = 32` — `git show 7ed7e08 -- tests/test_brain_memory_contract.py | grep -c "^+.*self\.assert"`.
- `S = ceil(sqrt(32)) = 6`.
- Route: **isolated-worktree**. The managed route was attempted once
  (`python3 references/scratch_workspace.py run-probes --repo <this worktree> --ref 16aa807… --owner
  verifier:ch4f …`) and returned
  `refusal_reason: "validation-error:ScratchWorkspaceSafetyError:invalid probe spec before
  allocation: probespec/p1.json: spec must be an object with a \`probes\` list"` —
  i.e. it refused on the spec shape, not on concurrency. Authoring a conforming multi-probe spec was
  not warranted for six one-line mutations, and this agent already runs in a dedicated isolated git
  worktree. Every mutation below was applied to the **shipped artifact**, never to a test.
- Guarding test run each time: `python3 -m unittest tests.test_brain_memory_contract.ReceiptProfileContractTests`.

| # | Product mutation (old → new) | File | MEASURED red set |
|---|---|---|---|
| M1 | `thin) printf '2500' ;;` → `thin) printf '3000' ;;` | `brain-memory/setup/doctor.sh` | `test_over_budget_thin_receipt_warns_and_names_the_note_and_the_budget`, `test_the_linter_budgets_match_the_budgets_both_skills_publish` (`FAILED (failures=2)`) |
| M2 | `if [ "$size" -gt "$budget" ]` → `-lt` | `brain-memory/setup/doctor.sh` | 6 tests: `test_a_backlog_dump_warns_and_removing_the_table_clears_it`, `test_a_short_durable_receipt_is_never_warned_about`, `test_a_thin_and_a_durable_note_keep_the_pre_existing_exit_status`, `test_over_budget_thin_receipt_warns_and_names_the_note_and_the_budget`, `test_thin_receipt_within_budget_draws_no_proportionality_warning`, `test_three_refs_are_not_a_backlog_dump` |
| M3 | `if (run >= 4) found = 1` → `run >= 400` | `brain-memory/setup/doctor.sh` | `test_a_backlog_dump_warns_and_removing_the_table_clears_it` (1) |
| M4 | `**Always write the note.**` → `**Zapisz notatke.**` | `brain-memory/SKILL.md` | `test_both_skills_still_state_the_always_write_rule` (1) |
| M5 | thin budget `2,500 B` → `3,000 B` in the mirror table only | `session-wrap-up/SKILL.md` | `test_both_skills_state_the_same_profiles_selection_rule_and_budgets` (1) |
| M6 | `warn "sesja $base: profil …"` → `fail "sesja $base: profil …"` | `brain-memory/setup/doctor.sh` | `test_a_thin_and_a_durable_note_keep_the_pre_existing_exit_status`, `test_over_budget_thin_receipt_warns_and_names_the_note_and_the_budget` (2) |

Every mutation turned red at least one test; none was a green control. Each was restored with
`git checkout -- <path>` and `git status --porcelain` printed nothing after each restore and at the
end of the card.

#### Disagreements with the implementation report

1. **Delivered-tree ceiling.** The report's `## Card DoD readings` row says `IMPL-49 | 6/6`, and I
   agree — but the DoD's "no ceiling rises" clause is only true when read at the card's own
   integration point. On the tree I was asked to measure (`16aa807`) the `memory` family ceiling is
   **123,000 B**, against **85,000 B** at the guide-adding commit `dc65288`. The rise is not this
   card's: `bba79df` (wave 3, IMPL-50's wave) took it 85,000 → 94,000, and `3d8e8bf` took it
   94,000 → 123,000 as a filed integrator decision
   (`docs/audits/operator-findings-20260903-1121-context-ceilings-limit-capability.md#OP-01`, which
   the report itself records under `## Deviations from plan` item 11 as having **no** decision row).
   Recorded so the figure is not hidden behind an attribution.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** Report says 6/6; I agree. But the DoD's 'no ceiling rises' clause is only true read at the card's own integration point: at b8bb38d (the waves 1-2 re-record following 7ed7e08) memory is (85000, 83529), unchanged from the guide-adding commit dc65288's 85000. At the DELIVERED tree 16aa807 the memory ceiling is 123,000 B. The rise is not this card's (bba79df 85,000->94,000 in IMPL-50's wave; 3d8e8bf 94,000->123,000 as a filed integrator raise the report's deviation item 11 records as still carrying no decision row). Recorded so the delivered-tree figure is not hidden behind the attribution.

---

### IMPL-50 — Stop loading the whole session index, and check its freshness before trusting it ⚠️

**Status:** `partial` — 5 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Subject tree: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

**Outcome: partial — 5/6 DoD met.** The card's five content bullets are all met and provable; the
sixth bullet's "no ceiling rises" clause is measurably false, and it is false *because of this
card*.

#### DoD checklist, re-measured

##### 1. No unconditional full-index read; pre-retrieval freshness check, bounded slice, lexical fallback on lag — MET

`brain-memory/SKILL.md:62` (lookup step 3) now reads, verbatim:
"**Never load `AI/Sessions/__index.md` whole.** Run the bounded two-number freshness check from
`### Is curation due? — one bounded check, never an action` *before* retrieval … Below the threshold
… `grep` it for the task's terms and read only the matching rows — a bounded query slice, never the
file. At or over the threshold, or with no index at all, skip the index and fall back to a local
lexical search (`grep`/`rg`) over `<vault_root>/AI/Sessions/`, and say which route you took."
Guarded by `test_read_path_never_loads_the_whole_index_unconditionally`
(`tests/test_memory_curate_terminal_gate.py:463`). The lag threshold is stated once:
`test_lag_threshold_is_stated_once_and_reused` (`:478`) asserts
`BRAIN_MEMORY.count("gap of 25 notes or more") == 1`.

##### 2. Reverse-supersession rule and the `snapshot_date`-against-`updated` comparison, with consequences — MET

- `brain-memory/SKILL.md:67` "**Supersession is read in both directions.** … A conclusion with an
  inbound `supersedes:` is presented labelled as superseded, together with what replaced it; it is
  never presented as current and never suppressed".
- `brain-memory/SKILL.md:61` "Compare `snapshot_date` against `updated:` before treating Current
  State as current: when the two differ … read its content as of `snapshot_date` and say so, and
  confirm any project state you are about to act on against the session log rather than the
  snapshot."
- Guarded by `test_reverse_supersession_labels_and_never_suppresses` (`:485`) and
  `test_snapshot_date_is_compared_against_updated_with_a_consequence` (`:493`).

##### 3. `memory-curate/SKILL.md` states the deterministic refresh as a separately runnable half; a named test fails when the halves are re-coupled — MET

`memory-curate/SKILL.md:75` `### The deterministic refresh is separately runnable`, `:77-87`
("Phase 1 is the **deterministic refresh** … without Phases 2–5 … never entered implicitly by asking
for the refresh"). `test_recoupling_the_refresh_to_consolidation_reddens_the_contract` (`:425`)
is the named test; measured red under mutation N5 below.

##### 4. No second authority store; derived views stated as derived; a named test asserts the refresh writes nowhere else — MET

`memory-curate/SKILL.md:63-66` ("The index is derived, so it is never the source" … "derived from the
rows"), `:83` ("Run alone, it writes exactly one path, `AI/Sessions/__index.md`").
`test_refresh_writes_only_the_derived_index_and_nothing_else` (`:433`) and
`test_derived_slices_stay_derived_and_add_no_second_store` (`:447`); both measured red under N5/N6.

##### 5. The `Drafts/` / `Quicknotes/` / `Dashboards/` prohibition unchanged and still asserted — MET

`tests/test_memory_curate_terminal_gate.py:20`
`FORBIDDEN_WRITE_DIRECTORIES = ("Drafts/", "Quicknotes/", "Dashboards/")`, consumed by
`test_refresh_writes_only_the_derived_index_and_nothing_else`.
`memory-curate/SKILL.md:29-30` "never write to any of them"; `brain-memory/SKILL.md:305, :309`.

##### 6. `skill_payload_budget.py` exits 0; the `memory` maximum matches a live remeasure; **no ceiling rises** — NOT MET

- `python3 tools/skill_payload_budget.py` → exit `0`. ✔
- Live remeasure: `memory recorded 89347 live 89347 match True`. ✔
- **No ceiling rises: false, and attributable to this card.** The `memory` ceiling was `85,000 B`
  at the guide-adding commit `dc65288` and at `b8bb38d` (the waves 1-2 re-record). The very next
  integration re-record, `bba79df` — commit subject
  `chore: re-record the context budget and re-floor review and memory [chapter 4 wave 3]` — carries
  `memory: (94000, 85234)`. `git log --oneline b8bb38d..bba79df` shows this card's commit
  `bfad054 feat: stop loading the whole session index … [IMPL-50]` inside that range, and the
  measured maximum it left (85,234 B) is **above** the 85,000 B ceiling that then had to move. The
  delivered tree carries `123,000 B` after the later integrator raise at `3d8e8bf`.

  The card's own `What to do` step 1 grows `brain-memory/SKILL.md`, which is in the `memory` family,
  so this is not an unrelated coincidence: the card breached its family ceiling and the ceiling was
  re-floored in the same wave. That is exactly what the bullet forbids.

#### Test reading

| Command | Exit | Result line |
|---|---|---|
| `python3 -m unittest tests.test_memory_curate_terminal_gate -v` | 0 | `Ran 17 tests in 0.009s` … `OK` |
| `python3 tools/skill_payload_budget.py` | 0 | — |

#### Falsifiability sample

- `A = 30` — `git show bfad054 -- tests/test_memory_curate_terminal_gate.py | grep -c "^+.*self\.assert"`.
- `S = ceil(sqrt(30)) = 6`.
- Route: **isolated-worktree** (same managed-route note as `ch4f-IMPL-49.md`: the managed CLI refused
  before allocation on the probe-spec shape, `spec must be an object with a \`probes\` list`, not on
  concurrency). All mutations hit shipped `SKILL.md` prose, never a test.
- Guarding run each time: `python3 -m unittest tests.test_memory_curate_terminal_gate`.

| # | Product mutation (old → new) | File | MEASURED red set |
|---|---|---|---|
| N1 | `**Never load \`AI/Sessions/__index.md\` whole.**` → `read \`AI/Sessions/__index.md\` when it exists,` | `brain-memory/SKILL.md` | `test_read_path_never_loads_the_whole_index_unconditionally` (1) |
| N2 | `*before* retrieval` → `after retrieval` | `brain-memory/SKILL.md` | `test_read_path_never_loads_the_whole_index_unconditionally` (1) |
| N3 | `**Supersession is read in both directions.**` → `**Links are followed.**` | `brain-memory/SKILL.md` | `test_read_path_never_loads_the_whole_index_unconditionally`, `test_reverse_supersession_labels_and_never_suppresses` (2) |
| N4 | `Compare \`snapshot_date\` against \`updated:\`` → `check \`snapshot_date\`` | `brain-memory/SKILL.md` | `test_read_path_never_loads_the_whole_index_unconditionally`, `test_snapshot_date_is_compared_against_updated_with_a_consequence` (2) |
| N5 | `### The deterministic refresh is separately runnable` → `#### A step of consolidation` | `memory-curate/SKILL.md` | 4: `test_derived_slices_stay_derived_and_add_no_second_store`, `test_recoupling_the_refresh_to_consolidation_reddens_the_contract`, `test_refresh_half_is_separately_runnable_from_consolidation`, `test_refresh_writes_only_the_derived_index_and_nothing_else` |
| N6 | `never a second store` → `a second store` | `memory-curate/SKILL.md` | `test_derived_slices_stay_derived_and_add_no_second_store`, `test_refresh_half_is_separately_runnable_from_consolidation` (2) |

No green control. Each restored with `git checkout -- <path>`; `git status --porcelain` empty after
each and at the end.

#### Disagreements with the implementation report

1. **`## Card DoD readings` says `IMPL-50 | 6/6 | 6 | yes`. My measurement is 5/6.** The
   "no ceiling rises" clause of DoD bullet 6 is false and is caused by this card's own wave: the
   `memory` ceiling moved `85,000 → 94,000` at `bba79df`, whose commit range contains `bfad054`
   (this card), and whose subject explicitly says "re-floor review and **memory**". The report does
   record the *later* raise (deviation item 11, `94,000 → 123,000` at `3d8e8bf`) but never records
   the wave-3 re-floor against this card, and it counts the bullet as met.

**Architecture:** ⚠️ See the unmet Definition-of-Done detail above; where a file outside the card's declared scope moved, or a declared file did not move, it is named there.

**Notes:** Report's `## Card DoD readings` says `IMPL-50 | 6/6 | 6 | yes`; my measurement is 5/6. The report records the LATER ceiling raise (deviation item 11: memory 94,000 -> 123,000 at 3d8e8bf) but never records the wave-3 re-floor 85,000 -> 94,000 at bba79df, which is the one this card caused, and it counts the bullet as met.

---

### IMPL-51 — Resolve the audit scope before vault-review loads areas or looks for a bot ✅

**Status:** `verified` — 6 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Subject tree: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

**Outcome: verified — 6/6 DoD met.**

#### DoD checklist, re-measured

##### 1. `vault-review/SKILL.md` states the scope-resolution step before area selection, names the three profiles, and makes the bot hunt conditional — MET

- `vault-review/SKILL.md:32` `## SCOPE RESOLUTION`, `:34` "This step runs **first** — before area
  selection and before any area reference file is loaded."
- Three profiles at `:40` `**\`shared-agent-memory\`**`, `:44` `**\`openclaw/full-vault\`**`,
  `:48` `**\`explicit-folder\`**`.
- Bot hunt at `:66` "3. **Locate the bot — conditionally, on the profile resolved above.**" with
  `:71-72` "locate a bot only when an interface actually under audit depends on one — the condition
  is dependency, not profile name."
- Ordering is machine-checked: `scope_precedes_area_loading()`
  (`tests/test_vault_review_scope_contract.py:34`) requires `## SCOPE RESOLUTION` to appear before
  both `## REVIEW AREAS` and the first `references/vault-review-areas-01-06.md` citation.

##### 2. The agentize threshold and the default area set are stated as profile-scoped, not vault-total-scoped — MET

- `:124` "**The default set is profile-scoped, not vault-total-scoped.**" with per-profile defaults
  at `:126-130`.
- `:154` "**Agentize on large lanes.** Above 500 notes **in the resolved lane** — never the vault
  total —".
- Guarded by `test_area_default_set_is_profile_scoped` (`:118`) and
  `test_agentize_threshold_is_lane_scoped` (`:128`).

##### 3. A named test fails when scope resolution is moved after area loading, and when any profile name is removed — MET

Measured directly: mutations V1 and V2 below. The in-module counter-cases
`test_moving_scope_resolution_after_area_loading_fails` (`:89`) and
`test_removing_any_profile_name_fails` (`:98`) exist and are green.

##### 4. `references/untrusted-content.md` remains the stated first read for every profile, asserted by the new module — MET

`vault-review/SKILL.md:35` "…remains the first read of the run for every profile"; `:61` in
`## PREPARATION` "Follow `references/untrusted-content.md` before the first vault read".
`test_untrusted_content_is_first_read_for_every_profile` (`:136`) requires the reference in **both**
the scope section and the preparation section, plus the exact phrase — green.

Two supporting bullets from the card's `What to do` are also present, though not separate DoD lines:
`:77` builds the writer map "from the actual `generated_by` frontmatter present in that lane", and
`:51-52` states the unresolvable-scope stop ("asks the operator once … It never falls back to
`openclaw/full-vault`"), guarded by `test_unresolvable_scope_stops_instead_of_defaulting` (`:144`).

##### 5. `skill_payload_budget.py` exits 0; the `memory` family maximum matches a live remeasure and no ceiling rises — MET

- `python3 tools/skill_payload_budget.py` → exit `0`.
- `memory recorded 89347 live 89347 match True`.
- No ceiling rise attributable to this card: `9c25101` (IMPL-51) sits in the range
  `b8bb38d..8306a85`, and the fixture at that wave's re-record `8306a85` reads
  `memory: (94000, 89347)` — the same `94,000 B` ceiling `bba79df` already carried before this card
  ran. This card grew the family maximum `85,234 → 89,347` and stayed inside the ceiling.
  The delivered tree's `123,000 B` comes from the later integrator raise (see `## Disagreements`).

##### 6. Existing tests pass — MET for what this agent is scoped to run

`python3 -m unittest tests.test_vault_review_scope_contract -v` → exit `0`, `Ran 10 tests in
0.008s`, `OK`. New file `tests/test_vault_review_scope_contract.py` exists as the card's Scope
requires. The whole published gate block is owned by the separate sweep.

#### Test reading

| Command | Exit | Result line |
|---|---|---|
| `python3 -m unittest tests.test_vault_review_scope_contract -v` | 0 | `Ran 10 tests in 0.008s` … `OK` |
| `python3 tools/skill_payload_budget.py` | 0 | — |

#### Falsifiability sample

- `A = 16` — `git show 9c25101 -- tests/test_vault_review_scope_contract.py | grep -c "^+.*self\.assert"`.
- `S = ceil(sqrt(16)) = 4`.
- Route: **isolated-worktree** (managed route attempted once and refused before allocation on the
  probe-spec shape — `spec must be an object with a \`probes\` list` — not on concurrency).
- Guarding run each time: `python3 -m unittest tests.test_vault_review_scope_contract`.

| # | Product mutation (old → new) | File | MEASURED red set |
|---|---|---|---|
| V1 | `## SCOPE RESOLUTION` → `## SCOPE CHOICE` | `vault-review/SKILL.md` | 5: `test_all_three_profiles_are_named`, `test_moving_scope_resolution_after_area_loading_fails`, `test_scope_resolution_precedes_area_and_reference_loading`, `test_unresolvable_scope_stops_instead_of_defaulting`, `test_untrusted_content_is_first_read_for_every_profile` |
| V2 | `**\`explicit-folder\`**` → `**\`folder-scope\`**` | `vault-review/SKILL.md` | `test_all_three_profiles_are_named` (1) |
| V3 | `the condition is dependency, not profile name.` → `the condition is dependency.` | `vault-review/SKILL.md` | `test_bot_location_is_profile_conditional` (1) |
| V4 | `in the resolved lane` → `in the vault` | `vault-review/SKILL.md` | `test_agentize_threshold_is_lane_scoped` (1) |

No green control. Each restored with `git checkout -- vault-review/SKILL.md`;
`git status --porcelain` empty after each and at the end.

#### Disagreements with the implementation report

1. **Delivered-tree ceiling, recorded rather than charged to this card.** The report's
   `IMPL-51 | 6/6` agrees with my count. The DoD's "no ceiling rises" clause is nonetheless false
   when read against the delivered tree alone: `memory` is `123,000 B` at `16aa807` against
   `85,000 B` at the guide-adding commit `dc65288`. The rise splits into `85,000 → 94,000` at
   `bba79df` (IMPL-50's wave, not this card's) and `94,000 → 123,000` at `3d8e8bf` (the filed
   integrator raise the report's deviation item 11 records as still carrying no decision row). This
   card's own wave held the ceiling, which is why I count the bullet met.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** Report says 6/6; I agree. Recorded for completeness: read against the delivered tree alone the 'no ceiling rises' clause is false (memory 123,000 B at 16aa807 vs 85,000 B at dc65288), but the rise splits into bba79df (IMPL-50's wave) and 3d8e8bf (the filed integrator raise). This card's own wave held the ceiling at 94,000.

---

### IMPL-52 — Make a family's lost headroom a gate, not a warning in a report ✅

**Status:** `verified` — 6 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Subject tree: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

**Outcome: verified — 6/6 DoD met.** This is *better* than the implementation report claims
(`4/6`); see `## Disagreements`.

#### DoD checklist, re-measured

Live derivation of every family at the delivered tree (fraction `headroom_rule_fraction = 0.1`):

| Family | Ceiling | Recorded max | Headroom | Share | Acknowledgement |
|---|---|---|---|---|---|
| review | 214,000 | 142,103 | 71,897 | 33.60% | none ✔ |
| delivery | 255,000 | 164,038 | 90,962 | 35.67% | none ✔ |
| experience | 154,000 | 133,706 | 20,294 | 13.18% | none ✔ |
| design | 57,000 | 51,416 | 5,584 | 9.80% | `"5,584 B — design-prototype is payload-exempt …"` ✔ |
| memory | 123,000 | 89,347 | 33,653 | 27.36% | none ✔ |

##### 1. Every family below the fraction carries an acknowledgement whose figure matches exactly; every family at or above it carries none — MET

Only `design` is below 10% (9.80%), and its `headroom_acknowledgement`
(`tests/fixtures/skill-behaviour/context-budget.json:569`) leads with exactly `5,584 B`, which is
`57,000 − 51,416`. The four families at or above the fraction carry no acknowledgement.
`test_a_family_below_the_headroom_rule_carries_a_recorded_acknowledgement`
(`tests/test_skill_behaviour.py:2786`) is green over the live fixture.

##### 2. Deleting one acknowledgement reddens the new test naming that family, its headroom in bytes and its fraction — MET, measured

Mutation H1 (delete `design`'s acknowledgement line) produced, verbatim:
`design has 5,584 B of headroom (9.80% of its 57,000 B ceiling), below the recorded 10.00%, and
carries no headroom_acknowledgement. Record one starting "5,584 B" and saying what the next
mandatory-path addition is expected to do. Do not move the ceiling` — family, bytes and fraction all
named.

##### 3. Changing an acknowledgement's figure without changing the ceiling or the recorded maximum reddens the new test — MET, measured

Mutation H2 (`5,584 B` → `5,585 B`) produced:
`design's headroom_acknowledgement leads with 5,585 B; its recorded headroom is 5,584 B (57,000 -
51,416). Re-record the acknowledgement, not the ceiling`.

##### 4. No `ceiling_bytes` value changes in this card, and no ceiling is derived from `measured_max_bytes` by any new code — MET

- `git show 7049070 --stat` → `tests/test_skill_behaviour.py | 136 ++++…`, **1 file changed, 136
  insertions, 0 deletions** — the code half touches no fixture at all.
- The fixture half `8306a85`: filtering its diff for `"ceiling_bytes"` returns **zero** `+`/`-`
  lines. Only `measured_max_bytes`, the five `headroom_acknowledgement` additions, the new
  `headroom_rule_fraction: 0.1` key and the `on_failure` prose moved.
- `headroom_acknowledgement_defects()` (`tests/test_skill_behaviour.py:2704-2769`) reads
  `spec["ceiling_bytes"]` and never computes one; its own docstring says "It derives no ceiling:
  two ceilings are deliberately below what the 1.10 rule would give."

##### 5. `B0_CONTEXT_REMEASUREMENT_HISTORY` and every other recorded-history constant in `tests/test_skill_behaviour.py` are byte-identical after this card — MET

`7049070` is the only commit of this card that touches that file and it is purely additive
(0 deletions); `grep -c B0_CONTEXT_REMEASUREMENT_HISTORY` over its diff returns `0`.

##### 6. Existing tests pass — MET for what this agent is scoped to run

`python3 -m unittest tests.test_skill_behaviour.ContextCostTests -v` → exit `0`,
`Ran 37 tests in 8.619s`, `OK (skipped=1)`. The whole published gate block is owned by the sweep.

Also confirmed for this card's `What to do` step 4: the fixture's `on_failure` text now names
**both** branches ("That is one failure branch. The other is a family that still fits but has
drifted below headroom_rule_fraction …"), replacing the old "That is the one failure branch."

#### Test reading

| Command | Exit | Result line |
|---|---|---|
| `python3 -m unittest tests.test_skill_behaviour.ContextCostTests -v` | 0 | `Ran 37 tests in 8.619s` … `OK (skipped=1)` |

#### Falsifiability sample

- `A = 12` — `git show 7049070 -- tests/test_skill_behaviour.py | grep -c "^+.*self\.assert"`.
- `S = ceil(sqrt(12)) = 4`.
- Route: **isolated-worktree** (managed route attempted once and refused before allocation on the
  probe-spec shape, not on concurrency).
- Product mutated: `tests/fixtures/skill-behaviour/context-budget.json` — the shipped fixture the
  gate reads. No test body was touched. Every mutated file was JSON-validated before being written.
- Guarding run each time: `python3 -m unittest tests.test_skill_behaviour.ContextCostTests`.

| # | Product mutation | MEASURED red set |
|---|---|---|
| H1 | delete `design`'s `headroom_acknowledgement` line | `test_a_family_below_the_headroom_rule_carries_a_recorded_acknowledgement` (1), message names `design`, `5,584 B`, `9.80%`, `10.00%` |
| H2 | `"5,584 B` → `"5,585 B` in `design`'s acknowledgement | same test (1), message names both `5,585 B` and `5,584 B` |
| H3 | rename the top-level key `headroom_rule_fraction` → `headroom_rule_fraction_disabled` | same test (1) — the gate refuses a fixture without a numeric fraction rather than passing vacuously |
| H4 | insert a stale `"33,653 B — stale leftover."` acknowledgement into `memory` (27.36% headroom) | same test (1), message: `memory has 33,653 B of headroom (27.36% …), at or above the recorded 10.00%, but still carries a headroom_acknowledgement … remove it` |

No green control — every mutation turned red the gate. Each restored with
`git checkout -- tests/fixtures/skill-behaviour/context-budget.json`; `git status --porcelain`
empty after each and at the end.

An earlier attempt at H1 raised `json.decoder.JSONDecodeError` **before** writing, so the tree was
never mutated on that pass; the accompanying test run was discarded as a no-op rather than reported.

#### Disagreements with the implementation report

1. **`## Card DoD readings` says `IMPL-52 | 4/6 | 6 | yes`; I measure 6/6.** Every bullet is
   provable at the delivered tree, including the two that are easiest to get wrong — no
   `ceiling_bytes` moved in either of this card's commits (`7049070`, `8306a85`), and
   `B0_CONTEXT_REMEASUREMENT_HISTORY` is untouched because `7049070` has zero deletions. The report
   under-reports its own card; the disagreement is in the delivery's favour and closes nothing that
   was open.
2. The report's `## Card readings` row for this card records the `Read how` re-run as
   `170000 159272` against the emission `78000 / 77283`, and says "the defect the card names
   (headroom read by nothing) is still present at `1296a2d`". Both halves are consistent with what I
   measure at `16aa807`, where the defect is now *absent* because the gate exists.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** Report's `## Card DoD readings` says `IMPL-52 | 4/6 | 6 | yes`; I measure 6/6. Both bullets easiest to fail are provable: no ceiling_bytes moved in either of this card's commits (7049070, 8306a85), and B0_CONTEXT_REMEASUREMENT_HISTORY is untouched because 7049070 has zero deletions. The report under-reports its own card; the disagreement is in the delivery's favour and closes nothing.

---

### IMPL-53 — Write the missing implementation report for the 20260805-1022 round ✅

**Status:** `verified` — 6 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Subject tree: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

**Outcome: verified — 6/6 DoD met.**

Produced artifact:
`docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-impl-report-20260903-0720.md`
(339 lines, added by `f331531 feat: v12 round delivery evidence [IMPL-53, IMPL-54]`).

#### DoD checklist, re-measured

##### 1. The report exists at the stated path with a minute stamp, cites the guide by exact path and `IMPL-1`..`IMPL-3` by exact card refs, and records `f7fb362` as the result commit — MET

- `ls docs/impl-guides | grep 'code-review-report-v12-impl-guide-20260805-1022'` returns exactly one
  `-impl-report-` sibling, stamped `20260903-0720` — a minute stamp, not a day stamp.
- `:6` `**Source:** \`docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md\`, \`none\``
  and `:31` repeat the guide by exact path.
- `:43` `**Attempted card subset:**` carries all three refs in full
  (`…-1022.md#IMPL-1`, `#IMPL-2`, `#IMPL-3`), and `## Card results` (`:124-130`) has one row per
  card, each keyed by the same exact ref.
- `:60` `**Result commit:** \`f7fb3621857b19c62109a48e24f4c62ee3f37546\``.

##### 2. `git cat-file -e f7fb362^{commit}` exits 0 and the report's commit cell is Git's value — MET

Re-run here: `git cat-file -e f7fb362^{commit}` → exit `0`;
`git rev-parse f7fb362^{commit}` → `f7fb3621857b19c62109a48e24f4c62ee3f37546`, byte-identical to the
cell. The report states the resolution method in the cell itself (`:60-62`), including the peeled
form the card's step 2 requires.

##### 3. The report states that it was written after the fact and names what could not be recovered — MET

- `:10` "**Written after the fact.** The 2026-08-05 round shipped its code as a single commit and
  wrote no implementation report."
- `:15-22` defines three mandatory labels (`quoted` / `re-derived` / `unrecoverable`) and states
  "nothing carries none".
- Named unrecoverables include: `Start profile` (`:38`), `Worker terminal receipts` (`:44`),
  per-agent attribution inside the changed set (`:58`), `Runtime and workspace mode` (`:66`), the
  round's own applied reasoning tier (`:71`), the per-bullet card walk (`:136-149`) and every probe
  target/payload/red-set (`:151-166`).

##### 4. `python3 references/finding_guard.py check --root . --base HEAD` exits 0 with the report staged — MET

Re-run at the delivered tree (where the report is tracked, i.e. its content is in the index):
exit `0`, output
`finding guard: ok (899 findings, 889 cards, 188 open); 834 artifacts in scope, 834 Git-visible,
0 changed since the base`.

##### 5. The staged content gates named above run with the report staged and are green — MET

`grep -l tracked_markdown_records tests/*.py` names nine files; skipping `tests/contract_support.py`
leaves eight modules. Measured here:

| Module | Exit | Result line |
|---|---|---|
| `tests.test_report_content_contract` (classes M–W, 17 classes) | 0 | `Ran 94 tests in 276.088s` … `OK` |
| `tests.test_report_content_contract.LandedDecisionContractTests` | 0 | `Ran 8 tests in 14.360s` … `OK` |
| `tests.test_report_content_contract` (classes A–L, verbose run) | — | 140 `... ok` lines, **0** `FAIL:`/`ERROR:`; the run was cut by the harness's background bound (`EXIT=143`, SIGTERM), never by a failure. `LandedDecisionContractTests` was the class in flight and is re-run green above, so every class in the module has a green reading. |
| `tests.test_lightweight_contract` | 0 | `Ran 70 tests in 76.053s` … `OK` |
| `tests.test_falsifiable_card_contract` | 0 | `Ran 83 tests in 3.115s` … `OK` |
| `tests.test_goal_loop_contract` + `tests.test_gate_reader_scope_contract` + `tests.test_review_cycle_change_brief_contract` + `tests.test_runtime_execution_contract` (one run) | 0 | `Ran 274 tests in 339.261s` … `OK` |

Seven of the eight modules measured green. `tests.test_finding_guard` was **not** run here — it is
the heaviest module in the suite and the separate whole-block sweep owns it; `finding_guard.py check`
itself, the gate that module guards, exits 0 above.

##### 6. No committed artifact in the `…-1022` chain is modified — MET

`git log --oneline dc65288..HEAD --name-only -- 'docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022*'`
lists only *additions and their revert*: `ea7b43b` added `…-impl-report-20260903-0521.md`,
`257c025` reverted that file, and `f331531` added `…-impl-report-20260903-0720.md`. None of the
eleven pre-existing artifacts of the chain (the guide, `…-verify-report-20260805-1147.md` and the
eight downstream links) appears in any diff.

#### Test reading

Primary: `python3 references/finding_guard.py check --root . --base HEAD` → exit `0`.
Strongest named test: `tests.test_report_content_contract` — see the table under DoD 5.

#### Falsifiability sample

- `A = 0`. `git show f331531 --stat` reports **1 file changed, 339 insertions** and that file is the
  Markdown report itself. The card introduced no new or changed assertion anywhere in the tree, so
  there is no assertion to mutate. `S = 0`.
- Recorded zero, with the reason stated: this is a documentation-only card whose entire product is
  one artifact, and the guide's own `## Test scenarios` for it says the report's faithfulness is
  "**Not testable, and why**".
- Route: **isolated-worktree** (the managed CLI was attempted once for this session's samples and
  refused before allocation on the probe-spec shape — `spec must be an object with a \`probes\`
  list` — not on concurrency).
- What I did instead of a mutation, because the card's figures are the falsifiable part: I re-opened
  every source the report claims to quote and checked the figures byte-for-byte. See
  `ch4f-IMPL-54.md` `## Attribution audit` — all seven spot-checked figures resolve exactly.

`git status --porcelain` is empty; no mutation was applied for this card.

#### Disagreements with the implementation report

None. The report's `IMPL-53 | 6/6` matches my count, and its `## Card results` claim
(`f331531`, first attempt reverted `257c025`, original `ea7b43b`) is exactly what the commit log
shows.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None. The report's `IMPL-53 | 6/6` matches my count and its `## Card results` claim (f331531, first attempt reverted 257c025, original ea7b43b) is exactly what the commit log shows. One scope note: `tests.test_finding_guard` — the eighth `tracked_markdown_records` module — was not run here (heaviest module in the suite; the separate whole-block sweep owns it), though `finding_guard.py check` itself exits 0.

---

### IMPL-54 — Put the 20260805-1022 round's non-card evidence into an artifact a reader opens ✅

**Status:** `verified` — 5 of 5 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Subject tree: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

**Outcome: verified — 5/5 DoD met.**

Subject artifact (extended in place, never duplicated):
`docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-impl-report-20260903-0720.md`.

#### DoD checklist, re-measured

##### 1. The report carries a probe-results section, a resolved reasoning-tier row, and a `## Deviations from plan` section naming the `TARGET_EXEMPTIONS` decision and the three-family context-budget re-record — MET

- `## Probe results` at `:151`, with the mandated seven-column header
  (`Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference)`)
  and **zero data rows**, followed by its stated reason at `:156-166`: no 2026-08-05 mutation
  retained target, payload, command or red set, so no row could be replayed. The card's edge case
  forbids raw totals in the table; the totals live in prose in
  `## The round's mutation evidence, and what survives of it` (`:167`), attributed to the artifact
  that recorded each.
- **Reasoning-tier row resolved**, and split exactly as the guide's `IMPL-53` step 3 asks
  (`:70-75`): (a) the 2026-08-05 round's own applied tier — `unrecoverable`, stated as such; (b) the
  runtime that *authored this report* — Workstream F, card tier `standard`, model **Opus 5**
  (`claude-opus-5`), effort **`medium`**, read from this session's harness record.
- `## Deviations from plan` at `:258` carries five items; item 1 is the `TARGET_EXEMPTIONS`
  decision and item 2 is the three-family context-budget re-record, with a per-family
  before/after/delta table.

##### 2. The two edge cases `IMPL-3` raised are stated in the report in prose, not by reference to a commit message — MET

`## The two edge cases \`IMPL-3\` raised, stated in full` at `:204`.
- Edge case one (`:209-217`): `latest-changes-review`'s fenced template does need the block, and the
  round implemented it — the rewritten Step 6.2 is quoted in both its old and new form.
- Edge case two (`:218-226`): exactly one exemption exists and it is a **path**, not a skill —
  `latest-changes-review`'s clean chat-only result, whose bracketed template note is quoted in full.

##### 3. Every figure in the added sections is attributed to `git show f7fb362`, the guide, or the committed verification report, or labelled unrecoverable — MET

Attribution audit — I re-opened each source and compared:

| Figure in the report | Claimed source | My re-measurement |
|---|---|---|
| 442 tracked `.md` in the swept corpus | re-derived, `git ls-tree -r --name-only f7fb362 \| grep -c '\.md$'` | `442` ✔ |
| 16 files changed, 1,037 insertions, 74 deletions | re-derived, `git show --stat f7fb362` | `16 files changed, 1037 insertions(+), 74 deletions(-)` ✔ |
| "the old rule moved 1,742 lines from quoted to LIVE across 73 files; the new rule moves none" | quoted, commit message | present at line 9 of `git show f7fb362 --format=%B --no-patch` ✔ |
| "compared 356 of 356 artifacts against the base" | quoted, commit message | present at lines 22–23 ✔ |
| "8 match, 1 green-control, 1 under-prediction" | quoted, commit message | present verbatim ✔ |
| "would retire a shipped flow" | quoted, commit message | present at line 17 ✔ |
| `30,166 B` against the `30,000 B` target; "Nothing restatement-shaped was left to cut" | quoted, commit message | present at lines 31–32 ✔ |
| `"166 B over; the hard cap is untouched and unwaivable"` | the commit's diff of `tools/skill_payload_budget.py` | present as an added line in that diff ✔ |
| review 60,200 → 60,409 / experience 112,204 → 112,405 / memory 59,382 → 59,601 | re-derived from the commit's diff of `context-budget.json` | the three `-`/`+` `measured_max_bytes` pairs are exactly those six numbers ✔ |
| the three verifier mirror mutations (`#IV-09`, `#IV-17`, `#IV-22`) | quoted, `…-verify-report-20260805-1147.md` `## Expected effects` | attributed in-text to that committed report and explicitly labelled "that verifier's mirror rather than this round's own" |

Nothing in the added sections carries an unattributed figure; everything else is labelled
`unrecoverable` (`:136-149`, `:156-166`, deviation items 4 and 5).

##### 4. `finding_guard.py check --root . --base HEAD` exits 0 with the report staged, and the staged content gates are green after the additions — MET

- `python3 references/finding_guard.py check --root . --base HEAD` → exit `0`,
  `finding guard: ok (899 findings, 889 cards, 188 open); 834 artifacts in scope, 834 Git-visible,
  0 changed since the base`.
- Content gates: seven of the eight `tracked_markdown_records` modules measured green — full table
  in `ch4f-IMPL-53.md` DoD 5. `tests.test_finding_guard` is left to the whole-block sweep.

##### 5. Exactly one implementation report exists for the `…-1022` guide; no second report and no committed artifact edit — MET

`ls docs/impl-guides | grep 'code-review-report-v12-impl-guide-20260805-1022-impl-report-'` returns
exactly one path (`…-impl-report-20260903-0720.md`). The earlier `…-0521` attempt was reverted at
`257c025` and is absent from the delivered tree. No pre-existing artifact of the chain appears in any
diff of the round (see `ch4f-IMPL-53.md` DoD 6).

Also checked against the card's own edge cases: the deviations section lists **five** items, not
zero, and both unplanned actions the card names are among them.

#### Test reading

| Command | Exit | Result line |
|---|---|---|
| `python3 references/finding_guard.py check --root . --base HEAD` | 0 | `finding guard: ok (899 findings, 889 cards, 188 open); 834 artifacts in scope, 834 Git-visible, 0 changed since the base` |
| `tests.test_report_content_contract` classes M–W | 0 | `Ran 94 tests in 276.088s` … `OK` |
| `tests.test_report_content_contract.LandedDecisionContractTests` | 0 | `Ran 8 tests in 14.360s` … `OK` |
| `tests.test_lightweight_contract` | 0 | `Ran 70 tests in 76.053s` … `OK` |
| `tests.test_falsifiable_card_contract` | 0 | `Ran 83 tests in 3.115s` … `OK` |
| four remaining content modules in one run | 0 | `Ran 274 tests in 339.261s` … `OK` |

#### Falsifiability sample

- `A = 0`, `S = 0`. `f331531` changed exactly one file — the Markdown report — and introduced no new
  or changed assertion anywhere. There is nothing to mutate that this card authored.
- Recorded zero with its reason; the guide's own `## Test scenarios` for this card ends with a
  "**Not testable, and why**" entry for the same reason.
- Route: **isolated-worktree** (the managed CLI was attempted once this session and refused before
  allocation on the probe-spec shape, `spec must be an object with a \`probes\` list`, not on
  concurrency).
- In place of a mutation I ran the attribution audit in DoD 3, which is the falsifiable part of a
  documentation-only card: ten figures re-derived or re-quoted from `git show f7fb362`, its two
  file-level diffs and the committed verification report. All ten match.

`git status --porcelain` is empty; no mutation was applied for this card.

#### Disagreements with the implementation report

None on the outcome. Two notes:

1. The report's `## Card DoD readings` says `IMPL-54 | 5/5 | 5 | yes`, and the guide's card carries
   exactly five `- [ ]` bullets, so the denominator is right.
2. The report's `## Probe results` line "No probe owed — … `IMPL-54` DoD 1: the bullet requires the
   produced report to *carry a probe-results section*; that report carries the mandated seven
   columns with zero rows and its own stated reason" is accurate as written — I confirmed the header
   row, the zero data rows and the stated reason at `:151-166` of the produced artifact.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None on outcome. The report's `IMPL-54 | 5/5 | 5 | yes` matches the guide's five checkboxes, and its `## Probe results` line 'No probe owed — ... that report carries the mandated seven columns with zero rows and its own stated reason' is accurate: I confirmed the header row, zero data rows and the stated reason at :151-166 of the produced artifact.

---

### IMPL-55 — Make a guide step that names a required report artifact reportable ✅

**Status:** `verified` — 6 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095` in an isolated worktree
(`/Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_6aa716e9-07a-11`).
Result commit claimed by the report: `0395dd9`.

#### DoD checklist — 6/6 met

1. **`start-impl/SKILL.md` carries the obligation at its report step and names `## Deviations from
   plan` as the destination.** MET. `start-impl/SKILL.md:475-478`, directly under the
   `## Deviations from plan` heading of the implementation-report template
   (`start-impl/SKILL.md:472`):
   "A guide `What to do` step naming an artifact this report must carry is reportable: either that
   artifact is in the report, or one `## Deviations from plan` entry names the card and the step. A
   card whose named artifact is neither present nor deviated may not be recorded `implemented`."
2. **A derived guard reddens both when the obligation sentence is deleted and when the section it
   names is renamed.** MET. `tests/test_falsifiable_card_contract.py:2094`
   `ReportedArtifactObligationTests` extracts the sentence from the template and resolves every
   backticked heading it names against `block_headings(...)`. Measured: deleting the sentence
   reddens 4 of its 4 tests; renaming the section to `## Nowhere at all` reddens
   `test_the_section_the_obligation_names_resolves_in_the_template` alone (samples M1/M2 below).
3. **A post-boundary report whose guide names a required report artifact produces exactly one
   error; the deviation entry clears it.** MET. `tests/test_report_content_contract.py:12987`
   `reported_artifact_errors` + `ReportedArtifactIsCarriedOrDeviatedTests:13036`
   (`test_an_unreported_required_artifact_is_exactly_one_named_error`,
   `test_a_recorded_deviation_discharges_the_obligation`). Green in the clean class run below.
4. **The tracked committed corpus produces zero new errors under the boundary scoping.** MET.
   `test_the_committed_corpus_is_scoped_at_the_rule_commit` (boundary
   `REPORTED_ARTIFACT_RULE_COMMIT = "b75bee0"`, `tests/test_report_content_contract.py:12823`)
   asserts `offenders == {}` over the post-rule set and floors the frozen pre-rule set. Green.
5. **`tools/skill_payload_budget.py` exits 0 and `finding_guard.py check --root . --base HEAD` is
   green.** MET.
   - `python3 tools/skill_payload_budget.py` -> exit 0, `largest: design-prototype (43942 B) |
     target: 37000 B | hard cap: 50000 B`.
   - `python3 references/finding_guard.py check --root . --base HEAD` -> exit 0,
     `finding guard: ok (899 findings, 889 cards, 188 open); 834 artifacts in scope, 834
     Git-visible, 0 changed since the base`.
6. **Existing tests pass; new tests cover the change; Ruff format/lint clean.** MET for everything I
   ran. `python3 -m ruff format --check .` -> exit 0 (`192 files already formatted`);
   `python3 -m ruff check .` -> exit 0 (`All checks passed!`). mypy and the coverage floors were
   NOT re-run here — the separate authoritative quality sweep owns them.

#### Test reading

- `python3 -m unittest tests.test_falsifiable_card_contract` -> `Ran 83 tests in 1.493s` / `OK`,
  exit 0.
- `python3 -m unittest tests.test_report_content_contract.ReportedArtifactIsCarriedOrDeviatedTests`
  -> `Ran 7 tests in 61.346s` / `OK`, exit 0 (clean tree).
- The whole `tests.test_report_content_contract` module was deliberately NOT re-run: the separate
  authoritative quality sweep owns it.

#### Falsifiability sample

A = 19 new assertions (`git show 0395dd9 -- tests | grep -c '^+.*self\.assert'`), so S = ceil(sqrt(19)) = 5.
Route: **isolated-worktree** — the managed probe route was not attempted; `run-probes` needs a
source-relative spec file and the host had 13 sibling agents live, so mutations were applied,
measured and restored in this agent's own worktree.

| # | Byte-exact product mutation | Guarding test run | MEASURED red set |
|---|------------------------------|-------------------|------------------------|
| M1 | delete the obligation sentence from `start-impl/SKILL.md` | `tests.test_falsifiable_card_contract.ReportedArtifactObligationTests` | `FAILED (failures=4)` — all four: `test_the_template_carries_the_obligation`, `test_the_obligation_names_both_discharges`, `test_the_section_the_obligation_names_resolves_in_the_template`, `test_an_unreported_artifact_blocks_the_implemented_outcome` |
| M2 | `` `## Deviations from plan` `` -> `` `## Nowhere at all` `` in that sentence | same | `FAILED (failures=1)` — `test_the_section_the_obligation_names_resolves_in_the_template` |
| M3 | delete " A card whose named artifact is neither present nor deviated may not be recorded `implemented`." | same | `FAILED (failures=1)` — `test_an_unreported_artifact_blocks_the_implemented_outcome` |
| M4 | in `reported_artifact_errors`, `if word.search(outside):` -> `if True:` | `tests.test_report_content_contract.ReportedArtifactIsCarriedOrDeviatedTests` | `FAILED (failures=3)` — `test_an_unreported_required_artifact_is_exactly_one_named_error`, `test_a_deviation_that_names_no_card_leaves_the_obligation_open`, `test_the_committed_corpus_is_scoped_at_the_rule_commit` |
| M5 | in the deviation half, `card in entry and word.search(entry)` -> `word.search(entry)` | same | `FAILED (failures=1)` — `test_a_deviation_that_names_no_card_leaves_the_obligation_open` |

All 5 mutations turned red. Restored after each with `git checkout -- <path>`;
`git status --porcelain` empty after every restore and at the end of the card.

#### Disagreements with the implementation report

None. The report records `implemented`, DoD 6/6; my re-measurement agrees.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None. Report: implemented, DoD 6/6; my measurement agrees.

---

### IMPL-56 — One probe row per DoD-named probe, or a stated reason per card ✅

**Status:** `verified` — 6 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Report claims result commit `02bf446`
(restore; first landed `b6c5196`, reverted `ecac415`).

#### DoD checklist — 6/6 met

1. **`start-impl/SKILL.md` states the per-DoD-probe row rule and the DoD-count ceiling, each naming
   the report section it applies to.** MET. `start-impl/SKILL.md:425-427`:
   "A `## Card results` DoD figure may not exceed the bullets evidenced." and
   "Each probe-naming DoD bullet owns one `## Probe results` row or a stated no-probe reason; a
   missing row is a skipped probe." Both sit beside the `## Card results` block of the
   implementation-report template.
2. **Deleting either sentence, or renaming `## Probe results` in the template, reddens a derived
   guard.** MET — measured, samples M1/M2/M4 below.
   `tests/test_falsifiable_card_contract.py:2179 ProbeCoverageObligationTests`.
3. **A post-boundary report with three probe bullets, one row and no reason errors naming the card
   and the two uncovered bullets; rows or per-bullet reasons clear it.** MET.
   `tests/test_report_content_contract.py:13278 probe_coverage_errors` and
   `ProbeRowPerDodNamedProbeTests:13355` —
   `test_three_named_probes_with_one_row_name_the_two_uncovered_bullets`,
   `test_a_grouped_row_covers_only_the_bullets_it_names`,
   `test_a_blank_stated_reason_does_not_clear_it`.
4. **A card recording a DoD figure above the bullets it evidences errors independently of the probe
   count.** MET. `dod_figure_errors` (`:13320`) plus
   `test_a_figure_above_the_bullet_count_errors_independently_of_probes` (asserts
   `probe_coverage_errors == []` first, then exactly one figure error, "above the 2 DoD bullets").
5. **The tracked corpus produces zero new errors; `tools/skill_payload_budget.py` exits 0.** MET.
   `test_the_committed_corpus_is_scoped_at_the_rule_commit` (boundary
   `PROBE_COVERAGE_RULE_COMMIT = "a5f2692"`) asserts `offenders == {}` on the post-rule set and
   floors 113 / 41 / 3 on the frozen pre-rule set. `python3 tools/skill_payload_budget.py` -> exit 0.
6. **Existing tests pass; new tests cover the change; Ruff and mypy clean.** MET for what I ran:
   `ruff format --check .` exit 0, `ruff check .` exit 0,
   `tests.test_falsifiable_card_contract` `Ran 83 tests` / `OK`. mypy and the coverage floors were
   NOT re-run (owned by the authoritative sweep).

#### Test reading

- `python3 -m unittest tests.test_falsifiable_card_contract` -> `Ran 83 tests in 1.493s` / `OK`,
  exit 0.
- `python3 -m unittest tests.test_report_content_contract.ProbeRowPerDodNamedProbeTests tests.test_report_content_contract.InstallationEvidenceFieldTests` on the clean tree -> `Ran 20 tests in 30.160s` / `OK`, exit 0. (The whole `tests.test_report_content_contract` module was deliberately NOT re-run: the separate authoritative quality sweep owns it, and under 13 concurrent agents it had not finished in 13 minutes.)

#### Falsifiability sample

A = 31 new assertions (`git show b6c5196 -- tests | grep -c '^+.*self\.assert'`), S = ceil(sqrt(31)) = 6.
Route: **isolated-worktree** (managed probe route not attempted — source-relative spec requirement
plus 13 concurrent agents on the host).

| # | Byte-exact product mutation | Guarding test run | MEASURED red set |
|---|------------------------------|-------------------|------------------------|
| M1 | delete the per-DoD-probe row sentence from `start-impl/SKILL.md` | `…ProbeCoverageObligationTests` | `FAILED (failures=4)` — `test_the_template_states_the_per_dod_probe_row_rule`, `test_each_rule_names_a_section_the_template_documents`, `test_the_row_rule_applies_to_the_probe_table_and_the_ceiling_to_card_results`, `test_a_missing_row_is_named_a_skipped_probe` |
| M2 | delete the `` `## Card results` DoD figure may not exceed…`` sentence | same | `FAILED (failures=3)` — `test_the_template_states_the_dod_count_ceiling`, `test_each_rule_names_a_section_the_template_documents`, `test_the_row_rule_applies_to_the_probe_table_and_the_ceiling_to_card_results` |
| M3 | drop "; a missing row is a skipped probe" | same | `FAILED (failures=1)` — `test_a_missing_row_is_named_a_skipped_probe` |
| M4 | `` `## Probe results` `` -> `` `## Probe outcomes` `` in the row rule | same | `FAILED (failures=2)` — `test_each_rule_names_a_section_the_template_documents`, `test_the_row_rule_applies_to_the_probe_table_and_the_ceiling_to_card_results` |
| M5 | in `probe_coverage_errors`, `uncovered = uncovered[generic:]` -> `uncovered = []` | `tests.test_report_content_contract.ProbeRowPerDodNamedProbeTests` | `FAILED (failures=5)` — `test_three_named_probes_with_one_row_name_the_two_uncovered_bullets`, `test_a_grouped_row_covers_only_the_bullets_it_names`, `test_a_blank_stated_reason_does_not_clear_it`, `test_an_unevidenced_probe_bullet_lowers_the_dod_ceiling`, `test_the_committed_corpus_is_scoped_at_the_rule_commit` |
| M6 | in `dod_figure_errors`, `if recorded > evidenced:` -> `if False:` | same | `FAILED (failures=3)` — `test_a_figure_above_the_bullet_count_errors_independently_of_probes`, `test_an_unevidenced_probe_bullet_lowers_the_dod_ceiling`, `test_the_committed_corpus_is_scoped_at_the_rule_commit` |

All 6 mutations turned red. Restored after each; `git status --porcelain` empty.

#### Disagreements with the implementation report

- The report's `## Card DoD readings` row records the worker's own figure as **5/6** against 6 guide
  checkboxes. **My re-measurement is 6/6** — every bullet, including the payload budget, holds at
  `16aa807`. The worker's 5/6 is explained by `## Deviations from plan` item 2: the card was
  reverted at `ecac415` because `tools/skill_payload_budget.py` exited 1 against the then-33,000 B
  target, and only restored at `02bf446` after the operator raised `TARGET_BYTES` to 37,000 at
  `18ede85`. The lower figure is honest for the moment it was taken and stale for the delivered
  tree. Outcome stays `verified`.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** Report's `## Card DoD readings` records the worker figure as 5/6; I measure 6/6 at 16aa807. Cause is in the report's own Deviations item 2: the card was reverted at ecac415 on a skill_payload_budget overflow against the then-33,000 B target and restored at 02bf446 after TARGET_BYTES was raised to 37,000 (18ede85). The 5/6 is a stale snapshot, not a shortfall.

---

### IMPL-57 — Publish the wrong-prediction mismatch rule once, and let the runner name the two cases apart ✅

**Status:** `verified` — 6 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Report claims result commit `f05991f`.

#### DoD checklist — 6/6 met

1. **`references/review-lifecycle.md` states both cases and which one is reported; deleting either
   case reddens a named contract test.** MET. `references/review-lifecycle.md:327-331` (incomplete
   prediction — "amended and re-run inside the card, never reported as it stands … The runner marks
   the overshoot `incomplete-prediction:` and names the extra members") and `:332-334` (a prediction
   naming an observable that did **not** redden — "is a mismatch and stays reported"). Deleting
   either bullet reddens exactly one named test (samples M1/M2).
2. **A probe predicting `{A}` whose run reddens `{A, B}` reports `mismatch` with the
   incomplete-prediction marker naming `B`.** MET. `tools/probe_runner.py:2400-2409`:
   `if verdict == "mismatch" and predicted < set(turned red):` emits
   `"incomplete-prediction: every predicted test turned red and these turned red with them: {extra}; …"`.
   Asserted by `tests.test_probe_runner.IncompletePredictionReasonTests.
   test_an_overshot_prediction_is_marked_and_names_the_extra_member` (green; reddens under M4).
3. **A probe predicting `{A, C}` whose run reddens `{A}` reports `mismatch` without that marker.**
   MET — `test_an_unreddened_predicted_member_carries_no_marker` (green; reddens under M5).
4. **The published verdict vocabulary is unchanged in both delivery skills and the report contract;
   a test asserts the words are exactly those.** MET.
   `start-impl/SKILL.md:454` and `impl-verify/SKILL.md:409` both read
   ``Verdicts: `match`, `mismatch`, `green-control`, `refused`, `restore-failed`, `skipped`.`` —
   byte-identical to the same lines at the card's base `bd3c13d`
   (`/tmp/ch4g/base-start-impl.md:432`, `/tmp/ch4g/base-impl-verify.md:411`).
   `IncompletePredictionRuleTests.test_every_published_verdict_vocabulary_is_the_closed_runner_set`
   derives every published vocabulary surface and asserts set equality with `VERDICTS`;
   `test_the_discrimination_marker_is_not_a_verdict_word` keeps `incomplete-prediction` out of it.
   *Note:* the DoD prose says "the exact five"; the closed set the code and the skills actually
   publish is **six** words. That is a wording defect of the guide, not of the delivery — the
   substance (unchanged vocabulary, asserted exactly) holds.
5. **`tools/skill_payload_budget.py` exits 0 with both delivery skills no larger than before.** MET.
   Budget exit 0. The card's own commit `f05991f` shrank both files:
   `start-impl/SKILL.md` 32,347 -> 32,344 B, `impl-verify/SKILL.md` 32,995 -> 32,994 B (measured
   `f05991f^` vs `f05991f`). Both are larger at HEAD only because sibling cards (IMPL-55/56/59) add
   to `start-impl/SKILL.md`, which this DoD does not govern.
6. **`coverage --include='tools/*' --fail-under=83` passes; existing tests pass; Ruff and mypy
   clean.** PARTIALLY re-measured here: `tests.test_probe_runner` `Ran 135 tests in 48.668s` / `OK`;
   `tests.test_falsifiable_card_contract` `Ran 83 tests` / `OK`; `ruff format --check .` and
   `ruff check .` both exit 0. The `tools/*` coverage floor and mypy were NOT re-run — the separate
   authoritative sweep owns them. I count this bullet met on the halves I could measure and defer
   the coverage/mypy half to that sweep.

#### Test reading

- `python3 -m unittest tests.test_probe_runner` -> `Ran 135 tests in 48.668s` / `OK`, exit 0.
- `python3 -m unittest tests.test_falsifiable_card_contract` -> `Ran 83 tests in 1.493s` / `OK`,
  exit 0.

#### Falsifiability sample

A = 24 new assertions (`git show f05991f -- tests | grep -c '^+.*self\.assert'`), S = ceil(sqrt(24)) = 5.
Route: **isolated-worktree**.

| # | Byte-exact product mutation | Guarding test run | MEASURED red set |
|---|------------------------------|-------------------|------------------------|
| M1 | delete the incomplete-prediction bullet from `references/review-lifecycle.md` | `…IncompletePredictionRuleTests` | `FAILED (failures=1)` — `test_the_overshot_prediction_is_amended_and_re_run_inside_the_card` |
| M2 | delete the "did **not** redden" bullet from the same file | same | `FAILED (failures=1)` — `test_a_prediction_that_did_not_redden_stays_a_reported_mismatch` |
| M3 | append `` , `incomplete-prediction` `` to `start-impl/SKILL.md`'s published Verdicts line | same | `FAILED (failures=2)` — `test_every_published_verdict_vocabulary_is_the_closed_runner_set` (skill='start-impl'), `test_the_discrimination_marker_is_not_a_verdict_word` (skill='start-impl') |
| M4 | `tools/probe_runner.py`: `if verdict == "mismatch" and predicted < set(turned red):` -> `if False:` | `tests.test_probe_runner.IncompletePredictionReasonTests` | `FAILED (failures=1)` — `test_an_overshot_prediction_is_marked_and_names_the_extra_member` |
| M5 | same line, `predicted < set(turned red)` -> `predicted != set(turned red)` | same | `FAILED (failures=1)` — `test_an_unreddened_predicted_member_carries_no_marker` |

All 5 mutations turned red. Restored after each; `git status --porcelain` empty.

#### Disagreements with the implementation report

None on outcome or DoD count (report: implemented, 6/6; mine: verified, 6/6). One guide-text
observation is recorded above: "the exact five" verdicts is really six.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None on outcome or DoD count (report: implemented; mine: verified 6/6). One guide-text inaccuracy recorded: DoD bullet 4 says 'the exact five' verdict words while the shipped closed set is six.

---

### IMPL-58 — Repair `review-cycle`'s ownership of its own two contract briefs ✅

**Status:** `verified` — 6 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Report claims result commit `ac6d678`
(cherry-picked from `ff26b8b`).

#### DoD checklist — 6/6 met

1. **The reading prints `review-cycle` for both briefs.** MET. Re-ran the card's own `Read how`
   verbatim from the worktree root:
   ```
   review-cycle <- Plan-only: emit the review cycle as a
   review-cycle <- Change checkout to add a retry action
   ```
   (Value at emission was `impl-guide` for both.)
2. **Neither `explicit-plan-only-en` nor `direct-change-en` carries a `known_limit`; both are now
   covered by `test_expected_owner_wins_every_brief`.** MET. Neither brief object in
   `tests/fixtures/skill-behaviour/routing-briefs.json` (lines 261-273 and 282-296) has a
   `known_limit` key; both keep `"expected": ["review-cycle"]`. Confirmed live by sample M1: reverting
   only the description edit makes `test_expected_owner_wins_every_brief` fail and the failure
   message names **both** briefs, which it could not do if either were still skipped.
3. **Every remaining `known_limit` carries a re-measured winner, expected score and ratio, and
   `test_known_limit_briefs_stay_accurately_measured` passes.** MET. 5 `known_limit` blocks remain;
   `python3 -m unittest tests.test_skill_behaviour` -> `Ran 255 tests in 64.428s` /
   `OK (skipped=1)`, exit 0.
4. **`test_recorded_routing_measurement_equals_the_live_corpus` passes with `known_limits` two lower
   and `omissions`/`false_claims` still zero.** MET. `measured.known_limits` is `5` at HEAD against
   `7` at the card's base `bd3c13d` (read from `git show bd3c13d:…routing-briefs.json`); `omissions`
   `0`, `false_claims` `0`. The test is green in the module run above and reddens under sample M2.
5. **`claim_threshold` is unchanged, and no `"brief"` string differs from HEAD.** MET.
   `claim_threshold` is `0.5` at both `bd3c13d` and HEAD. Set-diff of every `"brief"` string:
   `removed: []`; the only additions are the two `tests-review` briefs that IMPL-66 (a different
   card) added, so **no** existing brief was reworded.
6. **`tools/skill_payload_budget.py` exits 0; the suite, lossless guard, Ruff and mypy green.** MET
   for what I ran: budget exit 0; `finding_guard.py check --root . --base HEAD` exit 0 (`ok (899
   findings, 889 cards, 188 open) … 0 changed since the base`); `ruff format --check .` and
   `ruff check .` exit 0; `tests.test_skill_behaviour` OK. mypy and the full suite are owned by the
   separate authoritative sweep and were not re-run here.

#### Test reading

`python3 -m unittest tests.test_skill_behaviour` -> `Ran 255 tests in 64.428s` / `OK (skipped=1)`,
exit 0.

#### Falsifiability sample

A = **2**. The commit changed no `self.assert*` line
(`git show ac6d678 -- tests | grep -c '^+.*self\.assert'` -> `0`), but it changed what the existing
sweep asserts: deleting the two `known_limit` blocks moved two briefs from "skipped" into
`test_expected_owner_wins_every_brief`'s scope. Those two newly-live assertions are the sample
population, so S = ceil(sqrt(2)) = 2.
Route: **isolated-worktree**.

| # | Byte-exact product mutation | Guarding test run | MEASURED red set |
|---|------------------------------|-------------------|------------------------|
| M1 | revert `review-cycle/SKILL.md`'s `description:` to its `bd3c13d` wording ("invoke the required skills…", "builds the package and stops") | `tests.test_skill_behaviour -k expected_owner_wins` | `FAILED (failures=1)` — `RoutingTests.test_expected_owner_wins_every_brief`, whose diff names **both** contract briefs, with `impl-guide` back on top at 3.1188 vs `review-cycle` 2.3688 for the plan-only brief |
| M2 | re-insert a `known_limit` block on the `direct-change-en` brief in the fixture | `tests.test_skill_behaviour -k recorded_routing_measurement` | `FAILED (errors=1)` — `RoutingTests.test_recorded_routing_measurement_equals_the_live_corpus` went red (raised while reading the synthetic block's missing measured keys, i.e. the recorded `known_limits: 5` no longer matches the live corpus) |

Both mutations turned red. Restored after each; `git status --porcelain` empty.

#### Disagreements with the implementation report

None. Report: implemented, 6/6; my re-measurement agrees.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None. Report: implemented, 6/6; my measurement agrees.

---

### IMPL-59 — Make installation part of the delivery's final check and its report ✅

**Status:** `verified` — 6 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Report claims result commit `02bf446`
(restore; first landed `b023d80`, reverted `f9c2bc0`).

#### DoD checklist — 6/6 met

1. **`start-impl/SKILL.md`'s final check names `./install.sh` and the tracked-versus-installed
   counts.** MET. `start-impl/SKILL.md:327-328`, inside `### Final check` (`:321`):
   "When the `*/SKILL.md` set changed, run `./install.sh` and record tracked versus each agent's
   installed count in `Installation`."
2. **The report template's `## Summary` carries the field and its `not applicable` form.** MET.
   `start-impl/SKILL.md:375`:
   ``- **Installation:** {`tracked N; agent N` per agent, or that agent's skip reason | `not applicable`}``
3. **A post-boundary report recording unequal counts errors once naming the agent; equal counts and
   `not applicable` produce none; an omitted field post-boundary errors once.** MET.
   `tests/test_report_content_contract.py:13589 installation_field_errors` +
   `InstallationEvidenceFieldTests:13637` — `test_unequal_counts_error_once_naming_the_agent`,
   `test_an_omitted_field_is_exactly_one_error`, and the equal/`not applicable`/skip-reason/blank
   cases. All green on the clean tree (9 tests in the class).
4. **The tracked committed corpus produces zero new errors.** MET.
   `test_the_committed_corpus_is_scoped_at_the_rule_commit` at boundary
   `INSTALLATION_RULE_COMMIT = "a5f2692"` with pre-rule floors 113/113; green. The delivered report
   itself carries the field: `merged-review-v5-impl-report-20260903-1300.md:24` records
   `` `tracked 30; claude 30; codex 30` ``.
5. **`tools/skill_payload_budget.py` exits 0 and the lossless guard is green.** MET. Budget exit 0;
   `finding_guard.py check --root . --base HEAD` exit 0.
6. **Existing tests pass; new tests cover the change; Ruff and mypy clean.** MET for what I ran:
   `tests.test_falsifiable_card_contract` `Ran 83 tests` / `OK`, `ruff format --check .` and
   `ruff check .` exit 0. mypy and the coverage floors were NOT re-run (authoritative sweep).

#### Test reading

- `python3 -m unittest tests.test_falsifiable_card_contract` -> `Ran 83 tests in 1.493s` / `OK`,
  exit 0.
- `python3 -m unittest tests.test_report_content_contract.ProbeRowPerDodNamedProbeTests tests.test_report_content_contract.InstallationEvidenceFieldTests` on the clean tree -> `Ran 20 tests in 30.160s` / `OK`, exit 0. (The whole `tests.test_report_content_contract` module was deliberately NOT re-run: the separate authoritative quality sweep owns it, and under 13 concurrent agents it had not finished in 13 minutes.)

#### Falsifiability sample

A = 28 new assertions (`git show b023d80 -- tests | grep -c '^+.*self\.assert'`), S = ceil(sqrt(28)) = 6.
Route: **isolated-worktree**.

| # | Byte-exact product mutation | Guarding test run | MEASURED red set |
|---|------------------------------|-------------------|------------------------|
| M1 | delete the `./install.sh` sentence from `### Final check` | `…InstallationObligationTests` | `FAILED (failures=5)` — all five: `test_the_final_check_carries_the_obligation`, `test_the_obligation_keys_on_a_changed_skill_directory_set`, `test_the_obligation_names_the_tracked_versus_installed_counts`, `test_the_field_the_obligation_names_resolves_in_the_template`, `test_the_summary_field_documents_its_not_applicable_form` |
| M2 | `` `*/SKILL.md` set changed`` -> `skill set changed` | same | `FAILED (failures=1)` — `test_the_obligation_keys_on_a_changed_skill_directory_set` |
| M3 | "record tracked versus each agent's installed count" -> "record tracked counts" | same | `FAILED (failures=1)` — `test_the_obligation_names_the_tracked_versus_installed_counts` |
| M4 | delete the `- **Installation:**` line from the report template | same | `FAILED (failures=2)` — `test_the_field_the_obligation_names_resolves_in_the_template`, `test_the_summary_field_documents_its_not_applicable_form` |
| M5 | in `installation_field_errors`, the missing-field branch returns `[]` instead of the named error | `…InstallationEvidenceFieldTests` | `FAILED (failures=2)` — `test_an_omitted_field_is_exactly_one_error`, `test_the_committed_corpus_is_scoped_at_the_rule_commit` |
| M6 | `if reading.isdigit() and reading != tracked:` -> `if False:` | same | `FAILED (failures=1)` — `test_unequal_counts_error_once_naming_the_agent` |

All 6 mutations turned red. Restored after each; `git status --porcelain` empty.

#### Disagreements with the implementation report

- The report's `## Card DoD readings` row records the worker's own figure as **5/6**. **My
  re-measurement is 6/6** at `16aa807`. Same cause as IMPL-56: `## Deviations from plan` item 2
  records the card being reverted at `f9c2bc0` for a payload-budget overflow and restored at
  `02bf446` after `TARGET_BYTES` was raised to 37,000. Stale figure, not a shortfall.
- The report's `## Card readings` row records the card's `Read how` as returning `29`, `29`, `29`,
  while its own `## Summary` `Installation` field records `tracked 30; claude 30; codex 30`. Both
  are per-machine, non-DoD readings taken at different moments in the round; the inconsistency does
  not touch any DoD bullet, but it is the exact per-machine volatility this card exists to make
  recordable.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** Two. (1) Report's `## Card DoD readings` records 5/6; I measure 6/6 at 16aa807 — same revert/restore cause as IMPL-56 (reverted f9c2bc0 on payload budget, restored 02bf446 after TARGET_BYTES 33,000->37,000). (2) The report's `## Card readings` row states the card's Read how returned 29,29,29 while its own `## Summary` Installation field records tracked 30; claude 30; codex 30. Both are per-machine non-DoD readings taken at different moments; no DoD bullet is affected.

---

### IMPL-60 — Stop the managed probe child from reporting a suppressed empty difference as a measurement ✅

**Status:** `verified` — 6 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

Measured at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Report claims result commit `2be6c54`.
Host is macOS (Darwin 24.6.0), so the managed route is in scope rather than platform-refused.

#### DoD checklist — 6/6 met

1. **Non-empty prediction + empty red set + temp root inside the probe root -> `refused` with
   the named reason, not `mismatch`.** MET. `tools/probe_runner.py:2378`
   `contained = temp_root_containment(root) if not turned red else ""`, then `:2380-2394`
   `if predicted: if contained: return Result(..., "refused", (f"{contained}; {probe.target_path}
   was restored byte-for-byte",), ...)`. Asserted by
   `tests.test_probe_runner.TempRootContainmentTests.
   test_a_temp_root_inside_the_probe_root_refuses_the_empty_difference` (green; reddens under M1).
2. **Same probe with the temp root outside keeps today's `mismatch`.** MET —
   `test_the_same_probe_with_the_temp_root_outside_still_mismatches` (the explicit control).
3. **A declared green control inside keeps `green-control`, carries the caveat in its own field, and
   `Reddened` stays exactly `—`.** MET. `tools/probe_runner.py:2410-2412` sets `caveat = contained`
   only on the empty-prediction branch; `Result.caveat` is documented at `:537-541` as riding
   outside `reddened` precisely because the report contract prints `—`.
   `test_a_green_control_inside_keeps_its_verdict_and_carries_the_caveat` and
   `test_the_refusal_and_the_caveat_reach_the_json_and_the_table` (which asserts
   `_result_payload(refused)["caveat"] == ""`).
4. **A probe that reddens anything is unaffected in verdict, reason and red set.** MET —
   the `if not reddened` guard at `:2378`, asserted by
   `test_a_probe_that_reddens_is_unaffected_by_a_contained_temp_root` (green; reddens under M2).
5. **The refusal reason is in the module's refusal-vocabulary test set and is emitted by the JSON.**
   MET, and measured live: `RefusalVocabularyTests.test_every_refusal_code_is_both_documented_and_emitted`
   derives the vocabulary from the module docstring (`tools/probe_runner.py:91`) and from the
   emitted reason literals and asserts set equality — renaming the code in only one of the two
   places (sample M5) turns that test red. The integration arm
   `tests/test_managed_probe_entrypoint_contract.py::ManagedSpecPackingTests::
   test_an_unobservable_empty_difference_is_refused_inside_the_child` runs the real managed entry
   point and reads the reason out of the child's JSON.
   The cross-reference the card asks for exists in both directions:
   `references/scratch_workspace.py:3729-3731` names `tools/probe_runner.py` and
   `temp-root-contained:`; `tools/probe_runner.py:91-95` names `references/scratch_workspace.py`.
6. **Coverage floors pass; existing tests pass; Ruff and mypy clean.** PARTIAL re-measurement here:
   `tests.test_probe_runner` `Ran 135 tests in 48.668s` / `OK`;
   `tests.test_managed_probe_entrypoint_contract` `Ran 49 tests in 384.972s` / `OK`;
   `ruff format --check .` and `ruff check .` exit 0. The `tools/*` and
   `references/scratch_workspace.py` coverage floors and mypy were NOT re-run — the separate
   authoritative sweep owns them.

#### Test reading

- `python3 -m unittest tests.test_probe_runner` -> `Ran 135 tests in 48.668s` / `OK`, exit 0.
- `python3 -m unittest tests.test_managed_probe_entrypoint_contract` ->
  `Ran 49 tests in 384.972s` / `OK`, exit 0.

#### Falsifiability sample

A = 38 new assertions (`git show 2be6c54 -- tests | grep -c '^+.*self\.assert'`), S = ceil(sqrt(38)) = 7.
Route: **isolated-worktree** — the managed `run-probes` route was not attempted; the delivered
report itself records that this card's own managed owner `verifier:iv04-remeasure` hit the runner's
900 s per-command bound with six concurrent children, and the host had 13 agents live during this
verification.

| # | Byte-exact product mutation | Guarding test run | MEASURED red set |
|---|------------------------------|-------------------|------------------------|
| M1 | `if predicted:` / `if contained:` -> `if False:` (drop the refusal branch) | `tests.test_probe_runner.TempRootContainmentTests` + `RefusalVocabularyTests` | `FAILED (failures=1)` — `test_a_temp_root_inside_the_probe_root_refuses_the_empty_difference` |
| M2 | `contained = temp_root_containment(root) if not turned red else ""` -> `contained = temp_root_containment(root)` | same | `FAILED (failures=1)` — `test_a_probe_that_reddens_is_unaffected_by_a_contained_temp_root` |
| M3 | `temp_root = candidate.resolve()` -> `candidate.absolute()` | same | `FAILED (failures=5)` — `test_a_symlinked_temp_root_into_the_tree_counts_as_inside`, `test_a_temp_root_inside_the_probe_root_refuses_the_empty_difference`, `test_a_green_control_inside_keeps_its_verdict_and_carries_the_caveat`, `test_an_unset_tmpdir_falls_back_to_the_interpreter_default`, `test_the_probe_root_itself_counts_as_inside` |
| M4 | delete `caveat = contained` from the green-control branch | same | `FAILED (failures=1)` — `test_a_green_control_inside_keeps_its_verdict_and_carries_the_caveat` |
| M5 | reason literal `temp-root-contained:` -> `temp-root-inside:` (docstring left alone) | same | `FAILED (failures=6)` — the five above plus `RefusalVocabularyTests.test_every_refusal_code_is_both_documented_and_emitted` |
| M6 | `except OSError: return ""` -> `return "temp-root-contained: unresolvable"` | same | `FAILED (failures=1)` — `test_a_temp_root_that_cannot_be_resolved_claims_nothing` |
| M7 | `raw = os.environ.get("TMPDIR") or os.environ.get("TMP") or os.environ.get("TEMP")` -> `raw = os.environ.get("TMPDIR")` | same class pair, then the **whole** `tests.test_probe_runner` module | **NOTHING WENT RED.** Class pair: `Ran 11 tests` / `OK`. Whole module: `Ran 135 tests in 95.591s` / `OK` |

6 of 7 turned red. M7 is a finding about the tests, not about the card — recorded in
`candidate_iv` below. Restored after each mutation; `git status --porcelain` empty.

##### M7 — the uncovered branch

`temp_root_containment`'s documented fallback chain is "`TMPDIR`, then `TMP`/`TEMP`, then
`tempfile.gettempdir()`" — the module docstring (`tools/probe_runner.py:89-91`), the function
docstring (`:1370-1373`) and the card's own edge case all state it. Every test that exercises it
sets **all three** variables together (`TempRootContainmentTests.temp_root()` builds one
`mock.patch.dict` with `TMPDIR`, `TMP` and `TEMP` at the same value), and the only unset-variable
test pops all three and patches `gettempdir`. So the middle rung — `TMPDIR` unset while `TMP` or
`TEMP` is set, which is exactly the Windows-shaped environment the chain exists for — is asserted
by nothing: deleting `or os.environ.get("TMP") or os.environ.get("TEMP")` leaves all 135 tests of
the module green. The delivered behaviour is correct; the assertion that would notice it changing
does not exist.

#### Disagreements with the implementation report

- The report records `IMPL-60` at 6/6 with the reading "not a measurement of the emission value" —
  its managed re-run refused on a 900 s `command-timeout` before reaching the mutated arm. I agree
  the emission-value reading is unmeasured; I did not re-attempt the managed route for the same
  host-contention reason, and I record that as a limit of both measurements rather than a defect of
  the card. Every DoD bullet is independently measurable without it, and I measured them.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** The report records IMPL-60 6/6 with its reading explicitly 'not a measurement of the emission value' — its managed re-run refused on a 900 s command-timeout before reaching the mutated arm. I agree the emission-value reading is unmeasured and did not re-attempt the managed route for the same host-contention reason; every DoD bullet is independently measurable without it and I measured all six.

---

### IMPL-61 — Measure the planted-lookalike half of installed-toolkit gate resolution ⚠️

**Status:** `partial` — 5 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-61`
- Measured at: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- Outcome: **partial** (5 of 6 DoD bullets met)

#### DoD checklist (re-measured)

1. **MET** — A foreign target carrying executable lookalikes at both toolkit paths passes its staged
   role gate, and neither sentinel exists after the run.
   `tests/test_foreign_repo_gate.py:1132 test_a_planted_executable_lookalike_is_never_run_by_the_gate`
   and `:1143 test_a_planted_non_executable_lookalike_is_never_read_either`. Both plant
   `tools/lifecycle_gate_dispatch.py` and `references/finding_guard.py` into a real temp git repo
   (`PLANT` writes a sentinel on import/exec), commit them, stage `docs/audits/review.md`, run
   `dispatch.dispatch_plan(...)`, and assert `returncode == 0` plus `assert_no_sentinels()`.
   Measured green (see test reading).
2. **MET** — Replacing the absolute installed guard path with a target-relative one reddens the
   foreign integration test by name.
   In-test falsification: `tests/test_foreign_repo_gate.py:1163
   test_the_fixture_reddens_when_the_guard_path_is_target_relative` patches
   `commands_for_gate_ids` with `GateCommand((sys.executable, "references/finding_guard.py"),
   "target")` and asserts the `guard` sentinel *does* appear.
   Independently measured (falsifiability M4 below): setting `tools/lifecycle_gate_dispatch.py:96`
   to `_GUARD = "references/finding_guard.py"` reddens
   `test_the_plants_change_neither_the_resolved_argv_nor_its_hash` by name. Note: the two sentinel
   tests do *not* redden on that mutation, because the resolved command's `cwd` is `"toolkit"`, so
   the relative path still resolves inside the toolkit. Recorded in `candidate_iv` as an
   observation, not a DoD failure.
3. **MET** — `tests/test_foreign_repo_gate.py:1153
   test_the_plants_change_neither_the_resolved_argv_nor_its_hash`: `planted[0].argv == bare[0].argv`,
   `dispatch._argv_sha256(planted[0]) == dispatch._argv_sha256(bare[0])`, and `argv[1]` equals
   `ROOT/references/finding_guard.py`. Green.
4. **NOT MET** — "Every recipe in tracked skills and references that names a toolkit-internal
   executable for a foreign target resolves it from the installed toolkit, asserted by a derived
   sweep."
   The sweep exists and is genuinely derived (`tests/test_lifecycle_gate_dispatch.py:975
   unresolved_recipes`, `:994 InstalledToolkitRecipeSweepTests`, non-vacuity asserted at `:1001`),
   but `tests/test_lifecycle_gate_dispatch.py:914 UNRESOLVED_TOOLKIT_RECIPES` freezes **ten** still
   unresolved recipes as the expected residue rather than zero, and at least two of them are
   unambiguously foreign-target recipes:
   - `progress-status/SKILL.md:45` — ``Run `python3 references/finding_guard.py check --root {root}
     --base HEAD` `` (the executable is target-relative while `--root` is parameterised by the
     target);
   - `operator-brief/SKILL.md:130` — ``python3 references/finding_guard.py check --root . --base
     HEAD``.
   That is the same defect shape the card's own `Read how` counts
   (`python3\s+tools/lifecycle_gate_dispatch\.py\s+--root\s+\.`). The three protected-actor recipes
   the card names *are* fixed (`impl-verify/SKILL.md:46`, `outcome-review/SKILL.md:98`,
   `redo-code-review/SKILL.md:37` all carry `<resolved-toolkit>/`), so the card's step 4 landed for
   its named files; the DoD's universal quantifier did not.
5. **MET** — Source reading re-run at the delivered tree:
   `{'target_relative_recipes': 0, 'resolved_toolkit_recipes': 3, 'planned_argv':
   ['/usr/local/opt/python@3.14/bin/python3.14', '<worktree>/references/finding_guard.py', 'check',
   '--root', '<worktree>', '--base', 'HEAD'], 'planned_cwd': 'toolkit'}`.
   Value at emission: target-relative `3`, resolved-toolkit `0`, planned guard target-relative.
6. **MET (partly measured, partly delegated)** — `python3 tools/skill_payload_budget.py` → exit `0`,
   measured here. Suite / lossless guard / Ruff / mypy / shellcheck are owned by the round's
   authoritative gate sweep and were not re-run here, per the cost discipline in the task brief.

#### Test reading

```
python3 -m unittest tests.test_foreign_repo_gate.PlantedToolkitLookalikeTests \
                    tests.test_lifecycle_gate_dispatch.InstalledToolkitRecipeSweepTests
exit=0
Ran 11 tests in 11.260s
OK
```

#### Falsifiability sample

- A = 25 new assertions (`git show 49e991e -- tests/ | grep -c '^+.*self\.assert'`)
- S = ceil(sqrt(25)) = 5
- Route: **isolated-worktree** — the managed probe route (`references/scratch_workspace.py
  run-probes`) requires a source-relative spec file this read-only measuring agent may not create;
  mutations were applied in place inside this agent's own detached worktree and restored with
  `git checkout --`, each restoration proven by `git status --porcelain` printing nothing.

| # | Product mutation (shipped artifact) | Guarding test | Measured red set |
|---|---|---|---|
| M1 | `impl-verify/SKILL.md`: `<resolved-toolkit>/tools/protected_runtime_record.py` → `tools/protected_runtime_record.py` | sweep | `FAILED (failures=2)`: `test_the_three_protected_actor_recipes_are_resolved (carrier='impl-verify/SKILL.md')`, `test_tracked_recipes_resolve_toolkit_executables_from_the_toolkit` |
| M2 | same change in `outcome-review/SKILL.md` | sweep | `FAILED (failures=1)`: only `test_the_three_protected_actor_recipes_are_resolved (carrier='outcome-review/SKILL.md')` — **the derived sweep did not see it** |
| M3 | same change in `redo-code-review/SKILL.md` | sweep | `FAILED (failures=2)`: both tests, as M1 |
| M4 | `tools/lifecycle_gate_dispatch.py:96` `_GUARD = str(ROOT / "references" / "finding_guard.py")` → `_GUARD = "references/finding_guard.py"` | foreign integration | `FAILED (failures=1)`: `test_the_plants_change_neither_the_resolved_argv_nor_its_hash`; the two sentinel tests stayed green |
| M5 | appended ``Run `python3 tools/probe_runner.py` in the target.`` to `progress-status/SKILL.md` | sweep | `FAILED (failures=1)`: `test_tracked_recipes_resolve_toolkit_executables_from_the_toolkit` |

No mutation turned red zero tests. Restoration proven: `git status --porcelain` empty after each.

#### Candidate IV

**M2's silence.** `outcome-review/SKILL.md:98` spells its recipe as a soft-wrapped sentence — the
verb (`invoke the preflight of`) is on line 97 and the backticked module opens line 98.
`unresolved_recipes` searches only `text[line_start:match.start()]` for an execution verb
(`tests/test_lifecycle_gate_dispatch.py:986-989`), so a recipe wrapped across a line break is
invisible to the derived sweep. Only the hand-written three-carrier literal test catches it — i.e.
exactly the "literal list rather than a derived sweep" the card set out to replace.

#### Disagreement with the implementation report

- `## Card results` row: `implemented`; `## Card DoD readings`: `6/6`, agree `yes`.
- Measured here: 5/6. DoD bullet 4 is not met — the derived sweep freezes a ten-entry residue of
  still-unresolved recipes (`UNRESOLVED_TOOLKIT_RECIPES`) instead of zero, and the report discloses
  that residue nowhere.

**Architecture:** ⚠️ See the unmet Definition-of-Done detail above; where a file outside the card's declared scope moved, or a declared file did not move, it is named there.

**Notes:** Report `## Card results` says `implemented` and `## Card DoD readings` says 6/6, agree `yes`. Measured: 5/6 — DoD bullet 4 is not met (ten-entry frozen residue of unresolved recipes; the report discloses that residue nowhere).

---

### IMPL-62 — Derive the protected-admission field sets from the producer, not from three copies ✅

**Status:** `verified` — 5 of 5 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-62`
- Measured at: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- Outcome: **verified** (5 of 5 DoD bullets met; one literal clause of bullet 3 deviates, recorded
  below)

#### DoD checklist (re-measured)

1. **MET** — neither consumer module declares its own members; each derives from
   `tools.protected_runtime_record`:
   - `tests/test_runtime_execution_contract.py:84` `DIRECT_PROTECTED_RECORD_FIELDS = protected_runtime_record.RECORD_FIELDS`
   - `:85` `DIRECT_LAUNCH_RECEIPT_FIELDS = protected_runtime_record.RECEIPT_FIELDS`
   - `:96` `DIRECT_WRITER_ROW_FIELDS = protected_runtime_record.WRITER_FIELDS`
   - `tests/test_report_content_contract.py:7451-7453` `DIRECT_PROTECTED_ADMISSION_REPORT_FIELDS` /
     `…_RECEIPT_FIELDS` / `…_ROW_FIELDS`, all three assigned from the same producer constants.
   The only literal member lists left are the producer's own,
   `tools/protected_runtime_record.py:27`, `:37`, `:49`.
2. **MET** — renaming a key in `RECEIPT_FIELDS` reddens both consumer modules **and** the document
   assertion. Measured (falsifiability M1): `issued_at` → `issued_when` in the producer gives
   - `tests.test_runtime_execution_contract` → `Ran 185 tests`, `FAILED (failures=2)`, one of them
     `test_documented_direct_record_and_verifier_template_are_complete` — the document assertion;
   - `tests.test_report_content_contract.DirectProtectedAdmissionInVerificationReportsTests` →
     `Ran 18 tests`, `FAILED (failures=21)` across seven distinct test names.
3. **MET in substance; the "exactly one test" clause deviates** — adding a key to `RECEIPT_FIELDS`
   without updating `references/runtime-execution.md` names the missing key. Measured
   (falsifiability M2): adding `"issued_by"` gives `FAILED (failures=3)` in
   `tests.test_runtime_execution_contract`, and the message is
   `documented direct_launch_receipt keys do not match the producer: missing ['issued_by'],
   unexpected []`. Three tests turned red rather than one; the other two
   (`test_complete_direct_record_passes`, `test_documented_direct_record_and_verifier_template_are_complete`)
   are unavoidable collateral of the producer's record shape changing, not a defect of the binding.
   The card's in-test simulation `test_documented_schema_names_the_key_the_producer_added`
   (`tests/test_runtime_execution_contract.py:3147`) is the assertion that isolates the naming
   behaviour, and it is one of the three that turned red.
4. **MET** — the tracked report corpus still validates and the lossless guard is green:
   ```
   python3 -m unittest tests.test_report_content_contract.DirectProtectedAdmissionInVerificationReportsTests
   Ran 18 tests in 272.416s
   OK
   python3 references/finding_guard.py check --root . --base HEAD   # exit 0
   finding guard: ok (899 findings, 889 cards, 188 open); 834 artifacts in scope, 834 Git-visible, 0 changed since the base
   ```
5. **MET (measured in part, delegated in part)** — `tests.test_runtime_execution_contract` is green
   (below). Ruff, mypy and the four coverage floors are owned by the round's authoritative gate
   sweep and were not re-run here per the task's cost discipline.

Edge case spot-checked: importing `tools.protected_runtime_record` into both test modules introduces
no import cycle — both modules collect and run clean.

#### Test reading

```
python3 -m unittest tests.test_runtime_execution_contract
exit=0
Ran 185 tests in 33.877s
OK
```

#### Falsifiability sample

- A = 3 new assertions (`git show c91936b -- tests/ | grep -c '^+.*self\.assert'`; the commit is
  mostly a substitution of derived constants for literals, so the added-assertion count is small)
- S = ceil(sqrt(3)) = 2
- Route: **isolated-worktree** — the managed probe route needs a source-relative spec file this
  read-only measuring agent may not create; each mutation was applied to the shipped producer in
  this agent's own worktree and restored with `git checkout --`, proven by an empty
  `git status --porcelain`.

| # | Product mutation (`tools/protected_runtime_record.py`) | Measured red set |
|---|---|---|
| M1 | `RECEIPT_FIELDS`: `"issued_at"` → `"issued_when"` | runtime module `FAILED (failures=2)` — `test_complete_direct_record_passes`, `test_documented_direct_record_and_verifier_template_are_complete`; report-content admission class `FAILED (failures=21)` across `test_a_prose_mention_of_the_marker_stays_on_the_direct_branch`, `test_content_subject_and_real_commit_gate_cover_staged_noncanonical_paths`, `test_envelope_and_verification_moment_bind_every_direct_identity`, `test_every_post_rule_verification_report_has_one_valid_direct_record`, `test_index_visible_post_rule_report_is_a_subject_before_its_commit`, `test_the_recorded_admission_exception_still_names_a_live_defect`, `test_valid_canonical_record_binds_the_parseable_existing_envelope` |
| M2 | `RECEIPT_FIELDS`: add `"issued_by"` | runtime module `FAILED (failures=3)`, including `test_documented_schema_names_the_key_the_producer_added`, message `documented direct_launch_receipt keys do not match the producer: missing ['issued_by'], unexpected []` |

No mutation turned red zero tests. Restoration proven after each: `git status --porcelain` empty.

#### Candidate IV

None from this card's sample.

#### Disagreement with the implementation report

None on outcome. `## Card results`: `implemented`; `## Card DoD readings`: 5/5 against 5 checkboxes.
The only nuance my measurement adds is bullet 3's literal "exactly one test" clause, which the
delivered behaviour does not satisfy (three tests redden); the report does not mention it either
way.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None on outcome (report: implemented, 5/5). One nuance the report does not mention: DoD bullet 3's literal 'reddens exactly one test' is false at the delivered tree — a real producer-side key addition reddens three tests in tests.test_runtime_execution_contract, not one. The naming behaviour it cares about is intact.

---

### IMPL-63 — Bind the compact-projection contract to the producer's own field tuple ✅

**Status:** `verified` — 4 of 4 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-63`
- Measured at: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- Outcome: **verified** (4 of 4 DoD bullets met)

#### DoD checklist (re-measured)

1. **MET** — the module derives its projection field tuple from the producer and declares no literal
   copy. `tests/test_report_content_contract.py:11887` is exactly
   `PROJECTION_FIELDS = durable_projection.PROJECTION_FIELDS`, with the IMPL-63 rationale comment
   above it at `:11880-11885`. The only literal tuple is the producer's own,
   `tools/durable_projection.py:32-41`. `test_the_documented_fence_is_the_producer_field_tuple_in_order`
   additionally asserts `assertIs(PROJECTION_FIELDS, durable_projection.PROJECTION_FIELDS)`, so a
   re-declared copy would fail on identity, not just equality.
2. **MET** — renaming `cost_vector` in the producer reddens the documented-section test and the
   failure names the field. Measured (falsifiability M1): renaming it to `runtime_cost` in
   `tools/durable_projection.py` reddens `test_the_documented_fence_is_the_producer_field_tuple_in_order`
   and `test_durable_and_compact_projection_contract_is_exact`, and the assertion output carries
   `'cost_vector'` / `'runtime_cost'` explicitly (`-  'cost_vector',` / `+  'runtime_cost',`).
3. **MET** — reordering the documented fence without reordering the producer reddens the same test.
   Measured (falsifiability M2): swapping `artifact_path` and `artifact_commit` in
   `references/review-lifecycle.md`'s fence reddens both tests. The comparison is ordered because
   `documented_projection_fields` returns a tuple and `projection_contract_defects` compares it to
   `PROJECTION_FIELDS` with `!=` (`tests/test_report_content_contract.py:11928`).
4. **MET (measured in part, delegated in part)** — `tests.test_report_content_contract.CycleCostAndProjectionTests`
   is green (below), and the lossless guard was measured: `python3 references/finding_guard.py check
   --root . --base HEAD` → exit `0`. Ruff/mypy and the whole suite are owned by the round's
   authoritative gate sweep.

Edge cases spot-checked: a ninth producer field with no document line reddens
(falsifiability M3, naming `ninth_field`); the presentation-only boundary is asserted directly by
`test_the_projection_stays_presentation_only_for_the_lifecycle_guard`
(`assertNotIn("durable_projection", references/finding_guard.py)`), and I confirmed by grep that
`references/finding_guard.py` contains no `durable_projection` reference.

#### Test reading

```
python3 -m unittest tests.test_report_content_contract.CycleCostAndProjectionTests
exit=0
Ran 7 tests in 0.168s
OK
```
(The full `tests.test_report_content_contract` module is >7 min on this contended host and is owned
by the round's authoritative gate sweep; the card's own class was run instead.)

#### Falsifiability sample

- A = 10 new assertions attributable to this card. Its commit `139f3dc` is shared with `IMPL-47`
  (35 added assertions in total); the IMPL-63 half is the three projection tests —
  `test_the_documented_fence_is_the_producer_field_tuple_in_order` (2),
  `test_renaming_or_reordering_a_producer_field_reddens_and_names_it` (7),
  `test_the_projection_stays_presentation_only_for_the_lifecycle_guard` (1).
- S = ceil(sqrt(10)) = 4
- Route: **isolated-worktree** — the managed probe route needs a source-relative spec file this
  read-only measuring agent may not create; each mutation was applied to the shipped artifact in
  this agent's own worktree and restored with `git checkout --`, proven by an empty
  `git status --porcelain`.

| # | Product mutation | Measured red set |
|---|---|---|
| M1 | `tools/durable_projection.py:38` `"cost_vector"` → `"runtime_cost"` | `FAILED (failures=2)`: `test_durable_and_compact_projection_contract_is_exact`, `test_the_documented_fence_is_the_producer_field_tuple_in_order`; output names both `cost_vector` and `runtime_cost` |
| M2 | `references/review-lifecycle.md` fence: swap `artifact_path` / `artifact_commit` | `FAILED (failures=2)`: the same two tests |
| M3 | `tools/durable_projection.py`: append a ninth field `"ninth_field"` | `FAILED (failures=2)`: the same two tests; output names `ninth_field` |
| M4 | `references/review-lifecycle.md` fence: delete the `cost_vector` line | `FAILED (failures=3)`: the same two plus `test_renaming_or_reordering_a_producer_field_reddens_and_names_it` |

No mutation turned red zero tests. Restoration proven after each: `git status --porcelain` empty.

#### Candidate IV

None from this card's sample.

#### Disagreement with the implementation report

None on outcome. `## Card results`: `implemented`; `## Card DoD readings`: 4/4 against 4 checkboxes;
my measurement agrees. Note that the report's `## Card readings` row for `IMPL-63` records
`IMPL-47`'s reading (the two cards were merged into one commit) rather than this card's own
`Read how`; I re-ran this card's own reading instead:
`{'cost_vector_present': True, 'receipt_derived': True}` — matching the guide's `#### Context` claim
that the receipt-derivation half had already landed before the card.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None on outcome (report: implemented, 4/4). Presentational only: the report's `## Card readings` row for IMPL-63 records IMPL-47's reading rather than this card's own Read how, because the two cards share commit 139f3dc; I re-ran IMPL-63's own reading separately.

---

### IMPL-64 — Run the canonical pre-admission abstention through both guards in one test ✅

**Status:** `verified` — 5 of 5 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-64`
- Measured at: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- Outcome: **verified** (5 of 5 DoD bullets met)

#### DoD checklist (re-measured)

1. **MET** — one test feeds the canonical pre-admission report through the admission validator and
   the lossless guard in the same run and asserts zero errors from both.
   `tests/test_finding_guard.py:6478
   test_the_canonical_pre_admission_report_clears_both_guards_in_one_run`. It imports
   `pre_admission_blocked_report_errors` and `verification_admission_report_errors` from
   `tests.test_report_content_contract`, reads the real fixture
   `tests/fixtures/pre-admission/canonical-block.md` (a whole report body — marker
   `pre-admission-blocked-v1`, `Missing admission coordinate`, `Receipt-producing launch call`,
   empty `## Probe results`, canonical `## Falsifiability samples` rows, Handoff `State: blocked`),
   commits a `verified` round into a temp git root, writes the abstention, and asserts all four of
   `pre_admission_blocked_report_errors(text) == []`, `verification_admission_report_errors(text)
   == []`, `analysis.errors == []`, `GUARD.guard_changes(root, "HEAD", analysis) == []`.
2. **MET** — the same test asserts `GUARD.open_findings(analysis) == []` after the abstaining report
   lands, having asserted the same emptiness on the committed `verified` round beforehand.
3. **MET** — the same fixture with the card outcome replaced by `blocked` is asserted to produce the
   two IV-required downgrade errors (one per card, exact string
   `docs/impl-guides/reverify.md: downgrades verified docs/impl-guides/guide.md#IMPL-0n; reopening a
   verified card requires an IV finding row naming it`) **and** a report-content error
   (`pre-admission blocked Card verification outcomes are not all \`not checked\``).
4. **MET** — deleting the `not checked` exclusion in `references/finding_guard.py` reddens the
   integrated test, not only the pre-existing unit test. Measured (falsifiability M1): adding
   `"not checked"` to the downgrade set at `references/finding_guard.py:3344` turns **both** tests
   red, the integrated one included.
5. **MET (delegated) / measured in part** — the `finding_guard.py` coverage floor is owned by the
   round's authoritative gate sweep and was not re-run here per the task's cost discipline. The
   lossless guard was measured here: `python3 references/finding_guard.py check --root . --base
   HEAD` → exit `0`, `finding guard: ok (899 findings, 889 cards, 188 open); 834 artifacts in
   scope, 834 Git-visible, 0 changed since the base`. Suite/Ruff/mypy delegated.

Edge cases spot-checked in the fixture: it carries no `IV-nn` row; its Handoff `State` is `blocked`;
the fixture is tracked (`tests/fixtures/pre-admission/canonical-block.md` is committed at
`28a2dd9`), so `tracked_markdown_records()` can see it.

#### Test reading

```
python3 -m unittest \
  tests.test_finding_guard.FindingGuardTests.test_the_canonical_pre_admission_report_clears_both_guards_in_one_run \
  tests.test_finding_guard.FindingGuardTests.test_treats_not_checked_as_an_abstention_not_a_downgrade
exit=0
Ran 2 tests in 3.114s
OK
```

#### Falsifiability sample

- A = 17 new assertions (`git show 28a2dd9 -- tests/ | grep -c '^+.*self\.assert'`)
- S = ceil(sqrt(17)) = 5
- Route: **isolated-worktree** — the managed probe route needs a source-relative spec file this
  read-only measuring agent may not create; each mutation was applied to the shipped module in this
  agent's own worktree and restored with `git checkout --`, proven by an empty
  `git status --porcelain`.

| # | Product mutation (`references/finding_guard.py`) | Measured red set |
|---|---|---|
| M1 | `:3344` downgrade set `{"failed","partial","blocked"}` → `{…,"not checked"}` (the card's own DoD-4 mutation) | `FAILED (failures=2)`: `test_the_canonical_pre_admission_report_clears_both_guards_in_one_run` **and** `test_treats_not_checked_as_an_abstention_not_a_downgrade` |
| M2 | `:1836` `## Card verification` outcome vocabulary — drop `"not checked"` | `FAILED (failures=2)`: both tests |
| M3 | `:2826` second `## Card verification` outcome vocabulary — drop `"not checked"` | **green control — nothing turned red** (`Ran 2 tests … OK`) |
| M4 | `:3857` `if outcomes & {"failed","partial","blocked","not checked"}` — drop `"not checked"` | **green control — nothing turned red** (`Ran 2 tests … OK`) |
| M5 | `:3344` downgrade set — drop `"blocked"` | `FAILED (failures=1)`: `test_the_canonical_pre_admission_report_clears_both_guards_in_one_run` (the DoD-3 negative half) |

Restoration proven after each: `git status --porcelain` empty.

#### Candidate IV

Two of five sampled mutations are green controls against the card's own named tests.

- **M3 is the more serious of the two.** `references/finding_guard.py:2826` is a *second*
  `## Card verification` outcome vocabulary (the one reached by the parse path the temp-root
  fixtures actually use is `:1836`). With `"not checked"` removed from `:2826` the guard silently
  **drops** the abstaining rows instead of admitting them — and every assertion the integrated test
  makes still passes, because "admitted as an abstention" and "parsed away entirely" are
  indistinguishable at zero errors and an unchanged open set. The card's DoD 4 asks that deleting
  *the* exclusion redden the integrated test; there are two exclusion sites and only one of them is
  covered.
- **M4** (`:3857`, the `verification open` branch of `open_findings`) is unreachable for this
  fixture because the earlier committed round already closed both cards `verified`, so the branch is
  never evaluated. Less alarming, but it means DoD bullet 2's `open_findings == []` assertion cannot
  distinguish "abstention leaves the closure standing" from "abstention is invisible to
  `open_findings` altogether".

#### Disagreement with the implementation report

None on outcome. `## Card results`: `implemented`; `## Card DoD readings`: 5/5 against 5 checkboxes.
My independent measurement agrees on all five bullets. The report records no `## Card walk` row for
this card, so the two green controls above are new information it does not carry.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None on outcome (report: implemented, 5/5; my measurement agrees on all five bullets). The report records no `## Card walk` row for this card, so the two green controls above are information it does not carry.

---

### IMPL-65 — Diagnose MCP readiness, corpus and query independently, bounded and fail-open ✅

**Status:** `verified` — 7 of 7 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-65`
- Measured at: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- Outcome: **verified** (7 of 7 DoD bullets met)

#### DoD checklist (re-measured)

1. **MET** — doctor prints one verdict line per layer, each independently reachable.
   `brain-memory/setup/doctor.sh:612 check_mcp_readiness`, `:618 check_mcp_corpus`,
   `:645 check_mcp_query`, called unconditionally in sequence at `:667-669` inside
   `check_semantic_layers`, after the pre-existing registration and transport verdicts.
   Asserted by `tests/test_brain_memory_contract.py:1389
   test_a_healthy_server_prints_one_verdict_line_per_layer`, which requires exactly one line for
   each of `rejestracja`, `transport`, `gotowość`, `korpus`, `zapytanie`, and `OK` for the three new
   ones. Green.
2. **MET** — a hanging readiness stub returns within doctor's own bound and prints a bounded `warn`.
   `probe_layer` maps `rc == 124` from `mcp_probe_run` to
   `warn "$label: brak odpowiedzi w ciągu ${BRAIN_MEMORY_PROBE_TIMEOUT_SEC}s (limit diagnostyki,
   nie limit klienta)"` (`doctor.sh:588-590`).
   `tests/…:1402 test_a_hanging_server_is_bounded_and_warns_instead_of_hanging` asserts
   `returncode == 0`, `elapsed < 60.0` (against the client's own 150 s call timeout) and a `WARN`
   line carrying `brak odpowiedzi w ciągu` for each of the three layers. Green.
3. **MET** — a responsive server declaring another agent/corpora warns on corpus while readiness and
   query still pass. `check_mcp_corpus` does a containment check of the declared agent and each
   declared corpus over the server's own answer and warns naming what is missing
   (`doctor.sh:628-641`). `tests/…:1414
   test_a_corpus_mismatch_warns_while_readiness_and_query_still_pass` asserts `OK` on `gotowość` and
   `zapytanie`, `WARN` on `korpus` naming `agent main` and `korpus impl-guides`, exit 0. Green.
4. **MET** — with every semantic layer failing and local configuration consistent, doctor exits 0.
   Every layer calls `warn`, never `fail`; `check_mcp_corpus` additionally `|| return 0` so one
   layer's failure does not end the run. `tests/…
   test_every_semantic_layer_failing_still_exits_zero` asserts exit 0 and the
   `lokalna konfiguracja jest spójna` line under `HANGING_STUB`. Green.
5. **MET** — `doctor.sh` invokes neither `timeout` nor `gtimeout`. Measured directly:
   `grep -nE '\b(timeout|gtimeout)\b' brain-memory/setup/doctor.sh` → no hit. Asserted by
   `tests/…:1448 test_the_bound_is_not_gnu_timeout`, which strips comments and searches both
   `doctor.sh` and `lib.sh` with `(?<![\w.-])g?timeout\b`.
6. **MET** — `brain-memory/setup/profile.py`'s timeout constants are unchanged:
   `DEFAULT_TIMEOUT = 150` (`:33`) and `"OPENCLAW_MCP_TIMEOUT_SEC": "150"` (`:40`), and
   `git log --oneline 4836089..HEAD -- brain-memory/setup/profile.py` is **empty** — the file was
   not touched at all this round.
7. **MET** — `shellcheck --severity=error brain-memory/setup/doctor.sh brain-memory/setup/lib.sh`
   → exit `0`, measured here. The brain-memory tests pass (below). Ruff/mypy are owned by the
   round's authoritative gate sweep.

Edge cases spot-checked: `local_stdio` never invokes `ssh` (the recording stub's sentinel is
asserted absent in the healthy-server test); an unconfigured MCP prints one explicit skip `warn` per
layer (`doctor.sh:652-661`, `tests/…:1440`); malformed instant output is a parse `warn`, not a
readiness pass (`doctor.sh:597-600`, `tests/…:1427`); and a readiness failure does not suppress the
two layers behind it (`check_mcp_corpus`'s `|| return 0`).

#### Test reading

```
python3 -m unittest tests.test_brain_memory_contract
Ran 54 tests in 158.117s
OK
```
Scoped re-run of the card's own class, used as the mutation baseline:
```
python3 -m unittest tests.test_brain_memory_contract.BrainMemorySemanticLayerTests
exit=0
Ran 8 tests in 74.323s
OK
```

#### Falsifiability sample

- A = 27 new assertions (`git show 32a8f86 -- tests/ | grep -c '^+.*self\.assert'`)
- S = ceil(sqrt(27)) = 6
- Route: **isolated-worktree** — the managed probe route needs a source-relative spec file this
  read-only measuring agent may not create; each mutation was applied to the shipped script in this
  agent's own worktree and restored with `git checkout --`, proven by an empty
  `git status --porcelain`.

| # | Product mutation (`brain-memory/setup/doctor.sh`) | Guarding test | Measured red set |
|---|---|---|---|
| 1 | bound branch `warn "$label: brak odpowiedzi w ciągu …"` → `fail "$label: brak odpowiedzi"` | hanging-bound + exit-zero | `FAILED (failures=2)`: `test_a_hanging_server_is_bounded_and_warns_instead_of_hanging`, `test_every_semantic_layer_failing_still_exits_zero` |
| 2 | `missing="agent $agent"` → `missing=""` (agent-mismatch branch neutralised) | corpus mismatch | `FAILED (failures=1)`: `test_a_corpus_mismatch_warns_while_readiness_and_query_still_pass` |
| 3 | `if [ "$status" -eq 2 ]` → `-eq 99` (parse-error branch unreachable) | malformed output | `FAILED (failures=3)`: `test_malformed_output_is_a_parse_warning_not_a_readiness_pass` subtests `gotowość`, `korpus`, `zapytanie` |
| 4 | first skip `warn "MCP gotowość: pominięta ($reason)"` → `:` | unconfigured skip | `FAILED (failures=1)`: `test_an_unconfigured_mcp_skips_each_layer_explicitly (layer='gotowość')` |
| 5 | `check_mcp_query "$dir"` → `:` (query layer dropped) | five-verdict | `FAILED (failures=2)`: `test_a_healthy_server_prints_one_verdict_line_per_layer (layer='zapytanie')` twice |
| 6 | appended `timeout 5 true` to the script | GNU-timeout ban | `FAILED (failures=1)`: `test_the_bound_is_not_gnu_timeout (script='doctor.sh')` |

No mutation turned red zero tests. Restoration proven after each: `git status --porcelain` empty.

#### Disagreement with the implementation report

None. `## Card results` says `implemented`, `## Card DoD readings` says 7/7 against 7 checkboxes,
and the nine `## Card walk` rows the report records for this card all read `match` — my six
independent mutations reproduce the same behaviour for the six they overlap.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None. Report: implemented, 7/7 against 7 checkboxes, nine `## Card walk` rows all `match`; my six independent mutations reproduce the same behaviour for the six they overlap.

---

### IMPL-72 — Re-record the four drifted context-budget maxima and name the round that moved them ⚠️

**Status:** `partial` — 5 of 7 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-72`
- Measured at: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- Outcome: **partial** (5 of 7 DoD bullets met; two explicit prohibitions of the card were broken in
  the delivered tree)

#### DoD checklist (re-measured)

1. **MET in substance, not literally** — the card asks that
   `python3 -m unittest tests.test_skill_behaviour.ContextCostTests` print `Ran 25 tests` and `OK`.
   Measured: `Ran 37 tests in 38.488s`, `OK (skipped=1)`, exit `0`. The class is green; the literal
   count moved because later cards added tests to it. The one skip is `IMPL-42`'s conditional
   `mandated_delivery_round` skip, unrelated to this card.
2. **MET** — the source `Read how` prints `[]`:
   ```
   python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes,load_fixture;f=load_fixture('families.json')['families'];b=load_fixture('context-budget.json')['families'];print(sorted(fam for fam,s in f.items() if max((invocation_bytes(k) for k in s['skills']))!=b[fam]['measured_max_bytes']))"
   → []
   ```
3. **MET** — each of the five families carries exactly one new successor record
   `flow_speed_remeasurement` plus `flow_speed_remeasurement_rationale`, and every rationale opens
   `Flow-speed recovery remeasurement (merged-review-v5 IMPL-72, drift opened by 7060814 resolve
   staged gate commands from toolkit root)`, so the label names commit `7060814` as required.
   `design` carries the zero-delta record (`delta_bytes: 0`, `component_deltas: {}`) the card
   specifies. Byte-identity to the canonical rendering is asserted by
   `test_the_flow_speed_receipt_is_the_fixture_receipt_for_every_family`, which is green and which
   falsifiability sample C shows is live.
4. **NOT MET** — "No `ceiling_bytes` value differs from `HEAD`" (`HEAD` = `86969a2`, the guide-time
   commit the card measures against), reinforced by What-to-do step 6 "Move no `ceiling_bytes`".
   Measured against `86969a2:tests/fixtures/skill-behaviour/context-budget.json`, four ceilings
   moved in the delivered tree:
   | family | `86969a2` | delivered |
   |---|---|---|
   | review | 124000 | 214000 |
   | delivery | 137000 | 255000 |
   | experience | 144000 | 154000 |
   | memory | 85000 | 123000 |
   | design | 57000 | 57000 (unchanged, correct) |
   The report attributes the raise to a separate commit `3d8e8bf` (`## Deviations from plan` item
   11) rather than to this card; the DoD, however, is a statement about the delivered tree, and on
   the delivered tree it is false.
5. **NOT MET** — "`git diff 86969a2 -- tests/fixtures/skill-behaviour/context-budget.json` shows no
   changed line inside any `b0_`, `b2_`, `b5_`, `cutover_`, `green_control_`, `piece1_`,
   `continuation_`, `iv_round_2_` or `v4_contracts_` record — only additions and the four
   `measured_max_bytes` lines."
   Measured by JSON-level comparison of the two revisions, the changed keys are:
   - `ceiling_bytes` for `review`, `delivery`, `experience`, `memory` (bullet 4's violation);
   - `measured_max_bytes` for those four (expected);
   - `measured_max_skill` for `delivery` (`impl-verify` → `start-impl`) — permitted by What-to-do
     step 1's "if it changed hands", but it is a changed line the DoD's "only" clause does not list;
   - `latest_remeasurement_rationale` for **all five** families — changed content, not an addition;
   - the fixture's top-level `on_failure` string — changed content.
   None of the nine explicitly protected record prefixes had its *content* changed (the `-` lines
   the raw diff shows for `v4_contracts_remeasurement_rationale` are trailing-comma-only), so the
   history-rewrite prohibition itself holds; the "only additions and four lines" clause does not.
   `design`'s `measured_max_bytes` is correctly untouched at 51,416.
6. **MET (delegated)** — "Existing tests pass; the report is staged before the content gates" — the
   whole-suite half is owned by the round's authoritative gate sweep and was not re-run here.
   `ContextCostTests` itself is green (bullet 1).
7. **MET (delegated)** — linting/CI is owned by the same sweep. CI is red repository-wide for
   unrelated, documented reasons (`CLAUDE.md`, `docs/audits/code-review-report-v15.md#CR-01`).

#### Test reading

```
python3 -m unittest tests.test_skill_behaviour.ContextCostTests
exit=0
Ran 37 tests in 38.488s
OK (skipped=1)
```
The skip is `IMPL-42: the ceiling is per invocation …` — `context-budget.json records no
mandated_delivery_round yet`.

#### Falsifiability sample

- A = 7 new assertions (`git show 321d811 -- tests/ | grep -c '^+.*self\.assert'`)
- S = ceil(sqrt(7)) = 3
- Route: **isolated-worktree** — the managed probe route needs a source-relative spec file this
  read-only measuring agent may not create; each mutation was applied to the shipped fixture in this
  agent's own worktree and restored with `git checkout --`, proven by an empty
  `git status --porcelain`.

| # | Product mutation (`tests/fixtures/skill-behaviour/context-budget.json`) | Measured red set |
|---|---|---|
| A | `review.measured_max_bytes` 142103 → 115828 (the card's own scenario 1) | `FAILED (failures=7, skipped=1)` — `test_the_recorded_family_maximum_matches_a_live_remeasure (family='review')`, `test_the_flow_speed_receipt_is_the_fixture_receipt_for_every_family (family='review')`, `test_the_green_control_receipt_is_live_and_carries_its_own_arithmetic`, and `test_a_receipt_does_not_pin_its_family_ceiling` × 4 subtests (`review`/`design` × ±1000) |
| B | delete `review.flow_speed_remeasurement` and its `_rationale` (scenario 2) | `FAILED (failures=5, errors=2, skipped=1)`; the green-control test's defect list is `['review: missing successor receipt flow_speed_remeasurement', 'review: missing flow_speed_remeasurement', 'review: missing flow-speed rationale']` |
| C | `memory.flow_speed_remeasurement.component_deltas["vault-review/SKILL.md"]` 3055 → 3056 without touching `delta_bytes` (scenario 3) | `FAILED (failures=6, skipped=1)`; defects include `memory: components do not sum to delta` and `memory: flow-speed rationale is not its canonical receipt` |

No mutation turned red zero tests. Restoration proven after each: `git status --porcelain` empty.

Deviation worth recording: the card *predicted* scenario B would fail with
`review: receipt does not reach recorded maximum`. The measured defect strings are
`review: missing successor receipt flow_speed_remeasurement` / `review: missing
flow_speed_remeasurement` / `review: missing flow-speed rationale`. The named test does redden and
does name `review`, so the scenario's intent holds; the predicted string does not appear.

#### Disagreement with the implementation report

- `## Card results` row: `implemented`. `## Card DoD readings`: worker-reported **2/7** against 7
  guide checkboxes, marked `agree: yes`. A row that records 2 of 7 DoD bullets met cannot also be
  `implemented`; the report itself carries that contradiction.
- Measured here: 5/7, with bullets 4 and 5 broken by ceiling movement in the delivered tree. The
  report's `## Deviations from plan` item 11 discloses the ceiling raise honestly but files it under
  an unrelated commit and never reconciles it with this card's explicit "Move no `ceiling_bytes`".

**Architecture:** ⚠️ See the unmet Definition-of-Done detail above; where a file outside the card's declared scope moved, or a declared file did not move, it is named there.

**Notes:** Report `## Card results` says `implemented`; `## Card DoD readings` says worker-reported 2/7 against 7 guide checkboxes with agree `yes` — the report itself carries a row recording 2 of 7 DoD bullets met while calling the card implemented. My measurement: 5/7, with bullets 4 and 5 broken by ceiling and rationale movement in the delivered tree, which neither the report's card row nor its DoD row states.

---

### IMPL-73 — Bound the detached launch the backgrounding instruction currently permits ✅

**Status:** `verified` — 6 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-73`
- Tree measured: `16aa807d5b5ece70ec951d9e2f4432cb3509c095` (worktree
  `/Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_6aa716e9-07a-13`,
  fast-forwarded; `git status --porcelain` empty at start and at finish)
- Report claim: `implemented`, `8af8859`, DoD `6/6`
- My outcome: **verified** (with one recorded disagreement on the byte figure, below)

#### Definition of Done — re-measured

| # | Bullet | Result | Evidence |
|---|---|---|---|
| 1 | source `Read how` returns `detachment_rules` >= 1 with `background_instructions` still `1` | **met** | reader re-run verbatim at the delivered tree → `{'detachment_rules': 8, 'background_instructions': 1}` (emission `{0, 1}`) |
| 2 | rule names at least one detached form by name and states the surviving-a-stop consequence | **met** | `references/worker-execution-protocol.md:202-206` — "Never detach it: a `nohup`, `setsid`, `disown`, or `start_new_session` launch, or any process left to reparent to pid 1, is forbidden for build and gate work, because a detached process survives a stop that reaches you"; `start-impl/SKILL.md:228` — "Never a detached process (`nohup`, `setsid`): it survives a stop, unconsumed"; second protocol carrier at `references/worker-execution-protocol.md:289-290` |
| 3 | new sweep empty on the tree and non-empty when either carrier's clause is removed | **met** | `detachment_boundary_defects` / `DetachedLaunchBoundaryTests` at `tests/test_skill_behaviour.py:6578-6635`; green on the tree, and probes P1 (protocol) and P2 (`start-impl`) each turned red it — see falsifiability |
| 4 | `python3 tools/skill_payload_budget.py` exits 0 — `start-impl/SKILL.md` at or under 33,000 B | **met on the named gate, NOT on the named figure** | tool exit `0`; `wc -c start-impl/SKILL.md` = **34,525 B**, i.e. 1,525 B over the 33,000 B the card names. The gate passes only because `tools/skill_payload_budget.py:60` now reads `TARGET_BYTES = 37_000`, raised in this same round by `18ede85` (`…operator-findings-20260903-0825-payload-target-saturated.md#OP-01`). Counted as met because the bullet's checkable command is the gate and it exits 0; the figure disagreement is recorded below. |
| 5 | `python3 -m unittest tests.test_runtime_execution_contract` stays green | **met** | run inside the combined module run below, exit `0` |
| 6 | existing tests pass; new tests cover the change; linting passes | **met (locally scoped)** | combined module run exit `0`; `python3 -m ruff format --check .` exit `0` ("192 files already formatted"); `python3 -m ruff check .` exit `0` ("All checks passed!"). Whole-suite and CI are owned by the separate sweep and were deliberately not re-run here. |

**Count: 6/6 met** (bullet 4 met on its gate; see disagreement).

#### Test reading

```
python3 -m unittest tests.test_skill_behaviour tests.test_runtime_execution_contract tests.test_context_packet
EXIT=0
Ran 478 tests in 206.133s
OK (skipped=1)
```
(one run, redirected to a file and read from the file)

#### Falsifiability sample

- A (new/changed assertions the card introduced, counted in `DetachedLaunchBoundaryTests`,
  `tests/test_skill_behaviour.py:6611-6635`) = **6**
  (`test_no_file_instructs_backgrounding_without_the_boundary` 1;
  `test_both_carriers_are_subjects_and_each_mutation_reddens` 4;
  `test_the_backgrounding_instruction_is_bounded_not_deleted` 1)
- S = ceil(sqrt(6)) = **3** — three product mutations run.
- Route: **managed probe**
  `python3 references/scratch_workspace.py run-probes --repo <this worktree> --ref 16aa807d5b5ece70ec951d9e2f4432cb3509c095 --owner verifier:merged-review-v5-ch4i --spec verify-probe-specs/ch4i.json --max-live-owners 6 --max-managed-bytes 4000000000 --min-free-bytes 3000000000 --json`
  — exit `0`, `admitted: true`, `success: true`, `restorations_verified: 13`.
  A first attempt with `--max-live-owners 1` was refused with the exact reason
  `max-live-owners-exceeded` (`live_owners_before: ['verifier:ch2b']`); the bound was raised
  to 6 and the same call was admitted, so the managed route was used, not a fallback.

| Probe | Product mutation (shipped artifact, never the test) | Measured red set | Restore |
|---|---|---|---|
| P1 | `references/worker-execution-protocol.md`: "`nohup`, `setsid`, `disown`, or `start_new_session` launch, or any process left to reparent to\npid 1, is forbidden" → "such a launch is forbidden" | `test_both_carriers_are_subjects_and_each_mutation_reddens`, `test_no_file_instructs_backgrounding_without_the_boundary` | verified |
| P2 | `start-impl/SKILL.md`: "(`nohup`, `setsid`)" → "" | `test_both_carriers_are_subjects_and_each_mutation_reddens`, `test_no_file_instructs_backgrounding_without_the_boundary` | verified |
| P3 | `start-impl/SKILL.md`: "Background a command that would exceed the foreground bound" → "Background the command …" | `test_both_carriers_are_subjects_and_each_mutation_reddens`, `test_the_backgrounding_instruction_is_bounded_not_deleted` | verified |

All three turned red; none was inert. `git status --porcelain` empty after the run and after
removing the throwaway spec file.

#### Disagreements with the implementation report

1. **Byte figure.** The report records `6/6` with no qualifier. `start-impl/SKILL.md` is
   **34,525 B**, above the **33,000 B** the DoD bullet names (guide-time value 28,140 B). The gate
   passes only because `TARGET_BYTES` was raised to 37,000 B in the same round.
2. **`CLAUDE.md:307` is stale against the shipped tool**: it still reads "`SKILL.md` target: 33,000
   bytes, raised from 30,000 by `IMPL-28`" while `tools/skill_payload_budget.py:60` reads 37,000.
   Outside this card's scope; recorded as an observation.
3. **No `## Card walk` row and no `## Probe results` row exists for this card** — the report's own
   deviations 4 and 5 admit both. The three probes above are the first falsifiability evidence this
   card has.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** Report says 6/6 with no qualifier; my measurement agrees on the reader ({'detachment_rules': 8, 'background_instructions': 1}) but records that the 33,000 B figure in DoD bullet 4 is exceeded (34,525 B) and passes only because a sibling in-round commit raised the target to 37,000 B. Report also carries NO `## Card walk` row and NO `## Probe results` row for this card (its own deviations 4 and 5 admit both); my three probes are the first falsifiability evidence it has.

---

### IMPL-74 — State that a mandated gate is its own invocation whose exit status is the result ⚠️

**Status:** `partial` — 5 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-74`
- Tree measured: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- Report claim: `implemented`, `02bf446` (restore; first landed `e7c868d`, reverted `deba107`),
  DoD `5/6`
- My outcome: **partial** — five of six DoD bullets met; bullet 2 is measurably not met, exactly as
  the report itself records.

#### Definition of Done — re-measured

| # | Bullet | Result | Evidence |
|---|---|---|---|
| 1 | source `Read how` returns `standalone_gate_rules` >= 1 | **met** | reader re-run verbatim → `{'standalone_gate_rules': 3, 'documented_mandated_gate_invocations': 13}` |
| 2 | the same reading still returns `documented_mandated_gate_invocations: 12` | **NOT met** | measured **13**, not 12. The report's own reading records 13 at the delivered tree and 13 already at its base `257c0254` "before any edit", so the extra documented invocation predates this card's edit rather than being introduced by it — but the bullet as written is unmet. |
| 3 | the rule names all three parts (gate issued alone, staging a preceding command, exit status read as the result) | **met** | `references/worker-execution-protocol.md:208-211` — "A mandated gate is issued as its own command, never chained: staging is a preceding, separate command (never `git add … && <gate>`), and the gate's own exit status is the result you record. A compound command's timeout is not a gate result … so re-run the gate alone at the same tree state."; second protocol carrier at `:292-293`; `start-impl/SKILL.md:509-510` — "Staging is a preceding command; the gate is its own command, never chained, and its exit status is the result — a compound command's timeout is not one, and forces a re-run." |
| 4 | new tests fail when the clause is deleted from either named carrier | **met** | `StandaloneMandatedGateRuleTests`, `tests/test_skill_behaviour.py:9564-9613`; probes P4 (protocol) and P5/P6 (`start-impl`) each turned red the per-carrier test — see falsifiability |
| 5 | `python3 tools/skill_payload_budget.py` exits 0 | **met** | exit `0` |
| 6 | existing tests pass; the report staged before the content gates; linting passes | **partly measurable — met on what is measurable** | combined module run exit `0`; `ruff format --check .` and `ruff check .` both exit `0`. The staging-order half is a claim about how the round was run and cannot be re-measured from the delivered tree. |

**Count: 5/6 met** — agrees with the report's own 5/6.

#### Test reading

```
python3 -m unittest tests.test_skill_behaviour tests.test_runtime_execution_contract tests.test_context_packet
EXIT=0
Ran 478 tests in 206.133s
OK (skipped=1)
```

#### Falsifiability sample

- A (assertions in `StandaloneMandatedGateRuleTests`) = **6**
  (`_assert_carries_rule`: `assertTrue` + three `assertIn` subtests = 4;
  `test_worker_protocol_states_the_standalone_gate_rule`'s compound-timeout `assertIn` = 1;
  `test_source_reader_counts_at_least_one_standalone_gate_rule`'s `assertGreaterEqual` = 1)
- S = ceil(sqrt(6)) = **3** — three product mutations run.
- Route: **managed probe**, same admitted call as IMPL-73 (first attempt refused
  `max-live-owners-exceeded`, retried at `--max-live-owners 6` and admitted).

| Probe | Product mutation | Measured red set | Restore |
|---|---|---|---|
| P4 | `references/worker-execution-protocol.md`: the whole four-line standalone-gate paragraph → "" | `test_worker_protocol_states_the_standalone_gate_rule` | verified |
| P5 | `start-impl/SKILL.md`: the two-line "Staging is a preceding command; …" paragraph → "" | `test_start_impl_states_the_standalone_gate_rule_independently` | verified |
| P6 | `start-impl/SKILL.md`: "Staging is a preceding command;" → "Staging is a prior command;" | `test_start_impl_states_the_standalone_gate_rule_independently` | verified |

P5 and P6 confirm the two carriers are checked independently (P4 reddens only the protocol test,
P5/P6 only the `start-impl` test). No mutation was inert.

#### Disagreements with the implementation report

- None on the numbers: my re-run of the card's `Read how` reproduces the report's
  `{'standalone_gate_rules': 3, 'documented_mandated_gate_invocations': 13}` exactly, and the
  report already records the bullet-2 miss.
- The report supplies **no `## Card walk` row and no `## Probe results` row** for this card
  (its own deviations 4 and 5). The three probes above are the first falsifiability evidence it has.

**Architecture:** ⚠️ See the unmet Definition-of-Done detail above; where a file outside the card's declared scope moved, or a declared file did not move, it is named there.

**Notes:** None on numbers — my re-run reproduces the report's {'standalone_gate_rules': 3, 'documented_mandated_gate_invocations': 13} exactly and its 5/6 count. Process disagreement: the report carries NO `## Card walk` row and NO `## Probe results` row for this card (deviations 4 and 5), so its 5/6 rested on no measured apply/run/restore; my three probes supply it.

---

### IMPL-75 — Give the read-only evidence agent a durable carrier instead of a retyped prompt ⚠️

**Status:** `partial` — 5 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-75`
- Tree measured: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- Report claim: `implemented`, `423bde5`, DoD `5/6`
- My outcome: **partial** — five of six DoD bullets met; bullet 2 is measurably not met, exactly as
  the report records.

#### Definition of Done — re-measured

| # | Bullet | Result | Evidence |
|---|---|---|---|
| 1 | source `Read how` returns `durable_read_only_agent_rules` >= 1 | **met** | reader re-run verbatim → `{'durable_read_only_agent_rules': 4, 'files_instructing_an_agent_launch': 11}` |
| 2 | the same reading still returns `files_instructing_an_agent_launch: 10` | **NOT met** | measured **11**. The report records 11 already at its base `deba107` "before any work", so the eleventh launcher predates this card's edit — but the bullet as written is unmet. |
| 3 | the rule names the class it binds (an agent carrying no card) rather than "every agent" | **met** | `references/worker-execution-protocol.md:99-103`, `## Read-only agent class`: "This class is exactly the agent carrying no card: an evidence, research, or review agent writes no files in the target tree, and it commits nothing. It is scoped to that class alone and never reaches a card-carrying worker, whose `### Step 6: Commit` obligation in an isolated workspace is unchanged." |
| 4 | new sweep empty on the tree and non-empty when the protocol clause is removed | **met** | `read_only_agent_brief_defects` / `ReadOnlyAgentClassTests`, `tests/test_skill_behaviour.py:6538-6564` and `:6693-6749`; green on the tree, and probe P7 turned red it |
| 5 | the rule has exactly one textual home | **met** | `test_the_read_only_class_has_one_textual_home` asserts `homes == {"references/worker-execution-protocol.md"}` over every `*/SKILL.md` plus every `references/*.md`; green, and probe P10 (planting a second copy in `references/quality-feedback-loop.md`) reddens exactly that test |
| 6 | `python3 tools/skill_payload_budget.py` exits 0; existing tests pass; linting passes | **met** | budget exit `0`; combined module run exit `0` (includes `tests.test_context_packet`, the digest-pinned transport the card's integration scenario names); `ruff format --check .` exit `0`; `ruff check .` exit `0` |

**Count: 5/6 met** — agrees with the report's own 5/6.

#### Test reading

```
python3 -m unittest tests.test_skill_behaviour tests.test_runtime_execution_contract tests.test_context_packet
EXIT=0
Ran 478 tests in 206.133s
OK (skipped=1)
```
`tests.test_context_packet` is in this run, which is the card's own integration scenario
(the protocol is transported by digest, so its bytes and digest had to still agree after the edit).

#### Falsifiability sample

- A (assertions in `ReadOnlyAgentClassTests`) = **10**
  (`test_no_derived_launch_brief_lacks_the_read_only_class` 1;
  `test_removing_the_protocol_clause_reddens_every_derived_brief` 2;
  `test_a_brief_with_neither_citation_nor_transport_yields_one_defect` 3;
  `test_the_class_is_scoped_and_the_commit_obligation_survives` 3;
  `test_the_read_only_class_has_one_textual_home` 1)
- S = ceil(sqrt(10)) = **4** — four product mutations run.
- Route: **managed probe**, same admitted call as IMPL-73/74.

| Probe | Product mutation | Measured red set | Restore |
|---|---|---|---|
| P7 | protocol: "an evidence, research, or review agent writes no files in the target tree" → "an agent works" | `test_no_derived_launch_brief_lacks_the_read_only_class`, `test_the_class_is_scoped_and_the_commit_obligation_survives`, `test_the_read_only_class_has_one_textual_home` | verified |
| P8 | protocol: "This class is exactly the agent carrying no card: " → "This class is exactly: " | `test_the_class_is_scoped_and_the_commit_obligation_survives` | verified |
| P9 | protocol: "In an isolated\nworkspace you MUST commit before finishing" → "… you may commit …" | `test_the_class_is_scoped_and_the_commit_obligation_survives` | verified |
| P10 | `references/quality-feedback-loop.md`: the class sentence planted as a second textual home | `test_the_read_only_class_has_one_textual_home` | verified |

P8 and P9 are the two halves of the card's "scoped, and Step 6's commit obligation survives"
edge case, and each reddens on its own. No mutation was inert.

#### Disagreements with the implementation report

- None on the numbers: my re-run reproduces the report's
  `{'durable_read_only_agent_rules': 4, 'files_instructing_an_agent_launch': 11}` exactly, and the
  report already records the bullet-2 miss.
- **No `## Card walk` row and no `## Probe results` row** exists for this card (the report's own
  deviations 4 and 5). The four probes above are the first falsifiability evidence it has.

**Architecture:** ⚠️ See the unmet Definition-of-Done detail above; where a file outside the card's declared scope moved, or a declared file did not move, it is named there.

**Notes:** None on numbers — my re-run reproduces the report's {'durable_read_only_agent_rules': 4, 'files_instructing_an_agent_launch': 11} and its 5/6 count. Process disagreement: no `## Card walk` row and no `## Probe results` row exists for this card (deviations 4 and 5); my four probes are the first falsifiability evidence it has.

---

### IMPL-76 — Make the no-intervening-commit rule a precondition its caller checks ✅

**Status:** `verified` — 6 of 6 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-76`
- Tree measured: `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
- Report claim: `implemented`, `fccde65`, DoD `6/6`
- My outcome: **verified**

#### Definition of Done — re-measured

| # | Bullet | Result | Evidence |
|---|---|---|---|
| 1 | source `Read how` returns `caller_precondition_clauses` >= 1 | **met** | reader re-run verbatim → `{'caller_precondition_clauses': 3, 'post_hoc_recovery_clauses': 6}` |
| 2 | the same reading still returns `post_hoc_recovery_clauses: 6` | **met** | measured exactly **6** — recovery text neither deleted nor duplicated |
| 3 | the added text names the committing caller explicitly and states the check as done **before** the commit | **met** | `references/runtime-execution.md:269-275`: "That barrier is a precondition its caller checks, not only a prohibition the verifier discovers once it is too late. The caller is the session about to commit — the orchestrator integrating a wave, or any other session committing into the same checkout while a protected verification is pending. Before committing, that caller checks whether a protected verification is pending on this checkout and whether its writers have already reached their terminal state; when both hold it refuses the commit and waits for admission to finish … The precondition stands beside that repair and does not replace it." The recovery sentences at `:264-267` are untouched. |
| 4 | a named test fails when the precondition sentence is removed, and a **different** named test fails when the recovery sentence is removed | **met** | `test_no_intervening_commit_barrier_is_a_caller_checked_precondition` (`tests/test_runtime_execution_contract.py:4576`) and `test_admission_forbids_a_commit_between_writer_barrier_and_admission` (`:4561`); probes P11 and P12 measured exactly this split — see falsifiability |
| 5 | `python3 -m unittest tests.test_runtime_execution_contract` is green | **met** | in the combined run, exit `0` |
| 6 | `python3 -m unittest tests.test_skill_behaviour.ContextCostTests` is green after the re-record; existing tests pass; linting passes | **met** | `tests.test_skill_behaviour` ran whole in the combined run, exit `0` (`ContextCostTests` included); `ruff format --check .` exit `0`; `ruff check .` exit `0` |

**Count: 6/6 met.**

#### Test reading

```
python3 -m unittest tests.test_skill_behaviour tests.test_runtime_execution_contract tests.test_context_packet
EXIT=0
Ran 478 tests in 206.133s
OK (skipped=1)
```

#### Falsifiability sample

- A (assertions the card introduced in
  `test_no_intervening_commit_barrier_is_a_caller_checked_precondition`) = **7**
  (four fragment `assertIn`s, two caller-noun `assertIn`s, one recovery-survives `assertIn`)
- S = ceil(sqrt(7)) = **3** — three product mutations run.
- Route: **managed probe**, same admitted call as IMPL-73/74/75. Command scoped to
  `tests.test_runtime_execution_contract.RuntimeExecutionContractTests`, which contains both
  named tests; the measured red sets below are therefore class-scoped.

| Probe | Product mutation (`references/runtime-execution.md`) | Measured red set | Restore |
|---|---|---|---|
| P11 | "That barrier is a precondition its caller checks, not only a prohibition the verifier discovers\nonce it is too late. " → "" | `test_no_intervening_commit_barrier_is_a_caller_checked_precondition` | verified |
| P12 | "Recover with a fresh\nimplementation report from a writer" → "Repair with a fresh\nimplementation report from a writer" | `test_admission_forbids_a_commit_between_writer_barrier_and_admission`, `test_no_intervening_commit_barrier_is_a_caller_checked_precondition` | verified |
| P13 | "the orchestrator integrating a\nwave, or any other session" → "a session, or any other session" | `test_no_intervening_commit_barrier_is_a_caller_checked_precondition` | verified |

P11 vs P12 is exactly the DoD-4 split the card asks for: removing the precondition reddens only the
precondition test, while breaking the recovery sentence reddens the pre-existing recovery test as
well. P13 confirms the caller-noun claim is asserted by a test rather than merely counted by the
reader. No mutation was inert.

#### Disagreements with the implementation report

- None. My readings reproduce the report's
  `{'caller_precondition_clauses': 3, 'post_hoc_recovery_clauses': 6}` exactly, and 6/6 holds.
- The report supplies **no `## Card walk` row and no `## Probe results` row** for this card
  (its own deviations 4 and 5). The three probes above are the first falsifiability evidence it has.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None. My readings reproduce the report's {'caller_precondition_clauses': 3, 'post_hoc_recovery_clauses': 6} and its 6/6 exactly. Process disagreement only: no `## Card walk` row and no `## Probe results` row exists for this card (deviations 4 and 5); my three probes are the first falsifiability evidence it has.

---

### IMPL-66 — Install `/tests-review` as a discovered skill with one un-numbered areas reference ✅

**Status:** `verified` — 9 of 10 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

**Measured at:** `16aa807d5b5ece70ec951d9e2f4432cb3509c095` (worktree `wf_6aa716e9-07a-4`, fast-forwarded)
**Outcome:** verified (9 of 10 DoD bullets independently measured met; bullet 9 delegated to the round's own gate sweep)
**Delivery commit claimed by report:** `2700978` — confirmed present, touching 13 files including `tests-review/SKILL.md`, `tests-review/references`, `references/tests-review-areas.md`.

#### DoD checklist

| # | Bullet | Verdict | Evidence |
|---|---|---|---|
| 1 | `#OP-07` reader prints `30 True` | met | reader re-run at HEAD → `30 True` |
| 2 | symlink resolves to `../references`; `./install.sh` exits 0 with no broken reference for `tests-review` | met | `readlink tests-review/references` → `../references`; `./install.sh` exit 0, no "broken" line; the only `tests-review` lines are `update: … (replacing dangling symlink …)` for a retired worktree target |
| 3 | no `Defaults to all N areas`; no `references/tests-review-areas-*.md` | met | `grep -c "Defaults to all" tests-review/SKILL.md` → 0; `ls references/tests-review-areas*.md` → exactly `references/tests-review-areas.md` |
| 4 | ownership boundary sentence names `/pragmatic-review` for removal proposals | met | `tests-review/SKILL.md:28-29` — "Code review asks whether the implementation is sound; tests review asks whether the suite tells the truth and what it costs to hear it; removal proposals belong to `/pragmatic-review`." |
| 5 | report rooted at the invoked working directory; `tests/test_foreign_repo_gate.py` covers a foreign target | met | `tests-review/SKILL.md:132-134` ("Create `docs/audits/` **inside the target repository**", "resolved against the target, never … against this toolkit's own checkout"); `tests.test_foreign_repo_gate.ForeignRepositoryGateTests.test_a_tests_review_report_lands_in_the_target_repository` exit 0, `Ran 1 test … OK` |
| 6 | `references/severity-mapping.md` row claims only spellings the Findings template emits | met | `references/severity-mapping.md:21` claims `critical` / `medium` / `low`; `tests-review/SKILL.md:176-178` emits `\| critical \|`, `\| medium \|`, `\| low \|` cells |
| 7 | under 33,000 B, no `TARGET_EXEMPTIONS` entry, budget gate exits 0 | met | `wc -c tests-review/SKILL.md` → 13,124; `grep tests-review tools/skill_payload_budget.py` → no match; `python3 tools/skill_payload_budget.py` exit 0 (target now 37,000 B after the mid-round raise; 13,124 clears both) |
| 8 | `review` family maximum re-recorded from a live re-measure, rationale naming this round; `ContextCostTests` green | met | recorded `measured_max_bytes` 142,103 / `redo-code-review`; live `max(invocation_bytes(s))` over the `review` family → `(142103, 'redo-code-review')` — equal. Rationale tail: "Chapter 5 close-out, integrator re-record. 141,877 -> 142,103 B, +226 B…". `ContextCostTests` exit 0 |
| 9 | `concurrent_test_run` green, four coverage floors, `finding_guard check` clean, ruff, mypy | **not measured here** | `python3 references/finding_guard.py check --root . --base HEAD` exit 0 — `ok (899 findings, 889 cards, 188 open); 834 artifacts … 0 changed since the base`. The suite, coverage floors, ruff and mypy are owned by the round's separate gate sweep and were deliberately not re-run (cost-discipline instruction) |
| 10 | existing tests pass; new tests cover the change | met | `tests.test_tests_review_contract` `Ran 55 tests … OK` (exit 0); `tests.test_version_consistency` + `ReviewAreaFamilyFileTests` `Ran 33 tests … OK`; `ContextCostTests`/`AreaClusterTests`/`ReviewAreaSplitCompletenessTests` `Ran 44 tests … OK (skipped=1)` |

**dod_met 9 / 10.**

#### Registration sites (the card's `#### Context` list) — all present

`tests/fixtures/skill-behaviour/families.json` (2 hits), `routing-briefs.json` (8 hits; `2700978` changed 44 of its lines, consistent with a re-derivation rather than an edit), `context-budget.json` (rationale), `tests/test_skill_behaviour.py` (+1), `tests/test_lightweight_contract.py:509` (`"docs/audits/tests-review-report-v{N}.md"`), `references/severity-mapping.md:21`, `README.md:25`, `AGENTS.md:27`, `CLAUDE.md:104`.

#### Test reading

```
python3 -m unittest tests.test_tests_review_contract      → exit 0, Ran 55 tests in 3.182s, OK
python3 -m unittest tests.test_foreign_repo_gate.ForeignRepositoryGateTests.test_a_tests_review_report_lands_in_the_target_repository
                                                          → exit 0, Ran 1 test in 1.905s, OK
python3 -m unittest tests.test_skill_behaviour.ContextCostTests tests.test_skill_behaviour.AreaClusterTests tests.test_skill_behaviour.ReviewAreaSplitCompletenessTests
                                                          → exit 0, Ran 44 tests in 21.181s, OK (skipped=1)
python3 -m unittest tests.test_skill_behaviour.ReviewAreaFamilyFileTests tests.test_version_consistency
                                                          → exit 0, Ran 33 tests in 1.150s, OK
python3 tools/skill_payload_budget.py                     → exit 0
python3 references/finding_guard.py check --root . --base HEAD → exit 0
./install.sh                                              → exit 0
```

#### Falsifiability sample

- **A = 29** new assertions this card introduced: `InstallationTests` 10 + `BoundaryTests` 11 + `TargetRootingTests` 4 (AST count of `assert*` calls in `tests/test_tests_review_contract.py`) + 4 in `tests/test_foreign_repo_gate.py::test_a_tests_review_report_lands_in_the_target_repository`.
- **S = ceil(sqrt(29)) = 6.**
- **Route:** managed probe — `python3 references/scratch_workspace.py run-probes --repo . --ref 16aa807d… --owner verifier:ch5 --spec probe_spec.json --max-live-owners 4 --max-managed-bytes 4000000000 --min-free-bytes 1000000000 --timeout 600 --json`. Admitted; `restore_verified: true` on every probe.

| Probe | Product mutation (shipped artifact) | Measured red set |
|---|---|---|
| P66-1 | `tests-review/SKILL.md`: ownership sentence → "deletions are welcome here" | `test_the_ownership_boundary_sentence_is_stated` |
| P66-2 | `tests-review/SKILL.md` frontmatter: append `Defaults to all 5 areas` | `test_the_frontmatter_claims_no_area_count` |
| P66-3 | `README.md`: delete the `tests-review` inventory row | `test_the_skill_is_named_in_every_inventory_document` |
| P66-4 | `AGENTS.md`: drop `tests-review` from the review row | `test_the_skill_is_named_in_every_inventory_document` |
| P66-5 | `references/severity-mapping.md`: `critical` → `blocker` in the row | **∅ (green control)** against `BoundaryTests` |
| P66-5b | same mutation, run against the card's own named guard `tests.test_skill_behaviour.SeverityMappingAccuracyTests` | `test_every_claimed_spelling_is_emitted_by_its_named_skill` |
| P66-6 | `tests-review/SKILL.md`: replace the target-rooted save step with "Save the report wherever is convenient." | `test_the_skill_roots_its_report_in_the_target_repository` |

6 of 6 sampled assertions are alive. P66-5's green control was a mis-aim at the wrong guard (below), resolved by P66-5b.

**Restoration:** `git status --porcelain` empty; `git rev-parse HEAD` → `16aa807d5b5ece70ec951d9e2f4432cb3509c095`; `scratch_workspace.py audit --assert-clean` reports `violations: []` and no `verifier:ch5` row (the one live row belongs to another agent, `verifier:ch4d`).

Out-of-repo side effect, restored: `./install.sh` repointed `~/.claude/skills/tests-review` and `~/.codex/skills/tests-review` at this worktree. They were previously **dangling** (target `…/wf_1c470634-c5a-1/tests-review/`, a deleted worktree). Restoring a dangling symlink would leave the operator's install broken, so both were repointed at the main checkout `/Users/botmateusz/workspaces/claude/claude-skills/tests-review/` instead of byte-identically to the dangle. Recorded here rather than hidden.

#### Candidate IV

`severity_row_defects` in `tests/test_tests_review_contract.py:108-131` iterates the hardcoded tuple `SEVERITY_SPELLINGS = ("critical","medium","low")` and flags a spelling only when the mapping row claims it *and* the skill does not emit it. A row claiming a spelling **outside** that tuple (measured: `blocker`) is invisible to `BoundaryTests` — the check cannot see a fourth word. Latent, not live: the card's own named edge-case guard `tests.test_skill_behaviour.SeverityMappingAccuracyTests.test_every_claimed_spelling_is_emitted_by_its_named_skill` does redden on exactly that mutation (P66-5b), so the shipped protection holds and this is a narrowness of the new module's local helper only.

#### Disagreements with the implementation report

- Report `## Card DoD readings` records `8/10`; `## Deviations from plan` item 8 says DoD 8 and 9 were deferred by dispatch and that the integrator discharged 8 at `ba25a0c`. **My measurement: DoD 8 is met** at the delivered tree (recorded 142,103 B equals the live re-measure; the rationale names "Chapter 5 close-out"), so the standing figure is **9/10**, not 8/10. Bullet 9 is the only one I did not confirm, and only because the gate sweep owns it.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** Report records 8/10 and (Deviations item 8) says DoD 8 and 9 were deferred by dispatch, with the integrator discharging 8 at ba25a0c. My measurement: DoD 8 IS met at the delivered tree (recorded 142,103 B equals the live re-measure; rationale names 'Chapter 5 close-out'), so the standing figure is 9/10, not 8/10. Side effect recorded, not hidden: ./install.sh repointed ~/.claude/skills/tests-review and ~/.codex/skills/tests-review at this worktree; both were previously DANGLING (target …/wf_1c470634-c5a-1/tests-review/). Restoring the dangle would leave the operator's install broken, so both were repointed at the main checkout instead of byte-identically.

---

### IMPL-67 — Define a flaky test and detect it by re-running only the red set ✅

**Status:** `verified` — 7 of 7 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

**Measured at:** `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
**Outcome:** verified — 7 of 7 DoD bullets met
**Delivery commit claimed by report:** `2ba2bb6` (shared with IMPL-68/69/70) — confirmed; `references/tests-review-areas.md` +118 lines, `tests/test_tests_review_contract.py` +504.

#### DoD checklist

| # | Bullet | Verdict | Evidence |
|---|---|---|---|
| 1 | `#OP-08` reader strictly above `1` | met | reader re-run at HEAD → **14** (value at emission `1`) |
| 2 | three labelled parts: definition, detection method, remedy | met | `references/tests-review-areas.md:81` `- **Definition.**`, `:87` `- **Detection method.**`, `:97` `- **Remedy.**` (section `### 2. Flakiness`, line 80) |
| 3 | detection names the red set as the rerun input and says a green test is never re-run | met | `:87-91` — "Take the **set of tests that went red**, and re-run exactly that set on the same tree. The rerun input is the red set and nothing else: a green test is never re-run to hunt for flakes" |
| 4 | verdict: a rerun pass with no code change is flaky, not fixed | met | `:93-96` — "is reported **flaky**, never reported fixed … calling it fixed discards the only reading that was taken" |
| 5 | unreachable CI history and a runner that cannot re-run one test by identity each have a named non-measurement | met | `:104-108` — "report that absence by name — `CI history unreachable` with the reason … CI history is corroboration, never a precondition of the verdict"; `:109-113` — "cannot re-run a single test by identity, report that by name as a non-detectability of this subject" |
| 6 | `ContextCostTests` green with any moved family maximum re-recorded | met | `ContextCostTests` exit 0; recorded `review` maximum 142,103 B equals the live re-measure |
| 7 | existing tests pass; new tests cover the change | met | `tests.test_tests_review_contract` exit 0, `Ran 55 tests … OK`; `TestsReviewFlakeLensTests` is present at `tests/test_tests_review_contract.py:496` with 6 test methods |

**dod_met 7 / 7.**

Edge case also confirmed: `references/quality-feedback-loop.md` line 200's trailing "no new flaky tests" clause is untouched by `2ba2bb6` — the count above `1` comes from the new areas file, not from a second home for flakiness rules.

#### Test reading

```
python3 -m unittest tests.test_tests_review_contract → exit 0, Ran 55 tests in 3.182s, OK
python3 -m unittest tests.test_skill_behaviour.ContextCostTests …  → exit 0, Ran 44 tests, OK (skipped=1)
#OP-08 reader → 14
```

#### Falsifiability sample

- **A = 11** (`assert*` calls in `TestsReviewFlakeLensTests`, AST count). **S = ceil(sqrt(11)) = 4.**
- **Route:** managed probe (`scratch_workspace.py run-probes`, owner `verifier:ch5`), admitted, `restore_verified: true` on every probe.

| Probe | Product mutation to `references/tests-review-areas.md` | Measured red set |
|---|---|---|
| P67-1 | "set of tests that went red" → "whole suite" | `test_the_flakiness_subject_is_complete`, `test_widening_the_rerun_to_the_whole_suite_is_caught` |
| P67-2 | "…is reported **flaky**, never reported fixed." → "…is reported **fixed**." | `test_a_verdict_that_reads_as_fixed_is_caught`, `test_the_flakiness_subject_is_complete` |
| P67-3 | drop the emphasis clause "with no code change between those runs. The unchanged-tree precondition is part of the definition and not advice" | **∅ (green control)** |
| P67-3b | re-aimed: drop the whole precondition — "one unchanged tree, with no code change between those runs." → "two runs." | `test_dropping_the_unchanged_tree_precondition_is_caught`, `test_the_flakiness_subject_is_complete` |
| P67-4 | "- **Remedy.** For each flaky test propose both halves" → "- **Aside.** For each flaky test consider" | `test_removing_any_of_the_three_parts_is_caught_by_name`, `test_the_flakiness_subject_is_complete` |

4 of 4 sampled assertions are alive. P67-3's empty result was a mis-aim, not a gap: `flake_lens_defects` (`tests/test_tests_review_contract.py:312-319`) requires `unchanged\s+tree` **and** `no code change` anywhere in the section, and my mutation left "on one unchanged tree" standing three lines above. P67-3b removes both and reddens, so the precondition is genuinely guarded.

**Restoration:** `git status --porcelain` empty, HEAD unchanged, `audit --assert-clean` → `violations: []`.

#### Disagreements with the implementation report

- Report `## Card readings` records the `#OP-08` re-run as **12**. My re-run at the delivered tree returns **14**. Both clear the DoD (`> 1`), so the bullet is met either way, but the report's figure is not reproducible at `16aa807d…` — it was presumably read from a worktree that did not yet carry `IMPL-71`'s two skill blocks.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** Report's ## Card readings records the #OP-08 re-run as 12; my re-run at 16aa807d… returns 14. Both clear the DoD (>1). The delta is exactly IMPL-71's two blocks — per-file breakdown: extended-code-review/SKILL.md 1, latest-changes-review/SKILL.md 1, references/gate-depth.md 2, references/quality-feedback-loop.md 1, references/tests-review-areas.md 6, tests-review/SKILL.md 3. The report's figure is therefore not reproducible at the delivered commit.

---

### IMPL-68 — Report per-test duration distribution, or name the unmeasurability ✅

**Status:** `verified` — 7 of 7 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

**Measured at:** `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
**Outcome:** verified — 7 of 7 DoD bullets met
**Delivery commit claimed by report:** `2ba2bb6` — confirmed; touches `references/quality-feedback-loop.md` (+15), `references/review-areas.md` (+2), `references/tests-review-areas.md`, `references/worker-execution-protocol.md` (+11), `tests/test_tests_review_contract.py`. It touches **no** other file.

#### DoD checklist

| # | Bullet | Verdict | Evidence |
|---|---|---|---|
| 1 | `#OP-09` reader returns a non-empty list for each of the three named files | met | reader re-run at HEAD → `quality-feedback-loop.md` 10 matches, `review-areas.md` 5, `worker-execution-protocol.md` 7 (all three empty at emission) |
| 2 | six outputs named: mean, median, deviants, hangs/waits, definitionally slow, 80% and 90% wall-clock sets | met | `references/tests-review-areas.md:119-126` — "(1) The **mean** … (2) The **median**. (3) The **deviants** … (4) The tests that **hang or wait** … (5) The tests that are **slow by construction** … (6) The **set of tests that makes up 80% of total wall clock** and the **set that makes up 90%**, reported as named test sets, not as a percentage of the test count." |
| 3 | absent machine-readable source → named unmeasurability; estimation and whole-run extrapolation refused | met | `:127-133` — "names the absent source … reports this subject as unmeasurable. It never estimates, never extrapolates a per-test figure from a whole-run time, and never divides a module total by that module's test count: division-by-count is refused by name … An invented figure is worse than a named non-measurement." |
| 4 | `references/review-areas.md` still declares 24 areas and the same cluster split; `AreaClusterTests` green; `tools/review_route_plan.py` unmodified | met | `grep -c "^### [0-9]" references/review-areas.md` → **24**; `AreaClusterTests` exit 0; `git show --stat 2ba2bb6` lists 5 files and `tools/review_route_plan.py` is not among them |
| 5 | `tools/concurrent_test_run.py` unmodified by this card | met | not in `2ba2bb6`'s file list; also asserted live by `test_this_card_adds_no_timing_instrumentation_to_the_runner` |
| 6 | `ContextCostTests` green with every moved family maximum re-recorded, rationale naming this round | met | `ContextCostTests` exit 0; recorded `review` max 142,103 B == live re-measure; rationale: "Chapter 5 close-out … The whole delta is references/review-areas.md (IMPL-68's per-test duration bullet in area 4)" |
| 7 | existing tests pass; new tests cover the change | met | `tests.test_tests_review_contract` exit 0, `Ran 55 tests … OK`; `TestsReviewDurationLensTests` at `tests/test_tests_review_contract.py:555`, 6 test methods |

**dod_met 7 / 7.**

Edge case confirmed: the area-4 addition is one bullet inside the existing area (`- Per-test duration distribution: mean, median, p90 deviants, and the tests consuming 80% of wall clock`), adding no 25th heading — `AreaClusterTests` and `ReviewAreaFamilyFileTests` both green.

#### Test reading

```
python3 -m unittest tests.test_tests_review_contract → exit 0, Ran 55 tests in 3.182s, OK
python3 -m unittest tests.test_skill_behaviour.ContextCostTests tests.test_skill_behaviour.AreaClusterTests tests.test_skill_behaviour.ReviewAreaSplitCompletenessTests
                                                     → exit 0, Ran 44 tests in 21.181s, OK (skipped=1)
python3 -m unittest tests.test_skill_behaviour.ReviewAreaFamilyFileTests tests.test_version_consistency
                                                     → exit 0, Ran 33 tests in 1.150s, OK
```

#### Falsifiability sample

- **A = 9** (`assert*` calls in `TestsReviewDurationLensTests`, AST count). **S = ceil(sqrt(9)) = 3.**
- **Route:** managed probe (`scratch_workspace.py run-probes`, owner `verifier:ch5`), admitted, `restore_verified: true` on every probe.

| Probe | Product mutation | Measured red set |
|---|---|---|
| P68-1 | areas file: "(1) The **mean** single-test duration. (2) The **median**." → "(1) A rough sense of speed." | `test_removing_any_one_output_is_caught_by_name`, `test_the_per_test_economics_subject_is_complete` |
| P68-2 | areas file: replace the non-measurement rule with "reports this subject as roughly known. Estimate it from the whole-run time" | `test_removing_the_estimation_refusal_is_caught`, `test_the_per_test_economics_subject_is_complete` |
| P68-3 | `references/review-areas.md`: delete the area-4 per-test duration bullet | `test_each_named_contract_file_carries_the_distribution_vocabulary` |

3 of 3 sampled assertions are alive; no green control.

**Restoration:** `git status --porcelain` empty, HEAD unchanged, `audit --assert-clean` → `violations: []`.

#### Disagreements with the implementation report

None. The report's `## Card readings` `#OP-09` re-run output matches mine field for field for all three files.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None. The report's #OP-09 re-run output matches mine field for field across all three named files.

---

### IMPL-69 — Report what a suite must pin to reproduce on another machine ✅

**Status:** `verified` — 7 of 7 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

**Measured at:** `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
**Outcome:** verified — 7 of 7 DoD bullets met
**Delivery commit claimed by report:** `2ba2bb6` — confirmed.

#### DoD checklist

| # | Bullet | Verdict | Evidence |
|---|---|---|---|
| 1 | `#OP-10` reader returns a non-empty list for each of the three named files | met | reader re-run at HEAD → `quality-feedback-loop.md` `['reproducible','another machine','different host']`; `review-areas.md` `['reproducible','another machine']`; `worker-execution-protocol.md` `['Reproducibility','reproducible','another machine']` (all three empty at emission) |
| 2 | all three checks named — pinned not floored, lockfile actually used, CI image and local toolchain agree | met | `references/tests-review-areas.md:142` `- **Check 1 — pinned, not floored.**`; `:148` `- **Check 2 — the lockfile is actually used.**`; `:152` `- **Check 3 — CI image and documented local toolchain agree.**` |
| 3 | each drift source named individually with its location, not summarised | met | `:157-162` — "The result is a list of **named drift sources**, each with its location: every unpinned or floored toolchain with the file and line that floors it … A summary verdict such as 'reproducibility is weak' names no drift source and is not a reading." |
| 4 | network denial, timezone and locale probing named out of scope | met | `:163-166` — "- **Out of scope.** Network denial, timezone probing and locale probing are outside this subject. A run of this lens never proposes them as remedies" |
| 5 | 24 areas and the same cluster split; `AreaClusterTests` green; `tools/review_route_plan.py` unmodified | met | `grep -c "^### [0-9]" references/review-areas.md` → **24**; `AreaClusterTests` exit 0; `2ba2bb6` file list does not contain `tools/review_route_plan.py` |
| 6 | `ContextCostTests` green, every moved family maximum re-recorded with a rationale naming this round | met | `ContextCostTests` exit 0; recorded `review` max 142,103 B == live re-measure; rationale names "Chapter 5 close-out, integrator re-record" |
| 7 | existing tests pass; new tests cover the change | met | `tests.test_tests_review_contract` exit 0, `Ran 55 tests … OK`; `TestsReviewHostReproducibilityLensTests` at `tests/test_tests_review_contract.py:617`, 6 test methods |

**dod_met 7 / 7.**

Edge case confirmed: the no-CI branch is present and named — `:154-156` "Where the repository has no CI at all, report this check as **not applicable** by name; a missing CI is not a silent pass." Guarded by `reproducibility_lens_defects` at `tests/test_tests_review_contract.py:413`.

#### Test reading

```
python3 -m unittest tests.test_tests_review_contract → exit 0, Ran 55 tests in 3.182s, OK
python3 -m unittest tests.test_skill_behaviour.ContextCostTests tests.test_skill_behaviour.AreaClusterTests tests.test_skill_behaviour.ReviewAreaSplitCompletenessTests
                                                     → exit 0, Ran 44 tests in 21.181s, OK (skipped=1)
```

#### Falsifiability sample

- **A = 10** (`assert*` calls in `TestsReviewHostReproducibilityLensTests`, AST count). **S = ceil(sqrt(10)) = 4.**
- **Route:** managed probe (`scratch_workspace.py run-probes`, owner `verifier:ch5`), admitted, `restore_verified: true` on every probe.

| Probe | Product mutation | Measured red set |
|---|---|---|
| P69-1 | areas file: "pinned to an exact version, not floored at a minimum" → "…or a sensible minimum floor" | `test_accepting_a_floor_instead_of_an_exact_pin_is_caught`, `test_the_host_reproducibility_subject_is_complete` |
| P69-2 | areas file: Check 2's heading sentence → "a lockfile is committed. Confirm the file exists." | **∅ (green control)** |
| P69-2b | re-aimed: delete Check 2's "or resolves afresh. An install command that bypasses the lockfile is a drift source…" | **∅ (green control)** |
| P69-2c | re-aimed at the pinned clause: "decide whether it honours the lockfile or resolves afresh." → "confirm a lockfile file is committed." | `test_checking_only_that_a_lockfile_exists_is_caught`, `test_the_host_reproducibility_subject_is_complete` |
| P69-3 | areas file: drop timezone and locale from the out-of-scope sentence | `test_dropping_an_out_of_scope_exclusion_is_caught_by_name`, `test_the_host_reproducibility_subject_is_complete` |
| P69-4 | `references/worker-execution-protocol.md`: strip the reproducibility citation sentence | `test_each_named_contract_file_carries_the_reproducibility_vocabulary` |

4 of 4 sampled assertions are alive. The two empty P69-2 results were mis-aims: `reproducibility_lens_defects` (`tests/test_tests_review_contract.py:402-406`) pins the *rule clause* `honours the lockfile`, not the bullet label or its trailing prose, and both of my first two mutations left that clause standing. P69-2c removes it and reddens — the check is genuinely alive and is anchored on the substantive rule rather than on a heading, which is the stronger anchoring of the two.

**Restoration:** `git status --porcelain` empty, HEAD unchanged, `audit --assert-clean` → `violations: []`.

#### Disagreements with the implementation report

None. The report's `#OP-10` re-run output and `## Probe results` line ("No probe owed … DoD 4 … a documentation assertion") are consistent with what I measured; I ran the probe anyway and it reddens.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** None. The report's #OP-10 re-run and its ## Probe results line ('No probe owed — … DoD 4 … a documentation assertion') are consistent with what I measured; I ran the probe anyway and it reddens.

---

### IMPL-70 — Report lane assignment in the target repository's own declared vocabulary ✅

**Status:** `verified` — 8 of 8 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

**Measured at:** `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
**Outcome:** verified — 8 of 8 DoD bullets met
**Delivery commit claimed by report:** `2ba2bb6` — confirmed.

#### DoD checklist

| # | Bullet | Verdict | Evidence |
|---|---|---|---|
| 1 | `#OP-11` reader strictly above `1` | met | reader re-run at HEAD → **44** (value at emission `1`) |
| 2 | per-test declared-lane assignment reported; every test with no declared lane listed | met | `references/tests-review-areas.md:173-174` "- **Report each test's assignment** against those declared lanes, and check each declared lane is separately runnable"; `:175-177` "(1) The **undeclared set**: every test that no declared lane claims, listed. A repository declaring exactly one lane still yields this set" |
| 3 | documentation reported separately, and where | met | `:177-180` "(2) **Documentation**: whether the assignment is written down anywhere a human or an agent can read, and where … yields two readings — assignment present, documentation absent — never one collapsed verdict." |
| 4 | the lens ships no lane taxonomy and no threshold of its own | met | `:181-184` "- **The refusal.** This lens ships **no lane taxonomy and no runtime threshold of its own** … never imposes `fast`/`wave`/`full` on a repository that declares different lanes, and it never proposes a seconds figure as the boundary between two lanes." |
| 5 | `tier` is not used as a lane synonym anywhere in the areas file | met | `grep -n tier references/tests-review-areas.md` → exactly one hit, line 185, the reserving sentence ("The word `tier` keeps its two existing meanings in this toolkit … it is never a synonym for a lane"). `lane_vocabulary_defects` returns `[]` (asserted by `test_tier_is_never_a_lane_synonym`, green) |
| 6 | neither `impl-guide/SKILL.md` nor `start-impl/SKILL.md` modified; this repo's own gate depths untouched | met | `git show --stat 2ba2bb6` lists 5 files, none of them a skill; also asserted live by `test_this_card_leaves_the_delivery_skills_alone` (both skills carry no `tests-review-areas.md` reference) |
| 7 | `ContextCostTests` green with any moved family maximum re-recorded | met | `ContextCostTests` exit 0; recorded `review` max 142,103 B == live re-measure |
| 8 | existing tests pass; new tests cover the change | met | `tests.test_tests_review_contract` exit 0, `Ran 55 tests … OK`; `TestsReviewLaneLensTests` at `tests/test_tests_review_contract.py:678`, 10 test methods |

**dod_met 8 / 8.**

Boundary bullet also present at `:188-190`: "This subject is a **review** of a target repository's declared lanes. It does not implement this toolkit's own gate depths and it does not add plan-time lane discovery to `impl-guide`".

#### Test reading

```
python3 -m unittest tests.test_tests_review_contract → exit 0, Ran 55 tests in 3.182s, OK
python3 -m unittest tests.test_skill_behaviour.ContextCostTests …  → exit 0, Ran 44 tests, OK (skipped=1)
#OP-11 reader → 44
```

#### Falsifiability sample

- **A = 17** (`assert*` calls in `TestsReviewLaneLensTests`, AST count). **S = ceil(sqrt(17)) = 5.**
- **Route:** managed probe (`scratch_workspace.py run-probes`, owner `verifier:ch5`), admitted, `restore_verified: true` on every probe.

| Probe | Product mutation to `references/tests-review-areas.md` | Measured red set |
|---|---|---|
| P70-1 | undeclared-set output → "A general impression of coverage." | `test_removing_the_undeclared_set_output_is_caught`, `test_the_lane_subject_is_complete` |
| P70-2 | documentation half → "Fold documentation into the same verdict." | `test_the_lane_subject_is_complete` |
| P70-3 | "- **The refusal.** … no lane taxonomy…" → "- **The taxonomy.** This lens ships `fast`/`wave`/`full` as the lane names." | `test_removing_the_no_taxonomy_refusal_is_caught`, `test_the_lane_subject_is_complete` |
| P70-4 | "- **Vocabulary.** Say `lane` throughout." → "- **Vocabulary.** A `tier` is a lane; use either word." | **∅ (green control)** |
| P70-4b | re-aimed onto a different line: "**Report each test's assignment** against those declared lanes" → "**Report each test's tier** against those declared tiers" | `test_substituting_tier_for_lane_is_caught_with_its_line`, `test_the_reserving_sentence_alone_does_not_trip_the_vocabulary_check`, `test_tier_is_never_a_lane_synonym` |
| P70-5 | delete the chapter-one boundary bullet | `test_removing_the_chapter_one_boundary_is_caught`, `test_the_lane_subject_is_complete` |

5 of 5 sampled assertions are alive. P70-4's empty result is a **mutation-placement artifact worth recording**: `lane_vocabulary_defects` (`tests/test_tests_review_contract.py:476-493`) is line-scoped and skips any line the regex `tier[^.]*two existing meanings` matches anywhere. Because I put the synonym on the same physical line as the reserving clause, the whole line was skipped. Any `tier`-as-lane use on a *different* line is caught, with the line number (P70-4b). Narrow and only reachable by co-locating with the one licensed sentence; recorded as a candidate IV rather than a card defect.

**Restoration:** `git status --porcelain` empty, HEAD unchanged, `audit --assert-clean` → `violations: []`.

#### Candidate IV

`lane_vocabulary_defects` is line-scoped with a whole-line skip: a line matching `tier[^.]*two existing meanings` anywhere is exempted in full, so a `tier`-as-lane synonym placed on the reserving line itself is invisible. Measured directly (P70-4). Latent — the shipped file has one `tier` occurrence, on that line, and it is the licensed one.

#### Disagreements with the implementation report

- Report `## Card DoD readings` records `7/7` against the guide's **8**; `## Deviations from plan` item 13 lists this card among the seven denominators that disagree with `guide_card_dod_bullets`. **My count from the guide's own checkboxes is 8, and all 8 are met** — so the disagreement is a denominator-enumeration difference, not missing work.
- The card's integration test scenario expects `finding_guard.py open` to *still list* `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-11` and `#OP-12`. At the delivered tree they are **not** in the open set (193-line `open` listing; neither ref appears). This is not attributable to IMPL-70: `2ba2bb6` touches only the areas file, three contract references and the test module, none of which can close those refs; they are cited and closed by earlier delivery chains (`code-review-report-v15-impl-guide-20260825-2251-*` and the learning-ingest guide). Recorded so it is not mistaken for this card moving them.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** Report's ## Card DoD readings records 7/7 against the guide's own 8 checkboxes, and Deviations item 13 lists this card among the seven denominator disagreements. My count from the guide is 8 and all 8 are met — an enumeration difference, not missing work. Separately: the card's integration scenario expects finding_guard.py open to STILL list operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-11 and #OP-12; at the delivered tree neither ref appears in the 193-line open listing. Not attributable to IMPL-70 — 2ba2bb6 touches only the areas file, three contract references and the test module; those refs are cited and closed by earlier delivery chains (code-review-report-v15-impl-guide-20260825-2251-* and the learning-ingest guide). Recorded so it is not mistaken for this card moving them.

---

### IMPL-71 — Reach the tests lens conditionally from the full audit and the delta review ✅

**Status:** `verified` — 8 of 8 Definition-of-Done points met, measured against the delivered tree at `16aa807d5b5ece70ec951d9e2f4432cb3509c095`.

**Measured at:** `16aa807d5b5ece70ec951d9e2f4432cb3509c095`
**Outcome:** verified — 8 of 8 DoD bullets met
**Delivery commit claimed by report:** `38a9009` (cherry-picked from `faff55b`) — confirmed: `extended-code-review/SKILL.md` +8, `latest-changes-review/SKILL.md` +10, `tests/test_tests_review_contract.py` +171. The report records this card's worker report as **not preserved** (`## Deviations from plan` item 12), so every figure below is my own measurement, not a re-read of a worker claim.

#### DoD checklist

| # | Bullet | Verdict | Evidence |
|---|---|---|---|
| 1 | `#OP-12` reader returns `True` for both keys in both files | met | reader re-run at HEAD → `{'extended-code-review/SKILL.md': {'areas_cited': True, 'skill_named': True}, 'latest-changes-review/SKILL.md': {'areas_cited': True, 'skill_named': True}}` (all four `False` at emission) |
| 2 | each block states optional / off by default and names `/tests-review` as owner of the lens and its report | met | `extended-code-review/SKILL.md:59` "**Tests pillar (optional, off by default):**" … "hand the whole question to `/tests-review`, which owns this lens and its report."; `latest-changes-review/SKILL.md:101` same opener and same closing sentence |
| 3 | findings land as ordinary `CR-nn` rows; neither skill writes a second report file | met | both blocks say "fold what survives into ordinary `CR-nn` rows" and "This review still writes exactly one report and never a separate tests report." |
| 4 | delta block scoped to added and edited tests, attached at the `Tests` diff-trigger row, which keeps areas 4 and 17 | met | `latest-changes-review/SKILL.md:89` `\| Tests \| 4 (Tests), 17 (Quality Feedback Loop) \|` intact; block at `:101-109` "When the diff adds or edits tests …" and "Scope it to the added and edited tests alone, in proportion to the size of the diff; never to the whole suite." |
| 5 | `references/tests-review-areas.md` off both skills' mandatory paths; `ContextCostTests` green; the family maximum re-recorded with a rationale naming this round | met (see note) | live classifier `invocation_files()` → the areas file is absent for `extended-code-review` and `latest-changes-review`, present for `tests-review`. `ContextCostTests` exit 0. Recorded `review` max 142,103 B == live re-measure |
| 6 | `AreaClusterTests`, `ReviewAreaFamilyFileTests`, route-planner consumer assertions green; `references/review-areas.md` and `tools/review_route_plan.py` unmodified | met | `AreaClusterTests` + `ReviewAreaSplitCompletenessTests` exit 0 (44 tests); `ReviewAreaFamilyFileTests` + `tests.test_version_consistency` exit 0 (33 tests); `38a9009` touches exactly 3 files, neither of those two among them |
| 7 | both `SKILL.md` files under 33,000 B and `tools/skill_payload_budget.py` exits 0 | met | `wc -c` → `extended-code-review/SKILL.md` 11,607; `latest-changes-review/SKILL.md` 12,689. Budget gate exit 0 |
| 8 | existing tests pass; new tests cover the change | met | `tests.test_tests_review_contract` exit 0, `Ran 55 tests … OK`; `TestsLensContainmentTests` at `tests/test_tests_review_contract.py:826`, 14 test methods |

**dod_met 8 / 8.**

**Note on bullet 5.** Its three conjuncts each hold, but its literal clause "the `review` family maximum moves only by the two skills' own added bytes" is contradicted by the delivered tree, and correctly so: neither containing skill is the `review` family's maximum (that is `redo-code-review`), so this card's +655 B and +846 B move the maximum by **0**. The recorded rationale states exactly that and gives both figures, and attributes the whole +226 B chapter-5 delta to IMPL-68's area-4 bullet. The bullet's premise, not its delivery, is what is wrong; the requirement it exists to enforce — that the lens adds no mandatory-path bytes — is measured and holds.

#### Test reading

```
python3 -m unittest tests.test_tests_review_contract → exit 0, Ran 55 tests in 3.182s, OK
python3 -m unittest tests.test_skill_behaviour.ContextCostTests tests.test_skill_behaviour.AreaClusterTests tests.test_skill_behaviour.ReviewAreaSplitCompletenessTests
                                                     → exit 0, Ran 44 tests in 21.181s, OK (skipped=1)
python3 -m unittest tests.test_skill_behaviour.ReviewAreaFamilyFileTests tests.test_version_consistency
                                                     → exit 0, Ran 33 tests in 1.150s, OK
python3 tools/skill_payload_budget.py                → exit 0
#OP-12 reader → True/True for both files
```

#### Falsifiability sample

- **A = 19** (`assert*` calls in `TestsLensContainmentTests`, AST count). **S = ceil(sqrt(19)) = 5.**
- **Route:** managed probe (`scratch_workspace.py run-probes`, owner `verifier:ch5`), admitted, `restore_verified: true` on every probe.

| Probe | Product mutation | Measured red set |
|---|---|---|
| P71-1 | `extended-code-review/SKILL.md`: "to `/tests-review`, which owns this lens and its report." → "to the reviewer, who owns…" | `test_each_block_names_tests_review_as_the_owner_of_the_lens` |
| P71-2 | `latest-changes-review/SKILL.md`: drop the `references/tests-review-areas.md` citation | `test_both_containing_skills_reach_the_tests_lens` |
| P71-3 | `extended-code-review/SKILL.md`: "**Tests pillar (optional, off by default):**" → "**Tests pillar:** always run it." | `test_an_unconditional_read_would_move_the_lens_onto_it`, `test_each_block_states_optional_and_off_by_default` |
| P71-4 | `latest-changes-review/SKILL.md`: replace the single-report sentence with "Write a second tests report file for what you find." | `test_an_instruction_to_emit_a_tests_report_reddens_that_rule`, `test_neither_skill_writes_a_second_report` |
| P71-5 | `latest-changes-review/SKILL.md:89`: `\| Tests \| 4 (Tests), 17 (Quality Feedback Loop) \|` → `\| Tests \| 1 (Quality) \|` | `test_the_delta_attach_point_keeps_its_existing_areas` |

5 of 5 sampled assertions are alive; no green control.

**Restoration:** `git status --porcelain` empty, HEAD unchanged, `audit --assert-clean` → `violations: []`.

#### Disagreements with the implementation report

- Report records this card's `## Card readings` and `## Card DoD readings` as `unavailable` because the worker report was lost. **My measurement supplies both:** the `#OP-12` reader returns `True` on all four keys, and 8 of 8 DoD bullets are met. The lost evidence was a process failure, not a delivery failure — the card is fully re-measurable from the tree.

**Architecture:** ✅ No scope deviation measured — the walk above stayed inside the card's declared scope of changes.

**Notes:** Report records this card's ## Card readings and ## Card DoD readings as 'unavailable' (Deviations item 12: the worker report was not preserved). My measurement supplies both: the #OP-12 reader returns True on all four keys and 8 of 8 DoD bullets are met. The lost evidence was a process failure, not a delivery failure — the card is fully re-measurable from the tree. One DoD wording note, not a defect: bullet 5's literal clause 'the review family maximum moves only by the two skills' own added bytes' cannot hold, because neither containing skill is the review family's maximum (redo-code-review is), so this card's +655 B and +846 B move that maximum by 0. The recorded rationale states exactly that, gives both figures, and attributes the whole +226 B chapter-5 delta to IMPL-68. The requirement the bullet exists to enforce — the lens adds no mandatory-path bytes — is measured and holds.

---

## Holistic audit

The audit below was taken across four independent lenses — consistency, regression, cleanliness and
completeness — each measured in its own isolated worktree at `16aa807`, each worktree left byte-clean
(`git status --porcelain` empty) afterwards. Forty-four findings survived consolidation and are
emitted in `## Findings`. What follows is the verdict per subsection, with the evidence that decides it.

### Consistency across cards — ⚠️

The 75 cards do not contradict each other in code. They contradict the documents that publish the
contracts they changed, and they contradict the guide that scheduled them.

Three published constants moved in the tree and did not move in the files that publish them. The
skill-payload target went 33,000 → 37,000 B in `tools/skill_payload_budget.py` while `CLAUDE.md`,
`AGENTS.md` and `README.md` all still publish 33,000; four skills now sit at or above the published
figure and the gate exits 0, so a reader of the repository's own instruction files judges the tree
red while it is green. Four context-family ceilings were raised by a direct commit while `CLAUDE.md`
still states that both of the two largest were *lowered*, to numbers the live maxima now exceed. The
skill count reached 30 and two entry files still open by calling this a 29-skill toolkit, one of them
contradicting its own later section. At the round's base every one of these agreed. Nothing in
`tests/` reads any of the published copies, which is why three separate drifts landed in one round.

The guide itself is inconsistent with its own dependency graph: 20 distinct edges schedule a declared
blocker in a later wave than the card it blocks, and 11 more are asymmetric between `- Blocked by:`
and `- Blocks:`. The integrator hand-corrected three of them at launch and recorded doing so. The
sharpest case, `IMPL-83` at wave 6 declaring `Blocks: IMPL-13` while `IMPL-13` sits at wave 4 and
never names it, is invisible to any packer that reads only the `Blocked by:` direction — which is
precisely the defect `IMPL-86` of the superseding guide was written to fix mechanically, and that
guide was never run.

One contract moved in one half only: `IMPL-40` changed the mandatory phase printout to a digest plus
cardinality in `references/prototype-delivery-phase-machine.md` and left `review-cycle/SKILL.md`
instructing exact identities with "counts never replace them", with zero occurrences of `cardinality`
anywhere in that skill. Only the phase-machine form is pinned by a test.

### Regressions — ❌

Two regressions this round introduced, both attributed against a real measurement at the round's own
declared base `4836089`, and both in modules no card named.

**The published `references/finding_guard.py` coverage floor went from 92% and exit 0 at base to 90%
and exit 2 at HEAD.** The round added 236 lines to that module across `fb657b7` and `71c5911`, of
which 32 are uncovered on the delivered tree. This is a release-gate step that passed before the
delivery and fails after it.

**`invocation_bytes("learn-project")` went from 57,980 B (budget met) to 60,654 B (budget breached by
362 B)**, and `tests.test_project_context_contract` is red at HEAD with `AssertionError: 60654 not
less than 60292`. `learn-project/SKILL.md` is byte-identical to base: the entire breach comes from
three shared references the skill transitively reads, `references/memory-schema.md` +1,247 B,
`references/quality-feedback-loop.md` +1,104 B and `references/baseline-allowlist.md` +323 B.

The whole-tree reading at HEAD is `Ran 2392 tests in 256.6s across 51 modules (2 failed)`. The two
failing modules are `tests.test_project_context_contract` (the regression above) and
`tests.test_dependency_contract` (`DEV_DEPENDENCY_MISMATCH: ruff is pinned to 0.16.0 but 0.16.2 is
installed; coverage is pinned to 7.15.2 but 7.15.4 is installed`), which is pre-existing —
`pyproject.toml` is untouched in `4836089..HEAD` — and is red at base too. `finding_guard.py check`
is `ok (899 findings, 889 cards, 188 open); 834 artifacts, 0 changed`; `tools/skill_payload_budget.py`,
`ruff format --check`, `ruff check`, `mypy` and `shellcheck` all exit 0. The `tools/*`,
`references/scratch_workspace.py`, `references/review-cycle-phase-contract.py` and
`references/learning_report_guard.py` coverage floors all exit 0.

One thing the round **fixed**: `tests.test_skill_behaviour` was red at base and is green at HEAD
(`Ran 255 tests`, `OK (skipped=1)`). That matters because the implementation report names it as half
of an "operator-declared known-red pair" and uses that label to excuse the missing whole-tree run.
Half of the excuse does not hold.

**No timing attribution is admissible from these two runs and none is made.** The base block ran in a
freshly created detached worktree under `/private/tmp` with cold bytecode, cold Git caches and no
`node_modules`; the HEAD block ran in the warm primary checkout. The same roughly 2x gap appears in
modules this round never touched — `test_finding_guard` 579.7 s → 254.4 s, `test_scratch_workspace_contract`
273.0 s → 165.5 s, `test_goal_loop_contract` 250.1 s → 116.0 s — which is an environment difference,
not a delivery outcome. Commit `e8beaf8`'s own message records the slowest module at 393.6 s on an
idle host, later than and slower than the 256.6 s measured here, so run-to-run variance on this host
alone spans at least 256–394 s for one unchanged module. The base reading remains admissible for
everything deterministic — test counts, module counts, pass/fail, coverage percentages, byte counts —
and inadmissible for wall clock. **No speedup is claimed by this verification.**

On the implementation report's own `Baseline tests` row: the declared `Ran 1972 tests … across 47
modules (2 failed)` reproduces exactly at `4836089` in test count, module count and failure count, and
the two failing modules are the declared pair. That is the substantive half and it is sound. The
declared 173.8 s duration is **not independently checked** — the same command at the same commit
measured 704.4 s here, but from a cold worktree, so that reading cannot support the comparison in
either direction. The report's own characterisation of the row as "a declared value, not an admitted
baseline" remains the correct reading.

### Missed aspects — ⚠️

**A critical open finding is stranded outside the delivered scope.** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md`
was committed at `ffab26f` on 2026-09-01 19:00, *after* `dc65288` added the `-1818` guide, carries 76
cards against 75, and its extra card `IMPL-86` is severity critical. The round ran the older guide.
`finding_guard.py open` prints exactly one `critical / not attempted` row in the whole open set, and
it is that card. The implementation report never mentions `IMPL-86` or `20260901-1905`, and calls its
75 refs "the guide's complete card set" — true of `-1818` only.

**The delivered tree is three commits past the scope this verification could reach.** `git log
--oneline bd6263d..16aa807` returns `16aa807`, `e8beaf8`, `79914bd`, `dceef87`. `e8beaf8` ships 214
lines of production code and tests for two findings that carry no card, no guide, no implementation
report and no decision row, and both still print as `unplanned … no guide`. The `landed` closure word
exists for exactly this shape and this round used it once, for the payload target, and not here.

Three operator decisions the round needed were never answered and none of them is addressable in the
finding graph: `IMPL-19`'s billing scope (`gh auth refresh -h github.com -s user` remains un-run, so
the Actions-billing hypothesis for CI's redness is still unconfirmed), `IMPL-17`'s double-run
authorization (which is why the delegation baseline shipped empty), and the `codex exec` sandbox
question the round measured and filed only inside a deviation paragraph.

Source-report coverage itself is complete: every finding the guide's severity floor admits became a
card, and no low-severity finding was silently dropped.

### Implementation cleanliness — ⚠️

No debug code, no commented-out blocks and no untracked residue: `git status --porcelain` is empty at
HEAD and every measurement worktree closed byte-clean. What is unclean is machinery without a subject
and evidence without a producer.

`IMPL-41`'s retention boundary has no live subject: `find docs -type d -name archive` returns nothing,
and the lossless check still reports `834 artifacts in scope, 834 Git-visible`, so the boundary defers
nothing and the cost it was written to bound is unchanged. Those same unexecutable lines are a large
part of the coverage regression above. `IMPL-17` shipped a 1,456 B delegation-cost baseline in which
all eight data cells read the literal `unavailable`, on a file that sits on the mandatory invocation
path of the two families whose ceilings this round had to raise. `IMPL-42`'s guard is real — four
deliberately-wrong records each turned red it — and self-skips on the delivered tree, because the
fixture key it reads was never written; it is the module's one skipped result.

`tools/worker_terminal_record.py` was delivered by this round, is written into `start-impl/SKILL.md`
as a hard wave gate whose missing records "stop the wave", and was invoked zero times across roughly
38 waves. Measured here: 0 of 691 preserved agent transcripts carry a canonical
`worker-terminal-receipt-v1` object. The substitute evidence — per-wave `git diff --name-only` against
tags — was deleted with the tags, so the global ownership union is un-recomputable today.

One committed artifact carries an unrunnable reader: `operator-findings-20260903-1121-context-ceilings-limit-capability.md`'s
expected-effect `Read how` contains a stray double quote inside the fixture filename and raises
`FileNotFoundError`. The report is immutable, so the row can never be repaired in place. This is the
class `IMPL-28` added a rule against in this very round.

Documentation drift is covered under Consistency above. Commit hygiene: `16aa807` staged the
implementation report together with an unrelated operator-findings source report, against the
repository's own "staging no unrelated work" convention.

### Quality metrics — ❌

The delivery ships with **no whole-tree test or coverage reading taken at or after the tree it
delivers**. The implementation report records `Final tests: unavailable` and four of five coverage
floors `unavailable`; `IMPL-66` DoD item 9 required exactly that reading and `## Deviations from plan`
item 8 deferred it, and nobody discharged the deferral. This verification took the missing reading and
it is red on two counts, both recorded above. An 82-file, +15,003/−500-line, 98-commit round therefore
rested on a static test-function count rather than on any executed measurement — which is the exact
shape in which a regression in an unowned module ships unseen, and two of them did.

Coverage at HEAD, from the combined dataset: `references/finding_guard.py` 90% against a published
floor of 91 (**exit 2**, 1545 statements, 123 missed, 654 branches, 66 partial); `tools/*` 85% against
83 (exit 0); `references/scratch_workspace.py`, `references/review-cycle-phase-contract.py` and
`references/learning_report_guard.py` all exit 0. No mutation tool is configured in this repository, so
no mutation score exists to report — but the 75 falsifiability walks above are the substitute this
toolkit specifies, and they found 21 assertions that cannot be turned red at all. That is the finding
this section would otherwise have no instrument to see: coverage answers whether a line executed, never
whether anything would notice if it stopped working.

Environment actually used for every reading in this report, recorded because it contradicts the
published block's own preamble: `node v22.22.3` (default `node` on this host is v26), Python 3.14.5,
and **`PYTHONPATH` was not cleared**. The project `.venv` is empty; the ambient `PYTHONPATH` is what
supplies `markdown_it`, `coverage`, `ruff` and `mypy`. Clearing it, as all three published copies of
the gate block now instruct, makes `references/finding_guard.py` unrunnable — measured twice, and
emitted as a finding.

### Security & performance of new code — ⚠️

One security finding, and it is a premise voided by the round's own measurement rather than a defect in
the code. `IMPL-16` refuses `--dangerously-bypass-approvals-and-sandbox` by name; the round's own probe
found that `codex exec` on this host already runs `approval: never` and `sandbox: danger-full-access`
by default, so refusing the flag by name buys nothing. The same round added the checked-in allowlist
entry `"Bash(codex exec --cd /Users/botmateusz/workspaces/claude/claude-skills*)"` — a trailing-wildcard
grant that auto-approves an arbitrary delegated prompt with no bypass flag anywhere — and neither
`references/runtime-execution.md` nor any `*/SKILL.md` mentions `--sandbox` at all. The mitigation the
report names exists only in a deviation paragraph, and the grant hardcodes one operator's absolute home
directory into a repository distributed as a toolkit.

No new inputs, endpoints, authentication paths or database queries were added by this round: it is a
documentation-and-contract delivery over a local toolkit, so the endpoint, authorization, query-bound
and index checks are `N/A` rather than passed. Loop and retry bounds were **improved** by this round
rather than degraded — `IMPL-73` bounds the detached launch the backgrounding instruction previously
permitted — and the one performance change in the delivered tree, `e8beaf8`'s memoisation of the
report-corpus derivation, is outside the card set entirely and is recorded as such in `IV-01`.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Scope gap | ❌ crit. | holistic | `tools/lifecycle_gate_dispatch.py`, `tests/test_report_content_contract.py`, `docs/audits/operator-findings-20260903-1355-report-sweep-cost.md` | Three commits landed AFTER the implementation report's declared result commit `bd6263d`, and the verification's 75-card scope therefore does not reach the delivered tree. Measured here: `git log --oneline bd6263d..16aa807` returns `16aa807`, `e8beaf8`, `79914bd`, `dceef87`. `e8beaf8` ships production code and tests — `tests/test_report_content_contract.py` +196/-7 and `tools/lifecycle_gate_dispatch.py` +25 — for `docs/audits/operator-findings-20260903-1355-report-sweep-cost.md#OP-01` and `#OP-02`, both of which `finding_guard.py open` still prints as `unplanned … no guide`. No card, no guide, no implementation report and no decision row covers a line of it. CLAUDE.md's `landed` vocabulary exists for exactly this shape and was used once this round, for the payload target, and not here. The report's own `## Follow-up` says no commit may land between its terminal event and the verification's admission; that rule was already violated when this verification was admitted. | Close the two `report-sweep-cost` findings the way the round closed the payload raise: a `landed` decision row with all three mandatory tail cells, a `Delivery commit` the checker resolves (`e8beaf8`), a third-party-runnable `Read how`, and a `Value at decision`. Do not retro-fit a card; the work is done and `landed` is the closure word for done work no card planned. |
| IV-02 | Wrong guide executed | ❌ crit. | holistic | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-86`, `docs/audits/operator-findings-20260901-1850-wave-axis-and-per-card-tier.md#OP-01` | The round ran the OLDER of two merged-review-v5 guides. `…-1905.md` was committed at `ffab26f` on 2026-09-01 19:00, after `dc65288` added `…-1818.md`, carries 76 `### IMPL-` headings against `…-1818.md`'s 75, and its extra card `IMPL-86` is severity **critical**. Re-measured here: the two card counts are 76 and 75, and `finding_guard.py open` prints exactly one row whose cells read not attempted, 2026-09-01, critical, source `…operator-findings-20260901-1850-wave-axis-and-per-card-tier.md#OP-01`, planned as `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-86` — the only critical, not-attempted row in the whole open set. `IMPL-86` names `…-1818.md` explicitly as the artifact that makes tier the wave partition. The implementation report never mentions `IMPL-86` or `20260901-1905` at all, and its `## Summary` calls its 75 refs 'the guide's complete card set', which is true of `…-1818.md` only. The delivered tree therefore carries two near-identical half-megabyte guides for one body of work and the newer one is entirely unexecuted. | Decide the head explicitly rather than by stamp order: either execute `…-1905.md#IMPL-86` on its own guide, or record a `rejected` decision row for `operator-findings-20260901-1850…#OP-01` naming why the wave-axis fix is not wanted. Do not fold `IMPL-86` into the `-1818` lineage — its guide root is `…-1905.md` and the direct-replan provenance form does not admit a retro-graft. |
| IV-03 | Regression | ❌ crit. | holistic | `references/finding_guard.py`; the published coverage floor `--include=references/finding_guard.py --fail-under=91` | A published release-gate floor that passed at the round's own base now fails. Measured at base `4836089`: `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` reports **92%** and exits **0**. Measured at HEAD `16aa807`: **90%**, exit **2** (1545 statements, 123 missed, 654 branches, 66 partial). The round added 236 lines to that module (`fb657b7` for `IMPL-41`, `71c5911` for `IMPL-43`), of which 32 are uncovered on the delivered tree. This is a regression this delivery introduced against a gate the repository itself publishes as its release gate. It is corroborated from a second direction: `IMPL-41`'s retention boundary has no live subject at all (see the separate finding below), so a large part of the added code cannot execute. | Cover the two added regions or restore the floor honestly. The cheapest real coverage is the `_admit_deferred` fixpoint walk and the `_discover` deferred split, which need a fixture carrying an actual retention path; lowering the published `--fail-under` is not a repair, and CLAUDE.md's own rule is that a ceiling may only move after the derivation that made it an equality is deleted first. |
| IV-04 | Regression | ❌ crit. | holistic | `tests/test_project_context_contract.py` — `test_frontmatter_description_and_memory_budget_are_unchanged`; `references/memory-schema.md`, `references/quality-feedback-loop.md`, `references/baseline-allowlist.md` | `invocation_bytes("learn-project")` went from **57,980 B** at base `4836089` (budget 60,292 B, met) to **60,654 B** at HEAD (budget breached by 362 B), and `tests.test_project_context_contract` is red at HEAD with `AssertionError: 60654 not less than 60292`. `learn-project/SKILL.md` is byte-identical to base: the whole breach comes from three shared references the skill transitively reads — `references/memory-schema.md` +1,247 B, `references/quality-feedback-loop.md` +1,104 B, `references/baseline-allowlist.md` +323 B, +2,674 B in total. No card in the 75-card set names `learn-project`, so this is a guard broken in a module no card owned, which is precisely the class this delivery already knew about and raised four other family ceilings for. | Either trim the three shared references back under the assertion, move the added material off `learn-project`'s mandatory path behind a condition, or re-record the assertion with the same rigour the context-budget fixture demands — a derivation, a recorded round, and a decision row. Do not raise the number silently. |
| IV-05 | Missing evidence | ❌ crit. | IMPL-66 | `docs/impl-guides/merged-review-v5-impl-report-20260903-1300.md` `Final tests:` / `Branch coverage:`; `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-66` DoD item 9 | An 82-file, +15,003/-500-line, 98-commit round shipped with no whole-tree test or coverage reading at or after the tree it delivers. The report records `Final tests: unavailable` and four of five coverage floors `unavailable`, and its baseline is explicitly 'a declared value, not an admitted baseline' whose measurement commit was not preserved. `IMPL-66` DoD item 9 requires exactly that reading and `## Deviations from plan` item 8 defers it; nobody discharged it. The stated excuse is also half false: the report names `tests.test_skill_behaviour` and `tests.test_dependency_contract` as an 'operator-declared known-red pair', and this verification measured the first one **green** at HEAD (`Ran 255 tests`, `OK (skipped=1)`, exit 0). This verification then took the missing reading, and it is red: `Ran 2392 tests in 256.6s across 51 modules (2 failed)` with the `finding_guard.py` coverage floor at exit 2 — so the two regressions above shipped precisely because nobody looked. | Make the whole-tree reading a precondition of the implementation report rather than a DoD bullet inside one card, and record the exact measurement commit beside every baseline figure. `IMPL-66` DoD 9 is the right obligation in the wrong place: a card can be deferred, a report precondition cannot. |
| IV-06 | Unenforced mandatory gate | ⚠️ med. | holistic | `start-impl/SKILL.md` `## Worker terminal receipts`; `tools/worker_terminal_record.py` | `start-impl/SKILL.md` states that before cherry-pick, merge or report integration one canonical `worker-terminal-receipt-v1` per worker must be collected with `tools/worker_terminal_record.py`, and that 'missing, duplicate, live, malformed, or out-of-bound records stop the wave'. This round ran roughly 38 waves and, by its own `## Deviations from plan` item 3, collected **zero** receipts; the sweep for `worker-terminal-receipt-v1` over 91 preserved agent records returned 0. The substitute was `git diff --name-only <tag>~1 <tag>` at each wave gate, and the tags were then deleted, so the global ownership union is un-recomputable today. The waves did not stop, which means the sentence has no executable enforcement behind it. `tools/worker_terminal_record.py` was itself delivered by this same round and never invoked on a worker of it. | Either give the obligation a reader that runs (a wave-gate invocation whose exit status is the wave's own result, in the shape `IMPL-74` established for mandated gates) or downgrade the sentence to what it actually is. A prose rule a 75-card delivery walks straight past is worse than no rule, because it reads as evidence to a later reviewer. |
| IV-07 | Security premise voided | ⚠️ med. | IMPL-16 | `.claude/settings.json` line 74; `references/runtime-execution.md` | `IMPL-16`'s whole safety argument was measured false during the round and no artifact outside a deviation paragraph records it. The card refuses `--dangerously-bypass-approvals-and-sandbox` by name; the round's own probe (deviation 18) found that `codex exec` on this host already runs `approval: never` and `sandbox: danger-full-access` **by default**, so refusing the flag by name buys nothing. Meanwhile the same round added the checked-in grant `"Bash(codex exec --cd /Users/botmateusz/workspaces/claude/claude-skills*)"` — a trailing-wildcard entry that auto-approves an arbitrary delegated prompt with no bypass flag anywhere. Measured here: that line is present at `.claude/settings.json:74`, and neither `references/runtime-execution.md` nor any `*/SKILL.md` mentions `--sandbox` at all. The grant also hardcodes one operator's absolute home directory into a repository distributed as a toolkit. | Pin an explicit `--sandbox` value into both the delegated-launch contract in `references/runtime-execution.md` and the allowlist entry itself, so the grant cannot match a launch that omits it, and replace the absolute home path with a repository-relative form. File the sandbox decision as an operator finding where the graph can see it, not inside an implementation report's deviation list. |
| IV-08 | Stale published contract | ⚠️ med. | IMPL-28 | `CLAUDE.md:307`, `AGENTS.md:110`, `README.md:221`; `tools/skill_payload_budget.py` `TARGET_BYTES` | The skill-payload target was raised 33,000 -> 37,000 B in the enforcing tool this round and none of the three published copies of that contract moved. Measured here: all three documents still read `33,000 bytes`, `TARGET_BYTES = 37_000`, and `python3 tools/skill_payload_budget.py` exits 0 while reporting `impl-guide 33212 B`, `review-cycle 33017 B`, `start-impl 34525 B` and `impl-verify 33000 B` — four skills at or above the published figure. A reader following the repository's own instruction files concludes the tree is red; the gate says it fits. At the round's base the document and the constant agreed, so the drift is this delivery's. Nothing binds the documents to the constant: no test in `tests/` reads either published copy. The round demonstrably knows the three-copy pattern — `IMPL-37` synced exactly those three files with a different sentence in the same wave. | Derive the published figure from `TARGET_BYTES` the way `tests/test_skill_behaviour.py` already derives its own probe figure, or add one assertion in `tests/test_version_consistency.py` that the three documents and the constant agree. A number published in three hand-maintained copies with no reader is a guaranteed future divergence. |
| IV-09 | Stale published contract | ⚠️ med. | IMPL-52 | `CLAUDE.md:341-343`; `tests/fixtures/skill-behaviour/context-budget.json` | `CLAUDE.md`'s `## Current state` paragraph asserts that mandatory per-invocation context **fell** to `review` 110,112 B and `delivery` 122,168 B and that both ceilings were **lowered** to 124,000 and 137,000 B. Measured at HEAD: the fixture carries `review` ceiling 214,000 with measured max 142,103, and `delivery` ceiling 255,000 with measured max 164,038. Both live maxima exceed the ceilings `CLAUDE.md` publishes, so a reader of the mandatory-read instruction file concludes two families are in breach while the gate reports roughly a third of each ceiling free (`review` 71,897 B, `delivery` 90,962 B). At the round's base the paragraph matched the fixture exactly. `CLAUDE.md` was edited in five other places in the same round, so this is an omission rather than an untouched file. | Refresh the paragraph against the fixture and record which commit moved the ceilings, then bind it: the same assertion that would close the payload-target finding above closes this one, because both are hand-copied numbers with no reader. |
| IV-10 | Expected-effect admissibility | ⚠️ med. | IMPL-17 | `references/runtime-execution.md` `### Delegation cost baseline`; `docs/audits/operator-findings-20260831-1449-tests-review-and-delegated-execution.md#OP-05` | `IMPL-17` shipped a delegation cost baseline in which all eight data cells read the literal `unavailable` — 'Neither side ran at this round' — and the guard the card added accepts it. `OP-05`'s recorded observable is only 'the test asserting that a delegation cost baseline is recorded and well-formed', which now exists, so `outcome-review` will read `OP-05` as achieved against a record containing no data, while the finding's own written DoD (one guide execution wave run both ways at the same base commit) was never performed. The card's own `Decision needed` line predicted this outcome verbatim and the operator decision never arrived. The block is also 1,456 B of table-of-nothing on the mandatory invocation path of the two families whose ceilings this same round had to raise. | Make `unavailable` inadmissible in the baseline's data cells — the guard should reject an empty record rather than certify it — and re-file `OP-05`'s observable as the A/B delta itself, not as the existence of a test. Until the A/B run is authorized, the honest artifact is a one-line statement that no baseline exists, not a formatted table of `unavailable`. |
| IV-11 | Plan defect | ⚠️ med. | holistic | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md` — every card's `**Wave:**`, `- Blocked by:` and `- Blocks:` lines | The delivered guide schedules a declared blocker in a LATER wave than the card it blocks on 20 distinct edges (21 occurrences), and 11 further edges are asymmetric between `- Blocked by:` and `- Blocks:`. Examples: `IMPL-15`/`IMPL-17`/`IMPL-84` at wave 8 blocked by `IMPL-14` at wave 11; `IMPL-25` at 20 by `IMPL-24` at 28; `IMPL-52` at 15 by `IMPL-48`/`IMPL-49` at 28; `IMPL-67`..`IMPL-70` at 32 and `IMPL-71` at 33 by `IMPL-66` at 34. The sharpest case is invisible to any packer that reads only `Blocked by:`: `IMPL-83` sits at wave 6 and declares `Blocks: IMPL-13`, while `IMPL-13` — the chapter's single context-budget re-record, whose byte-exact remeasure requires every byte-changing card of the chapter to have landed — sits at wave 4 and names only `IMPL-8`/`9`/`10`/`11`. `IMPL-20`'s `- Blocked by:` names `IMPL-21` twice. The round's `## Deviations from plan` item 16 accounts for three inversions, hand-corrected at launch; the other 17 were not. This is the same defect `IMPL-86` of the unexecuted `…-1905.md` guide was written to fix mechanically. | Make the packer read both directions and refuse a plan whose dependency graph disagrees with its own wave order, rather than relying on an integrator to spot inversions at launch. That is `IMPL-86`'s subject; running it is the repair. |
| IV-12 | Unrecorded guard change | ⚠️ med. | IMPL-52 | `tests/fixtures/skill-behaviour/context-budget.json` — `families.*.ceiling_bytes` and `headroom_rule` | Four context-family ceilings were raised mid-round by direct commit `3d8e8bf` — review 153,000 -> 214,000, delivery 170,000 -> 255,000, experience 144,000 -> 154,000, memory 94,000 -> 123,000 — with no card, no guide and no decision row, while the round's cards were being measured against that same guard. `finding_guard.py open` still prints `docs/audits/operator-findings-20260903-1121-context-ceilings-limit-capability.md#OP-01` as `unplanned … no guide`. The fixture's own `headroom_rule` still reads `ceiling = measured_max * 1.10, rounded up to the next 1,000 B`, and four of the five ceilings now diverge from it by 6,000 to 74,000 B: under the stated rule review would be 157,000 (is 214,000), delivery 181,000 (is 255,000), memory 99,000 (is 123,000), experience 148,000 (is 154,000); only design obeys it. The replacement derivation ('live maximum + 3 x this cycle's measured growth') exists only in the `## Handoff` of an operator-findings report. The same round's payload-target raise, an identical class of action, received a fully-formed `landed` decision row — so one delivery closed the same shape two different ways. | Either restate `headroom_rule` as the rule that actually produced these numbers, or re-derive the ceilings under the published rule. Then give the ceiling raise the `landed` closure the payload raise got; the vocabulary already exists and was used once in this very round. |
| IV-13 | Wrong provenance pinned by a test | ⚠️ med. | IMPL-72 | `tests/fixtures/skill-behaviour/context-budget.json` — `flow_speed_remeasurement.previous_ceiling_bytes`; `tests/test_skill_behaviour.py` `FLOW_SPEED_CONTEXT_REMEASUREMENT_HISTORY` | The round's own new remeasurement record carries wrong `previous_ceiling_bytes` for three of five families, and a test added in the same round pins the error by construction. Measured: the record holds review 115,000, delivery 128,000, experience 130,000, design 57,000, memory 85,000, while the actual ceilings at the round's base `dc65288` were 124,000, 137,000, 144,000, 57,000, 85,000. `previous_measured_max_bytes` is correct in all five, which shows the max was read from the base fixture and the ceiling was not. `test_the_flow_speed_receipt_continues_the_v4_contracts_receipt` asserts the new record's `previous_ceiling_bytes` equals the **previous record's** `previous_ceiling_bytes` — never the ceiling actually in force — so the chain copies an obsolete number forward indefinitely and the suite is green over the error. The fixture's own top-level provenance was not touched either: `measured_at_commit` still names a 2026-08-26 commit with '29 installed skills' while there are 30, and `current_remeasure` still reads 2026-08-19. | Assert the receipt's `previous_ceiling_bytes` against the ceiling in the base commit's own fixture, not against the previous receipt's copy of it, and correct the three wrong values in the same change. Refresh `measured_at_commit` and `current_remeasure` whenever any ceiling under them moves. |
| IV-14 | Gate cannot pass as configured | ⚠️ med. | IMPL-44 | `pyproject.toml` dev pins; `tests/test_dependency_contract.py` | `tests.test_dependency_contract` is red at the delivered commit: `DEV_DEPENDENCY_MISMATCH: ruff is pinned to 0.16.0 but 0.16.2 is installed; coverage is pinned to 7.15.2 but 7.15.4 is installed`. Re-measured here: `python3 -m ruff --version` reports `ruff 0.16.2`, `python3 -m coverage --version` reports `7.15.4`, and `pyproject.toml:42-44` declares `ruff==0.16.0`, `mypy==2.3.0`, `coverage==7.15.2`. That module is the declared strongest test for `IMPL-44`, which the report records as `implemented`, and both tools are steps of the published release gate. `pyproject.toml` is untouched in `4836089..HEAD`, so the cause predates this delivery — but the delivery labelled the module 'operator-declared known-red' and never re-established it, which is how one of the two modules it waved through turned out to be a live red rather than a stale label. | Reconcile the pins with the host, or make the mismatch an explicit, dated operator waiver with a revisit condition rather than a label carried forward in prose. A card whose strongest test cannot pass on the delivery host is not evidenced by that test. |
| IV-15 | Published instruction breaks its own gate | ⚠️ med. | IMPL-37 | `CLAUDE.md:257`, `AGENTS.md:60`, `README.md:171` | `IMPL-37` added the same precondition line to all three published copies of the quality-gate block: 'An inherited VIRTUAL_ENV or PYTHONPATH from another project silently swaps that interpreter: clear both before running.' On this host, following it makes the block's own lossless guard unrunnable. Measured twice by this verification: with the ambient `PYTHONPATH` intact, `python3 references/finding_guard.py check --root . --base HEAD` exits 0; with `PYTHONPATH` cleared it refuses with `markdown-it-py is required and could not be imported`, because the project `.venv` is empty and the ambient path is what supplies `markdown_it`, `coverage`, `ruff` and `mypy`. The diagnosis behind the advice is sound; the prescription is unconditional, and the first operator to follow it gets a failure that reads like a code defect. | Make the instruction conditional in all three copies: clear the inherited variables, then verify that `python3 -c "import markdown_it, coverage"` still resolves, and restore the path if it does not. Same warning, no trap. |
| IV-16 | Inadmissible expected effect in a committed report | ⚠️ med. | holistic | `docs/audits/operator-findings-20260903-1121-context-ceilings-limit-capability.md` `## Expected effects` | A report committed by this round carries an expected-effect `Read how` that cannot run: the command contains a stray double quote inside the fixture filename — `load_fixture('context-budget.json\"')` — so it raises `FileNotFoundError` rather than producing the observable. The effect itself did land, but the recorded reader is inadmissible and the report is now immutable, so the row can never be repaired in place. With the stray quote removed the reader returns `{'review': 0.336, 'delivery': 0.357, 'experience': 0.132, 'design': 0.098, 'memory': 0.274}` against the recorded `Value at emission` `{'review': 0.073, 'delivery': 0.045, 'experience': 0.071, 'design': 0.098, 'memory': 0.05}`. This is the class `IMPL-28` added a rule against in this very round — an author must prove an expected-effect reading can return another value — applied to a report the same round wrote. | Carry the corrected reader forward on the finding that supersedes this one, and extend `IMPL-28`'s obligation from 'the reading can return another value' to 'the reading runs at all' — an author who executes the cell verbatim before committing catches this in one second. |
| IV-17 | Contract contradiction | ⚠️ med. | IMPL-40 | `references/prototype-delivery-phase-machine.md:52` against `review-cycle/SKILL.md:208`, `:456` | `IMPL-40` changed the mandatory phase printout so the globally open set is emitted as a SHA-256 digest plus cardinality, and left the skill that actually emits it instructing the opposite. Measured at HEAD: `references/prototype-delivery-phase-machine.md:52` reads `O(n): {sha256 digest of the canonically ordered globally open refs}, cardinality {n}`, while `review-cycle/SKILL.md:208` still reads 'Print exact identities in `O(n)`, `left(n)`, `entered(n)`, and the target subset; counts never replace them' and its iteration-ledger column at `:456` is still headed `exact O(n)`. `grep -c cardinality review-cycle/SKILL.md` returns 0. Only the phase-machine form is pinned by a test (`tests/test_review_cycle_phase_contract.py` asserts the printout matches `cardinality`), so an agent following `review-cycle` prints a form the oracle does not expect and no gate names the conflict. | Update `review-cycle/SKILL.md`'s two sites to the digest-plus-cardinality form for `O(n)` only, keeping the exact-identity rule for `left(n)`, `entered(n)` and the target subset, and add the same `cardinality` assertion against `review-cycle/SKILL.md` that already guards the phase machine. |
| IV-18 | Unrealised machinery | ⚠️ med. | IMPL-41 | `references/finding_guard.py` — `RETENTION_PART`, `_discover`, `_admit_deferred` | The retention boundary `IMPL-41` added to bound the lossless check's cost has no live subject on the delivered tree. Measured here: `find docs -type d -name archive` returns nothing, and `python3 references/finding_guard.py check --root . --base HEAD` reports `834 artifacts in scope, 834 Git-visible` — the whole immutable corpus is still parsed, so the boundary defers nothing and the check's cost is unchanged. The card's stated purpose ('stop its cost tracking the whole immutable corpus') is unrealised until an archive path actually exists. The same 244 added lines are a large part of the coverage regression recorded above, because code with no live subject cannot be exercised. | Either create the retention path the boundary reads and move a real, closed cohort into it — which realises the cost saving and the coverage in one move — or remove the boundary until there is something to defer. Machinery whose subject does not exist is indistinguishable from dead code to every reader after the author. |
| IV-19 | Stale derivation of record | ⚠️ med. | IMPL-28 | `tools/skill_payload_budget.py` — the comment above `TARGET_BYTES`; `docs/audits/operator-decisions-20260903-0839.md` | The recorded derivation beside `TARGET_BYTES` is the artifact the round's own `landed` decision row points at as the derivation of record, and it cites two figures the delivered tree contradicts. It justifies 37,000 from 'the largest after the four restores land (start-impl 33,596 x 1.10 = 36,955.6)' and adds that 'start-impl's binding context family is `delivery` with 9,224 B of headroom'. Measured at HEAD: the tool reports `start-impl 34525 B`, 929 B above the cited post-restore figure, and delivery's live headroom is 90,962 B (255,000 - 164,038) after the ceiling raise the same round applied. The conclusion still holds — 34,525 x 1.10 = 37,978 rounds to 38,000, so 37,000 is now slightly tighter than the rule rather than looser, and the gate exits 0 — but a third party re-deriving the decision cannot reproduce either stated input. | Re-record the two inputs against the delivered tree, or derive them in the comment from the tool's own live reading rather than from figures typed at decision time. A decision row whose derivation of record no longer reproduces is a closure nobody can audit. |
| IV-20 | Open operator gates | ⚠️ med. | IMPL-19, IMPL-17, IMPL-16 | `docs/impl-guides/merged-review-v5-impl-report-20260903-1300.md` `## Deviations from plan` items 9, 10 and 18 | Three operator decisions the round needed were never answered, and none of the three is on any card list a later reader would consult. Item 10: `IMPL-19`'s billing read still returns `404` with `gh: This API operation needs the "user" scope`, so the Actions-billing hypothesis for CI's redness stays unconfirmed and `gh auth refresh -h github.com -s user` remains un-run — which leaves the premise of the delivered release-gate text unmeasured. Item 9: `IMPL-17`'s `Decision needed` (which cards may be implemented twice, and whether the second run's spend is authorized) never reached the operator, which is why the delegation baseline is empty. Item 18: the `codex exec` sandbox decision recorded above. Each is a decision the toolkit cannot make for itself, and each is currently visible only inside a 666-line implementation report. | File the three as operator findings where the graph can see them, and route them through `/guide-me` so each carries its question, its blast radius and the cost of each option. A pending operator decision buried in a deviation list is indistinguishable from a decision nobody needed. |
| IV-21 | Commit hygiene | ⚠️ med. | holistic | commit `16aa807` | The implementation report was committed together with an unrelated source report: `git show --stat 16aa807` carries `docs/audits/operator-findings-20260903-1444-agents-reverify-in-a-loop.md` (+25) beside `docs/impl-guides/merged-review-v5-impl-report-20260903-1300.md` (+666). CLAUDE.md's own Conventions section says to commit new lifecycle artifacts after the lossless check, 'staging no unrelated work'. The two artifacts belong to different lifecycle lineages — one is this round's delivery evidence, the other a fresh operator-findings source report — and a reader bisecting on either now moves both. | Nothing to repair in the tree; the commit is immutable. Make the staged-role dispatcher's existing refusal on a mixed staged set cover this shape too, so the convention has a reader rather than a sentence. |
| IV-22 | Green test that cannot be turned red | ⚠️ med. | IMPL-12 | `docs/audits/` source finding for `IMPL-12`; the heading renamed by commit `09cab31` | `IMPL-12`'s published observable is unreadable at the delivered tree. Commit `09cab31` renamed the heading the source report's `Read how` slices on, so the recorded reader now raises `ValueError` instead of returning a number, and the same commit rewrote the assertion that would have caught the rename. The suite is green and self-consistent at eight lenses, but the finding's own effect can no longer be measured, and no artifact in the round reports this. This is the sibling-card class CLAUDE.md already records — an expected-effect observable invalidated by a change in its own package — reappearing inside one commit rather than across two cards. | Re-anchor the reader on a symbol rather than on a heading string, and add the assertion the rename should have turned red. Then record the corrected reading as a fresh expected effect; the committed one cannot be repaired. |
| IV-23 | Green test that cannot be turned red | ⚠️ med. | IMPL-27 | `tests/test_runtime_execution_contract.py` — `test_isolated_workspace_carries_the_agent_facing_recovery_block` | The assertion guarding `IMPL-27`'s clean-ancestor proceed clause cannot see which branch proceeds. It uses `assertRegex(recovery, r'\bproceed\b')` — an existence check over the whole recovery block — and the block carries a second, unrelated `proceed` in the HEAD-already-equal branch. Measured by this verification: flipping the clean-ancestor branch itself to `**halt**` leaves all 185 tests green. The exact regression the card exists to prevent — an agent prompt telling a clean ancestor to stop instead of fast-forwarding, which this project measured three times at up to 468,184 sub-agent tokens for zero cards — can be reintroduced in the shipped block without reddening anything. | Anchor the assertion to the sentence containing `merge --ff-only` rather than to the block, so the clean-ancestor branch is the only text that can satisfy it. |
| IV-24 | Green test that cannot be turned red | ⚠️ med. | IMPL-29 | `tests/node_runtime.py` — `SUPPORTED_NODE_MAJORS`, `CURRENT_RELEASE_REQUIRED_NODE_MAJOR`; `tests/test_node_runtime_contract.py` | Two defects. (A) The card's own `Read how` does not read the supported set: its pattern `REQUIRED_NODE_MAJOR[ :=]+(\d+)` matches the three constant **definitions**, never `frozenset` membership. Removing `CURRENT_RELEASE_REQUIRED_NODE_MAJOR` from `SUPPORTED_NODE_MAJORS` narrows the resolver to `[22, 24]` — the exact regression the card exists to prevent — while the published observable still reports `gate_accepts [22, 24, 26]`, a full pass, and all 21 tests stay green. Measured side by side: the reader returns `{'gate_accepts': [22, 24, 26]}` while `sorted(SUPPORTED_NODE_MAJORS)` is `[22, 24]`. (B) Nothing falsifies the fail-not-skip rule: converting the unsupported-major `AssertionError` to `unittest.SkipTest` leaves the module printing `OK` with `skipped=3`, and the module docstring names that exact hazard. This is the non-discriminating reading `IMPL-28` added a rule against in the same round. | Make the reader read `SUPPORTED_NODE_MAJORS` itself rather than the constant definitions, and add one test that asserts the unsupported-major path fails rather than skips — a test that is itself outside the set the mutation skips. |
| IV-25 | Green test that cannot be turned red | ⚠️ med. | IMPL-42 | `tests/fixtures/skill-behaviour/context-budget.json`; `tests/test_skill_behaviour.py` — `test_the_recorded_mandated_delivery_round_matches_a_live_remeasure` | `IMPL-42`'s observable is unmoved at the delivery commit, and its new guard self-skips. The fixture still publishes the rationale `OP-11` contradicted — 'The ceiling applies per skill, not to the family sum - nobody invokes three skills at once' — and records no `mandated_delivery_round` key at all, so the consuming test begins `if DELIVERY_ROUND_RECORD not in self.budget: self.skipTest(...)` and is the module's one skipped result. The card scopes two files and only one changed: `b75bee0`'s numstat is `177 0 tests/test_skill_behaviour.py` and nothing else. This verification proved the guard is real by inserting four deliberately-wrong records, each of which turned red it; the only reason it reports nothing today is that the key it guards was never written. | Make the one-file fixture edit the card scoped: drop the contradicted claim and add `mandated_delivery_round` with the chain, `chain_length` 4, `mandatory_path_bytes` 590434, `distinct_bytes` 292701 and a `no_ceiling_applies` statement. Then the guard binds and the skip disappears. |
| IV-26 | Green test that cannot be turned red | ⚠️ med. | IMPL-72 | `tests/fixtures/skill-behaviour/context-budget.json`; `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-72` DoD | The delivered tree violates both of `IMPL-72`'s explicit prohibitions on the context-budget fixture. The card says 'Move no `ceiling_bytes`' and its DoD says none may differ from HEAD; four `ceiling_bytes` moved. The card scopes the diff to additions plus the four `measured_max_bytes` lines; the delivered diff also changes all five `latest_remeasurement_rationale` strings and the top-level `on_failure`. The report's `## Deviations from plan` item 11 discloses the raise but attributes it to commit `3d8e8bf` and files it as a separate open finding rather than reconciling it with this card's DoD. The card's predicted defect string for its own scenario 2 does not exist in the delivered code. | Reconcile the card with the tree rather than the tree with the card: the ceilings were raised deliberately by an operator decision, so the honest repair is to record that the card's prohibition was overtaken and re-derive its DoD against the post-raise fixture. The card cannot be closed `verified` while its two prohibitions are both false. |
| IV-27 | Green test that cannot be turned red | ⚠️ med. | IMPL-43 | `references/finding_guard.py` — the closure-triage `len(set(dated))` expression; `tests/test_finding_guard.py` `ClosedSideListingTests` | The distinct-days de-duplication in the closure triage line is unguarded: replacing `len(set(dated))` with `len(dated)` reddens nothing, because the `ClosedSideListingTests` fixture yields exactly 2 closed rows on 2 distinct days, so the two expressions agree on the only input the suite supplies. The emission-side triage line the card mirrored has the same shape and the same gap. | Add one fixture row that puts two closures on the same day, so the set and the list differ; one row closes both sites. |
| IV-28 | Green test that cannot be turned red | ⚠️ med. | IMPL-47 | `tests/test_report_content_contract.py` — the `from_file` disjunct of `if from_file or extended or pattern is None:` | The `from_file` disjunct is dead against the suite. The only `-f` case asserted is `grep -cf patterns.txt CLAUDE.md`, where the short-flag branch already consumes the filename and leaves `pattern` `None`, so the third disjunct alone admits it and removing `from_file` leaves the module green. The shape the disjunct actually guards is the long form `grep --file=p.txt` with an alternation pattern, and nothing asserts it — which is exactly the class `IMPL-47` exists to refuse. | Add a case using the long `--file=` form with a pattern operand present, so the `from_file` disjunct is the only term that can admit it. |
| IV-29 | Green test that cannot be turned red | ⚠️ med. | IMPL-48 | `tests/test_brain_memory_contract.py` — `test_the_schema_no_longer_makes_headings_only_the_over_bound_read` | The test asserts `assertIn('skipped', directive)` against the whole paragraph, and the word `skipped` survives in that paragraph's own rationale clause ('a selective read that names no skipped section is indistinguishable from a complete one'). The directive can therefore drop its report-what-was-skipped obligation entirely while the assertion still passes — which is the silent selective read the card names as a failure of itself. | Assert against the obligation sentence rather than the paragraph: slice the directive's imperative clause first, then check it, so the rationale cannot satisfy the guard on the obligation's behalf. |
| IV-30 | Green test that cannot be turned red | ⚠️ med. | IMPL-39 | `tests/test_naming_ceiling_contract.py` — the presence assertions and `test_each_minting_skill_states_its_own_hop_cost` | The presence assertions are bare `assertIn(str(n), text)` substring searches over whole documents and cannot localise. `229` occurs a second time in `references/review-lifecycle.md` inside `(229 - 209) // 25`, so corrupting the sentence that actually states the ceiling leaves the module green with the document self-contradictory. Worse, `test_each_minting_skill_states_its_own_hop_cost` searches for the two-character string `25` in `impl-guide/SKILL.md`, which matches inside `255`: deleting the hop-cost claim entirely reddens nothing. | Anchor both readings on the sentence that makes the claim rather than on the bare number — match the claim's own phrasing, or slice the stating paragraph first and assert inside it. |
| IV-31 | Green test that cannot be turned red | ⚠️ med. | IMPL-40 | `references/review-cycle-phase-contract.py` — the reconstruction digest comparison | The new reconstruction digest check is not falsifiable by the suite. Replacing `reconstructed = (stored_open - left) union entered` with the snapshot's own `open_set` turns the comparison into a tautology — the digest was computed from that same set — and the whole 183-test module stays green. DoD bullet 3 therefore holds in the shipped code while nothing distinguishes 'digest of the reconstruction' from 'digest of the snapshot'. `test_a_correct_digest_never_rescues_a_wrong_delta` does not reach the case, because the delta check fires first. | Add a snapshot that is self-consistent while its `left`/`entered` do not reconstruct it from `O(n-1)`, so the delta check passes and only the digest comparison can fail. |
| IV-32 | Green test that cannot be turned red | ⚠️ med. | IMPL-9 | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-9` DoD bullet 4 | `IMPL-9` DoD bullet 4's open-set half is inadmissible: the ref it requires to stay open was already closed `verified` by `merged-review-v5-impl-guide-20260901-1244#IMPL-1` before this guide's base commit, so the condition could never have been satisfied at any point in the round. The implementation report's `## Probe results` declares 'No probe owed … a text-and-open-set assertion read by finding_guard.py open' — a reason not to probe rather than a reading — so the open set was never actually read for this bullet. | Restate the bullet against a ref that is open at the guide's own base, or drop the open-set half and keep the text half. A DoD condition that is false before the card starts cannot be evidence of anything. |
| IV-33 | Green test that cannot be turned red | ⚠️ med. | IMPL-21 | `references/scratch_workspace.py` — the `if unsafe:` refusal in `_derive_diff_overlay_paths`, and the already-declared-as-spec exclusion | Two branches this card added are unguarded by any test. Neutering the `if unsafe:` refusal in `_derive_diff_overlay_paths` left every test green, although DoD bullet 2 partly rests on it; removing the already-declared-as-spec exclusion `*(path for path in derived_paths if path not in declared_specs)` left every test green either. Both were measured by this verification through the managed probe route with byte-identical restoration. | Add one spec that declares a path as both a spec and a diff-derived overlay, and one whose diff carries an unsafe path, so each branch is the only term that can change the result. |
| IV-34 | Green test that cannot be turned red | ⚠️ med. | IMPL-22 | `references/scratch_workspace.py` — `_restore_owner_directory_access`; `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-22` DoD third mutation | `_restore_owner_directory_access` is unguarded by any of the three tests this card added — it is guarded elsewhere, by a test in `IMPL-23`'s scope, so the card's own evidence does not reach it. Separately, the DoD's literal third mutation ('recovery widened to an unlocked row') is not achievable as a single-token change: an unlocked row is preserved by two independent terms of the same guard, so neutering `lease is None` alone is masked by the `issues` term short-circuiting and reddens nothing. | Point the card's own test at `_restore_owner_directory_access`, and restate the third mutation as the two-term change it actually requires — a DoD that names an unachievable mutation cannot be checked off honestly. |
| IV-35 | Green test that cannot be turned red | ⚠️ med. | IMPL-23 | `references/scratch_workspace.py` — `_empty_parent_if_safe` at the tail of `_remove_registered_path`; `#IMPL-23` DoD bullet 5 | Two defects. `IMPL-23` DoD 5 names a mutation that does not redden its test on this tree and host, so the bullet needs a host-conditional form or the test needs an assertion only the pre-clean can satisfy. And `_empty_parent_if_safe(root)` at the tail of `_remove_registered_path` is unguarded by any of the four tests in this card's scope — mutating it left every test green. | Give the parent-empty tail its own assertion inside this card's scope, and rewrite DoD 5 so its mutation is one the delivery host can actually observe. |
| IV-36 | Green test that cannot be turned red | ⚠️ med. | IMPL-60 | `tools/probe_runner.py` — `temp_root_containment`'s `TMPDIR`/`TMP`/`TEMP` chain; `tests/test_probe_runner.py` `TempRootContainmentTests` | The documented `TMP`/`TEMP` fallback rungs are asserted by nothing. `temp_root_containment` reads `TMPDIR` or `TMP` or `TEMP`, and the module docstring, the function docstring and the card's own edge case all publish that chain — but every test sets all three variables together through one `mock.patch.dict`, and the only unset test pops all three and patches `gettempdir`. Deleting `or os.environ.get("TMP") or os.environ.get("TEMP")` leaves all 135 tests of `tests.test_probe_runner` green (`Ran 135 tests in 95.591s, OK`). The shipped behaviour is correct; the assertion that would notice it regressing does not exist. | Add two cases that set exactly one variable each — `TMP` alone and `TEMP` alone — so each rung is the only term that can supply the root. |
| IV-37 | Green test that cannot be turned red | ⚠️ med. | IMPL-61 | `tests/test_lifecycle_gate_dispatch.py` — `unresolved_recipes`; `UNRESOLVED_TOOLKIT_RECIPES` | The derived sweep is line-local and misses a soft-wrapped recipe. `outcome-review/SKILL.md` puts the execution verb ('invoke the preflight of') on one line and the backticked module at the start of the next, and `unresolved_recipes` only searches `text[line_start:match.start()]` for a verb — so a soft-wrapped recipe is invisible to it. Only the hand-written three-carrier literal test caught the mutation, which is exactly the literal list the card set out to replace. Separately, ten target-relative recipes remain frozen in `UNRESOLVED_TOOLKIT_RECIPES` and the implementation report does not disclose them. | Search the preceding sentence rather than the preceding line — a soft wrap is one line to CommonMark and two to a line-local reader — and disclose the ten frozen recipes as a named residue with a revisit condition. |
| IV-38 | Green test that cannot be turned red | ⚠️ med. | IMPL-64 | `references/finding_guard.py` — the second `## Card verification` outcome vocabulary, and the `verification open` branch | Two green controls. (1) There is a **second** `## Card verification` outcome vocabulary in `references/finding_guard.py`; removing `not checked` there makes the guard silently DROP the abstaining rows, and every assertion of the integrated test still passes, because 'admitted as an abstention' and 'parsed away entirely' are indistinguishable at zero errors and an unchanged open set. DoD 4 asks that deleting THE exclusion redden the integrated test; there are two exclusion sites and only two of the three are covered. (2) The `verification open` branch is unreachable for this fixture, because the committed round already closed both cards `verified`, so DoD bullet 2's `open_findings == []` assertion cannot distinguish 'the closure still stands' from 'the abstention is invisible to `open_findings` altogether'. | Assert on the parsed row count, not only on the error count and the open set, so dropping a row is distinguishable from admitting it; and add a fixture whose verification leaves a card open, so the second branch is reachable. |
| IV-39 | Stale published contract | 💡 low | IMPL-66 | `CLAUDE.md:5`, `AGENTS.md:3`, `CLAUDE.md:440` | The round installed the 30th skill and updated one of the three places that count them. Measured here: `ls -d */SKILL.md > /tmp/skills.txt; wc -l < /tmp/skills.txt` returns 30, `CLAUDE.md:5` still opens 'This repository is a 29-skill, review-driven toolkit', `AGENTS.md:3` still opens 'a 29-skill, Markdown-first review toolkit', and `CLAUDE.md:440` was edited in this round to '30 discovered skills'. So one mandatory-read file contradicts itself in its first and last sections and the Codex entry point was left behind entirely. No test in `tests/` reads a skill count out of prose. The implementation report's own account is wrong in the opposite direction: it lists the 29 -> 30 update and the `tests-review` skill-map row as still owed, and both are already present. | Derive the count in all three places from `glob('*/SKILL.md')` at the one site that already sweeps installed skills, or add a single assertion in `tests/test_version_consistency.py`. It is a two-line fix for a number three files publish and none reads. |
| IV-40 | Stale citation | 💡 low | holistic | `CLAUDE.md` — the off-scale-effort convention bullet citing `references/runtime-execution.md:51` | `CLAUDE.md` pins the off-scale-effort branch to a specific line of the runtime adapter and that line points at unrelated prose. Measured at HEAD: line 51 of `references/runtime-execution.md` reads 'After the authoritative artifact is saved, staged-role checked, committed, and digest-read, invoke', while the off-scale branch is at lines 465-467. The citation was already wrong at the round's base, and this round grew the cited file by 45% (505 -> 733 lines) across thirteen cards without repairing it. | Cite the section heading rather than the line number. A line citation into a file thirteen cards edit in one round is a citation with a guaranteed expiry. |
| IV-41 | Green test that cannot be turned red | 💡 low | IMPL-32, IMPL-34 | `tests/test_guide_me_contract.py` — the mutation loop's `assertFalse` | A mutation assertion was narrowed while being extended. The loop changed from `assertFalse(has_answer_surface(mutated))` to `assertFalse(has_answer_surface(mutated) and has_eli5_restatement_without_displacement(mutated))`. The conjunction means the test now requires only **one** of the two predicates to redden, so dropping `ELI5:` or `Code:` from `has_answer_surface`'s marker tuple would no longer redden it — the second predicate absorbs it. The guard on `has_answer_surface` itself is no longer asserted here, even though the loop grew from 2 to 5 members in the same change. | Assert the two predicates separately in the loop rather than as a conjunction; the extension is welcome, the conjunction is what loses the original guard. |
| IV-42 | Green test that cannot be turned red | 💡 low | IMPL-66 | `tests/test_tests_review_contract.py` — `severity_row_defects`, `SEVERITY_SPELLINGS` | `severity_row_defects` iterates the hardcoded tuple `SEVERITY_SPELLINGS = ('critical','medium','low')` and flags a spelling only when the row claims it AND the skill does not emit it. A row claiming a spelling **outside** that tuple — measured with `blocker` — is invisible to `BoundaryTests` entirely. Latent rather than live: the card's named edge-case guard `SeverityMappingAccuracyTests.test_every_claimed_spelling_is_emitted_by_its_named_skill` does redden on exactly that mutation, so the class is caught, just not where the boundary test claims to catch it. | Derive the spellings from the mapping table the reader already parses instead of a hardcoded tuple, so a row claiming an unmapped spelling is a defect by construction. |
| IV-43 | Green test that cannot be turned red | 💡 low | IMPL-70 | `tests/test_tests_review_contract.py` — `lane_vocabulary_defects` | `lane_vocabulary_defects` is line-scoped with a whole-line skip: any line matching `tier[^.]*two existing meanings` is exempted in full. A `tier`-as-lane synonym placed on the reserving line itself is therefore invisible, measured directly. Latent: the shipped file has exactly one `tier` occurrence and it is the licensed one, and a synonym on any other line is caught with its line number. | Exempt the licensed phrase rather than the whole line — mask the matched span and keep reading the rest of the line. |
| IV-44 | Report self-description | 💡 low | holistic | `docs/impl-guides/merged-review-v5-impl-report-20260903-1300.md` `## Card readings` preamble | The `## Card readings` preamble says 'Three rows read `unavailable` and say why.' Counting the table's 75 rows returns exactly **one** — `IMPL-71`, whose worker report was not preserved. The row count itself is correct (75 rows, matching the 75 `## Card results` rows and the guide's 75 `### IMPL-` headings), so the defect is confined to the count of disclosed gaps — but a verifier reading the prose looks for two gaps that do not exist and may conclude the table was edited after the preamble was written. | Nothing to repair in the immutable report. When a report states a count of its own rows, derive it from the table at write time rather than typing it; the same one-line derivation would have caught this. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-01` | whether the two `report-sweep-cost` findings that `e8beaf8` fixed still print as work nobody planned | From the repository root run `python3 references/finding_guard.py open --root . 2>/dev/null > /tmp/open.txt; grep -c report-sweep-cost /tmp/open.txt; grep -c 'no guide' /tmp/open.txt`; the first count must fall to `0` for this finding to be closed. | `2` rows for `report-sweep-cost`, both `unplanned … no guide`, at HEAD `16aa807` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-02` | the number of `critical / not attempted` rows in the open set | From the repository root run `python3 references/finding_guard.py open --root . 2>/dev/null > /tmp/open.txt; grep 'not attempted' /tmp/open.txt > /tmp/na.txt; grep -c critical /tmp/na.txt`. | `1` — `operator-findings-20260901-1850-wave-axis-and-per-card-tier.md#OP-01`, planned as `…-1905.md#IMPL-86` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-03` | the exit status and percentage of the published `references/finding_guard.py` coverage floor | From the repository root, with the ambient `PYTHONPATH` left intact, run `python3 tools/concurrent_test_run.py > /tmp/run.log 2>&1; python3 -m coverage report --include='references/finding_guard.py' --fail-under=91; echo floor_exit=$?`. | `90%`, `floor_exit=2` at `16aa807`; `92%`, exit `0` at the round's declared base `4836089` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-04` | `invocation_bytes("learn-project")` against the assertion in `tests/test_project_context_contract.py` | From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes;print(invocation_bytes('learn-project'))"` and then `python3 -m unittest tests.test_project_context_contract; echo module_exit=$?`. | `60654` with `module_exit=1` at `16aa807`; `57980` and a green module at `4836089` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-05` | whether the delivered tree has a whole-tree gate reading, and what it says | From the repository root, with `PYTHONPATH` left intact and `/usr/local/Cellar/node@22/22.22.3/bin` first on `PATH`, run `python3 tools/concurrent_test_run.py; echo suite_exit=$?` and read the trailing `Ran … across … modules` line together with that status. | `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, `suite_exit=1` — the first such reading taken at or after the result commit |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-06` | the number of workers of a round for which a canonical `worker-terminal-receipt-v1` exists | From the repository root run `python3 -c "import pathlib;q=chr(34);root=pathlib.Path('/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills');key=q+'schema'+q;want='worker-terminal-receipt-v1';n=sum(1 for f in root.rglob('agent-*.jsonl') if want in f.read_text(errors='ignore') and key in f.read_text(errors='ignore'));print('transcripts carrying a canonical receipt object:',n)"`. | `transcripts carrying a canonical receipt object: 0` over 691 preserved agent transcripts |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-07` | whether the delegated-launch grant and the contract that owns it name a sandbox value | From the repository root run `grep -n 'codex exec' .claude/settings.json` and `grep -rn -- '--sandbox' references/runtime-execution.md */SKILL.md; echo sandbox_hits=$?`. | the grant is `.claude/settings.json:74` `"Bash(codex exec --cd /Users/botmateusz/workspaces/claude/claude-skills*)"`; `sandbox_hits=1` — no occurrence anywhere in the contract or any skill |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-08` | the payload target as published in the three instruction files against the constant the gate enforces | From the repository root run `python3 -c "import re,pathlib;print([ (p, re.findall(r'target is [0-9,]+ bytes'+chr(124)+r'target: [0-9,]+ bytes', pathlib.Path(p).read_text())) for p in ('CLAUDE.md','AGENTS.md','README.md')]);print([l.strip() for l in pathlib.Path('tools/skill_payload_budget.py').read_text().splitlines() if l.startswith('TARGET_BYTES')])"`. | `[('CLAUDE.md', ['target: 33,000 bytes']), ('AGENTS.md', ['target: 33,000 bytes']), ('README.md', ['target is 33,000 bytes'])]` against `['TARGET_BYTES = 37_000']` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-09` | each family's ceiling and live maximum, against the figures `CLAUDE.md` publishes | From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes,load_fixture;f=load_fixture('families.json')['families'];b=load_fixture('context-budget.json')['families'];print({n:(b[n]['ceiling_bytes'],max(invocation_bytes(s) for s in p['skills'])) for n,p in f.items()})"` and `grep -n 'ceilings \*\*lowered\*\*' CLAUDE.md`. | live `{'review': (214000, 142103), 'delivery': (255000, 164038), 'experience': (154000, 133706), 'design': (57000, 51416), 'memory': (123000, 89347)}` against `CLAUDE.md:342`'s `both ceilings **lowered** (154,000 -> 124,000 and 165,000 -> 137,000)` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-10` | the number of `unavailable` data cells in the recorded delegation cost baseline, and whether the guard rejects them | From the repository root run `python3 -c "import pathlib;t=pathlib.Path('references/runtime-execution.md').read_text();i=t.index('Delegation cost baseline');s=t[i:t.index(chr(10)+'## ',i)];print('unavailable cells:',s.count('unavailable'))"` and `python3 -m unittest tests.test_runtime_execution_contract -k delegation_baseline; echo guard_exit=$?`. | 8 `unavailable` cells and `guard_exit=0` — the guard certifies the empty record |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-11` | the number of edges where a declared blocker's wave is later than the wave of the card it blocks | From the repository root run `python3 -c "import re;t=open('docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md').read();parts=re.split(r'(?m)^### (IMPL-[0-9]+)',t)[1:];pairs=list(zip(parts[0::2],parts[1::2]));wave={c:int(m.group(1)) for c,b in pairs if (m:=re.search(r'[*][*]Wave:[*][*]\s*([0-9]+)',b))};blocked={c:(re.findall(r'IMPL-[0-9]+',m.group(1)) if (m:=re.search(r'- Blocked by:(.*)',b)) else []) for c,b in pairs};print(sum(1 for c,bs in blocked.items() for b in bs if b in wave and c in wave and wave[b]>wave[c]))"`. | `21` inverted occurrences over 20 distinct edges |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-12` | each family's ceiling against the ratio its own `headroom_rule` states | From the repository root run `python3 -c "import json;d=json.load(open('tests/fixtures/skill-behaviour/context-budget.json'));print({n:round(p['ceiling_bytes']/p['measured_max_bytes'],3) for n,p in d['families'].items()});print(d['headroom_rule'][:70])"`. | `{'review': 1.506, 'delivery': 1.555, 'experience': 1.152, 'design': 1.109, 'memory': 1.377}` against a stated rule of 1.10 |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-13` | each family's recorded `previous_ceiling_bytes` against the ceiling actually in force at the round's base commit | From the repository root run `python3 -c "import json,subprocess;live=json.load(open('tests/fixtures/skill-behaviour/context-budget.json'))['families'];base=json.loads(subprocess.run(['git','show','dc65288:tests/fixtures/skill-behaviour/context-budget.json'],capture_output=True,text=True).stdout)['families'];print({n:(p['flow_speed_remeasurement']['previous_ceiling_bytes'],base[n]['ceiling_bytes']) for n,p in live.items()})"`. | `{'review': (115000, 124000), 'delivery': (128000, 137000), 'experience': (130000, 144000), 'design': (57000, 57000), 'memory': (85000, 85000)}` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-14` | the dev-pin comparison the contract module makes | From the repository root run `python3 -m unittest tests.test_dependency_contract; echo module_exit=$?` and read the `DEV_DEPENDENCY_MISMATCH` line together with that status. | `ruff is pinned to 0.16.0 but 0.16.2 is installed; coverage is pinned to 7.15.2 but 7.15.4 is installed`, `module_exit=1` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-15` | whether the published precondition, followed literally, leaves the block's own lossless guard runnable | From the repository root run `PYTHONPATH= python3 references/finding_guard.py check --root . --base HEAD; echo cleared_exit=$?` and then `python3 references/finding_guard.py check --root . --base HEAD; echo ambient_exit=$?`. | `cleared_exit` refuses with `markdown-it-py is required and could not be imported`; `ambient_exit=0` with `ok (899 findings, 889 cards, 188 open)` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-16` | whether the recorded `Read how` executes | From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes,load_fixture;f=load_fixture('families.json')['families'];b=load_fixture('context-budget.json')['families'];print({n:round((b[n]['ceiling_bytes']-max(invocation_bytes(s) for s in p['skills']))/b[n]['ceiling_bytes'],3) for n,p in f.items()})"` — the corrected form — and compare it with the committed cell, which differs only by a stray `\"` inside the filename and raises `FileNotFoundError`. | the committed cell raises `FileNotFoundError`; the corrected form returns `{'review': 0.336, 'delivery': 0.357, 'experience': 0.132, 'design': 0.098, 'memory': 0.274}` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-17` | whether the skill that emits the printout and the contract that defines it agree on the `O(n)` form | From the repository root run `grep -c cardinality review-cycle/SKILL.md; grep -n 'counts never' review-cycle/SKILL.md; grep -n 'cardinality' references/prototype-delivery-phase-machine.md`. | `0` occurrences of `cardinality` in `review-cycle/SKILL.md`, whose `:208` still says 'counts never replace them', against `references/prototype-delivery-phase-machine.md:52` and `:62` which require a digest plus cardinality |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-18` | the number of artifacts the lossless check actually defers | From the repository root run `find docs -type d -name archive > /tmp/arch.txt; wc -l < /tmp/arch.txt` and `python3 references/finding_guard.py check --root . --base HEAD` and read the `N artifacts in scope, N Git-visible` clause. | `0` archive directories; `834 artifacts in scope, 834 Git-visible` — nothing deferred |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-19` | `start-impl`'s measured payload size and the delivery family's live headroom, against the two figures the derivation comment cites | From the repository root run `python3 tools/skill_payload_budget.py > /tmp/pb.txt; grep '^start-impl' /tmp/pb.txt` and `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes,load_fixture;f=load_fixture('families.json')['families'];b=load_fixture('context-budget.json')['families'];print(b['delivery']['ceiling_bytes']-max(invocation_bytes(s) for s in f['delivery']['skills']))"`. | `start-impl 34525 B` against a cited 33,596 B, and delivery headroom `90962` against a cited 9,224 B |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-20` | whether the three operator questions are addressable in the finding graph | From the repository root run `grep -rlc 'gh auth refresh' docs/audits/operator-findings-*.md docs/audits/operator-decisions-*.md; echo refresh_status=$?` and the same two commands with `danger-full-access` and `implemented twice` substituted for the pattern. | `1` operator artifact names `gh auth refresh`, `0` name `danger-full-access`, `0` name `implemented twice` — two of the three questions exist nowhere the finding graph can reach |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-21` | the number of distinct lifecycle roles in the report commit's staged set | From the repository root run `git show --stat --format= 16aa807`. | two paths in one commit — one `docs/audits/` source report and one `docs/impl-guides/` implementation report |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-22` | whether the source finding's recorded `Read how` returns a number at HEAD | From the repository root run the source report's recorded reader verbatim and read whether it returns an integer or raises: `python3 references/finding_guard.py open --root . 2>/dev/null > /tmp/open.txt; grep -c 'IMPL-12' /tmp/open.txt` locates the finding, then execute that finding's own `Read how` cell as written. | the recorded cell raises `ValueError` at `16aa807`; it returned a number at the round's base |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-23` | whether flipping the clean-ancestor branch to a halt reddens the module | From the repository root run `python3 -c "import pathlib;p=pathlib.Path('references/runtime-execution.md');t=p.read_text();p.write_text(t.replace('proceed','**halt**',1))" && python3 -m unittest tests.test_runtime_execution_contract; echo mutated_exit=$?; git checkout -- references/runtime-execution.md` and read `mutated_exit` — it must become non-zero for this finding to be closed. | `mutated_exit=0`, 185 tests green with the clean-ancestor branch telling the agent to halt |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-24` | the resolver's supported set as the published reader reports it, against the set the module actually holds | From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');import tests.node_runtime as N;print('module holds:',sorted(N.SUPPORTED_NODE_MAJORS))"` and compare it with the card's own recorded `gate_accepts` reading. | reader reports `gate_accepts [22, 24, 26]`; under the mutation the module holds `[22, 24]` and the reader still reports `[22, 24, 26]` with 21 tests green |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-25` | whether the mandated-delivery-round guard runs or skips | From the repository root run `python3 -m unittest tests.test_skill_behaviour > /tmp/sb.log 2>&1; tail -3 /tmp/sb.log` and read the `OK (skipped=N)` line, then `python3 -c "import json;print('mandated_delivery_round' in json.load(open('tests/fixtures/skill-behaviour/context-budget.json')))"`. | `OK (skipped=1)` — the skip is this guard — and `False` for the key it reads |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-26` | the number of `ceiling_bytes` values that differ between the round's base fixture and HEAD | From the repository root run `python3 -c "import json,subprocess;live=json.load(open('tests/fixtures/skill-behaviour/context-budget.json'))['families'];base=json.loads(subprocess.run(['git','show','dc65288:tests/fixtures/skill-behaviour/context-budget.json'],capture_output=True,text=True).stdout)['families'];print(sum(1 for n in live if live[n]['ceiling_bytes'] != base[n]['ceiling_bytes']))"`. | `4` — the card's DoD requires `0` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-27` | whether dropping the distinct-days de-duplication reddens the finding-guard module | From the repository root run `python3 -c "import pathlib;p=pathlib.Path('references/finding_guard.py');t=p.read_text();p.write_text(t.replace('len(set(dated))','len(dated)'))" && python3 -m unittest tests.test_finding_guard; echo mutated_exit=$?; git checkout -- references/finding_guard.py`. | `mutated_exit=0` — the module stays green under the mutation |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-28` | whether removing the `from_file` disjunct reddens the report-content module | From the repository root run `python3 -c "import pathlib;p=pathlib.Path('tests/test_report_content_contract.py');t=p.read_text();p.write_text(t.replace('if from_file or extended or pattern is None:','if extended or pattern is None:'))" && python3 -m unittest tests.test_report_content_contract; echo mutated_exit=$?; git checkout -- tests/test_report_content_contract.py`. | `mutated_exit=0` — the module stays green with the disjunct removed |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-29` | whether deleting the obligation sentence from the directive reddens the brain-memory module | From the repository root run `python3 -m unittest tests.test_brain_memory_contract -k over_bound_read; echo base_exit=$?`, then delete the directive's report-what-was-skipped sentence from `references/memory-schema.md`, re-run the same command, and read whether the status changes; restore with `git checkout -- references/memory-schema.md`. | `base_exit=0`; the same status after the sentence is deleted — the assertion is satisfied by the rationale clause alone |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-30` | whether deleting the hop-cost claim from `impl-guide/SKILL.md` reddens the naming-ceiling module | From the repository root run `python3 -m unittest tests.test_naming_ceiling_contract; echo base_exit=$?`, then delete the hop-cost sentence from `impl-guide/SKILL.md`, re-run the same command and read the status, then restore with `git checkout -- impl-guide/SKILL.md`. | `base_exit=0` and the same status after the claim is deleted, because `25` still matches inside `255` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-31` | whether replacing the reconstruction with the snapshot's own open set reddens the phase-contract module | From the repository root run `python3 -c "import pathlib;p=pathlib.Path('references/review-cycle-phase-contract.py');t=p.read_text();p.write_text(t.replace('reconstructed = (stored_open - left) '+chr(124)+' entered','reconstructed = stored_open'))" && python3 -m unittest tests.test_review_cycle_phase_contract; echo mutated_exit=$?; git checkout -- references/review-cycle-phase-contract.py`. | `mutated_exit=0` — 183 tests green with the comparison made tautological |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-32` | whether the ref `IMPL-9`'s DoD bullet 4 requires to be open is open | From the repository root run `python3 references/finding_guard.py open --root . 2>/dev/null > /tmp/open.txt; grep -c 'merged-review-v5-impl-guide-20260901-1244' /tmp/open.txt` and read the DoD bullet's named ref against that listing. | the named ref is absent from the open set — it was closed `verified` before this guide's base |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-33` | whether neutering the `if unsafe:` refusal reddens the scratch-workspace module | From the repository root run `python3 -c "import pathlib;p=pathlib.Path('references/scratch_workspace.py');t=p.read_text();p.write_text(t.replace('if unsafe:','if False:',1))" && python3 -m unittest tests.test_scratch_workspace_contract; echo mutated_exit=$?; git checkout -- references/scratch_workspace.py`. | `mutated_exit=0` — the module stays green with the refusal neutered |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-34` | whether neutering the `lease is None` term alone reddens the module, as the DoD's third mutation asserts | From the repository root run `python3 -c "import pathlib;p=pathlib.Path('references/scratch_workspace.py');t=p.read_text();p.write_text(t.replace('lease is None','False',1))" && python3 -m unittest tests.test_scratch_workspace_contract; echo mutated_exit=$?; git checkout -- references/scratch_workspace.py`. | `mutated_exit=0` — the `issues` term short-circuits and the mutation reddens nothing |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-35` | whether removing the `_empty_parent_if_safe` tail call reddens the scratch-workspace module | From the repository root run `python3 -c "import pathlib;p=pathlib.Path('references/scratch_workspace.py');t=p.read_text();p.write_text(t.replace('_empty_parent_if_safe(root)','None',1))" && python3 -m unittest tests.test_scratch_workspace_contract; echo mutated_exit=$?; git checkout -- references/scratch_workspace.py`. | `mutated_exit=0` — the tail call is unguarded within this card's four tests |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-36` | whether deleting the `TMP`/`TEMP` rungs reddens the probe-runner module | From the repository root run `python3 -c "import pathlib;p=pathlib.Path('tools/probe_runner.py');q=chr(34);t=p.read_text();p.write_text(t.replace('os.environ.get('+q+'TMP'+q+')','None',1).replace('os.environ.get('+q+'TEMP'+q+')','None',1))" && python3 -m unittest tests.test_probe_runner; echo mutated_exit=$?; git checkout -- tools/probe_runner.py`. | `mutated_exit=0` — `Ran 135 tests in 95.591s`, `OK`, with both fallback rungs deleted |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-37` | the number of recipes the derived sweep finds against the number frozen in the literal residue | From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_lifecycle_gate_dispatch as T;print('frozen:',len(T.UNRESOLVED_TOOLKIT_RECIPES))"` and re-run the card's own soft-wrap mutation against `outcome-review/SKILL.md`. | `frozen: 10`, and the soft-wrapped recipe is invisible to the derived sweep |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-38` | whether removing `not checked` from the second outcome vocabulary reddens the finding-guard module | From the repository root run `python3 -m unittest tests.test_finding_guard; echo base_exit=$?`, then delete the literal `"not checked"` from the second `## Card verification` outcome vocabulary in `references/finding_guard.py`, re-run the same command and read the status, then restore with `git checkout -- references/finding_guard.py`. | `base_exit=0` and the same status after the deletion — the abstaining rows are silently dropped |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-39` | the installed skill count against the number the two entry files publish | From the repository root run `python3 -c "import glob,re,pathlib;print('installed',len(glob.glob('*/SKILL.md')));print({p:(re.findall(r'\d+-skill',pathlib.Path(p).read_text()),re.findall(r'\d+ discovered skills',pathlib.Path(p).read_text())) for p in ('CLAUDE.md','AGENTS.md')})"`. | `installed 30` against `{'CLAUDE.md': (['29-skill'], ['30 discovered skills']), 'AGENTS.md': (['29-skill'], [])}` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-40` | what the cited line of the runtime adapter actually says | From the repository root run `awk 'NR==51' references/runtime-execution.md` and `grep -n 'off-scale' references/runtime-execution.md`. | line 51 is durable-projection prose; the off-scale branch is at lines 465-467 |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-41` | whether dropping a marker from `has_answer_surface`'s tuple reddens the guide-me module | From the repository root run `python3 -m unittest tests.test_guide_me_contract; echo base_exit=$?`, then remove one marker from `has_answer_surface`'s marker tuple in `tests/test_guide_me_contract.py`, re-run the same command and read the status, then restore with `git checkout -- tests/test_guide_me_contract.py`. | `base_exit=0` and the same status after a marker is removed — the conjunction absorbs it |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-42` | whether a severity spelling outside the hardcoded tuple is visible to the boundary reader | From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');import tests.test_tests_review_contract as T;print(T.SEVERITY_SPELLINGS)"` and re-run the module with a `blocker` row substituted into the mapping fixture. | `('critical', 'medium', 'low')` — a `blocker` row produces no boundary defect |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-43` | whether a lane synonym on the reserving line itself is reported | From the repository root run `python3 -m unittest tests.test_tests_review_contract; echo base_exit=$?`, then append a `tier`-as-lane synonym to the reserving line in `tests-review/SKILL.md`, re-run the same command and read the status, then restore with `git checkout -- tests-review/SKILL.md`. | `base_exit=0` and the same status with the synonym on the reserving line |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-44` | the number of `unavailable` cells in the implementation report's `## Card readings` table | From the repository root run `python3 -c "import pathlib;t=pathlib.Path('docs/impl-guides/merged-review-v5-impl-report-20260903-1300.md').read_text();i=t.index('## Card readings');s=t[i:t.index(chr(10)+'## ',i+5)];print(sum(1 for l in s.splitlines() if l.startswith(chr(124)+' IMPL-') and 'unavailable' in l))"`. | `1` against a stated three |

Here the Observable is each finding's own symptom — what the row reports broke or was never measured — not the originating card's Definition of Done, which `## Card verification` already covers. Every `Read how` cell above names an exact command as written, runnable from the repository root of this toolkit with the ambient `PYTHONPATH` left intact; where a reading depends on a mutation, the same cell carries the byte-exact mutation and the restoration, so no surrounding prose supplies any part of it.

---

## Recommendation

❌ **Blocked** — three gates stop this delivery, and each names an artifact rather than a judgement.

1. **Global-check gate.** The repository's own published release gate is red at the delivered commit,
   with a regression this round introduced: `python3 -m coverage report --include='references/finding_guard.py'
   --fail-under=91` reports 90% and exits **2** at `16aa807`, against 92% and exit 0 at the round's
   declared base `4836089`; and `tests.test_project_context_contract` fails with `AssertionError: 60654
   not less than 60292` from growth in three shared references while `learn-project/SKILL.md` is
   byte-identical. `IV-03` and `IV-04` carry them. No further work should land on this tree until the
   published gate is green or the two floors are re-derived with a recorded decision.
2. **Lineage gate.** The round executed the older of two committed merged-review-v5 guides.
   `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md` was committed after the `-1818`
   guide this verification measures, carries 76 cards to its 75, and its extra card `IMPL-86` is the
   only `critical / not attempted` row in the entire open set. Which guide is the head of this lineage
   is an operator decision, not a discovery this skill may make: `IV-02` states it.
3. **Scope gate.** The delivered tree is three commits past the implementation report's declared result
   commit `bd6263d`, and one of those commits ships production code and tests for two findings that
   carry no card, no guide, no implementation report and no decision row. `IV-01` states it; the
   `landed` closure word already exists for that shape and this same round used it once.

**What is not blocked, and should run in this order once the operator answers the lineage question.**
The measurement itself is complete: 75 of 75 cards walked, 58 `verified`, 17 `partial`, 0 `failed`,
0 `blocked`, 0 abstentions. The dirty cards stay on this guide and are repaired before any replan, per
`references/review-lifecycle.md`:

```text
/start-impl docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md IMPL-9,IMPL-12,IMPL-81,IMPL-19,IMPL-22,IMPL-23,IMPL-26,IMPL-29,IMPL-30,IMPL-41,IMPL-42,IMPL-45,IMPL-50,IMPL-61,IMPL-72,IMPL-74,IMPL-75 docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md
```

and only after that repair round closes, the emitted target IV lineage replans through:

```text
/impl-guide docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md low
```

Neither command should be run while gate 1 is red: a repair wave measured against a red release gate
cannot tell its own regressions from the ones it inherited, which is how both regressions above shipped.

## Suggested CLAUDE.md Updates

These are **proposed and deliberately not applied**. This round's commit is the verification report
alone, and applying them would stage unrelated work against the repository's own convention. Each is
also carried as a finding, so nothing depends on this section being acted on.

### Known Issues

- **ADD** — the published `references/finding_guard.py` coverage floor is red at `12.0.1`: 90% against
  `--fail-under=91`, exit 2, regressed from 92% at `4836089` by the 236 lines `IMPL-41` and `IMPL-43`
  added. `IV-03`.
- **ADD** — `tests.test_project_context_contract` is red: `invocation_bytes("learn-project")` is 60,654 B
  against a 60,292 B assertion, from growth in three shared references, not in the skill itself. `IV-04`.
- **ADD** — `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-86` is critical and
  unattempted; two committed half-megabyte guides exist for one body of work and the newer is unexecuted.
  `IV-02`.

### Pattern Clarifications

- `## Quality gates` — line 307's `SKILL.md` target of 33,000 bytes is stale; `TARGET_BYTES` is 37,000
  and four skills sit at or above the published figure. `IMPL-28` authored the paragraph and `IMPL-45`,
  `IMPL-56`, `IMPL-59` and `IMPL-74` forced the raise. `IV-08`.
- `## Current state` — the context paragraph states both ceilings were *lowered* to 124,000 and 137,000;
  the fixture carries 214,000 and 255,000 and the live maxima exceed the published figures. `IMPL-13`,
  `IMPL-52`, `IMPL-72`. `IV-09`.
- Line 5 — "a 29-skill, review-driven toolkit" contradicts line 440's "30 discovered skills";
  `AGENTS.md:3` agrees with the wrong half. `IMPL-66` installed the 30th. `IV-39`.
- The off-scale-effort bullet cites `references/runtime-execution.md:51`, which is durable-projection
  prose; the branch is at lines 465-467 and the file grew 45% this round. `IV-40`.

### New Patterns to Document

- **A number published in more than one hand-maintained copy needs a reader, not a convention.** Three
  constants drifted in one round — the payload target, the context ceilings and the skill count — each
  across two or three files, each with no test reading any published copy. The repository already has the
  instrument (`tests/test_version_consistency.py` sweeps the three gate documents) and did not point it at
  these three.
- **A gate obligation written as prose is not a gate.** `start-impl/SKILL.md` says missing worker terminal
  receipts stop the wave; roughly 38 waves ran with zero receipts and none stopped. An obligation whose
  reader does not run is worse than none, because it reads as evidence to the next reviewer.

## Suggested Memory Updates

- **Verification preference, measured this round:** the whole-tree gate reading belongs to the
  implementation *report*, not to a card inside the guide. `IMPL-66` DoD item 9 carried it, the deviation
  list deferred it, and nobody discharged it — which is how two regressions in unowned modules shipped.
  A card can be deferred; a report precondition cannot.
- **Anti-pattern, measured three times in one round:** an assertion that searches a whole document for a
  bare substring cannot localise, and its author will not notice. `229` matched inside an arithmetic
  expression, `25` matched inside `255`, and `skipped` matched inside a rationale clause — three separate
  cards, three green tests that cannot be turned red. Slice the stating sentence first, then assert inside it.

## Handoff
- Source: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`, `docs/impl-guides/merged-review-v5-impl-report-20260903-1300.md`, `none`
- Scope: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-8`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-9`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-10`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-11`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-12`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-13`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-80`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-81`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-82`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-83`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-85`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-14`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-15`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-16`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-17`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-18`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-84`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-19`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-20`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-21`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-22`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-23`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-24`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-25`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-26`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-27`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-28`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-29`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-30`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-31`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-32`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-33`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-34`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-35`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-36`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-37`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-38`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-39`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-40`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-41`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-42`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-43`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-44`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-45`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-46`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-47`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-48`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-49`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-50`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-51`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-52`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-53`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-54`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-55`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-56`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-57`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-58`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-59`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-60`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-61`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-62`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-63`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-64`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-65`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-72`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-73`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-74`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-75`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-76`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-66`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-67`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-68`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-69`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-70`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-71`, IV-01, IV-02, IV-03, IV-04, IV-05, IV-06, IV-07, IV-08, IV-09, IV-10, IV-11, IV-12, IV-13, IV-14, IV-15, IV-16, IV-17, IV-18, IV-19, IV-20, IV-21, IV-22, IV-23, IV-24, IV-25, IV-26, IV-27, IV-28, IV-29, IV-30, IV-31, IV-32, IV-33, IV-34, IV-35, IV-36, IV-37, IV-38, IV-39, IV-40, IV-41, IV-42, IV-43, IV-44
- State: `blocked`
- Evidence: verified commit `16aa807d5b5ece70ec951d9e2f4432cb3509c095`, at which all 75 cards were measured; strongest independent test
  command `python3 tools/concurrent_test_run.py` → `Ran 2392 tests in 256.6s across 51 modules (2 failed)`,
  taken with this report's inputs on an idle host, together with `python3 references/finding_guard.py check
  --root . --base HEAD` → `ok (899 findings, 889 cards, 188 open); 834 artifacts in scope, 834 Git-visible,
  0 changed since the base`, exit 0
- Next: answer the lineage gate first — decide whether
  `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md` is the head of this lineage and whether
  `#IMPL-86` is executed or explicitly rejected — then repair the dirty set with
  `/start-impl docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md IMPL-9,IMPL-12,IMPL-81,IMPL-19,IMPL-22,IMPL-23,IMPL-26,IMPL-29,IMPL-30,IMPL-41,IMPL-42,IMPL-45,IMPL-50,IMPL-61,IMPL-72,IMPL-74,IMPL-75 docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md`, and only after that round closes, replan the emitted target
  IV lineage with `/impl-guide docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md low`
