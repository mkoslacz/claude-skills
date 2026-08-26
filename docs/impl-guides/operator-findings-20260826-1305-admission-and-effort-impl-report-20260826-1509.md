# Implementation Report — admission launch precondition and Codex effort floor

**Delivery round:** `none` outside a Review Cycle
**Source:** `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md`, `none`

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md`
- **Source report:** `docs/audits/operator-findings-20260826-1305-admission-and-effort.md`
- **Goal doc:** `none`
- **First guide:** `none`
- **Parent cycle:** `none`
- **Severity floor:** `medium`
- **Start profile:** `default`
- **Invocation mode:** `initial/full`, one wave with two workstreams
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** all six exact guide refs: `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-1`, `#IMPL-2`, `#IMPL-3`, `#IMPL-4`, `#IMPL-5`, `#IMPL-6`
- **Result commit:** `f40b942ae0d72d7bc6f5c8a731bbda39d511a81a` (the preceding code commit was `55204f90fe03b353539d399cca4c7050f80f2130`)
- **Toolkit version:** `11.0.0`
- **Runtime and workspace mode:** Codex shared working directory. Workstream A was assigned to one high-tier agent and Workstream B to one standard-tier agent; the shared-tree orchestrator integrated the edits and committed them. Agent A was closed after its shared-tree changes were inspected because it did not return a terminal workstream report; the orchestrator completed the committed scope. Agent B returned its focused test result and did not commit.
- **Reasoning tier applied:** Workstream A, IMPL-1..IMPL-5: `gpt-5.6-sol`, `ultra`, priority. Workstream B, IMPL-6: `gpt-5.6-luna`, `max`, priority. The separate verifier is launched after this report with explicit accepted model and effort selectors.
- **Agent bases:** both implementation prompts named expected base `1019ec8501ab9a52b78ca3032344688532352cbc` and carried the required recovery sentence: `a CLEAN tree whose HEAD is an ANCESTOR of the expected base runs git merge --ff-only <base> and PROCEEDS; only a divergent or dirty tree stops.` The implementation preflight exited `0`; the shared checkout started at that base.
- **Routing receipt:** one wave, Workstream A `IMPL-1..IMPL-5` because the cards share `references/runtime-execution.md` and/or `impl-verify/SKILL.md`; Workstream B `IMPL-6` because it is disjoint in `tests/test_version_consistency.py`. The pre-launch check used the exact expected base and exited `0`. No fallback or tier degradation was used.
- **Cost vector:** provider token and money values: `unavailable`; prompt/context bytes: `0 bytes` recorded by the local orchestration receipt (provider-level prompt bytes unavailable). Wall-clock evidence includes the full pinned Python runner `349.3s`, Node installation `npm ci` `2m`, the serial Node suite and native coverage receipts, and managed-probe runs. Coordination: two implementation launches, one agent closeout, two managed-probe owners, and one verifier launch reserved for the next admission. The documented 900-second Python bound and Node 22 nested 300-second coverage bound were respected.
- **Baseline tests:** Python `1730` tests across `38` modules, `1` pre-existing failure caused by host `ruff 0.16.2` versus the pinned `0.16.0` and `coverage 7.15.4` versus `7.15.2`; no implementation failure was attributed to that environment mismatch. Node was not separately recorded before this wave.
- **Final tests:** Python `1736` tests across `38` modules, `0` failed, `13` skipped. Node full suite and native coverage both passed; the native receipt reported `359` tests. The focused implementation suites passed: runtime execution `126`, report-content `169` with `1` skip, and version consistency `23`.
- **Branch coverage:** `references/finding_guard.py` `92%` (floor `91`), `tools/*` `89%` (floor `83`), `references/scratch_workspace.py` `83%` (floor `83`), and `references/review-cycle-phase-contract.py` `86%` (floor `85`).
- **Mutation score (changed files):** `N/A` — no mutation-score tool is configured. Revert probes and the explicit three-copy Node deletion measurement are recorded below.
- **Managed-probe capacity evidence:** limits were `max-live-owners=1`, `max-managed-bytes=2000000000`, `min-free-bytes=2000000000`. The batched owner `integrator:piece1-probes` estimated `24,051,712` allocated / `21,283,781` logical bytes and observed `0 → 23,543,808` allocated / `0 → 21,327,037` logical bytes, with free space `3,768,238,080 → 3,744,337,920`; it ran seven child actions and closed cleanly. The corrected isolated IMPL-2 owner `integrator:piece1-impl2-fixed` estimated `24,051,712` allocated / `21,280,942` logical bytes and observed `0 → 23,543,808` allocated / `0 → 21,324,186` logical bytes, with free space `3,751,501,824 → 3,726,974,976`; it ran two child actions and closed cleanly.
- **Managed-probe owner closeout:** both owners had `clean: true`, `lease_absent: true`, `path_absent: true`, and `registration_absent: true`; the final scratch audit returned zero managed paths, zero registrations, zero violations, and no rows.
- **Source-integrity evidence:** worktrees beyond the primary checkout: `2` (`git worktree list --porcelain`); `impl-save/*` tags: `0` (`git tag --list 'impl-save/*'`); `worktree-wf_*` branches: `0` (`git branch --list 'worktree-wf_*'`). The primary checkout was clean before report creation. The implementation probe closeouts and `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` proved no managed lifecycle residue.
- **Context-budget remeasurement:** against code commit `55204f9`, live mandatory-path maxima were review `110,112 → 111,528 B` (`+1,416`, runtime reference), delivery `122,274 → 123,603 B` (`+1,329 = references/runtime-execution.md +1,416 and impl-verify/SKILL.md -87`), experience unchanged at `124,221 B`, design unchanged at `51,416 B`, and memory unchanged at `75,523 B`. All remained inside their recorded ceilings; no `TARGET_EXEMPTIONS` entry was added.
- **Byte-budget decision:** `impl-verify/SKILL.md` measured `32,991 → 32,904 B`, so the final budget command exited `0`. IMPL-1 added `+189 B` and IMPL-2 added `+225 B`, `+414 B` together. One shared trim in `## INVOCATION CONTRACT` reduced that section `2,233 → 1,732 B` (`-501 B`) and paid for both additions; the resulting whole-file delta was `-87 B`. The trim retains the detailed rule ownership in `references/review-lifecycle.md` and `references/runtime-execution.md`; no exemption was used.
- **Final post-join global audit:** `python3 references/finding_guard.py check --root . --base HEAD` exited `0` with `778 findings`, `544 cards`, `108 open`, `741/741` Git-visible artifacts, and `0` changed since base. The scratch audit immediately before this report had `managed_registered_count: 0`, `managed_path_count: 0`, and `violations: []`.
- **Total cards:** `6` | ✅ `6` | ❌ `0` | ⏸️ `0`
- **Cards merged (shared root cause):** IMPL-1, IMPL-2, IMPL-3, and IMPL-5 share the protected-admission/verification contract surface and were kept in one workstream; IMPL-4 is the same runtime calibration file but a distinct economy-row edit; IMPL-6 remained disjoint.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-1` | implemented | `55204f9`; launched-sub-agent requirement and explicit selectors in `impl-verify/SKILL.md`, live assertion, `32,904 B`, budget exit `0`, and `PROBE-IMPL-1` match |
| `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-2` | implemented | `55204f9`; boundary-derived missing-coordinate guard, legacy `…-0814.md` remains valid, post-boundary omission refused, and corrected `PROBE-IMPL-2` match |
| `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-3` | implemented | `55204f9`; dated Claude Code/Codex record map, vendor sweep, live row-removal probe, and all-family context-budget remeasurement |
| `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-4` | implemented | `55204f9`; GPT economy cell is runtime-neutral strongest-effort wording; standard row and Claude economy cell were byte-compared unchanged |
| `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-5` | implemented | `55204f9`; no-intervening-commit rule and fresh implementation-report recovery, live assertion, and `PROBE-IMPL-5` match |
| `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-6` | implemented | `f40b942`; exact constant, presence assertion, mutation row, all-three-copy deletion reddened four subtests, and restored focused suite green |

Fix level: shared mechanism for the protected-admission contract and its live tests; inline documentation for the economy wording; inline test-contract guard for the Node 22 line.

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `IMPL-1-DOD-01` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-1` | `test_impl_verify_requires_a_launched_verifier_with_explicit_selectors` | bare fresh-session wording → freshly launched sub-agent with accepted model/effort selectors | `match` — focused runtime suite green |
| `IMPL-1-DOD-02` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-1` | same live-template assertion | no inline-session prohibition → explicit inline top-level prohibition | `match` |
| `IMPL-1-DOD-03` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-1` | `tools/skill_payload_budget.py` | `32,991 B` with `9 B` headroom → `32,904 B` | `match` — exit `0`, `impl-verify` `ok` |
| `IMPL-1-DOD-04` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-1` | byte accounting in this report | two additions unbudgeted → `+189 B` and `+225 B` funded by one `-501 B` invocation-contract trim | `match` — whole file `-87 B` |
| `IMPL-1-DOD-05` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-1` | `test_impl_verify_requires_a_launched_verifier_with_explicit_selectors` | launch paragraph reverted to bare fresh session → assertion fails on missing launch requirement | `match` — revert probe reddened the named assertion |
| `IMPL-1-DOD-06` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-1` | `PROBE-IMPL-1` | live paragraph → temporary reverted paragraph | `match` — baseline restored; `test_impl_verify_requires_a_launched_verifier_with_explicit_selectors` reddened |
| `IMPL-1-DOD-07` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-1` | exact Quality gates block | one-language/implicit runtime gate → both Python and Node blocks with Node 22 first and explicit bounds | `match` — full documented block green |
| `IMPL-2-DOD-01` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-2` | pre-admission form and `_pre_admission_moment_errors` | sole marker only → one named `Missing admission coordinate` plus sole marker | `match` — both runtime and skill forms agree |
| `IMPL-2-DOD-02` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-2` | synthetic post-boundary corpus case | omitted field after `1019ec8` → refusal naming the required field | `match` |
| `IMPL-2-DOD-03` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-2` | committed `…-verify-report-20260826-0814.md` corpus case | path exception → ancestry-derived pre-boundary exclusion | `match` — immutable report still passes |
| `IMPL-2-DOD-04` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-2` | `tools/skill_payload_budget.py` | post-IMPL-1/2 payload risk → `32,904 B`, no exemption | `match` — exit `0` |
| `IMPL-2-DOD-05` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-2` | `PROBE-IMPL-2` | missing-coordinate rule → temporary deletion of the rule | `match` — `test_pre_admission_block_is_narrow_and_mutually_exclusive` reddened; corrected class selection rerun passed and restored |
| `IMPL-2-DOD-06` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-2` | exact Quality gates block | new ancestry-aware report guard → all documented gates green | `match` |
| `IMPL-3-DOD-01` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-3` | `test_direct_admission_maps_both_runtimes_without_vendor_models` | undocumented locations → Claude Code and Codex launch/terminal JSONL rows | `match` |
| `IMPL-3-DOD-02` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-3` | runtime section content assertion | undated table → `measured 2026-08-26` plus revisit-on-harness-change rule | `match` |
| `IMPL-3-DOD-03` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-3` | existing vendor-model sweep | vendor slug in new map → runtime-neutral path/field names only | `match` — vendor sweep green |
| `IMPL-3-DOD-04` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-3` | row-removal revert measurement | both rows assumed → Codex-row deletion reddens the live assertion | `match` |
| `IMPL-3-DOD-05` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-3` | live context-budget measurement | stale `review` maximum `110,112 B` → `111,528 B`; delivery `122,274 B` → `123,603 B`; all five families remeasured | `match` — all ceilings fit |
| `IMPL-3-DOD-06` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-3` | exact Quality gates block | runtime record-map change → both language blocks green | `match` |
| `IMPL-4-DOD-01` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-4` | economy-row binding assertion | GPT cell `Luna at xhigh/medium` → `Luna at its strongest accepted effort` | `match` — no literal effort token remains in the cell |
| `IMPL-4-DOD-02` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-4` | standard-row byte comparison and lines `3462-3470` contract | standard row → byte-identical standard row | `match` |
| `IMPL-4-DOD-03` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-4` | Claude economy-cell byte comparison | Claude economy cell → byte-identical Claude economy cell | `match` — no effort sent to Haiku route |
| `IMPL-4-DOD-04` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-4` | implementation report decision record | researched `docs/audits/operator-findings-20260803-1055.md#OP-02` choice → explicit reversal recorded; economy retained despite Codex-route coincidence with standard | `match` |
| `IMPL-4-DOD-05` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-4` | exact Quality gates block | runtime-neutral economy wording → both language blocks green | `match` |
| `IMPL-5-DOD-01` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-5` | admission-section assertion | unstated consequence → no commit between writer barrier and admission | `match` |
| `IMPL-5-DOD-02` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-5` | same admission-section assertion | no recovery → fresh implementation report from a writer; never edit committed report | `match` |
| `IMPL-5-DOD-03` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-5` | `PROBE-IMPL-5` | no-intervening-commit paragraph → temporary deletion | `match` — `test_admission_forbids_a_commit_between_writer_barrier_and_admission` reddened |
| `IMPL-5-DOD-04` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-5` | exact Quality gates block | admission rule → both language blocks green | `match` |
| `IMPL-6-DOD-01` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-6` | module-level declaration | no constant → exact `NODE_22_RUNNER_PRECONDITION` | `match` |
| `IMPL-6-DOD-02` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-6` | `assert_documented_gate_contract` | agreement-only copy check → explicit required-line assertion | `match` |
| `IMPL-6-DOD-03` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-6` | mutation tuple | no all-copy removal row → `NODE_22_RUNNER_PRECONDITION` removal row | `match` |
| `IMPL-6-DOD-04` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-6` | `PATH=/usr/local/opt/node@22/bin:$PATH python3 -m unittest tests.test_version_consistency` with the exact line removed from `CLAUDE.md`, `AGENTS.md`, and `README.md` | all three lines present → all three deleted | `match` — `23` tests, `4` failed subtests: the mutation regression and the three missing-precondition subtests |
| `IMPL-6-DOD-05` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-6` | same focused suite after exact restoration | three deletions → three exact lines restored | `match` — `23` tests passed |
| `IMPL-6-DOD-06` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-6` | exact Quality gates block | Node guard change → both language blocks green | `match` |

## Probe results

Each managed probe used a temporary source-relative spec, the exact committed code ref `55204f90fe03b353539d399cca4c7050f80f2130`, one bounded owner, measured baseline and mutation actions, and byte-identical restoration. The first IMPL-2 attempt refused before mutation because its temporary spec named the wrong test class; it allocated no lasting state. The corrected single-spec retry is the recorded result below.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-IMPL-1` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-1` | `impl-verify/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IlxuXG5CZWZvcmUgcmVhZGluZyBpbXBsZW1lbnRhdGlvbiBtZWFuaW5nLCByZXBvcnQgYHJlZmVyZW5jZXMvcnVudGltZS1leGVjdXRpb24ubWRgIOKGklxuIiwiYmVmb3JlIjoiIiwibmV3IjoiKipSdW4gdGhpcyBza2lsbCBpbiBhIGZyZXNoIHNlc3Npb24qKiwgbmV2ZXIgdGhlIGltcGxlbWVudGF0aW9uIHNlc3Npb24uIFN0YW5kYWxvbmUsIHdhcm4gYWJvdXRcbnNhbWUtc2Vzc2lvbiBiaWFzOyBhbiBhY3RpdmUgUmV2aWV3IEN5Y2xlIGBydW5gIHJlZnVzZXMgaXQgYmVjYXVzZSBpbmRlcGVuZGVuY2UgaXMgcmVxdWlyZWQuIiwib2xkIjoiKipSdW4gdGhpcyBza2lsbCB0aHJvdWdoIGEgZnJlc2hseSBsYXVuY2hlZCBzdWItYWdlbnQqKiwgbmV2ZXIgdGhlIGltcGxlbWVudGF0aW9uIHNlc3Npb24uIEl0cyBsYXVuY2hcbmNhbGwgY2FycmllcyBleHBsaWNpdCBtb2RlbCBhbmQgZWZmb3J0IHNlbGVjdG9ycyB0aGF0IGNhbGwgYWNjZXB0cyBhbmQgcmV0YWlucyB0aGUgbGF1bmNoIHJlY2VpcHQ7XG5hbiBpbmxpbmUgdG9wLWxldmVsIHNlc3Npb24gY2Fubm90IHNhdGlzZnkgdGhpcyByZXF1aXJlbWVudC4gU3RhbmRhbG9uZSwgd2FybiBhYm91dCBzYW1lLXNlc3Npb25cbmJpYXM7IGFuIGFjdGl2ZSBSZXZpZXcgQ3ljbGUgYHJ1bmAgcmVmdXNlcyBpdCBiZWNhdXNlIGluZGVwZW5kZW5jZSBpcyByZXF1aXJlZC4iLCJ0YXJnZXQiOiJpbXBsLXZlcmlmeS9TS0lMTC5tZCJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref 55204f90fe03b353539d399cca4c7050f80f2130 --owner integrator:piece1-probes --spec .piece1-probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | `match` | `test_impl_verify_requires_a_launched_verifier_with_explicit_selectors` |
| `PROBE-IMPL-2` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-2` | `references/runtime-execution.md` | `probe-payload:v1:eyJhZnRlciI6Ik5vIGRpcmVjdCBzZWN0aW9uL0pTT047IHJlYWxcbjQwLWhleCBgQ29tbWl0YC4iLCJiZWZvcmUiOiIiLCJuZXciOiIiLCJvbGQiOiJUaGUgbWlzc2luZy1jb29yZGluYXRlIGZpZWxkIG9jY3VycyBleGFjdGx5IG9uY2UgYW5kIGNhcnJpZXMgb25lIG5vbi1ibGFuaywgYmFja3RpY2tlZCB0b3AtbGV2ZWxcbmRpcmVjdC1yZWNvcmQgb3IgYGRpcmVjdF9sYXVuY2hfcmVjZWlwdGAga2V5OyBmcmVlIHRleHQgaXMgYmxvY2tlZC4gIiwidGFyZ2V0IjoicmVmZXJlbmNlcy9ydW50aW1lLWV4ZWN1dGlvbi5tZCJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref 55204f90fe03b353539d399cca4c7050f80f2130 --owner integrator:piece1-impl2-fixed --spec .piece1-probe-impl2.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | `match` | `test_pre_admission_block_is_narrow_and_mutually_exclusive` |
| `PROBE-IMPL-3` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-3` | `references/runtime-execution.md` | `probe-payload:v1:eyJhZnRlciI6IlxuXG5MYXVuY2ggdGhlIGZyZXNoIHZlcmlmaWVyIiwiYmVmb3JlIjoiIiwibmV3IjoiIiwib2xkIjoifCBDb2RleCB8IGAkQ09ERVhfSE9NRS9zZXNzaW9ucy88WVlZWT4vPE1NPi88REQ-L3JvbGxvdXQtKi08dGhyZWFkSWQ-Lmpzb25sYDogYHNlc3Npb25fbWV0YS5pZGAsIGB0dXJuX2NvbnRleHQubW9kZWxgLCBgdHVybl9jb250ZXh0LmVmZm9ydGAuIHwgVGhlIHNhbWUgcm9sbG91dCBKU09OTCdzIHRlcm1pbmFsIGBldmVudF9tc2dgL2B0YXNrX2NvbXBsZXRlYDsgYHR1cm5fYWJvcnRlZGAgbWFya3MgYSB3cml0ZXIgdGhhdCBkaWQgbm90IGNvbXBsZXRlLiB8IiwidGFyZ2V0IjoicmVmZXJlbmNlcy9ydW50aW1lLWV4ZWN1dGlvbi5tZCJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref 55204f90fe03b353539d399cca4c7050f80f2130 --owner integrator:piece1-probes --spec .piece1-probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | `match` | `test_direct_admission_maps_both_runtimes_without_vendor_models` |
| `PROBE-IMPL-5` | `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#IMPL-5` | `references/runtime-execution.md` | `probe-payload:v1:eyJhZnRlciI6IlxuXG5FdmVyeSBnZW5lcmF0ZWQgd29ya2VyIHByb21wdCIsImJlZm9yZSI6IiIsIm5ldyI6IiIsIm9sZCI6Ik5vIGNvbW1pdCBtYXkgbGFuZCBiZXR3ZWVuIHRoZSBsYXN0IHdyaXRlcidzIHRlcm1pbmFsIGV2ZW50IGFuZCBhZG1pc3Npb246IGl0IGJlY29tZXMgdGhlIGFkbWl0dGVkXG5IRUFELCBidXQgbm8gYWRtaXR0ZWQgd3JpdGVyIHJvdyBjYW4gdGhlbiBzYXRpc2Z5IHRoZSByZXF1aXJlZCBIRUFEIGVxdWFsaXR5LiBSZWNvdmVyIHdpdGggYSBmcmVzaFxuaW1wbGVtZW50YXRpb24gcmVwb3J0IGZyb20gYSB3cml0ZXIsIHJlc3RvcmluZyBhbiBpbXBsZW1lbnRhdGlvbiB3cml0ZXIgYXMgdGhlIHRlcm1pbmFsIHByb2R1Y2VyXG5vZiB0aGF0IEhFQUQ7IG5ldmVyIGVkaXQgYSBjb21taXR0ZWQgcmVwb3J0LiIsInRhcmdldCI6InJlZmVyZW5jZXMvcnVudGltZS1leGVjdXRpb24ubWQifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref 55204f90fe03b353539d399cca4c7050f80f2130 --owner integrator:piece1-probes --spec .piece1-probes.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | `match` | `test_admission_forbids_a_commit_between_writer_barrier_and_admission` |

The `PROBE-IMPL-5` payload above is the same canonical payload emitted by the runner; Markdown display must preserve its base64 token as one unbroken cell. All four probes reported `match`, observed the predicted set, restored the target, and closed their owner.

## Architectural changes

- **Launched verifier admission:** `impl-verify/SKILL.md` now requires a freshly launched sub-agent with explicit accepted model and effort selectors and explicitly rejects an inline top-level session as evidence.
- **Boundary-derived blocked coordinate:** the report-content guard accepts one named coordinate from the direct admission contract, while the pre-boundary committed blocked report remains valid through an ancestry-derived subject boundary rather than a path exemption.
- **Runtime record map:** `references/runtime-execution.md` now gives dated, runtime-neutral locations and fields for Claude Code and Codex launch receipts and writer terminal records, with a staleness rule.
- **Runtime-neutral economy resolution:** only the GPT column of the `economy` row changed, from literal lower effort tokens to `Luna at its strongest accepted effort`. The economy tier remains emitted and was not removed; the standard row and Claude economy cell are byte-unchanged. The report records that this reverses the researched choice in `docs/audits/operator-findings-20260803-1055.md#OP-02` and that the Codex route now coincides for the first move, without collapsing the vocabulary or escalation ladders.
- **Admission head equality:** the protected-admission section states that no commit may land between the writer barrier and admission and names a fresh implementation report as recovery.
- **Node 22 provenance guard:** `tests/test_version_consistency.py` now guards the exact precondition line and proves its all-three-copy deletion is visible.

## Warnings

- The first baseline used host-installed tooling and exposed the existing version mismatch; the full final gate was rerun with `PYTHONPATH` unset and `/tmp/plumbrule-gate-venv/bin` plus Node 22 first on `PATH`.
- Workstream A did not return a terminal report before it was closed; its shared-tree changes were inspected, the orchestrator ran the focused/full gates, and the resulting commits are the evidence. This is recorded rather than presented as an agent-reported completion.
- The first IMPL-2 probe spec selected a non-existent test class and was refused before allocation; the corrected retry is the measured result. Temporary probe specs were deleted after closeout and no permanent probe spec was added.

## CLAUDE.md Changes Made

- Added the launched-agent admission, runtime-record, missing-coordinate, no-intervening-commit, ancestry-boundary, and runtime-neutral economy gotchas.

## Deviations from plan

- The requested one shared Workstream A agent did not return a terminal report, so the shared-tree orchestrator completed and committed its scope after inspection; no second implementation agent was launched for that overlapping file set.
- The IMPL-2 probe needed one corrected retry after a pre-allocation test-class refusal. The refusal did not mutate or allocate a lasting managed workspace.
- The context-budget fixture required the documented live remeasurement update because the mandatory-path files changed; all five families were remeasured and no ceiling or exemption was changed.
- No version bump was made because none was requested.

## Failed / skipped cards

None. The `13` Python and Node's native skipped tests are suite-declared skips, not card outcomes.

## Follow-up

- **Verify next:** in a freshly launched sub-agent with explicit accepted model and effort selectors run `/impl-verify docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1509-impl-report.md` after this report is committed; the exact report path in that command is this report's final path.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md`
- Scope: `docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md#{IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5,IMPL-6}`
- State: `implemented`
- Evidence: `f40b942ae0d72d7bc6f5c8a731bbda39d511a81a`; final Python `1736/0/13`, Node native receipt `359`, budget `32,904 B`, and finding guard exit `0`
- Next: `/impl-verify docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-report-20260826-1509.md`
