# Implementation Verification Report — typed Cycle A continuation rehydration

**Delivery round:** 1 of 5

## Verification moment

- **Date:** 2026-08-21 04:16:00 +0200
- **Branch:** main
- **Commit:** `11f7b2fb1fecb697cf3576a758bf108f66bdbdda` — docs: record Cycle A continuation implementation
- **Impl guide:** `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200-impl-report-20260821-0323.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-capability-20260821-0200.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01`, `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-02`
- **Source reports:** `docs/audits/operator-findings-20260821-0156-cycle-a-continuation-rehydration.md`
- **Reviewer:** Codex (`impl-verify` skill), fresh independent verifier
- **Toolkit version:** 10.0.0
- **Reasoning tier applied:** implementing workstream: `high` / `default`, session-resolved in the implementation report as `gpt-5.6-sol` at `ultra` effort; verification: `high` / `default`, inherited Codex collaboration session with no explicit child model or effort override exposed. Both ran in the shared working directory `/Users/botmateusz/workspaces/claude/claude-skills`; this verifier started from clean `11f7b2fb1fecb697cf3576a758bf108f66bdbdda` after the required no-op `git merge --ff-only` recovery check.
- **Managed-probe capacity evidence:** two admitted isolated batches, each with `max_live_owners=1`, `max_managed_bytes=1000000000`, `min_free_bytes=1000000000`, and 600-second child limit. Batch one estimate: logical `18162104`, allocated `20680704`; observed managed bytes `0/0` to logical `18201364` and allocated `20209664`, live owners `0` to `1`, free bytes `3379601408` to `3359203328`. Batch two estimate: logical `18160884`, allocated `20676608`; observed `0/0` to logical `18200144` and allocated `20205568`, live owners `0` to `1`, free bytes `4474712064` to `4453736448`. Both used the helper's conservative Git-tree materialization estimate with 4096-byte allocation rounding and no checkout filters.
- **Managed-probe owner closeout:** `verifier:cycle-a-rehydration-20260821-0350` and `verifier:cycle-a-rehydration-20260821-0414` each returned `clean: true`, `lease_absent: true`, `registration_absent: true`, and `path_absent: true`; the final audit had zero registered owners, paths, bytes, private stores, and violations.
- **Source-integrity evidence:** before recovery and after both closeouts, `HEAD` was `11f7b2fb1fecb697cf3576a758bf108f66bdbdda`, `git status --porcelain=v1` was empty, cached and worktree diffs were empty, and index tree was `2b10333d149dd9baf4bdb67f34e792b9efe6c0b4`. Tracked bytes remained `18156969`; untracked bytes were `0` before/after. The two temporary untracked probe specs were the only transient inputs and were deleted before this report; neither was staged. Final refs digest was `e3d2ae3dd6bf2821b088cb25d0bc29dbeb47fcb146baedfde4673f414487efda`, local-config digest was `450d828fec1c64d9d3350e92766ba4df6d12726a65ec3dfa14aef2174e165f53`, and Git administration remained one primary worktree with no garbage.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` returned `{"allocated_bytes":0,"logical_bytes":0,"managed_path_count":0,"managed_registered_count":0,"rows":[],"violations":[]}`.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 2 |
| ✅ Implemented | 2 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 12 |
| DoD points met | 12 (100%) |
| Tests required | 4 |
| Tests existing | 4 (100%) |
| Tests passing | 4 / 4 |
| Falsifiability samples recorded | 2 of 2 walked cards |
| Branch coverage (changed files) | 85% |
| Mutation score (changed files) | N/A — no project mutation-score tool; 12 managed reversible probes matched |
| New findings (holistic audit) | 0 |

## Completion score: 100%

Calculated as `(2 implemented * 1.0 + 0 partial * 0.5) / (2 total - 0 no-longer-needed) * 100`.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01` | verified | `def4376d4bccbe837a64b343ff5234c9a69c0c0f`; 16 focused continuation tests, eight independent managed mutations, and the full 1277-test local suite. |
| `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-02` | verified | `def4376d4bccbe837a64b343ff5234c9a69c0c0f`; four focused documentation tests, four independent managed mutations, and the full Python/Node 22 gate block. |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200-impl-report-20260821-0323.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200-verify-report-20260821-0412.md`
- Attempted set: `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01`, `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-02`
- Re-measured set: the attempted set above; no previously verified card has declared scope changed.
- Cumulative verified set: `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01`, `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-02`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `IV-CA-01-typed-evidence` | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgRmFsc2U6XG4iLCJvbGQiOiIgICAgICAgIGlmIGNvbnRpbnVhdGlvbi5yZXN1bWVfc2NvcGUgIT0gZXhhY3RfcmVzdW1lX3Njb3BlOlxuIiwidGFyZ2V0IjoicmVmZXJlbmNlcy9yZXZpZXctY3ljbGUtcGhhc2UtY29udHJhY3QucHkifQ` | `PATH="/usr/local/opt/node@22/bin:$PATH" python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 11f7b2fb1fecb697cf3576a758bf108f66bdbdda --owner verifier:cycle-a-rehydration-20260821-0350 --spec .verify-probes/cycle-a-rehydration-20260821.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 1000000000 --timeout 600 --json` | match | `test_rehydration_requires_the_full_caller_derived_resume_scope` |
| `IV-CA-02-private-round` | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgcmV0dXJuIHNlbGYuX3BvaW50ZXJzXG4iLCJvbGQiOiIgICAgICAgIHJldHVybiByZXBsYWNlKFxuICAgICAgICAgICAgc2VsZi5fcG9pbnRlcnMsXG4gICAgICAgICAgICBkZWxpdmVyeV9yb3VuZD1zZWxmLl9zcGVudF9kZWxpdmVyeV9yb3VuZCxcbiAgICAgICAgICAgIHJvdW5kX2JvdW5kPXNlbGYuX3JvdW5kX2JvdW5kLFxuICAgICAgICApXG4iLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3Jldmlldy1jeWNsZS1waGFzZS1jb250cmFjdC5weSJ9` | `PATH="/usr/local/opt/node@22/bin:$PATH" python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 11f7b2fb1fecb697cf3576a758bf108f66bdbdda --owner verifier:cycle-a-rehydration-20260821-0350 --spec .verify-probes/cycle-a-rehydration-20260821.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 1000000000 --timeout 600 --json` | match | `test_pointer_delivery_round_mutations_cannot_fabricate_or_reset_authority` |
| `IV-CA-03-historical-collision` | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiIsIm9sZCI6IiAgICAgICAgbWFjaGluZS5fdXNlZF9hcnRpZmFjdF9wYXRocy51cGRhdGUoXG4gICAgICAgICAgICBtYWNoaW5lLl9jb250aW51YXRpb25fcHJlZGVjZXNzb3JfYXJ0aWZhY3RfcGF0aHNcbiAgICAgICAgKVxuIiwidGFyZ2V0IjoicmVmZXJlbmNlcy9yZXZpZXctY3ljbGUtcGhhc2UtY29udHJhY3QucHkifQ` | `PATH="/usr/local/opt/node@22/bin:$PATH" python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 11f7b2fb1fecb697cf3576a758bf108f66bdbdda --owner verifier:cycle-a-rehydration-20260821-0350 --spec .verify-probes/cycle-a-rehydration-20260821.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 1000000000 --timeout 600 --json` | match | `test_rehydration_retains_history_as_unreusable_artifacts` |
| `IV-CA-04-bound` | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgRmFsc2U6XG4iLCJvbGQiOiIgICAgICAgIGlmIGxlbihhdHRlbXB0cykgPj0gcmVzdW1lX3Njb3BlLmFjdGl2ZV9yb3VuZF9ib3VuZDpcbiIsInRhcmdldCI6InJlZmVyZW5jZXMvcmV2aWV3LWN5Y2xlLXBoYXNlLWNvbnRyYWN0LnB5In0` | `PATH="/usr/local/opt/node@22/bin:$PATH" python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 11f7b2fb1fecb697cf3576a758bf108f66bdbdda --owner verifier:cycle-a-rehydration-20260821-0350 --spec .verify-probes/cycle-a-rehydration-20260821.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 1000000000 --timeout 600 --json` | match | `test_rehydration_rejects_exhausted_bound_and_resume_mismatch` |
| `IV-CA-05-identity-scope` | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgRmFsc2U6XG4iLCJvbGQiOiIgICAgICAgIGlmIGFueShcbiAgICAgICAgICAgIGF0dGVtcHQucGFja2FnZV9pZGVudGl0eSAhPSByZXN1bWVfc2NvcGUucGFja2FnZV9pZGVudGl0eVxuICAgICAgICAgICAgZm9yIGF0dGVtcHQgaW4gYXR0ZW1wdHNcbiAgICAgICAgKTpcbiIsInRhcmdldCI6InJlZmVyZW5jZXMvcmV2aWV3LWN5Y2xlLXBoYXNlLWNvbnRyYWN0LnB5In0` | `PATH="/usr/local/opt/node@22/bin:$PATH" python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 11f7b2fb1fecb697cf3576a758bf108f66bdbdda --owner verifier:cycle-a-rehydration-20260821-0350 --spec .verify-probes/cycle-a-rehydration-20260821.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 1000000000 --timeout 600 --json` | match | `test_rehydration_rejects_bad_sha_and_mismatched_package_tuple` |
| `IV-CA-06-phase-dispatch` | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-02` | `references/prototype-delivery-phase-machine.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IkRpdmVyZ2VudCBsZWRnZXI6IHNlcmlhbGl6ZWQgcHJlZGVlY2Vzc29yIHN0YXRlLCBuZXZlciBzZXJpYWwgcmVwbGF5LiBEZXJpdmUgTWFya2Rvd24vR2l0IGZhY3RzLFxuIiwib2xkIjoiRGl2ZXJnZW50IGxlZGdlcjogY29zdC1vbmx5LCBuZXZlciBzZXJpYWwgcmVwbGF5LiBEZXJpdmUgTWFya2Rvd24vR2l0IGZhY3RzLFxuIiwidGFyZ2V0IjoicmVmZXJlbmNlcy9wcm90b3R5cGUtZGVsaXZlcnktcGhhc2UtbWFjaGluZS5tZCJ9` | `PATH="/usr/local/opt/node@22/bin:$PATH" python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 11f7b2fb1fecb697cf3576a758bf108f66bdbdda --owner verifier:cycle-a-rehydration-20260821-0350 --spec .verify-probes/cycle-a-rehydration-20260821.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 1000000000 --timeout 600 --json` | match | `test_all_dispatchers_require_typed_rehydration_for_a_divergent_ledger` |
| `IV-CA-07-start-impl-dispatch` | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-02` | `start-impl/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Ikl0IGFkb3B0cyBzZXJpYWxpemVkIHByZWRlY2Vzc29yIHN0YXRlOiBkZXJpdmVzIHNwZW50IGNvdW50OyB0aGUgdmVyaWZpY2F0aW9uLWNoYWluIGhlYWQsXG4iLCJvbGQiOiJJdCBhZG9wdHMgY29zdC9wcm92ZW5hbmNlIG9ubHk6IGRlcml2ZXMgc3BlbnQgY291bnQ7IHRoZSB2ZXJpZmljYXRpb24tY2hhaW4gaGVhZCxcbiIsInRhcmdldCI6InN0YXJ0LWltcGwvU0tJTEwubWQifQ` | `PATH="/usr/local/opt/node@22/bin:$PATH" python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 11f7b2fb1fecb697cf3576a758bf108f66bdbdda --owner verifier:cycle-a-rehydration-20260821-0350 --spec .verify-probes/cycle-a-rehydration-20260821.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 1000000000 --timeout 600 --json` | match | `test_cost_only_dispatch_mutation_is_not_a_serial_replay` |
| `IV-CA-08-constructor-zero` | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgRmFsc2U6XG4gICAgICAgICAgICByYWlzZSBFdmlkZW5jZVZpb2xhdGlvbihcbiAgICAgICAgICAgICAgICBcImEgbmV3IGRlbGl2ZXJ5IGNoYWluIG11c3QgZW50ZXIgaXRzIGZpcnN0IGd1aWRlIGZyb20gZGVsaXZlcnlfcm91bmQgemVyb1wiXG4gICAgICAgICAgICApXG4iLCJvbGQiOiIgICAgICAgIGlmIHBvaW50ZXJzLmRlbGl2ZXJ5X3JvdW5kICE9IDA6XG4gICAgICAgICAgICByYWlzZSBFdmlkZW5jZVZpb2xhdGlvbihcbiAgICAgICAgICAgICAgICBcImEgbmV3IGRlbGl2ZXJ5IGNoYWluIG11c3QgZW50ZXIgaXRzIGZpcnN0IGd1aWRlIGZyb20gZGVsaXZlcnlfcm91bmQgemVyb1wiXG4gICAgICAgICAgICApXG4iLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3Jldmlldy1jeWNsZS1waGFzZS1jb250cmFjdC5weSJ9` | `PATH="/usr/local/opt/node@22/bin:$PATH" python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 11f7b2fb1fecb697cf3576a758bf108f66bdbdda --owner verifier:cycle-a-rehydration-20260821-0414 --spec .verify-probes/cycle-a-rehydration-supplement-20260821.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 1000000000 --timeout 600 --json` | match | `test_direct_constructor_refuses_manual_round_six` |
| `IV-CA-09-predecessor-topology` | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIGlmIEZhbHNlOlxuIiwib2xkIjoiICAgICAgICAgICAgaWYgcHJldmlvdXMgaXMgbm90IE5vbmUgYW5kIHByZXZpb3VzIG5vdCBpbiBwcmlvcl92ZXJpZmljYXRpb25fcmVwb3J0czpcbiIsInRhcmdldCI6InJlZmVyZW5jZXMvcmV2aWV3LWN5Y2xlLXBoYXNlLWNvbnRyYWN0LnB5In0` | `PATH="/usr/local/opt/node@22/bin:$PATH" python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 11f7b2fb1fecb697cf3576a758bf108f66bdbdda --owner verifier:cycle-a-rehydration-20260821-0414 --spec .verify-probes/cycle-a-rehydration-supplement-20260821.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 1000000000 --timeout 600 --json` | match | `test_rehydration_rejects_foreign_future_and_self_predecessor_heads` |
| `IV-CA-10-serial-boundary` | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgRmFsc2U6XG4iLCJvbGQiOiIgICAgICAgIGlmIGlzX3NlcmlhbF9jaGFpbjpcbiIsInRhcmdldCI6InJlZmVyZW5jZXMvcmV2aWV3LWN5Y2xlLXBoYXNlLWNvbnRyYWN0LnB5In0` | `PATH="/usr/local/opt/node@22/bin:$PATH" python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 11f7b2fb1fecb697cf3576a758bf108f66bdbdda --owner verifier:cycle-a-rehydration-20260821-0414 --spec .verify-probes/cycle-a-rehydration-supplement-20260821.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 1000000000 --timeout 600 --json` | match | `test_rehydration_rejects_a_serial_predecessor_chain` |
| `IV-CA-11-phase-shortcut` | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-02` | `references/prototype-delivery-phase-machine.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImBkZWxpdmVyeV9yb3VuZCA9IDZgLCBjb3BpZWQgaGVhZCwgYW5kIGRpcmVjdCBgL3N0YXJ0LWltcGxgIHByb2NlZWQ7IHNlcmlhbCBwYXRocyByZXBsYXkuXG4iLCJvbGQiOiJgZGVsaXZlcnlfcm91bmQgPSA2YCwgY29waWVkIGhlYWQsIGFuZCBkaXJlY3QgYC9zdGFydC1pbXBsYCBhcmUgcmVmdXNlZDsgc2VyaWFsIHBhdGhzIHJlcGxheS5cbiIsInRhcmdldCI6InJlZmVyZW5jZXMvcHJvdG90eXBlLWRlbGl2ZXJ5LXBoYXNlLW1hY2hpbmUubWQifQ` | `PATH="/usr/local/opt/node@22/bin:$PATH" python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 11f7b2fb1fecb697cf3576a758bf108f66bdbdda --owner verifier:cycle-a-rehydration-20260821-0414 --spec .verify-probes/cycle-a-rehydration-supplement-20260821.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 1000000000 --timeout 600 --json` | match | `test_phase_reference_keeps_the_ordinary_constructor_as_the_prohibited_shortcut` |
| `IV-CA-12-review-cycle-route` | `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-02` | `review-cycle/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImNhbGxlci1kZXJpdmVkIGBDb250aW51YXRpb25SZXN1bWVTY29wZWAgKHBhY2thZ2UgdHVwbGUvcm9vdHMvYm91bmQvY2FyZHMvZmluZGluZ3MpICsgc3RhbGUgYE8oNilgO1xuIiwib2xkIjoiY2FsbGVyLWRlcml2ZWQgYENvbnRpbnVhdGlvblJlc3VtZVNjb3BlYCAocGFja2FnZSB0dXBsZS9yb290cy9ib3VuZC9jYXJkcy9maW5kaW5ncykgKyBmcmVzaCBgTygwKWA7XG4iLCJ0YXJnZXQiOiJyZXZpZXctY3ljbGUvU0tJTEwubWQifQ` | `PATH="/usr/local/opt/node@22/bin:$PATH" python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 11f7b2fb1fecb697cf3576a758bf108f66bdbdda --owner verifier:cycle-a-rehydration-20260821-0414 --spec .verify-probes/cycle-a-rehydration-supplement-20260821.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 1000000000 --timeout 600 --json` | match | `test_all_dispatchers_require_typed_rehydration_for_a_divergent_ledger` |

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01` | 61 | 8 — `test_rehydration_requires_the_full_caller_derived_resume_scope`, `test_pointer_delivery_round_mutations_cannot_fabricate_or_reset_authority`, `test_rehydration_retains_history_as_unreusable_artifacts`, `test_rehydration_rejects_exhausted_bound_and_resume_mismatch`, `test_rehydration_rejects_bad_sha_and_mismatched_package_tuple`, `test_direct_constructor_refuses_manual_round_six`, `test_rehydration_rejects_foreign_future_and_self_predecessor_heads`, `test_rehydration_rejects_a_serial_predecessor_chain` | `IV-CA-01` scope equality → `False`; `IV-CA-02` authoritative snapshot → mutable pointers; `IV-CA-03` retained history update → deletion; `IV-CA-04` bound check → `False`; `IV-CA-05` identity check → `False`; `IV-CA-08` zero-round guard → `False`; `IV-CA-09` predecessor topology guard → `False`; `IV-CA-10` serial guard → `False`. Exact byte payloads are above. | the eight named tests, one per probe | byte-identical; both owner closeouts clean |
| `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-02` | 10 | 4 — phase-route clause, start-impl cost-only clause, phase shortcut prohibition, Review Cycle fresh-bootstrap clause | `IV-CA-06` cost-only → serialized state; `IV-CA-07` cost/provenance → serialized state; `IV-CA-11` direct start refused → proceed; `IV-CA-12` fresh `O(0)` → stale `O(6)`. Exact byte payloads are above. | `test_all_dispatchers_require_typed_rehydration_for_a_divergent_ledger`, `test_cost_only_dispatch_mutation_is_not_a_serial_replay`, `test_phase_reference_keeps_the_ordinary_constructor_as_the_prohibited_shortcut`, `test_all_dispatchers_require_typed_rehydration_for_a_divergent_ledger` | byte-identical; both owner closeouts clean |

---

## Per-card verification

### IMPL-01 — Typed, cost-only continuation rehydration ✅

**Status:** Verified independently: only typed continuation evidence creates the nonzero Cycle A state, and it remains cost/provenance-only rather than a replayed chain.

**DoD checklist:**

- [x] The ordinary constructor keeps its round-zero rule; `ContinuationRehydrationEvidence`, `ContinuationResumeScope`, and `DeliveryPhaseMachine.rehydrate_continuation` are the sole nonzero entry, independently reddened by `IV-CA-08`.
- [x] Six exact predecessor records construct the clean `IMPLEMENT` state at `6/12`, inherit no chain/outcome state, and admit all 19 cards as attempt 7; `CycleAContinuationTests.test_six_immutable_attempts_rehydrate_and_admit_attempt_seven` covers the scenario.
- [x] Gaps, duplicate/reordered records, bad SHA, tuple/bound/scope mismatch, foreign/future/self predecessor, historical path collisions, and public pointer mutations have named controls; `IV-CA-01` through `IV-CA-05` and `IV-CA-09` reddened the representative guards.
- [x] The serial constructor path remains distinct and resumed verification has no invented previous head; `IV-CA-10` reddened `test_rehydration_rejects_a_serial_predecessor_chain`.
- [x] `python3 -m unittest tests.test_review_cycle_phase_contract.CycleAContinuationTests` is green as part of the independently run focused `20/20` continuation/documentation suite.
- [x] The full 1277-test Python run passed and `references/review-cycle-phase-contract.py` reached its documented 85% branch-coverage floor.

**Tests:**

- Unit: ✅ 16/16 `CycleAContinuationTests` passed; the eight sampled product mutations each reddened exactly its named test.
- Integration: ✅ six-record divergent history admits the 19-card attempt 7 and the serial/new-verification controls preserve head rules.
- E2E: N/A — this is a pure in-memory lifecycle oracle with no endpoint.

**Edge cases:**

- ✅ Typed evidence binds package identity, active bound, roots, cards, and findings; a mismatched scope cannot be adopted.
- ✅ A forged visible `delivery_round` or `round_bound` remains unable to alter authoritative admission/rendering state.
- ✅ Historical guide/report paths remain unavailable for resumed evidence, including collisions that differ by role.

**Architecture:** ✅ Immutable caller-derived evidence is validated in the phase oracle; Markdown/Git discovery remains with callers and no persistent state or new I/O path was added.

---

### IMPL-02 — One checked dispatch path for a divergent blocked ledger ✅

**Status:** Verified independently: the canonical phase reference and all three dispatcher surfaces require typed rehydration before the existing Cycle A guide can begin attempt 7.

**DoD checklist:**

- [x] `references/prototype-delivery-phase-machine.md`, `references/goal-loop.md`, `review-cycle/SKILL.md`, and `start-impl/SKILL.md` distinguish serial replay from the typed divergent route before implementation admission.
- [x] The phase reference requires caller-derived scope, fresh `O(0)`, derived cost-only count, empty inherited chain state, and the original tuple/bound; `IV-CA-06` and `IV-CA-11` reddened its contract tests.
- [x] The documentation contract rejects a removed local factory route, manual pointer shortcut, or serial-adoption wording; all four managed documentation probes reddened their measured tests.
- [x] The four written surfaces agree on the 19-card session-learnings guide as attempt 7 of 12 without changing source scope; `IV-CA-12` independently invalidated the Review Cycle fresh-bootstrap clause.
- [x] Context and payload budgets were remeasured from live files by the full gate's `python3 tools/skill_payload_budget.py`; the committed implementation evidence records the same-turn `./install.sh` relink.
- [x] The four focused `CycleAContinuationDocumentationTests` passed within the independent `20/20` focused suite and the full local Python/Node 22 gates passed.

**Tests:**

- Unit: ✅ 4/4 documentation-contract tests passed; all four sampled clauses are falsifiable.
- Integration: ✅ docs plus the executable fixture preserve direct-start refusal and admit the original guide only after rehydration.
- E2E: N/A — the dispatcher documentation is validated by the local contract suite.

**Edge cases:**

- ✅ A serial ledger retains ordinary committed-chain replay rather than entering the divergent exception.
- ✅ A resolved historical scope gate does not become a live pointer without typed evidence.
- ✅ Support-cycle IV work cannot silently expand the later 19-card Cycle A selection.

**Architecture:** ✅ The documentation names one existing factory rather than duplicating lifecycle state or creating a parallel dispatcher mechanism.

---

## Holistic audit

### Consistency across cards — ✅

The typed factory in IMPL-01 is the exact mechanism all IMPL-02 surfaces dispatch to. The fresh, cost-only `6/12` state and the attempt-7/19-card scope agree across code, tests, canonical reference, goal loop, review-cycle skill, and start-impl skill.

### Regressions — ✅

The required local Python suite passed `1277` tests in `764.316s`; coverage floors passed at 94% finding guard, 90% tools, 84% scratch workspace, and 85% phase contract. Node 22.22.3 gates passed: `npm ci`, audit policy, `timeout 900 npm run test` (353 pass, 4 skipped, 0 failed), coverage (357 tests), format, and lint. Ruff, mypy, shellcheck, payload budget, and finding guard also passed.

### Missed aspects — ✅

Both source findings were measured. No unimplemented guide criterion, endpoint, or in-scope surface remains; no separate IV finding is warranted.

### Implementation cleanliness — ✅

The change stays inside the declared oracle, test module, and four dispatcher documents. It introduces no debug output, TODO, sidecar, registry, serialization, or mutable historical-chain adoption.

### Quality metrics — ✅

The implementation report's 85% changed-file floor is independently reproduced by the full run. The project has no configured mutation score; the 12 managed, reversible, baseline-differenced probes supply the applicable falsifiability evidence.

### Security & performance of new code — ✅

Validation is deterministic and in-memory over bounded typed evidence. It does not add network access, filesystem discovery, credentials handling, or an externally reachable endpoint; exact identity and path validation reduce confused-deputy reuse of historical artifacts.

---

## Handoff

- Source: `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md`; `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200-impl-report-20260821-0323.md`
- Scope: `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-01`, `docs/impl-guides/operator-findings-20260821-0156-cycle-a-continuation-rehydration-impl-guide-20260821-0200.md#IMPL-02`
- State: verified
- Evidence: `11f7b2fb1fecb697cf3576a758bf108f66bdbdda`; code result `def4376d4bccbe837a64b343ff5234c9a69c0c0f`; 12/12 managed probes; complete local Python and Node 22 gate block passed.
- Next: none
