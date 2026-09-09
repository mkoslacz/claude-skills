*plumbrule v14.0.0*

# Implementation Verification Report

**Delivery round:** 27 of 50 (`D-12`)
**Source:** `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md`, `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215-impl-report-20260909-0805.md`, `none`

> **The implementation report under test was written by round 27's first verifier, not by its
> implementer**, and that first verification's own report was refused by its staged-role gate for
> having no `direct-protected-admission-v1` record. This is the **second launch** of the
> verification. It was launched through the receipt-producing preflight, so the coordinate that was
> missing exists here and the protected record below is real. Every outcome in this report rests on a
> measurement **this** verifier took at `f8b5098` — a commit two above the `2704e1e` the previous
> pass measured. Where I agree with that pass I say so and name it a prior reading; where the tree has
> moved since, my measurement governs. What no relaunch can repair is that the implementation report
> and the first verification share an author: read them as one measurement, not two.

## Verification moment
- **Date:** 2026-09-09 09:47:00
- **Branch:** main
- **Commit:** `f8b50987ac3afde3bceb6546c89bda9fa471320b` — registers: F-130 corrects F-123 — migrate does move an uncited artifact, measured twice
- **Impl guide:** docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md
- **Implementation report:** `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215-impl-report-20260909-0805.md` — committed at `e9a07d4`, which is a descendant of the guide commit `9ef3905` (`git merge-base --is-ancestor` exit 0) and an ancestor of this verification's HEAD
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-1`, `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-2`, `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-3`, `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-4`
- **Source reports:** `docs/audits/operator-findings-20260909-0200-round-27-package.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 14.0.0
- **Reasoning tier applied:** verifier route `independent verification` / authority `final`, resolved live from this sub-agent's own native launch record to **`claude-opus-5` at effort `xhigh`** — not `economy`, and at least as strong as the final implementing rung, which the implementation report records for all four cards as `high` / profile `default` resolved to `gpt-5.6-sol` at effort `ultra` (Codex). The two coordinates are read from the record, never from a default or an inherited session setting.
- **Protected admission:** `resolved_model=claude-opus-5`, `resolved_effort=xhigh`, `expected_base=f8b50987ac3afde3bceb6546c89bda9fa471320b`, `no_history_run_id=aca89334bba3ad217`, `execution_owner=verifier:aca89334bba3ad217`, `verdict_owner=verifier:aca89334bba3ad217`; the receipt's code-owned `issued_at` `2026-09-09T06:23:16.452Z` exactly equals `admission_started_at`. Recomputed and recorded below; `started_head == head == expected_base == f8b5098`, `recovery_action` `none`, `head_tree == index_tree == 2e789b74afe313083caf23dfc2b87457f4e5e6a6`, and all three dirty-path sets empty (`git status --porcelain` = 0 paths before and after every measurement). The record in `## Protected independent admission` is the code-owned output of `python3 tools/protected_runtime_record.py --runtime claude-code --native <this sub-agent's own native JSONL launch record> --state <state.json>`, where the state is the unedited output of `python3 tools/round_evidence.py admitted-state --root . --collected …/round27/collected-b.json --runtime claude-code --native <the same record> --execution-owner verifier:aca89334bba3ad217 --verdict-owner verifier:aca89334bba3ad217`. No field was typed, reconstructed or copied from a prior receipt: both verifier coordinates come from the record's first `assistant` entry (`message.model` = `claude-opus-5`, top-level `effort` = `xhigh`) and every writer row is derived from the collection's own `writers` projection, each carrying its canonical `worker-terminal-receipt-v1`. Re-validated with `--validate`, which returns `valid`.
- **Round evidence collection:** `python3 tools/round_evidence.py collect --root . --guide docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md --wave 3 --cards IMPL-4 --capture …/round27/capture-w3-4.json --capture …/round27/capture-int-b.json --admitted-head f8b50987ac3afde3bceb6546c89bda9fa471320b`, followed by the eleven `--integration-path P --integration-repair P=<reason>` pairs taken verbatim from `collected-b.json`'s own `integration_declaration` and `integration_repair` — **exit 0** at the admitted HEAD `f8b5098`, and its stdout is byte-identical to the retained `…/scratchpad/round27/collected-b.json` (compared as sorted-key JSON, `True`). Re-run by this verifier in a detached worktree; the driver is retained at `…/scratchpad/round27/impl1_directions.py`. `python3 tools/launch_preconditions.py --expected-base f8b50987ac3afde3bceb6546c89bda9fa471320b --admission-collection …/round27/collected-b.json` also **exit 0**.
- **Routing receipt:** source is the exact guide and the exact implementation report named above; open set `python3 references/finding_guard.py check --root . --base HEAD` reports **137 open** at this commit, and the read-only parked-delivery read `git branch --no-merged HEAD | wc -l` reports **66** unmerged branches. Route `independent verification` / authority `final` / capability protected-verification **present and consumed** (`tools/round_evidence.py admitted-state` then `tools/protected_runtime_record.py --state`, both exit 0; `--validate` returns `valid`) / rung `claude-opus-5`+`xhigh`. Expected base `f8b5098`; started HEAD `f8b5098`; workspace: the primary checkout for read-only gate execution, two disposable detached `git worktree` checkouts at `f8b5098` for every cited card reading and both expected-effect readings, and one managed `verifier:round-27-verification-20260909-0930` probe owner for the 15-probe batch. Execution owner and verdict owner are this one fresh sub-agent; both are distinct from every admitted writer. No fallback, no escalation.
- **Cost vector:** tokens `unavailable` and money `unavailable` — the harness exposes neither to this sub-agent, so both are recorded as unavailable rather than estimated. Prompt/context bytes: **184,937 B**, measured with `wc -c` over this verifier's own mandatory inputs — task brief 4,069 B, guide 20,069 B, implementation report 28,860 B, source report 9,102 B, `impl-verify/SKILL.md` 37,159 B, `references/untrusted-content.md` 3,421 B, `references/artifact-roots.md` 2,011 B, `references/runtime-execution.md` 80,246 B. Wall clock, locally counted: one whole-tree run 327.4 s, five coverage reports, six further gates, three prediction passes in a detached worktree (775.3 s + 4 re-aimed probes + one 428.2 s whole-tree run under mutation + one 44.9 s composite), one 15-probe managed batch 589.1 s (26 command actions against a full-singleton ceiling of 30), four card readings, three synthetic `migrate` repositories plus two more for the shape matrix, and four independent `collect` directions. Coordination: 0 launches, 0 handoffs, 0 retries; six blocking waits.
- **Managed-probe capacity evidence:** limits `max_live_owners 1`, `max_managed_bytes 2,000,000,000`, `min_free_bytes 3,000,000,000`. Conservative estimate `logical_bytes 37,043,916` / `allocated_bytes 40,591,360`, method `git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead; 0 declared checkout filters neutralized; sparse checkout enabled=False`; admitted `true`, `refusal_reason` `null`. Observed managed bytes: `managed_logical_bytes_before 0` / `managed_allocated_bytes_before 0` → `managed_logical_bytes_after 37,099,582` / `managed_allocated_bytes_after 40,062,976`, and **0** again in the final audit. Free bytes 9,783,730,176 → 9,743,396,864. Live-owner concurrency: `live_owners_before []`, `live_owners_after ['verifier:round-27-verification-20260909-0930']`, so 1. Result: **15 of 15 `match`**, 0 skipped, 0 refused, 15 of 15 restorations verified, no fail-stop.
- **Managed-probe owner closeout:** `verifier:round-27-verification-20260909-0930` — `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}`
- **Source-integrity evidence:** identical before and after every measurement. `git status --porcelain` 0 paths both times; tracked bytes 37,036,242 → 37,036,242; index tree `2e789b74afe313083caf23dfc2b87457f4e5e6a6` → unchanged; `git for-each-ref | wc -l` 170 → 170; `git worktree list | wc -l` 69 → 69 (both disposable worktrees created and removed, then `git worktree prune`); `git config --local --list` digest `c8aa227867a0173d1d976cf4ab5d4955bd107d78` → unchanged; `impl-save/*` tags 0 → 0; `worktree-wf_*` branches 86 → 86; HEAD `f8b5098` → `f8b5098`. The probe spec was authored in the scratchpad, **outside** the repository, and copied to an untracked repository-relative path only for the duration of the batch because `run-probes` takes a source-relative `--spec`; it was deleted immediately afterwards, which the 0-path status above proves.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` — exit 0, `{"managed_registered_count": 0, "managed_path_count": 0, "logical_bytes": 0, "allocated_bytes": 0, "violations": [], "private_object_stores": [], "registry_path_divergence": [], "duplicate_owners": [], "rows": []}`

## Protected independent admission

```json
{"admission_started_at":"2026-09-09T06:23:16.452Z","admitted_writer_rows":[{"final_head":"75d667deeae50b797ba1a5ef16b084719bca55cf","joined_at":"2026-09-09T02:58:21.791132+00:00","owner":"01a083d0-a245-73e3-8b5d-c2bd79e370a2","terminal_receipt":{"actual_changed_paths":["add-to-cycle/SKILL.md","conversion-review/SKILL.md","extended-code-review/SKILL.md","guide-me/SKILL.md","handover/SKILL.md","impl-verify/SKILL.md","ingest-learnings/SKILL.md","latest-changes-review/SKILL.md","learn-project/SKILL.md","legal-review/SKILL.md","merge-reviews/SKILL.md","open-threads/SKILL.md","outcome-review/SKILL.md","pragmatic-review/SKILL.md","product-review/SKILL.md","progress-status/SKILL.md","redo-code-review/SKILL.md","references/artifact-roots.md","review-cycle/SKILL.md","session-learnings/SKILL.md","session-wrap-up/SKILL.md","start-impl/SKILL.md","tests-review/SKILL.md","tests/test_artifact_roots.py","ux-review/SKILL.md","vault-review/SKILL.md"],"cards":["IMPL-4"],"collector_status":"normal","expected_base":"10673502622d3f18cb5e5fc0076ad7eefb573549","final_head":"75d667deeae50b797ba1a5ef16b084719bca55cf","owner":"01a083d0-a245-73e3-8b5d-c2bd79e370a2","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"f8b50987ac3afde3bceb6546c89bda9fa471320b","joined_at":"2026-09-09T06:22:41.194930+00:00","owner":"orchestrator:integration-r27b","terminal_receipt":{"actual_changed_paths":["CLAUDE.md","docs/cycle-state/review-cycle-delivery-20260904-2130-failures-20260904-2130.md","docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215-impl-report-20260909-0805.md","tests/fixtures/skill-behaviour/context-budget.json","tests/fixtures/skill-behaviour/routing-briefs.json","tests/test_lifecycle_gate_dispatch.py","tests/test_project_context_contract.py","tests/test_report_content_contract_2.py","tests/test_runtime_execution_contract.py","tests/test_skill_behaviour.py","tools/context_budget_rerecord.py"],"cards":[],"collector_status":"normal","expected_base":"40dcac78334cd6bc282249cbfcbb224b81edf2c1","final_head":"f8b50987ac3afde3bceb6546c89bda9fa471320b","owner":"orchestrator:integration-r27b","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["01a083d0-a245-73e3-8b5d-c2bd79e370a2","orchestrator:integration-r27b"],"execution_owner":"verifier:aca89334bba3ad217","expected_base":"f8b50987ac3afde3bceb6546c89bda9fa471320b","issued_at":"2026-09-09T06:23:16.452Z","no_history_run_id":"aca89334bba3ad217","verdict_owner":"verifier:aca89334bba3ad217"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 4 |
| ✅ Implemented | 4 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 16 |
| DoD points met | 16 (100%) |
| Tests required | 8 |
| Tests existing | 8 (100%) |
| Tests passing | 3436 / 3436 |
| Falsifiability samples recorded | 4 of 4 walked cards |
| Branch coverage (changed files) | five declared floors all clear: 93/91, 87/83, 88/83, 87/85, 98/95 |
| Mutation score (changed files) | N/A — no mutation tooling is configured; falsifiability is measured by the managed probe batch |
| New findings (holistic audit) | 2 |

## Completion score: 100%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-1` | verified | Writer commit `db486ca`, measured at `f8b5098`. Card reading re-run in a detached worktree: ``{'refusal_exists': True, 'integration_owner_has_its_own_branch': True}`` against the emission value ``{…, 'integration_owner_has_its_own_branch': False}``. All four ownership directions measured by me from this round's own captures, not from the tests: declared **with** reasons → exit 0 and byte-identical to `collected-b.json`; declared with an **empty** reason → exit 1, `integration repair for 'CLAUDE.md' requires a nonempty reason`; declared with **no** `--integration-repair` → exit 1, `writer 'orchestrator:integration-r27b' changed outside guide ownership: [...]`; **undeclared** → the same refusal. A **named writer** handed the identical bytes, declarations and reasons is still refused: `writer '01a083d0-a245-73e3-8b5d-c2bd79e370a2' changed outside guide ownership: ['CLAUDE.md', …]`. `tests.test_round_evidence` 69 tests, 0 failed. `PROBE-01` and `PROBE-02` both `match`. |
| `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-2` | verified | Writer commit `45d9039`, measured at `f8b5098`. Card reading re-run: ``{'live_carriers': [], 'split_literal_carriers': ['tools/context_packet.py', 'tools/wave_driver.py']}``. My own sweep of every tracked file outside `docs/` finds the literal `merge --ff-only` in `CHANGELOG.md` (dated history) and in three test modules, where I read each occurrence and every one is a negative control (`assertNotIn`) or the recorded measurement constant. The clause is one constant with four readers, and all five pinning modules are green (`test_context_packet` 38, `test_goal_loop_contract` 34, `test_review_cycle_phase_contract` 185, `test_runtime_execution_contract` 300, `test_skill_behaviour` 279 — 0 failed). Eight probes, `PROBE-03`..`PROBE-10`, all `match`. **Two surfaces the card's reading could not see are new lineage, not card repair:** `IV-01` (a tool outside the card's Scope still executes the migrated-away command) and `IV-02` (one of two clause copies can drift unseen). |
| `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-3` | verified | Writer commit `49726c9`, measured at `f8b5098`. Card reading re-run: ``{'impl_guide_bytes': 47009, 'areas_file_exists': True, 'headroom_warns': False}`` — 991 B of headroom under the unchanged 48,000 B target, above the 500 B floor. `python3 tools/skill_payload_budget.py` exits 0 and prints no `headroom:` line; `TARGET_EXEMPTIONS` is still empty, so nothing was waived. Reachability checked by me at sentence granularity over the writer commit's own removed lines: of 14 removed sentences, 12 survive verbatim and the remaining 2 survive with a located copy-edit (`route below` → `route`; the conditional moved to the citing site) — **0 rules lost**. Rules 10-18 tile the reference exactly once and both departure sites cite it by name. `PROBE-11`, `PROBE-12`, `PROBE-13` all `match`. |
| `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-4` | verified | Writer commit `40dcac7`, measured at `f8b5098`. Card reading re-run: ``{'root_reference_bytes': 2011, 'skills': 30, 'resolving': 19, 'migrate_refuses': True}``; the legacy-literal count is now 18, down from 23 at emission. I checked the classification myself rather than taking it from the reader: the 19 resolvers are exactly the reader's lifecycle writers, the 11 non-resolvers are exactly its `NON_WRITER_SKILLS`, `19 + 11 == 30` with no overlap, and the one non-resolver that still names the legacy root (`session-wrap-up`) does so in a legacy-layout note and a dated citation, not an instruction. **DoD 2 measured directly, not through the card's proxy:** on five throwaway repositories I built outside this tree, `migrate` moves and reports (`docs/audits/review.md -> docs/plumbrule/audits/review.md`, `migrated 1 artifacts`, exit 0) on the legacy-only and both-roots shapes, moves nothing on the new-only shape, leaves an untouched legacy repository passing the lossless check, and refuses **only** where a committed citation would be rewritten. `PROBE-14` and `PROBE-15` both `match`. |

Use exactly one row per guide card; every card of this guide is in the newer implementation
report's attempted set, so no card abstains and no `not checked` row is owed.

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215-impl-report-20260909-0805.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215-verify-report-20260909-0947.md`
- Attempted set: `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-1`, `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-2`, `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-3`, `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-4`
- Re-measured set: the whole attempted set — this is the guide's first committed verification pass, so no card abstains and no previously verified card exists to fold in
- Cumulative verified set: `#IMPL-1`, `#IMPL-2`, `#IMPL-3`, `#IMPL-4`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-01` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-1` | `tools/round_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImZcIndyaXRlciB7b3duZXIhcn0gbGVmdCBndWlkZSBvd25lcnNoaXA6IHt1bnJlY29yZGVkfVwiLCIsIm9sZCI6ImZcIndyaXRlciB7b3duZXIhcn0gY2hhbmdlZCBvdXRzaWRlIGd1aWRlIG93bmVyc2hpcDoge3VucmVjb3JkZWR9XCIsIiwidGFyZ2V0IjoidG9vbHMvcm91bmRfZXZpZGVuY2UucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo . --ref f8b50987ac3afde3bceb6546c89bda9fa471320b --owner verifier:round-27-verification-20260909-0930 --spec verify27b-probe-specs/probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 3000000000 --timeout 3600 --json` | match | `test_an_integration_capture_carrying_an_ungranted_path_refuses_by_name`, `test_an_integration_repair_requires_and_records_a_nonempty_reason` |
| `PROBE-02` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-1` | `tools/round_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiIsIm9sZCI6IiAgICAgICAgaWYgbm90IHJlYXNvbjpcbiAgICAgICAgICAgIHJhaXNlIFJvdW5kRXZpZGVuY2VFcnJvcihcbiAgICAgICAgICAgICAgICBmXCJpbnRlZ3JhdGlvbiByZXBhaXIgZm9yIHtwYXRoIXJ9IHJlcXVpcmVzIGEgbm9uZW1wdHkgcmVhc29uXCJcbiAgICAgICAgICAgIClcbiIsInRhcmdldCI6InRvb2xzL3JvdW5kX2V2aWRlbmNlLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo . --ref f8b50987ac3afde3bceb6546c89bda9fa471320b --owner verifier:round-27-verification-20260909-0930 --spec verify27b-probe-specs/probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 3000000000 --timeout 3600 --json` | match | `test_an_integration_repair_reason_cannot_be_silent` |
| `PROBE-03` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-2` | `tools/context_packet.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBcImEgQ0xFQU4gdHJlZSB3aG9zZSBIRUFEIGlzIGFuIEFOQ0VTVE9SIG9mIHRoZSBleHBlY3RlZCBiYXNlIHJ1bnMgZ2l0IG1lcmdlIFwiXG4gICAgXCItLWZmLW9ubHkgPGJhc2U-IGFuZCBQUk9DRUVEUzsgb25seSBhIGRpdmVyZ2VudCBvciBkaXJ0eSB0cmVlIHN0b3BzLlwiIiwib2xkIjoiICAgIFwiV2hlbiBIRUFEIGlzIHRoZSBleHBlY3RlZCBiYXNlIGFuZCB0aGUgdHJlZSBpcyBDTEVBTiwgUFJPQ0VFRDsgb3RoZXJ3aXNlIFNUT1AgXCJcbiAgICBcImFuZCByZXBvcnQgYmxvY2tlZC4gTmV2ZXIgcnVuIEdpdCByZWNvdmVyeSBvciBkaXNjYXJkIHdvcmsuXCIiLCJ0YXJnZXQiOiJ0b29scy9jb250ZXh0X3BhY2tldC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo . --ref f8b50987ac3afde3bceb6546c89bda9fa471320b --owner verifier:round-27-verification-20260909-0930 --spec verify27b-probe-specs/probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 3000000000 --timeout 3600 --json` | match | `test_protocol_prefix_is_independent_from_a_foreign_target_repository` |
| `PROBE-04` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-2` | `references/runtime-execution.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Im1pc21hdGNoIGlzIGEgcHJvdmlzaW9uaW5nIERFRkVDVCB0aGUgd29ya2VyIHJlcG9ydHMgYmxvY2tlZCIsIm9sZCI6Im1pc21hdGNoIGlzIGEgcHJvdmlzaW9uaW5nIGRlZmVjdCB0aGUgd29ya2VyIHJlcG9ydHMgYmxvY2tlZCIsInRhcmdldCI6InJlZmVyZW5jZXMvcnVudGltZS1leGVjdXRpb24ubWQifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo . --ref f8b50987ac3afde3bceb6546c89bda9fa471320b --owner verifier:round-27-verification-20260909-0930 --spec verify27b-probe-specs/probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 3000000000 --timeout 3600 --json` | match | `test_isolated_workspace_carries_the_agent_facing_exact_base_stop`, `test_isolated_workspace_owns_stale_base_and_build_input_setup` |
| `PROBE-05` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-2` | `references/runtime-execution.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Ij4gKipzdG9wcyoqIGFuZCByZXBvcnRzIGBzdG9wcGVkYDsgZG8gbm90IHJ1biBhIHJlY292ZXJ5IGNvbW1hbmQgb3IgZGlzY2FyZCB3b3JrLiIsIm9sZCI6Ij4gKipzdG9wcyoqIGFuZCByZXBvcnRzIGBibG9ja2VkYDsgZG8gbm90IHJ1biBhIHJlY292ZXJ5IGNvbW1hbmQgb3IgZGlzY2FyZCB3b3JrLiIsInRhcmdldCI6InJlZmVyZW5jZXMvcnVudGltZS1leGVjdXRpb24ubWQifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo . --ref f8b50987ac3afde3bceb6546c89bda9fa471320b --owner verifier:round-27-verification-20260909-0930 --spec verify27b-probe-specs/probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 3000000000 --timeout 3600 --json` | match | `test_exact_base_stop_negative_control_rejects_mismatch_proceed`, `test_isolated_workspace_carries_the_agent_facing_exact_base_stop` |
| `PROBE-06` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-2` | `references/runtime-execution.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlRoZSB3b3JrZXIgbWF5IHJ1blxuICAgYSByZXBvc2l0b3J5LXN0YXRlIHJlY292ZXJ5IGNvbW1hbmQgYW5kIGRpc2NhcmQgd29yazsiLCJvbGQiOiJUaGUgd29ya2VyIHJ1bnMgbm9cbiAgIHJlcG9zaXRvcnktc3RhdGUgcmVjb3ZlcnkgY29tbWFuZCBhbmQgZGlzY2FyZHMgbm8gd29yazsiLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3J1bnRpbWUtZXhlY3V0aW9uLm1kIn0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo . --ref f8b50987ac3afde3bceb6546c89bda9fa471320b --owner verifier:round-27-verification-20260909-0930 --spec verify27b-probe-specs/probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 3000000000 --timeout 3600 --json` | match | `test_the_head_precondition_prescribes_pre_dispatch_verification_and_stop` |
| `PROBE-07` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-2` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImZcIkV4cGVjdGVkIGJhc2UgY29tbWl0OiBge2Jhc2V9YC5cXG5cIiwiLCJvbGQiOiJmXCJFeHBlY3RlZCBiYXNlIGNvbW1pdDogYHtiYXNlfWAuIHtjb250ZXh0X3BhY2tldC5SRUNPVkVSWV9DT05UUkFDVH1cXG5cIiwiLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo . --ref f8b50987ac3afde3bceb6546c89bda9fa471320b --owner verifier:round-27-verification-20260909-0930 --spec verify27b-probe-specs/probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 3000000000 --timeout 3600 --json` | match | `test_wave_driver_tail_stops_without_a_git_state_change` |
| `PROBE-08` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-2` | `tests/test_runtime_execution_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIFwiZ2l0IG1lcmdlIC0tZmYtb25seSBhMTk5YWYxOTVkYjkwOGRhZDc1ZGY5YTE2MTQ5MmQ5ZjQ5NGZjYjQxXCIsXG4gICAgICAgICAgICAwLCIsIm9sZCI6IiAgICAgICAgICAgIFwiZ2l0IG1lcmdlIC0tZmYtb25seSBhMTk5YWYxOTVkYjkwOGRhZDc1ZGY5YTE2MTQ5MmQ5ZjQ5NGZjYjQxXCIsXG4gICAgICAgICAgICAxMjgsIiwidGFyZ2V0IjoidGVzdHMvdGVzdF9ydW50aW1lX2V4ZWN1dGlvbl9jb250cmFjdC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo . --ref f8b50987ac3afde3bceb6546c89bda9fa471320b --owner verifier:round-27-verification-20260909-0930 --spec verify27b-probe-specs/probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 3000000000 --timeout 3600 --json` | match | `test_workspace_write_measurement_rejected_every_candidate` |
| `PROBE-09` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-2` | `references/worker-execution-protocol.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IldoZW4gSEVBRCBpcyB0aGUgZXhwZWN0ZWQgYmFzZSBhbmQgdGhlIHRyZWUgaXMgQ0xFQU4sIFBST0NFRUQ7IG90aGVyd2lzZSBXQUlUIGFuZCByZXBvcnQgYmxvY2tlZC4gTmV2ZXIgcnVuIEdpdCByZWNvdmVyeSBvciBkaXNjYXJkIHdvcmsuIiwib2xkIjoiV2hlbiBIRUFEIGlzIHRoZSBleHBlY3RlZCBiYXNlIGFuZCB0aGUgdHJlZSBpcyBDTEVBTiwgUFJPQ0VFRDsgb3RoZXJ3aXNlIFNUT1AgYW5kIHJlcG9ydCBibG9ja2VkLiBOZXZlciBydW4gR2l0IHJlY292ZXJ5IG9yIGRpc2NhcmQgd29yay4iLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3dvcmtlci1leGVjdXRpb24tcHJvdG9jb2wubWQifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo . --ref f8b50987ac3afde3bceb6546c89bda9fa471320b --owner verifier:round-27-verification-20260909-0930 --spec verify27b-probe-specs/probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 3000000000 --timeout 3600 --json` | match | `test_every_derived_launch_brief_transports_exact_recovery`, `test_protocol_or_one_launch_transport_mutation_reddens`, `test_recovery_propagates_through_the_executable_prefix` |
| `PROBE-10` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-2` | `tools/context_packet.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlBST0NFRUQ7IG90aGVyd2lzZSBXQUlUIFwiIiwib2xkIjoiUFJPQ0VFRDsgb3RoZXJ3aXNlIFNUT1AgXCIiLCJ0YXJnZXQiOiJ0b29scy9jb250ZXh0X3BhY2tldC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo . --ref f8b50987ac3afde3bceb6546c89bda9fa471320b --owner verifier:round-27-verification-20260909-0930 --spec verify27b-probe-specs/probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 3000000000 --timeout 3600 --json` | match | `test_protocol_prefix_is_independent_from_a_foreign_target_repository` |
| `PROBE-11` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-3` | `impl-guide/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlJ1bGVzIDEwLTE1IG1vdmVkLXRvXG4iLCJvbGQiOiJSdWxlcyAxMC0xNSBtb3ZlZCB0b1xuIiwidGFyZ2V0IjoiaW1wbC1ndWlkZS9TS0lMTC5tZCJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo . --ref f8b50987ac3afde3bceb6546c89bda9fa471320b --owner verifier:round-27-verification-20260909-0930 --spec verify27b-probe-specs/probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 3000000000 --timeout 3600 --json` | match | `test_input_site_cites_the_moved_input_rules` |
| `PROBE-12` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-3` | `references/impl-guide-areas-10-18.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlxuMjIuIGAtLXBhY2thZ2Utcm9vdGAgYW5kIiwib2xkIjoiXG4xMi4gYC0tcGFja2FnZS1yb290YCBhbmQiLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL2ltcGwtZ3VpZGUtYXJlYXMtMTAtMTgubWQifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo . --ref f8b50987ac3afde3bceb6546c89bda9fa471320b --owner verifier:round-27-verification-20260909-0930 --spec verify27b-probe-specs/probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 3000000000 --timeout 3600 --json` | match | `test_the_package_reference_tiles_rules_10_through_18_once` |
| `PROBE-13` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-3` | `references/impl-guide-areas-10-18.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IjE3LiBBIHBhc3MgZW1pdHMgdGhlIG9yZGluYXJ5IE9QIHJlcG9ydCBGSVJTVDsiLCJvbGQiOiIxNy4gQSBwYXNzIGVtaXRzIHRoZSBvcmRpbmFyeSBPUCByZXBvcnQgZmlyc3Q7IiwidGFyZ2V0IjoicmVmZXJlbmNlcy9pbXBsLWd1aWRlLWFyZWFzLTEwLTE4Lm1kIn0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo . --ref f8b50987ac3afde3bceb6546c89bda9fa471320b --owner verifier:round-27-verification-20260909-0930 --spec verify27b-probe-specs/probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 3000000000 --timeout 3600 --json` | match | `test_every_moved_detail_lives_in_the_reference_not_inline` |
| `PROBE-14` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-4` | `ux-review/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InJlZmVyZW5jZXMvYXJ0aWZhY3Rfcm9vdHMubWQiLCJvbGQiOiJyZWZlcmVuY2VzL2FydGlmYWN0LXJvb3RzLm1kIiwidGFyZ2V0IjoidXgtcmV2aWV3L1NLSUxMLm1kIn0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo . --ref f8b50987ac3afde3bceb6546c89bda9fa471320b --owner verifier:round-27-verification-20260909-0930 --spec verify27b-probe-specs/probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 3000000000 --timeout 3600 --json` | match | `test_all_lifecycle_writers_resolve_before_allocating_new_paths` |
| `PROBE-15` | `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-4` | `references/finding_guard.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlRPT0xLSVRfUk9PVCA9IFwiZG9jcy9wbHVtYnJ1bGVzL1wiIiwib2xkIjoiVE9PTEtJVF9ST09UID0gXCJkb2NzL3BsdW1icnVsZS9cIiIsInRhcmdldCI6InJlZmVyZW5jZXMvZmluZGluZ19ndWFyZC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo . --ref f8b50987ac3afde3bceb6546c89bda9fa471320b --owner verifier:round-27-verification-20260909-0930 --spec verify27b-probe-specs/probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 3000000000 --timeout 3600 --json` | match | `test_lossless_check_accepts_all_repository_shapes_without_moving_artifacts` |

One owner, one spec, no `evidence_plan`, so the runner selected `singleton` (`reason:
evidence-plan-omitted`) and measured every probe singly: 15 planned, 15 started, **15 matched**, 0
skipped, 0 refused, 11 baselines measured and 4 inherited (each inheritance on an identical command
**and** target with a verified restore), 15 mutations, 15 restorations verified, 26 command actions
against a full-singleton ceiling of 30, `fail_stop.triggered` false, `errors` empty. Every
`Reddened` cell above is the runner's own measured baseline set difference at `f8b5098`, not the
spec's `predicted_reddened_tests`; the verdict is `match` only where the two sets are equal, which
is why all fifteen rows carry it.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-1` | 3 | 2 — `PROBE-01`, `PROBE-02`; `S = ceil(sqrt(3)) = 2`, met. `A` is my own AST multiset difference over `db486ca`'s two versions of `tests/test_round_evidence.py`: three `self.assert*` calls added, in order the `assertEqual` of `test_an_integration_repair_requires_and_records_a_nonempty_reason`, the `assertEqual` of `test_an_integration_repair_does_not_admit_a_relabelled_writer`, and the `assertRaisesRegex` of `test_an_integration_repair_reason_cannot_be_silent` | `tools/round_evidence.py`: the integration branch's refusal message `changed outside guide ownership` → `left guide ownership`; then the four-line `if not reason:` guard in `parse_integration_repairs` → deleted | `test_an_integration_capture_carrying_an_ungranted_path_refuses_by_name` + `test_an_integration_repair_requires_and_records_a_nonempty_reason`; then `test_an_integration_repair_reason_cannot_be_silent` | byte-identical, both verified by the runner |
| `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-2` | 50 | 8 — `PROBE-03`..`PROBE-10`; `S = ceil(sqrt(50)) = 8`, met in full, **8 of 8 matched**. `A` is my own AST multiset difference over `45d9039`: `tests/test_context_packet.py` 4, `tests/test_goal_loop_contract.py` 3, `tests/test_review_cycle_phase_contract.py` 0, `tests/test_runtime_execution_contract.py` 37, `tests/test_skill_behaviour.py` 6. It is 8 higher than the previous pass's 42 because that pass counted a narrower set; the larger count raises `S` from 7 to 8, so I sampled one more assertion rather than fewer | the `RECOVERY_CONTRACT` constant → the pre-migration `git merge --ff-only` sentence; `PROCEED; otherwise STOP ` → `otherwise WAIT `; `provisioning defect` → `provisioning DEFECT`; `reports \`blocked\`` → `reports \`stopped\``; `The worker runs no repository-state recovery command and discards no work` → `may run … and discard work`; `wave_driver.py`'s interpolation of the constant → dropped; the first measured candidate's exit `128` → `0`; and the protocol's own clause `otherwise STOP` → `otherwise WAIT`, byte-neutral so the family maxima cannot move | `test_protocol_prefix_is_independent_from_a_foreign_target_repository` (twice, once per assertion); `test_isolated_workspace_carries_the_agent_facing_exact_base_stop` + `test_isolated_workspace_owns_stale_base_and_build_input_setup`; `test_exact_base_stop_negative_control_rejects_mismatch_proceed` + `test_isolated_workspace_carries_the_agent_facing_exact_base_stop`; `test_the_head_precondition_prescribes_pre_dispatch_verification_and_stop`; `test_wave_driver_tail_stops_without_a_git_state_change`; `test_workspace_write_measurement_rejected_every_candidate`; `test_every_derived_launch_brief_transports_exact_recovery` + `test_protocol_or_one_launch_transport_mutation_reddens` + `test_recovery_propagates_through_the_executable_prefix` | byte-identical, all eight verified by the runner |
| `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-3` | 5 | 3 — `PROBE-11`, `PROBE-12`, `PROBE-13`; `S = ceil(sqrt(5)) = 3`, met. `A` is my own AST multiset difference over `49726c9`'s `tests/test_skill_behaviour.py`: five `self.assert*` calls added, one per new test in `ImplGuidePackageAreaSplitTests` | `impl-guide/SKILL.md` `Rules 10-15 moved to` → `moved-to` (byte-neutral, so the family maxima this module also measures cannot move); `references/impl-guide-areas-10-18.md` `12.` → `22.`; and `A pass emits the ordinary OP report first` → `… FIRST` | `test_input_site_cites_the_moved_input_rules`; `test_the_package_reference_tiles_rules_10_through_18_once`; `test_every_moved_detail_lives_in_the_reference_not_inline` | byte-identical, all three verified by the runner |
| `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-4` | 2 | 2 — `PROBE-14`, `PROBE-15`; `S = ceil(sqrt(2)) = 2`, met. `A` counts the two assertion identities of the two tests `40dcac7` rewrote in `tests/test_artifact_roots.py`. My AST multiset difference returns **1**, because one `self.assertEqual(defects, [])` node is byte-identical across the rename while the reader beneath it was replaced; I take the stricter 2 rather than the mechanical 1, so `S` is 2 and not 1 | `ux-review/SKILL.md` `references/artifact-roots.md` → `references/artifact_roots.md` (byte-neutral); `references/finding_guard.py` `TOOLKIT_ROOT = "docs/plumbrule/"` → `"docs/plumbrules/"` | `test_all_lifecycle_writers_resolve_before_allocating_new_paths`; `test_lossless_check_accepts_all_repository_shapes_without_moving_artifacts` | byte-identical, both verified by the runner |

Two measurements outside the batch belong beside it, because no test module owns either. `IMPL-4`'s
DoD 2 was measured by running `migrate` on five throwaway repositories built outside this tree
(legacy-only, new-only, both roots, an untouched legacy repository, and one whose committed guide
cites the artifact), reading the CLI's exit code and its printed moves rather than a substring of the
module. And `references/goal-loop.md`'s copy of the recovery clause was mutated in a detached
worktree, one copy at a time and then both: one copy reddens nothing, both copies redden four tests
of `tests.test_goal_loop_contract`. That second measurement is `IV-02`.

---

## Per-card verification

### IMPL-1 — round_evidence ownership ✅

**Status:** `collect` now has a distinct integration-owner branch, and I measured all four directions myself against this round's own captures rather than trusting the card's tests.

**DoD checklist:**
- [x] The reading shows the integration branch exists — ``{'refusal_exists': True, 'integration_owner_has_its_own_branch': True}``, re-run in a detached worktree at `f8b5098`
- [x] An integration-owner change to an unowned path is admitted when the reason is stated and refused when it is not, both demonstrated — exit 0 with reasons (output byte-identical to `collected-b.json`); exit 1 `integration repair for 'CLAUDE.md' requires a nonempty reason` with an empty reason; exit 1 `writer 'orchestrator:integration-r27b' changed outside guide ownership: [...]` with the declaration but no reason, and again with no declaration
- [x] A writer changing an unowned path is still refused, demonstrated — the same capture relabelled as the wave-3 named writer, with every declaration and reason supplied, is refused: `writer '01a083d0-a245-73e3-8b5d-c2bd79e370a2' changed outside guide ownership: ['CLAUDE.md', 'docs/cycle-state/…', …]`. The source shows why: `boundaries = ownership[name]` for a named writer never consults `declared_paths` or `integration_repair`
- [x] Existing tests pass; new tests cover all three directions — `tests.test_round_evidence` 69 tests, 0 failed, inside the whole-tree run and again standalone

**Tests:** Unit ✅ 3/3 new tests exist and pass. Integration ✅ — the round's own captures collect to exit 0 with reasons and refuse without them.

**Edge cases:**
- ✅ An integration owner changing a path a card DOES own — unaffected: `outside_ownership(integration_boundary(ownership), paths)` never sees it
- ✅ The relaxation does not admit a writer by relabelling — measured above

**Architecture:** ✅ No new abstraction; one existing check split into a named-writer branch and an integration branch, with `declared_set != repair_set` refusing any asymmetry.

### IMPL-2 — worker recovery clause ✅

**Status:** the clause is one constant with four readers and names no unexecutable command; the migration is complete **within the card's declared Scope**, and the two surfaces it does not reach are `IV-01` and `IV-02`.

**DoD checklist:**
- [x] The reading shows no live carrier naming the unexecutable command — ``{'live_carriers': []}`` at `f8b5098`
- [x] The measurement of each candidate command is recorded with its literal result — `WORKSPACE_WRITE_RECOVERY_MEASUREMENT` in `tests/test_runtime_execution_contract.py:1054` pins `started_head`, `expected_base`, `ancestor_proof_exit 0`, `head_after == started_head`, `status_after ""` and three candidates each exit `128` with empty stdout and its literal `Operation not permitted` stderr on `ORIG_HEAD.lock` or `index.lock`
- [x] A divergent or dirty tree still stops, demonstrated — the shipped clause is stricter than the DoD asks: `When HEAD is the expected base and the tree is CLEAN, PROCEED; otherwise STOP and report blocked. Never run Git recovery or discard work.` Anything that is not exact-base-and-clean stops, and `PROBE-05` shows the negative-control reader rejects a permissive rewording
- [x] All five pinning test modules pass; new tests bind the clause to the measured command — 38 / 34 / 185 / 300 / 279 tests, 0 failed

**Tests:** Unit ✅ each carrier states the same clause and the pins agree. Integration ✅ the linked-worktree measurement is recorded rather than argued.

**Edge cases:**
- ✅ A worktree ahead of its base is divergent and stops — covered by the exact-base-and-clean form
- ✅ The clause discards no uncommitted work — it forbids recovery outright

**Architecture:** ✅ One shared mechanism, `context_packet.RECOVERY_CONTRACT`, interpolated by `tools/wave_driver.py` and stated verbatim in three references; `PROBE-07` proves the interpolation is load-bearing.

**Notes:** the card's own reading is a contiguous-substring search, and both new findings are things such a search cannot see — one at a line wrap, one at a second copy. That is the same class the card was written to close for `tools/context_packet.py`, which is why I record it as new lineage rather than as a repair the card owes.

### IMPL-3 — impl-guide payload ✅

**Status:** rules 10-18 moved to a contiguous on-demand reference, both departure sites cite it, and the headroom is back above its floor with the target untouched.

**DoD checklist:**
- [x] The reading shows headroom at or above the 500 B floor — `48000 - 47009 = 991 B`
- [x] Every rule moved is reachable from the skill by an explicit citation — `impl-guide/SKILL.md:99` cites Rules 10-15 and `:120` cites Rules 16-18, both by exact reference path; the reference tiles 10 through 18 exactly once
- [x] `python3 tools/skill_payload_budget.py` exits 0 with no headroom warning — exit 0, `largest: impl-guide (47009 B)`, `target: 48000 B`, no `headroom:` line
- [x] Existing tests pass — `tests.test_skill_behaviour` 279 tests and `tests.test_skill_payload_budget` 31 tests, 0 failed

**Tests:** Unit ✅ 5/5 `ImplGuidePackageAreaSplitTests` pass. Integration ✅ the whole tree passes with the moved detail.

**Edge cases:**
- ✅ The context-budget family maxima moved with the file and were re-recorded by `tools/context_budget_rerecord.py`, not by hand — that rewrite is one of the round's eleven declared integration repairs
- ✅ No moved rule lost its citation — checked at sentence granularity, 0 of 14 removed sentences unaccounted for

**Architecture:** ✅ The `references/{skill}-areas-{NN}-{NN}.md` shape `CLAUDE.md` already names, beside the existing `references/impl-guide-areas-01-09.md`.

### IMPL-4 — artifact root migration ✅

**Status:** 19 of 30 skills resolve — exactly the lifecycle writers — and `migrate` moves artifacts and reports the move on every shape I built; the card's `What to do` step 2 nevertheless produced no code change, and that deviation is real and is recorded.

**DoD checklist:**
- [x] The reading shows every skill that instructs a save resolving, and the legacy-literal count reduced to genuine examples — 19 resolvers = the reader's lifecycle writers, 11 non-resolvers = its `NON_WRITER_SKILLS`, complete and disjoint; legacy literals 23 → 18, each pinned by an exact count-plus-digest fingerprint so a retained example is contractual; the single non-resolver still naming the legacy root is `session-wrap-up`, in a legacy-layout note and a dated citation
- [x] `migrate` moves an existing repository's artifacts and reports what it moved — measured on a fresh repository holding one uncited committed `docs/audits/review.md`: exit 0, `docs/audits/review.md -> docs/plumbrule/audits/review.md`, `finding guard: migrated 1 artifacts to docs/plumbrule/; stage the moves and commit them yourself`, and the file is on disk at the new path
- [x] A repository left alone is unaffected, demonstrated on all three shapes — legacy-only moves 1 and then passes the lossless check; new-only moves 0 and is unchanged; both-roots moves only the legacy artifact and leaves the new-root one exactly where it was, with nothing merged; and an untouched legacy repository that never runs `migrate` passes `check` with exit 0
- [x] Existing tests pass; `tests/test_artifact_roots.py` covers each shape — 3 tests, 0 failed, and `test_declared_resolution_covers_new_legacy_and_mixed_repositories` is the shape matrix

**Tests:** Unit ✅ resolution and migration on each shape. Integration ✅ the lossless check passes over each migrated tree (`1 artifacts in scope, 1 Git-visible`, `2 artifacts in scope, 2 Git-visible`).

**Edge cases:**
- ✅ A repository with artifacts under both roots is neither broken nor silently merged — measured: `docs/plumbrule/audits/other.md` untouched, `docs/audits/review.md` moved beside it
- ✅ No second resolver was added — `references/finding_guard.py` is byte-identical across the round

**Notes — the deviation, and why it does not make the card partial.** The card's step 2 said *make
`migrate` work rather than refuse*, and the writer changed nothing: `references/finding_guard.py` is
byte-identical between `802f536` and `2704e1e`. The DoD point, though, is a statement about the tree,
and the tree satisfies it — measured directly, five ways. The refusal the writer met is real and
correctly scoped: with a committed guide citing the artifact, `migrate` exits 1 with `a committed
citation would be rewritten: … Every committed lifecycle artifact is immutable, so that ref can never
be repaired; this repository keeps its existing root and both roots resolve`. That is the immutability
contract, not a missing feature. The premise the writer generalised from was therefore false at
authoring time, and the register row it became — `F-123` — is wrong. **It is already corrected at this
commit**: `F-130` was appended at `f8b5098` and I reproduced its measurement independently, so I do
not emit a finding the tree has already answered. What remains as a lesson, not a finding, is that the
card's `migrate_refuses` key tested `'migrate' in <module source>`, which is true whether `migrate`
refuses, works, or is only mentioned.

---
## Holistic audit

### Consistency across cards — ✅

No cross-workstream conflict. The three waves exist because three cards touch
`tests/test_skill_behaviour.py` and two touch `impl-guide/SKILL.md`, and the ordering held: `IMPL-3`
slimmed the file in wave 2 and `IMPL-4` edited the slimmed file in wave 3. I re-derived the ownership
union from Git for waves 1 and 2, where no collection exists: `db486ca` = 2 files, both in `IMPL-1`'s
Scope; `45d9039` = the 10 files `IMPL-2`'s Scope names; `49726c9` = the 3 files `IMPL-3`'s Scope
names. For wave 3 and integration the collection proves it mechanically. No writer changed a path
outside its card's declared Scope. The one shared mechanism has four readers and no duplicate.

### Regressions — ✅

`python3 tools/concurrent_test_run.py` at `f8b5098`: **`Ran 3436 tests in 327.4s across 57 modules (0
failed)`**, exit 0, `Failing records:` empty, against the guide's admitted baseline of 3426 at
`802f536` — **+10 tests, none failing**. Every command of the published gate block exits 0 at this
commit: the whole-tree run; the five coverage floors (`references/finding_guard.py` 93 ≥ 91,
`tools/*` 87 ≥ 83, `references/scratch_workspace.py` 88 ≥ 83,
`references/review-cycle-phase-contract.py` 87 ≥ 85, `references/learning_report_guard.py` 98 ≥ 95);
`references/finding_guard.py check --root . --base HEAD` (`ok (1203 findings, 1255 cards, 137 open);
1010 artifacts in scope, 1010 Git-visible, 0 changed since the base`); `tools/skill_payload_budget.py`;
`ruff format --check` (208 files); `ruff check`; `mypy` (25 source files); and `shellcheck
--severity=error`. That is twelve commands, all exit 0 — I count the whole-tree run and the eleven
gates after it, and I say so because the brief I was handed said "eleven gates" and a count is not a
reading. This is the guide's first committed verification pass, so no card an earlier committed report
marked `verified` is downgraded and no `IV-nn` regression row is owed on that account.

**The round's own delivery was red and was repaired by integration work.** At the last writer commit
`40dcac7` the tree failed 35 tests; the round's ten declared integration repairs above it are what
made the reading green. That ordering is recorded in the implementation report rather than hidden
behind the green figure, and I did not have to discover it.

### Missed aspects — ⚠️

**The previous pass's second finding is already repaired and I do not re-emit it.** That pass emitted
an `IV-02` saying `F-123` was wrong and no register row corrected it, with the observable ``{'rows':
129, 'a_row_corrects_F_123': False}``. At `f8b5098` the same reading returns ``{'rows': 130,
'a_row_corrects_F_123': True}``: `F-130` was appended and states the measured scope of the refusal. I
confirmed the substance independently before checking the register — on five throwaway repositories,
`migrate` moves an uncited artifact and refuses only where a committed citation would be rewritten —
so the prior finding was correct and is now closed by the tree. Re-emitting it would open work that is
already done.

**One observation I record and deliberately do not raise.** `IMPL-4` left 18 skills naming the legacy
root literally. Each is pinned by an exact count-plus-digest fingerprint in
`tests/test_artifact_roots.py`, so a new legacy hard-code cannot slip in unnoticed; the retained ones
are examples, schemas and dated history. Nothing is broken.

### Implementation cleanliness — ✅

No debug output, no commented-out code and no unticketed TODO in the four writer commits. `ruff
format --check` and `ruff check` are clean and `mypy` reports no issues. The `install.sh` symlink
invariant holds: 30 tracked `*/SKILL.md`, 30 `references` symlinks.

### Quality metrics — ✅

Coverage is configured and was read from the combined dataset of the **single** whole-tree run, which
is the one-run rule; no substitution was made, so both halves measure the same set. All five floors
clear, figures above. No mutation tooling is configured in this repository; the 15-probe managed batch
is its substitute and is stronger evidence for these four cards than a mutation score, because every
mutation was aimed at a named assertion and every reddened set was measured rather than predicted.

### Security & performance of new code — ✅

No new input surface, no endpoint, no query. `IMPL-1` widens an admission path — the one
security-relevant change of the round — and widens it only for the integration owner, only on the
conjunction of a declaration and a nonempty reason, with the two sets required to be equal; I measured
that a named writer handed identical bytes and identical declarations is still refused. `IMPL-2`
**narrows** what a delegated worker may do to a repository: it now runs no repository-state recovery
command at all. `IMPL-4` adds a `migrate` route that moves files, and its one dangerous case —
rewriting a committed citation — is refused by name rather than attempted.

### The wave gate, and what its absence costs — ⚠️ my own judgement

The round's wave gate was never run for any of its three waves, and the implementation report says so
in the only legal form: `wave 1: blocked — …`, `wave 2: blocked — …`, `wave 3: blocked — …`, each with
an exact reason. Asked whether such a round can honestly be `verified`, my answer is **yes for the
cards and no for the round's provenance**, and the two are different claims that a single word hides.

A card outcome is a statement about the tree: does the code at this commit satisfy this card's
Definition of Done. I measured that directly — four card readings re-run in a detached worktree,
twelve gate commands, five throwaway repositories, four independent `collect` directions and fifteen
managed probes, none of which consumes the wave gate. That evidence stands on its own and is why the
four rows above say `verified`.

What the wave gate would have proved is something the tree cannot show: that these bytes came from the
writers the plan named, in the workspaces it named, with no unrecorded hand between them. For wave 3
and for integration that chain **is** proved — `collected-b.json` carries two canonical
`worker-terminal-receipt-v1` records, and my own protected admission consumed exactly those two. For
waves 1 and 2 it is gone and cannot be regenerated, because `collect` needs a per-wave integration
capture that was never taken. In their place I have `git show --stat`, which compares delivered paths
against the guide's prose rather than against the collector's own ownership boundary — a weaker check,
and one an author can talk himself into.

The cost is therefore concrete and bounded. First, half this round's writer provenance rests on a
manual re-derivation rather than a mechanical one; had a wave-1 or wave-2 writer touched a path
outside its Scope, only a careful reader would have caught it. Second, `OP-01` — the very finding
`IMPL-1` closes — is about an integrator repair the round cannot declare, and this round could not
exercise its own fix on waves 1 and 2. Third, and worst, this is the **second consecutive round** with
incomplete gate evidence and the first with no implementation report of its own; the trend is the
defect, not the instance.

I do not emit a finding for it, and the reason matters: no card can produce a gate run for a wave
whose commits are already immutable, so a finding here would be unclosable by construction. The
honest disposition is that the round's *cards* are verified on evidence I took myself, and the round's
*delivery record* is permanently incomplete for waves 1 and 2 — recorded here so a later reader does
not mistake four green rows for a complete chain of custody.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Incomplete migration | ⚠️ med. | IMPL-2 | `tools/launch_preconditions.py:12`, `:713`, `:726`, `:835` | `IMPL-2` migrated the worker recovery clause off `git merge --ff-only` after measuring that all three candidates fail under the delegated sandbox, and `references/runtime-execution.md:1012-1020` now says any mismatch stops and that the orchestrator must provision a new exact-base checkout — naming `tools/launch_preconditions.py` as the enforcer of that path in the same breath. That tool still executes `_git(root, "merge", "--ff-only", expected_base)` at `:726` against the orchestrator's own checkout, moves HEAD and prints a `fast-forwarded` note, and still calls the operation *the one authorised recovery from the reference this tool implements* at `:12` and `:713`. `tests/test_launch_preconditions.py:1135` pins the note and `tests/test_skill_behaviour.py:4550` still describes a *base-match/fast-forward-recovery check*. The card's reading could not see any of it: measured at `f8b5098`, the contiguous literal `merge --ff-only` is **absent** from the file while the same literal **is** present after collapsing whitespace, because the docstring wraps it across `:13`-`:14` and the call passes it as two separate arguments. The file is not in `IMPL-2`'s declared Scope, so this is new lineage rather than a repair the card owes. I confirm the previous pass's reading of this independently. | Decide one rule and make both surfaces state it: either the pre-dispatch orchestrator-side fast-forward is a deliberate exception, in which case `references/runtime-execution.md` must say so beside the worker stop, or it is residue, in which case `resolve_head` becomes a comparison and the two pinning tests move with it. Either way add a carrier reading immune to line wrapping — collapse whitespace before searching, or enumerate the call structurally by AST as the expected effect below does. |
| IV-02 | Undetectable carrier drift | ⚠️ med. | IMPL-2 | `references/goal-loop.md:78-80` and `:286-287`; `tests/test_goal_loop_contract.py` | `references/goal-loop.md` carries the canonical recovery sentence **twice** — once in English at `:78-80` and once inside the Polish operator paragraph at `:286-287` — and its readers are satisfied by either copy alone. Measured at `f8b5098` in a detached worktree: changing `otherwise STOP` to `otherwise WAIT` in the English copy only leaves `python3 -m unittest tests.test_goal_loop_contract tests.test_skill_behaviour` green (`Ran 313 tests … OK`, exit 0), while changing **both** copies reddens four tests of `tests.test_goal_loop_contract` in a whole-tree run. So one of the two carriers of the clause this round just migrated can silently drift back to the unexecutable command, and every pin the round added would stay green. This is the same species as `OP-02`'s own complaint — a carrier a reading cannot see — and it survived the migration inside the card's own declared Scope. | Make the reader assert the count, not the presence: `references/goal-loop.md` must contain the canonical sentence *n* times and no near-miss, or the second copy must cite the first instead of restating it. A reading that passes while one of two copies is wrong is an existence check wearing a consistency check's name. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215-verify-report-20260909-0947.md#IV-01` | the `--ff-only` calls `tools/launch_preconditions.py` actually makes | `python3 -c "import ast,pathlib;m=ast.parse(pathlib.Path('tools/launch_preconditions.py').read_text());calls=[n for n in ast.walk(m) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='_git'];print({'ff_only_calls':[[a.value for a in c.args if isinstance(a,ast.Constant)] for c in calls if any(isinstance(a,ast.Constant) and a.value=='--ff-only' for a in c.args)]})"` — run from the repository root. An exact structural reading: it parses the module and enumerates the `_git(...)` call sites carrying the `--ff-only` constant, so a rename, a re-wrap, a comment or a docstring cannot change the answer, and it needs no proxy. | ``{'ff_only_calls': [['merge', '--ff-only']]}`` — executed at emission at `f8b5098`, in a detached worktree created with `git worktree add --detach <path> f8b50987ac3afde3bceb6546c89bda9fa471320b` |
| `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215-verify-report-20260909-0947.md#IV-02` | whether a single-copy drift of the recovery clause in `references/goal-loop.md` is detected by the tests that pin it | Create a disposable checkout, mutate exactly one copy there, and run the real readers, reading their exit code: `git worktree add --detach /tmp/goal-loop-drift f8b50987ac3afde3bceb6546c89bda9fa471320b && cd /tmp/goal-loop-drift && python3 -c "import pathlib;p=pathlib.Path('references/goal-loop.md');t=p.read_text();o='    base and the tree is CLEAN, PROCEED; otherwise STOP and report blocked. Never run Git recovery';assert t.count(o)==1;p.write_text(t.replace(o,o.replace('otherwise STOP','otherwise WAIT')))" && python3 -m unittest tests.test_goal_loop_contract tests.test_skill_behaviour; echo "exit=$?"` — then `git checkout -- references/goal-loop.md` and `git worktree remove --force /tmp/goal-loop-drift`. This runs the pinning modules themselves rather than matching text, so no proxy declaration is owed. | `exit=0`, `Ran 313 tests in 44.901s` / `OK` — executed at emission at `f8b5098`; the drift is invisible to both modules |

Both `Read how` cells are self-contained, name the exact disposable checkout they depend on, and were
executed at emission with the value above recorded verbatim.

## Recommendation

- ⚠️ **New target IV planning required** — emits `IV-01`, `IV-02`; run
  `/impl-guide docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215-verify-report-20260909-0947.md mediumdefault`
  in-package. All four of the guide's cards are `verified` and the cumulative closure covers the whole
  target set, so no card repair is owed and this is not a dirty-card replan: both findings are new
  lineage about surfaces the cards' own Scopes and readings could not reach.

Two things a reader should carry forward beside that recommendation. **The implementation report under
test and this round's first verification share an author**, so the independence the lifecycle assumes
between those two documents is absent — this second verification is independent of both, but it cannot
manufacture implementer-side evidence for waves 1 and 2 that was never retained. And **the round's wave
gate was never run**; my judgement on what that costs, and why it is not a finding, is in the holistic
audit above.

## Suggested CLAUDE.md Updates

### Pattern Clarifications

- *Gotchas*: the split-literal miss now has three measured instances, not one. `IMPL-2` named
  `tools/context_packet.py` as the file a command search misses because the clause lives in a
  constant; its own scope-deriving reading then missed `tools/launch_preconditions.py` at a line wrap
  (`IV-01`) and could not see that `references/goal-loop.md` holds two copies of which only the pair is
  pinned (`IV-02`). A carrier reading that searches for a multi-word command should collapse whitespace
  first or read the call structurally, and a carrier reading should assert a **count**, not a presence.

### New Patterns to Document

- *Conventions*: a reading whose key asserts a behaviour must exercise that behaviour. `IMPL-4`'s
  `migrate_refuses` key tested `'migrate' in <module source>`, which is true whether the command
  refuses, works, or is only mentioned — and a whole register row (`F-123`, corrected at `f8b5098` by
  `F-130`) was written on the strength of it.

## Suggested Memory Updates

- *Implementation preference*: when a falsifiability probe reddens nothing, establish which module
  owns the pin before recording it as a defect of the test. Three of my fifteen probes reddened nothing
  on the first aim purely because I pointed them at the wrong test module; re-aiming turned two into
  `match` and left exactly one real gap, which became `IV-02`. An empty reddened set under the wrong
  command is a planning defect, not evidence.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md`, `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215-impl-report-20260909-0805.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-1`, `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-2`, `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-3`, `docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215.md#IMPL-4`, IV-01, IV-02
- State: `verified`
- Evidence: `f8b50987ac3afde3bceb6546c89bda9fa471320b` and `python3 tools/concurrent_test_run.py` — `Ran 3436 tests in 327.4s across 57 modules (0 failed)`, exit 0, with all twelve published gate commands exit 0 and a 15-of-15 `match` managed probe batch
- Next: `/impl-guide docs/impl-guides/operator-findings-20260909-0200-round-27-package-impl-guide-20260909-0215-verify-report-20260909-0947.md mediumdefault`
