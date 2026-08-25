# Implementation Report — Code Review v15 mediums

**Delivery round:** `none` outside a Review Cycle
**Source:** `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md`, `none`

## Summary

- **Source guide:** `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md`
- **Source report:** `docs/audits/code-review-report-v15.md`
- **Goal doc:** `none`
- **First guide:** `none`
- **Parent cycle:** `none`
- **Severity floor:** `medium`
- **Start profile:** `default`
- **Invocation mode:** `initial/full` with one post-wave repair round
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1`, `#IMPL-2`, `#IMPL-3`, `#IMPL-4`
- **Result commit:** `57f665f482b803883eed96ef7c4279e652d30398`
- **Toolkit version:** `11.0.0`
- **Runtime and workspace mode:** Codex shared working directory. Three initial workers were launched in parallel; the Luna-max repair worker inspected and repaired the shared tree. Agents did not commit; the orchestrator integrated and committed.
- **Reasoning tier applied:** Initial Workstream B used `gpt-5.6-sol` at `ultra` for high reasoning. Initial Workstreams A and C used `gpt-5.6-luna` at `medium` under the guide's standard tier. After the operator changed the standard to Luna's maximum, the next repair round used `gpt-5.6-luna` at `max`, per-agent, with priority service. No degradation or off-table card occurred after that correction.
- **Agent bases:** Initial workers and the Luna-max repair worker reported the expected base `f90f8b6f9927b9c37ea56e2967bb317ab47b7741`; shared-tree edits were integrated into `288315c`, then the deleting-thread edge-case test landed in `57f665f`.
- **Routing receipt:** `full-read` context packets were selected because the guide had no Goal/First-guide/Parent-cycle tuple. Initial route: IMPL-01 to Workstream B, IMPL-02 and IMPL-03 to Workstream A, IMPL-04 to Workstream C; exact guide card refs and source report were supplied. Repair route: `gpt-5.6-luna`, `max`, priority, exact guide and source refs, shared workspace, orchestrator-owned execution and verdict. Expected base was verified before launch. The repair round was the operator-requested escalation from the initial Luna standard setting; no fallback was used.
- **Cost vector:** tokens `unavailable`; money `unavailable`; prompt/context bytes: `0 bytes` recorded by the local orchestration receipt (provider-level prompt bytes were not exposed; no additional local payload bytes were recorded); wall clock included Python baseline `306.9s`, final pinned Python runner `204.0s`, Node serial full suite `81.5s`, `npm ci` `43s`, and the managed probe `5.9s`. Coordination: three initial launches, one repair launch, bounded waits, one agent shutdown after its shared-tree changes were inspected, one managed probe retry after a wrapper import refusal. Every local action remained in the primary checkout.
- **Baseline tests:** Python `1729` tests across `38` modules, `13` skipped; Node baseline was not separately recorded before the wave.
- **Final tests:** Python `1730` tests across `38` modules, `0` failed, `13` skipped (`+1`); Node `359` tests, `354` passed, `0` failed, `5` skipped in the serial full run. Emulator suites: owner `11/11`, anchor `8/8`, domain `1/1`.
- **Branch coverage (changed files):** changed-file-specific percentage was not emitted; project floors passed at `92%` for `references/finding_guard.py`, `89%` for `tools/*`, `83%` for `references/scratch_workspace.py`, and `86%` for `references/review-cycle-phase-contract.py`. The Node executable-quality receipt passed with `359` tests.
- **Mutation score (changed files):** `N/A` — no mutation-score tool is configured.
- **Managed-probe capacity evidence:** owner `integrator:code-review-v15-r2`; limits were `max-live-owners=1`, `max-managed-bytes=1000000000`, `min-free-bytes=1000000000`; conservative estimate was `23,859,200` allocated bytes and `21,094,722` logical bytes; observed managed allocation was `0 → 23,347,200` bytes with free space `2,843,865,088 → 2,820,231,168`; one live owner; result `match`, one baseline and one mutation action, restore verified.
- **Managed-probe owner closeout:** `{"owner":"integrator:code-review-v15-r2","clean":true,"lease_absent":true,"path_absent":true,"registration_absent":true,"proof_error":null}`.
- **Source-integrity evidence:** `0` worktrees beyond the primary from `git worktree list --porcelain`; `0` `impl-save/*` tags from `git tag --list 'impl-save/*'`; `0` `worktree-wf_*` branches from `git branch --list 'worktree-wf_*'`. The same clean post-commit audit returned tracked bytes `0` changed, untracked bytes `0`, index clean, local/shared Git configuration unchanged, and refs `0` temporary lifecycle refs. `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` returned `managed_registered_count: 0`, `managed_path_count: 0`, `allocated_bytes: 0`, `logical_bytes: 0`, `rows: []`, and `violations: []`; repository digest `sha256:e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e`.
- **Final post-join global audit:** `python3 references/finding_guard.py check --root . --base HEAD` exited `0` with `772 findings`, `538 cards`, `105 open`, `735/735` Git-visible artifacts, and `0` changed since base; the scratch-workspace JSON audit above had zero violations.
- **Total cards:** `4` | ✅ `4` | ❌ `0` | ⏸️ `0`
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1` | implemented | `57f665f`; server-time rules and browser/Admin writers, owner `11/11`, anchor `8/8`, domain `1/1` emulator suites, and serial Node `359`-test run |
| `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-2` | implemented | `288315c`; all three byte-identical gate copies, Python contract tests, payload budget, Ruff and mypy |
| `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-3` | implemented | `288315c`; `grep -c 'lineage' docs/tech-debt.md` returned `0`, read instruction and finding guard passed |
| `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4` | implemented | `57f665f`; exact dev-pin contract, host drift failure evidence, pinned-venv green run, and `PROBE-IMPL-04` match with restore verified |

Fix level: inline+warning (2 occurrences) for documentation and backlog cleanup; shared mechanism (3+ occurrences) for the server-time comment write boundary and the manifest-derived dev-toolchain contract.

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `IMPL-01-DOD-01` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1` | message schema emulator case | arbitrary extra message key → exact `hasOnly` and `hasAll` | `match` — refused by owner emulator |
| `IMPL-01-DOD-02` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1` | body-bound emulator cases | unbounded body → `boundedString(body, 1, 4000)` | `match` — 4000 accepted and 4001 refused |
| `IMPL-01-DOD-03` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1` | empty-body and whitespace emulator cases | empty body admitted → non-space lower bound | `match` |
| `IMPL-01-DOD-04` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1` | message update extra-key case | unrestricted author update → affected-key allowlist | `match` |
| `IMPL-01-DOD-05` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1` | chronology forged-earlier case | client ISO timestamp → browser/Admin `serverTimestamp` and `request.time` | `match` |
| `IMPL-01-DOD-06` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1` | owner-rules emulator refusal matrix | untested refusal paths → executable emulator assertions | `match` |
| `IMPL-01-DOD-07` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1` | comment suites and serial `npm run test` | client-time fixtures → server-time fixtures and writers | `match` — serial full run `354/0/5`; one parallel run hit the existing nested-coverage timeout, recorded under deviations |
| `IMPL-01-DOD-08` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1` | pinned Python runner | host-only Python assumptions → pinned venv gate | `match` — `1730` tests, `0` failed |
| `IMPL-01-EDGE-01` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1` | body-bound emulator cases | boundary omitted → exactly 4000 accepted and one over refused | `match` |
| `IMPL-01-EDGE-02` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1` | empty-body and whitespace emulator cases | whitespace treated as content → bounded non-space validation | `match` |
| `IMPL-01-EDGE-03` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1` | Admin bypass fixture | agent writer absent from boundary tests → trusted Admin agent message fixture | `match` |
| `IMPL-01-EDGE-04` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1` | deleting-thread emulator case | deleting parent still writable → parent status check retained and tested | `match` |
| `IMPL-01-TEST-01` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1` | extra-key create and exact create | missing shape boundary → paired refuse/succeed assertions | `match` |
| `IMPL-01-TEST-02` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1` | one-over-bound and one-character body | missing body bound → paired refuse/succeed assertions | `match` |
| `IMPL-01-TEST-03` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1` | create → reply → resolve flow | server-time migration could lock out normal flow → end-to-end emulator path | `match` |
| `IMPL-02-DOD-01` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-2` | gate-block copy contract | omitted Node prerequisite → Node 22 comment above first command | `match` |
| `IMPL-02-DOD-02` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-2` | version consistency contract | one-copy edit → all three byte-identical copies | `match` |
| `IMPL-02-DOD-03` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-2` | skill payload budget | documentation addition risks payload floor → budget remains green | `match` |
| `IMPL-02-DOD-04` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-2` | shell-parsing contract | executable command altered → comment-only line inside fenced block | `match` |
| `IMPL-02-EDGE-01` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-2` | three-copy byte identity | partial copy update → contract refusal | `match` |
| `IMPL-02-EDGE-02` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-2` | shell gate block | comment pasted as command → same command sequence | `match` |
| `IMPL-02-EDGE-03` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-2` | documented observable range | Node line misplaced → line remains above first command | `match` |
| `IMPL-02-TEST-01` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-2` | documented gate copy test | one copy only → all three copies | `match` |
| `IMPL-02-TEST-02` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-2` | CI-to-doc gate contract | docs/workflow command tie changed → tie remains intact | `match` |
| `IMPL-03-DOD-01` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-3` | path sweep of tech-debt | deleted lineage paths retained → only existing paths remain | `match` |
| `IMPL-03-DOD-02` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-3` | documented read instruction | retired lineage command → `finding_guard.py open` | `match` |
| `IMPL-03-DOD-03` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-3` | retained bullet tree check | stale bullets retained → stale lineage sections dropped | `match` |
| `IMPL-03-DOD-04` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-3` | CLAUDE Gotchas sweep | stale Gotchas entry retained → entry removed | `match` |
| `IMPL-03-DOD-05` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-3` | version and skill behaviour contracts | docs edit breaks readers → both suites remain green | `match` |
| `IMPL-03-EDGE-01` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-3` | backlog shape check | dead bullets used as filler → heading and instruction retained | `match` |
| `IMPL-03-EDGE-02` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-3` | session-wrap-up reference check | backlog deleted → file preserved for routing | `match` |
| `IMPL-03-EDGE-03` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-3` | CLAUDE byte and context contracts | stale line removed without reader update → readers pass | `match` |
| `IMPL-03-TEST-01` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-3` | grep and path resolution | lineage count `9` → `0` | `match` |
| `IMPL-03-TEST-02` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-3` | full Python runner | isolated docs cleanup → all Python modules green | `match` |
| `IMPL-04-DOD-01` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4` | derived dev-pin test | hardcoded tool list → manifest-derived exact pins | `match` |
| `IMPL-04-DOD-02` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4` | non-empty subject assertion | empty or hardcoded subject set → derived non-empty set | `match` |
| `IMPL-04-DOD-03` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4` | missing and mismatch branches | silent drift → named skip or mismatch failure | `match` |
| `IMPL-04-DOD-04` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4` | `PROBE-IMPL-04` | pinned ruff version → temporary one-patch pin drift | `match` — exactly the dependency test reddened and restore verified |
| `IMPL-04-DOD-05` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4` | tools coverage report | new contract lowers tools floor → `89%`, floor `83%` | `match` |
| `IMPL-04-DOD-06` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4` | pinned venv dependency module | host-only module → installed-from-dev-extra module | `match` |
| `IMPL-04-EDGE-01` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4` | host dependency contract | installed drift hidden → intentional named failure | `match` |
| `IMPL-04-EDGE-02` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4` | exact-clause parser | non-exact pin → explicit exact-pin assertion | `match` |
| `IMPL-04-EDGE-03` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4` | PyYAML metadata lookup | lowercase project name → normalized distribution lookup | `match` |
| `IMPL-04-TEST-01` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4` | manifest pin managed probe | pin changed in temporary manifest → dependency test reddened | `match` |
| `IMPL-04-TEST-02` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4` | missing-package harness | missing package → named skip | `match` |
| `IMPL-04-TEST-03` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4` | dependency contract module | host-only module → pinned venv module | `match` |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-IMPL-04` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4` | `pyproject.toml` | `probe-payload:v1:eyJhZnRlciI6IlwiLFxuICBcIm15cHk9PTIuMy4wXCIsXG4gIFwiY292ZXJhZ2U9PTcuMTUuMlwiLFxuICBcInB5eWFtbD09Ni4wLjNcIixcbl1cblxuW3Rvb2wuc2V0dXB0b29sc11cbnBhY2thZ2VzID0gW1widG9vbHNcIl1cblxuW3Rvb2wuc2V0dXB0b29scy5keW5hbWljXVxudmVyc2lvbiA9IHsgZmlsZSA9IFwidmVyc2lvbi50eHRcIiB9XG5cblt0b29sLmNvdmVyYWdlLnJ1bl1cbnNvdXJjZSA9IFtcInRvb2xzXCIsIFwicmVmZXJlbmNlc1wiXVxuXG5bdG9vbC5ydWZmXVxudGFyZ2V0LXZlcnNpb24gPSBcInB5MzEyXCJcbmV4dGVuZC1leGNsdWRlID0gW1wiLi9kb2NzXCJdXG5cblt0b29sLnJ1ZmYubGludF1cbnNlbGVjdCA9IFtcIkZcIiwgXCJFNFwiLCBcIkU3XCIsIFwiRTlcIiwgXCJXXCIsIFwiQlwiLCBcIkM0XCIsIFwiVVBcIiwgXCJQRVJGXCIsIFwiUElFXCIsIFwiU0lNXCJdXG5cblt0b29sLm15cHldXG5weXRob25fdmVyc2lvbiA9IFwiMy4xMlwiXG5maWxlcyA9IFtcInRvb2xzXCIsIFwicmVmZXJlbmNlc1wiXVxuaWdub3JlX21pc3NpbmdfaW1wb3J0cyA9IHRydWVcbndhcm5fdW51c2VkX2lnbm9yZXMgPSB0cnVlXG5zdHJpY3QgPSB0cnVlXG4iLCJiZWZvcmUiOiJbYnVpbGQtc3lzdGVtXVxucmVxdWlyZXMgPSBbXCJzZXR1cHRvb2xzPj02OFwiXVxuYnVpbGQtYmFja2VuZCA9IFwic2V0dXB0b29scy5idWlsZF9tZXRhXCJcblxuW3Byb2plY3RdXG5uYW1lID0gXCJwbHVtYnJ1bGVcIlxuZGVzY3JpcHRpb24gPSBcIkEgbGlnaHR3ZWlnaHQsIE1hcmtkb3duLWZpcnN0IHJldmlldyBhbmQgaW1wbGVtZW50YXRpb24gdG9vbGtpdC5cIlxucmVhZG1lID0gXCJSRUFETUUubWRcIlxuZHluYW1pYyA9IFtcInZlcnNpb25cIl1cbnJlcXVpcmVzLXB5dGhvbiA9IFwiPj0zLjEyXCJcbiMgYHJlZmVyZW5jZXMvZmluZGluZ19ndWFyZC5weWAgcmVhZHMgTWFya2Rvd24gd2l0aCBhbiBpbXBsZW1lbnRhdGlvbiBvZlxuIyBDb21tb25NYXJrIHJhdGhlciB0aGFuIHdpdGggYSBzY2FubmVyIG9mIGl0cyBvd24sIHNvIHRoaXMgaXMgYSBydW50aW1lXG4jIGRlcGVuZGVuY3kgb2YgdGhlIGNoZWNrZXIgYW5kIG5vdCBhIGRldiBleHRyYS4gSXQgcHVsbHMgaW4gYG1kdXJsYCBhbmRcbiMgbm90aGluZyBlbHNlLlxuI1xuIyBUaGUgY2VpbGluZyAoYElWLTA2YCkgc2l0cyBhdCB0aGUgbmV4dCBtYWpvciBhbmQgbm90IGxvd2VyLCBiZWNhdXNlIHRoZVxuIyBlbnZpcm9ubWVudCB0aGlzIHRvb2xraXQgaXMgbWVhc3VyZWQgaW4gcmVzb2x2ZXMgNC4yLjAgdG9kYXk6IGEgYDw0YCBib3VuZFxuIyB3b3VsZCBkZWNsYXJlIGEgcmFuZ2UgZXhjbHVkaW5nIHRoZSBvbmx5IHZlcnNpb24gYW55dGhpbmcgaGVyZSBoYXMgYmVlbiBydW5cbiMgYWdhaW5zdC4gSXQgaXMgdGhlIGNvYXJzZSBoYWxmIG9mIHRoZSBndWFyZCBhbmQgY2Fubm90IGJlIHRoZSB3aG9sZSBvZiBpdCDigJRcbiMgdGhlIGd1YXJkIHJlYWNoZXMgcGFzdCB0aGUgcHVibGljIEFQSSAoYG1hcmtkb3duX2l0LnJ1bGVzX2Jsb2NrLnN0YXRlX2Jsb2NrYCxcbiMgYG1hcmtkb3duX2l0LnJ1bGVzX2NvcmVgLCBhbmQgYFN0YXRlQmxvY2tgJ3Mgb3duIGxpbmUgbWFya3MpLCBhbmQgdGhhdCBzdXJmYWNlXG4jIG1heSBtb3ZlIGluc2lkZSBhbnkgcmFuZ2UgYSB2ZXJzaW9uIHNwZWNpZmllciBjYW4gZXhwcmVzcy4gVGhlIGVhcmx5IHdhcm5pbmdcbiMgYSByYW5nZSBjYW5ub3QgZ2l2ZSBpcyBgdGVzdHMvdGVzdF9kZXBlbmRlbmN5X2NvbnRyYWN0LnB5YCwgd2hpY2ggZGVyaXZlcyB0aGVcbiMgc3VyZmFjZSBmcm9tIHRoZSBndWFyZCdzIG93biBBU1QgYW5kIHJlc29sdmVzIGV2ZXJ5IHBpZWNlIG9mIGl0IGFnYWluc3QgdGhlXG4jIGluc3RhbGxlZCBsaWJyYXJ5LlxuZGVwZW5kZW5jaWVzID0gW1xuICBcIm1hcmtkb3duLWl0LXB5Pj0zLDw1XCIsXG5dXG5cbltwcm9qZWN0Lm9wdGlvbmFsLWRlcGVuZGVuY2llc11cbiMgYHB5eWFtbGAgaXMgdGVzdC1vbmx5OiBpdCBwYXJzZXMgYGRlc2lnbi1wcm90b3R5cGUvdGVtcGxhdGVzL3Byb3RvdHlwZS1yZWZyZXNoLnltbGBcbiMgYXMgdGhlIHN0cnVjdHVyZWQgZG9jdW1lbnQgaXQgaXMsIGluIGB0ZXN0cy90ZXN0X3Byb3RvdHlwZV9yZWZyZXNoX3dvcmtmbG93X2NvbnRyYWN0LnB5YFxuIyBhbmQgaW4gdGhlIHBhaXJlZC1hcmNoaXRlY3R1cmUgYXNzZXJ0aW9ucyBvZiBgdGVzdHMvdGVzdF9kZXNpZ25fcHJvdG90eXBlX3N0YWtlaG9sZGVyX2xvb3AucHlgLlxuIyBJdCBpcyBuZXZlciBpbXBvcnRlZCBieSBgcmVmZXJlbmNlcy9maW5kaW5nX2d1YXJkLnB5YCBvciBieSBhbnl0aGluZyBlbHNlIHRoYXRcbiMgcnVucyBhdCBvcGVyYXRvciBpbnN0YWxsIHRpbWUg4oCUIGBwcm9qZWN0LmRlcGVuZGVuY2llc2Agc3RheXMgdGhlIHNpbmdsZSBydW50aW1lXG4jIGVudHJ5IGB0ZXN0cy90ZXN0X2RlcGVuZGVuY3lfY29udHJhY3QucHlgIHBpbnMsIGFuZCB0aGlzIGNvbW1lbnQgaXMgdGhlIHNob3J0XG4jIHZlcnNpb24gb2YgdGhlIHJlYXNvbmluZyBgZG9jcy9pbXBsLWd1aWRlcy9vcGVyYXRvci1maW5kaW5ncy0yMDI2MDgwNi0yMTE5LWltcGwtZ3VpZGUtMjAyNjA4MDYtMjE1OC5tZGBcbiMgKGBJTVBMLTNgKSByZWNvcmRzIGluIGZ1bGw6IGEgc2Vjb25kIHJ1bnRpbWUgZGVwZW5kZW5jeSB3b3VsZCByZXdyaXRlIHRoZSB3aG9sZVxuIyBpbnN0YWxsIHN0b3J5IGZvciBhIHRlc3QncyBiZW5lZml0LCBhbmQgYSB0ZXh0LWxldmVsIHN3ZWVwIGNhbm5vdCBleHByZXNzIFwibm9cbiMgd3JpdGUgcGVybWlzc2lvbiBzdXJ2aXZlcywgaG93ZXZlciB0aGUgbWFwcGluZyBpcyBzcGVsbGVkXCIuXG5kZXYgPSBbXG4gIFwiIiwibmV3IjoicnVmZj09MC4xNi4xIiwib2xkIjoicnVmZj09MC4xNi4wIiwidGFyZ2V0IjoicHlwcm9qZWN0LnRvbWwifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref 288315c3b5d559eebdc8e5048e2c0556e4f2701c --owner integrator:code-review-v15-r2 --spec .verify-probes/impl4-probe.json --overlay .verify-probes/impl4-runner.py --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 1000000000 --timeout 3600 --json` | `match` | `test_the_installed_dev_tools_match_the_declared_exact_pins` |

The first probe attempt refused before mutation because the temporary runner did not put the clone root on `sys.path`; it allocated no lasting state. The corrected retry above measured baseline and mutation, restored the target byte-identically, and closed the owner cleanly.

## Architectural changes

Two shared mechanisms were introduced:

- **Server-time comment chronology:** Firestore rules require `createdAt` and `updatedAt` to equal `request.time`; browser and Admin writers now use `serverTimestamp()`, and emulator message fixtures update the parent thread in the same batch.
- **Manifest-derived dev-toolchain contract:** the Python test derives every exact `optional-dependencies.dev` pin, normalizes distribution names through `importlib.metadata`, skips missing packages by name, and fails mismatches with the pin and installed version.

## Warnings

- The published parallel `npm run test` can occasionally exceed the existing 300-second nested coverage budget under contention; the serial full run and standalone `npm run test:coverage` both passed. This is retained as a gate-runtime warning, not hidden by changing the gate.
- `PYTHONPATH` can shadow a venv's pinned distributions; use the pinned venv with `PYTHONPATH` unset and its `bin` directory first when reading the dependency contract.

## CLAUDE.md Changes Made

- Added the Node 22 precondition comment to the identical gate block in `CLAUDE.md`, `AGENTS.md`, and `README.md`.
- Removed the stale `CR-04` Gotchas entry and added the server-time fixture and pinned-venv gotchas.

## Deviations from plan

- Route (b) was selected for IMPL-01 after reading all writers: browser thread/message create, reply, resolve, delete, orphan updates, and the Admin apply writer now use server timestamps; rules compare against `request.time`. This is stronger than accepting forgeable client ISO strings and required fixture batches to update the parent timestamp.
- The initial standard workers used Luna `medium` before the operator clarified the required standard. The immediate repair round used `gpt-5.6-luna` at `max`, exactly as requested; its five-file repair was integrated before the final commit.
- The host intentionally remains red for IMPL-04 until pinned installs are used: it reports `ruff 0.16.2` versus `0.16.0` and `coverage 7.15.4` versus `7.15.2`. The correctly installed venv is green, so the failing host observation is retained as evidence rather than suppressed.
- One ordinary parallel Node invocation hit the existing nested coverage timeout after `npm ci`; the same full suite passed serially with `354/0/5`, and standalone native coverage passed with a `359`-test receipt.
- No version bump was made because no approval was requested. No new permanent probe spec was added; the managed probe used temporary overlay inputs and left the repository clean.

## Failed / skipped cards

None.

## Follow-up

- **Verify next:** in a fresh session run `/impl-verify docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-impl-report-20260826-0003.md` using these exact paths.
- Run `/redo-code-review` after a major wave.

## Handoff

- Source: `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md`
- Scope: `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#{IMPL-1,IMPL-2,IMPL-3,IMPL-4}`
- State: `implemented`
- Evidence: `57f665f` — pinned Python `1730/0`, serial Node `354/0/5`, owner `11/11`, anchor `8/8`, domain `1/1`, and `python3 references/finding_guard.py check --root . --base HEAD` exit `0`
- Next: `/impl-verify docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-impl-report-20260826-0003.md`
