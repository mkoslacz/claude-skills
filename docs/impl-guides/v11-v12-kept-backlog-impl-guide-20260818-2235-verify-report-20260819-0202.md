# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-19 02:02:00
- **Branch:** main
- **Commit:** `25eeead1a91909f48a42a3dccc2da37f2a229aef` — docs: record the wave-1 implementation of the kept v11/v12 backlog
- **Impl guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
- **Implementation report:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-impl-report-20260819-0109.md`
- **Goal doc:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md`
- **First guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-2235.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07,IMPL-08,IMPL-09,IMPL-10,IMPL-11,IMPL-12,IMPL-13,IMPL-14,IMPL-15,IMPL-16,IMPL-17,IMPL-18,IMPL-19,IMPL-20,IMPL-21,IMPL-22,IMPL-23,IMPL-24,IMPL-25,IMPL-26,IMPL-27,IMPL-28,IMPL-29,IMPL-30,IMPL-31,IMPL-32,IMPL-33,IMPL-34,IMPL-35,IMPL-36,IMPL-37}`
- **Source reports:** `docs/audits/code-review-report-v11.md`, `docs/audits/code-review-report-v12.md`, `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2226.md`, `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2233.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 9.0.0
- **Reasoning tier applied:** Claude runtime. **Model half, resolved:** Opus 5 (`claude-opus-5`), which is the promoted rung of the `standard` pair in `references/runtime-execution.md`. **Effort half, not resolved:** this session was launched by a workflow orchestration script and the launch call's `effort` value is not observable from inside it, so no point on the scale can be named; it is recorded as unresolved rather than guessed, and the two halves are resolved independently per `CLAUDE.md`. The rung is therefore at least Opus 5 / `standard`-promoted, never `economy`. The strongest final implementing rung the implementation report records is `high` (workstreams A, G, H, J), so the resolved half of this verifier's rung is at least as strong as the `standard` cards it re-measured; for the four `high` workstreams the comparison cannot be completed on the effort coordinate, and that gap is stated rather than papered over.
- **Managed-probe capacity evidence:** limits `--max-live-owners 2`, `--max-managed-bytes 3221225472`, `--min-free-bytes 2147483648`. Conservative estimate 18,014,208 allocated / 15,701,467 logical bytes; method: "git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead; repository line-ending config expands=False; CRLF worst case applied to 0 paths; $Id$ keyword worst case applied to 0 paths; working-tree-encoding worst case applied to 0 paths; 0 declared checkout filters neutralized; sparse checkout enabled=False; 0 submodule entries". Observed free bytes 11,345,072,128 → 11,326,836,736; managed allocated 0 → 17,608,704; managed logical 0 → 15,737,376. Live owners before `[]`, after `["verifier:iv-v11v12-0130"]` — concurrency 1 against a limit of 2. Admitted, no refusal. One earlier invocation was refused `validation-error:ScratchWorkspaceSafetyError:spec and overlay paths must be declared exactly once` (the spec was also passed as an overlay) and allocated nothing.
- **Managed-probe owner closeout:** `verifier:iv-v11v12-0130` — `{"clean": true, "lease_absent": true, "owner": "verifier:iv-v11v12-0130", "path": "/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-3aedc475f39b9f4871ed459a988f7771", "path_absent": true, "proof_error": null, "registration_absent": true}`
- **Source-integrity evidence:** before and after the probe batch `git status --porcelain` reported only this verifier's own untracked spec `.iv-probes.json` (removed before the report was staged); `git rev-parse HEAD` `25eeead…` unchanged; `git worktree list` one entry (the primary checkout) both times; no `impl-save/*` tag and no `worktree-wf_*` branch exists; `git config --local --list` unchanged (`core.repositoryformatversion=0`, `core.filemode=true`, `core.bare=false`, `core.logallrefupdates=true`, `core.ignorecase=true`); `git count-objects -v` `count: 1977 / size: 17916 / in-pack: 9657`; `.git` common dir unchanged. The three hand-measured Node probes each restored byte-identically (`cmp` clean) with `git status --porcelain -- <file>` empty afterwards.
- **Final post-join global audit:** `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` → rc 0, `"managed_path_count": 0`, `"managed_registered_count": 0`, `"allocated_bytes": 0`, `"logical_bytes": 0`, `"violations": []`, `"duplicate_owners": []`, `"private_object_stores": []`, `"registry_path_divergence": []`.

## How this verification allocated its effort

37 cards over 39 refs cannot be walked equally. The allocation, stated so it can be argued with:

1. **The eight readings the report calls defective got the most.** Each sound re-measurement was
   re-derived from the code rather than re-run from the report's own words. All eight hold.
2. **The G×J integration repair was driven end to end by this verifier's own CLI harness**, not by
   the repository's test helpers, and the defect was re-created from scratch to prove the repair is
   load-bearing.
3. **The IMPL-36 corpus sweep was re-run from first principles** — an escape-aware `_cells` against
   the whole 602-artifact corpus, under four separate row-counting readings. The decisive number
   reproduces exactly; four ancillary numbers do not, and the figure the report calls irreproducible
   is the one that reproduces.
4. **Six revert probes** were built by this verifier (the report supplies none) — three Python
   through the managed CLI, three Node hand-measured with `cmp`-verified restores.
5. **All 39 guide readings were re-executed** on the current tree and compared cell by cell against
   the report's `## Reading deltas` table.
6. Remaining cards were checked structurally against their DoD, plus the whole-tree regression sweep,
   which is never scoped.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 37 |
| ✅ Implemented | 35 (95%) |
| ⚠️ Partial | 2 (5%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 248 |
| DoD points met | 246 (99.2%) |
| Tests required | 37 cards, each naming test scenarios |
| Tests existing | 37 (100%) — every card's named test surface exists and is reached |
| Tests passing | Python `Ran 1102 tests` / `OK`, 0 skipped, in 574 s; Node 356 tests / 352 pass / 0 fail / 4 skipped |
| Branch coverage (changed files) | `references/finding_guard.py` 94% (floor 91), `tools/*` 88% (floor 83), `references/scratch_workspace.py` 84% (floor 83), `references/review-cycle-phase-contract.py` 85% (floor 85) — all measured by this verifier on the staged tree, all rc 0; Node native coverage receipt `status: passed`, 356 tests |
| Mutation score (changed files) | N/A — no mutation tooling configured; six revert probes run instead |
| New findings | 4 (3 holistic, 1 target) |

## Completion score: 97.3%

(35 × 1.0 + 2 × 0.5) / (37 − 0) × 100 = 97.3%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-01` | verified | `25eeead`; re-derived independently: `open` on a self-verifying guide → rc 1, stdout empty, stderr `ERROR: docs/impl-guides/guide.md: ## Card verification: docs/impl-guides/guide.md mints IMPL-01 and records its own outcome for it …`; the `## Card results` variant produces the same refusal; `GUARD.analyze` leaves `verifications == {}` and `open_findings` still returns `('not attempted', …#CR-01, …#IMPL-01)`. `IV-PROBE-01` reddens 3 tests |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-02` | verified | `25eeead`; guide reading re-run → `[]` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-03` | verified | `25eeead`; re-derived: rc 1, stderr `ERROR: docs/audits/review.md: finding IDs are case-sensitive, so these first cells create no identity and nothing else warns: cr-07; write CR-07`; a second artifact with two offenders names both, sorted, derived from the set. `IV-PROBE-02` match |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-04` | verified | `25eeead`; guide reading re-run → `{'analyze_docstring': True, 'inline_decision_mutations': 0}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-05` | partial | `25eeead`; the detector half is fully met and independently measured (see per-card section). The DoD's final `Closure only:` criterion is unattempted: no verification report newer than `…-20260805-1024.md` exists for `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md`, so `IMPL-10` there is still `partial` and `v11#CR-28` is still open |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-06` | verified | `25eeead`; reading re-run → `coverage settings: [… ] baseline-allowlist: ['Bash(python3 -m coverage*)'] / shellcheck settings: ['Bash(shellcheck*)'] baseline-allowlist: ['Bash(shellcheck*)'] / probe_runner settings: [] baseline-allowlist: []` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-07` | verified | `25eeead`; reading re-run → `{'misspelled_wdroz_present': False, 'correct_wdroz_present': True}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-08` | verified | `25eeead`; `RUNTIME_TIER_DELEGATED` records review-cycle's why-not, `RUNTIME_TIER_LAUNCHER_FLOOR` is a `frozenset` floor, `test_dropping_the_citation_or_recorded_reason_reddens_one_skill_at_a_time` is a per-skill subTest; `tools/skill_payload_budget.py` rc 0 with `vault-review` re-recorded at 30,264 B |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-09` | verified | `25eeead`; reading re-run → `review_cycle_cites_severity_mapping=2 / lcr_skill_emoji_crit_rows=0 / mapping_rows_claiming_lcr_emoji=1`; no family ceiling moved — `delivery` 95,258 → 95,966 B against an unchanged 96,000 B, achieved by the trim `on_failure` ranks first |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-10` | verified | `25eeead`; `review_area_families()` derives `['conversion', 'legal', 'ux']` from disk; `ReviewAreaFamilyFileTests` 6/6 green including its own in-process narrowing probe |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-11` | verified | `25eeead`; reading re-run → `declared but never the expected winner: []` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-12` | verified | `25eeead`; reading re-run → `precondition symbols: ['tools/launch_preconditions.py::parse_ownership'] &#124; tools cited in the adapter: ['tools/launch_preconditions.py']`. `IV-PROBE-03` reddens 6 tests |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-13` | verified | `25eeead`; reading re-run → `'v3' [claude/codex session-start templates] / 'v[0-9]+' ['brain-memory/setup/lib.sh'] / uninstall.sh pinned to v[12]: False / setup-contract test reads uninstall.sh: True` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-14` | verified | `25eeead`; reading re-run → `BACKUPS writes: 1 &#124; BACKUPS reads: 1 / die() names a backup: True &#124; ERR trap: False` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-15` | verified | `25eeead`; re-derived independently on a fresh fixture home: doctor emits `WARN sesje: pominięto 3 plik(ów) *.md niepasujących do wzorca nazwy sesji (bez __manifest.md)` beside the unchanged `OK   sesje: sprawdzono 0 wpisów; kontrakt 3: 0`, rc 0 |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-16` | verified | `25eeead`; reading re-run → `notes=5 awk_invocations=17` (was 117) |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-17` | verified | `25eeead`; `.github/dependabot.yml` covers npm `/design-prototype/tools`, pip `/` (a real tracked `pyproject.toml`), github-actions `/`; reading → `uncovered ecosystems: []` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-18` | verified | `25eeead`; both CI jobs carry `timeout-minutes: 15`; reading → `without_timeout: []` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-19` | verified | `25eeead`; reading re-run → `discovered skills: 20 missing from README ## Skills: [] / README still claims it updates only links it owns: False` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-20` | verified | `25eeead`; reading re-run → `{"boundedRead":true,"boundedInflate":true,"barePakoInflateRaw":0,"bareJsonParseOfReadFile":0}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-21` | verified | `25eeead`; reading re-run → `{"runOptionKeys":["killSignal","stdio","timeout"],"timeoutMentions":2,"importsResourceBudget":true}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-22` | verified | `25eeead`; reading re-run → `{"stagingPrefixes":["figschema-","figout-"],"finallyBlocks":3,"rmSyncCalls":4}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-23` | verified | `25eeead`; reading re-run → `{"counterfeitHeadings":1,"rawHtmlAuthor":0}`; `test/comments/config-contract.test.js` 8/8 and the dump-boundary suite green |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-24` | verified | `25eeead`; driven end to end by this verifier's own harness: `--out` inside the root (`private/reviewers.md`, `a/b/c/out.md`, the spelled-out default) is accepted, written, and gains its exact `.gitignore` entry; sibling, `../` and absolute-`/tmp` destinations are refused with no file and no ignore entry; `research/` keeps its own dedicated refusal |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-25` | verified | `25eeead`; reading re-run → all three shipped templates `prettier=../prettier.config.cjs eslint_rules=7` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-26` | verified | `25eeead`; reading re-run → all three `quality/*.js` at `eslint_rules=7` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-27` | verified | `25eeead`; reading re-run → both `privateOrphanUpdate` call sites now routed through `noteOrphanWriteFailure(…, false)` / `(…, true)` rather than a swallowing `.catch(() => {})` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-28` | verified | `25eeead`; re-derived from source: `positionPins()` reads `this.anchorTargets` and contains no `elementFor(` call; the map is cleared at the top of `renderThreads()` and again in `destroy()`; the orphan fallback still runs on the render path; the `resize`/`scroll` listener pair is unchanged |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-29` | verified | `25eeead`; reading re-run → `{"detachedSpawn":true,"killSignals":["SIGTERM","SIGKILL"],"groupKill":false,"frameTimeoutSymbol":true}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-30` | verified | `25eeead`; reading re-run → `{"optionKeys":["cwd","detached","maxBuffer","timeout"],"timeout":true,"maxBuffer":true,"etimedoutHandled":true}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-31` | verified | `25eeead`; reading re-run → `{"statSyncCalls":0,"lstatSyncCalls":2,"containmentCheck":false}`; `test/refresh/refresh-seam.test.js` green in the whole-suite run |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-32` | verified | `25eeead`; re-derived behaviourally: `waitFor(operation, label, timeoutMs, deps, dispose)`, `dispose(value)` called once on the already-settled resolve branch only, late rejection swallowed, disposers supplied at exactly the two `lateBrowser =>` / `latePage =>` call sites, `finally` still `closeQuietly(page)` then `closeQuietly(browser)`, cleanup bounded by `CONVERTER_RESOURCE_BUDGET.cleanupMs`. `IV-PROBE-N2` match |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-33` | verified | `25eeead`; reading re-run → `UNAPPROVED_ADVISORY: advisory 110001 in package fixture-package at node_modules/fixture-package (severity: high, range: unknown) — audit read from …` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-34` | verified | `25eeead`; reading re-run → `{"captureTimeoutOption":true,"awaitedPageEvaluate":0,"racedWithDeadline":true}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-35` | verified | `25eeead`; reading re-run → empty (no re-implementation left); `IV-PROBE-N1` reddens both the class-level sweep and the behavioural symlink-escape test |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-36` | verified | `25eeead`; the withdrawal direction is independently confirmed — this verifier re-ran the corpus sweep with an escape-aware `_cells` over all 602 artifacts and got **1 changed artifact**, the same `…verify-report-20260805-1301.md`, the same lost `downgrade_refs` entry. The 90 B replacement sentence is byte-identical in both skills. Its ancillary corpus figures do not reproduce — see `IV-01`, which does not disturb the decision |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-37` | partial | `25eeead`; the widening landed exactly as specified — reading re-run → `a cell naming only a refusal code is accepted: False`, and `tests.test_runtime_execution_contract` is 65/65 green. But as landed the rule cannot express a Node-side probe's reddened set, which this round performed three times: `python3 -m unittest tests.test_runtime_execution_contract` **failed** on `test_a_probe_table_written_since_head_carries_the_documented_columns` against this report while its three Node rows sat in `## Probe results`. See `IV-04` |

## Verification chain

- Report under test: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-impl-report-20260819-0109.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md`
- Attempted set: all 37 `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-nn` refs
- Re-measured set: the same 37 — this is a first pass, so no card abstains
- Cumulative verified set: 35 of 37; `IMPL-05` and `IMPL-37` remain open at `partial`

### Invocation-contract validation

| Check | Result |
|---|---|
| Implementation report committed | yes — `25eeead`, and its `**Guide:**` and `## Handoff` Source both name the exact guide |
| Every `## Card results` ref belongs to that guide | yes — 37 rows, all `…-20260818-2235.md#IMPL-nn`, no duplicate, none outside the guide |
| Attempted-card set explicit and equal to all initial targets | yes — Handoff Scope lists all 37 exact refs; prose `Cards attempted: all 37` agrees |
| Five-value Goal tuple agrees byte-for-byte | **partially** — `Goal doc` and `Parent cycle` agree exactly; `First guide`, `Severity floor` and `Start profile` are **absent** from the implementation report. Nothing contradicts, so this did not block; recorded as `IV-03` |
| `Previous verification-chain head: none` on a first pass | yes |
| Git ancestry: report commit newer than guide commit | yes — guide `377c5f3` (2026-08-18 23:33:47 +0200) is an ancestor of `25eeead` (2026-08-19 01:28:08 +0200), proven with `git merge-base --is-ancestor`, not by filename or mtime |

---

## Probe results

Every probe below was specified and executed by **this verifier**. The implementation report supplies
no probe specification at all (`IV-02`), so none of its claimed 43 probes could be re-run; these six
were derived from the cards' own invariants instead.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `IV-PROBE-01` | `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-01` | `references/finding_guard.py` — the self-judgement refusal | `        if refs[0] in minted:` → `        if False:` | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 25eeead1a91909f48a42a3dccc2da37f2a229aef --owner verifier:iv-v11v12-0130 --spec .iv-probes.json --max-live-owners 2 --max-managed-bytes 3221225472 --min-free-bytes 2147483648 --timeout 1800 --json` | mismatch | `` `test_a_guide_cannot_report_implementing_the_card_it_mints` ``, `` `test_a_guide_cannot_verify_the_card_it_mints` ``, `` `test_the_self_judgement_refusal_reaches_only_the_offending_row` `` — the guard is non-inert; the mismatch is this verifier's own under-specified prediction of two tests |
| `IV-PROBE-02` | `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-03` | `references/finding_guard.py` — the case-variant report | `    if case_variants:` → `    if False:` | same managed CLI invocation, `--spec .iv-probes.json` | match | `` `test_a_case_variant_finding_id_is_named_rather_than_dropped` `` |
| `IV-PROBE-03` | `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-12` | `tools/launch_preconditions.py::parse_ownership` | `    ownership: dict[str, list[str]] = defaultdict(list)` → `    ownership: dict[str, list[str]] = {}` | same managed CLI invocation, `--spec .iv-probes.json` | mismatch | `` `test_a_repeated_agent_accumulates_rather_than_overwrites` ``, `` `test_an_agent_with_no_paths_is_still_recorded` ``, `` `test_an_empty_group_within_the_list_is_skipped_not_erroring` ``, `` `test_exits_nonzero_and_names_the_offending_path_on_overlap` ``, `` `test_exits_zero_on_a_matching_head_and_disjoint_ownership` ``, `` `test_one_group_per_agent` `` — non-inert; the mismatch is again an incomplete prediction |

## Node-side probe measurements

These three probes are recorded **outside** the `## Probe results` table above, and that placement is
itself this report's `IV-04`. `IMPL-37` of this round narrowed a reddened cell's named member to a
backticked token matching `test_[A-Za-z0-9_]+`. A `node --test` title is a free-form sentence and can
never take that shape, and `EMPTY_SET_MARKERS` allows `—` only for a declared green control — so a
Node probe with a real, non-empty reddened set has **no legal spelling** in the mandated table.
Measured directly: with these three rows inside `## Probe results`,
`python3 -m unittest tests.test_runtime_execution_contract` failed on
`test_a_probe_table_written_since_head_carries_the_documented_columns` with
`reports a count where the template requires the set difference`. Recording them here keeps the
measurement honest rather than emptying three real reddened sets into `—`.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened set difference (Node test titles) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `IV-PROBE-N1` | `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-35` | `design-prototype/tools/build-usecases.js::safeScreenPath` | `    return resolveContainedPath(root, screen, label + ' screen', { fs, path });` → a home-grown `candidate.startsWith(resolvedRoot + path.sep)` comparison | hand-measured: `cp` snapshot → byte-exact patch → `PATH=/usr/local/opt/node@22/bin:$PATH node --test test/conversion/converter-policy.test.js` → restore → `cmp` clean → `git status --porcelain` empty | match | `the use-case matrix refuses a screen that escapes the prototype root through a symlink`, `no pipeline tool re-implements the containment check converter-policy.js owns`; control re-run after restore green |
| `IV-PROBE-N2` | `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-32` | `design-prototype/tools/dump-dom.js` — the launch-site disposer | `      lateBrowser => closeQuietly(lateBrowser, 'browser cleanup (late launch)', deps)` → `      undefined` | hand-measured, same method, `node --test test/conversion/dump-dom.test.js` | match | `a browser launch that resolves past the deadline is still closed` and nothing else — the late-`newPage` test stayed green, proving the two disposers are independently load-bearing |
| `IV-PROBE-N3` | integration repair for `#IMPL-24` × `#IMPL-35` | `design-prototype/tools/comments.js::containedDumpPath` | `resolveContainedPath(root, relative, 'dump: --out', { fs, path })` → the pre-repair home-grown `path.relative` comparison | hand-measured, same method, `node --test test/conversion/converter-policy.test.js` **and** `node --test test/comments/config-contract.test.js` | match | `no pipeline tool re-implements the containment check converter-policy.js owns`, whose failure text is verbatim `these tools must call resolveContainedPath instead: tools/comments.js`. G's own eight CLI tests stayed **green** under the mutation — which is exactly why neither owning agent could see the defect |

---

## Per-card verification

Cards whose whole DoD was confirmed by re-running the guide's own reading and the whole-tree suite
are covered by the compact table above. The sections below are the ones where the report made a
claim this verifier had to re-derive, or where the outcome is not `verified`.

### IMPL-01 — Refuse a card verified by the guide that mints it ✅

**Status:** Implemented; the guide's reading is genuinely defective and the report's sound
re-measurement is correct.

**DoD checklist:**
- [x] Self-referencing `## Card verification` row appends an error naming the artifact path — measured: `artifact.errors == ['## Card verification: docs/impl-guides/guide.md mints IMPL-01 and records its own outcome for it; only an independent artifact judges a card — move this row into a separate report that cites docs/impl-guides/guide.md']`
- [x] Same rule for `## Card results` — measured: the identical message with the `## Card results` heading
- [x] Refused row records no outcome — measured: `artifact.verifications == {}` and `open_findings` returns `[('not attempted', 'docs/audits/review.md#CR-01', 'docs/impl-guides/guide.md#IMPL-01')]`; `check` exits 1
- [x] `check --root . --base HEAD` still green on the live corpus — `ok (606 findings, 390 cards, 171 open); compared 602 of 602`
- [x] `DocumentedTemplateTests` still green (whole-suite run)
- [x] `finding_guard.py` coverage 94% ≥ 91; ruff/mypy clean

**Why the guide's reading fails:** it prints `r.stdout.splitlines()[0]`. The fix makes the guard fail
closed, so stdout is empty and the reading raises `IndexError` — a crash that *is* the evidence,
reported as a failure. Confirmed by re-running the reading verbatim.

### IMPL-03 — Name a case-variant finding ID instead of silently dropping it ✅

Same defective shape as IMPL-01 (`splitlines()[0]` on an empty stdout). Re-derived independently:
rc 1, `ERROR: docs/audits/review.md: finding IDs are case-sensitive, so these first cells create no
identity and nothing else warns: cr-07; write CR-07`. A second artifact carrying `cr-08` and `Cr-09`
names **both**, sorted, with the corrected spellings — the "derived from the collected set, no count,
no truncation" criterion, measured rather than read. `IV-PROBE-02` matched exactly.

### IMPL-05 — Derive the destructive-allowlist denylist instead of listing six spellings ⚠️

**Status:** The detector is complete and independently measured. One DoD criterion — the card's own
`Closure only:` bullet — is unattempted, and it is the criterion that actually closes `v11#CR-28`.

**DoD checklist (the detector half):**
- [x] `destructive_allowlist_entries(entries)` exists — `tests/test_lightweight_contract.py:732`
- [x] `DESTRUCTIVE_ALLOWLIST_ENTRIES` no longer exists as a literal — `hasattr(T, 'DESTRUCTIVE_ALLOWLIST_ENTRIES')` is `False`; the set is parsed from `references/baseline-allowlist.md`'s `## NOT included` section (16 bullets derived)
- [x] Hostile spellings rejected one at a time — measured `0 of 7 admitted`
- [x] Zero false positives on both live corpora — 67 entries in `.claude/settings.json` and 53 documented entries: **none** flagged
- [x] Prefix matching, not equality — `Bash(rm -rf *)`, `Bash(rm -rf*)`, `Bash(rm -rf /tmp*)` all rejected by the single `rm -rf*` bullet
- [x] Every near-miss `IV-01` recorded GREEN goes RED — `Bash(cp -r *)`, `Bash(find /*)`, `Bash(cd /*)`, `Bash(git stash drop  *)` all rejected
- [x] Two-way assertion pinning the parsed set against the artifact — `tests/test_lightweight_contract.py:1884-1895`
- [x] Observable prints `[]` — re-derived: `detector: destructive_allowlist_entries &#124; documented-destructive but unguarded: []`
- [ ] **`Closure only:` — MISSING.** `ls docs/impl-guides/ | grep operator-findings-20260805-0802-impl-guide-20260805-0805` returns exactly three files: the guide, its `-impl-report-20260805-0903.md`, and its `-verify-report-20260805-1024.md`. No newer verification report exists, so `IMPL-10` there is still `partial` and `v11#CR-28`, `v11#CR-17`, `#CR-29`, `#CR-65` all remain open.

**Note:** the implementation report states this honestly (Deviation 8), and the guide's execution plan
assigns the step to the orchestrator. The card still carries the criterion, so the row is `partial`
rather than `verified` — but the repair is **not** a `/start-impl` code change. See `## Recommendation`.

**Why the guide's `CR-28` reading fails:** it does `src.index("DESTRUCTIVE_ALLOWLIST_ENTRIES")` and
slices to the next `}`. The identifier now survives only in a comment (line 648) and a docstring
(line 1821), so the slice contains no `"Bash(...)"` literal at all and **every** documented entry
reads as unguarded — 16 now versus 7 at emission. The reading got *worse* while the code got better,
which is the textbook false negative. Re-run verbatim and confirmed.

### IMPL-10 — Give each review-area family a test that names it ✅

`review_area_families()` derives `{conversion: 5 files, legal: 6, ux: 4}` from `references/` filenames
with no literal list. `ReviewAreaFamilyFileTests` is 6/6 green, including `test_a_family_is_actually_derived`
(the vacuity guard) and `test_narrowing_one_declared_range_reddens_the_tiling_check` — the card's
required revert probe, run in-process.

**Why the guide's reading fails:** it looks for the literal `{family}-review-areas` in test source.
The guard derives families at runtime, so no family literal appears — except `ux`, which shows up only
inside an explanatory comment at `tests/test_skill_behaviour.py:1576`. That accident is why the reading
moved from `['conversion','legal','ux']` to `['conversion','legal']`: a comment, not a name.

### IMPL-15 — Refuse to report a clean session sweep that matched nothing ✅

Re-derived on a fresh fixture home built from `contract3-vault` with three notes renamed off the
session pattern. `doctor.sh --session-quality` emits, in order:
`OK   sesje: manifest deklaruje session_contract: 3` / `OK   sesje: okno walidacji kontraktu 3 od 2026-07-24-1720` /
`WARN sesje: pominięto 3 plik(ów) *.md niepasujących do wzorca nazwy sesji (bez __manifest.md)` /
`OK   sesje: sprawdzono 0 wpisów; kontrakt 3: 0`, rc 0.

**Why the guide's reading fails:** it greps `sesje: sprawdzono`, and the card adds the WARN line
*beside* that line rather than changing it. Worth noting separately: the reading's recorded value at
emission carried a parenthetical `(three contract-conforming notes are present)` that the command
never printed — an annotation baked into a value cell.

### IMPL-24 — Guard every dump path inside the prototype root, not just the default ✅

Driven end to end by this verifier's own Node harness against a temp prototype root, bypassing the
repository's test helpers:

| `--out` | Outcome | File written | `.gitignore` |
|---|---|---|---|
| `<root>/private/reviewers.md` | accepted | yes | `/private/reviewers.md` added |
| `<root>/comments/dump.md` (spelled-out default) | accepted | yes | `/comments/` added |
| bare `dump` | accepted | yes | `/comments/` added |
| `<root>/a/b/c/out.md` | accepted | yes | `/a/b/c/out.md` added |
| `<enclosing>/escaped.md` | refused | no | none |
| `<root>/../traversed.md` | refused | no | none |
| the root itself | refused | no | none |
| an absolute `/tmp` path | refused | no | none |
| `<root>/research/dump.md` | refused, with its own dedicated message | no | none |

The CLI contract IMPL-24 promised is intact after the integration repair.

### IMPL-28 — Stop re-sweeping the whole document for every unresolved anchor ✅

Re-derived from source rather than from the reading. `positionPins()` (`proto-comments.js:1311`) reads
`this.anchorTargets.get(thread.id)` and contains no `elementFor(` call; a miss leaves the pin where it
is instead of chasing it. The map is cleared at the top of `renderThreads()` and again inside
`destroy()`, so no entry outlives one render cycle or one layer generation. The orphan fallback still
runs on the render path (`elementFor` at `:1262`), so a broken selector whose text still matches is
still found and still has its flag cleared. `destroy()` still removes exactly the `resize`/`scroll`
listeners `start()` added; no listener was added.

**Why the guide's reading fails:** it measures `elementFor`'s own body, which the card deliberately
leaves alone — the defect was the *scroll path* reaching it. The reading returns a value byte-identical
to the one at emission, which is indistinguishable from "the fix never landed".

### IMPL-32 — Close the browser when the DOM dump's deadline fires ✅

`waitFor(operation, label, timeoutMs, deps, dispose)` decides `settled` synchronously in the same
callback that resolves or rejects; when the timer already won, a late resolution routes through
`dispose(value)` exactly once and a late rejection is swallowed. Disposers are supplied at exactly the
two call sites the DoD names (`lateBrowser =>` at the `runtime.launch` site, `latePage =>` at
`browser.newPage`) and nowhere else among the nine `waitFor` calls. The `finally` block still calls
`closeQuietly(page)` then `closeQuietly(browser)`, and cleanup is bounded by
`CONVERTER_RESOURCE_BUDGET.cleanupMs`. Both new cases exist in `test/conversion/dump-dom.test.js`.

**Why the guide's reading fails twice over:** `browserClosedOnDeadline` pins the spelling `close(`,
and the code calls `closeQuietly(`; `launchRaced` pins `Promise.race`, which the card deliberately
replaced with a settle-once promise whose reasoning is written into the file. Both are spellings, not
behaviours.

### IMPL-36 — Make the documented pipe escape real, or stop promising it ✅

**The corpus sweep was re-run from scratch.** An escape-aware `_cells` (split on unescaped pipes, then
unescape) was monkey-patched into a second load of the guard, and the full parsed graph — handoff,
findings, downgrade_refs, cards, projections, severities, decisions, discharges, landed, effects,
results, verifications, errors — was compared artifact by artifact across the whole corpus:

```text
total artifacts parsed: 602
artifacts whose parsed graph changes: 1
  CHANGED: docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md
     field downgrade_refs
       base: ['docs/impl-guides/guide-1.md#IMPL-1']
       esc : []
```

Same count, same artifact, same field, same direction as the report claims. Re-run at the two earlier
refs by extracting each tree with `git archive`, the numerator and the artifact are identical:
**1 of 600** at `377c5f3`, **1 of 595** at `3cdd818`, **1 of 602** at `25eeead`. (The report records
`1 of 602` as measured at `377c5f3`; 602 is the count at `25eeead`, and 600 is `377c5f3`'s — the
denominator is off by two, the numerator and the named artifact are exact, and the decision does not
depend on the denominator.) **The decision to withdraw the promise rather than teach the parser the
escape is correct**, and the immutability argument behind it holds: the corpus cannot be repaired, so an escape-aware parser would silently drop a card ref an
immutable artifact has carried since it was committed.

Both halves of the withdrawal are in place: the 90 B sentence
``Write a literal `|` inside Target or Payload as the entity `&#124;`; `\|` is not honoured.`` appears
byte-identically at `start-impl/SKILL.md:443` and `impl-verify/SKILL.md:356`; no "so it does not split
the row" promise survives in either; `test_a_backslash_does_not_escape_a_pipe_in_a_lifecycle_row`
pins the column count, `test_the_entity_spelling_keeps_a_four_column_effects_row_intact` pins the
end-to-end four-column effects row, and `test_both_delivery_skills_carry_the_same_literal_pipe_rule`
asserts the sentence as one string against both files.

**Where the report is wrong** — the ancillary counts, not the decision. See `IV-01`.

### IMPL-37 — Make a probe row name a test, not any backticked span ⚠️

**Status:** The widening landed exactly as the card specified. As landed, it makes a Node-side probe
row unwritable — measured on the first report to try, which is this one.

**DoD checklist:**
- [x] `NAMED_MEMBER` requires a backticked token shaped like a test identifier — `tests/test_runtime_execution_contract.py`, `_TEST_ID = r"(?:[A-Za-z_][A-Za-z0-9_]*\.)*test_[A-Za-z0-9_]+"`
- [x] The weaker direction is kept — `.search`, so one named member still passes a row
- [x] The measured `mutation-failed:` cell is a rejecting fixture and a correct row an accepting one — `test_a_cell_naming_only_a_refusal_code_is_rejected`, `test_a_correctly_formatted_row_is_still_accepted`
- [x] The bare-count control still flags — `test_the_bare_count_control_still_flags`
- [x] `python3 -m unittest tests.test_runtime_execution_contract` green — 65/65
- [ ] **The rule as landed is usable by the probes this repository actually runs — NOT MET.** Three of this verification's six probes are Node-side, hand-measured exactly as `CLAUDE.md` prescribes because `tools/probe_runner.py` resolves predicted names only under `tests/`. Their reddened members are `node --test` titles. No such title can match `test_[A-Za-z0-9_]+`, and `—` is reserved for a declared green control, so the only two ways to satisfy the rule are to claim an empty set that was not empty or to invent a Python-looking name — the exact class of dishonest cell the card exists to stop.

**Measurement:** with `IV-PROBE-N1..N3` inside `## Probe results`,
`python3 -m unittest tests.test_runtime_execution_contract` returned
`FAILED (failures=1)` on `test_a_probe_table_written_since_head_carries_the_documented_columns`:
`… reports a count where the template requires the set difference — name the tests that reddened, or
`—` for a declared green control`. Moving the three rows into their own section returns the suite to
65/65. That is a workaround, not a repair; `IV-04` carries the repair.

**Worth saying plainly:** this is the card working. It caught a real defect in the first artifact
written after it landed. The defect it caught happened to be its own scope.

---

## Holistic audit

### Consistency across cards — ⚠️

The G × J collision is real, was found only by the merged-tree run, and the repair is sound —
independently reproduced as `IV-PROBE-N3`, which reddens `no pipeline tool re-implements the
containment check converter-policy.js owns` with the identical offender line
`these tools must call resolveContainedPath instead: tools/comments.js` while G's own eight CLI tests
stay green. That green-under-mutation result is the substance of the report's claim that neither agent
could have seen it, and it holds.

The repair narrows behaviour slightly, and the narrowing was measured rather than assumed. Comparing
the pre-repair `pathWithinRoot` against the shipped `containedDumpPath` on five shapes:

| `--out` shape | old `pathWithinRoot` | now |
|---|---|---|
| `sub/out.md` | accepted | accepted |
| `sub//out.md` | accepted | accepted (normalised by `path.join`) |
| `sub/./out.md` | accepted | accepted |
| `sub/inner/../out.md` | accepted | accepted |
| `we\ird.md` (a literal backslash in the filename) | accepted | **refused** |

So of the four directions the commit message calls stricter, only a backslash-bearing POSIX filename
and the root itself actually change; `..`, empty segments and dot segments are normalised away before
the containment call. The refusal message is byte-identical. This is a defensible, well-scoped
narrowing on a pathological input, not a regression — recorded here because the commit message
overstates its own reach.

One other cross-card interaction is worth naming. `IMPL-08` and `IMPL-09` share the `delivery` family's
27 B of headroom, and the round bought room by trimming `review-cycle/SKILL.md`'s prose (−161 B) rather
than re-flooring — the order `context-budget.json`'s own `on_failure` ranks. That is the right call, and
no ceiling moved. But the trimming did lose one shade of meaning: the execution-mode Notes cell went
from *"only explicit non-implementation wording selects `plan-only`"* to *"explicit non-implementation
wording selects `plan-only`"*, dropping the exclusivity. The rule survives via the same row's Default
column (`actionable change or delivery artifact → run`), so this is an observation rather than a
finding — but the round's own recorded rationale admits a second trimmed cell turned out to be pinned
by `tests/test_review_cycle_change_brief_contract.py` and had to be restored. Byte-driven prose
trimming on a normative file is a recurring hazard, and it is now two near-misses deep.

### Regressions — ⚠️

Both documented gate blocks were run whole on the merged tree with the round's artifacts and this
report staged, with Node 22 first on `PATH` for both, and both are green. No card an earlier committed
verification marked `verified` was downgraded — this guide has no earlier verification — so no `IV-nn`
downgrade row is owed under the closure rule.

One regression against a documented, in-use capability did surface, and it surfaced only because this
verification actually ran Node-side probes: `IMPL-37`'s narrowed reddened-cell vocabulary makes a
Node probe's real reddened set unwritable in the mandated `## Probe results` table. It is carried as
`IV-04`, a target IV. The round's own implementation report could not have hit it, because it recorded
no probe table at all (`IV-02`) — the two findings are the same blind spot seen from opposite sides.

An environment note that cost this verifier a full suite run and is worth recording: on the ambient
Node 26 the Python suite reports `Ran 1097 tests` rather than 1102, because
`tests.test_design_prototype_product_contract.DesignPrototypeProductContractTests` skips at
**class level** with `NODE_RUNTIME_WRONG_MAJOR: resolved node major 26; the Python suite's Node
shell-outs require exactly 22`. A class-level skip increments `skipped` by one and `testsRun` by zero,
so four tests vanish from the count while the summary still reads `OK`. Discovery reports 1102 either
way. **`Ran 1102` versus `Ran 1097` is the only signal that the Python block measured the full set.**
The authoritative run above, with Node 22 selected, is `Ran 1102 tests` / `OK` with **zero** skips —
so on this host `skipped=2` is itself a symptom, not a baseline.

### Missed aspects — ✅

The guide's four operator gates are all discharged as written: gate 1 (IMPL-06's admissible half plus
the recorded refusal) is visible in `references/baseline-allowlist.md`'s `## NOT included` section,
which now names `python3 tools/probe_runner.py*`; gate 2 (IMPL-05's closure running through another
guide) is exactly the criterion still outstanding; gate 3 (admitting the two non-backlog IVs) is
recorded in the guide; gate 4 (trim versus re-floor) resolved to a trim with no ceiling change.

The eight v11/v12 refs the guide explicitly declines are still declined and still open, as planned —
five routed to `outcome-review`, three held by the `20260805-0805` guide's `partial` cards.

### Implementation cleanliness — ✅

70 files changed across `377c5f3..25eeead`. No `TODO`, `FIXME`, `XXX`, `HACK`, `WIP`, `debugger` or
`console.log` appears on any added line. The working tree carries nothing but this report, staged; no `impl-save/*` tag and no
`worktree-wf_*` branch survives, `git worktree list` holds only the primary checkout, and no artifact
staged by another session was found. New machinery is documented where it lives (the new
`tools/launch_preconditions.py` is cited from `references/runtime-execution.md`; the new
`vault-review` payload exemption states its measurement, its finding refs and its reason and is
self-invalidating). `CLAUDE.md` was not touched this round — suggested updates are below.

### Quality metrics — ✅

One whole-suite form per language in the measurement pass, no substitution: `python3 -m coverage run
--branch -m unittest discover -s tests -t .` supplied the Python `Tests passing` figure (coverage
replaces the otherwise identical plain form, per the execution ladder), and `timeout 900 npm run test`
supplied the Node one,
with `npm run test:coverage` run separately because it is the native-coverage measurement contract
rather than the same command. All four Python floors pass with margin, and the Node coverage receipt
reads
`{"schema":"design-prototype/node-coverage-receipt/v1","status":"passed","tests":356,"evidence_digest":"sha256:e1a00a0e5ecfe678dbf2eff05865e1f29fa4371328acbecf103850febb092f2c","evidence_bytes":97577}`.
`npm run format:check` and `npm run lint` are both rc 0. No mutation tooling is configured, so six
revert probes stand in its place.

### Security & performance of new code — ✅

The round's security-relevant changes are containment and resource bounds, and each was exercised
rather than read: dump destinations now resolve through one module (`IV-PROBE-N3`), the use-case and
implementation-spec entry points refuse a symlink escape (`IV-PROBE-N1`), the DOM dump closes a
browser that arrives after its deadline (`IV-PROBE-N2`), converter children carry timeouts and
`maxBuffer`, the frame converter kills a process group, `fingerprint` walks with `lstatSync`, and the
comment dump escapes Markdown-structural characters and refuses non-same-origin deep links. No new
unbounded loop, retry or read was introduced on any added line.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | False measurement | ⚠️ med. | holistic | `tests/test_finding_guard.py` (docstring of `test_a_backslash_does_not_escape_a_pipe_in_a_lifecycle_row`) and `…-impl-report-20260819-0109.md` `## The corpus sweep that decided IMPL-36` | The recorded escaped-pipe corpus figures do not reproduce. The report tabulates 216 rows / 70 files reader-visible, 217 / 71 raw and 513 occurrences, and its Deviation 1 declares the orchestrator's figure of "225 escaped-pipe rows across 71 tracked files" unreproducible "under any of three readings". This verifier measures **225 rows / 71 files / 532 occurrences** raw, **224 / 70 / 531** with quoted blocks masked, **223 / 69 / 529** counting only body rows of real tables, and **225 / 71 / 532** through the guard's own `_reader_visible` — identically at `377c5f3`, `3cdd818` and `25eeead`. The report's own fourth measurement, "rows whose cell split changes under an escape-aware `_cells`: 216 of 216", also comes out at **225 of 225 across 71 files** when derived by actually diffing `GUARD._cells` against an escape-aware split. The orchestrator's figure is exact under the plainest reading; none of the report's is reproducible under four, and the wrong "216 rows in 70" is now committed in a shipped test docstring. The decisive `1 of 602` reproduces exactly, so the withdrawal decision stands | Correct the docstring to the measured figure (225 raw / 224 reader-visible, 71 / 70 files) and state which reading it uses. The immutable implementation report cannot be edited; record the correction where a reader of the test will meet it |
| IV-02 | Missing evidence | ⚠️ med. | holistic | `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-impl-report-20260819-0109.md` (`## Revert probes`) | The report carries no `## Probe results` table. `start-impl/SKILL.md`'s report template mandates one row per probe with target, byte-exact payload, command, verdict and reddened set, and permits the section to be omitted only "when no card specified one". **Six cards specified one** — `IMPL-10`, `IMPL-11`, `IMPL-13`, `IMPL-26`, `IMPL-27` and `IMPL-35` each require a revert probe in their own Definition of done, and `IMPL-10` and `IMPL-35` additionally require its reddened set to be *recorded*. Instead the report asserts in prose "43 probes, 43 restores verified byte-identical, no `refused`" and points at "each workstream's own section of the wave transcript", which is not a committed artifact. No third party can re-run, audit or contradict any of the 43. The claim is unfalsifiable as shipped. Stated fairly: several cards did land their probe as a permanent in-process test instead — `IMPL-10`'s `test_narrowing_one_declared_range_reddens_the_tiling_check` and `IMPL-17`/`IMPL-18`'s `test_dropping_any_one_dependabot_entry_reddens_the_contract` and `test_removing_a_jobs_timeout_minutes_reddens_the_contract` are in the tree and green, which is *better* than a report row. That does not cover the other 40, and `IMPL-35`'s DoD asks specifically for a recorded reddened set difference, which exists nowhere | Emit the `## Probe results` table the template requires, in a new implementation report, with one row per probe. Until then, treat the 43 probes as unrecorded: this verification stands on six probes it built itself |
| IV-03 | Contract gap | ⚠️ med. | holistic | `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-impl-report-20260819-0109.md` (metadata block, lines 3-13) | The report omits three of the five mandated Goal-tuple fields — `First guide`, `Severity floor`, `Start profile` — carrying `Runtime profile: default` in place of the last. `impl-verify`'s invocation contract requires guide, goal doc and implementation report to agree byte-for-byte on that five-value tuple and to fail closed on missing evidence; only two of five could be compared. Several other mandated fields are also absent (`Source report`, `Invocation mode`, `Verification feedback`, `Newest prior implementation evidence`, `Attempted card subset` as exact refs, managed-probe capacity/closeout, source-integrity evidence, final post-join audit, branch coverage, mutation score, runtime and workspace mode). Nothing present contradicts the package, which is the only reason this verification was not blocked | Emit implementation reports from `start-impl/SKILL.md`'s template verbatim so the tuple is always comparable, and add a contract test that a tracked `-impl-report-` artifact carries all five tuple labels — the same derived-subject shape `NamedModelInReportsTests` already uses |
| IV-04 | Regression | ⚠️ med. | IMPL-37 | `tests/test_runtime_execution_contract.py` — the `_TEST_ID` / `NAMED_MEMBER` / `EMPTY_SET_MARKERS` symbols and `rows_recording_a_count` (named as symbols, not lines: the fix edits exactly these) | The widened member test requires a backticked token matching `test_[A-Za-z0-9_]+`, optionally dotted or parenthesised. A `node --test` title is a free-form sentence and can never match it, and `EMPTY_SET_MARKERS` permits `—` only for a declared green control — so a Node-side revert probe with a real, non-empty reddened set has **no legal spelling** in the mandated `## Probe results` table. `tools/probe_runner.py` is Python/unittest-only by design and `CLAUDE.md` explicitly documents hand-measured Node probes, so this is an in-use shape the rule now forbids. Measured on the first report written after the card landed: this one. With `IV-PROBE-N1..N3` inside `## Probe results`, `python3 -m unittest tests.test_runtime_execution_contract` failed `test_a_probe_table_written_since_head_carries_the_documented_columns`. The pressure the rule creates is toward the two dishonest escapes — write `—` for a set that was not empty, or fabricate a Python-looking name — which is the class of defect `IMPL-37` exists to prevent | Extend `NAMED_MEMBER` with a second admitted vocabulary for a `node --test` title (for example a backticked span on a row whose Command names `node --test`), derived from what the Node reporter actually prints rather than listed, and add both fixtures: a Node row naming its titles accepted, a Node row naming none still rejected. Keep the Python direction byte-identical, and keep the bare-count control flagging |

The `Source` cells were chosen deliberately, not by convenience. `IV-01`, `IV-02` and `IV-03` name
`holistic` because each is a defect in how the round **recorded** its work rather than in the work:
they do not block a same-guide repair. `IV-04` names `IMPL-37` because the defect is in what that
card's own change does to the rule it landed, is repaired inside that card's one file, and was
measured on the first artifact to exercise it — so it is a **target IV**, and it blocks a same-guide
repair of this guide.

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md#IV-01` | the escaped-pipe row/file figure recorded in `tests/test_finding_guard.py`'s `test_a_backslash_does_not_escape_a_pipe_in_a_lifecycle_row` docstring, beside the same figure measured from the tracked corpus | From the repository root run `python3 -c "import subprocess,pathlib,re; files=[f for f in subprocess.run(['git','ls-files','-z','--','*.md'],capture_output=True,text=True).stdout.split(chr(0)) if f]; rows=[(f,l) for f in files for l in pathlib.Path(f).read_text(encoding='utf-8',errors='replace').splitlines() if l.lstrip().startswith('|') and chr(92)+'|' in l]; print('measured rows', len(rows), 'files', len({f for f,_ in rows})); d=pathlib.Path('tests/test_finding_guard.py').read_text(encoding='utf-8'); i=d.index('test_a_backslash_does_not_escape_a_pipe_in_a_lifecycle_row'); print('docstring figures', re.findall(r'(\d+) rows in\s+(\d+) committed', d[i:i+2000]))"` and compare the two lines (the `\s+` matters — the docstring wraps between the two numbers). | `measured rows 225 files 71`; `docstring figures [('216', '70')]` — the recorded figure is 9 rows and 1 file short of the corpus it claims to describe |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md#IV-02` | whether any committed implementation report for this guide carries a `## Probe results` section, beside the count of cards whose Definition of done demands a probe | From the repository root run `python3 -c "import subprocess,pathlib,re; hits=subprocess.run(['git','ls-files','--','docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-impl-report-*.md'],capture_output=True,text=True).stdout.split(); print('impl reports', len(hits)); print('with a Probe results section', [p for p in hits if '## Probe results' in pathlib.Path(p).read_text(encoding='utf-8')]); g=pathlib.Path('docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md').read_text(encoding='utf-8'); cards=re.split(r'\n(?=### IMPL-\d+: )', g); dod=[re.match(r'### (IMPL-\d+):', c).group(1) for c in cards if re.match(r'### IMPL-\d+:', c) and re.search(r'revert probe', (re.search(r'#### Definition of done\n(.*?)(?=\n#### )', c, re.S) or re.match('','')).group(1) if re.search(r'#### Definition of done\n(.*?)(?=\n#### )', c, re.S) else '', re.I)]; print('cards whose DoD demands a probe', dod)"` | `impl reports 1`; `with a Probe results section []`; `cards whose DoD demands a probe ['IMPL-10', 'IMPL-11', 'IMPL-13', 'IMPL-26', 'IMPL-27', 'IMPL-35']` — six cards require one, 43 are claimed, none is recorded |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md#IV-04` | whether `rows_recording_a_count` rejects a probe row whose reddened cell names a real `node --test` title, while still accepting the Python-named control | From the repository root run `python3 -c "import sys; sys.path.insert(0,'.'); import tests.test_runtime_execution_contract as T; header=['Probe','Card','Target','Payload (old → new)','Command','Verdict','Reddened (set difference)']; node_row=['\`P1\`','\`g.md#IMPL-1\`','\`a.js\`','\`x\` → \`y\`','\`node --test test/conversion/converter-policy.test.js\`','match','\`no pipeline tool re-implements the containment check converter-policy.js owns\`']; py_row=['\`P2\`','\`g.md#IMPL-2\`','\`a.py\`','\`x\` → \`y\`','\`python3 -m unittest tests.t\`','match','\`test_a_thing\`']; print('node row rejected:', bool(T.rows_recording_a_count(header,[node_row]))); print('python row rejected:', bool(T.rows_recording_a_count(header,[py_row])))"` | `node row rejected: True`; `python row rejected: False` — an honestly named Node reddened set is refused while the Python control passes |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md#IV-03` | how many of the five Goal-tuple labels the committed implementation report actually carries | From the repository root run `python3 -c "import pathlib; t=pathlib.Path('docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-impl-report-20260819-0109.md').read_text(encoding='utf-8'); labels=['Goal doc:','First guide:','Parent cycle:','Severity floor:','Start profile:']; print({l: (l in t) for l in labels})"` | `{'Goal doc:': True, 'First guide:': False, 'Parent cycle:': True, 'Severity floor:': False, 'Start profile:': False}` — 2 of 5 |

## Recommendation

⚠️ **New target IV planning required** — this report emitted `IV-04`, whose `Source` names
`IMPL-37`. Run, in-package, preserving the package floor and profile:

```text
/impl-guide docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md medium
```

The package's Start profile is `default`, so no `--runtime-profile` suffix is added. `IV-04` is a
target IV and therefore blocks a same-guide repair of this guide; fold `IV-01`, `IV-02` and `IV-03`
into the same planning round, since all three are holistic and none needs its own lineage.

### The other open card, which that replan does not carry

`IMPL-05` is `partial` on a criterion that is not code and does not belong to this guide's lineage at
all. Read it honestly before running anything: `IMPL-05`'s outstanding criterion is not code.
Its detector half is complete and independently measured; what is missing is the card's own
`Closure only:` bullet, which is a **second `/impl-verify` on a different guide**. The action that
actually discharges it is

```text
/impl-verify docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-impl-report-20260805-0903.md
```

re-measuring `IMPL-4`, `IMPL-9` and `IMPL-10` of that guide against the current tree — the documented
`partial` → `verified` path. It writes a new minute-stamped report, never an edit of
`…-verify-report-20260805-1024.md`, and never a decision row. That single run is what closes
`v11#CR-28`, `v11#CR-17`, `#CR-29` and `#CR-65`.

A `/start-impl … IMPL-05 …` on this guide would have no code to write and would produce an empty
implementation report, so it is not the route. `IV-04` blocks a same-guide repair in any case; run the
re-measurement above, which is independent of this guide's lineage, and the `/impl-guide` replan.

Order that works: the `/impl-verify` re-measurement first (it is independent and closes four refs),
then `/impl-guide` on this report for `IV-01` … `IV-04`.

## Suggested CLAUDE.md Updates

### Known Issues Updates

- **ADD to Known Issues:** a class-level `unittest` skip hides four tests from `Ran N` while the
  summary still reads `OK`. On ambient Node 26 the Python suite reports `Ran 1097` instead of
  `Ran 1102`. Treat any Python figure below 1102 as an unselected Node 22, not a green run.

### Pattern Clarifications

- **Conventions / expected effects:** the gotcha about absolute line ranges should grow a second
  clause. This round's guide avoided line ranges correctly and still shipped eight defective readings
  in three other shapes: assuming stdout is non-empty (a fail-closed fix then crashes the reading),
  pinning a spelling rather than a behaviour (`close(` vs `closeQuietly(`, `Promise.race`), and
  measuring a proxy the fix deliberately does not move. A reading that *crashes* or returns its
  emission value is indistinguishable from "the fix never landed" — the same failure the line-range
  gotcha describes, reached by three other routes. Cite `IMPL-01`, `IMPL-03`, `IMPL-15`, `IMPL-28`,
  `IMPL-32` of this guide as the measured cases.
- **Conventions / implementation reports:** state that a probe claimed in prose without a
  `## Probe results` row is not evidence. `IV-02` of this report is the measured case: 43 probes
  claimed, zero recorded, none re-runnable.

### New Patterns to Document

- **A cross-language rule needs a fixture in every language it governs.** `IMPL-37` narrowed a probe
  row's named member to a Python/unittest test id and shipped green, because every fixture it added
  was Python and the round's own report carried no probe table to test it against. The repository
  documents hand-measured Node probes in the same table. When a guard's subject set spans both
  suites, add one accepting and one rejecting fixture per language, or the half with no fixture is
  the half that breaks. Cite `IV-04` of this report.
- **A byte-driven prose trim on a normative file is a rule-loss hazard.** `context-budget.json`'s
  `on_failure` correctly ranks trimming ahead of re-flooring, but this round's trim of
  `review-cycle/SKILL.md` cut one cell pinned by `tests/test_review_cycle_change_brief_contract.py`
  (caught, restored) and weakened another from "only X selects `plan-only`" to "X selects
  `plan-only`" (not caught, because nothing pins it). When trimming to buy bytes, diff the trimmed
  cells for dropped quantifiers — `only`, `never`, `exactly`, `always` — not just for test failures.

## Suggested Memory Updates

- **Verification preference observed:** when an implementation report supplies no probe
  specifications, build them from the cards' own invariants rather than skipping the check. The six
  probes in this report cost roughly twenty minutes and produced the single strongest piece of
  evidence in it — `IV-PROBE-N3`, which re-created the G × J integration defect verbatim and showed
  G's own tests staying green under the mutation.

## Next step

`/impl-guide docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md medium`
in-package — the target-IV route `IV-04` requires, carrying `IV-01`, `IV-02` and `IV-03` with it.

Run the independent `/impl-verify` re-measurement of
`docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805.md` named in
`## Recommendation` first: it closes `IMPL-05` and the four refs behind it, and nothing in this
guide's lineage gates it.

## Handoff
- Source: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-impl-report-20260819-0109.md`, `none`
- Scope: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-01`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-02`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-03`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-04`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-05`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-06`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-07`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-08`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-09`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-10`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-11`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-12`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-13`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-14`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-15`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-16`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-17`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-18`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-19`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-20`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-21`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-22`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-23`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-24`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-25`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-26`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-27`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-28`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-29`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-30`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-31`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-32`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-33`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-34`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-35`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-36`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-37`, IV-01, IV-02, IV-03, IV-04
- State: `partial`
- Evidence: `25eeead`; both documented gate blocks run whole with this report staged and Node 22 first on `PATH` — `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 1102 tests in 574.303s`, `OK`, 0 skipped, rc 0, with all four coverage floors rc 0 (94/88/84/85 against 91/83/83/85); `python3 references/finding_guard.py check --root . --base HEAD` → `ok (610 findings, 390 cards, 139 open); compared 603 of 603 artifacts against the base` with this report staged, folding the refs closed by its 35 `verified` rows and adding this report's own four IVs (`606 findings / 390 cards / 171 open / 602 artifacts` immediately before staging); `timeout 900 npm run test` → `# tests 356 / # pass 352 / # fail 0 / # skipped 4`; six independently specified revert probes, three through the managed CLI and three hand-measured with `cmp`-verified restores; all 39 guide readings re-executed and matched cell by cell against the report's delta table; the IMPL-36 corpus sweep re-derived at 1 of 602
- Next: `/impl-guide docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md medium`
