# Implementation Verification Report — replayable payload and produced-report contracts

**Delivery round:** 2 of 5

## Verification moment

- **Date:** 2026-08-21 01:34:16
- **Branch:** main
- **Commit:** `c0c7a4b1e795284e114c5fa34ee48c6b9c74dfaa` — docs: re-attest report-evidence tuple [IMPL-01 IMPL-02]
- **Impl guide:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000-impl-report-20260821-0025.md`
- **Goal doc:** none
- **First guide:** none
- **Parent cycle:** none
- **Severity floor:** low
- **Start profile:** default
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000-verify-report-20260820-2335.md`
- **Attempted cards:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01`, `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02`
- **Source reports:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230.md`
- **Reviewer:** Codex (impl-verify skill)
- **Toolkit version:** 10.0.0
- **Reasoning tier applied:** verifier tier `high`, start profile `default`, exact model `gpt-5.6-sol`, exact effort `ultra`, supplied explicitly per agent with `fork_turns: none`. The implementation report records the final implementing rung as Workstream A, tier `high`, profile `default`, model `gpt-5.6-sol`, effort `ultra`, also supplied explicitly per agent. The verifier therefore equals the final implementing rung without inference, degradation, or a mixed model bundle.
- **Runtime and workspace mode:** Codex collaboration API; shared-directory mode. This was a fresh no-history independent verifier launched for only the exact guide/report pair.
- **Managed-probe capacity evidence:** one serial managed batch used owner `verifier:report-evidence-repair-0106`, exact ref `c0c7a4b1e795284e114c5fa34ee48c6b9c74dfaa`, `--max-live-owners 2`, `--max-managed-bytes 1500000000`, `--min-free-bytes 3000000000`, and `--timeout 900`. Admission was `admitted: true` with live owners `[]` → `["verifier:report-evidence-repair-0106"]`; the conservative estimate was 20,520,960 allocated bytes and 18,022,654 logical bytes; observed managed usage was 0 → 20,049,920 allocated bytes and 0 → 18,061,722 logical bytes; free bytes were 3,398,819,840 → 3,379,769,344. The estimate used Git blob sizes rounded to a 4096-byte allocation unit plus directory/Git overhead, live declared input bytes, line-ending and encoding worst cases, raw neutralized-filter materialization, and no submodule payload. The batch returned `success: true` with ten `match` results and no refusal.
- **Managed-probe owner closeout:** `{"clean":true,"lease_absent":true,"owner":"verifier:report-evidence-repair-0106","path":"/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-0f756cd8af60690b907797763dcd094c","path_absent":true,"proof_error":null,"registration_absent":true}`.
- **Source-integrity evidence:** the pre-probe and post-gate checkpoints both had clean status at `HEAD` `c0c7a4b1e795284e114c5fa34ee48c6b9c74dfaa`; empty status and index-diff SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`; index tree `edb20636a16b9e45c3a74bba5067f04fce31c2ec`; 961 tracked blobs totaling 18,016,140 bytes; and 0 untracked paths / 0 untracked bytes. Read-only post-gate measurements recorded refs SHA-256 `f3527e5b71b6ce671d88d49be088826812d6436d1b682205cd9a6e3a609df9bc`, local/global configuration SHA-256 `1f1c48d4b108dcd26efc22284482b2b76fa33322008de7692fc1be7aa26f962d` / `f5abe840e8e2e498d34393c9e4d981476c4054b87ce260534cab7f287e560b9a`, and worktree-administration SHA-256 `d687284e13f074df1815c33176517417be5ff16ebccbf5e2c92ede7f6066a2a3` for the sole checkout with common/admin directory `.git`. The temporary source-relative probe spec was never staged and was absent before gates and report creation.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` exited 0 at `2026-08-20T23:33:41.496229+00:00` with `managed_registered_count: 0`, `managed_path_count: 0`, allocated/logical bytes 0, and empty rows, duplicate owners, private object stores, registry divergence, and violations.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 2 |
| ✅ Implemented | 2 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 10 |
| DoD points met | 10 (100%) |
| Tests required | 4 documented scenarios |
| Tests existing | 4 (100%); each unit/integration scenario has a named assertion-bearing method |
| Tests passing | Python 1257 / 1257; Node 357 total (353 pass / 0 fail / 4 skipped) |
| Falsifiability samples recorded | 2 of 2 walked cards; 10 independent managed mutations |
| Branch coverage (changed files) | N/A — the result changes Markdown procedures and test code, not production Python; global production-path floors passed |
| Mutation score (changed files) | N/A — no configured scorer for these paths; mandatory managed sample is 10 / 10 matches |
| New findings (holistic audit) | 0 |

## Completion score: 100%

Calculate: (2 implemented × 1.0 + 0 partial × 0.5) / (2 total − 0 no-longer-needed) × 100 = 100%.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01` | verified | Result commit `941e377b4b5216cf8adc2b6785affea98d15b47b`; the lifecycle, both templates, canonical decoder/replayer, index-backed corpus, and staged-report checks agree; six independent managed mutations reddened exactly six named tests and restored byte-identically. |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02` | verified | Result commit `941e377b4b5216cf8adc2b6785affea98d15b47b`; actual implementation/verification corpora are parsed with locked boundaries and floors, staged subjects fail closed, four independent managed mutations reddened exactly four named tests, and all global gates passed. |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000-impl-report-20260821-0025.md`
- Previous verification-chain head: `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000-verify-report-20260820-2335.md`
- New head: `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000-verify-report-20260821-0134.md`
- Attempted set: `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01`, `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02`
- Re-measured set: IMPL-01, IMPL-02 — the repair attempt names both cards and both were independently walked.
- Cumulative verified set: IMPL-01, IMPL-02.

### Contract validation before card measurement

- The guide is committed at `c54956337f03323f330be8f9c90f3eccfd499b08`; result commit `941e377b4b5216cf8adc2b6785affea98d15b47b`, prior blocked verification commit `78109e1dcc19521591b2e31c55ca17ad36b2518b`, and repair-report commit `c0c7a4b1e795284e114c5fa34ee48c6b9c74dfaa` are all exact commits in the required ancestry order.
- The repair report's `Source guide`, Handoff Source, Attempted-card subset, Card results, and Handoff Scope all name this exact guide and exactly IMPL-01/IMPL-02 without duplicates or outside cards. Its feedback and previous-head fields both name the admitted `...-verify-report-20260820-2335.md`.
- The standalone identity tuple is byte-for-byte exact across the inputs: Goal doc `none`, First guide `none`, Parent cycle `none`, Severity floor `low`, Start profile `default`.
- Executing `select_repair_cards`, `ImplementationAttemptAdmission(round=2, bound=5, feedback=...2335.md)`, `ImplementationEvidence`, and `plan_verification_invocation` from `references/review-cycle-phase-contract.py` admitted exactly the two attempted cards and emitted this exact two-argument `/impl-verify` invocation. The implementation evidence order was 954, strictly after previous chain-head order 953.
- The repair report names result commit `941e377b4b5216cf8adc2b6785affea98d15b47b`, which changes only the four guide-declared paths and is an ancestor of its immutable report commit.

---

## Probe results

All ten rows are this verifier's independent managed execution against exact ref `c0c7a4b1e795284e114c5fa34ee48c6b9c74dfaa`. Each scoped command collected one green test before mutation, collected the same one after mutation, returned `match` with the named baseline set difference, and restored the target before the managed owner closed. The canonical payload cells below carry the replayable byte evidence; the temporary runner-input spec is not an evidence artifact.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `VFY-IMPL01-01` | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01` | `references/review-lifecycle.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Inplcm8gcm93cyA9IG5vIGZvcm1hbCBldmlkZW5jZTsgcHJvc2UgY2xhaW0gZmFpbHMiLCJvbGQiOiJ6ZXJvIHJvd3MgPSBubyBjbGFpbS9ldmlkZW5jZTsgcHJvc2UgY2xhaW0gZmFpbHMiLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3Jldmlldy1saWZlY3ljbGUubWQifQ` | `python3 references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref c0c7a4b1e795284e114c5fa34ee48c6b9c74dfaa --owner verifier:report-evidence-repair-0106 --spec .verify-probe-specs/report-evidence-repair-verifier.json --max-live-owners 2 --max-managed-bytes 1500000000 --min-free-bytes 3000000000 --timeout 900 --json` | match | `test_policy_and_both_templates_project_one_canonical_representation` |
| `VFY-IMPL01-02` | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICByZXR1cm4gUEFZTE9BRF9FVklERU5DRV9QUkVGSVggKyBcIiFcIiArIGVuY29kZWQucnN0cmlwKFwiPVwiKVxuIiwib2xkIjoiICAgIHJldHVybiBQQVlMT0FEX0VWSURFTkNFX1BSRUZJWCArIGVuY29kZWQucnN0cmlwKFwiPVwiKVxuIiwidGFyZ2V0IjoidGVzdHMvdGVzdF9yZXBvcnRfY29udGVudF9jb250cmFjdC5weSJ9` | `python3 references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref c0c7a4b1e795284e114c5fa34ee48c6b9c74dfaa --owner verifier:report-evidence-repair-0106 --spec .verify-probe-specs/report-evidence-repair-verifier.json --max-live-owners 2 --max-managed-bytes 1500000000 --min-free-bytes 3000000000 --timeout 900 --json` | match | `test_multiline_and_literal_table_delimiter_round_trip_exactly` |
| `VFY-IMPL01-03` | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgcmV0dXJuIHNlbGYub2xkLmVuY29kZShcInV0Zi04XCIpXG4iLCJvbGQiOiIgICAgICAgIHJldHVybiAoc2VsZi5iZWZvcmUgKyBzZWxmLm9sZCArIHNlbGYuYWZ0ZXIpLmVuY29kZShcInV0Zi04XCIpXG4iLCJ0YXJnZXQiOiJ0ZXN0cy90ZXN0X3JlcG9ydF9jb250ZW50X2NvbnRyYWN0LnB5In0` | `python3 references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref c0c7a4b1e795284e114c5fa34ee48c6b9c74dfaa --owner verifier:report-evidence-repair-0106 --spec .verify-probe-specs/report-evidence-repair-verifier.json --max-live-owners 2 --max-managed-bytes 1500000000 --min-free-bytes 3000000000 --timeout 900 --json` | match | `test_duplicate_atomic_old_is_replayable_only_with_unique_context` |
| `VFY-IMPL01-04` | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICByZXR1cm4gbWF0Y2guZ3JvdXAoMSlcbiIsIm9sZCI6IiAgICByZXR1cm4gaHRtbC51bmVzY2FwZShtYXRjaC5ncm91cCgxKSlcbiIsInRhcmdldCI6InRlc3RzL3Rlc3RfcmVwb3J0X2NvbnRlbnRfY29udHJhY3QucHkifQ` | `python3 references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref c0c7a4b1e795284e114c5fa34ee48c6b9c74dfaa --owner verifier:report-evidence-repair-0106 --spec .verify-probe-specs/report-evidence-repair-verifier.json --max-live-owners 2 --max-managed-bytes 1500000000 --min-free-bytes 3000000000 --timeout 900 --json` | match | `test_target_pipe_entity_decodes_to_the_same_safe_git_path` |
| `VFY-IMPL01-05` | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBwb3N0LCBwcmUgPSBwYXJ0aXRpb25fcmVwb3J0X2NvcnB1cyhcbiAgICAgICAgcmVjb3JkcyxcbiAgICAgICAgYmVmb3JlLFxuICAgICAgICBwcmVmaXg9cHJlZml4LFxuICAgICAgICByb2xlPXJvbGUsXG4gICAgICAgIHJlYWRfdGV4dD10ZXh0cy5nZXQsXG4gICAgKVxuICAgIHJldHVybiBwcmUsIHBvc3RcbiIsIm9sZCI6IiAgICByZXR1cm4gcGFydGl0aW9uX3JlcG9ydF9jb3JwdXMoXG4gICAgICAgIHJlY29yZHMsXG4gICAgICAgIGJlZm9yZSxcbiAgICAgICAgcHJlZml4PXByZWZpeCxcbiAgICAgICAgcm9sZT1yb2xlLFxuICAgICAgICByZWFkX3RleHQ9dGV4dHMuZ2V0LFxuICAgIClcbiIsInRhcmdldCI6InRlc3RzL3Rlc3RfcmVwb3J0X2NvbnRlbnRfY29udHJhY3QucHkifQ` | `python3 references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref c0c7a4b1e795284e114c5fa34ee48c6b9c74dfaa --owner verifier:report-evidence-repair-0106 --spec .verify-probe-specs/report-evidence-repair-verifier.json --max-live-owners 2 --max-managed-bytes 1500000000 --min-free-bytes 3000000000 --timeout 900 --json` | match | `test_index_visible_uncommitted_probe_report_is_post_rule_and_fails_closed` |
| `VFY-IMPL01-06` | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBkb25lID0gc3VicHJvY2Vzcy5ydW4oXG4gICAgICAgIFtcImdpdFwiLCBcIi1DXCIsIHN0cihyb290KSwgKmFyZ3NdLFxuICAgICAgICBjaGVjaz1GYWxzZSxcbiAgICAgICAgY2FwdHVyZV9vdXRwdXQ9VHJ1ZSxcbiAgICAgICAgdGV4dD1UcnVlLFxuICAgIClcbiIsIm9sZCI6IiAgICBkb25lID0gc3VicHJvY2Vzcy5ydW4oXG4gICAgICAgIFtcImdpdFwiLCBcIi0tbm8tcmVwbGFjZS1vYmplY3RzXCIsIFwiLUNcIiwgc3RyKHJvb3QpLCAqYXJnc10sXG4gICAgICAgIGNoZWNrPUZhbHNlLFxuICAgICAgICBjYXB0dXJlX291dHB1dD1UcnVlLFxuICAgICAgICB0ZXh0PVRydWUsXG4gICAgICAgIGVudj17Kipvcy5lbnZpcm9uLCBcIkdJVF9OT19SRVBMQUNFX09CSkVDVFNcIjogXCIxXCJ9LFxuICAgIClcbiIsInRhcmdldCI6InRlc3RzL3Rlc3RfcmVwb3J0X2NvbnRlbnRfY29udHJhY3QucHkifQ` | `python3 references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref c0c7a4b1e795284e114c5fa34ee48c6b9c74dfaa --owner verifier:report-evidence-repair-0106 --spec .verify-probe-specs/report-evidence-repair-verifier.json --max-live-owners 2 --max-managed-bytes 1500000000 --min-free-bytes 3000000000 --timeout 900 --json` | match | `test_git_readers_ignore_replacement_objects` |
| `VFY-IMPL02-01` | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBpZiB0YWJsZSBpcyBOb25lOlxuICAgICAgICByZXR1cm4gRmFsc2VcbiIsIm9sZCI6IiAgICBpZiB0YWJsZSBpcyBOb25lOlxuICAgICAgICByZXR1cm4gVHJ1ZVxuIiwidGFyZ2V0IjoidGVzdHMvdGVzdF9yZXBvcnRfY29udGVudF9jb250cmFjdC5weSJ9` | `python3 references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref c0c7a4b1e795284e114c5fa34ee48c6b9c74dfaa --owner verifier:report-evidence-repair-0106 --spec .verify-probe-specs/report-evidence-repair-verifier.json --max-live-owners 2 --max-managed-bytes 1500000000 --min-free-bytes 3000000000 --timeout 900 --json` | match | `test_parser_rejects_prose_and_incomplete_tables_but_accepts_the_mandated_form` |
| `VFY-IMPL02-02` | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICByZXR1cm4gY29udHJhY3QuaGVhZGluZyA9PSBcIiMjIENhcmQgd2Fsa1wiXG4iLCJvbGQiOiIgICAgcmV0dXJuIGNvbnRyYWN0LmhlYWRpbmcgIT0gXCIjIyBDYXJkIHdhbGtcIlxuIiwidGFyZ2V0IjoidGVzdHMvdGVzdF9yZXBvcnRfY29udGVudF9jb250cmFjdC5weSJ9` | `python3 references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref c0c7a4b1e795284e114c5fa34ee48c6b9c74dfaa --owner verifier:report-evidence-repair-0106 --spec .verify-probe-specs/report-evidence-repair-verifier.json --max-live-owners 2 --max-managed-bytes 1500000000 --min-free-bytes 3000000000 --timeout 900 --json` | match | `test_empty_card_walk_is_legal_but_empty_verification_samples_are_not` |
| `VFY-IMPL02-03` | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgYW5jaG9yPVJFUE9SVF9URU1QTEFURV9BTkNIT1IsXG4gICAgICAgIHBvc3RfZmxvb3I9OTk5LFxuICAgICAgICBwcmVfZmxvb3I9NzgsXG4iLCJvbGQiOiIgICAgICAgIGFuY2hvcj1SRVBPUlRfVEVNUExBVEVfQU5DSE9SLFxuICAgICAgICBwb3N0X2Zsb29yPTMsXG4gICAgICAgIHByZV9mbG9vcj03OCxcbiIsInRhcmdldCI6InRlc3RzL3Rlc3RfcmVwb3J0X2NvbnRlbnRfY29udHJhY3QucHkifQ` | `python3 references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref c0c7a4b1e795284e114c5fa34ee48c6b9c74dfaa --owner verifier:report-evidence-repair-0106 --spec .verify-probe-specs/report-evidence-repair-verifier.json --max-live-owners 2 --max-managed-bytes 1500000000 --min-free-bytes 3000000000 --timeout 900 --json` | match | `test_each_role_has_a_nonvacuous_clean_post_rule_corpus` |
| `VFY-IMPL02-04` | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgKHByZSBpZiByZWNvcmQgbm90IGluIGJlZm9yZSBlbHNlIHBvc3QpLmFwcGVuZCgocmVjb3JkLCB0ZXh0KSlcbiIsIm9sZCI6IiAgICAgICAgKHByZSBpZiByZWNvcmQgaW4gYmVmb3JlIGVsc2UgcG9zdCkuYXBwZW5kKChyZWNvcmQsIHRleHQpKVxuIiwidGFyZ2V0IjoidGVzdHMvdGVzdF9yZXBvcnRfY29udGVudF9jb250cmFjdC5weSJ9` | `python3 references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref c0c7a4b1e795284e114c5fa34ee48c6b9c74dfaa --owner verifier:report-evidence-repair-0106 --spec .verify-probe-specs/report-evidence-repair-verifier.json --max-live-owners 2 --max-managed-bytes 1500000000 --min-free-bytes 3000000000 --timeout 900 --json` | match | `test_index_visible_uncommitted_reports_are_subjects_before_their_commit` |

## Falsifiability samples

`A` counts the new card-attributed assertion-bearing test methods in the result commit: IMPL-01 owns 26 `CanonicalProbePayloadEvidenceTests` methods plus four `IndexBackedReportCorpusTests` methods; IMPL-02 owns 13 `ProducedReportSectionContractTests` methods. The required samples are therefore `ceil(sqrt(30)) = 6` and `ceil(sqrt(13)) = 4`. Each selected assertion unit was changed once through the managed runner.

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01` | 30 | 6 — canonical policy, multiline round-trip, duplicate-context replay, target entity decoding, staged-corpus partition, replacement-object isolation | canonical zero-row wording → divergent wording; canonical encoder → invalid prefixed encoder; contextual payload → atomic old only; HTML entity decode → raw entity; post/pre return → swapped return; replacement-disabled Git read → replacement-enabled read | `test_policy_and_both_templates_project_one_canonical_representation`; `test_multiline_and_literal_table_delimiter_round_trip_exactly`; `test_duplicate_atomic_old_is_replayable_only_with_unique_context`; `test_target_pipe_entity_decodes_to_the_same_safe_git_path`; `test_index_visible_uncommitted_probe_report_is_post_rule_and_fails_closed`; `test_git_readers_ignore_replacement_objects` | byte-identical |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02` | 13 | 4 — missing-section predicate, empty-role distinction, post-rule floor, staged-subject partition | missing section fails → passes; Card-walk empty-table exception → inverted; floor 3 → 999; post/pre membership → inverted | `test_parser_rejects_prose_and_incomplete_tables_but_accepts_the_mandated_form`; `test_empty_card_walk_is_legal_but_empty_verification_samples_are_not`; `test_each_role_has_a_nonvacuous_clean_post_rule_corpus`; `test_index_visible_uncommitted_reports_are_subjects_before_their_commit` | byte-identical |

Restoration is also proved batch-wide by the clean owner closeout, unchanged shared-source checkpoints, absent temporary spec, and zero-owner final managed audit.

---

## Per-card verification

### IMPL-01 — Make every recorded probe payload replayable from its report ✅

**Status:** Complete as planned and independently falsified at six sampled assertion units.

**DoD checklist:**

- [x] `references/review-lifecycle.md:247-253`, `start-impl/SKILL.md:465-478`, and `impl-verify/SKILL.md:361-375` prescribe the same seven-column table and canonical unpadded-base64url JSON keys `after`, `before`, `new`, `old`, `target`. `VFY-IMPL01-01` makes cross-surface drift redden.
- [x] The decoder/replayer rejects prose summaries, ellipses, flattened multiline values, ambiguous old bytes, inert replacements, mismatched targets, and spec/overlay references as payload evidence. The canonical round-trip and duplicate-context mutations each redden their attributable tests.
- [x] The shared index/Git reader resolves post-rule rows at each report's declared commit, disables Git replacement objects, and keeps immutable pre-rule reports as measured baseline. The staged-corpus and replacement-object mutations each redden independently.
- [x] Index-visible implementation reports participate before commit. This repair report passed the clean corpus before this verification, and `VFY-IMPL01-05` proves swapping staged post/pre placement fails.
- [x] The selected ten-test baseline, all six IMPL-01 managed mutations, the complete 1,257-test Python suite, payload budgets, and both documented gate blocks pass.

**Tests:**

- Unit: ✅ canonical multiline/delimiter encoding and contextual duplicate resolution are covered by named methods and both were independently reddened.
- Integration: ✅ index-visible uncommitted reports, per-report commit replay, immutable baselines, and replacement-object isolation are covered; two integration seams were independently reddened.
- E2E: N/A — not required by the card.

**Edge cases:**

- ✅ Newlines and literal Markdown delimiters round-trip through the canonical cell; `VFY-IMPL01-02` breaks the decoder path visibly.
- ✅ Repeated atomic old text requires unique surrounding context; `VFY-IMPL01-03` removes that context and reddens.
- ✅ Target path entities decode before target/payload comparison; `VFY-IMPL01-04` removes the decode and reddens.
- ✅ Omitted/noncanonical representation and an untracked-spec reference cannot stand in for inline evidence; the complete canonical contract class passes in the full suite.

**Architecture:** ✅ One lifecycle rule is projected into both skill templates, while one shared index/Git corpus seam and canonical payload codec enforce produced evidence. No graph store, registry, sidecar, or historical rewrite was introduced.

---

### IMPL-02 — Require the new report sections in produced lifecycle evidence ✅

**Status:** Complete as planned and independently falsified at four sampled assertion units.

**DoD checklist:**

- [x] The derived live corpus contains five post-rule / 78 pre-rule implementation reports and six post-rule / 83 pre-rule verification reports. Both post-rule sets exceed their floors (3 and 5) and contain zero structural violations.
- [x] `report_section_table` parses a visible heading and its attached mandated table rather than incidental prose. `VFY-IMPL02-01` makes a missing section pass and reddens the parser contract.
- [x] Boundaries are Git commit identities with locked witnesses, post/pre subject floors, and violation floors. Raising the implementation post floor from 3 to 999 reddens `test_each_role_has_a_nonvacuous_clean_post_rule_corpus`.
- [x] The HEAD/index union makes a staged current-round report a post-rule subject before commit. `VFY-IMPL02-04` inverts that partition and reddens both role cases in the named method.
- [x] The unit/integration methods, all four IMPL-02 managed mutations, the complete Python suite, and every documented local quality gate pass.

**Tests:**

- Unit: ✅ synthetic prose-only, heading-only, malformed, incomplete, empty, and valid tables are distinguished by the parser.
- Integration: ✅ real post-rule role corpora are non-vacuous and clean; staged implementation and verification reports remain subjects before their adding commit.
- E2E: N/A — not required by the card.

**Edge cases:**

- ✅ A backticked prose mention cannot become an actual section; `VFY-IMPL02-01` proves the failure is live.
- ✅ Header plus delimiter with zero rows is valid only for `## Card walk`; `## Falsifiability samples` requires a data row, and `VFY-IMPL02-02` proves that distinction is live.
- ✅ Pre-rule immutable reports remain baseline rather than rewrite targets; derived partitions and their floors pass for both report roles.

**Architecture:** ✅ IMPL-02 reuses the one index-backed report reader introduced with IMPL-01 and adds no literal path inventory or second state source.

---

## Holistic audit

### Consistency across cards — ✅

The authored lifecycle rule, both producer templates, inline payload codec, report-commit resolver, staged index inventory, and produced-section parser form one contract. IMPL-02 reuses IMPL-01's corpus seam, so the two cards do not disagree about subject identity, boundary history, staged visibility, or Markdown structure.

### Regressions — ✅

Every documented local gate was run whole with `/usr/local/opt/node@22/bin` first on `PATH`; long commands were redirected to files and judged by exit code. No retry was needed.

- Runtime: Python 3.14.5; Node `v22.22.3`; npm `10.9.8`.
- Independent selected baseline: ten named report-contract tests in 39.658 seconds, `OK`, exit 0.
- Managed falsifiability batch: 10 / 10 `match`; each baseline and mutated command collected 1 / 1 test, and each row reddened exactly its named method.
- `python3 -m coverage run --branch -m unittest discover -s tests -t .` — 1,257 tests in 1,072.604 seconds, `OK`, exit 0.
- Coverage floors — `references/finding_guard.py` 94% (floor 91), `tools/*` 90% (floor 83), `references/scratch_workspace.py` 84% (floor 83), and `references/review-cycle-phase-contract.py` 85% (floor 85), all exit 0.
- `python3 references/finding_guard.py check --root . --base HEAD` — exit 0: 701 findings / 487 cards / 120 open; 652 artifacts in scope and Git-visible; 0 changed since base.
- `python3 tools/skill_payload_budget.py` — exit 0; total 425,265 bytes, `impl-verify` 32,392 bytes and `start-impl` 32,734 bytes below the 33,000-byte target and all skills below the 50,000-byte hard cap.
- `python3 -m ruff format --check .`, `python3 -m ruff check .`, `python3 -m mypy`, and shellcheck over all tracked shell scripts — exit 0.
- `npm ci` — 956 packages added, 957 audited; raw audit exit 0 and normalized policy accepted 0 advisory paths with 0 exceptions and 0 vulnerabilities.
- `timeout 900 npm run test` — 357 total, 353 pass / 0 fail / 4 skipped in 97.233 seconds, exit 0.
- `npm run test:coverage` — passed receipt for 357 tests, 97,794 evidence bytes, digest `sha256:b86a98fc78edae493a5cc6c138e0808c465d003220b9c6d707b1977423698bab`, exit 0.
- `npm run format:check` and `npm run lint` — exit 0.

### Missed aspects — ✅

None within this guide. Source IV-01's evidence-replay obligation and IV-02's produced-report-reader obligation are both represented in DoD, tests, measured mutations, and the real post-rule corpus. The immutable predecessor reports remain baseline evidence rather than rewrite targets.

### Implementation cleanliness — ✅

Result commit `941e377b4b5216cf8adc2b6785affea98d15b47b` changes only the four guide-declared paths. The repair adds no new dependency, no debug/WIP path, no sidecar, and no persistent probe state. Its report-only re-attestation leaves the implementation itself unchanged.

### Quality metrics — ✅

The repository's configured path-scoped production coverage floors all pass. Changed-file branch coverage and a changed-file mutation percentage are N/A for Markdown procedures and test code; the mandatory verifier sample supplies direct 10 / 10 falsifiability matches instead of treating green coverage as proof that assertions can fail.

### Security & performance of new code — ✅

No product endpoint, input surface, persistence layer, query, or unbounded retry was added. The new report reader uses bounded Git subprocesses through existing helpers, reads stage-0 blobs, disables replacement objects, and preserves the repository-relative target checks.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|

## Recommendation

- ✅ **Implementation complete** — cumulative closure covers both target cards, no target IV is open, and all global checks are green.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md`, `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000-impl-report-20260821-0025.md`, `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000-verify-report-20260820-2335.md`
- Scope: `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01`, `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02`
- State: verified
- Evidence: result commit `941e377b4b5216cf8adc2b6785affea98d15b47b`; independent managed sample 10 / 10 matches; `python3 -m coverage run --branch -m unittest discover -s tests -t .` 1257 / 1257; Node 22 `timeout 900 npm run test` 357 total / 353 pass / 4 skip / 0 fail.
- Next: none
