# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-18 10:36:14
- **Branch:** main
- **Commit:** `ec4b89d0f063dd251f44b414f70cd72279ac308a` — docs: record the round-2 repair evidence and the residue guard
- **Impl guide:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`
- **Implementation report:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-impl-report-20260818-0938.md`
- **Goal doc:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-goal.md`
- **First guide:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260817-2209.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md`
- **Attempted cards:** `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-06`
- **Source reports:** `docs/audits/code-review-report-v14.md`, `docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247-impl-guide-20260817-1522-verify-report-20260817-1751.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 9.0.0
- **Reasoning tier applied:** the two halves are resolved independently, per `references/runtime-execution.md` and CLAUDE.md's off-scale branch. **Model half — resolved: Opus 5**, read from this session's own runtime identity. **Effort half — unresolved.** This verifier runs as a launched sub-agent; no effort parameter reading and no live enumeration of accepted effort values is reachable from inside it, so nothing here is recorded as a point on the effort scale, and no list of accepted effort values is invented to fill the gap. The unresolved half is **not** folded into the model half. The final implementing rung recorded by the report under test is `standard`/`default` → Sonnet 5, effort `xhigh`; on the model coordinate this verification is therefore stronger than the card's final implementation rung, and it is nowhere `economy`. The degradation this leaves is stated rather than hidden: the effort coordinate is unproven, not proven equal.
- **Managed-probe capacity evidence:** limits `--max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 5000000000`; conservative estimate `allocated_bytes 16920576` / `logical_bytes 14695356` by method `git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead; repository line-ending config expands=False; CRLF worst case (every LF doubled) applied to 0 paths; $Id$ keyword worst case applied to 0 paths; working-tree-encoding worst case (four bytes per code point plus a byte-order mark) applied to 0 paths; 0 declared checkout filters neutralized per command (none) … sparse checkout enabled=False; 0 submodule entries counted as empty directories; live declared spec/overlay bytes, symlink targets, and parent directories rounded to filesystem allocation unit 4096`; observed managed allocated bytes before/after `0` → `16523264` (logical `0` → `14729955`); free bytes before/after `16614105088` → `16597057536`; live-owner concurrency before `[]`, after `["verifier:v14-round2-20260818-1035"]` (max 1); result `admitted: true`, `allocation_created: true`, `success: true`, one spec, `returncode 0`, `refusal_reason: null`. No refusal preceded it.
- **Managed-probe owner closeout:** owner `verifier:v14-round2-20260818-1035`; JSON closeout `{"clean": true, "lease_absent": true, "owner": "verifier:v14-round2-20260818-1035", "path": "/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-2ccfa0641aa22ee25275a3b55847df2c", "path_absent": true, "proof_error": null, "registration_absent": true}`.
- **Source-integrity evidence:** measured, not narrated. Git residue at hand-back, each with its command: `0` worktrees beyond the primary checkout (`git worktree list | tail -n +2 | wc -l`), `0` `impl-save/*` tags (`git tag -l 'impl-save/*' | wc -l`), `0` `worktree-wf_*` branches (`git branch --list 'worktree-wf_*' | wc -l`) — the three counts `…-0341.md#IV-01` measured as `1`, `1`, `8` are now zero. `HEAD` was `ec4b89d0f063dd251f44b414f70cd72279ac308a` before and after every measurement. No shared or local Git configuration was written (`git config --local --list` unchanged, ten entries, no probe-authored key), no hook installed, no object maintenance run, and no ref, branch or tag created or deleted by this verification. The two hand-measured Node mutations were each restored and `cmp`-verified byte-identical, with the contract test returning to `# pass 4 / # fail 0` afterwards; the temporary probe-spec directory this verification created outside the index (`.verify-probe-specs/`) was removed and the tree re-measured. `git status --porcelain` at hand-back lists this report, staged, and one file this verification did not author and must not touch: `A docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341-impl-guide-20260818-0846-verify-report-20260818-1028.md`, staged by a **concurrent session** verifying the sibling `IV-01` guide in this same working tree. That concurrency is recorded rather than smoothed away: it is the one environmental fact that could confound a re-run of the figures below.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/impl-verify/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` → `{"allocated_bytes":0,"duplicate_owners":[],"logical_bytes":0,"managed_path_count":0,"managed_registered_count":0,"private_object_stores":[],"registry_path_divergence":[],"rows":[],"violations":[]}`, rc 0. Its scope is the **managed** probe root only; the three residue counts above are the separate reading that covers `.claude/worktrees/`, which this audit is structurally blind to.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 11 |
| ✅ Implemented | 11 (100%) — cumulative through this head |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 1 (IMPL-07, accepted in round 1) |
| 🗑️ No longer needed | 0 |
| Total DoD points | 82 |
| DoD points met | 82 (100%) |
| Tests required | 11 (one `Test scenarios` block per card) |
| Tests existing | 11 (100%) |
| Tests passing | 1291 / 1295 executed, 0 failed (Python `Ran 985 tests` `OK` with zero skips; Node `# tests 310 / # pass 306 / # fail 0 / # skipped 4` — the four skips are the pre-existing Firestore/emulator cases, unchanged) |
| Branch coverage (changed files) | `references/finding_guard.py` 93%, `tools/*` 86%, `references/scratch_workspace.py` 84%, `references/review-cycle-phase-contract.py` 85% — all four floors rc 0 |
| Mutation score (changed files) | N/A — no mutation harness is configured; non-inertness measured by three independently authored revert probes |
| New findings (holistic audit) | 2 |

## Completion score: 100%

Calculate: (11 * 1.0 + 0 * 0.5) / (11 - 0) * 100 = 100%. This is the **cumulative** figure the chain
folds to, not this pass's own scope: this pass re-measured two cards and abstained on nine.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-01` | not checked | verified at `…-0341`; no file in its declared scope (`references/finding_guard.py`, `tests/test_foreign_repo_gate.py`) changed in `0864f06..ec4b89d` |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-02` | not checked | verified at `…-0341`; `references/scratch_workspace.py` and `tests/test_scratch_workspace_contract.py` unchanged in `0864f06..ec4b89d` |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-03` | not checked | verified at `…-0341`; same declared scope as `IMPL-02`, unchanged in `0864f06..ec4b89d` |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-04` | not checked | verified at `…-0341`; same declared scope as `IMPL-02`, unchanged in `0864f06..ec4b89d` |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-05` | not checked | verified at `…-0341`; `design-prototype/tools/test/quality/executable-quality.test.js` unchanged in `0864f06..ec4b89d` |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-06` | verified | `28b08e8` carries the shipped work; the two previously-unmet record bullets are met by `…-impl-report-20260818-0938.md`'s five evidence sections and its two probe rows. Independently re-measured here: both revert probes re-run by hand and both `match`, the seven-hop spine reproduced live PID-for-PID, `ENOBUFS` and the `NODE_V8_COVERAGE`/`execArgv` refutations re-measured, the coverage transcript re-measured at 85,520 B against the 1,048,576 B default, `timeout 900 npm run test` rc 0 in 112 s with `# fail 0` |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-07` | not checked | verified at `…-0341`; `CLAUDE.md`, `CHANGELOG.md`, `tests/test_binding_behaviour_claim_contract.py` unchanged in `0864f06..ec4b89d` |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-08` | verified | re-measured because **both** its declared files changed in `0864f06..ec4b89d` (`0cd81af`, the sibling `IV-01` round). Guard intact and green (4/4), template bullet still reads `of this guide`, the soft-wrapped `first pass records\n`none`` sentence preserved, `skill_payload_budget.py` rc 0 at 29,551 B, floors still exactly 26/5, and managed probe `PROBE-V4` reddens exactly two tests |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-09` | not checked | verified at `…-0341`; `CLAUDE.md`, `AGENTS.md`, `README.md`, `tests/test_version_consistency.py` unchanged in `0864f06..ec4b89d` |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-10` | not checked | verified at `…-0341`; `.github/workflows/tests.yml`, `tests/node_runtime.py` and the three named contract modules unchanged in `0864f06..ec4b89d` |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-11` | not checked | verified at `…-0341`; `tests/test_lightweight_contract.py` unchanged in `0864f06..ec4b89d` |

Nine `not checked` rows are abstentions under `impl-verify/SKILL.md`'s re-measurement scope, not
downgrades: each card is `verified` in the committed chain head and no file in its declared scope
moved since the commit that head evidences. No card was downgraded, so no `IV-nn` downgrade row is
owed; the two findings below are new holistic lineage, not regressions of a closed card.

## Verification chain

- Report under test: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-impl-report-20260818-0938.md`
- Previous verification-chain head: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md`
- New head: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-1036.md`
- Attempted set: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-06`
- Re-measured set: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#{IMPL-06,IMPL-08}` — the attempted card, plus `IMPL-08` because both files in its declared scope changed since `0864f06`
- Cumulative verified set: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07,IMPL-08,IMPL-09,IMPL-10,IMPL-11}` — ten from the `…-0341` head plus `IMPL-06` here; the nine `not checked` rows subtract nothing

### Input validation

Every gate in `impl-verify/SKILL.md`'s invocation contract was measured, not assumed:

- the implementation report is committed at `ec4b89d0f063dd251f44b414f70cd72279ac308a`; its `Source guide` and `## Handoff` Source both name the exact guide argument, and its single `## Card results` ref belongs to that guide;
- guide, Goal doc and implementation report agree on the five-value Goal tuple (Goal doc, First guide, Parent cycle, floor `medium`, profile `default`); the guide spells the floor `**Severity filter:**` and the other two `**Severity floor:**`, a label difference and not a value difference;
- the attempted-card set is explicit (`#IMPL-06`), has no duplicates, contains no card outside the guide, and equals the exact repair selection the `…-0341` head computed — correct for a repair pass;
- it names `Previous verification-chain head: docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md`, which is the committed previous head and verifies this same guide (`- **Impl guide:**` in that report names the guide argument byte-for-byte);
- Git ancestry proves order rather than filenames: `git merge-base --is-ancestor 3714de8 ec4b89d` succeeds — the chain-head commit `3714de8` (2026-08-18 04:18:32) is an ancestor of the implementation-report commit `ec4b89d` (2026-08-18 09:57:14). The guide commit `d0a4ab0` is an ancestor of both.

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-V4` | `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-08` | `tests/test_report_content_contract.py` | `    return not head_path.startswith(f"{stem}-verify-report-")\n` → `    return False\n` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref ec4b89d0f063dd251f44b414f70cd72279ac308a --owner verifier:v14-round2-20260818-1035 --spec .verify-probe-specs/iv-chainhead.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 5000000000 --timeout 900 --json` | match | `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing`, `test_the_predicate_reads_none_and_the_two_measured_shapes` (`ran=4/4`) |
| `PROBE-V5` | `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-06` | `design-prototype/tools/README.md` | the whole `### Nested full-suite run: what \`npm run test\` waits on` subsection, heading to end of file (4,462 B at offset 8,677 of 13,139) → deleted | hand-measured (see below): `node --test test/quality/nested-gate-contract.test.js` from `design-prototype/tools` with `/usr/local/opt/node@22/bin` first on `PATH` | match | `README nested-run diagnosis names every required element of the determination`, `README states the determination is not the proven cause of the 57-minute instance` (baseline `# pass 4 / # fail 0` → `# pass 2 / # fail 2`) |
| `PROBE-V6` | `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#IMPL-06` | `design-prototype/tools/test/comments/panel-controls.test.js` | the 40-byte line `  { timeout: BROWSER_TEST_TIMEOUT_MS },\n` at offset 15,166, first of four → deleted | hand-measured (see below): `node --test test/quality/nested-gate-contract.test.js` from `design-prototype/tools` with `/usr/local/opt/node@22/bin` first on `PATH` | match | `every browser-backed panel-controls test declares a test-level timeout, and no other test does` (baseline `# pass 4 / # fail 0` → `# pass 3 / # fail 1`) |

`PROBE-V4` ran through the sole managed CLI; its admission, result and owner closeout are in the
metadata above, and it never touched the shared working tree — which is what made it safe to run
while a concurrent session was working in that tree. `PROBE-V5` and `PROBE-V6` are Node-side, which
`tools/probe_runner.py` correctly refuses (`predicted-test-unknown` — it resolves predicted names
only under `tests/`), so per CLAUDE.md they were measured by hand: baseline run first and recorded
(`# tests 4 / # pass 4 / # fail 0`), snapshot taken, byte-exact payload applied, command run,
snapshot restored, each restore `cmp`-verified byte-identical, and a post-restore sanity run back to
`4/0`. Both payload offsets were verified against the artifacts before mutating: `README.md` is
13,139 B with the heading at byte 8,677, and `panel-controls.test.js` carries the 40-byte option
line at offsets 15,166 / 16,244 / 27,786 / 29,768 — exactly four, matching the invariant the
contract test pins.

`PROBE-V5` and `PROBE-V6` re-execute the two probes the implementation report specifies as
`PROBE-F1` and `PROBE-F2`, independently authored from the artifacts rather than copied from that
report's cells; both reproduce its recorded verdicts and counts. One recording imprecision worth
naming without inflating it into a finding: the implementation report's `PROBE-F1` cell abbreviates
both reddened test names (dropping `of the determination` and `of the 57-minute instance`), and its
`PROBE-F2` cell records the failing **assertion message** rather than the test name. Both remain
unambiguous — the abbreviations are unique prefixes and the message occurs in exactly one test — so
the DoD's "the reddened set is recorded" is met, but the exact names are the ones above.

---

## Per-card verification

### IMPL-06 — Record what the nested gate waits on, and bound the browser tests ✅

**Status:** the two record bullets the `…-0341` head measured as unmet are now met by a new
implementation report whose every falsifiable claim this verifier re-measured; every claim held,
with one analytical error found inside the record and carried forward as `IV-01` rather than as a
DoD gap.

**DoD checklist:**
- [x] The README subsection records the determination with every listed element, including both refuted hypotheses and their measured numbers — read at this HEAD in `design-prototype/tools/README.md` under `### Nested full-suite run: what \`npm run test\` waits on`, and pinned by `README nested-run diagnosis names every required element of the determination`, which `PROBE-V5` proves non-inert
- [x] Each of the four browser-backed tests declares `{ timeout: BROWSER_TEST_TIMEOUT_MS }` with `BROWSER_TEST_TIMEOUT_MS = 300_000` — measured directly: exactly four occurrences at byte offsets 15,166 / 16,244 / 27,786 / 29,768, above the 78,912 ms worst case and the 400 s loaded gate run, and the README states the value is a *diagnostic ceiling, not a performance budget*
- [x] `nested-gate-contract.test.js` reads both artifacts and pins the relationship as an invariant — `browser-backed == declares a test-level timeout`, asserted in both directions with an explicit non-vacuity guard on each side and no literal count; the separate constant test asserts `>= 300000`, the floor form the card asked for
- [x] The determination is stated as *"the only unbounded waits in the measured spine, with the CPU-idle and stack signatures matching the capture"*, explicitly not as the proven cause, and the five non-reproducing runs (400/160/141/120/111 s) are recorded as a result
- [x] **The implementation report records the per-hop stdio table, the captured tree including the panel-controls row, the ranked determination, each refuted hypothesis with its refuting measurement, and the five reproduction attempts with timings** — all five present in `…-impl-report-20260818-0938.md`, and each independently checked below. The one defect found is an incorrect enforcement attribution inside the table, not a missing element; it is `IV-01`
- [x] **A revert probe is specified for the integrator, and its reddened set recorded** — `PROBE-F1` and `PROBE-F2` in that report's `## Probe results`, with byte-exact payloads that this verifier confirmed against the artifacts before re-running both as `PROBE-V5`/`PROBE-V6`; both `match`
- [x] `timeout 900 npm run test` rc 0 with `# fail 0` and both language blocks green — re-measured here: rc 0 in 112 s, `# tests 310 / # pass 306 / # fail 0 / # skipped 4`, with this report staged for the re-run recorded in `## Staged re-run`

**What this verifier re-measured in the record, claim by claim:**

- **Per-hop stdio table, hop 2.** `runCoveragePackageCommand` in `design-prototype/tools/test/quality/executable-quality.test.js` calls `spawnSync(command, commandArgs, { cwd, detached: true, encoding: 'utf8', env, timeout: budget })` with `COVERAGE_PACKAGE_BUDGET_MS = 300000` and no `stdio` or `maxBuffer` override, followed by `killCoverageProcessGroup(result.pid)`. Every cell of that row is correct as written.
- **Per-hop stdio table, hop 4.** `run()` in `design-prototype/tools/quality/run-node-coverage.js` calls the module's `spawnSync` alias with only `{ cwd: root }` — no `stdio`, no `encoding` (the result is concatenated through `toBuffer`, so raw buffers), no `maxBuffer`, and **no timeout**. The row's "NOT SET — unbounded on its own" is correct, and so is the `## Warnings` entry that follows from it.
- **The captured process tree.** Reproduced live during this verification's own `npm run test`, in shape and parentage: `timeout 900 npm run test` → `npm run test` → `node --test` → `node test/quality/executable-quality.test.js` (0.0 % CPU, state `S`) → `npm run test:coverage --evidence-file …` (state `Ss`, a session leader, which is what `detached: true` produces) → `node quality/run-node-coverage.js --evidence-file …` → `node --experimental-test-coverage --test` → **`node test/comments/panel-controls.test.js`** — the row the operator's original five-process capture omitted, present here as a child of the inner runner exactly as the report records it. `node test/comments/panel-controls.test.js` also appears as a direct child of the outer runner, as the report's row `41607` records.
- **stdio / `maxBuffer` refutation.** Re-measured both halves. The real transcript for 310 tests is **85,520 B** by this verifier's own `npm run test:coverage` receipt (`"status":"passed","tests":310,"evidence_bytes":85520`), against the 1,048,576 B default neither spawn overrides — the report's 85,467 B and the README's 84,326 B are the same measurement on different runs. A deliberate 2 MiB overflow with no `maxBuffer` override returned `{"status":null,"signal":"SIGTERM","error":"ENOBUFS","elapsed_ms":359}` — it does not hang.
- **`COVERAGE_INSTRUMENTED` refutation.** Re-measured with a throwaway test file: under plain `node --test` the child reports `{"NODE_V8_COVERAGE":null,"execArgv":[]}`; under `node --experimental-test-coverage --test` it reports `{"NODE_V8_COVERAGE":"/var/…/node-coverage-zEiYEY","execArgv":[]}`. Nesting stops at one level, and the guard at `test/quality/executable-quality.test.js` — `process.execArgv.includes('--experimental-test-coverage') || process.env.NODE_V8_COVERAGE !== undefined` — does rest entirely on the environment half. The report's warning is correct.
- **Shared lock / port / temp-path refutation.** The report re-reads rather than re-measures this one and says so. Re-read here too, and confirmed in production: `fs.mkdtempSync(...)` plus `fs.openSync(file, 'wx', 0o600)` in `quality/run-node-coverage.js`, and `server.listen(0, '127.0.0.1', …)` in `panel-controls.test.js`. The refuting evidence for this hypothesis was a code reading in the guide too, so recording it as one is faithful, not a gap.
- **Five reproduction attempts.** Recorded with rc, elapsed and pass/fail, including run 2 marked `discarded, self-inflicted` because it overlapped the round's own probe mutation. Disclosing a contaminated run rather than deleting it is the right handling. This verification adds a sixth clean data point: rc 0 in 112 s.

**Tests:** Unit ✅ the two invariants plus the two README-content tests, 4/4, and both revert probes match. Integration ✅ full Node block under `timeout 900`, full Python block, both with Node 22 first on `PATH`.

**Edge cases:**
- ✅ A too-tight timeout is avoided; 300 s sits far above this run's whole-suite 112 s and above the 400 s-under-load case the README names
- ✅ `protocolTimeout` is presented as supporting, never as the gating observable
- ✅ Neither this card nor `IMPL-05` edited `quality/executable-quality-baseline.json`, and no floor broke

**Architecture:** ✅ scope respected — `executable-quality.test.js` and `run-node-coverage.js` were read, never written, in `0864f06..ec4b89d`; `design-prototype/tools/README.md` and not the repository-root `README.md`.

**Notes:** the repair produced no commit of its own, which is defensible for a card whose remaining
work was a record. What is not defensible is the cell that names another guide's commit as this
card's result — `IV-02`.

---

### IMPL-08 — Guard the implementation report's chain-head cell ✅

**Status:** re-measured, not re-read, because commit `0cd81af` (the sibling `IV-01` round) rewrote
**both** files in this card's declared scope; nothing the card established was lost.

**DoD checklist (the bullets the sibling commit could have moved):**
- [x] The class still derives its subject set from `tracked_markdown_records()`, narrowed by `-impl-report-\d{8}-\d{4}\.md$` **and** the `docs/impl-guides/` prefix, and skips a report carrying no chain-head bullet
- [x] `CHAIN_HEAD_RULE_COMMIT = "d3109e3"` is still the module constant, still consumed through `paths_added_before(...)`, with `skipTest` on either `None`; no second ancestry helper exists
- [x] `ChainHeadInImplementationReportsTests` is still placed directly after `AbsoluteLineRangeInExpectedEffectsTests`; the sibling's new `SourceIntegrityGitResidueInImplementationReportsTests` was added *after* it, not between
- [x] Floors still exactly `PRE_RULE_CHAIN_HEAD_REPORT_FLOOR = 26` / `PRE_RULE_CHAIN_HEAD_VIOLATION_FLOOR = 5`, and re-measured live at 26 carrying reports and 5 violators — the frozen half has not drifted
- [x] The prospective sweep is **no longer vacuous**: it now holds three post-rule subjects (`…-impl-report-20260818-0249.md`, `…-impl-report-20260818-0938.md`, `…-0846-impl-report-20260818-0938.md`), all conforming. The card's edge case predicted exactly this first bite, and it landed
- [x] `start-impl/SKILL.md`'s template bullet still reads `- **Previous verification-chain head:** {exact verification-report path of this guide | \`none\`}`, and the soft-wrapped `first pass records\n\`none\`` sentence `tests/test_lightweight_contract.py` pins is intact
- [x] `python3 tools/skill_payload_budget.py` rc 0. The file is now **29,551 B**, not the 29,996 B the card recorded: the sibling round trimmed free prose elsewhere in it. The card's byte figure was a plan-time measurement, its gating observable was the tool's exit code, and that is rc 0 with 449 B of headroom
- [x] `impl-verify/SKILL.md` untouched in `0864f06..ec4b89d`
- [x] `python3 -m unittest tests.test_report_content_contract` green — 37 tests, `OK`, including all four of this class

**Tests:** Unit ✅ the constructed both-directions predicate test and the in-module mutation probe. Integration ✅ the prospective sweep and the pre-rule regression proof over the tracked corpus, both green.

**Edge cases:**
- ✅ The filename-prefix proxy and its escape route are still documented in the module comment
- ✅ The post-rule set is no longer empty, so the prospective assertion has real subjects, and `PROBE-V4` shows the pre-rule proof still reddens when the predicate is neutered

**Architecture:** ✅ the sibling round's additions mirror this class rather than inventing a second idiom, and cite it by name.

**Notes:** re-measuring this card is the whole reason the skill's scope rule says "or when any file in
its declared scope changed" — nothing in the attempted set would have looked at it, and a silent
regression here would have shipped.

---

### Cards not checked this pass

`IMPL-01`, `IMPL-02`, `IMPL-03`, `IMPL-04`, `IMPL-05`, `IMPL-07`, `IMPL-09`, `IMPL-10` and `IMPL-11`
are `verified` in the committed chain head and no file in any of their declared scopes changed in
`0864f06..ec4b89d`. The complete file list for that range is: the four Markdown lifecycle artifacts
of this round and the sibling round, `start-impl/SKILL.md`, and `tests/test_report_content_contract.py`
— the last two being `IMPL-08`'s scope and the reason it was re-measured. Each of these nine rows is
an abstention; none is a downgrade, and the global sweep below found no regression that would turn
one into a downgrade.

---

## Holistic audit

### Consistency across cards — ✅

The round under test changed no production file, so it introduced no cross-card conflict by
construction. The one production change inside the verified range belongs to the sibling `IV-01`
guide and lands in `IMPL-08`'s two files; it deliberately mirrors `ChainHeadInImplementationReportsTests`
rather than inventing a second idiom, cites it in its module comment, and leaves that class's
constants, boundary and placement intact. No duplication was introduced, and shared readers
(`tracked_markdown_records`, `paths_added_before`, `_bare_path`, `_first_field_value`) are reused
rather than re-implemented.

### Regressions — ✅

Both documented blocks were run whole by this verifier with `/usr/local/opt/node@22/bin` first on
`PATH` for **both**, and run twice: once at `ec4b89d` before this report existed, and again with it
staged (`## Staged re-run`). Every figure below is from the pre-staging run. The staged runs
reproduced all of it: `Ran 985 tests` `OK` with zero skips, the four floors rc 0 at the same
93/86/84/85, guard `ok (597 findings, 345 cards, 217 open); compared 578 of 578`, `timeout 900 npm
run test` rc 0 with the identical `# tests 310 / # pass 306 / # fail 0 / # skipped 4`,
`test:coverage` rc 0 with a passing receipt over 310 tests (85,533 evidence bytes), and every other
command rc 0. Only wall-clock moved between runs — 1,582 s, 1,357 s and 955 s for the Python suite,
112 s, 126 s and 127 s for the Node suite — which is contention from the concurrent session in this
same working tree, not a changed set. No count, exit code or verdict recorded anywhere in this report
differs between them.

- `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 985 tests in 1582.320s`, `OK`, zero skips, rc 0. That is the 981 the previous head measured plus the sibling round's four new tests, matching the implementation report's stated arithmetic and confirming its "the Python rise is the sibling workstream's guard, not this card"
- the four coverage floors → `references/finding_guard.py` 93 % (floor 91), `tools/*` 86 % (floor 83), `references/scratch_workspace.py` 84 % (floor 83), `references/review-cycle-phase-contract.py` 85 % (floor 85) — all rc 0
- `python3 references/finding_guard.py check --root . --base HEAD` → `finding guard: ok (595 findings, 345 cards, 216 open); compared 576 of 576 artifacts against the base`, rc 0. The implementation report recorded `574 of 574` at its own measurement moment; the two additional artifacts are the two reports commit `ec4b89d` added after it
- `python3 tools/skill_payload_budget.py` rc 0; `ruff format --check .` `129 files already formatted`; `ruff check .` `All checks passed!`; `mypy` `Success: no issues found in 6 source files`; `shellcheck --severity=error` rc 0
- from `design-prototype/tools`: `npm ci` rc 0 (`found 0 vulnerabilities`); the npm-audit evidence pipeline → `npm audit policy accepted 0 advisory paths with 0 approved exceptions`, rc 0; `timeout 900 npm run test` → rc 0 in **112 s**, `# tests 310 / # pass 306 / # fail 0 / # skipped 4`; `npm run test:coverage` rc 0 in 43 s with a `status: passed` receipt over 310 tests and 85,520 evidence bytes; `npm run format:check` rc 0; `npm run lint` rc 0

No card an earlier committed report marked `verified` was downgraded, so no `IV-nn` downgrade row is
owed. The four Node skips are the pre-existing Firestore/emulator cases, unchanged.

### Missed aspects — ✅

`docs/audits/code-review-report-v14.md#CR-06` is still the one filter-clearing finding deliberately
left uncarded by operator decision, and `finding_guard.py open` still reports it as `unplanned … no
guide`. Nothing was silently absorbed. `…-0341.md#IV-01` is `not verified` and implemented by the
sibling round; this verification does not close it and does not claim it.
`docs/audits/operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md#OP-01`/`#OP-02` remain
open, unclaimed by this round. `OP-02` of the Node-gate report — this card's own source — was
`verification open` at `partial` in the graph before this report; measured after staging it,
`finding_guard.py open` no longer lists `OP-02`, so this report's `verified` row is what closes it.

**One measured defect deliberately *not* carded here.** `finding_guard.py open` prints this report's
own two findings with `Emitted 2026-08-17`, while the report's minute stamp is `20260818-1036`: for a
chained filename the display reads the **first** `-YYYYMMDD-HHMM` group (the guide's) rather than the
report's own, which is the last. The previous head's `IV-01` shows the same 2026-08-17 against an
2026-08-18 report, so this predates the round under test and is unrelated to any card in this guide.
CLAUDE.md frames that column as the thing that would make an age-based auto-close visible, so the
mis-read matters — but a verification may not mint lineage for a pre-existing defect outside its
guide's scope. It belongs in a code review of `references/finding_guard.py`, recorded here with its
measurement so it is not lost.

### Implementation cleanliness — ✅

No debug output, no commented-out code, no context-free TODO and no WIP commit in `0864f06..ec4b89d`:
every commit carries a card ID or a stated documentation role. The round left **zero** Git residue —
`0` extra worktrees, `0` `impl-save/*` tags, `0` `worktree-wf_*` branches, each read with its own
command — which is the three counts `…-0341.md#IV-01` measured as `1`, `1`, `8` now at zero.
Documentation needed no update: this repair changed no behaviour.

### Quality metrics — ✅

Coverage ran as the documented block prescribes: one whole-suite coverage run, not a separate plain
run, with no substitution to state. All four Python floors met or exceeded, identical to the
previous head's figures. The Node coverage ratchet returned rc 0 with a passing receipt over 310
tests. No mutation harness is configured, so non-inertness rests on revert probes; three were
authored and executed independently here (`PROBE-V4` managed, `PROBE-V5`/`PROBE-V6` hand-measured),
all `match`.

### Security & performance of new code — ✅

This round introduced no production code, so there is no new input, endpoint, query or loop to
assess. The one production change in the verified range is a test-only guard plus a documentation
template edit; the guard reads tracked files through the existing bounded Git helpers and adds no
new subprocess, network call or unbounded iteration.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Record accuracy | ⚠️ med. | IMPL-06 | `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-impl-report-20260818-0938.md` — `### 1. Per-hop stdio table`, the `timeout` cells of hops 1 and 6 | The DoD-mandated per-hop table attributes the browser tests' bound to the wrong process, in the direction that overstates what is bounded. Hop 1 reads "this is the level at which the four browser tests' own `{ timeout }` genuinely fires" and hop 6 reads "enforced by hop 5's loop timer" — both place the timer in a **parent** runner. Measured: `node --test <file>` runs each test file in its own child process (observed live during this verification as pid 74526, PPID 74474, and reproduced with a probe whose child reported its own `ppid`), and the test-level timer lives in that child's own event loop. A test declaring `{ timeout: 300 }` whose body blocks its own loop for 2 s **passed** — the timer never fired — while an `await`-based sibling under the identical `{ timeout: 300 }` failed with `test timed out after 300ms`. So hop 5 cannot bound a wedged hop 6, and hop 5's own row already records that it carries no bound; the table therefore implies a bound where none exists. The same report's hop-2 note and `design-prototype/tools/README.md` both state the mechanism correctly ("`node:test`'s own timeout is enforced via a timer on that same event loop"), so the table contradicts its own document and the shipped artifact. Nothing detects it: `nested-gate-contract.test.js` pins the README, never the report. | The committed report is immutable — never edit it. Record the corrected attribution where it can live and be pinned: add to the README's `### Nested full-suite run` determination one sentence saying that a `node:test` test-level timeout is enforced by the timer in the process that runs the test **file**, so a hop with no bound of its own cannot rescue a child that blocks its own loop; then extend `design-prototype/tools/test/quality/nested-gate-contract.test.js` with an assertion over that claim, in the same `REQUIRED_DETERMINATION_FACTS` shape it already uses, and prove it non-inert with a revert probe. |
| IV-02 | Lineage integrity | ⚠️ med. | holistic | `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-impl-report-20260818-0938.md` — the `Result commit` bullet and the `## Card results` Evidence cell | Both cells name `0cd81afcc60de389dd9450cd17248f7b4ca9f550` as this card's result. Measured: `git show --stat 0cd81af` is `feat: make the implementation report's Git-residue claim measured, not narrated [IMPL-01]`, touching `start-impl/SKILL.md` and `tests/test_report_content_contract.py` — the sibling `…-0846` guide's card, containing nothing of `IMPL-06` and touching no file in `IMPL-06`'s declared scope. The cell's own qualifier, "no production file changed", is contradicted by the commit it names, which changed two; and the report's `## Deviations from plan` states outright that "no file changed and **no commit was made for this card**". `IMPL-06`'s shipped work lives at `28b08e8`. The `## Card results` Evidence cell is the canonical card→code trace, and here it resolves to another guide's diff. This is the third consecutive round in which a mandated lineage cell of an implementation report was found untrue by a fresh verifier, each time one cell over: `…-1751.md#IV-01` (chain head), `…-0341.md#IV-01` (source integrity), and now `Result commit`. Nothing reads it: `finding_guard.py` does not resolve report SHAs, and the two guards built for the previous two cells narrow their subject to their own bullet. | Make the cell derivable rather than authored. In `start-impl/SKILL.md`, state that `Result commit` names a commit that actually carries this attempt's changes, or `uncommitted` with the reason — a repair that changed nothing takes the second form and may cite the earlier commit that carries the card's work in Evidence. Then add a guard to `tests/test_report_content_contract.py` in the `ChainHeadInImplementationReportsTests` / `SourceIntegrityGitResidueInImplementationReportsTests` shape already established: subject set from `tracked_markdown_records()` narrowed by the `-impl-report-` role name and the `docs/impl-guides/` prefix, ancestry-derived pre-rule exclusion against a boundary commit, floors rather than equalities over the growable half, a constructed both-directions predicate test, and a mutation probe — resolving each named SHA and failing when it touches no file the report's own attempted cards declare. Never edit the committed report. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-1036.md#IV-01` | a `design-prototype/tools/test/quality/nested-gate-contract.test.js` assertion that the toolkit's nested-run determination records which process enforces a `node:test` test-level timeout | From `design-prototype/tools` with `/usr/local/opt/node@22/bin` first on `PATH`, run `node --test test/quality/nested-gate-contract.test.js` and record every `ok`/`not ok` test name plus the `# tests`/`# pass`/`# fail` counts. The effect has landed when a named test in that output asserts the enforcing-process claim and the suite is green. | `# tests 4 / # pass 4 / # fail 0`, and none of the four names the enforcing process: `README nested-run diagnosis names every required element of the determination`, `README states the determination is not the proven cause of the 57-minute instance`, `every browser-backed panel-controls test declares a test-level timeout, and no other test does`, `the shared browser-test timeout is a named constant no tighter than the 300000 ms diagnostic floor` — measured 2026-08-18 at `ec4b89d` |
| `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-1036.md#IV-02` | a `tests/test_report_content_contract.py` guard that resolves a tracked implementation report's `Result commit` SHA against the files its own attempted cards declare | From the repository root run `python3 -m unittest tests.test_report_content_contract -v 2>&1 \| tail -n 60` and record the total test count and the class names present. The effect has landed when a class asserting the `Result commit` relation appears in that output and the module is green. | `Ran 37 tests`, `OK`, classes `VendorModelMatcherTests`, `NamedModelInReportsTests`, `ConfirmationEvidenceInReportsTests`, `AbsoluteLineRangeInExpectedEffectsTests`, `ChainHeadInImplementationReportsTests`, `SourceIntegrityGitResidueInImplementationReportsTests`, `ReviewCycleTerminationContractTests`, `IterationLedgerContractTests`, `SubjectRecurrenceContractTests` — no class reads a `Result commit` cell; measured 2026-08-18 at `ec4b89d` |

Both observables are existence claims, so both take the revert-probe form the lifecycle prescribes:
the named test does not exist yet, `Read how` is an exact command whose output names the tests that
do, and `Value at emission` is that output. Neither pins an absolute line range, and neither reads a
committed lifecycle artifact as its sole observable — the locus of each is a mutable test module.

## Recommendation

⚠️ **New target IV planning required** — this report emitted `IV-01` and `IV-02`. A Goal package is
in force (`docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-goal.md`, floor `medium`,
Start profile `default`, so no `--runtime-profile` suffix), so run:

```text
/impl-guide docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-1036.md medium
```

No selective repair is owed on this guide: its cumulative verified set is now all eleven cards, and
neither finding is a card DoD gap. `IMPL-06`'s two open DoD bullets are closed; `IV-01` is a defect
*inside* the record that closed them, and an immutable committed report cannot be repaired by another
implementation attempt against the same card — only by a new artifact, which is what the IV route
produces.

## Suggested CLAUDE.md Updates

**Handed off, not applied**, for the reason the `…-0341` head recorded and this round did not
invalidate: both entries below are rules whose guard does not exist yet, and writing a rule into the
binding instruction file ahead of the code that derives it is the exact class `IMPL-07` closed. The
rule and its guard belong in the `IV-02` plan, together.

### Known Issues Updates

- **RESOLVED, remove nothing yet:** `…-0341.md#IV-01`'s Git-residue condition is measured clean here (`0`/`0`/`0`), but that finding is owned by the sibling guide's own verification, not by this one.
- **ADD:** a `node:test` test-level `{ timeout }` is enforced by a timer in the process that runs the **test file**, which `node --test` spawns per file — not by the parent runner. A hop with no bound of its own therefore cannot rescue a child that blocks its own loop. Measured this round as `IV-01`, with a ten-line probe that reproduces it.

### Pattern Clarifications

- `## Lifecycle` / implementation-report contract: `Result commit` is the third mandated lineage cell in three consecutive rounds to be found untrue by a fresh verifier. State that it names a commit carrying this attempt's own changes, or `uncommitted` with the reason — and that a repair producing no commit takes the second form rather than naming whatever HEAD happened to be.

### New Patterns to Document

- **Re-measure a `verified` card whose declared scope was moved by a *different* guide's round.** `IMPL-08` was untouched by the attempt under test and would have been abstained on by attempted-set reasoning alone; both of its scoped files had been rewritten by a concurrent workstream. The scope rule caught it and a managed probe proved the guard still bites.
- **Two sessions in one working tree.** A managed probe is safe under that concurrency because it mutates a detached worktree; a hand-measured Node probe is not, and the implementation report's own discarded run 2 is the measured cost. Sequence hand-measured mutations against every live suite, not just your own.

## Suggested Memory Updates

- *Verification preference (feedback)* — when a card's DoD requires a **record**, re-derive the record's factual claims rather than checking that the sections exist. Every section `IMPL-06` owed was present; the defect was one clause inside one of them, and only re-measuring the mechanism surfaced it.
- *Anti-pattern observed* — "Result commit: `<whatever HEAD was>`" for an attempt that committed nothing. The honest value is `uncommitted` with the reason; naming HEAD makes the canonical card→code trace resolve to someone else's work.

## Staged re-run

This report is staged (`git add`) and both language gate blocks re-run with it staged, because
`tracked_markdown_records()` reads `git ls-files` and a content-level gate cannot see an unstaged
report. `REPORT_ROLE_NAME` matches `-verify-report-` as well as `-impl-report-`, so this report is
itself a subject of `tests/test_report_content_contract.py` — of `NamedModelInReportsTests` (its
`Reasoning tier applied` field names a model, resolving the model half while declaring the effort
half unresolved rather than folding one into the other) and of
`AbsoluteLineRangeInExpectedEffectsTests` (no `Read how` cell pins an absolute line range; both are
exact commands). `ChainHeadInImplementationReportsTests` and
`SourceIntegrityGitResidueInImplementationReportsTests` both narrow their subject to `-impl-report-`
and do not claim this file.

Both blocks were re-run whole with this report staged each time its bytes changed, and the **last**
staged run measured the exact bytes handed back — `Ran 985 tests` `OK`, four floors rc 0, guard rc 0,
`skill_payload_budget.py`/`ruff format --check`/`ruff check`/`mypy`/`shellcheck` rc 0, and from
`design-prototype/tools` `timeout 900 npm run test` rc 0 with `# tests 310 / # pass 306 / # fail 0 /
# skipped 4`, `format:check` and `lint` rc 0. No wall-clock figure is recorded as a claim about this
report's own text, because a run measuring itself cannot pin its own duration without a further edit;
counts, exit codes and verdicts are what is pinned, and those were identical across all three staged
runs.

The staged figures are recorded in `### Regressions` above. The
guard's own reading is stable across staging: `595 findings, 344 cards, 216 open; compared 576 of
576` before this report existed, and `597 findings, 345 cards, 217 open; compared 578 of 578` with it
and the concurrent session's report staged — the two new findings are `IV-01` and `IV-02`, and the
net open move is `+2 − 1` because this report's `verified` row closes
`docs/audits/operator-findings-20260817-1717-node-gate-unbounded-wait.md#OP-02`.

## Next step

`/impl-guide docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-1036.md medium`

## Handoff
- Source: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`, `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-impl-report-20260818-0938.md`, `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md`
- Scope: `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07,IMPL-08,IMPL-09,IMPL-10,IMPL-11}`, IV-01, IV-02
- State: `verified`
- Evidence: `ec4b89d0f063dd251f44b414f70cd72279ac308a`; Python `Ran 985 tests` `OK` with zero skips under Node 22, four coverage floors rc 0 (93/86/84/85), `finding_guard.py check` ok (595 findings, 345 cards, 216 open; 576 of 576 artifacts), `skill_payload_budget.py`/`ruff format --check`/`ruff check`/`mypy`/`shellcheck` rc 0; Node block green under `timeout 900` — `npm run test` rc 0 in 112 s with 310 tests / 306 pass / 0 fail / 4 skipped, npm-audit policy 0 advisory paths, `test:coverage` rc 0 with a passing receipt over 310 tests, `format:check`/`lint` rc 0; three independently authored revert probes (`PROBE-V4` managed, `PROBE-V5`/`PROBE-V6` hand-measured), all `match`
- Next: `/impl-guide docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-1036.md medium`
