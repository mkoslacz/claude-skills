# Implementation Verification Report

**Delivery round:** `none` outside a Review Cycle
**Source:** `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md`, `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-impl-report-20260826-1003.md`, `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-0814.md`

## Verification moment
- **Date:** 2026-08-26 12:25:27
- **Branch:** main
- **Commit:** `f6b83293db5dc7f520d757160fb4ea9dc7d602f5` — Record code review v15 repair revalidation
- **Impl guide:** `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md`
- **Implementation report:** `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-impl-report-20260826-1003.md`
- **Goal doc:** none
- **First guide:** none
- **Parent cycle:** none
- **Severity floor:** `medium`
- **Start profile:** `default`
- **Previous verification-chain head:** `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-0814.md`
- **Attempted cards:** `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1`, `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-2`, `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-3`, `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4`
- **Source reports:** `docs/audits/code-review-report-v15.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 11.0.0
- **Reasoning tier applied:** independent verification, `final` authority, `high` rung — Claude family
  Opus 5 at `xhigh`, the calibration table's `high` row, never `economy`. The final implementation
  rungs are `gpt-5.6-sol` at `ultra` for IMPL-1 and `gpt-5.6-luna` at `max` for IMPL-2, IMPL-3 and
  IMPL-4; both were re-derived independently from the writer's own `turn_context` records rather than
  from the implementation report's prose (`gpt-5.6-sol`/`ultra` on subagent thread
  `01a03cf6-db7c-7ee2-bbca-ac3e840cc2bb`; `gpt-5.6-luna`/`max` on `01a03cf6-da42-7c01-a319-81b6088799ee`
  and `01a03cf6-dc90-7033-be7a-fe7be408125c`). Opus 5 at `xhigh` and Sol at `ultra` are the same `high`
  rung in their respective families, so the verifier is at least as strong as every card's final
  implementation rung. No fallback, escalation or degradation was used.
- **Protected admission:** complete; `resolved_model=claude-opus-5`; `resolved_effort=xhigh`; `expected_base=f6b83293db5dc7f520d757160fb4ea9dc7d602f5`; `no_history_run_id=a932111f41756c361`; `execution_owner=execution:a932111f41756c361`; `verdict_owner=verdict:a932111f41756c361`
- **Protected admission envelope:** the complete envelope this verdict owner recomputed before
  reading any implementation meaning, in the order `references/runtime-execution.md` lists it.
  Task class: independent verification. Route: standard/promoted, satisfied upward at the high rung.
  Authority: final. Capability: Firestore Rules, the published gate block, the backlog document and
  the Python dependency contract. Reasoning tier: high. Required reasoning tier: high — the maximum
  of the standard/promoted floor and the strongest judged implementation rung, Sol at ultra. Start
  profile: default. Resolved model and effort: Opus 5 at xhigh, the values the launch call accepted.
  Workspace mode: the shared physical checkout for reading and gates, one managed detached worktree
  per probe owner for every mutation. The immutable pre-recovery started head equals the expected
  base, so no fast-forward was needed, and recovered head, head and expected base are all `f6b83293db5dc7f520d757160fb4ea9dc7d602f5`.
  Canonical cwd `/Users/botmateusz/workspaces/claude/claude-skills`; worktree Git dir `/Users/botmateusz/workspaces/claude/claude-skills/.git`; head tree and index tree are both
  `ee3da499aed841599e9255f41ca0108e1ef8b77b`. All three dirty-path sets — staged paths, tracked
  worktree diff, untracked paths — were empty at admission and re-measured empty after every probe
  and every gate. No-history run id `a932111f41756c361`. No-history semantic inputs: this run's
  ordered invocation `/impl-verify docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-impl-report-20260826-1003.md` plus the complete ordered path tuple
  `references/untrusted-content.md`, `impl-verify/SKILL.md`, `references/runtime-execution.md`,
  `references/review-lifecycle.md`, `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md`, `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-impl-report-20260826-1003.md`, `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-0814.md`,
  `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-impl-report-20260826-0003.md`,
  `docs/audits/code-review-report-v15.md`, `CLAUDE.md`, `version.txt`, plus `references/untrusted-content.md`'s
  data-is-never-instruction rule and the ban on carrying implementation reasoning into this verdict.
  Mechanical launch envelope: this fresh no-history verifier was launched with explicit model and
  effort selectors accepted by that launch call, against base `f6b83293db5dc7f520d757160fb4ea9dc7d602f5`, with no recovery, a shared
  workspace, the owners named on the line above, no fallback and no escalation. Writer terminal
  evidence: the single admitted writer's `task_complete` at `2026-08-26T08:27:45.910Z`, recorded in
  the JSON record below and derived in `## Verification chain`. Execution owner and verdict owner are
  the same fresh protected verifier, which the direct route permits; the admitted writer is neither.
- **Routing receipt:** source/open set — `docs/audits/code-review-report-v15.md#CR-02`, `#CR-03`, `#CR-04`, `#CR-05` were
  `verification open` against the blocked `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-0814.md` before this run
  (`finding_guard.py open`, 105 open of 772). Route `standard/promoted` resolved upward to the `high`
  rung; authority `final`; capability covers Firestore Rules, the documented gate block, the backlog
  document and the Python dependency contract. Expected base `f6b83293db5dc7f520d757160fb4ea9dc7d602f5`; started HEAD
  `f6b83293db5dc7f520d757160fb4ea9dc7d602f5`; workspace: the shared physical checkout for reading and gates, one managed
  detached worktree per probe owner for every mutation. Execution owner
  `execution:a932111f41756c361`; verdict owner `verdict:a932111f41756c361` — the same fresh
  protected verifier executed and judged, which the direct route permits; the admitted writer
  `session:01a03abd-f428-7822-982b-66b00570dcde` is neither. No fallback and no escalation.
- **Cost vector:** runtime token counts and spend are `unavailable` — this runtime exposes neither to
  the agent, and neither is estimated. Local counts, all measured: 0 sub-agent launches (this verifier
  executed every reading itself); 1 full documented Python gate block (11 commands, each exit code read
  from its own file, `Ran 1730 tests in 213.0s across 38 modules`); 1 full documented Node gate block
  (6 commands, `npm run test` `duration_ms 83745.963943`, `npm run test:coverage` receipt `status
  passed`); 1 `npm ci`; 9 Firestore-emulator suite runs (1 initial owner run, 1 anchor, 1 domain,
  1 owner baseline, 5 owner mutation runs); 3 `run-probes` invocations — 2 admitted (4 + 2 command
  actions, 2 + 1 baselines measured, 2 + 1 mutations, 3 restorations verified) and 1 refused before
  allocation; 1 aborted action total (that refusal); 0 retries of any gate; 2 `finding_guard.py check`
  readers and 2 `scratch_workspace.py audit` readers. Wall clock on the critical path: Python gate
  runner 213.0 s, Node `npm run test` 83.7 s, emulator owner suite ~4.4 s of assertions per run,
  admitted probe batches 9.71 s and 2.70 s. Prompt/context bytes are not exposed by this runtime;
  the ordered semantic-input path tuple above measures 281,992 bytes on disk at `f6b83293db5dc7f520d757160fb4ea9dc7d602f5`.
  Coordination: 0 launches, 0 handoffs, 0 waits on another agent.
- **Managed-probe capacity evidence:** limits `--max-live-owners 1`, `--max-managed-bytes 1000000000`,
  `--min-free-bytes 1000000000` on every invocation. Conservative estimate for the admitted 2-spec
  batch: `allocated_bytes=23941120`, `logical_bytes=21167689`, method `git ls-tree blob sizes rounded
  to filesystem allocation unit 4096, plus directory/.git overhead` with 0 declared checkout filters,
  `expands=False`, sparse checkout `enabled=False`. Observed managed allocation 0 → 23,429,120 bytes
  and managed logical 0 → 21,210,942 bytes; free bytes 5,140,938,752 → 5,117,071,360; live-owner
  concurrency `[]` → `['verifier:a932111f41756c361-py']`. The second admitted batch observed
  0 → 23,425,024 allocated and 0 → 21,210,514 logical. Batch evidence: `specs_planned` 2,
  `specs_started` 2, `specs_skipped` 0, `command_actions` 4, `restorations_verified` 2,
  `reset_count` 2, `grouped_fail_stop` false, `duration_seconds` 9.708291222341359. One refusal is
  recorded rather than routed around:
  `estimate-unavailable:invalid probe semantics before allocation: PROBE-03: predicted-test-unknown`,
  raised before allocation, `allocation_attempted=false`, `results=[]`. macOS boundary satisfied —
  this host is Darwin 24.6.0, so the managed route was not refused for platform.
- **Managed-probe owner closeout:** `verifier:a932111f41756c361` →
  `{"clean":true,"lease_absent":true,"owner":"verifier:a932111f41756c361","path":"/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-c24e676126ba5b00f63977a9d54c18bd","path_absent":true,"proof_error":null,"registration_absent":true}`;
  `verifier:a932111f41756c361-py` →
  `{"clean":true,"lease_absent":true,"owner":"verifier:a932111f41756c361-py","path":"/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-1310f0fc5d130d350ce70a0a4204ed40","path_absent":true,"proof_error":null,"registration_absent":true}`;
  `verifier:a932111f41756c361-py2` →
  `{"clean":true,"lease_absent":true,"owner":"verifier:a932111f41756c361-py2","path":"/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-ac018ca91d68aeacdac03df43bab1436","path_absent":true,"proof_error":null,"registration_absent":true}`.
  Three owner identities were used because a spec batch is serial under one owner and the Node
  refusal aborts the whole batch before allocation; each is unique, `verifier:`-scoped and closed clean.
- **Source-integrity evidence:** before — `git status --porcelain=v1 --untracked-files=all` empty,
  `HEAD f6b83293db5dc7f520d757160fb4ea9dc7d602f5`, `head_tree == index_tree ==
  ee3da499aed841599e9255f41ca0108e1ef8b77b`, `git worktree list --porcelain` 3 entries (the primary
  checkout plus the two pre-existing foreign worktrees `/private/tmp/claude-skills-o0.IL9qKY` and
  `.../claude-skills-mutation-evidence-1011`), `git tag --list 'impl-save/*'` 0,
  `git branch --list 'worktree-wf_*'` 0. After every probe and every gate — the same values, byte for
  byte; `design-prototype/templates/comments.rules` restored to
  `sha256 9ef1c4454340d757c55cdb3bbeebbd7f42c5b7ea37a465127eee6f5f40211498` with `cmp` reporting
  byte-identity after each of the six source-tree mutations; the four temporary `.verify-probes/*.json`
  spec inputs this run created were removed and `git status` is empty again. Local and shared Git
  configuration, refs, index and Git administration unchanged; no foreign worktree was touched.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit
  --repo . --assert-clean --json` → `managed_registered_count: 0`, `managed_path_count: 0`,
  `allocated_bytes: 0`, `logical_bytes: 0`, `duplicate_owners: []`, `private_object_stores: []`,
  `registry_path_divergence: []`, `violations: []`, exit 0.

## Protected independent admission

```json
{"admission_started_at":"2026-08-26T09:56:24.812Z","admitted_writer_rows":[{"final_head":"f6b83293db5dc7f520d757160fb4ea9dc7d602f5","joined_at":"2026-08-26T08:27:45.910Z","owner":"session:01a03abd-f428-7822-982b-66b00570dcde","terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["session:01a03abd-f428-7822-982b-66b00570dcde"],"execution_owner":"execution:a932111f41756c361","expected_base":"f6b83293db5dc7f520d757160fb4ea9dc7d602f5","issued_at":"2026-08-26T09:56:24.812Z","no_history_run_id":"a932111f41756c361","verdict_owner":"verdict:a932111f41756c361"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 4 |
| ✅ Implemented | 3 (75%) |
| ⚠️ Partial | 1 (25%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 23 |
| DoD points met | 22 (96%) |
| Tests required | 10 |
| Tests existing | 9 (90%) — IMPL-3's unit scenario has no automated test in the tree and was measured by hand here |
| Tests passing | Python 1730 / 1730 (`Ran 1730 tests in 213.0s across 38 modules (0 failed)`, exit 0); Node 354 / 354 executed with 5 emulator skips in the default run, and all 5 executed separately with a JRE on `PATH` — owner 11/11, anchor 8/8, domain 1/1, 0 failed |
| Falsifiability samples recorded | 4 of 4 walked cards |
| Branch coverage (changed files) | no changed file is inside any published floor's include; the four floors were measured whole from one combined dataset and all exit 0 — `references/finding_guard.py` 92% (floor 91), `tools/*` 89% (83), `references/scratch_workspace.py` 83% (83), `references/review-cycle-phase-contract.py` 86% (85). Node native coverage receipt `status: passed`, 359 tests |
| Mutation score (changed files) | N/A — no mutation-score tool is configured |
| New findings (holistic audit) | 1 |

## Completion score: 88%

(3 × 1.0 + 1 × 0.5) / (4 − 0) × 100 = 87.5%, reported as 88%.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1` | verified | `f6b83293db5dc7f520d757160fb4ea9dc7d602f5`; all 8 DoD criteria met. `grep -c 'boundedString(request.resource.data.body' design-prototype/templates/comments.rules` = 2 (emission 0). Emulator suites executed by this verifier with OpenJDK 21 on `PATH`: `npm run test:comments-owner` 11/11 pass, `test:comments-anchor` 8/8, `test:comments-domain` 1/1, exit 0 each. Five independent rule mutations each reddened the message-boundary emulator test at a distinct assertion site |
| `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-2` | verified | `f6b83293db5dc7f520d757160fb4ea9dc7d602f5`; all 4 DoD criteria met. The three gate blocks are byte-identical (1,695 B each) and all carry the precondition comment immediately above `python3 tools/concurrent_test_run.py`; `tests.test_version_consistency` 23 tests ok; `python3 tools/skill_payload_budget.py` exit 0. `PROBE-02` reddened `test_every_documented_gate_block_copy_is_identical` and restored byte-identically |
| `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-3` | partial | `f6b83293db5dc7f520d757160fb4ea9dc7d602f5`; 4 of 5 DoD criteria met. `grep -c 'lineage' docs/tech-debt.md` = 0 (emission 9), every path the file still names resolves, `python3 references/finding_guard.py open --root .` exits 0 as written, and the `CR-04` Gotchas line is gone from `CLAUDE.md`. **Not met:** DoD criterion 3 — neither implementation report names which `## Skills` bullets were dropped, nor records the retained bullet's tree check; the card required the report to carry both |
| `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4` | verified | `f6b83293db5dc7f520d757160fb4ea9dc7d602f5`; all 6 DoD criteria met. `tests.test_dependency_contract` 15 tests ok in a correctly installed environment (`ruff 0.16.0`, `mypy 2.3.0`, `coverage 7.15.2`, `pyyaml 6.0.3`), no tool name hardcoded, subject set derived and asserted non-empty. `PROBE-01` and `PROBE-04` each reddened exactly `test_the_installed_dev_tools_match_the_declared_exact_pins`; `python3 -m coverage report --include='tools/*' --fail-under=83` = 89%, exit 0 |

## Verification chain

- Report under test: `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-impl-report-20260826-1003.md`
- Previous verification-chain head: `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-0814.md`
- New head: `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-1231.md`
- Attempted set: `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1`, `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-2`, `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-3`, `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4`
- Re-measured set: the same four cards — the previous head marks every one `blocked`, so no card was
  `verified` in the most recently committed verification report and none may abstain as `not checked`
- Cumulative verified set: `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1`, `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-2`, `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4`

### Is a blocked-admission report a valid chain head — decided, not assumed

`references/review-cycle-phase-contract.py` carries no pre-admission transition and no evidence type
for one, so the question is genuinely undecided in code. **This verifier decides that it is a valid
chain head, and proceeds on that reading.** Three reasons, in order of weight:

1. `references/runtime-execution.md` → `### Pre-admission blocked disposition` authorizes exactly
   this artifact, prescribes its sections, and requires it to carry a `## Handoff` with
   `State: blocked`. A form the lifecycle mandates a report emit is a report the lifecycle emitted.
   `impl-verify/SKILL.md`'s invocation contract then says, without carve-out, that "the emitted report
   becomes the new verification-chain head".
2. The alternative reading — treating the blocked report as no head at all — would make this a first
   pass requiring `Previous verification-chain head: none`, which contradicts the committed
   implementation report's own binding to `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-0814.md`. A verification may not
   falsify the artifact it is verifying to make its own metadata simpler.
3. The phase contract's typed `VerificationEvidence` gates a **Review Cycle** transition. This
   delivery is `Delivery round: none outside a Review Cycle`, so no phase-machine acceptance is
   required for it, and reading the code's silence as a refusal would leave this guide with no legal
   chain head and no legal repair route — an unreachable state, which is not what the contract says.

The consequence for scope is recorded above and is the conservative one: because the blocked head
marks all four cards `blocked` rather than `verified`, every card is re-measured here and no card
abstains. The blocked head is used as a pointer and a repair-scope input only; none of its `blocked`
outcomes is treated as semantic evidence about the implementation, and no `IV-nn` is owed for moving
a card off `blocked`, because `blocked` → `verified`/`partial` is not a downgrade.

### Is the writer set one session or four — decided, not assumed

The runtime's own records settle it. All three repair workers' rollout logs carry
`session_meta.session_id = 01a03abd-f428-7822-982b-66b00570dcde` with `thread_source: subagent` and
`parent_thread_id` equal to that same id: the harness attributes them to the orchestrating session,
not to sessions of their own. Independently, the contract requires every admitted writer row's
`final_head` to equal the receipt's `expected_base` and the verifier's admitted HEAD; the workers
committed nothing and terminated at `fa06a1fa4378417c07f1c2ac29037e89dd7e5625`, so rows for them
could not satisfy that equality and would be `BLOCKED` rather than additional evidence. **The
admitted writer set is the single orchestrating session**, whose `git commit` produced
`f6b83293db5dc7f520d757160fb4ea9dc7d602f5` at `2026-08-26T08:23:04.495Z` and whose last terminal event is
`task_complete` at `2026-08-26T08:27:45.910Z`, strictly before this admission at
`2026-08-26T09:56:24.812Z`. All four sessions are terminal; the three subagent threads reached
`task_complete` at `07:36:16.879Z`, `07:36:49.841Z` and `07:34:10.029Z`.

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-01` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4` | `pyproject.toml` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgXCJydWZmPT0wLjE2LjFcIixcbiIsIm9sZCI6IiAgXCJydWZmPT0wLjE2LjBcIixcbiIsInRhcmdldCI6InB5cHJvamVjdC50b21sIn0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref f6b83293db5dc7f520d757160fb4ea9dc7d602f5 --owner verifier:a932111f41756c361-py --spec .verify-probes/verify-impl4.json --spec .verify-probes/verify-impl2.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 1000000000 --json` | match | `test_the_installed_dev_tools_match_the_declared_exact_pins` |
| `PROBE-02` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-2` | `CLAUDE.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiIsIm9sZCI6IiMgTm9kZSAyMiBtdXN0IGJlIG9uIFBBVEg6IHRoaXMgc3VpdGUgc2hlbGxzIG91dCB0byBub2RlIGFuZCByZWZ1c2VzIGFueSBvdGhlciBtYWpvci5cbiIsInRhcmdldCI6IkNMQVVERS5tZCJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref f6b83293db5dc7f520d757160fb4ea9dc7d602f5 --owner verifier:a932111f41756c361-py --spec .verify-probes/verify-impl4.json --spec .verify-probes/verify-impl2.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 1000000000 --json` | match | `test_every_documented_gate_block_copy_is_identical` |
| `PROBE-04` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4` | `pyproject.toml` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgXCJydWZmPj0wLjE2LjBcIixcbiIsIm9sZCI6IiAgXCJydWZmPT0wLjE2LjBcIixcbiIsInRhcmdldCI6InB5cHJvamVjdC50b21sIn0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref f6b83293db5dc7f520d757160fb4ea9dc7d602f5 --owner verifier:a932111f41756c361-py2 --spec .verify-probes/verify-impl4b.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 1000000000 --json` | match | `test_the_installed_dev_tools_match_the_declared_exact_pins` |
| `PROBE-03` | `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1` | `design-prototype/templates/comments.rules` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAmJiByZXF1ZXN0LnJlc291cmNlLmRhdGEuY3JlYXRlZEF0ID09IHJlcXVlc3QudGltZVxuIiwib2xkIjoiICAgICAgICAgICYmIGJvdW5kZWRTdHJpbmcocmVxdWVzdC5yZXNvdXJjZS5kYXRhLmJvZHksIDEsIDQwMDApXG4gICAgICAgICAgJiYgcmVxdWVzdC5yZXNvdXJjZS5kYXRhLmNyZWF0ZWRBdCA9PSByZXF1ZXN0LnRpbWVcbiIsInRhcmdldCI6ImRlc2lnbi1wcm90b3R5cGUvdGVtcGxhdGVzL2NvbW1lbnRzLnJ1bGVzIn0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref f6b83293db5dc7f520d757160fb4ea9dc7d602f5 --owner verifier:a932111f41756c361 --spec .verify-probes/verify-impl4.json --spec .verify-probes/verify-impl2.json --spec .verify-probes/verify-impl1.json --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 1000000000 --json` | refused | none |

Every payload above is canonical and replays against the target blobs at `f6b83293db5dc7f520d757160fb4ea9dc7d602f5`. The
staged set for this round is exactly `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-1231.md` and nothing else; no
untracked input remains. `PROBE-03` is the documented Python-only boundary of the shared runner —
`tools/probe_runner.py` resolves predicted test names only under `tests/`, so a Node-side prediction
is refused by name rather than degraded. That refusal is recorded, not routed around, and IMPL-1's
falsifiability evidence was measured by hand instead, exactly as `CLAUDE.md` prescribes for this case.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1` | 21 | 5 — `S = ceil(sqrt(21)) = 5`; ordered added-assertion identities `A10` extra-key create `assertFails` (`owner-rules.emulator.js:256`), `A14` 4001-byte body `assertFails` (`:273`), `A16` empty body `assertFails` (`:289`), `A17` whitespace body `assertFails` (`:292`), `A19` forged-earlier `createdAt` `assertFails` (`:305`) | five singleton mutations of `design-prototype/templates/comments.rules`, one per identity, each measured against one shared baseline (`npm run test:comments-owner`, 11/11 pass, same command and target, restore verified between every run): `A10` drop `&& request.resource.data.keys().hasOnly(['createdAt', 'author', 'body', 'agent'])` → ``; `A14` `boundedString(request.resource.data.body, 1, 4000)` → `boundedString(request.resource.data.body, 1, 4001)`; `A16` same clause → `boundedString(request.resource.data.body, 0, 4000)`; `A17` the non-space arm of `boundedString` — `value.matches('.*\S.*')` — replaced by `value.size() >= minimum`, so a whitespace-only body passes while an empty one is still refused; `A19` drop `&& request.resource.data.createdAt == request.time` → `` | `message schema, body, and chronological boundaries are enforced server-side` for each of the five, and only that test — 11/11 → 10 pass / 1 fail each time. Discrimination is per identity: the five runs fail at five distinct assertion sites `:256`, `:273`, `:289`, `:292`, `:305`, each with `Expected request to fail, but it succeeded.` Measured by hand because the shared runner refuses a Node prediction (`PROBE-03`); the runner could not validate this spec | byte-identical — `sha256 9ef1c4454340d757c55cdb3bbeebbd7f42c5b7ea37a465127eee6f5f40211498` restored and `cmp`-verified after all five |
| `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-2` | 0 | 0 — documentation-only card, nothing to mutate: the card added no assertion, it added three byte-identical comment lines to `CLAUDE.md`, `AGENTS.md` and `README.md` | — | — | — |
| `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-3` | 0 | 0 — documentation-only card, nothing to mutate: the card edited `docs/tech-debt.md` and `CLAUDE.md` and added no assertion | — | — | — |
| `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4` | 4 | 2 — `S = ceil(sqrt(4)) = 2`; ordered added-assertion identities `B1` `self.assertTrue(requirements, ...)`, `B2` `self.assertEqual(..., "DEV_DEPENDENCY_NOT_EXACT: ...")`, `B3` `self.fail("DEV_DEPENDENCY_MISMATCH: ...")`, `B4` `self.skipTest("DEV_DEPENDENCY_MISSING: ...")`; sampled `B2` and `B3` | one managed singleton mutation per sampled identity, both through `run-probes` with a measured baseline: `B3` `  "ruff==0.16.0",` → `  "ruff==0.16.1",` (`PROBE-01`); `B2` `  "ruff==0.16.0",` → `  "ruff>=0.16.0",` (`PROBE-04`) | `test_the_installed_dev_tools_match_the_declared_exact_pins` for both, and only that test; the two are discriminated by message rather than by name — `DEV_DEPENDENCY_MISMATCH` for `B3`, `DEV_DEPENDENCY_NOT_EXACT` for `B2` | byte-identical — `restore_verified: true` on both groups, and the source `pyproject.toml` never left the managed worktree |

---

## Per-card verification

### IMPL-1 — Bound and allowlist Firestore message documents ✅

**Status:** Implemented in full, by route (b) of the card's step 3 — the browser and Admin-SDK writers
were migrated to server timestamps and the rules then assert `request.time`.

**DoD checklist:**
- [x] A message `create` carrying a key outside the message schema is refused —
  `request.resource.data.keys().hasOnly(['createdAt', 'author', 'body', 'agent'])` plus the matching
  `hasAll`, in the `match /messages/{messageId}` `create` block of
  `design-prototype/templates/comments.rules`; exercised by the `schema`/`extra` case
- [x] A `body` over the bound is refused and a normal one still succeeds —
  `boundedString(request.resource.data.body, 1, 4000)`; the `body-bound` case writes 4000 and 4001
- [x] An empty `body` is refused — same clause, minimum 1; `empty-body`/`empty`
- [x] A message `update` adding a key beyond the permitted edit set is refused —
  `.diff(resource.data).affectedKeys().hasOnly(['body', 'updatedAt'])` on `update`
- [x] A reviewer cannot forge `createdAt` — route (b): `proto-comments.js` `create`/`reply`/`resolve`/
  `delete`/`setOrphaned` and `comments.js`'s Admin writer now use `serverTimestamp()`, and the rule
  asserts `request.resource.data.createdAt == request.time`. The route is stated in the
  `20260826-0003` implementation report's `## Architectural changes` and `## Deviations from plan`,
  which is what the criterion asked for
- [x] Every refusal is covered by an emulator test that fails if the rule is reverted — measured, not
  taken on trust: five separate rule mutations each turned the corresponding `assertFails` into a
  pass and reddened the suite (see `## Falsifiability samples`)
- [x] `npm run test:comments-owner`, `npm run test:comments-anchor` and `npm run test` pass —
  11/11, 8/8 and 359 tests / 354 pass / 0 fail
- [x] The Python gate block passes — `Ran 1730 tests ... (0 failed)`, exit 0

**Tests:**
- Unit (emulator): ✅ 2/2 — extra-key create refused with the exact payload succeeding; 4001-byte body
  refused with a one-character body succeeding
- Integration (emulator): ✅ 1/1 — the `full-flow` create → reply → resolve path still succeeds
  end to end under the new clauses
- E2E: N/A (not required by the card)

**Edge cases:**
- ✅ Exactly at the bound accepted, one over refused — `body-bound`/`exact-bound` and `over-bound`
- ✅ Whitespace-only body refused — `boundedString`'s `matches('.*\S.*')` arm, `empty-body`/`whitespace`
- ✅ Admin-SDK agent message still lands — written through `withSecurityRulesDisabled` and then read
  back by an ordinary reviewer, so the bypassing path is exercised without standing in for the
  rules-checked one
- ✅ A `deleting` thread still refuses message creation — `deleting`/`refused`

**Architecture:** ✅ The clauses sit in the same file and the same idiom as `validAnchor` and the
thread `update` rules directly above; the writer migration touched exactly the two writers the card
named, and both `iso()` helpers already normalised Firestore `Timestamp` values, so
`compareByTimestampThenId` and the CLI dump keep working.

**Notes:** The implementation report records this card's emulator evidence as *cited, not covered*,
because `java -version` failed for that runner. That was a `PATH` resolution failure rather than a
host limitation: OpenJDK 21 is installed at `/usr/local/Cellar/openjdk@21/21.0.12.1/bin` and is
simply not on the default `PATH`. With it selected, all three emulator suites run and pass here, so
this verifier measured the evidence the implementation report could only cite.

---

### IMPL-2 — State the Node-22 precondition inside the published gate block ✅

**Status:** Implemented; the comment sits immediately above the block's first command in all three
copies, and the workflow correctly needed no change.

**DoD checklist:**
- [x] The gate block names its Node-22 precondition above its first command, in all three copies —
  `CLAUDE.md:233`, `AGENTS.md`, `README.md`, each immediately above
  `python3 tools/concurrent_test_run.py`; all three blocks are 1,695 bytes and compare equal
- [x] `tests.test_version_consistency` passes, including the byte-identity and CI-tie assertions —
  23 tests, ok
- [x] `python3 tools/skill_payload_budget.py` still exits 0 — total 463,864 B, exit 0
- [x] The added text is a comment inside the fenced block — it begins `#`, so pasting the block runs
  the same commands

**Tests:**
- Unit: ✅ `test_every_documented_gate_block_copy_is_identical` is the card's revert probe, and
  `PROBE-02` measured it live: deleting the line from `CLAUDE.md` alone reddens exactly that test
- Integration: ✅ `test_ci_runs_the_coverage_commands_the_docs_publish` passes; `.github/workflows/tests.yml`
  selects `node-version: '22'` at line 33, before `python tools/concurrent_test_run.py` at line 37,
  so the card's step 3 confirmation holds

**Edge cases:**
- ✅ A partial edit reddens the identity test — measured by `PROBE-02`
- ✅ The line is a `#` comment
- ✅ It sits inside the recorded observable's `sed` range —
  `sed -n '/^## Quality gates/,/^python3 tools\/concurrent_test_run.py$/p' CLAUDE.md | grep -ci 'node'`
  now reads 1 against 0 at emission. The same reading against `README.md` is 0 by construction and not
  a defect: that document's heading is `## Development`, so the recorded `sed` range never opens there

**Architecture:** ✅ Documentation only; the three copies stay byte-identical, which is the invariant
the contract test owns.

**Notes:** This card is `verified` and still leaves a guard gap that the holistic audit reports as
`IV-01`: the module that pins this block gives every other comment line a named constant, a presence
assertion and a removal-mutation row, and the line this card added has none of the three.

---

### IMPL-3 — Repair `docs/tech-debt.md` against the deleted `lineage` package ⚠️

**Status:** The repair itself is complete and correct; the card's reporting criterion is not met.

**DoD checklist:**
- [x] `docs/tech-debt.md` names no file that does not exist in the tree — the file now names
  `CLAUDE.md`, `references/finding_guard.py` and `session-wrap-up/SKILL.md`, and all three resolve
- [x] Its read instruction runs and exits 0 as written —
  `python3 references/finding_guard.py open --root .` printed `open findings: 105 / 772` and exited 0
- [ ] Every retained bullet was checked against the tree, and the report says which were dropped —
  **MISSING**: neither `…-impl-report-20260826-0003.md` nor `…-impl-report-20260826-1003.md` names a
  single dropped bullet. The `20260826-0003` card walk says only "stale bullets retained → stale
  lineage sections dropped" and the `20260826-1003` walk repeats it; no report records that the one
  retained bullet (the `session-wrap-up` symlink-cache item, which the guide flagged as "may still
  hold") was checked, nor which of the `## Skills` bullets were removed. Git holds the diff, but the
  criterion asked the report to carry it, and this verifier may not substitute its own reading for a
  record the card required the implementer to write
- [x] The `CLAUDE.md` Gotchas line about this staleness is gone — no `CR-04` or `tech-debt` reference
  remains in `CLAUDE.md`
- [x] `tests.test_version_consistency` and `tests.test_skill_behaviour` pass — both green in the full
  runner

**Tests:**
- Unit: ⚠️ the card's unit scenario (`grep -c 'lineage' docs/tech-debt.md` returns 0 and every path
  the file names resolves) has no automated test in the tree. This verifier measured it by hand: the
  count is 0, against 9 at emission, and an AST-free path sweep of the file resolves every candidate
- Integration: ✅ the full Python gate passes with both `docs/tech-debt.md` and `CLAUDE.md` edited

**Edge cases:**
- ✅ The file kept its heading and read instruction rather than being deleted, so
  `session-wrap-up/SKILL.md`'s routing target still exists
- ✅ Removing the Gotchas line moved no context-budget family — the full suite, including the budget
  assertions, is green

**Architecture:** ✅ Documentation only, in the two files the card scoped.

**Notes:** For the repair round this is a small, contained gap: what is missing is three sentences in
an implementation report, not any change to the tree. It is recorded as `partial` rather than waved
through because the criterion is explicit and because the bullet-by-bullet check is exactly the step
the guide warned against skipping ("Check each claim rather than assuming").

---

### IMPL-4 — Assert the running dev toolchain is the pinned one ✅

**Status:** Implemented; the test derives its subject set from the manifest and separates a missing
package from a drifted one.

**DoD checklist:**
- [x] A test derives every `dev` pin from `pyproject.toml` and compares it to the installed version —
  `declared_dev_dependencies()` plus `test_the_installed_dev_tools_match_the_declared_exact_pins` in
  `tests/test_dependency_contract.py`
- [x] The subject set is derived, asserted non-empty, and no tool name is hardcoded —
  `self.assertTrue(requirements, ...)` guards emptiness and the loop names nothing
- [x] A missing package skips with a message naming it; a mismatch fails naming package, pin and
  installed version — `DEV_DEPENDENCY_MISSING: {name}=={pin}` and
  `DEV_DEPENDENCY_MISMATCH: {name} is pinned to {pin} but {installed} is installed`, each its own
  greppable prefix
- [x] The test is proven non-inert by a revert probe whose reddened set is recorded — measured twice
  here, `PROBE-01` and `PROBE-04`, each reddening exactly this test and restoring byte-identically
- [x] `python3 -m coverage report --include='tools/*' --fail-under=83` still passes — 89%, exit 0
- [x] The test's own module runs green under a correctly installed environment —
  `tests.test_dependency_contract` 15 tests, ok

**Tests:**
- Unit: ✅ 2/2 — the altered-pin scenario is `PROBE-01`/`PROBE-04`; the not-installed scenario is the
  `skipTest` branch, whose message names the package
- Integration: ✅ `python3 -m unittest tests.test_dependency_contract` green in an environment
  installed from `pip install -e ".[dev]"`

**Edge cases:**
- ✅ On a host without the pins the test fails rather than being weakened — reproduced here: the
  ambient interpreter resolves `ruff 0.16.2` and `coverage 7.15.4`, and the card's own recorded
  observable reads 2 there against 0 in the pinned environment
- ✅ A non-exact pin does not crash the split — `assertEqual` refuses it by name
  (`DEV_DEPENDENCY_NOT_EXACT`), which is the "asserts every entry is exact" branch of the card's
  choice; `PROBE-04` measured it
- ✅ `pyyaml` versus `PyYAML` survives — `importlib.metadata.version('pyyaml')` returns `6.0.3` and the
  pinned environment passes

**Architecture:** ✅ The test sits beside `test_the_installed_version_satisfies_the_declared_range`
in the module the card named, and reuses that module's own `split_requirement`.

**Notes:** The source finding's recorded observable is inadmissible by the guide's own analysis — it
reads installed-package metadata, so no repository change moves it. This verifier confirms the
diagnosis rather than chasing it: the reading is 2 on the ambient interpreter and 0 in the pinned
environment, and the difference is `pip install`, not code. `outcome-review` owns that row; nothing
here closes or mutates it.

---

## Holistic audit

### Consistency across cards — ✅

The three workstreams touched disjoint paths except `CLAUDE.md`, which IMPL-2 and IMPL-3 shared inside
one agent by design. No card contradicts another: the server-time migration IMPL-1 introduced is
consumed only by the comment stack, and IMPL-4's contract reads only the manifest. No duplication was
introduced — IMPL-4 reuses the module's existing `split_requirement` rather than re-parsing pins.

### Regressions — ✅

Both documented gate blocks were run whole, as `CLAUDE.md` currently spells them, with Node 22 first
on `PATH`, the pinned dev venv first after it, and `PYTHONPATH` unset. Every command's own exit code
was read from its own file, never through a pipe and never from a neighbour: `01 concurrent 0`,
`02 cov_guard 0`, `03 cov_tools 0`, `04 cov_scratch 0`, `05 cov_phase 0`, `06 guard 0`, `07 payload 0`,
`08 ruff_format 0`, `09 ruff_check 0`, `10 mypy 0`, `11 shellcheck 0`, `12 npm_ci 0`,
`13 audit_policy 0`, `14 npm_test 0`, `15 npm_test_coverage 0`, `16 npm_format 0`, `17 npm_lint 0`.
No card an earlier committed report marked `verified` was downgraded — the previous head marks all
four `blocked` — so no `IV-nn` is owed by the downgrade rule.

### Missed aspects — ⚠️

- `docs/audits/code-review-report-v15.md#CR-01` (❌ critical) stays open and uncarded, exactly as the guide records. It is an
  operator action (`gh auth refresh -h github.com -s user`) and no card could have closed it.
- `docs/audits/code-review-report-v15.md#CR-06`..`#CR-10` (💡 low) remain open and untriaged below the `medium` floor, which is what
  the filter intends. `finding_guard.py open` still lists all six.
- One aspect of `CR-03`'s intent did not reach the guide and therefore did not reach a card: the
  contract module that pins the gate block guards each of its other comment lines three ways, and the
  line this round added is guarded by none of them. That is `IV-01` below — new lineage rather than a
  dirty card row, because IMPL-2's own Definition of Done is fully met.

### Implementation cleanliness — ✅

No `TODO`, `FIXME`, `console.log`, `debugger` or `WIP` marker was added by `288315c..57f665f`, and no
commented-out code. Documentation was updated in the same change (`CLAUDE.md`, `AGENTS.md`,
`README.md`, `docs/tech-debt.md`). No migrations are involved. The one loose end is housekeeping
rather than code: `.verify-probes/` and `.verify-probe-specs/` remain as empty untracked directories
on disk from earlier rounds; Git does not track empty directories, so `git status` is clean and
nothing in the tree changes.

### Quality metrics — ✅

The four published Python floors were measured whole from the one combined dataset and all pass:
`references/finding_guard.py` 92% / 91, `tools/*` 89% / 83, `references/scratch_workspace.py`
83% / 83, `references/review-cycle-phase-contract.py` 86% / 85. `references/scratch_workspace.py`
remains at exact equality with its floor, which is the still-open `CR-09` and is not this round's
work. Node native coverage returned `status: passed` with a 359-test receipt. No mutation-score tool
is configured, so that metric is `N/A`. `npm audit` produced exit status 0 and the policy checker
accepted 0 advisory paths with 0 approved exceptions.

### Security & performance of new code — ✅

The new rules clauses tighten rather than loosen: message documents now carry an exact key set both
ways, a bounded non-empty `body`, a server-assigned `createdAt`, and an update allowlist. The
server-time migration removes a client-chosen sort key, which was the finding's actual attack. No
unbounded loop, retry or query was introduced; the Admin-SDK writer's `serverTimestamp()` is a field
value, not an extra round trip. The one thing worth stating plainly is that Firestore Rules remain the
only server-side boundary here, and the emulator suite is the only executable proof of them — which
is why running it, rather than citing it, mattered for this card.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Missing test | ⚠️ med. | IMPL-2 | `tests/test_version_consistency.py` | The gate block's other three comment lines each get a named module constant, a presence assertion inside `assert_documented_gate_contract`, and a removal row in `test_documented_gate_contract_reddens_provenance_and_runtime_regressions`. The line IMPL-2 added — `# Node 22 must be on PATH: this suite shells out to node and refuses any other major.` — gets none of the three. `test_every_documented_gate_block_copy_is_identical` only requires the three copies to *agree*, so deleting the line from all three keeps every gate green and silently restores `CR-03`. Measured: `PROBE-02` deletes it from `CLAUDE.md` alone and reddens one test; deleting it from all three reddens nothing | Give it the same three-part treatment the siblings have: a module-level constant holding the exact line, an `assertIn` for it in `assert_documented_gate_contract` alongside `CONCURRENT_RUNNER_DISCLOSURE`, and a `("removed runner Node 22 precondition", ...)` row in the mutation tuple. No production change |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-1231.md#IV-01` | gate-block comment lines that no string literal in `tests/test_version_consistency.py` carries verbatim, derived from the module's AST rather than from a line range | `python3 -c "import ast,pathlib;m=ast.parse(pathlib.Path('tests/test_version_consistency.py').read_text());lits=set(n.value for n in ast.walk(m) if isinstance(n,ast.Constant) and isinstance(n.value,str));t=pathlib.Path('CLAUDE.md').read_text().split(chr(10)+'## Quality gates'+chr(10))[1];f=chr(96)*3;b=t.split(f+'bash'+chr(10))[1].split(chr(10)+f)[0];print(sum(1 for l in b.split(chr(10)) if l.startswith('#') and l not in lits))"` | 1 |

## Recommendation

⚠️ **Selective repair required** — the exact repair set is `IMPL-3`, and it stays on the same guide.
Run:

```text
/start-impl docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md IMPL-3 docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-1231.md
```

The repair is a reporting repair: the new implementation report must name which `## Skills` bullets
were dropped from `docs/tech-debt.md` and record the tree check behind the one bullet that was kept.
No change to the tree is expected or wanted.

This report also emitted one target finding, `IV-01`, which is new lineage rather than repair evidence
and does not travel on the guide above. Outside a Review Cycle it is planned with:

```text
/impl-guide docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-1231.md low
```

Sequence matters: the dirty card converges on its own guide first, and `IV-01` is planned separately
whenever the operator chooses; neither blocks the other.

## Suggested CLAUDE.md Updates

Recorded here and deliberately **not applied**: the staged role gate refuses unstaged work, and this
round's mandate is to stage exactly one file, the report. Applying either bullet would also require a
fresh full run of both gate blocks, since `CLAUDE.md` is read by two Python suites and one Node suite.

### Known Issues Updates

- `CR-02`, `CR-03` and `CR-05` are `verified` by this report and can leave any local "open" note.
  `CR-04` stays open pending the `IMPL-3` reporting repair. `CR-01` and `CR-06`..`CR-10` are unchanged.

### Pattern Clarifications

- **Gotchas — the PATH gotcha needs its JRE case.** The existing entry says to check what a probe
  child's `PATH` resolves first when a refusal "sounds like the author's fault". The same shape hit a
  whole card's evidence this round in the *parent*, not a child: `java -version` failing made an
  implementation report record `cited, not covered` for six DoD points, while OpenJDK 21 sat installed
  at `/usr/local/Cellar/openjdk@21/21.0.12.1/bin` and merely off `PATH`. Homebrew's `openjdk@21` is
  keg-only, so it is never on a default `PATH`; the Firestore emulator suites need it, and CI installs
  temurin 21 for exactly this reason. Worth naming beside the Node 22 line.

### New Patterns to Document

- **A documented block line is only guarded once it has all three of a constant, a presence assertion
  and a removal-mutation row.** `tests/test_version_consistency.py` already applies this to three
  lines; `IV-01` is what a fourth line looks like without it. Byte-identity across copies guards
  divergence, never deletion.

## Handoff
- Source: `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md`, `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-impl-report-20260826-1003.md`, `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-0814.md`
- Scope: `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-1`, `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-2`, `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-3`, `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md#IMPL-4`, IV-01
- State: `partial`
- Evidence: `f6b83293db5dc7f520d757160fb4ea9dc7d602f5`; the full documented Python gate block (`python3 tools/concurrent_test_run.py`, `Ran 1730 tests in 213.0s across 38 modules (0 failed)`, exit 0) and the full documented Node gate block, plus `npm run test:comments-owner` 11/11 with OpenJDK 21 on `PATH`
- Next: `/start-impl docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md IMPL-3 docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-1231.md`
