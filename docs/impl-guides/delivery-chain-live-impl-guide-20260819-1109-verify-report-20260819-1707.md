# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-19 17:07:46
- **Branch:** main
- **Commit:** `b4ce40273274fec7dd59b1f2b15bfc8631cce653` — docs(round 6): write the owed implementation report for the delivery-chain guide
- **Impl guide:** `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md`
- **Implementation report:** `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-impl-report-20260819-1630.md`
- **Goal doc:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md`
- **First guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-2235.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07,IMPL-08,IMPL-09,IMPL-10,IMPL-11,IMPL-12,IMPL-13,IMPL-14,IMPL-15,IMPL-16,IMPL-17,IMPL-18,IMPL-19,IMPL-20,IMPL-21,IMPL-22,IMPL-23,IMPL-24}`
- **Source reports:** `docs/audits/operator-decisions-20260819-0940-delivery-chain-backlog.md`, `docs/audits/operator-findings-20260819-1044-gate-economy-and-node-pin.md`, `docs/audits/operator-findings-20260819-1120-observable-rules-live-in-prompts.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 9.0.0
- **Reasoning tier applied:**
  - Verifier: tier `high` → **Opus 5**. The model half is resolved and named. **The effort
    half is not resolved and is not asserted here.** This verification ran as a single `Agent`
    launch carrying no per-agent `effort` parameter, so `references/runtime-execution.md` Step 2
    collapses the effort coordinate to the orchestrating session's own value, which this process
    cannot read back. Recorded as unresolved rather than inferred, because a mapping is not a
    measurement.
  - Final implementing rungs re-read from the implementation report: workstreams A, B, C, E
    `high` → **Opus 5** at `xhigh`; D, F, H `standard` → **Sonnet 5** at `xhigh`; G `economy` →
    **Haiku 4.5** at `medium`. The verifier's named model (Opus 5) is at least as strong as the
    strongest of those, and no `economy` rung was used to verify.
- **Managed-probe capacity evidence:** two serial batches, one owner each, both admitted.
  Limits on both invocations: `--max-live-owners 2 --max-managed-bytes 3000000000
  --min-free-bytes 3000000000`. Conservative estimate, batch 1: `allocated_bytes` 19,361,792 /
  `logical_bytes` 17,006,349; batch 2: 19,361,792 / 17,006,148. Method (verbatim from the JSON):
  `git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git
  overhead; repository line-ending config expands=False; CRLF worst case (every LF doubled)
  applied to 0 paths; $Id$ keyword worst case applied to 0 paths; working-tree-encoding worst
  case (four bytes per code point plus a byte-order mark) applied to 0 paths; 0 declared checkout
  filters neutralized per command (none), so every filtered path — a Git LFS pointer file
  included — materializes as its raw blob at exactly this size; sparse checkout enabled=False; 0
  submodule entries counted as empty directories; live declared spec/overlay bytes, symlink
  targets, and parent directories rounded to filesystem allocation unit 4096`. Observed bytes,
  batch 1: managed allocated 0 → 18,952,192, free 11,776,102,400 → 11,756,933,120; batch 2:
  managed allocated 0 → 18,952,192, free 11,726,823,424 → 11,706,888,192. Live-owner
  concurrency: `[]` → one owner on each batch, never two. `admitted: true`,
  `allocation_created: true`, `success: true` on both; `refusal_reason: null` on both. One
  refusal was returned and corrected before these two runs: `validation-error:…:spec and overlay
  paths must be declared exactly once` when the spec was also declared as an overlay, and
  `estimate-unavailable:…spec must be an object with a \`probes\` list` for a bare-array spec —
  both refused before allocation (`allocation_attempted: false`), which is the wrapper behaving
  as documented.
- **Managed-probe owner closeout:** `verifier:delivery-chain-live-20260819-1109` →
  `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null,
  "registration_absent": true, "path":
  "/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-bea96b4b9c4021dfefff79cb2f8e6a68"}`;
  `verifier:delivery-chain-live-20260819-1109-b2` → `{"clean": true, "lease_absent": true,
  "path_absent": true, "proof_error": null, "registration_absent": true, "path":
  "/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-5a56d04cc2355fb9aa9fa959e246f340"}`.
  All implementation owners were terminal before the first batch: the pre-batch audit returned
  `managed_registered_count: 0`, `managed_path_count: 0`.
- **Source-integrity evidence:** measured before and after the probe batches in the primary tree.
  Unchanged: `git status --porcelain` → empty both times; `git rev-parse HEAD` →
  `b4ce40273274fec7dd59b1f2b15bfc8631cce653` both times; `git ls-files | wc -l` → `920` both
  times; tracked bytes → `17005494`; `shasum -a 256 .git/index` →
  `c0f50f12c9e9009ddadb911e89d9aa72abc6b79cffd00302dc3ad7bc5c9e9e9d` both times; `git config
  --local --list | sort | shasum -a 256` →
  `450d828fec1c64d9d3350e92766ba4df6d12726a65ec3dfa14aef2174e165f53` both times. **Changed, and
  not by this verification:** `git for-each-ref … | shasum -a 256` moved
  `4f299ebb20d739b3d315ed736db39604c73ea3e1bae0f279858a593c178bc5b8` →
  `41c7bfaf59a40d954254e63ac764032724564263cacd3ca1868d6f671a0ab0a3` and `git worktree list | wc
  -l` moved `9` → `15`. The six new entries are `.claude/worktrees/wf_29e57a6b-b41-{1..6}`,
  created 17:01–17:03 (five still `locked`), carrying commit `823ecf8` — *"feat: measure and
  update the always-read memory cost figure [IMPL-23]"*, authored 2026-08-19 17:03:14, which
  `git merge-base --is-ancestor 823ecf8 HEAD` reports is **not** an ancestor of HEAD. That is a
  concurrent Claude Code `Workflow` wave executing a **different** guide in isolated sibling
  worktrees; see `## Holistic audit` → `Regressions`. It touched no byte of the primary tree, and
  it is not the managed-probe route, whose two owners both closed out `path_absent: true,
  registration_absent: true`. This verification's own scratch (`.probe-specs/`) was removed and
  the tree left exactly as found.
- **Final post-join global audit:** `python3
  /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py audit --repo
  /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` → exit 0,
  `{"managed_registered_count": 0, "managed_path_count": 0, "allocated_bytes": 0,
  "logical_bytes": 0, "violations": [], "duplicate_owners": [], "private_object_stores": [],
  "registry_path_divergence": [], "common_directories": [], "rows": [],
  "unique_common_directory_count": 0}`. This also discharges the implementation report's
  `## Deviations from plan` item 5, which said no wave-global post-join audit had been recorded
  and that a verifier could run it: it is run, and it is zero.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 24 |
| ✅ Implemented | 23 (95.8%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 1 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 164 |
| DoD points met | 162 (98.8%) |
| Tests required | 24 cards, every one naming at least one test or probe obligation |
| Tests existing | 24 (100%) |
| Tests passing | 1167 / 1167 Python; 353 / 353 Node (357 declared, 4 skipped, 0 failed) |
| Branch coverage (changed files) | `references/finding_guard.py` 94%, `tools/*` 89%, `references/scratch_workspace.py` 84%, `references/review-cycle-phase-contract.py` 85% |
| Mutation score (changed files) | N/A — this toolkit runs revert probes; seven independently re-executed probes are below |
| New findings (holistic audit) | 2 |

## Completion score: 100%

Calculate: (implemented 23 * 1.0 + differently-but-accepted 1 * 1.0 + partial 0 * 0.5) / (24 - 0)
* 100. The single 🔀 (`IMPL-06`) achieves the card's goal by a predicate the card's own fourth
DoD bullet forced, and is counted as implemented for the score; its divergence is recorded in its
own section rather than hidden in the arithmetic.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-01` | verified | `tests/test_lightweight_contract.py:1595` `DocumentedTemplateTests.test_every_delivery_template_table_has_a_separator_row` sweeps `collect_templates()`, skips only on heading absence, and asserts a `swept` counter; `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 1167 tests`, `OK` |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-02` | verified | `PATH_COMPONENT_CEILING_BYTES = NAME_MAX_BYTES - EDITOR_SIBLING_BYTES` = 229 with the derivation in the comment above it; subject is pathspec-free `tracked_records()`; exemption is `tracked_paths_added_before(PATH_COMPONENT_BOUNDARY_COMMIT)`; `PROBE-V1` re-executed here → `match` |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-03` | verified | the card's own reading re-run at `b4ce402` → `broken_impl_verify_handoff_reddens_sweep= True gate_accepts_headingless_handoff= False`, both halves inverted from `False` / `True` |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-04` | verified | the card's own reading re-run → `15 1`, from `15 0`; `handoff_template_skills()` is derived through `ANY_FENCED_BLOCK`, floored at 15, with `assertEqual(len(blocks), 1, …)` per skill |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-05` | verified | the card's own reading re-run → `self_cited_counts= False` (was `True`); `reachable_reference_names()` is a worklist closure seeded from non-`references/` roots; `REFERENCE_CITATION_EXEMPTIONS` is `{}` |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-06` | verified | the card's own reading re-run → a named refusal replaces `''` and `docstring_defers_as_safe= False`; `PROBE-V6` re-executed here → `match` on both named tests. 🔀: the shipped predicate is tail-keyed, not the recommendation's literal strict superset — see the card's section |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-07` | verified | the card's own structural observable re-run → `test methods listing the whole tracked corpus themselves: 0` (was 5); clean re-profile `python3 -m unittest --durations 8 tests.test_finding_guard` → `Ran 231 tests in 127.771s`, `OK` |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-08` | verified | the card's own reading re-run → `('fenced', [<named refusal>], [], False)` and `('control', [], ['docs/audits/r.md#CR-10'], True)`; `PROBE-V7` re-executed here → `match` |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-09` | verified | the card's own reading re-run → `errors: [<namespace mismatch>] compared: Compared(visited=0, git_visible=3, discovered=3)`, was `[]` / `(3, 3)`; `python3 references/finding_guard.py check --root . --base HEAD` → `628 artifacts in scope, 628 Git-visible, 0 changed since the base` |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-10` | verified | the card's own reading re-run → `inline area bytes: 0 / area files: 5 / nothing-left-to-cut claim: False`; every one of the 139 non-blank lines of the pre-split block at `8847c121` is present verbatim in the five area files; `wc -c vault-review/SKILL.md` → `18484` |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-11` | verified | the card's own reading re-run → `[('Regenerate derived artifacts', ['CHROME_PATH', 'REFRESH_ALLOW_PACKAGE_SCRIPTS'])]` and `SKILL.md names the opt-in: True` |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-12` | verified | the card's own reading re-run → all four sub-claims inverted to `False`; all seven historical family-maximum figures still present in the rationale; `PerFileClaimInContextBudgetTests` derives its subject from every `families.*.rationale` |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-13` | verified | the card's own reading re-run → `defers: True` for all three documents and `pinned by a test: True`; `BUDGET_REGIONS` in `tests/test_version_consistency.py` with both mandated companions, and `read_budget_region` strips fenced blocks before matching |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-14` | verified | every discriminator re-derived live with `gh` by this verifier — see the card's section; `gh api "repos/:owner/:repo/actions/workflows/tests.yml/runs?per_page=40" --jq …` → `[0,40]` |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-15` | verified | the card's own reading re-run → both skills `full-suite mandate: False / names the derived subject set: True`; `wc -c` → `29969` (≤ 29,995) and `29902` (≤ 29,928); `python3 tools/skill_payload_budget.py` → rc 0 |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-16` | verified | the card's own reading re-run → `claude_mandates_rerun= False` (was `True`); `test_the_three_report_staging_copies_agree` reads the claim by marker out of `start-impl/SKILL.md` and guards non-degeneracy with `claim.count(",") > 1` |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-17` | verified | the card's own reading re-run → `refusal: "command-refused: …" escaped write: False ''`, was `'' / True / 'owned'`; `grep -c "shell=" tools/probe_runner.py` → `0`; `python3 -m unittest tests.test_probe_runner` → `Ran 94 tests`, `OK` |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-18` | verified | the card's reading, respelled to an admissible interpreter because `IMPL-17` landed first, → `[('P1','restore-failed', ('tree-left-mutated: …', 'mutation-failed: …')), ('P2','abandoned', ('run-abandoned: …',))]`, was `refused` / `green-control` |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-19` | verified | the card's own reading re-run → `scopes: 0 of which probe rows: 0`, was `1 / 1`; both floors still `4` and `1`; `PROBE-V5` re-executed here → `match` |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-20` | verified | the card's own reading re-run → `fenced rows: 0 / commented rows: 0`, was `1 / 1`; `PROBE-V4` re-executed here → `match` |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-21` | verified | the card's own reading re-run → `tests naming the class: ['tests/test_goal_loop_contract.py', 'tests/test_review_cycle_change_brief_contract.py']`, was the second alone; `_tracked_goal_condition_artifacts()` runs its own `git ls-files -z` and returns `None` with no work tree |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-22` | verified | the card's own reading re-run → `present wrong major -> AssertionError NODE_RUNTIME_WRONG_MAJOR`, was `SkipTest`; the whole-suite count on Node 22 is `Ran 1167 tests`, so no class-level skip is hiding tests |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-23` | verified | the card's own reading re-run → `authors: 13 rules stated: 4 delivery headroom: 34`, was `rules stated: 0` with the same 34 B — the addition was paid for by a trim, not a re-floor; `PROBE-V2` re-executed here → `match` |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-24` | verified | the card's own reading re-run → `says a verdict is a timestamped measurement: True file bytes: 29947`, was `False` at the identical byte count; `PROBE-V3` re-executed here → `match` |

Use exactly one row per guide card. Allowed outcomes: `verified`, `partial`, `failed`,
`not checked`, `blocked`. Detailed sections below explain the rows; they do not replace them.

## Verification chain

- Report under test: `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-impl-report-20260819-1630.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-verify-report-20260819-1707.md`
- Attempted set: `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07,IMPL-08,IMPL-09,IMPL-10,IMPL-11,IMPL-12,IMPL-13,IMPL-14,IMPL-15,IMPL-16,IMPL-17,IMPL-18,IMPL-19,IMPL-20,IMPL-21,IMPL-22,IMPL-23,IMPL-24}`
- Re-measured set: the whole attempted set. This is the first pass on this guide, so no previously
  verified card exists to fold over and no card abstains.
- Cumulative verified set: all 24 cards of the guide.

### Lineage validation, before any card was measured

Every gate the two-argument contract names was checked and passed:

- The implementation report is committed at `b4ce40273274fec7dd59b1f2b15bfc8631cce653`; its
  `Source guide` bullet and its `## Handoff` `Source:` both name
  `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md` exactly, and all 24
  `## Card results` refs belong to that guide.
- The five-value Goal tuple agrees byte-for-byte across the guide, the Goal doc and the
  implementation report: Goal doc `…-20260818-2235-goal.md`, First guide `…-20260818-2235.md`,
  Parent cycle `docs/impl-guides/review-cycle-delivery-20260818-2235.md`, floor `medium`, profile
  `default`.
- The attempted-card set is explicit, holds no duplicate, names no card outside the guide, and
  equals all 24 initial target cards — the first-pass requirement.
- It names `Previous verification-chain head: none`, and no verification report for this guide
  exists on disk.
- Git ancestry: `git merge-base --is-ancestor 8847c121ac2706509dbbdfe126057811151d4b02
  b4ce40273274fec7dd59b1f2b15bfc8631cce653` → 0. The implementation-report commit is a descendant
  of the guide commit. Path order, mtime and filename time were not used.
- `git diff --name-only 7badadc..HEAD | grep -cv '^docs/'` → `0`, so the result commit the report
  names still describes the code at HEAD; the four commits in between add `docs/` artifacts only.

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-V1` | `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-02` | `tests/test_lightweight_contract.py` — the ceiling guard's ancestry exemption | `over_ceiling_components(records, self.exempt_long_paths())` → `over_ceiling_components(records, set())` | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref b4ce40273274fec7dd59b1f2b15bfc8631cce653 --owner verifier:delivery-chain-live-20260819-1109 --spec .probe-specs/verifier-20260819-1109.json --max-live-owners 2 --max-managed-bytes 3000000000 --min-free-bytes 3000000000 --timeout 900 --json` | match | `test_no_tracked_path_component_exceeds_the_write_path_ceiling` (ran=6/6; baseline measured) |
| `PROBE-V2` | `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-23` | `references/review-lifecycle.md` — the whole-graph-count prohibition | `whole-graph count` → `whole-graph tally` (byte-neutral, so no budget assertion can move) | as `PROBE-V1` (one batch, same invocation) | match | `test_every_expected_effects_author_reaches_all_four_prohibitions` (ran=1/1; baseline measured) |
| `PROBE-V3` | `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-24` | `review-cycle/SKILL.md` — the re-confirmation obligation in termination element 1 | `re-confirm each open ref` → `re-examine each open ref` (byte-neutral) | as `PROBE-V1` | match | `test_the_triage_step_says_a_verdict_is_a_timestamped_measurement` (ran=1/1; baseline measured) |
| `PROBE-V4` | `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-20` | `tests/test_report_content_contract.py` — `declared_finding_rows`' line source | `lines = GUARD._visible_lines(text)` → `lines = text.splitlines()` | as `PROBE-V1` | match | `test_a_quoted_row_declares_no_identity_and_a_visible_one_still_does` (ran=3/3; baseline measured) |
| `PROBE-V5` | `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-19` | `tests/test_report_content_contract.py` — the `## Probe results` exclusion in `confirmation_claim_scopes` | `        if index in excluded:` → `        if False:` | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref b4ce40273274fec7dd59b1f2b15bfc8631cce653 --owner verifier:delivery-chain-live-20260819-1109-b2 --spec .probe-specs/verifier-b2-20260819-1109.json --max-live-owners 2 --max-managed-bytes 3000000000 --min-free-bytes 3000000000 --timeout 900 --json` | match | `test_a_probe_results_row_is_excluded_and_the_identical_row_elsewhere_is_not` (ran=1/1; baseline measured) |
| `PROBE-V6` | `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-06` | `references/finding_guard.py` — arm 3's live-name skip in `_swallowed_lifecycle` | `        if heading in live_names:` → `        if True:` | as `PROBE-V5` (one batch, same invocation) | match | `test_a_partly_swallowed_report_is_refused_and_names_the_loss`, `test_the_partial_swallow_refusal_also_fails_the_run` (ran=2/2; baseline measured) |
| `PROBE-V7` | `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-08` | `references/finding_guard.py` — arm 2's starved-heading branch in `_swallowed_lifecycle` | `    if len(starved) == len(live):` → `    if False:` | as `PROBE-V5` | match | `test_a_partly_swallowed_report_is_refused_and_names_the_loss`, `test_the_partial_swallow_refusal_also_fails_the_run` (ran=2/2; baseline inherited) |

Every `Reddened` cell above is this verification's own measured set difference against that same
invocation's baseline, not the implementation report's recorded set and not the spec's
`predicted_reddened_tests`. **Tree state for every row:** each probe ran in the managed detached
worktree at the pinned 40-character SHA `b4ce40273274fec7dd59b1f2b15bfc8631cce653`; the only
non-committed input was this verifier's own spec file, admitted as the declared spec and deleted
afterwards. Nothing was staged when these rows were measured — this report was written after them,
so staging it changes no row above.

**Why these seven and not a re-run of all twenty-eight.** The implementation report's
`## Deviations from plan` item 11 records that each workstream ran its own probes rather than
leaving them to the integrator, which is the opposite of what `references/review-lifecycle.md`
requires ("The author specifies; whoever integrates the round runs it"). That makes all 28
recorded probes author-run, so the non-vacuity evidence for every guard in this round rested on
the same agent that wrote it. These seven are the independent re-execution, chosen to cover the
round's largest behavioural change (`IMPL-06`/`IMPL-08`, the two new `_swallowed_lifecycle` arms),
the two mandatory-path documentation guards whose subjects are prose and therefore easiest to
ship inert (`IMPL-23`/`IMPL-24`), the one card whose author-run probe deviation 11 names by
workstream (`IMPL-19`, with `IMPL-20` beside it), and the new whole-tree ceiling guard
(`IMPL-02`). All seven matched.

---

## Per-card verification

### IMPL-1 — the delivery-chain separator sweep ✅

**Status:** implemented; the new derived assertion exists, is non-vacuous and is scoped as the DoD
requires.

**DoD checklist:**
- [x] New method on `DocumentedTemplateTests` over every block `collect_templates()` returns, skipping a (block, heading) pair only on heading absence — `tests/test_lightweight_contract.py:1595-1643`, the skip is `if not any(heading.match(line.strip()) for line in lines): continue`, derived, with no role names anywhere in it
- [x] Vacuity guard — a `swept` counter asserted truthy with the message "the subject set emptied and this assertion measures nothing"
- [x] No literal count of templates and no plural the set can outgrow
- [x] Non-vacuity probe through `tools/probe_runner.py` with a Python predicted name under `tests/` — recorded as `PROBE-A-01`, `match`
- [x] `tests.test_lightweight_contract` and `tests.test_skill_behaviour` green — both inside the whole-suite `Ran 1167 tests / OK`
- [x] `finding_guard.py check --root . --base HEAD` exits 0

**Tests:** Unit: ✅ the new method plus its vacuity assertion. Integration/E2E: N/A.

**Edge cases:**
- ✅ a block documenting a heading with no `|`-led header row under it fails rather than being skipped — the docstring names this as the reason the skip is heading-derived, and the code asserts `assertIsNotNone(found, …)`

**Architecture:** ✅ test-only; no `SKILL.md` and no mandatory invocation path moved.

**Notes:** the card's own "Reading at guide time" command does **not** invert, and cannot: its
second half measures `DocumentedReportTemplateTests.report_skills()`, which this card's DoD
deliberately leaves unchanged. I re-ran it — `delivery templates carrying an obligated table:
['verification-report'] / of those, swept by the separator predicate: []`, identical to the value
recorded at emission. The implementation report's evidence cell writes this as "Guide-time reading
flipped … `[]` → swept", which overstates what that command returns. The substance is delivered by
a different and correct route, which I read directly at `:1595`, so the card is `verified` — but a
reader taking that cell at face value and re-running the command would be misled.

---

### IMPL-2 — the tracked path-component ceiling ✅

**Status:** implemented; the guard, its derivation, its ancestry exemption and both directions of
non-vacuity are all present.

**DoD checklist:**
- [x] Named module constants with the derivation in a comment — `NAME_MAX_BYTES = 255`, `EDITOR_SIBLING_BYTES = 26`, `PATH_COMPONENT_CEILING_BYTES = NAME_MAX_BYTES - EDITOR_SIBLING_BYTES` (`tests/test_lightweight_contract.py:2167-2171`)
- [x] Subject is every tracked path as `-z` NUL records with `None`/`skipTest` and no `*.md` narrowing — `tracked_records()` in `tests/contract_support.py:140`, called with no pathspec
- [x] Exemption derived from Git ancestry against a recorded boundary, `paths_added_before` shape, asserted as a floor with the reason recorded — `tracked_paths_added_before(PATH_COMPONENT_BOUNDARY_COMMIT)` and `EXEMPT_LONG_COMPONENT_FLOOR = 2`
- [x] Non-vacuity proves the guard fires — an injected 230-byte component is asserted present in the report
- [x] No committed artifact renamed; `git diff --name-only 96ec015..HEAD` shows no rename under `docs/`
- [x] Failure message names the path, its byte length, the ceiling and the remedy (`Start the artifact from a short \`operator-findings\` stem …`)
- [x] `tests.test_lightweight_contract`, `finding_guard.py check`, `ruff check`, `mypy` all green

**Tests:** Unit: ✅ 2/2 (the sweep and its two-direction non-vacuity).

**Edge cases:**
- ✅ non-ASCII names — measured in bytes, not characters, with the reason in the docstring
- ✅ a staged-but-uncommitted artifact is *in* scope, because ancestry cannot exempt it

**Architecture:** ✅ test-only.

**Notes:** the recorded boundary is `8847c121ac2706509dbbdfe126057811151d4b02` — this guide's own
commit, which is the correct choice: everything this round and every later round writes is in
scope. `PROBE-V1`, re-executed by me, reddens the sweep by name when the exemption is removed.

---

### IMPL-3 — the active-artifact sweep reaches `impl-verify` ✅

**Status:** implemented; both halves of the finding invert.

**DoD checklist:**
- [x] `test_every_materialized_report_template_is_an_active_artifact` iterates `report_template_skills()`; the existing `assertGreaterEqual(len(emitters), 10)` floors stay floors
- [x] `impl-verify`'s template materializes at its own fixture path; the other emitters keep theirs
- [x] `handoff_fields` derives its field set through `GUARD._parse_handoff(GUARD._visible_lines(...))` — measured: a `**Handoff**` heading now reports fewer than five fields
- [x] `test_the_handoff_gate_reads_what_the_graph_reads` keeps an assertion that can still fail — replaced by the per-separator `artifact.active` verdict plus `_naive_handoff_fields` as an independent second reader that must *accept* shapes the gate now refuses (`:1769-1814`), and the replacement is named in the implementation report
- [x] Recorded revert probe with a control — `PROBE-A-03` and `PROBE-A-03-control`, both `match`
- [x] `tests.test_lightweight_contract` green; `skill_payload_budget.py` rc 0

**Tests:** Unit: ✅ the widened sweep, the gate-vs-graph verdict test and the naive-reader control.

**Edge cases:**
- ✅ U+2028-joined Handoff bullets — the separator subTests keep the case that caught v12 `IV-01`, with a real-newline control proving the empty answers come from the separator and not from a fixture that never parses

**Architecture:** ✅ test-only.

---

### IMPL-4 — the Handoff-bearing template set ✅

**Status:** implemented as route B, a second derived subject set rather than a widening.

**DoD checklist:**
- [x] One derived subject set — `handoff_template_skills()` over `handoff_template_blocks()`, which keys on the `## Handoff` line inside `ANY_FENCED_BLOCK`; measured live at 15, `merge-reviews` and `open-threads` among them
- [x] Swept with `handoff_fields(fill(block)) == GUARD.HANDOFF_FIELDS`, the same `_visible_lines`-stripped reader
- [x] The extractor keys on the `## Handoff` line, not `findings_emitters()[skill]`, and keeps `assertEqual(len(blocks), 1, …)`
- [x] A floor `assertGreaterEqual(len(skills), 15, …)` with the recorded rationale
- [x] `report_template_skills()`, `TEMPLATE_SKILLS`, `DELIVERY_TEMPLATE_SKILLS` and `report_skills()` byte-unchanged — `git diff 96ec015..HEAD` touches only comments near them
- [x] Non-vacuity probe deleting a Handoff field line from `open-threads/SKILL.md` — `PROBE-A-04`, `match`, naming the new assertion
- [x] Both named modules green; `skill_payload_budget.py` green

**Tests:** Unit: ✅.

**Notes:** two derived invariants replace naming the pair by hand — `set(TEMPLATE_SKILLS) ⊆
set(skills)` and `len(skills) > len(TEMPLATE_SKILLS)` — so neither `merge-reviews` nor
`open-threads` is spelled anywhere in the assertion.

---

### IMPL-5 — reference reachability is a closure ✅

**Status:** implemented; the self-citation hole closes and the mutual-pair hole closes with it.

**DoD checklist:**
- [x] `cited_reference_names` drops a reference's own filename when the citing path is under `references/` — measured: `self_cited_counts` inverts `True` → `False`
- [x] Reachability is transitive from non-`references/` roots — `reachable_reference_names()` is a worklist closure, and its docstring records why roots-only would be the wrong repair in the other direction
- [x] Two fixture assertions the old test could not fail on — `test_a_self_citing_reference_cluster_is_reported_uncited` covers the single self-citing reference and the mutually-citing pair with no root entry point
- [x] `REFERENCE_CITATION_EXEMPTIONS` stays `{}`
- [x] No literal count of references or of active instruction files enters an assertion
- [x] `tests.test_lightweight_contract` green; all references on disk still reported cited

**Tests:** Unit: ✅ 2 new fixtures plus the live sweep.

**Notes:** the card's reading returns `mutual_pair_counts= True` at HEAD, unchanged, and that is
correct rather than a miss: that half of the reading calls `cited_reference_names` directly, which
is the seed function, while the mutual pair is defeated one level up by the closure's root-only
seeding. The in-repository fixture assertion is what actually measures it, and it exists.

---

### IMPL-6 — the partial swallow is refused 🔀

**Status:** implemented; the goal is achieved by a predicate that deliberately differs from the
recommendation's literal words, for a reason the card's own fourth DoD bullet forces.

**DoD checklist:**
- [x] `_swallowed_lifecycle` refuses the partial swallow, naming the missing heading, the surviving ones and the opener line — re-measured live: *"## Expected effects sits inside the fence opened on line 7 by '```text' and nothing live follows it, so that section is gone while ## Findings, ## Handoff still reads as live"*
- [x] The refusal takes the same unconditional channel and reaches the exit code — `test_the_partial_swallow_refusal_also_fails_the_run` drives all four fixtures through `run_guard(root, "check")` and asserts `returncode == 1`, including the **active** `EFFECTS_SWALLOWED`
- [x] Three fixtures beside the whole-swallow one — `EFFECTS_SWALLOWED`, `HANDOFF_SWALLOWED`, `SECTION_BODY_SWALLOWED`, plus `TABLE_ONLY_SWALLOWED`; the quoted-template negative control is retained
- [x] `test_no_tracked_lifecycle_artifact_in_this_repository_is_refused` green, `references/review-lifecycle.md` not in the refused set — whole suite `OK`
- [x] `references/review-lifecycle.md` not edited by this card (it is edited by `IMPL-23`, a different card in a different workstream)
- [x] Every docstring sentence claiming an absent mitigation is gone — measured: `"out of scope on purpose" in doc` → `False`, `"Such a document stays active" in doc` → `False`
- [ ] Cite `…-1301.md#IV-04` as an additional `**Source:**` — **NOT DONE**, and it cannot be: the guide is a committed immutable artifact. `IV-04` is separately carded as `IMPL-08` in the same guide, so the two do close together, which is what the bullet was for
- [x] `coverage --include='references/finding_guard.py' --fail-under=91` → 94%; `finding_guard.py check` clean

**Tests:** Unit: ✅ 4 fixtures × 2 assertions. Integration: ✅ the CLI exit-code assertion.

**Edge cases:**
- ✅ a fence-quoted template beside live content stays silent
- ✅ `references/review-lifecycle.md`'s own quoted `## Card results` / `## Card verification` do not trigger a refusal

**Architecture:** ✅ guard and its tests only.

**Notes — the 🔀.** The DoD's first bullet asks for a strict-superset predicate; the shipped arm
keys on the surviving tail instead. That is not a shortcut: the guide's own risk section measured
that the literal predicate newly refuses exactly one tracked file, `references/review-lifecycle.md`,
and the fourth DoD bullet forbids exactly that. The implementation report records five candidate
predicates measured before code was written. Everything the first bullet asks the *message* to name
is named. `PROBE-V6`, re-executed by me at `b4ce402`, reddens both named tests when the arm is
neutralised, so the arm is load-bearing rather than decorative.

---

### IMPL-7 — the corpus is derived once per process ✅

**Status:** implemented; the card's structural observable is at zero and the module is
measurably faster with more tests.

**DoD checklist:**
- [x] A before/after profile from `python3 -m unittest --durations 30 tests.test_finding_guard` is recorded in the implementation report, naming costs rather than an impression
- [x] Listing, reads and per-file parses derived once behind cached module-level helpers — `@functools.cache` on `tracked_markdown_paths()` and `tracked_markdown_reads()`; the card's observable count is `0`
- [x] `test_both_parsers_read_every_tracked_document_identically` still compares two parsers: `tracked_markdown_reads` **raises** while `_BLOCK_ONLY` is patched (`:89-91`), so the shared corpus cannot serve the patched half, and the `_BLOCK_ONLY`-swap self-check survives
- [x] Every floor unchanged — `>400` paths (four sites), `>50_000` shown lines, `>1_000` quoted lines, the refused-`SKILL.md` pin
- [x] Green with a test count no lower than 225 — `Ran 231 tests`, `OK`
- [x] `coverage --include='references/finding_guard.py' --fail-under=91` → 94%
- [x] A revert probe on the shared helper with its reddened set recorded — `PROBE-B07`, `match`, five sweeps named

**Tests:** Unit: ✅ 231.

**Notes — my own clean re-profile.** `python3 -m unittest --durations 8 tests.test_finding_guard`
→ `Ran 231 tests in 127.771s`, `OK`, against the guide's measured 198.326 s for 225 tests at
HEAD before the round. The four remaining whole-corpus sweeps now total 51.5 s (22.414 + 10.554 +
9.522 + 9.046) against the 114.98 s the guide measured across five, and
`test_no_tracked_lifecycle_artifact_in_this_repository_is_refused` has left the slowest-eight list
entirely. My seconds differ from the implementation report's `132.118 s → 77.730 s` because the
host and load differ; that is exactly why the card's stated observable is the structural count,
and the structural count is 0.

---

### IMPL-8 — a live heading whose whole section is quoted is refused ✅

**Status:** implemented; the measured shape now refuses and the control still passes.

**DoD checklist:**
- [x] `_swallowed_lifecycle` refuses the measured shape on the unconditional `errors.append` channel, not `artifact.errors` — re-measured live, `('fenced', [<named refusal>], [], False)`
- [x] The message names the file, the swallowed heading and the 1-based opener line
- [x] The paired negative stays silent — `('control', [], ['docs/audits/r.md#CR-10'], True)`
- [x] `test_no_tracked_lifecycle_artifact_in_this_repository_is_refused` still green
- [x] The false "Such a document stays active …" mitigation is gone from the docstring
- [x] `tests.test_finding_guard` green; `finding_guard.py check` passes over this repository's tracked Markdown

**Tests:** Unit: ✅, and the `TABLE_ONLY_SWALLOWED` fixture is what makes arm 2 non-inert.

**Notes:** the implementation report's clearest self-caught defect is here — `PROBE-B08` returned a
true `mismatch` first, because the other three fixtures were all being caught by arm 3, and the
repair was the fixture rather than the code. I re-executed the equivalent probe (`PROBE-V7`)
against arm 2 at `b4ce402`: `match`, both tests. Arm 2 is live, not inert.

---

### IMPL-9 — one number split into three ✅

**Status:** implemented; the success line no longer claims a comparison it did not perform.

**DoD checklist:**
- [x] `guard_changes` records visited, Git-visible and discovered separately — `Compared(visited=…, git_visible=…, discovered=…)`
- [x] The clean-tree success line prints a visited count of 0 beside the in-scope count and the retired wording is gone — live: `finding guard: ok (670 findings, 473 cards, 154 open); 628 artifacts in scope, 628 Git-visible, 0 changed since the base`
- [x] The card's observable moves — with `_under_root` neutralised, `guard_changes` returns a namespace error instead of `[]`, and `compared` is `Compared(visited=0, git_visible=3, discovered=3)`
- [x] The ignored-artifacts refusals and `PARTIAL_REACH_CAUSES` are kept — whole suite `OK`
- [x] All five committed assertions on the old wording updated in the same commit; `grep -rn "artifacts against the base" tests/ references/` now names only three sites, all inside `references/finding_guard.py`'s own commentary describing the retirement, all touched by this round
- [x] `Analysis.compared`'s annotation and its `main()` consumer changed together; `mypy` → `Success: no issues found in 7 source files`
- [x] Subdirectory-root and work-tree-root runs still byte-identical — the equality assertion is green in the suite
- [x] A new test asserts the namespace-mismatch state is not reportable as success, with a recorded revert probe (`PROBE-B09`, `match`)
- [x] `tests.test_finding_guard tests.test_foreign_repo_gate` green; coverage floor holds

**Tests:** Unit: ✅. Integration: ✅ (the foreign-repo gate).

---

### IMPL-10 — vault-review's areas move to `references/` ✅

**Status:** implemented; the split is verbatim, the exemption is gone, and the family is derived.

**DoD checklist:**
- [x] Five `references/vault-review-areas-*.md` files with the three-part preamble, content moved verbatim — I checked this rather than took it: all 139 non-blank lines of the `### A. Structure … ## EXECUTION STRATEGY` block at `8847c121` are present in the five files, 0 absent, all 7 area headings present
- [x] The inline block is gone — the card's reading returns `inline area bytes: 0 / area files: 5`
- [x] `wc -c vault-review/SKILL.md` → `18484`, under 30,000; the `vault-review` key is deleted from `TARGET_EXEMPTIONS`, leaving `['design-prototype']`; `skill_payload_budget.py` exits 0 and prints exactly one `exempt over target:` line
- [x] `ReviewAreaInlineFamilyExclusionTests` deleted — `grep -c` → `0`; `review_area_families()` → `['conversion', 'legal', 'ux', 'vault']`, derived
- [x] `tests/test_skill_payload_budget.py` no longer references `"vault-review"` at any site — `grep -c` → `0`; the per-entry pairing is preserved with a synthetic entry
- [x] The `memory` family records a fresh `measured_max_bytes` (67,636) and a new `ceiling_bytes` computed by the fixture's own `headroom_rule` (67,636 × 1.10 = 74,399.6 → 75,000), with the reason written into `latest_remeasurement_rationale`
- [x] `ContextBudgetTests` green — inside the whole-suite `OK`, which includes `test_the_recorded_family_maximum_matches_a_live_remeasure`
- [x] AGENTS.md's exemption claim is aligned rather than left disagreeing — done by `IMPL-13`; all three documents now defer to `TARGET_EXEMPTIONS`
- [x] Both language gate blocks run — both are green whole in this report

**Tests:** Unit: ✅ including the derived `family='vault'` subTests.

**Notes:** the re-floor is DoD-sanctioned rather than a shortcut, and the rationale states the
arithmetic. The 12,023 B of checklist nets to zero because the area files are on the mandatory
path, exactly as they are for ux, conversion and legal; the +2,264 B is the split's own preamble
overhead.

---

### IMPL-11 — the refresh workflow declares its opt-in ✅

**Status:** implemented; the workflow, the skill and the paired contract fact all move together.

**DoD checklist:**
- [x] `REFRESH_ALLOW_PACKAGE_SCRIPTS: '1'` in the `Regenerate derived artifacts` step's `env:` with a comment naming the prototype's own CI as the granting operator — `design-prototype/templates/prototype-refresh.yml:69`
- [x] PHASE 9 states the opt-in — `design-prototype/SKILL.md:416`; none of the pinned `phase_nine` strings moved (the three phase-scoped suites are green)
- [x] A fourth paired fact in `test_refresh_workflow_and_skill_documentation_describe_the_same_architecture` — read structurally off the parsed template (`:571`) and textually off `normalized(self.phase_nine)` (`:577`)
- [x] `TARGET_EXEMPTIONS["design-prototype"]`'s leading figure re-measured — `43,942 B`, matching `wc -c design-prototype/SKILL.md` → `43942`; `skill_payload_budget.py` rc 0
- [x] The `design` family records the re-measured maximum byte-exactly (51,221) and moves the ceiling per `headroom_rule` (51,221 × 1.10 = 56,343.1 → 57,000) with the reason in the family rationale
- [x] All four named modules green
- [x] The observable prints the env key and `True`

**Tests:** Unit: ✅ 19/19 in the stakeholder-loop contract; Node contract suites green.

**Notes:** the `design` rationale is honest about why a re-floor beat a trim here — it records that
the previous 51,000 ceiling is what `headroom_rule` yields for a 46,363 B maximum, so the "7 B of
headroom" was a stale ceiling several rounds behind, not a measured decision.

---

### IMPL-12 — the fixture stops restating a per-file budget ✅

**Status:** implemented; both stale sentences are gone and a derived guard prevents the next one.

**DoD checklist:**
- [x] `families.memory.rationale` carries no present-tense per-file claim — all four sub-claims of the card's reading invert to `False`
- [x] The family-ceiling history is untouched — all seven recorded figures (55,046 / 57,531 / 57,541 / 57,865 / 59,382 / 60,214 / 60,292) are still present and the rationale is non-empty
- [x] A new test derives its subject from every `families.*.rationale`, not a hardcoded `memory`, and is proved non-vacuous against the **live** strings — `PerFileClaimInContextBudgetTests` with `test_the_subject_set_is_derived_and_non_empty`, `test_no_family_rationale_restates_the_per_file_budget` and `test_re_inserting_the_measured_claims_reddens_the_real_check`
- [x] `tests.test_skill_behaviour tests.test_skill_payload_budget` green
- [ ] `skill_payload_budget.py` still prints `vault-review 30264 B exempt-over-target` — **NOT MET, and unsatisfiable**: `IMPL-10` in the same guide deletes that exemption, so the line now reads `vault-review 18484 B ok`. `EXIT=0` holds and this card changed no exemption, which is the bullet's actual intent

**Tests:** Unit: ✅ 3 new.

**Notes:** the DoD also names `families.memory.rationale` alone while the fix additionally touched
`families.experience.rationale`. That is required rather than scope creep — the same bullet demands
the guard derive its subject from *every* rationale, and the experience one carried the same class
of claim. Both divergences are reported in the implementation report rather than worked around,
which is the right handling of a guide that contradicts itself between two of its own cards.

---

### IMPL-13 — the gate documents defer, and a test pins it ✅

**Status:** implemented; all three documents agree and the next drift is a red suite.

**DoD checklist:**
- [x] AGENTS.md's `## Quality gates` region states no count and names `TARGET_EXEMPTIONS` — the card's reading returns `defers: True` for CLAUDE.md, AGENTS.md and README.md
- [x] A new test derives its subject from `TARGET_EXEMPTIONS` and asserts per gate doc — `test_every_gate_document_budget_region_is_current` with `self.assertTrue(exemptions, "no exemption entry; the sweep is vacuous")`
- [x] The region is read with `section_body`, not a whole-file search — `read_budget_region` composes `FENCED_BLOCK.sub("", section_body(text, BUDGET_REGIONS[document]))`
- [x] A paired non-vacuity companion — `test_a_live_entry_missing_from_one_documents_budget_region_is_detected`
- [x] A second companion proving region scoping is load-bearing — `test_an_entry_named_only_outside_the_budget_region_is_not_credited`
- [x] `tests.test_version_consistency tests.test_skill_payload_budget` green; `skill_payload_budget.py` exits 0
- [x] The observable prints `defers: True` for all three and `pinned by a test: True`

**Tests:** Unit: ✅ 3 (the sweep and both companions).

**Notes:** the round's second self-caught defect lives here. `PROBE-C4b` first returned `mismatch`
because `read_budget_region` matched `design-prototype` inside the gate fence's `cd
design-prototype/tools`, so every document satisfied the check incidentally. `39ebfb2` strips fenced
blocks first. That is the probe doing its job, and it is why a green control alone (`PROBE-C4a`)
would have been insufficient evidence.

---

### IMPL-14 — the CI root cause is re-derived, not inherited ✅

**Status:** implemented; every claim the bullet makes I reproduced myself with the same token.

**DoD checklist:**
- [x] Billing is named as a still-unconfirmed hypothesis, not the cause — `CLAUDE.md:381-382`, "**Actions billing on this private repo is a still-unconfirmed hypothesis, not a measured cause.**"
- [x] The reachable discriminators are recorded — and re-derived here: `gh api repos/:owner/:repo/actions/permissions` → `{"enabled":true,"allowed_actions":"all","sha_pinning_required":false}`; `gh api repos/:owner/:repo/actions/workflows/tests.yml --jq '{name,state,path}'` → `{"name":".github/workflows/tests.yml","path":".github/workflows/tests.yml","state":"active"}`; newest run → `{"conclusion":"failure","created_at":"2026-08-19T13:30:50Z","updated_at":"2026-08-19T13:30:50Z"}`, `created_at == updated_at`
- [x] It records that the workflow record's `name` is its own path while the file declares `name: tests` — `head -3 .github/workflows/tests.yml` → `name: tests`, against the API's `.github/workflows/tests.yml`
- [x] It names the blocked confirmation verbatim — re-run here: `gh api /users/mkoslacz/settings/billing/actions` → `404 Not Found` plus `This API operation needs the "user" scope. To request it, run: gh auth refresh -h github.com -s user`
- [x] It carries the workflow-scoped re-read command and says why the whole-account form is wrong — re-run here: `[0,40]`
- [x] The operational instruction survives — "**Green local gates therefore do not imply green CI**; run the documented block locally before trusting a merge"
- [x] No committed report edited; `git diff --stat 96ec015..HEAD -- .github/workflows/tests.yml` is empty
- [x] The three named modules green with the change staged; `finding_guard.py check` green

**Tests:** N/A by design — the card is a documentation repair whose subject is a host fact no
repository change can move; the guard that *can* be written (the claimed-dispositions parser) is
unaffected and green.

**Notes:** this is the card I was most inclined to distrust, because a documentation bullet is easy
to write and hard to check. Every one of its factual claims reproduced on the first attempt.

---

### IMPL-15 — the staged re-run shrinks to a derived subject set ✅

**Status:** implemented in both skills and in CLAUDE.md, inside the byte ceilings.

**DoD checklist:**
- [x] Both skills replace the full-suite mandate with the derived one naming `grep -l tracked_markdown_records tests/*.py`, and state that `tests/contract_support.py` is excluded because `unittest discover` cannot collect it — `start-impl/SKILL.md:481-485`
- [x] The staged-state rule and the unstage-and-re-run path both survive in both files
- [x] `wc -c start-impl/SKILL.md` → `29969` (≤ 29,995) and `wc -c impl-verify/SKILL.md` → `29902` (≤ 29,928) — net-shrinking in each
- [x] `skill_payload_budget.py` rc 0 with neither skill over target
- [x] The two pinning tests updated and still pinning two sentences per skill
- [x] CLAUDE.md's convention bullet updated to the same rule — `CLAUDE.md:211-218`
- [x] All three named modules green

**Tests:** Unit: ✅ (`test_start_impl_stages_its_own_report_before_re_running_gates` and its verifier twin, plus the new agreement test).

**Notes:** the card explicitly told its author not to restate the source report's `597 tests / 291
s`, which does not reproduce. The implementation report re-derived it and recorded 202, which is
what the Boundary's own command yields. That is the card's own instruction being followed rather
than a figure being copied.

---

### IMPL-16 — the three staging copies are pinned to each other ✅

**Status:** implemented; the stale attribution is gone and a derived agreement replaces it.

**DoD checklist:**
- [x] The stale string is gone — `re-run the full test suite with it staged` appears nowhere in CLAUDE.md (`claude_mandates_rerun= False`)
- [x] The bullet no longer attributes to the two skills a sentence neither carries; it now quotes what they actually say
- [x] The class-level generalization is kept — `tracked_markdown_records()` reads `git ls-files`, and `REPORT_ROLE_NAME` matching both report kinds both survive in the bullet
- [x] A derived agreement test reads the claim by a named marker out of one `SKILL.md` and requires it whitespace-collapsed in the other and in CLAUDE.md, with a non-degeneracy guard — `test_the_three_report_staging_copies_agree`, `assertGreater(claim.count(","), 1, …)`; no literal copy of the sentence is in the test
- [x] Non-inert revert probes run per copy — `PROBE-D-IMPL15` and `PROBE-D-IMPL16`, both `match`, each naming the agreement test
- [x] `tests.test_runtime_execution_contract` green (77, up from 76); `skill_payload_budget.py` unchanged for CLAUDE.md, which is on no invocation path

**Tests:** Unit: ✅ 1 new.

**Notes:** the card's literal DoD phrase ("states the shipped rule — one full-suite run") was
authored before `IMPL-15`, in the same workstream, replaced that rule. The durable deliverable — the
derived agreement the Recommendation itself proposed — is built, and the stale-string half is
satisfied. Deviation 7 in the implementation report names this correctly rather than pretending the
phrase was honoured.

---

### IMPL-17 — the probe runner no longer starts a shell ✅

**Status:** implemented; the escape the finding measured is closed at the validation boundary.

**DoD checklist:**
- [x] The command no longer reaches a shell — `grep -c "shell=" tools/probe_runner.py` → `0`; the child is started from an argv list
- [x] A named refusal code emitted and enumerated in the module docstring — `command-refused:` at the docstring (`:64`, `:80`) and at four emission sites (`:629`, `:641`, `:652`, `:658`); `RefusalVocabularyTests` is green in the suite
- [x] The refusal is reachable from validation, not only execution — `command_refusal(probe.command)` is the **first** check inside `validate_probe_content`, with the comment recording that `--validate-only` must reach it before a snapshot is taken
- [x] Every command the suite drives is admissible or updated; no test deleted — `Ran 94 tests`, `OK`, against 83 before
- [x] The process-group kill path is preserved with its rationale restated — `start_new_session=True` retained at `:1517`; `MutationWindowTests`, `SignalledRunTests`, `SignalDuringCloseTests`, `AbandonedRunTests` all green
- [x] `&&` is the one named reviewed exception, with its measurement in the docstring, sequenced by the runner under one shared deadline rather than by `sh`
- [x] A revert probe run through the runner with its reddened set recorded — `PROBE-E1`/`PROBE-E2`, both `match`
- [x] `coverage --include='tools/*' --fail-under=83` → 89%; `ruff check` and `mypy` clean

**Tests:** Unit: ✅ 94.

**Security:** ✅ this is the round's one real security fix. I re-ran the finding's own reproduction:
`_run("echo owned > <tmp>/escaped.txt ; echo ran", Path("."))` now returns `command-refused: …
carries the shell operator '>'` and `escaped write: False`, where it previously wrote a file outside
the root with no refusal. `ALLOWED_COMMAND_NAMES` is `{python, node, npm, npx, pytest}`, documented
as reviewed rather than derived, with the privilege consequence stated.

---

### IMPL-18 — every exit from the mutation window reads the tree back ✅

**Status:** implemented; a refusal can no longer claim a tree nothing looked at.

**DoD checklist:**
- [x] Every exit passes through the same read-back, and the in-window reason is carried **alongside** `tree-left-mutated:` rather than replacing it — re-measured by me: P1's `reasons` tuple holds both `tree-left-mutated: working tree left mutated at …` and `mutation-failed: …`
- [x] A new fixture destroys the target's directory during the **baseline** run — `DESTROYS_ITS_DIRECTORY_ON_THE_BASELINE`, with `DESTROYS_ITS_DIRECTORY_BEFORE_COLLECTING` beside it
- [x] `AbandonedRunTests` asserts P1 `restore-failed`, the row naming the resolved path, P2 `abandoned` and P2's command never run — `test_a_baseline_that_destroys_the_tree_is_read_back_and_abandons_the_rest`
- [x] No refusal claims `carries no probe mutation` or `was restored byte-for-byte` unconfirmed — `test_a_refusal_never_claims_a_tree_nothing_read_back`
- [x] `restore_verified` stays `False` for `payload-inert:` and `mutation-failed:` even on a clean read-back — the inherited-baseline test is green
- [x] `tests.test_probe_runner` green; `coverage --include='tools/*'` → 89%
- [x] No new reason code minted — `_left_mutated`'s existing `tree-left-mutated:` is reused, so `RefusalVocabularyTests` stays balanced

**Tests:** Unit: ✅.

**Notes — the card's own reading is no longer executable as written**, because `IMPL-17` landed in
the same workstream: `sh boom.sh` is now `command-refused`. Deviation 10 records this and says a
verifier must respell it. I did, using `python3` as the interpreter, and the reproduction inverts
exactly as claimed: `[('P1','refused','mutation-failed: '), ('P2','green-control','')]` becomes
`[('P1','restore-failed', …), ('P2','abandoned', …)]` with `target gone: True`. Naming that
respelling requirement rather than quietly leaving a dead command was the right call.

---

### IMPL-19 — probe rows leave the confirmation-claim scope ✅

**Status:** implemented; the exclusion is derived from the existing heading constant and is scoped.

**DoD checklist:**
- [x] `confirmation_claim_scopes` excludes lines inside a `## Probe results` section, with the span derived by importing `PROBE_RESULTS_HEADING`/`probe_table` rather than a second local parser
- [x] The observable returns `scopes: 0` for the `…-2350.md` report — re-run here, `scopes: 0 of which probe rows: 0`
- [x] `POST_RULE_CONFIRMATION_FLOOR` (1) and `PRE_RULE_CONFIRMATION_SCOPE_FLOOR` (4) unchanged — both read directly at `:1229-1230`
- [x] A non-vacuity assertion proving the exclusion is scoped, not blanket — `test_a_probe_results_row_is_excluded_and_the_identical_row_elsewhere_is_not`
- [x] `tests.test_report_content_contract tests.test_runtime_execution_contract` green
- [x] A revert probe run by someone other than the author — this is the one deviation 11 leaves open, and I closed it: `PROBE-V5`, `match`

**Tests:** Unit: ✅ 1 new.

---

### IMPL-20 — identity is read from reader-visible text ✅

**Status:** implemented; both halves of the observable read zero.

**DoD checklist:**
- [x] The module gains `from tests.support import load_guard` and a module-level `GUARD = load_guard("report_content_contract")` — `:32`, `:46`
- [x] `declared_finding_rows` derives its lines from `GUARD._visible_lines(text)`; no second stripper and no pre-split list handed to the guard
- [x] Both numbers read `0` — re-run: `fenced rows: 0 / commented rows: 0`
- [x] `assert_finding_identified_uniquely`'s two-sided `exactly one` assertion unchanged
- [x] New assertions on `WaiverFindingReferenceShapeTests` built in memory: fenced, HTML-comment, and a plain-visible control that must still return exactly one row
- [x] All four real waivers resolve; `NamedModelInReportsTests` reports no UNMATCHED — the whole suite is `OK`
- [x] `tests.test_finding_guard tests.test_lightweight_contract tests.test_skill_behaviour` green

**Tests:** Unit: ✅.

**Notes:** `PROBE-V4`, re-executed here, reddens the control test by name when the line source is
reverted to `text.splitlines()`, so the change is measured rather than merely plausible.

---

### IMPL-21 — emitted goal-condition artifacts are measured ✅

**Status:** implemented; the derived subject set exists and the bound is asserted over it.

**DoD checklist:**
- [x] A module-level helper derives the tracked emitted artifacts by its own `git ls-files -z` against a compiled pattern, returns `None` with no work tree, and carries the docstring — `_tracked_goal_condition_artifacts()` at `:705`
- [x] A test asserts every artifact is under `GOAL_CONDITION_CHAR_BOUND`, naming the offending path and its character count on failure — `test_tracked_goal_condition_artifacts_stay_under_the_bound` at `:803`
- [x] The subject set is asserted non-empty, and the assertion is over the derived set with no hardcoded artifact count
- [x] A control case in the same class built entirely in memory from a padded copy
- [x] `test_the_char_bound_has_exactly_one_home` still green
- [x] `tests.test_goal_loop_contract` green; the observable now lists `tests/test_goal_loop_contract.py` — re-run here, it does
- [x] A revert probe deleting the new assertion, with its reddened set recorded — `PROBE-G21`, a declared `green-control` with `ran=19/19` on both sides

**Tests:** Unit: ✅ 2 (the sweep and the in-memory control).

**Notes:** `PROBE-G21` is correctly a declared green control rather than a failed probe. The
implementation report's reasoning holds: `grep -rl 'goal-condition' tests/` returned zero before
this card, so nothing else measured an emitted artifact's length, and a `ran=19/19` on both sides
proves the mutation was non-inert and collection did not shrink. Deleting the method instead would
have tripped the runner's `collection-shrunk:` refusal and measured nothing.

---

### IMPL-22 — a wrong-major Node fails rather than skips ✅

**Status:** implemented; the silent class-level skip is gone.

**DoD checklist:**
- [x] `resolve_node_22` raises `AssertionError` naming `NODE_RUNTIME_WRONG_MAJOR` and the resolved major — re-run: `present wrong major -> AssertionError NODE_RUNTIME_WRONG_MAJOR`
- [x] The `NODE_RUNTIME_ABSENT` branch still raises `unittest.SkipTest`
- [x] The docstrings no longer name the CI pin as the mitigation and no longer say the resolver skips but never fails — `grep -n "CI pin\|never fails" tests/node_runtime.py` returns nothing
- [x] `test_skips_off_major_22_naming_the_resolved_major` rewritten and renamed — now `test_fails_off_major_22_naming_the_resolved_major`
- [x] `test_a_real_node_on_path_resolves_or_skips_but_never_raises_outright` rewritten to admit the third outcome — now `test_a_real_node_on_path_resolves_skips_or_fails_but_never_an_unrelated_exception`
- [x] `test_skips_when_node_is_absent` and `WorkflowNodePinTests` unchanged and green
- [x] The three named modules green on Node 22 with 0 skips in the product module — my whole-suite run on `/usr/local/opt/node@22/bin` reports `Ran 1167 tests`, `OK`, which is the count that only appears when the product module is not class-skipped
- [x] The implementation report states the host-dependence consequence of the gate block's first command

**Tests:** Unit: ✅; the revert probe `PROBE-H1` is `match`.

**Notes:** this card makes the documented gate block's first command host-dependent by design, and
that is exactly what caught my attention as a verifier: the test count is now the signal that the
right Node was selected. Deviation 12 (the sandbox refusing the combined `PATH=… python3 -m unittest
mod1 mod2 mod3` form, so the three modules were run separately) covers the same subjects and is a
host limitation rather than a gap.

---

### IMPL-23 — the four observable prohibitions reach their authors ✅

**Status:** implemented, paid for by a trim rather than a re-floor, and pinned by a derived test.

**DoD checklist:**
- [x] `references/review-lifecycle.md` states all four prohibitions with a one-clause reason each — read from disk at `:218-223`
- [x] Paid for by a trim measured against `delivery` — `96000 - invocation_bytes("review-cycle")` is **34** B, byte-identical to the pre-round figure, so nothing was spent and no ceiling was recorded
- [x] It states what an observable may **not** be, restates no part of the contract the file already owns, and is not a list of accepted shapes
- [x] A contract test asserts every `## Expected effects` author reaches the four rules on its mandatory path, with both sets derived — `test_every_expected_effects_author_reaches_all_four_prohibitions` derives the authors from `skill_texts()` and the reachability from `invocation_text(skill)`, floored at 13 rather than equated
- [x] A revert probe removing one prohibition, confirming the test names which one is missing — `PROBE-A-23` (`match`), and `PROBE-V2` re-executed here (`match`)
- [x] `tests.test_lightweight_contract tests.test_skill_behaviour` green; `skill_payload_budget.py` rc 0

**Tests:** Unit: ✅ 1 new, with per-skill and per-rule `subTest`s.

**Notes:** the guide carried an explicit correction to its own source report here — the binding
family is `delivery` at 34 B, not `review` at 3,337 B. I re-ran the reading: `delivery headroom:
34`. The card paid for its 515 B with a 515 B trim in the same file and left every family maximum
byte-identical, which is the fifth consecutive time this cycle chose a trim over a re-floor on a
mandatory-path file.

---

### IMPL-24 — a triage verdict carries its timestamp ✅

**Status:** implemented, ordered after `IMPL-23`, at the identical byte count.

**DoD checklist:**
- [x] `review-cycle/SKILL.md` states it on its triage path in one sentence with both measured decay figures — `:203-204`, inside termination element 1: *"A verdict is a measurement with a timestamp: re-confirm each open ref before carding it — one backlog decayed 66% over two weeks, another 29%."*
- [x] Both byte constraints hold — `wc -c review-cycle/SKILL.md` → `29947`, identical to the pre-round figure, and `delivery` headroom is still 34 B; +145 B added, −145 B trimmed in the same file
- [x] A test asserts the statement is present and reachable, derived rather than pinned to a phrase — `TriageVerdictDecayContractTests` locates the element by what it does (the single `### ` termination element naming the open set) and asserts the obligation by regex family plus a `≥2` count of percentage figures, never the sentence
- [x] A revert probe — `PROBE-A-24` (`match`), and `PROBE-V3` re-executed here (`match`)
- [x] `tests.test_skill_behaviour` green; `skill_payload_budget.py` rc 0

**Tests:** Unit: ✅ 1 new.

**Notes:** the test lives in `tests/test_lightweight_contract.py` rather than
`tests/test_skill_behaviour.py`; the card's DoD names no location, and the file is inside
workstream I's declared scope.

---

## Holistic audit

### Consistency across cards — ✅

The nine-workstream partition was derived as connected components of the card↔file graph, and it
held: no two workstreams wrote the same file, and workstream I was folded into A precisely because
`IMPL-23`/`IMPL-24` and `IMPL-01`–`IMPL-05` share the same 34 B of `delivery` headroom, which a
concurrent agent could not have ordered against. The shared mechanisms the round introduced are
consistent rather than duplicated: `GUARD._visible_lines` is now the single reader-visible entry
point for `declared_finding_rows`, `confirmation_claim_scopes` and `handoff_fields` alike, and no
call site keeps a private comment or fence stripper.

One real duplication survives and the implementation report names it: `tracked_paths_added_before`
in `tests/test_lightweight_contract.py:2188` is a whole-tree twin of `paths_added_before` in
`tests/test_report_content_contract.py:364`, duplicated because the second file belonged to another
workstream. Two occurrences with a docstring cross-reference is not yet a shared mechanism, and it
is correctly recorded rather than hidden.

### Regressions — ✅ (with one measurement condition worth stating)

Both documented gate blocks pass whole on this tree, Node 22 first on `PATH` for both:

- `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 1167 tests in 695.722s`, `OK`
- `coverage report --include='references/finding_guard.py' --fail-under=91` → **94%**, rc 0
- `coverage report --include='tools/*' --fail-under=83` → **89%**, rc 0
- `coverage report --include='references/scratch_workspace.py' --fail-under=83` → **84%**, rc 0
- `coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85` → **85%**, rc 0
- `python3 references/finding_guard.py check --root . --base HEAD` → `finding guard: ok (670 findings, 473 cards, 154 open); 628 artifacts in scope, 628 Git-visible, 0 changed since the base`, rc 0
- `python3 tools/skill_payload_budget.py` → rc 0
- `python3 -m ruff format --check .` → `140 files already formatted`, rc 0
- `python3 -m ruff check .` → `All checks passed!`, rc 0
- `python3 -m mypy` → `Success: no issues found in 7 source files`, rc 0
- `git ls-files -z -- '*.sh' | xargs -0 shellcheck --severity=error` → rc 0
- `timeout 900 npm run test` → `# tests 357 / # pass 353 / # fail 0 / # skipped 4`, rc 0
- `npm run test:coverage` → `{"schema":"design-prototype/node-coverage-receipt/v1","status":"passed","tests":357,…}`, rc 0
- `npm run format:check` → `All matched files use Prettier code style!`, rc 0
- `npm run lint` → rc 0
- `node quality/check-npm-audit.js …` → `npm audit policy accepted 0 advisory paths with 0 approved exceptions.`, rc 0

The Python count of 1167 is itself evidence for `IMPL-22`: on ambient Node 26 that command now
fails rather than printing `OK` with a hidden class-level skip, so a lower count would have been
the signal that the wrong runtime was selected.

This report's own staged re-run used `IMPL-15`'s derived subject set rather than the whole suite,
and the derivation demonstrably self-corrected: `grep -l tracked_markdown_records tests/*.py` now
returns **six** paths, not the five `IMPL-15` measured, because `IMPL-07` added the helper to
`tests/test_finding_guard.py` in the same round. Excluding the uncollectible
`tests/contract_support.py` leaves **five** collectible modules, and all five are green with this
report staged: `python3 -m unittest tests.test_goal_loop_contract tests.test_lightweight_contract
tests.test_report_content_contract tests.test_runtime_execution_contract` → `Ran 214 tests`, `OK`,
and `python3 -m unittest tests.test_finding_guard` → `Ran 231 tests`, `OK`. A rule that named the
four modules literally would have missed the fifth; the grep did not.

No card an earlier committed report marked `verified` was downgraded, because this is the first
verification of this guide; no `IV-nn` downgrade row is owed.

**The measurement condition.** A second Claude Code `Workflow` wave started in this repository at
17:01 while this verification was running, on the guide planned in commit `e48baf7`, and committed
`823ecf8` at 17:03. It added six `.claude/worktrees/wf_29e57a6b-b41-{1..6}` worktrees, six branches
and one `impl-save/*` tag. I measured its blast radius on the tree under test rather than assuming
it: `git status --porcelain` empty, `HEAD` unchanged at `b4ce402`, `git ls-files | wc -l` = 920
unchanged, the `.git/index` SHA-256 unchanged, `git config --local --list` unchanged, and
`git merge-base --is-ancestor 823ecf8 HEAD` false. Every measurement in this report was taken
against the primary tree at `b4ce402`, so none of it is contaminated. It is recorded because a
verification that silently ignored a concurrent writer would be claiming an isolation it did not
have.

### Missed aspects — ⚠️

- Every finding of the three source reports is carded and implemented; `finding_guard.py open`
  lists all five source-report `OP-nn` refs and all 24 guide refs as `not verified … :implemented`,
  which is exactly the state this report closes.
- **The guide's own decision gate 1 is still open.** The guide raised
  `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260805-0117.md#IV-01`
  as needing a `rejected` row — an operator act, not a card. `finding_guard.py open` still shows it
  as `unplanned … no guide` at ⚠️ medium, dated 2026-08-04. Nothing in this round could have closed
  it and nothing did; it is named here so it is not lost between rounds.
- The guide's gate 2 says `docs/audits/code-review-report-v13.md#CR-05` "is carded as `IMPL-16`". It
  is carded as `IMPL-14`. A typo in an immutable guide, with no effect on delivery.
- The implementation report handed three unclosed items to verification. One (the wave-global
  post-join audit) I ran, and it is zero. The other two are `IV-01` and `IV-02` below.

### Implementation cleanliness — ✅

No debug or WIP residue: `breakpoint()`, `pdb.set_trace` and `print("DEBUG` appear in no changed
Python file. Every `TODO`/`FIXME` hit across the round's changed files is documentation prose
(`impl-verify/SKILL.md`'s own checklist text) or a filename pattern in a docstring, never a
deferred task marker. Documentation moved with the code: `CLAUDE.md`, `AGENTS.md` and `README.md`
all defer to `TARGET_EXEMPTIONS`, both delivery skills and `CLAUDE.md` carry the byte-identical
staging paragraph, and the five new `references/vault-review-areas-*.md` files carry the same
three-part preamble the other four families use. No migrations exist in this repository.

### Quality metrics — ✅

One whole-suite run, not two: `python3 -m coverage run --branch -m unittest discover -s tests -t .`
is the coverage form of the documented block's own first command with no environment guard or
selector dropped, so `Tests passing` is read from it (`Ran 1167 tests`, `OK`) and no substitution
was made. Node coverage was run separately as `npm run test:coverage` because the documented block
lists it separately and it is a Node 22 measurement contract; it reports `status: "passed"` for the
same 357 tests. All four Python floors and the Node receipt clear, and `references/finding_guard.py`
at 94% is 3 points above its floor after the round added 315 lines to it.

### Security & performance of new code — ✅

The round's security direction is strongly positive. `tools/probe_runner.py` no longer hands a
spec's `command` to `sh -c`: I re-ran the finding's own reproduction and the escape is closed
(`escaped write: False`). The admitted-interpreter set is small, named, and documented as reviewed
rather than derived, with the privilege consequence written down. `&&` is sequenced by the runner
under one shared deadline rather than by a shell, so no redirection, pipeline, expansion,
substitution or second statement survives. Every new loop is bounded: `reachable_reference_names`
is a worklist over a finite reference set that only grows `reached`; `tracked_paths_added_before`
makes two Git calls rather than one per path, with the cost measured in its docstring; the
`@functools.cache` corpus helpers trade process-lifetime memory for the ~70 s of redundant parsing
the card exists to remove, and refuse to fill while `_BLOCK_ONLY` is patched so no ordering can
poison them. This repository exposes no endpoints, so authentication and query-shape checks do not
apply.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Stale contract | ⚠️ med. | IMPL-17 | `references/review-lifecycle.md`, the revert-probe specification paragraph | The paragraph enumerates the spec defects `tools/probe_runner.py` refuses and closes with "all three were measured. `tools/probe_runner.py` refuses all three before measuring anything". `IMPL-17` added a fourth and distinct class — a command that may not be started, refused as `command-refused:` from inside `validate_probe_content` before any snapshot or write. Derived at HEAD: six refusal codes are reachable before any measurement (`command-refused`, `payload-absent`, `payload-ambiguous`, `payload-inert`, `predicted-test-unknown`, `undeclared-green-prediction`) against the three the paragraph names. This file is on the mandatory invocation path of fifteen skills, so a spec author is told the payload rules and not the command rule, and learns about the latter only when a probe they already wrote is refused. Workstream E flagged it and correctly did not edit a file another workstream owned. | Restate the paragraph so it names what the runner refuses without a count that goes stale on the next code change — describe the classes (payload, prediction, command) and defer the enumeration to the runner's own module docstring, which `RefusalVocabularyTests` already keeps honest in both directions. Size the edit against the `delivery` family's live headroom, which is 34 B, so the repair must be net-neutral or shrinking in that file. |
| IV-02 | Unowned residue | ⚠️ med. | holistic | `references/runtime-execution.md`, the wave-cleanup paragraph; `start-impl/SKILL.md` Source-integrity template | `start-impl/SKILL.md` makes the integrator **count** three residue categories — worktrees beyond the primary checkout, `impl-save/*` tags, `worktree-wf_*` branches — and `tests/test_report_content_contract.py` enforces that all three are reported as numbers. The wave-cleanup paragraph in `references/runtime-execution.md` requires the removal of **one** of the three — its closing clause is *then delete the impl-save tags* — and says nothing about the worktrees or the branches. So the residue is measured and never required to reach zero, and nothing fails when it does not. Measured on this tree: round 6's own residue is still live — 8 worktrees at **182 MB**, 8 `worktree-wf_*` branches and 8 `impl-save/*` tags — which the implementation report records as deviation 6 and correctly does not close. The concurrent wave that started during this verification added six more worktrees and another tag, so the pattern compounds per round rather than per repository. | Extend the wave-cleanup paragraph so it requires all three residue categories the report template makes the integrator count to be removed after the wave commit, and add a contract test in the `BUDGET_REGIONS` shape that derives the category set from the report template's own Source-integrity line and asserts the cleanup paragraph covers each one — never a hand-typed list of three, which would drift the moment a fourth category is counted. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-verify-report-20260819-1707.md#IV-01` | the number of spec-defect refusal codes reachable before any measurement, against the number `references/review-lifecycle.md`'s revert-probe paragraph accounts for | `python3 -c "import ast,pathlib,re;src=pathlib.Path('tools/probe_runner.py').read_text(encoding='utf-8');tree=ast.parse(src);seg=lambda n:ast.get_source_segment(src,next(x for x in ast.walk(tree) if isinstance(x,ast.FunctionDef) and x.name==n)) or '';codes=set(re.findall(r'\b([a-z]+(?:-[a-z]+)+):',seg('validate_probe_content')+seg('command_argv')));ref=pathlib.Path('references/review-lifecycle.md').read_text(encoding='utf-8');m=re.search(r'refuses all (\w+) before measuring anything',ref);print('reachable before measurement:',len(sorted(codes)),sorted(codes));print('paragraph accounts for:',m.group(1) if m else 'no count')"` | `reachable before measurement: 6 ['command-refused', 'payload-absent', 'payload-ambiguous', 'payload-inert', 'predicted-test-unknown', 'undeclared-green-prediction']` / `paragraph accounts for: three` |
| `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-verify-report-20260819-1707.md#IV-02` | which of the three residue categories the implementation-report template makes the integrator count are also required to be removed by `references/runtime-execution.md`'s wave-cleanup paragraph | `python3 -c "import pathlib,re;rt=pathlib.Path('references/runtime-execution.md').read_text(encoding='utf-8');para=next(b for b in rt.split(chr(10)+chr(10)) if 'delete the ' + chr(96) + 'impl-save/*' + chr(96) + ' tags' in b);cats={'impl-save/* tag':r'impl-save','worktree':r'\bworktree\b','worktree-wf_* branch':r'worktree-wf_'};print('required removed:',sorted(c for c,p in cats.items() if re.search(p,para)));print('required counted:',sorted(cats))"` | `required removed: ['impl-save/* tag']` / `required counted: ['impl-save/* tag', 'worktree', 'worktree-wf_* branch']` |

## Recommendation

- ⚠️ **New target IV planning required** — this report emitted `IV-01`, `IV-02`. Every one of the
  guide's 24 cards is `verified`, no card is dirty, no repair set remains on this guide, and both
  documented gate blocks pass whole; so the delivery itself is complete and the only remaining work
  is the new lineage. In-package, run
  `/impl-guide docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-verify-report-20260819-1707.md medium`,
  preserving the package's `medium` floor and `default` start profile.

Two operator items travel with that and are not card work:

1. The guide's decision gate 1 is unresolved —
   `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260805-0117.md#IV-01`
   still needs a `rejected` row, which only the operator may write.
2. A concurrent `Workflow` wave is live in this repository (six worktrees, five locked, at 17:03).
   Nothing it did reached the tree under test, but a later round reading this repository's Git
   administration should expect it.

## Suggested CLAUDE.md Updates

### Known Issues Updates

- RESOLVED and removable once `IV-01`/`IV-02` are planned: nothing in `## Current state` claimed any
  of this round's 24 defects, so no Known Issue retires here.
- The `## Current state` CI bullet was rewritten by `IMPL-14` this round and every one of its claims
  reproduced under independent re-measurement. No change needed.

### Pattern Clarifications

- `## Gotchas`, the context-budget entry: it still tells a reader to size an addition to
  `references/review-lifecycle.md` against the `review` family's live headroom. `IMPL-23` measured
  empirically that the binding family for that file is **`delivery`**, at 34 B, and the guide
  carried an explicit correction saying the recorded rationale had been trusted instead of
  re-measured. The gotcha's own advice ("measure with `invocation_bytes()` rather than trusting a
  recorded rationale") is right; the family it names as the tightest is the thing to re-measure
  rather than restate. Relevant to `IMPL-23`.

### New Patterns to Document

- **A residue category that is counted but never required to reach zero.** `start-impl/SKILL.md`
  makes the integrator report three counts and `references/runtime-execution.md` requires one of
  them removed. That asymmetry is `IV-02`, and it is worth a `## Gotchas` line once repaired: a
  report field that measures something is not a rule that bounds it.
- **A card's "Reading at guide time" can be correct at emission and inert at verification**, in two
  different ways this round produced. `IMPL-01`'s reading measures a predicate its own DoD
  deliberately leaves unchanged, so it never inverts. `IMPL-18`'s reading stopped being executable
  because `IMPL-17` landed in the same workstream and refused its interpreter. Both are properties
  of same-wave ordering, not of the fix, and a verifier must re-derive rather than conclude "the fix
  never landed" — which is the same failure mode as the absolute-line-range observable that
  `IMPL-23` just wrote into `references/review-lifecycle.md`.

## Suggested Memory Updates

- Verification preference observed and worth keeping: this round's implementation report was
  unusually candid — twelve deviations, four warnings, two probes that returned a true `mismatch`
  and found real inert guards, and three items explicitly handed to the verifier to measure rather
  than assume. Every one of the twelve deviations I checked reproduced exactly as written, in both
  directions. A report that names its own gaps is cheaper to verify than one that does not, and it
  is what made a 24-card round verifiable in one pass.

## Handoff
- Source: `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-impl-report-20260819-1630.md`, `none`
- Scope: `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-01`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-02`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-03`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-04`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-05`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-06`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-07`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-08`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-09`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-10`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-11`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-12`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-13`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-14`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-15`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-16`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-17`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-18`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-19`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-20`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-21`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-22`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-23`, `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md#IMPL-24`, IV-01, IV-02
- State: `verified`
- Evidence: `b4ce40273274fec7dd59b1f2b15bfc8631cce653`; both documented gate blocks measured whole on Node 22 — `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 1167 tests`, `OK` with all four coverage floors held (94/89/84/85), and `timeout 900 npm run test` → `# tests 357 / # pass 353 / # fail 0 / # skipped 4`; all 24 card readings re-run independently at HEAD; seven revert probes re-executed by this verifier through the managed workspace, all `match`
- Next: `/impl-guide docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-verify-report-20260819-1707.md medium`
