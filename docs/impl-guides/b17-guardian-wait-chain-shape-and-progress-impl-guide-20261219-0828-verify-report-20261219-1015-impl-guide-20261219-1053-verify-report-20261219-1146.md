# Implementation Verification Report

**Delivery round:** 2 of 5
**Source:** `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053.md`, `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053-impl-report-20261219-1145.md`, `none`

## Verification moment
- **Date:** 2026-12-19 11:46:00
- **Branch:** `claude/b17-guardian-wait-chain-shape-and-progress-20261219` (read from the dispatch's dedicated clean checkout at the same commit, detached)
- **Commit:** `c21b43f9446c7ddbd693367f1567854fe2825456` — docs: report B-17 IV-01 implementation and round 2 integration measurements
- **Impl guide:** `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053.md`
- **Implementation report:** `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053-impl-report-20261219-1145.md`
- **Goal doc:** `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-goal.md`
- **First guide:** `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261219-0820.md`
- **Severity floor:** low
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053.md#IMPL-1`
- **Source reports:** `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 16.12.95
- **Reasoning tier applied:** verifier `standard`/`promoted` (required `standard`), `claude-opus-5-5` at effort `high` from its native launch record; final implementing rung recorded by the implementation report: economy tier, default profile, writer's native record `claude-haiku-5-5` / `medium`.
- **Protected admission:** `resolved_model=claude-opus-5-5`; `resolved_effort=high`; `expected_base=c21b43f9446c7ddbd693367f1567854fe2825456`; `no_history_run_id=a624d1f3a784ba3cc`; `execution_owner=verifier:b17r2v1`; `verdict_owner=verdict:b17r2v1`
- **Round evidence collection:** `/Users/botmateusz/.claude/skills-runtime/bin/python3 /Users/botmateusz/workspaces/claude/claude-skills-b17/tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills-b17 --guide docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053.md --wave 1 --admitted-head c21b43f9446c7ddbd693367f1567854fe2825456 --capture /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b17-r2/launch-verify/capture-integration-final.json --integration-only --cards IMPL-1 --verification docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015.md` exit 0 against admitted HEAD `c21b43f9446c7ddbd693367f1567854fe2825456`, unioned with the wave collection `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b17-r2/collect.json`; `round_evidence.py admitted-state --probe` over both exit 0; `round_evidence.py admitted-state` with this verifier's native record exit 0; `protected_runtime_record.py --validate` on the produced record exit 0 (`valid`).
- **Routing receipt:** source `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015.md` (IV-01 open); route `independent verification` / authority `final` / rung `standard` / start profile `promoted`; expected base and started HEAD `c21b43f9446c7ddbd693367f1567854fe2825456`; workspace: dedicated clean checkout `/private/tmp/claude-501/s/958238884689/scratchpad/lv2/target` read-only, measurements in verifier-owned clones of it under `verifier_scratch`; execution owner `verifier:b17r2v1`, verdict owner `verdict:b17r2v1`; no fallback, no escalation.
- **Cost vector:** tokens and spend `unavailable` (runtime does not expose them to the verifier); wall clock from admission `2026-12-19T10:38:07Z` to this draft about 10 min; coordination: one verifier, no sub-agents; local counts: 3 managed probe mutations, 3 source readings, 5 DoD readings at the verified commit plus 2 at the guide commit, 1 subtest-level masking reading, 1 negative-control run, 0 whole-tree gate runs (both reused); prompt/context bytes: 37118 B.
- **Managed-probe capacity evidence:** limits `--max-live-owners 2 --max-managed-bytes 2000000000 --min-free-bytes 5000000000`; estimate 121,683,968 B allocated (112,906,557 B logical) by `git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead`; pre/post managed bytes 0 / 0 (audit); live-owner concurrency 1; batch-1 admitted with `external-temporary-storage`, 3 restorations verified, no refusal.
- **Managed-probe owner closeout:** owner `verifier:b17r2v1`; batch-1 `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true, "resource_path_absent": true}`.
- **Source-integrity evidence:** probe repository (verifier clone of the target at `c21b43f9`): status, index, refs, `.git/config`, worktree list, tracked bytes (112,904,122), untracked bytes (1,874, the spec) and Git administration listing digests identical before and after the batch; the dispatch checkout `/private/tmp/claude-501/s/958238884689/scratchpad/lv2/target` stayed at `c21b43f9` with an empty `git status --short` throughout.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills-b17/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b17-r2/launch-verify/verifier/m --assert-clean --json` exit 0: `managed_path_count` 0, `managed_registered_count` 0, `allocated_bytes` 0, `rows` [], `violations` [].

## Protected independent admission

```json
{"admission_started_at":"2026-12-19T10:38:07.647Z","admitted_writer_rows":[{"final_head":"4f8c8a7b226ea73f7d121371b0f7304e205bd1f0","joined_at":"2026-12-19T10:09:55.406248+00:00","owner":"aacbb56d94352b694","terminal_receipt":{"actual_changed_paths":["tests/test_round_close.py"],"cards":["IMPL-1"],"collector_status":"normal","expected_base":"069072cfda02ae734a612bc078579f036583b396","final_head":"4f8c8a7b226ea73f7d121371b0f7304e205bd1f0","owner":"aacbb56d94352b694","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"c21b43f9446c7ddbd693367f1567854fe2825456","joined_at":"2026-12-19T10:37:15.664973+00:00","owner":"orchestrator:integration-final-c21b43f9446c","terminal_receipt":{"actual_changed_paths":["docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053-impl-report-20261219-1145.md"],"cards":[],"collector_status":"normal","expected_base":"4f8c8a7b226ea73f7d121371b0f7304e205bd1f0","final_head":"c21b43f9446c7ddbd693367f1567854fe2825456","owner":"orchestrator:integration-final-c21b43f9446c","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"4f8c8a7b226ea73f7d121371b0f7304e205bd1f0","joined_at":"2026-12-19T10:09:55.855051+00:00","owner":"orchestrator:integration-w1-4f8c8a7b226e","terminal_receipt":{"actual_changed_paths":["tests/test_round_close.py"],"cards":[],"collector_status":"normal","expected_base":"069072cfda02ae734a612bc078579f036583b396","final_head":"4f8c8a7b226ea73f7d121371b0f7304e205bd1f0","owner":"orchestrator:integration-w1-4f8c8a7b226e","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"claude-opus-5-5","admitted_writer_owners":["aacbb56d94352b694","orchestrator:integration-final-c21b43f9446c","orchestrator:integration-w1-4f8c8a7b226e"],"execution_owner":"verifier:b17r2v1","expected_base":"c21b43f9446c7ddbd693367f1567854fe2825456","issued_at":"2026-12-19T10:38:07.647Z","no_history_run_id":"a624d1f3a784ba3cc","verdict_owner":"verdict:b17r2v1"},"dispatch_payload_binding":{"envelope_sha256":"aa9301949dd4c2a4306d34faae80c4d5aa4dab6a6a921b58a4818287a10a579d","expected_base":"c21b43f9446c7ddbd693367f1567854fe2825456","instruction_sha256":"f69a67d50a825127a385c9a43565ab82d93376ea4626629610d93e997313c3c2","native_message":"opaque","payload_bytes":37118,"payload_encoding":"plaintext-utf8","payload_sha256":"da1e5e874ef209c51c01aa696e9fcadf9a4862bb6a01abd5356929c890241cfd","protocol_sha256":"eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":25228,"path":"docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053.md","sha256":"363c1ee006984ac58c3359836e1bba772fe3f9009808f9dc0385d71406c10f89"},{"bytes":46648,"path":"docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053-impl-report-20261219-1145.md","sha256":"0b62dd5cdeae0750e42f9533cdce92573a871c45ed8f32a0523dae5e1c81b2b6"},{"bytes":56919,"path":"docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015.md","sha256":"9b55a1015dc5e150dff0b453efc777802cd17de53c144dcfc86e31be0e9748fc"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills-b17"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"high","verifier_resolved_model":"claude-opus-5-5"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0; tests 7482/7482 (`Ran 7482 tests in 515.4s across 195 modules (0 failed)`, empty `Failing records:`); reused from `4f8c8a7b226ea73f7d121371b0f7304e205bd1f0` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b17-r2/launch-verify/gate-environment.json` SHA-256 `fd1fe238ecdd7643c04ea3a20e17fbbeb7d1f92af41bd9b89c8bafe2fa492c00` per gate-reuse (`full-gate-reuse-v3`, `reusable` true, no mismatch; the only change to `c21b43f9` is the receipted implementation report); log 18,439 B, SHA-256 `f514142c0063da42c4b640aa817646c288f0b03b1852ec9accd91334f591b818`, re-hashed by this verifier |
| quality gates | PASS | `/bin/sh /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b17-r2/close-round/quality-gates.sh` exit 0; stages 12/12 (the suite above plus five coverage floors, lossless check, payload budget, ruff format, ruff check, mypy, shellcheck, each `EXIT=0`, `QUALITY GATES OK`); reused from `4f8c8a7b226ea73f7d121371b0f7304e205bd1f0` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b17-r2/launch-verify/gate-environment.json` SHA-256 `fd1fe238ecdd7643c04ea3a20e17fbbeb7d1f92af41bd9b89c8bafe2fa492c00` per gate-reuse (`full-gate-reuse-v3`, `reusable` true, no mismatch); log 8,377 B, SHA-256 `feeb537545bbf14310496a0085b7f11a1bbc32deb19c7c98fb8a0d6f3ec0d7fb`, re-hashed by this verifier |
| holistic audit | PASS | `## Holistic audit`; completed independent walk at `c21b43f9446c7ddbd693367f1567854fe2825456`, emitting no finding |

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 1 |
| ✅ Implemented | 1 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 9 |
| DoD points met | 9 (100%) |
| Tests required | 3 |
| Tests existing | 3 (100%) |
| Tests passing | 7482 / 7482 |
| Falsifiability samples recorded | 1 of 1 walked cards |
| Branch coverage (changed files) | N/A (changed file is a test module; published floors passed on the combined dataset) |
| Mutation score (changed files) | 3 of 3 managed mutations reddened their sampled test |
| New findings (holistic audit) | 0 |

## Completion score: 100%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053.md#IMPL-1` | verified | `4f8c8a7b`; IV-01 reading `[1, 1]` at `c21b43f9` (`[0, 0]` at guide commit `7c45223f`); per-shape reading names exactly the two masking cases and the one backtick case; managed probes `P1-1`..`P1-3` match; class `OK` (10 tests) |

## Verification chain

- Report under test: `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053-impl-report-20261219-1145.md`
- Previous verification-chain head: none
- New head: `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053-verify-report-20261219-1146.md`
- Attempted set: `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053.md#IMPL-1`
- Re-measured set: `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053.md#IMPL-1`
- Cumulative verified set: `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053.md#IMPL-1`

---

## Probe results

Probe batch `batch-1`: `python3 /Users/botmateusz/workspaces/claude/claude-skills-b17/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b17-r2/launch-verify/verifier/m --ref c21b43f9446c7ddbd693367f1567854fe2825456 --owner verifier:b17r2v1 --spec verifier-probes/impl-1.json --capability external-temporary-storage --max-live-owners 2 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --json`

The probe repository is a verifier-owned clone of the dispatch checkout at the exact commit, because the dispatch checkout is read-only for this verifier and a spec must be a source file there. The spec is an untracked input. `external-temporary-storage` was requested up front because round 1's identical subject refused without it (`temp-root-contained:`).

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `P1-1` | `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053.md#IMPL-1` | `tools/round_close.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgbGluZXMgPSBhY3Quc3BsaXRsaW5lcygpXG4iLCJvbGQiOiIgICAgICAgIGxpbmVzID0gcmVwb3J0X3ByZWZsaWdodC5fdmlzaWJsZShhY3QpXG4iLCJ0YXJnZXQiOiJ0b29scy9yb3VuZF9jbG9zZS5weSJ9` | `batch-1 --spec verifier-probes/impl-1.json` | match | `test_unsupported_act_shapes_leave_today_s_rendering` |
| `P1-2` | `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053.md#IMPL-1` | `tools/round_close.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiIsIm9sZCI6IiAgICAgICAgICAgIG9yIHJlLmZ1bGxtYXRjaChyXCJgW15gXFxuXStgXCIsIGxhdGVzdFswXSkgaXMgTm9uZVxuIiwidGFyZ2V0IjoidG9vbHMvcm91bmRfY2xvc2UucHkifQ` | `batch-1 --spec verifier-probes/impl-1.json` | match | `test_unsupported_act_shapes_leave_today_s_rendering` |
| `P1-3` | `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053.md#IMPL-1` | `tools/round_close.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgbGluZXMgPSByZXBvcnRfcHJlZmxpZ2h0Ll9ndWFyZCgpLl9kcm9wX3F1b3RlZCgqcmVwb3J0X3ByZWZsaWdodC5fZ3VhcmQoKS5fcmVhZF9tYXJrZG93bihhY3QpKVxuIiwib2xkIjoiICAgICAgICBsaW5lcyA9IHJlcG9ydF9wcmVmbGlnaHQuX3Zpc2libGUoYWN0KVxuIiwidGFyZ2V0IjoidG9vbHMvcm91bmRfY2xvc2UucHkifQ` | `batch-1 --spec verifier-probes/impl-1.json` | match | `test_unsupported_act_shapes_leave_today_s_rendering` |

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053.md#IMPL-1` | 3 | 3 (S = ceil(sqrt(3)) = 2, all three taken) — subtests `multi-line comment around the field`, `strikethrough across the canonical field`, `quoted path that trims to the report` of `test_unsupported_act_shapes_leave_today_s_rendering` | `P1-1` `tools/round_close.py` `lines = report_preflight._visible(act)` → `lines = act.splitlines()`; `P1-2` the backtick-check line `or re.fullmatch(...)` deleted; `P1-3` `_visible(act)` → `_guard()._drop_quoted(*_guard()._read_markdown(act))` (block quoting kept, inline comment/strikethrough masking removed) (singleton, no evidence plan; G=3, C=1, F=0) | `P1-1`, `P1-2`, `P1-3`: `test_unsupported_act_shapes_leave_today_s_rendering` each; subtest attribution measured separately: `P1-1` fails the comment and strikethrough cases, `P1-2` the quoted-path case, `P1-3` the strikethrough case alone | byte-identical (3 restorations verified) |

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---------|----------|-----------|-----------------|
| `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015.md#IV-01` | `python3 -c "import subprocess as S,sys,tempfile,pathlib as P;codes=[];[codes.append((lambda d:(S.run(['git','clone','-q','.',d],check=True),(lambda f,t:(f.write_text(t.replace(old,new,1)) if t.count(old)==1 else sys.exit('mutation site moved')))(P.Path(d,'tools/round_close.py'),P.Path(d,'tools/round_close.py').read_text()),S.run([sys.executable,'-m','unittest','tests.test_round_close.PreVerifyStoppedProgressTests'],cwd=d,capture_output=True).returncode)[2])(tempfile.mkdtemp())) for old,new in (('lines = report_preflight._visible(act)','lines = act.splitlines()'),('latest[0]) is None','latest[0]) is None and False'))];print(codes)"` | `[1, 1]` | `c21b43f9446c7ddbd693367f1567854fe2825456` |

---

## Per-card verification

### IMPL-1 — Give the act reader's hidden-line and unbackticked-path shapes negative neighbours only their own mechanism rejects ✅

**Status:** Three cases were added to `test_unsupported_act_shapes_leave_today_s_rendering`, and each is rejected by exactly one mechanism of `tools/round_close.py::_pre_verify_stopped`. The 13 existing cases are unchanged, and IV-01's observable moved from `[0, 0]` to its target `[1, 1]`.

**DoD checklist:**
- [x] Reading 1 (IV-01's own reading) prints `[1, 1]`. Re-run by this verifier in a clone at `c21b43f9`, exit 0. The same command printed `[0, 0]` at the guide commit `7c45223f`.
- [x] Reading 2 prints `[] | ['multi-line comment around the field', 'strikethrough across the canonical field'] | ['quoted path that trims to the report']` at `c21b43f9`, exit 0. At `7c45223f` it printed `[] | [] | []`.
- [x] Reading 3 prints `13 0 ['multi-line comment around the field', 'quoted path that trims to the report', 'strikethrough across the canonical field']`, exit 0.
- [x] Reading 4 prints `362 0`, exit 0.
- [x] Reading 5 prints `OK` (`Ran 10 tests`), exit 0.
- [x] No production file changes. `git diff --stat 7c45223f c21b43f9` lists the cycle ledger, the implementation report and `tests/test_round_close.py`, and the test module is the only non-lifecycle path.
- [x] `tests.test_lightweight_contract` reads `145 tests ok` in the reused integrated whole-tree run at `4f8c8a7b`. `c21b43f9` differs from it only by the receipted implementation report.
- [x] `ruff format --check`, `ruff check` and `mypy` show gates 08, 09 and 10 at `EXIT=0` in the reused quality-gate log.
- [x] Every existing test passes: 7482/7482 with empty `Failing records:`, and the published block reads `QUALITY GATES OK` at the result commit.

**Tests:**
- Unit: ✅ 3/3 new subtests exist and pass. Each reddens under its own mechanism's removal only. Masking removal fails the two hidden-line cases and the backtick-check removal fails the quoted-path case (reading 2). Removing only the inline comment/strikethrough masking, with block quoting kept, fails `strikethrough across the canonical field` alone (verifier reading, same harness as reading 2).
- Integration: ✅ IV-01's reading prints `[1, 1]`.
- E2E: N/A.

**Edge cases:**
- ✅ With the masking in place, each new act leaves round 1 `running`, and `Rounds detail:` reads `round 1: running — …` then `round 2: done — …`. The existing `assert_running` asserts both, and the class passes.
- ✅ Cross-mechanism independence holds. Neither hidden-line act turns under the backtick removal, and the quoted-path act does not turn under the masking removal (reading 2).
- ✅ The strikethrough neighbour moved from a bulleted line to the canonical `## RESUME-01` form, and that move is sound. A `~~` pair is masked only within one paragraph, so it cannot wrap a whole bulleted `- **Latest implementation:**` line without starting the line. The prefix check already refuses such a line, which is exactly the defect the old "hidden by strikethrough" case shows. The canonical form keeps the source requirement: a strikethrough-hidden field that only the masking rejects (`P1-3`).
- ✅ The 13 existing cases keep their names and inputs (reading 3) and stay in the class.

**Architecture:** ✅ Test-only change inside the one existing test's `cases` mapping. No production, helper or fixture change.

**Convention fit:** ✅ — the subject adds no symbol, only test inputs. It reuses `bulleted`, `seed`, `assert_running` and the existing `good`/`latest`/`first` locals: `grep -n "def bulleted\|def assert_running\|def seed" tests/test_round_close.py` → hits. The literals are the test's own inputs, which are not a miss.

**Notes:** IV-01 declared `Class: singular`, so no class sweep or class negative control is owed. Its declared negative control was re-run: a committed clone that respelled the masking line `lines = list(report_preflight._visible(act))` made the reading print `mutation site moved` and exit 1.

---

## Holistic audit

### Consistency across cards — ✅
The guide has one card, so no cross-card conflict is possible. The new cases add no duplicate reader or fixture. They extend the one test that pins the act reader's out-of-scope shapes.

### Regressions — ✅
Both global gates are reused from the integrated runs at `4f8c8a7b`, with `gate-reuse` v3 under the launch's environment file (`reusable` true, no identity mismatch). The only path changed since then is the receipted implementation report. Result: 7482 tests, 0 failed, matching the 7,482 baseline at `39fc89fa`. The published block passed 12/12 stages. No earlier verification of this guide exists, so no downgrade applies. The first guide's IMPL-1 to IMPL-3 stay verified: the only code change in this round is a test module, and its two-file test-id census reads `362 0`.

### Missed aspects — ✅
The guide's only source finding, IV-01, is carded and its reading reaches target. The guide's triage left the `Reach: none` default-`rejected` proposal open for the operator, and carding the IV supersedes that proposal. The source verification carries no other open finding of this lineage: `finding_guard.py open` lists only IV-01, as `not verified`.

### Implementation cleanliness — ✅
The diff has no debug code, TODO or commented-out code. `version.txt`, `CHANGELOG.md` and the install are untouched. Gate 07 of the reused quality run reads orchestration code at 4,380,108 B against a 4,420,000 B limit, and the largest `SKILL.md` at 47,484 B.

### Quality metrics — ✅
No per-file coverage or mutation script is configured, and the changed file is a test module. The combined dataset's five published floors passed. Managed mutation sampling: 3 of 3 mutations reddened their predicted test.

### Security & performance of new code — ✅
Only test inputs were added, with no new input surface. The three subtests add three fixture seeds (git init and commit) to a class the full run timed at 93.2 s for `tests.test_round_close`.

---

## Findings (sorted by severity)

No new target finding. IV-01, the source of this guide's only card, closes through that card's `verified` row above. No other earlier IV of this chain is open.

## Diff review evidence

```json
{"comment_decisions":[],"judgments":[{"decision":"pass","evidence":"Each of the three new cases is rejected by exactly one mechanism of tools/round_close.py _pre_verify_stopped: re-measured at c21b43f9, masking removal fails only the multi-line comment and strikethrough cases, inline-only masking removal fails only the strikethrough case, the backtick check disabled fails only the quoted-path case; the guide's switch of the strikethrough neighbour to the canonical RESUME-01 form is sound because a bulleted field line starting with ~~ is already refused by the prefix check.","rule":"Think Before Coding","subject":"tests/test_round_close.py test_unsupported_act_shapes_leave_today_s_rendering"},{"decision":"pass","evidence":"Eleven added lines extend the existing cases mapping and reuse good, latest, first and the existing assert_running(self.seed(act=act)) loop; no new test method, helper, fixture or constant.","rule":"Simplicity First","subject":"tests/test_round_close.py test_unsupported_act_shapes_leave_today_s_rendering"},{"decision":"pass","evidence":"Between the guide commit 7c45223f and c21b43f9 the only non-lifecycle path changed is tests/test_round_close.py; the 13 earlier case names and inputs are unchanged (AST census 13 0) and the two test modules keep all 362 test ids.","rule":"Surgical Changes","subject":"tests/test_round_close.py"},{"decision":"pass","evidence":"IV-01's reading prints [1, 1] at c21b43f9 against [0, 0] at the guide commit; managed probes P1-1, P1-2, P1-3 each match with test_unsupported_act_shapes_leave_today_s_rendering reddened and byte-identical restoration.","rule":"Goal-Driven Execution","subject":"tests/test_round_close.py PreVerifyStoppedProgressTests"}],"measurement":{"base":"069072cfda02ae734a612bc078579f036583b396","changed_paths":[{"base":null,"head":{"blob_oid":"eb116625a827b1ce7d89cdb9bb81a1ee3f44a819","bytes":46648,"sha256":"0b62dd5cdeae0750e42f9533cdce92573a871c45ed8f32a0523dae5e1c81b2b6"},"old_path":null,"path":"docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053-impl-report-20261219-1145.md","status":"A"},{"base":{"blob_oid":"6c1bada62d2d284d19350d278052ab4a86400b36","bytes":355092,"sha256":"451a984c88ae465138c4b83c57bd998d8ba29e0b493b8f53ef742cd22cc9fc84"},"head":{"blob_oid":"a142ccb937e7eedbe7898585842aec6554f8bea3","bytes":355645,"sha256":"3e8dc085b873cc8d7a4ad53e09d352ff7b531939304b006f275b0d9a582c3096"},"old_path":"tests/test_round_close.py","path":"tests/test_round_close.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"a142ccb937e7eedbe7898585842aec6554f8bea3","bytes":355645,"sha256":"3e8dc085b873cc8d7a4ad53e09d352ff7b531939304b006f275b0d9a582c3096"},"metrics":{"code_lines":8176,"comment_lines":149,"comment_to_code":"149/8176","longest_comment_block":{"end":1925,"lines":5,"start":1921},"parser":"python-tokenize"},"path":"tests/test_round_close.py","status":"M"}],"head":"c21b43f9446c7ddbd693367f1567854fe2825456","repository_distribution":{"longest_comment_block":{"count":289,"max":107,"median":"2/1","p90":11},"ratio":{"count":289,"max":"127/188","median":"3/289","p90":"3/49"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

Probe results: 3 match, 0 mismatch. Card outcomes: IMPL-1 `verified`, cumulative 1 of 1. Formally open refs: none from this guide. IV-01 closes with its card. Product effect confirmed independently: IV-01's reading prints `[1, 1]` at `c21b43f9`, against `[0, 0]` at the guide commit.

- ✅ **Implementation complete** — cumulative closure covers every target card, no target IV is open, and all global checks are green.

## Suggested CLAUDE.md Updates

None.

## Handoff
- Source: `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053.md`, `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053-impl-report-20261219-1145.md`, `none`
- Scope: `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015-impl-guide-20261219-1053.md#IMPL-1`
- State: `verified`
- Evidence: `c21b43f9446c7ddbd693367f1567854fe2825456`; IV-01 reading `[1, 1]`; managed probes batch-1 `P1-1`..`P1-3` match; published gate reused from `4f8c8a7b` exit 0 (7482 tests)
- Next: `none`
