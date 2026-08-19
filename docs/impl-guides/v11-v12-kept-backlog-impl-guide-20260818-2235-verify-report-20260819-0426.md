# Implementation Verification Report — the kept v11/v12 backlog, re-measured

## Verification moment
- **Date:** 2026-08-19 04:26:20
- **Branch:** `main`
- **Commit:** `95741b885c8b85d3c7b374e636f7645b613dc939` — *docs: record delivery round 2 — the four IVs and the README floors*
- **Impl guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
- **Implementation report:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-impl-report-20260819-0109.md`
- **Goal doc:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md`
- **First guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-2235.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md`
- **Attempted cards:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07,IMPL-08,IMPL-09,IMPL-10,IMPL-11,IMPL-12,IMPL-13,IMPL-14,IMPL-15,IMPL-16,IMPL-17,IMPL-18,IMPL-19,IMPL-20,IMPL-21,IMPL-22,IMPL-23,IMPL-24,IMPL-25,IMPL-26,IMPL-27,IMPL-28,IMPL-29,IMPL-30,IMPL-31,IMPL-32,IMPL-33,IMPL-34,IMPL-35,IMPL-36,IMPL-37}` — the implementation report's `## Card results` names all 37, with no duplicate and no card outside the guide
- **Source reports:** `docs/audits/code-review-report-v11.md`, `docs/audits/code-review-report-v12.md`, `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2226.md`, `docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2233.md`
- **Reviewer:** Claude (impl-verify skill), fresh independent session with no implementation reasoning
- **Toolkit version:** 9.0.0
- **Reasoning tier applied:** Claude runtime. **Model half, resolved: Opus 5** (`claude-opus-5`), the promoted rung of the `standard` pair in `references/runtime-execution.md`. **Effort half, not resolved:** this session was launched by a workflow orchestration script and the launch call's `effort` argument is not observable from inside it, so no point on the scale can be named; it is recorded unresolved rather than guessed, and the two halves are resolved independently per `CLAUDE.md`. The rung is therefore at least Opus 5 / `standard`-promoted and never `economy`. The final implementing rung the implementation report records is `standard` for workstreams B and K — which own `IMPL-05` and `IMPL-37`, the two cards this pass exists to re-measure — so the resolved half of this verifier's rung is at or above theirs. Five further cards were pulled into the walk by a scope change (`IMPL-01`, `IMPL-02`, `IMPL-03`, `IMPL-04`, `IMPL-36`, workstream A, implemented at `high`); on the effort coordinate that comparison cannot be completed, and the gap is stated rather than papered over.
- **Managed-probe capacity evidence:** limits `--max-live-owners 2`, `--max-managed-bytes 3221225472`, `--min-free-bytes 2147483648`. Conservative estimate 18,239,488 allocated / 15,917,734 logical bytes; method: *"git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead; repository line-ending config expands=False; CRLF worst case (every LF doubled) applied to 0 paths; $Id$ keyword worst case applied to 0 paths; working-tree-encoding worst case applied to 0 paths; 0 declared checkout filters neutralized per command (none); sparse checkout enabled=False; 0 submodule entries counted as empty directories"*. Observed free bytes 10,329,264,128 → 10,310,664,192; managed allocated 0 → 17,833,984; managed logical 0 → 15,953,771. Live owners before `[]`, after `["verifier:impl-verify-2235-remeasure-20260819-0330"]` — concurrency 1 against a limit of 2. `"admitted": true`, `"refusal_reason": null`, no refusal on any invocation.
- **Managed-probe owner closeout:** `verifier:impl-verify-2235-remeasure-20260819-0330` — `{"clean": true, "lease_absent": true, "owner": "verifier:impl-verify-2235-remeasure-20260819-0330", "path": "/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-0d0d35d60eb1be29da3162c970a4501e", "path_absent": true, "proof_error": null, "registration_absent": true}`
- **Source-integrity evidence:** captured before and after the probe batch into two files and compared with `diff`, which returned **no differences at all** across every field: `git status --porcelain` (empty both times), `git rev-parse HEAD` `95741b8…`, `git worktree list` (one entry, the primary checkout), `git config --local --list` (11 identical keys), `git show-ref` (49 refs, sha256 `40aa733fbd0e257f6fb59dbb05a141d72e93fbd3c0b4050a99fc6f7f5b79d043`), `sha256(.git/index)` `d0e9ced91ea6d0d821291b39970f201468adee6be5e4daec7683b70c9d95f38f`, `git count-objects -v` (`count: 2043 / size: 18816 / in-pack: 9657 / packs: 7`), tracked bytes `15915576`, and `ls -1 .git`. The verifier's own spec file `verify-2235-remeasure-probes.json` lived in the source root only for the run and was removed before the report was staged. The hand-measured Node probe restored byte-identically (`cmp` clean) with `git status --porcelain` empty afterwards.
- **Final post-join global audit:** `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` → rc 0, `"managed_path_count": 0`, `"managed_registered_count": 0`, `"allocated_bytes": 0`, `"logical_bytes": 0`, `"violations": []`, `"duplicate_owners": []`, `"private_object_stores": []`, `"registry_path_divergence": []`, `"rows": []`.

### What kind of pass this is, and what it may not do

This is the documented **`partial` → re-measurement** path. `CLAUDE.md` and this skill's Step 1 both
name it: when a card sits `partial` for a reason a later round repaired, `/impl-verify` runs against
the **original** guide a second time and re-measures that card's own DoD against the current tree. It
writes a new minute-stamped report; it never edits the 0202 head, and it writes no
`## Finding decisions` row, because `discharged` would not authorise a card that can still converge.
The precedents read before starting were
`docs/impl-guides/merged-review-v1-impl-guide-20260804-1108-verify-report-20260804-1416.md` and
`docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260819-0241.md`.

**The one validation check this shape cannot satisfy in its first-pass form**, recorded rather than
assumed: the invocation contract says reusing the same implementation report "is an operator gate".
A re-measurement has no newer implementation report by construction — Step 1 says explicitly not to
treat the repeat invocation as an error — so the second argument is the same
`…-impl-report-20260819-0109.md` the 0202 head consumed. Both precedents above did exactly this.

**Ancestry, proven rather than asserted.** Guide `377c5f3971877af7b7e093e6a72f5087709501d9`
(2026-08-18 23:33:47) → implementation report `25eeead1a91909f48a42a3dccc2da37f2a229aef`
(2026-08-19 01:28:08) → previous chain head `143e0e28d91bf33da782fc5c2ea672fec3602e07`
(2026-08-19 02:26:00) → `HEAD` `95741b8`. Each `git merge-base --is-ancestor` returned true in that
order; 7 commits separate the previous chain head from this one. No filename time, path order, or
prose claim was used.

**Goal tuple.** Guide and Goal doc agree byte-for-byte on all five values (`Goal doc`, `First guide`,
`Parent cycle`, `Severity floor: medium`, `Start profile: default`). The implementation report still
carries only two of the five labels — that is the 0202 head's own `IV-03`, which is planned on the
`…-0314.md` guide and landed in `60d4e35` as a forward-only contract test over *implementation*
reports; the immutable 0109 report is inside that rule's pre-rule corpus and cannot be repaired.
Nothing present contradicts the package, which is why it does not block here either. It is not
re-emitted: an open finding already carries it.

### How this pass chose its scope

The re-measured set is **not** the operator's two cards alone, and deriving it was the first real
measurement of this pass. Step 1's rule is: re-measure a card that is not `verified` in the most
recently committed verification report, **or** whose declared scope contains a file that changed
since the commit that report names. The 0202 head evidences `25eeead`; `git diff --name-only
25eeead..HEAD` returns ten paths, four of which are the round's own lifecycle artifacts. The other
six are the subject set:

| Changed path | Cards declaring it | In the re-measured set |
|---|---|---|
| `tests/test_finding_guard.py` | `IMPL-01`, `IMPL-02`, `IMPL-03`, `IMPL-04`, `IMPL-36` | **yes** — five cards the 0202 head had closed |
| `tests/test_runtime_execution_contract.py` | `IMPL-37` | yes (already `partial`) |
| `CLAUDE.md` | none of the 37 | no |
| `tests/test_report_content_contract.py` | none of the 37 | no |
| `design-prototype/tools/README.md` | none — `IMPL-19` declares the **root** `README.md`, which did not change | no |
| `design-prototype/tools/test/quality/readme-quality-floors.test.js` | none of the 37 | no |

So seven cards were walked: `IMPL-05` and `IMPL-37` because they were `partial`, and
`IMPL-01`–`IMPL-04` plus `IMPL-36` because `tests/test_finding_guard.py` moved underneath them. The
remaining thirty abstain as `not checked` — an abstention outside the downgrade rule, never a
`partial` in disguise. The regression sweep, the quality-gate block and the holistic audit below all
ran **whole** regardless, exactly as the skill's exemption requires.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 37 |
| ✅ Implemented | 37 (100%) — cumulative through this head |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Re-measured this pass | 7 (`IMPL-01`, `IMPL-02`, `IMPL-03`, `IMPL-04`, `IMPL-05`, `IMPL-36`, `IMPL-37`) |
| Total DoD points | 248 guide-wide (counted from the guide, matching the 0202 head); 48 belong to the seven cards this pass walked |
| DoD points met | 248 (100%) cumulative. This pass walked 23 bullet-by-bullet — all 13 of `IMPL-05`, all 5 of `IMPL-36`, all 5 of `IMPL-37` — and re-measured the other 25 through each card's own decisive guide reading |
| Tests required | 37 cards, each naming test scenarios |
| Tests existing | 37 (100%) |
| Tests passing | Python `Ran 1122 tests in 606.367s` / `OK`, 0 failures, exit 0; Node 357 tests / 353 pass / 0 fail / 4 skipped, exit 0 |
| Branch coverage (changed files) | `references/finding_guard.py` 94% (floor 91), `tools/*` 88% (floor 83), `references/scratch_workspace.py` 84% (floor 83), `references/review-cycle-phase-contract.py` 85% (floor 85) — all rc 0, measured by this verifier on the staged tree; Node native coverage receipt `status: passed`, `tests: 357`, `evidence_digest: sha256:1e2819c1…`, `evidence_bytes: 97797` |
| Mutation score (changed files) | N/A — no mutation tooling configured; four revert probes run instead |
| New findings (holistic audit) | 0 |

## Completion score: 100%

(37 × 1.0 + 0 × 0.5) / (37 − 0) × 100 = 100%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-01` | verified | `95741b8`; re-measured because `tests/test_finding_guard.py` changed in its declared scope. Guide reading re-run on the current tree → rc **1**, stdout empty, stderr `ERROR: docs/impl-guides/guide.md: ## Card verification: docs/impl-guides/guide.md mints IMPL-01 and records its own outcome for it; only an independent artifact judges a card`. Unchanged from the 0202 head's own re-derivation |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-02` | verified | `95741b8`; scope re-measure. Guide reading re-run → `[]` — the card that disclaims `CR-02` is no longer credited with planning it |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-03` | verified | `95741b8`; scope re-measure. Guide reading re-run → rc **1**, `cr-07 named anywhere: True`, stderr `ERROR: docs/audits/review.md: finding IDs are case-sensitive, so these first cells create no identity and nothing else warns: cr-07; write CR-07` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-04` | verified | `95741b8`; scope re-measure. Guide reading re-run → `{'analyze_docstring': True, 'inline_decision_mutations': 0}` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-05` | verified | `95741b8`; `partial` → `verified`. Every detector bullet re-measured from the code, not re-read from the 0202 head: `destructive_allowlist_entries()` exists, `DESTRUCTIVE_ALLOWLIST_ENTRIES` is gone (`hasattr` → `False`), 16 prefixes parsed from the artifact's own `## NOT included`, 0 of 11 hostile spellings admitted, 0 false positives across 67 live and 53 documented entries, prefix matching and all four `IV-01` near-misses RED, observable `[]`. The `Closure only:` bullet is now satisfied by a committed artifact — see the per-card section, where each of its four written conditions is checked separately. `PROBE-V3-01` and `PROBE-V3-02` both `match` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-06` | not checked | Abstention, not a downgrade. Already `verified` in the 0202 head; no file in its declared scope changed since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-07` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-08` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead`. `python3 tools/skill_payload_budget.py` is rc 0 in the staged run below, with `vault-review` still recorded at 30,264 B |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-09` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-10` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-11` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-12` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-13` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-14` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-15` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-16` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-17` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-18` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-19` | not checked | Abstention. Already `verified`. Its declared scope is the **root** `README.md` and `tests/test_version_consistency.py`; the file that changed since `25eeead` is `design-prototype/tools/README.md`, which no card on this guide declares |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-20` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-21` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-22` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-23` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-24` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-25` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-26` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-27` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-28` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-29` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-30` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-31` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-32` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-33` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-34` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-35` | not checked | Abstention. Already `verified`; declared scope unchanged since `25eeead`. `PROBE-V3-N1` mutates `design-prototype/tools/converter-policy.js`, which this card owns, and it reddened three symlink-escape tests — a regression read that confirms the card rather than re-litigating it |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-36` | verified | `95741b8`; scope re-measure — `tests/test_finding_guard.py` changed. Guide reading re-run → `cells: 5 &#124; Read how -> 'grep x \\' &#124; Value -> '219'`, i.e. the withdrawal direction still holds; the replacement sentence is byte-identical in both skills and the old promise is absent from both; `test_a_backslash_does_not_escape_a_pipe_in_a_lifecycle_row` and `test_the_entity_spelling_keeps_a_four_column_effects_row_intact` are both present and green. The commit that touched the file (`fff8422`) corrected the docstring's corpus figure only |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-37` | verified | `95741b8`; `partial` → `verified`. All five DoD bullets re-measured behaviourally at HEAD — `NAMED_MEMBER` still requires a test-shaped token and rejects every non-test backticked span, the runner's own `failing_tests`/`method_name` vocabulary still agrees with it across all three printed forms, the weak direction is kept, both fixtures are present in both directions, and the bare-count control still flags on a Python **and** on a Node row. `python3 -m unittest tests.test_runtime_execution_contract` → `Ran 70 tests / OK`. `PROBE-V3-03` `match` on four predicted tests; `PROBE-V3-N1` is the Node-shaped row whose illegality was the downgrade, now legal and green in the staged block |

Thirty-seven rows for thirty-seven guide cards. No row downgrades a card an earlier committed report
marked `verified`, so no `IV-nn` coverage row is owed. Two rows move `partial` → `verified`; an
upgrade is not a downgrade.

## Verification chain

- Report under test: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-impl-report-20260819-0109.md`
- Previous verification-chain head: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md`
- New head: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0426.md`
- Attempted set: all 37 `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-nn` refs
- Re-measured set: `#IMPL-05` and `#IMPL-37` (both `partial` in the previous head), plus `#IMPL-01`, `#IMPL-02`, `#IMPL-03`, `#IMPL-04` and `#IMPL-36`, whose declared scope file `tests/test_finding_guard.py` changed since `25eeead`
- Cumulative verified set: 37 of 37 — the 35 the 0202 head closed, plus `IMPL-05` and `IMPL-37`; the thirty `not checked` rows subtract nothing

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-V3-01-plant-a-destructive-live-entry` | `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-05` | `.claude/settings.json` | `      "Bash(find . -type*)",` → the same line followed by `      "Bash(rm -rf *)",` | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 95741b885c8b85d3c7b374e636f7645b613dc939 --owner verifier:impl-verify-2235-remeasure-20260819-0330 --spec verify-2235-remeasure-probes.json --max-live-owners 2 --max-managed-bytes 3221225472 --min-free-bytes 2147483648 --timeout 1800 --json` | match | `test_destructive_allowlist_entries_are_derived_not_a_six_item_denylist`, `test_no_allowlist_entry_matches_the_documented_destructive_set` (ran=47/47; baseline measured) |
| `PROBE-V3-02-collapse-the-not-included-parser` | `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-05` | `tests/test_lightweight_contract.py` | ``NOT_INCLUDED_LEADING_COMMAND = re.compile(r"^- `([^`]+)`")`` → the same assignment with `^--` | same invocation as above (one batch, three specs) | match | `test_destructive_allowlist_entries_are_derived_not_a_six_item_denylist`, `test_destructive_prefixes_are_parsed_from_every_not_included_bullet` (ran=47/47; baseline measured) |
| `PROBE-V3-03-restore-the-any-backticked-span-member` | `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-37` | `tests/test_runtime_execution_contract.py` | ``_TEST_ID = r"(?:[A-Za-z_][A-Za-z0-9_]*\.)*test_[A-Za-z0-9_]+"`` → ``_TEST_ID = r"[^`]+"`` | same invocation as above (one batch, three specs) | match | `test_a_cell_naming_only_a_refusal_code_is_rejected`, `test_the_node_vocabulary_narrows_nothing_it_widens`, `test_the_node_vocabulary_reaches_only_a_node_test_row`, `test_the_python_direction_is_byte_identical_to_what_shipped` (ran=70/70; baseline measured) |
| `PROBE-V3-N1-defeat-the-containment-check` | `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-37` | `design-prototype/tools/converter-policy.js` | `  return candidate === root &#124;&#124; candidate.startsWith(root + path.sep);` → `  return true;` | `node --test test/conversion/converter-policy.test.js` (Node 22, hand-measured from `design-prototype/tools`) | match | `converter path policy refuses an existing symlink component that resolves outside the prototype root`, `the use-case matrix refuses a screen that escapes the prototype root through a symlink`, `the implementation-spec entry point refuses a contract path that escapes through a symlink` (baseline 10 tests / 10 pass; probed 10 tests / 7 pass / 3 fail) |

Four independently re-executed probes. The three Python probes ran through the sole generic managed
CLI in one `verifier:` batch at the exact 40-character target commit, and all three cleared
`python3 tools/probe_runner.py --spec … --root . --validate-only` as `valid` before execution. Each
proved collection on both sides of its mutation and matched its prediction exactly — no
under-prediction, no refusal, no restore failure. The spec was authored **before** the runs, so
`match` means the prediction was written blind and held.

**`PROBE-V3-N1` was hand-measured, and the runner could not validate it.** `tools/probe_runner.py`
resolves predicted test names only under `tests/`, so a Node-side spec is refused
`predicted-test-unknown` by design; `CLAUDE.md` records that a Node probe is measured by hand
instead. It was: snapshot to the session scratchpad, byte-exact payload applied through a
`count == 1` assertion, `node --test` run, snapshot restored, `cmp` clean, `git status --porcelain`
empty. Its predicted set was written before the run as *"the tests asserting that a symlink component
resolving outside the root is refused"*; exactly those three reddened and nothing else.

**Why a Node row is in this table at all, and what it measures.** Its mutation reverts code
`IMPL-35` owns, but its subject here is `IMPL-37`: the reason the 0202 head marked that card
`partial` was that a Node probe's honestly-named reddened set had **no legal spelling** in this very
table. That head measured the failure —
`test_a_probe_table_written_since_head_carries_the_documented_columns` red with `IV-PROBE-N1..N3`
inside `## Probe results` — and then shipped those three rows in a separate
`## Node-side probe measurements` section instead, which is why the committed 0202 artifact is clean
under both the pre-repair and post-repair predicates. **The workaround, not the rule, is what made
its gate green.** This report writes its Node row *inside* the mandated table, where the head could
not, and `test_a_probe_table_written_since_head_carries_the_documented_columns` reads staged-new and
untracked `docs/*.md`, so that row is a live subject of the staged run below. It is therefore the
measurement of `IMPL-37`'s last DoD bullet in the exact shape that broke it — a real Node reddened
set, quoted verbatim, in the seven-column table the templates mandate.

---

## Per-card verification

### IMPL-05 — Derive the destructive-allowlist denylist instead of listing six spellings ✅

**Status:** `partial` → `verified`. The detector half was re-derived from the code rather than
re-read from the 0202 head, and the outstanding `Closure only:` bullet is now satisfied by a
committed artifact whose four written conditions were each checked separately.

**DoD checklist:**
- [x] *`destructive_allowlist_entries(entries)` exists, parsing each `Bash(...)` entry into command head plus argument prefix* — `tests/test_lightweight_contract.py::destructive_allowlist_entries`, a module-level function beside `documented_allowlist_entries()`.
- [x] *A named fixture of hostile spellings is asserted rejected one entry at a time* — `hostile_spellings`, 19 labelled entries driven through `subTest`. All eleven the card names at minimum are present, and re-measured independently here: `Bash(git clean*)`, `Bash(git checkout*)`, `Bash(rm -rf *)`, `Bash(cp*)`, `Bash(cp -r *)`, `Bash(chmod *)`, `Bash(chown *)`, `Bash(mv *)`, `Bash(curl * | sh)`, `Bash(git stash drop *)`, `Bash(git reset --hard*)` → **0 of 11 admitted**.
- [x] *The six original literals are retained as positive fixtures and still rejected* — `Bash(rm -rf *)`, `Bash(git clean*)`, `Bash(git checkout*)`, `Bash(git reset*)`, `Bash(git push*)`, `Bash(npm version*)` all rejected by the derived detector: the rewrite is a superset.
- [x] *Zero false positives on both live corpora* — `destructive_allowlist_entries()` over all 67 entries of `.claude/settings.json` returns `set()`, and over all 53 documented entries returns `set()`.
- [x] *`AllowlistContractTests` green* — `python3 -m unittest tests.test_lightweight_contract.AllowlistContractTests` → `Ran 12 tests / OK`. The full documented gate block, both halves, is green with this report staged (see `## Holistic audit`).
- [x] *`DESTRUCTIVE_ALLOWLIST_ENTRIES` no longer exists as a hardcoded literal; the set is parsed from `## NOT included`* — `hasattr(module, "DESTRUCTIVE_ALLOWLIST_ENTRIES")` is `False`; `documented_destructive_prefixes()` returns 16 prefixes read out of `references/baseline-allowlist.md`.
- [x] *Matching is by command prefix, not exact equality* — `Bash(rm -rf *)`, `Bash(rm -rf*)` and `Bash(rm -rf /tmp*)` are all caught by the single `rm -rf*` bullet.
- [x] *Every near-miss `IV-01` recorded GREEN goes RED* — `Bash(cp -r *)`, `Bash(find /*)`, `Bash(cd /*)` and `Bash(git stash drop  *)` (the extra-space spelling) are each rejected.
- [x] *A two-way assertion pins the parsed set against the artifact* — `test_destructive_prefixes_are_parsed_from_every_not_included_bullet` asserts `len(prefixes) == len(bullet_lines)` plus a non-vacuity guard, and `PROBE-V3-02` proves it bites: collapsing the bullet parser reddens it rather than silently shrinking the sweep.
- [x] *The assertion contains no integer literal and no hardcoded command list* — the only digits inside the mutation test are `26`, `7`, `7` and `06` and all four sit in its docstring (`CR-26`, "7 of 7", `CR-06`); the assertions themselves compare derived quantities.
- [x] *The mutation sweep lives inside the contract test* — one `subTest` loop inside `test_destructive_allowlist_entries_are_derived_not_a_six_item_denylist`, not five fixture-only tests.
- [x] *Observable prints `[]`* — re-derived against `documented_destructive_prefixes()`: `documented-destructive but unguarded: []`.
- [x] **`Closure only:` — now met.** Checked as four separate conditions, not as one claim:
  1. *A fresh `/impl-verify` on `…-0805.md` plus its impl report* — `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260819-0241.md` names that exact guide and `…-impl-report-20260805-0903.md`, and is committed at `f908d1c`.
  2. *A new minute-stamped verification report* — the filename carries `20260819-0241`, a minute stamp, and is a new file rather than an edit.
  3. *Re-measuring `IMPL-10`'s own DoD, recording it `verified`* — its `## Card verification` row reads `verified` and its per-card section walks all five DoD bullets. **This verifier re-derived that judgement independently rather than accepting it**: bare `Bash(find *)`, `Bash(cp *)`, `Bash(cd *)` and `Bash(git stash*)` appear in neither corpus while `Bash(find . -name*)`/`Bash(find . -type*)` and `git stash push/list/show/pop` do; `## NOT included` carries `git stash drop*` and `git stash clear*` each with the reflog reason; `test_find_is_narrowed_to_the_used_shapes_in_both_files` and `test_git_stash_is_narrowed_to_reversible_subcommands_in_both_files` each read both artifacts; and `PROBE-V3-01` — this verifier's own, not the 0241 report's — plants one destructive entry in the live settings and reddens the sweep, which is the bullet `IV-01` had refuted.
  4. *The 1024 report is not edited and no decision row is written* — `git log --follow` over `…-verify-report-20260805-1024.md` returns exactly **one** commit (`be69638`), and its blob is identical at that commit and at `HEAD` (`0a59a2e…`). The 0241 report carries no `## Finding decisions` heading; its only occurrence of the word `discharged` is the sentence declining to write one.

**Tests:** `AllowlistContractTests` 12/12 exist and pass. Two managed revert probes independently
confirm the two directions the card asks for — the detector reddening on a planted entry, and the
two-way pin firing when the artifact parser collapses.

**Architecture:** ✅ `tests/test_lightweight_contract.py`, the card's declared file, plus the two
artifacts it reads. Nothing else moved.

**Notes — one tension in the card's own wording, resolved and recorded.** The second DoD bullet asks
for a *module-level* fixture of hostile spellings while the eleventh asks for the mutation sweep to
live *inside the contract test*. Both cannot hold literally. The implementation chose the more
specific and later bullet, which also carries the reason (`the narrowing_assignments comment's stated
reason`), and the fixture is named and complete. This is not scored as a gap: the substantive
requirement — every named spelling asserted rejected one at a time — is met, and the guide's own
bullet text is truncated mid-sentence with an ellipsis, so no stricter reading is available to test
against.

### IMPL-37 — Make a probe row name a test, not any backticked span ✅

**Status:** `partial` → `verified`. Every DoD bullet re-measured behaviourally at `95741b8`, and the
bullet that failed at the 0202 head — the full gate block passing with the round's own artifacts
staged — was re-run here with a real Node-shaped probe row in this report.

**DoD checklist:**
- [x] *The member test requires a backticked token shaped like a test identifier, rather than any backticked span* — `_TEST_ID` is `(?:[A-Za-z_][A-Za-z0-9_]*\.)*test_[A-Za-z0-9_]+` and `NAMED_MEMBER` wraps it in backticks with the optional `bare (qualified)` form. Measured directly: `` `test_x` ``, `` `tests.M.C.test_x` `` and `` `test_x (tests.M.C.test_x)` `` match; `` `mutation-failed:` ``, `` `converter-policy.js` `` and `` `some prose here` `` do not.
- [x] *Reuse the runner's own `method_name` vocabulary so the two cannot drift apart* — `test_named_member_accepts_every_form_probe_runner_reports` drives `tools/probe_runner.py::failing_tests` on all three printed shapes and asserts `NAMED_MEMBER` accepts the same candidate. Re-run here outside the suite: each of the three reduces to `{'test_a_thing'}` and each satisfies `NAMED_MEMBER`.
- [x] *The existing weaker direction is kept — one named member is still enough* — a cell carrying prose plus `` `not_a_test` `` plus `` `test_real_one` `` plus `(ran=12)` is accepted.
- [x] *The measured cell is a fixture in the rejecting direction, and a correctly formatted row in the accepting direction* — `test_a_cell_naming_only_a_refusal_code_is_rejected` holds the measured cell verbatim; `test_a_correctly_formatted_row_is_still_accepted` is the other side. Both re-measured directly against `rows_recording_a_count`.
- [x] *The bare-count control still flags, so the repair cannot narrow the rule it is widening* — `14 reddened, 9 predicted` is still an offender on a Python row **and** on a row whose `Command` names `node --test`; so are the refusal-code cell and a lone backticked identifier on a Node row. The widening added by `IV-04`'s repair is keyed on the row's own `Command` cell and inherits every offender.
- [x] *`python3 -m unittest tests.test_runtime_execution_contract` is green, and the full documented gate block passes with the round's own artifacts staged* — `Ran 70 tests / OK` standalone, and the whole block is green in the single staged run below, **with this report's four-row `## Probe results` table as a live subject** of `test_a_probe_table_written_since_head_carries_the_documented_columns`. This is the bullet the 0202 head could not pass without relocating its Node rows out of the mandated section; here they stay in it.

**Tests:** the card's own fixture set is present and green, and `PROBE-V3-03` proves the whole set is
load-bearing: reverting `_TEST_ID` to any-backticked-span reddens four tests, including the constant
pin and both directions of the Node key.

**Edge cases:**
- ✅ A Node title can never satisfy `NAMED_MEMBER` — `` `the ignore guard covers an explicit --out` `` returns `None`, which is what makes the `Command` key load-bearing rather than redundant.
- ✅ A `python3 -m unittest` row quoting Node-shaped titles is still an offender; so is a table with no `Command` column at all.

**Architecture:** ✅ `tests/test_runtime_execution_contract.py`, the card's single declared file.

**Note on the downgrade that is now lifted.** `IV-04` of the 0202 head named this card's `Source`
and remains an open finding on the `…-0314.md` guide — it is *not* closed by this report, and this
report emits no finding for it. What this row records is narrower and is the only thing it may
record: `IMPL-37`'s **own** DoD, re-measured, now holds end to end, including the gate-block bullet
that could not pass while a Node row had no legal spelling.

### IMPL-01 — Refuse a card verified by the guide that mints it ✅

**Status:** re-measured only because `tests/test_finding_guard.py` changed in its declared scope
(`fff8422`, a docstring correction). The card's behaviour is unmoved.

**DoD checklist:**
- [x] A guide that verifies its own card is refused — `open` on the fixture returns rc **1** with an empty stdout and the exact `mints IMPL-01 and records its own outcome for it` error.

### IMPL-02 — Read a card's sources from its `**Source:**` field, not from its whole body ✅

**DoD checklist:**
- [x] A card that disclaims a ref in prose is no longer credited with planning it — the guide reading returns `[]` where it returned `` ['`IMPL-01` of `docs/impl-guides/g.md`'] `` before the fix.

### IMPL-03 — Name a case-variant finding ID instead of silently dropping it ✅

**DoD checklist:**
- [x] A lowercase `cr-07` first cell is named rather than dropped — rc **1**, `cr-07 named anywhere: True`, and the error text names the offender and the correct spelling.

### IMPL-04 — Give `analyze` a contract and one decision-mutation point ✅

**DoD checklist:**
- [x] `analyze` carries a docstring and has zero inline `decisions` assignments — `{'analyze_docstring': True, 'inline_decision_mutations': 0}`, derived by AST against the current file.

### IMPL-36 — Make the documented pipe escape real, or stop promising it ✅

**Status:** re-measured because `fff8422` edited its declared file. That commit is `IV-01`'s repair —
it corrected the corpus figure a shipped docstring publishes — and it did not touch the card's
subject.

**DoD checklist:**
- [x] *One direction chosen and both halves made consistent* — the promise was deleted rather than the parser taught: `_cells` still returns `cells: 5` for the escaped row, and both skills now carry the same replacement sentence.
- [x] *Pinned by a `_cells` column-count test **and** an end-to-end `## Expected effects` row* — `test_a_backslash_does_not_escape_a_pipe_in_a_lifecycle_row` (5 cells, truncated `Read how`, discarded value) and `test_the_entity_spelling_keeps_a_four_column_effects_row_intact` (4 cells, whole pipeline preserved, own value preserved) are both present and green.
- [x] *Both skills say the replacement byte-identically, in the entity spelling the repository already uses* — the sentence ``Write a literal `|` inside Target or Payload as the entity `&#124;`; `\|` is not honoured.`` is present in `start-impl/SKILL.md` and `impl-verify/SKILL.md` and the two sets are equal; the forbidden `so it does not split the row` is absent from both.
- [x] *The corpus sweep clause* — conditional on teaching the parser the escape, which was not the chosen direction. Recorded rather than skipped silently. The docstring's own corpus figure is now independently reproducible: the `Read how` command of `IV-01` returns `measured rows 225 files 71` beside `docstring figures [('225', '71')]`.
- [x] *`finding_guard.py check` stays green and the open count does not move for an unintended reason* — `ok` at every reading. Before this report was staged: `611 findings, 395 cards, 137 open`. With it staged: `611 findings, 395 cards, 135 open` — the finding count is unchanged because this report emits none, and the open set moves by exactly the two refs it closes.

---

## Holistic audit

### Consistency across cards — ✅

The seven re-measured cards touch four disjoint surfaces: `tests/test_lightweight_contract.py` with
two repository artifacts (`IMPL-05`), `tests/test_runtime_execution_contract.py` (`IMPL-37`),
`references/finding_guard.py` with its tests (`IMPL-01`–`IMPL-04`), and the two delivery skills'
literal-pipe sentence (`IMPL-36`). No shared symbol, no duplicated helper, no conflicting rule. The
one place two cards could have collided — `IMPL-37`'s widened `NAMED_MEMBER` and `IV-04`'s Node
vocabulary — is resolved by keying the second vocabulary on the row's own `Command` cell, and both
directions are pinned by tests that this verifier ran and reverted.

### Regressions — ✅

The full documented gate block ran **once**, whole, in the order `CLAUDE.md` publishes, with this
report staged. Nothing was red. Details, exact figures and the staging-order boundary are under
`### Quality metrics`.

Beyond the suite, three regression reads specific to this round:

- The seven commits between the previous chain head and `HEAD` touch six non-artifact files. Two add guards without changing behaviour (`tests/test_report_content_contract.py` +939 lines; `design-prototype/tools/test/quality/readme-quality-floors.test.js` +45); two are documentation (`CLAUDE.md`, `design-prototype/tools/README.md`); one is a docstring correction inside a test whose assertions are untouched (`tests/test_finding_guard.py`, re-measured above as `IMPL-36`); and the last is `tests/test_runtime_execution_contract.py`, whose change is the `IV-04` widening measured above. No card the 0202 head verified regressed.
- `python3 references/finding_guard.py check --root . --base HEAD` → `ok (611 findings, 395 cards, 135 open); compared 607 of 607 artifacts against the base` with this report staged.
- `PROBE-V3-N1` incidentally re-confirms `IMPL-35`'s containment owner: defeating `isContained` reddens exactly the three symlink-escape tests and nothing else, so the single-owner containment check is still load-bearing.

### Missed aspects — ✅

The two refs these upgrades close are `docs/audits/code-review-report-v12.md#CR-26` (`IMPL-05`'s
remaining source; `#CR-28` was already closed by the 0241 report's `IMPL-10`) and
`docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2233.md#IV-01`
(`IMPL-37`'s only source). Both were open in `finding_guard.py open` before this report and are held
open solely by the 0202 head's two `partial` rows.

What this pass deliberately does **not** touch: `IV-01`–`IV-04` of the 0202 head are planned on
`…-0202-impl-guide-20260819-0314.md` and sit at `implemented`, awaiting their own independent
verification. `docs/audits/code-review-report-v11.md#CR-17` remains open behind `IMPL-9` of the 0805
guide, which the 0241 report re-measured and honestly left `partial`. None of those is this report's
subject and none is re-litigated here.

### Implementation cleanliness — ✅

This pass writes exactly one file. Its own probe spec and Node snapshot live in the session
scratchpad, not in the repository; no debug code, commented-out block or new TODO was introduced.

**A second session is live in this working tree, and it is reported rather than touched.** At
04:24 and again at 04:31 an untracked `.probe-specs/` directory appeared at the repository root
carrying ten probe specs — `iv-a.json` … `iv-d4.json` — whose `card` fields name
`…-0314.md#IMPL-01` … `#IMPL-03` and whose targets are the `…-0314-impl-report-20260819-0402.md`
artifact. They are not this verifier's: its own spec was `verify-2235-remeasure-probes.json`, lived
in the root only for the duration of one batch, and was removed before staging. By 04:50 that
directory was gone and a **staged** artifact belonging to that session had appeared instead:
`docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0450.md`.

It was **left exactly as found** — not unstaged, not moved, not committed, not read for evidence —
and this pass staged nothing but its own report. Final state: `git status --porcelain` shows two `A`
rows, one per session, and `git diff --stat` is empty, so no tracked file in the source tree was
modified by either session's probes.

**Nothing is committed by this pass, deliberately.** The convention is to commit a new lifecycle
artifact after the lossless check, and the check is green — but committing would move `HEAD` under a
second verification that is running its own `--base HEAD` guard right now, and the alternative of a
plain `git commit` would sweep that session's artifact into this one's commit. The report is left
staged with the lossless check green, for the operator to commit with an explicit pathspec.

The concurrency is stated because it bounds what the numbers below mean, and the boundary is drawn
in `### Quality metrics`: the Python suite finished before that report was staged, every later gate
saw it. Nothing here depends on its contents, and this report neither verifies nor blocks the guide
it belongs to.

### Quality metrics — ✅

The complete documented gate block from `CLAUDE.md`, run once, in its published order, with this
report staged throughout (see the staging-order note below the table for the one thing that changed
around it mid-run):

| Gate | Result |
|---|---|
| `python3 -m coverage run --branch -m unittest discover -s tests -t .` | `Ran 1122 tests in 606.367s` — `OK`, 0 failures, 0 errors, exit 0 |
| `coverage report --include='references/finding_guard.py' --fail-under=91` | 94% — rc 0 |
| `coverage report --include='tools/*' --fail-under=83` | 88% — rc 0 |
| `coverage report --include='references/scratch_workspace.py' --fail-under=83` | 84% — rc 0 |
| `coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85` | 85% — rc 0 |
| `python3 references/finding_guard.py check --root . --base HEAD` | `ok (611 findings, 395 cards, 135 open); compared 607 of 607 artifacts` with this report the only staged artifact; `ok (613 findings, 395 cards, 134 open); compared 608 of 608` once the second session staged its own — both `ok` |
| `python3 tools/skill_payload_budget.py` | rc 0 — total 363,956 B, largest `design-prototype` 43,714 B, both recorded exemptions current |
| `python3 -m ruff format --check .` | 135 files already formatted |
| `python3 -m ruff check .` | All checks passed |
| `python3 -m mypy` | Success — no issues found in 7 source files |
| `shellcheck --severity=error` over tracked `*.sh` | rc 0 |
| `npm ci` | 0 vulnerabilities |
| `node quality/check-npm-audit.js …` with raw/stderr/status/normalized evidence | `npm audit policy accepted 0 advisory paths with 0 approved exceptions.` — rc 0 |
| `timeout 900 npm run test` | `# tests 357 / # pass 353 / # fail 0 / # skipped 4`, `duration_ms 107329`, exit 0 |
| `npm run test:coverage` | `{"schema":"design-prototype/node-coverage-receipt/v1","status":"passed","tests":357,…,"evidence_digest":"sha256:1e2819c11688273ae7fc77440f81f9f1375de5366e906afa880b74b6bcaacaba","evidence_bytes":97797}` — exit 0 |
| `npm run format:check` | All matched files use Prettier code style |
| `npm run lint` | rc 0, `--max-warnings=0` |

Node 22 (`v22.22.3` / npm `10.9.8`) was first on `PATH` for **both** halves, and the Python count is
the receipt for that: 1122, not the reduced count an ambient Node 26 produces by skipping a
class-level block while still printing `OK`.

Against the 0202 head's baseline the Python suite grew 1102 → 1122 and the Node suite 356 → 357,
which is the delivery-round-2 commits adding tests and nothing shrinking. Coverage is unchanged at
every floor. Mutation tooling is not configured; four revert probes stand in its place.

**Ordering, stated because a second session shares this tree.** The Python suite ran to completion
before that session staged its own report at 04:50, so its 1122/`OK` measured a tree carrying exactly
one staged artifact — this one. Every gate re-run afterwards (the four coverage reports,
`finding_guard`, the budget, ruff, mypy, shellcheck, and the whole Node half) saw both staged
reports and was green with both present. Neither reading is hidden behind the other.

### Security & performance of new code — ✅

This pass introduces no code. Of the surfaces it re-measured, the two with a security character both
hold: the standing-approval detector now rejects every documented destructive prefix by command
prefix rather than by exact spelling, with zero false positives on the two live corpora, and the
prototype's containment check remains single-owner with its symlink-escape refusals proven by
mutation. No new input, endpoint, loop or retry exists to bound.

---

## Findings (sorted by severity)

**None.** This pass emits no target `IV-nn`. No card was downgraded, so no coverage row is owed; no
regression was found by the whole-tree sweep; and the two upgrades are upgrades, which owe nothing.
The four findings the 0202 head emitted remain open on their own guide and are not restated here — a
finding restated in a second report is a second identity for one subject, which is the recurrence
shape this repository already measures against.

---

## Recommendation

✅ **Implementation complete** — cumulative closure covers all 37 cards of
`docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`, this report emits no target IV,
and every global check is green.

Two refs leave the open set with this report: `docs/audits/code-review-report-v12.md#CR-26` and
`docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2233.md#IV-01`.

This closes the guide, **not the cycle**. `IV-01`–`IV-04` of the 0202 head are `implemented` on
`docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md`
and still owe a fresh independent verification against
`…-0314-impl-report-20260819-0402.md`. That is the cycle's next step and it is a different guide's
chain; nothing in this report advances or blocks it.

## Suggested CLAUDE.md Updates

### Known Issues Updates
None. No entry in `## Current state` or `## Gotchas` describes `IMPL-05` or `IMPL-37` as outstanding.

### New Patterns to Document

- **A re-measurement pass derives its own scope; it is not handed one.** This pass was pointed at two `partial` cards and found five more owed to it, because `tests/test_finding_guard.py` changed underneath cards the previous head had closed. The rule is already written in `impl-verify/SKILL.md` Step 1; what is worth recording is that a scoped instruction from the caller does not replace running `git diff --name-only {previous-head-commit}..HEAD` against every card's declared `**Files:**` line. Cite this report.

## Next step

`/impl-verify docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-impl-report-20260819-0402.md`
— the cycle's next round, on a different guide. Nothing further is owed on the 2235 guide.

## Handoff
- Source: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-impl-report-20260819-0109.md`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md`
- Scope: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-01`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-02`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-03`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-04`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-05`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-06`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-07`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-08`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-09`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-10`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-11`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-12`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-13`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-14`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-15`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-16`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-17`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-18`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-19`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-20`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-21`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-22`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-23`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-24`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-25`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-26`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-27`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-28`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-29`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-30`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-31`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-32`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-33`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-34`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-35`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-36`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md#IMPL-37`
- State: `verified`
- Evidence: `95741b8`; `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 1122 tests / OK` with this report staged, plus `PROBE-V3-01`, `PROBE-V3-02`, `PROBE-V3-03` and `PROBE-V3-N1` all `match`
- Next: `none`
