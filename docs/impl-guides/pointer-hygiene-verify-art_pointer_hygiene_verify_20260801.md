# Implementation Verification Report

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide / attempts / cases:** `art_pointer_hygiene_plan_20260801` / `attempt_ph_a_20260801`, `attempt_ph_b_20260801`, `attempt_ph_c_20260801`, `attempt_ph_d_20260801`, `attempt_ph_f_20260801`, `attempt_ph_g_20260801` / all 15 guide cases; guide scope `case_be740bddd1aa22d2e14da3c8`, `case_f95d73e3656579193d1c752e`, `case_b797543a18c1985a4105ee30`, `case_cba7978abf061174092d8709`, `case_25298e9efb9c28e85a35eb16`, `case_caf0732b0bc13ac42e0e19bf`, `case_2e04973f42108dffdd4b860a`, `case_bb986c5d619d3928de5ea443`, `case_c5b98abe72e3b93b7d39c7fc`, `case_0663704944d883cbec846b11`, `case_7ef59704fb1b79563d3b53c3`, `case_137b9eddc46d4ba43fcddf4a`, `case_9d9fc78ade8e1e2db908bde2`, `case_3341278b3799dc1663e891a7`, `case_e12dcc08fe16ebc975933f78`; outstanding from the guide: none
- **Verification run / artifact:** `run_pointer_hygiene_verify_20260801` / `art_pointer_hygiene_verify_20260801` (digest bound at registration; a report cannot contain its own digest)
- **Verified ref set:** `repo_claude_skills` / `toolkit` → `git:f18a518362c033784c27f9b64274773225ea0734` / `git-tree:53cacf8b174633ce697ef43cdffbb2775088c35f` / `sha256:3a8fbe4035b52fcad7830bdfc6844a482f11b79ee15ff86afc0dc60d7b444e8b`
- **Graph frontier:** `evt_859733142a6012710f9279df` before the verify events; the closing frontier is in the batch receipt
- **Authority:** only this report's passed `verification_recorded` event may set listed cases to `verified_resolved`; it is not merge, deploy, or live proof.

## Semantic retrieval
- **Semantic summary:** Independent verification of the pointer-hygiene repair round (15 cards, 6 attempts, 2 cherry-pick integrations) on the claude-skills lean lineage root: all 15 case defects absent at `f18a518` with 894 tests, clean ruff/mypy and 80.4% branch coverage, four of the round's live reproductions re-run and passing; 13 cards fully met, 2 partial on record-required and sibling-route gaps, 14 new findings recorded for the next iteration.
- **Delivery state:** verified — this report's checks passed; the work is locally integrated on `main`, not pushed, released, or deployed.
- **Provenance:** guide `docs/impl-guides/pointer-hygiene-repair-art_pointer_hygiene_plan_20260801.md@git:6130083a0173754c30f28f4dc961b495a6f02f93`; implementation report `docs/impl-guides/pointer-hygiene-art_pointer_hygiene_impl_20260801.md@git:f18a518362c033784c27f9b64274773225ea0734`; verification `python3 -m unittest discover -s tests -t .` → 894 OK in 16.6 s; `ruff format --check` → 393 files formatted; `ruff check` → clean; `mypy` → clean; branch coverage 80.4% (`fail_under=73`); live reproductions quoted per card below.
- **Live/deployment boundary:** no deployment made; no live claim checked.
- **Retrieval terms:** pointer hygiene verification; lean root repair round; attempt_dispatch append route; consumer staging contract; git_head hardening verified; terminal continuation contract 2; record-required evidence gap; silent default ingest-findings survivor

## Verification moment
- **Date:** 2026-08-01 11:24:51
- **Branch:** main
- **Commit:** f18a518362c033784c27f9b64274773225ea0734 — docs: add pointer hygiene implementation report
- **Impl guide:** docs/impl-guides/pointer-hygiene-repair-art_pointer_hygiene_plan_20260801.md
- **Source reports:** docs/audits/pointer-hygiene-review-art_pointer_hygiene_20260801.md
- **Reviewer:** Claude (impl-verify skill; two parallel deep-read verification agents plus live reproductions). Provenance note: this session authored the source review and the guide; the implementation ran in a separate session, so the implementing context is fresh to this verifier, but the plan is not.
- **Toolkit version:** 4.1.0

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 15 |
| ✅ Implemented | 13 (87%) |
| ⚠️ Partial | 2 (13%) |
| ❌ Not implemented | 0 |
| 🔀 Differently than plan | 0 (IMPL-6 chose a card-permitted alternative route; counted ✅) |
| 🗑️ No longer needed | 0 |
| Total DoD points | 41 |
| DoD points met | 36 (88%) — the 5 unmet are all `(record-required)` bullets whose records were never pasted into the registered report; every underlying conclusion was independently re-derived true at verification |
| Tests required | new tests per 14 cards |
| Tests existing | 894 total (+31 over the 863 baseline) |
| Tests passing | 894 / 894 |
| Branch coverage (global, gate 73) | 80.4% |
| Mutation score | N/A — no mutation gate |
| New findings (holistic audit) | 14 |

## Completion score: 93%

(13 × 1.0 + 2 × 0.5) / 15 = 93.3%

---

## Per-card verification

### IMPL-1: Consumer staging contract — ✅
**DoD:** contract stated once at `references/lineage-v4.md:115-117` beside the staging paragraph; cited from `references/review-ingress.md:110-113` inside the staging step and by all three sibling recipes; emitted by `kickstart/SKILL.md:202-211` and `learn-project/SKILL.md:160-163`; `tests/test_consumer_staging_contract.py` (111 lines, 3 tests) is genuinely section-anchored (sliced headings, uniqueness counts, line-anchored regex) — green. **(record-required)** scratch-consumer reproduction: proven behaviourally by `tests/test_lineage_lean_invariants.py:688-697` (`git check-ignore -q` both directions) — record not pasted in the impl report (see finding 7).

### IMPL-2: Route `attempt_started` through `append` — ✅
**DoD:** zero `attempt_dispatch` hits in live prose (full-repo grep classified: only CHANGELOG, docs history, sealed events, and the guard's own classifier); all six former sites now route through `append`, including the runnable fenced command at `references/start-impl-dispatch.md:61`; both test pins updated; absence guard is three-part and non-vacuous (`tests/test_start_impl_execution_contract.py:35-43,1260-1279`). **Note:** direction step 4 (delete the stale `attempt_dispatch.cpython-312.pyc`) was not performed — untracked and git-ignored, so no tree impact (finding 10).

### IMPL-3: Remove dead PREPARATION gates — ✅
**DoD:** zero live-prose hits for `integration_proof_run_id` and `LEGACY_LEDGER_BOOTSTRAP_REQUIRED`; both review skills' PREPARATION now name only raisable codes (`GIT_TREE_DIRTY`, `SOURCE_HEAD_STALE`, `MISSING_REF:expected_graph_heads` — each confirmed present in `lineage/*.py`); finalization template's Integration-proof fields removed with pins flipped to anchored `assertNotIn` (`tests/test_lineage_v4_routing_contract.py:3044-3045`); collateral pins in `tests/test_lineage_v4_code_product_contract.py:121-124` fixed. Record-required grep not pasted in the impl report (finding 7).

### IMPL-4: Rewrite snapshot-era finalization — ✅
**DoD:** zero hits for all four dead snapshot names in `references/start-impl-finalization.md`; section rewritten as `### The recorded Git ref follows the last in-scope write` around `git_head.py` clean-tree SHAs with the ordering rule preserved; the false verbatim pin replaced — the corrected sentence confirmed at `references/start-impl-finalization.md:267-269` and anchored at `tests/test_lineage_v4_routing_contract.py:4340-4352`.

### IMPL-5: Correct terminal `contract: 2` — ✅
**DoD:** `references/terminal-continuation.md:57` reads `contract: 2`, consistent with line 102; pin partitions `## Accepted facts`…`## Route matrix` with `(?m)^contract: (\d+)$` and an inline mutation check (`tests/test_terminal_continuation_adoption.py:61-71,115-123`). Live re-run of this session's originally failing payload now passes the contract gate.

### IMPL-6: Skill names through the `latest` filter — ✅
**DoD:** implemented as the card-permitted field exemption (`allow_dynamic_reference=True` for `invocation.skill` only, `brain-memory/tools/terminal_continuation.py:682-684`); the 18-name test derives names from `*/SKILL.md` discovery; selector-field refusal intact (negative control present). Live repro: `latest-changes-review` now passes the skill-field gate. **Residuals:** the sibling identifier `invocation_key` remains filtered, so the natural key form still fails (finding 3); the total exemption accepts `latest`/`HEAD` as skill literals and the test asserts `assertTrue(skills)` rather than a count (finding 9).

### IMPL-7: Harden `_git` — ✅
**DoD:** all four assumptions closed — `timeout=_GIT_TIMEOUT_SECONDS` (named constant with justification) + `stdin=DEVNULL` with `GIT_TIMEOUT:<subcommand>` mapping; env isolation strips `GIT_DIR`/`GIT_WORK_TREE`/`GIT_INDEX_FILE`/`GIT_COMMON_DIR` (beyond card scope) while `PATH`/`HOME` survive; `encoding="utf-8", errors="replace"`; reasons carry `args[0]:args[1]:<bounded, path-redacted stderr>`. `GIT_TREE_DIRTY` carries up to 5 JSON-quoted repo-relative paths. All four required tests present, including the positive control proving the foreign-`GIT_DIR` pass is due to stripping. Live repro this session: foreign `GIT_DIR`/`GIT_WORK_TREE` ignored; dirty-tree reason observed as `GIT_TREE_DIRTY:22:<paths>`. **Residual:** further env vectors unstripped (finding 11).

### IMPL-8: Split `load_json` / guard `emit` — ✅
**DoD:** `OSError` → `HOST_IO_UNAVAILABLE:<Type>:<basename>` routed to `unavailable`/12; `JSONDecodeError` → `INVALID_JSON:<name>`; bonus `INVALID_UTF8` route; `emit` guarded with `except OSError`, handler emit under `suppress(BrokenPipeError)`. Live repros this session: closed pipe (`| head -c 20`) → exit 0, empty stderr; missing request file → `HOST_IO_UNAVAILABLE:FileNotFoundError:req.json`, exit 12. Agent-run block-buffered 300 KB pipe case → exit 12.

### IMPL-9: Ref-set identity check — ✅
**DoD:** `require_ref_set_matches_git` now takes `repo_id` and refuses `SOURCE_REF_SET_REPOSITORY_MISMATCH`; the sole call site (`lineage/ingress.py:254`) threads it; foreign-identity-same-SHA test present with positive control. **Residuals:** docstring still claims per-component comparison and `component` is never read; the ingress path raises the identically named refusal earlier, making the new branch production-dead (finding 8).

### IMPL-10: `verify_source_head` bypass — ✅
**DoD:** three-part source-inspection guard exists and is non-vacuous (`ProductionSourceHeadBypassGuardTests`, `tests/test_lineage_lean_invariants.py:602-656` — AST classifier, no-survivor over all non-test `*.py` with anti-vacuity anchor, mutation check). Kept-public-with-guard is a legitimate resolution of the card's either/or. **Note:** the decision was not recorded in the impl report, and the report attributes this card to four files it did not change (finding 12).

### IMPL-11: Require ingress request keys — ⚠️
**DoD:** shared `refuse_missing_request_keys` boundary applied at `lineage/cli.py:481` (`findings`, `source_available`), `:706` (`items`, `source_available`), `:1158-1160` (merge lists) — omitted key → `MISSING_REF:<key>`/12, nothing written; explicit empties preserved (`findings: []` registers-only; `items: []` still reaches `PROPOSAL_HAS_NO_ITEMS`); `FINDINGS_ALREADY_ADMITTED` semantics unchanged; three-part inventory test exists (`IngressRequestKeyCoverageTests`). **Unmet:** the record-required classifier output was never pasted (finding 7), and the class survives on one route — `run_ingest_findings` without `--artifact-file` still defaults omitted `findings` to `[]` and reports `complete` (finding 5). The newly required keys were also never documented in the recipes (finding 2).

### IMPL-12: Re-anchor three citations — ✅
**DoD:** all three citations resolve exactly (file, level, wording): `lineage-v4-ingress.md:255`, `lineage-v4-artifacts.md:139`, `start-impl-dispatch.md:327`; a fourth uncalled site in `impl-verify/SKILL.md:212` was corrected too. The wider pre-existing citation class remains unguarded (finding 6).

### IMPL-13: CLAUDE.md headroom — ✅
**DoD:** 37,893 B (≤ 37,952 target), 2,107 B headroom; template-derived cap test green; every moved gotcha carries a working anchor to `docs/pipeline-notes.md:156` where the full rationale verifiably lives. **Minor:** three exemplar test-file pointers were dropped in the move (finding 14).

### IMPL-14: Fix the three new-suite test defects — ✅
**DoD:** staging test now uses `git check-ignore -q` with no tree writes; `gc` chmod case `skipIf(euid()==0)` plus permission-independent `Path.unlink` patch sibling; exit-code test iterates `{"main"} ∪ SUBCOMMAND_HANDLERS`, walks real `ast.Return` nodes, has a non-vacuity companion, and the docstring no longer overclaims.

### IMPL-15: Deleted-symbol residue sweep — ⚠️
**DoD:** all eleven enumerated sites verifiably fixed (six docstrings clean; dead ignore line gone; tombstone receipt amended with the sealed ledger untouched and pinned; quality-feedback-loop rationale states the lean reason; byte-budget derivation re-derives exactly against the live checker — 18 skills / 68,285 B confirmed by running it; dispatch prohibition list cleaned; dirty-tree paths implemented). Classifier guard is three-part with 28 patterns, per-marker mutation examples and a false-positive control. **Unmet:** the record-required per-symbol before/after counts were never pasted (finding 7), and the guard's scan surface omits `*/SKILL.md` and `CLAUDE.md` — live survivors: `merge-reviews/SKILL.md:208` instructs the deleted `verify-artifact` command (finding 1), `open-threads/SKILL.md:109` narrates the deleted `resolve` flow and `CLAUDE.md:117` carries `create_snapshot` (finding 13). The impl report's "Classifier sweeps active live surfaces" overstates coverage (finding 12).

---

## Holistic audit

### Consistency across cards — ✅
No cross-workstream conflicts; the one collision the round produced (G's scope-recovery restoring two residue sites) was caught by G's own classifier and corrected in `cbf093d`, exactly as the implementation report discloses.

### Regressions — ✅
894/894 tests green in 16.6 s; ruff format/check and mypy clean; branch coverage 80.4% ≥ 73 gate. `lineage/` diff outside `git_head.py`/`cli.py` is comment-only.

### Missed aspects — ⚠️
The round fixed the review's named sites; adjacent members of the same classes survive: the deleted-command class in `merge-reviews/SKILL.md:208` (findings 1), the heading-citation class at ≥15 further sites (finding 6), one silent-default route (finding 5). All recorded as findings for the next iteration.

### Implementation cleanliness — ⚠️
No debug leftovers or WIP commits; commit series is clean and card-labelled. Two documentation debts: the impl report's Files-changed attributions are wrong for five cards (finding 12) and the newly mandatory `source_available` never reached the recipes (finding 2). One stale artifact: the undeleted `.pyc` (finding 10).

### Quality metrics — ✅
Coverage re-run independently: 80.4% branch (4,003 stmts / 1,754 branches), identical to the impl report's claim. No mutation gate exists (policy).

### Security & performance of new code — ⚠️
Env isolation and path redaction genuinely reduce the attack surface; two residuals: unstripped git env vectors (finding 11) and free-form git stderr now feeding the `"DIRTY" in str(exc)` substring router (finding 4).

---

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | defect | ⚠️ med. | merge-reviews/SKILL.md:208 | Step 5 of the merge procedure instructs running `verify-artifact` on the final merged bytes, but the lean CLI's twelve subcommands include no such command — the documented merge flow fails deterministically at that step; the residue classifier already carries the exact pattern yet its scan surface omits `*/SKILL.md`, so the survivor sits one directory outside the guard. | Rewrite the step against the live surface (`register-artifact` already digest-binds the merged bytes; `lint` confirms), and extend the residue guard's scan surface to `*/SKILL.md` and `CLAUDE.md`. |
| 2 | defect | ⚠️ med. | references/review-ingress.md:118, references/lineage-v4-ingress.md:24, references/impl-guide-proposal.md:51 | `source_available` became a mandatory key on three ingress requests this round, but every recipe still documents only `expected_graph_heads` as required — a producer following the documented recipe now receives `MISSING_REF:source_available` exit 12, and the round's own 23 fixture patches adding the key prove conforming callers broke; the requirement change never reached the contract prose. | Document the full required-key set in all three recipes and state the explicit-empty-versus-omitted semantics beside it. |
| 3 | defect | ⚠️ med. | brain-memory/tools/terminal_continuation.py:686 | `invocation_key` remains under the `\blatest\b` dynamic-reference filter although it is an invocation identifier, not a reference selector, so the natural key form for the latest-changes-review skill (`latest-changes-review-<date>-<slug>`) is still refused with `DYNAMIC_REFERENCE: invocation.invocation_key` — reproduced live this session; the fix exempted one identifier field but not its sibling. | Exempt `invocation_key` the same way as `invocation.skill`, or scope the latest-token check to reference-selecting fields, with a test passing a skill-name-prefixed key. |
| 4 | defect | ⚠️ med. | lineage/cli.py:454 | `derive_git_source_ref_set` routes stale-versus-unavailable by the substring test `"DIRTY" in str(exc)` while the hardened `_git` now embeds free-form bounded git stderr into `GIT_HEAD_UNAVAILABLE` reasons, so a diagnostic containing that substring misroutes a host failure to `stale`/exit 11; the reason vocabulary stopped being closed but the router still assumes it is. | Give `GitHeadError` a `status` attribute set at each raise site and route on it, never on reason-string content. |
| 5 | defect | ⚠️ med. | lineage/cli.py:1018 | `ingest-findings` invoked without `--artifact-file` and with `findings` omitted silently defaults to `[]` and returns `FINDINGS_ALREADY_ADMITTED` with `status: complete`, exit 0 — the omitted-versus-empty distinction IMPL-11 enforced on the sibling ingresses is absent on this route, and both inventory tests bless the site (one by name with a rationale that covers only the artifact-file route). | Require `findings` whenever `--artifact-file` is absent, mirroring the `refuse_missing_request_keys` boundary, and narrow the whitelist rationale to the route it actually covers. |
| 6 | defect | 💡 low | references/start-impl-routing.md:86, references/review-ingress.md:188, references/impl-guide-proposal.md:60, impl-guide/SKILL.md:146, impl-verify/SKILL.md:106, merge-reviews/SKILL.md:92, open-threads/SKILL.md:117, redo-code-review/SKILL.md:48, session-wrap-up/SKILL.md:343, references/lineage-v4.md:540, references/lineage-v4-ingress.md:283, references/start-impl-dispatch.md:130, open-threads/SKILL.md:100, impl-guide/SKILL.md:43, references/lineage-v4-ingress.md:105 | The heading-citation class IMPL-12 fixed three instances of has at least fifteen further live members — `## Out-of-pipeline code movement` cited as `##` at eight sites while the live heading is `###`, three more wrong-level citations, and three truncated citations — and no test holds the line, so the class regrows with every split. | One sweep pass, then a citation-integrity test resolving every backticked heading citation in `references/*.md` and `*/SKILL.md` against the live heading set with level. |
| 7 | process | 💡 low | docs/impl-guides/pointer-hygiene-art_pointer_hygiene_impl_20260801.md | The registered implementation report contains zero code fences although at least eight cards carried `(record-required)` DoD bullets demanding pasted output (grep sweeps, per-symbol counts, reproduction transcripts, the 18-name run) — every conclusion proved true under independent re-derivation, but the records themselves reached no registered artifact, which is the exact historical failure the marker was introduced to prevent, and both the agent-level and merge-level checks passed it. | Enforce the marker mechanically: the report template gains a per-card evidence fence requirement and start-impl's merge gate refuses a checked record-required box with no fenced output. |
| 8 | defect | 💡 low | lineage/git_head.py:199 | The `require_ref_set_matches_git` docstring still claims one-ref-per-component comparison while `component` is never read, and the ingress path raises the identically named `SOURCE_REF_SET_REPOSITORY_MISMATCH` before the call, leaving the new in-function branch unreachable from production. | Thread and compare `component`, or narrow the docstring and deduplicate the check at one seam. |
| 9 | defect | 💡 low | brain-memory/tools/terminal_continuation.py:682, tests/test_terminal_continuation_adoption.py:127 | The skill-field exemption is total — `latest` or `HEAD` are now accepted as literal skill identities — and the 18-name test drives the private validator with `assertTrue(skills)`, so a broken glob degrades silently instead of failing. | Validate the skill field against the discovered-name closed set and assert the expected count in the test. |
| 10 | process | 💡 low | start-impl/tools/__pycache__/attempt_dispatch.cpython-312.pyc | The stale 9,143-byte bytecode of the deleted dispatch tool survives (direction step 4 of IMPL-2 unperformed); untracked and git-ignored, so no tree impact, but it is the last on-disk remnant of the deleted machinery. | Delete the file. |
| 11 | defect | 💡 low | lineage/git_head.py:49 | The environment strip covers the card's named variables plus `GIT_COMMON_DIR` but leaves further identity-bearing vectors: `GIT_NAMESPACE` (rewrites ref resolution), `GIT_CONFIG_COUNT`/`GIT_CONFIG_KEY_*`/`GIT_CONFIG_VALUE_*` (can inject `core.worktree`), `GIT_OBJECT_DIRECTORY`, `GIT_ALTERNATE_OBJECT_DIRECTORIES`, `GIT_CEILING_DIRECTORIES`. | Extend the strip tuple to the full identity-bearing set. |
| 12 | process | 💡 low | docs/impl-guides/pointer-hygiene-art_pointer_hygiene_impl_20260801.md | Five cards' Files-changed attributions are wrong — IMPL-7/9 name a test file their tests do not live in, IMPL-10/11 name three files whose only edits are IMPL-15 comment sweeps, IMPL-5 names a tool file only IMPL-6 touched — and IMPL-15's "sweeps active live surfaces" note overstates the guard's surface; the repository's own rule derives the Files-changed column from the diff, not card scope. | Derive the column from per-attempt diffs at report time and re-check the narrative claims against the guard's actual scan list. |
| 13 | defect | 💡 low | open-threads/SKILL.md:109, CLAUDE.md:117 | Two further deleted-symbol survivors outside the guard's surface: open-threads narrates the deleted `resolve` request flow, and CLAUDE.md's live gotcha narrative carries `create_snapshot`; both match classifier patterns that never scan those files. | Fold both surfaces into the finding-1 guard extension and fix the two sentences. |
| 14 | process | 💡 low | docs/pipeline-notes.md:156 | The CLAUDE.md curation moved three gotcha narratives whose exemplar test-file pointers (`tests/test_lineage_v4_artifact_names.py`, `tests/test_lineage_lean_invariants.py` as the containment-direction example, the four fail-open-scalar sites count) were dropped in the rewrite — the rules survive, the concrete exemplars do not. | Restore the three pointers in the relocated entries. |

## Continuation facts

- ⚠️ **Requires fixes** — 14 findings to address (5 ⚠️ med., 9 💡 low; zero critical). All 15 guide cases verified resolved; the findings are the next iteration's input, not blockers on this closure.

## Case outcomes

| Case | Attempts | Observation | Evidence state | Case outcome | Reason / exact proof |
|------|----------|-------------|----------------|--------------|----------------------|
| case_be740bddd1aa22d2e14da3c8 | 1 (attempt_ph_b_20260801) | not_observed | verified | verified_resolved | contract at lineage-v4.md:115-117, emitted by both bootstrap skills, behavioural proof tests/test_lineage_lean_invariants.py:688-697 |
| case_f95d73e3656579193d1c752e | 1 (attempt_ph_a_20260801) | not_observed | verified | verified_resolved | zero live-prose `attempt_dispatch` hits; append route in all six sites; guard non-vacuous |
| case_b797543a18c1985a4105ee30 | 1 (attempt_ph_a_20260801) | not_observed | verified | verified_resolved | zero live hits for both dead codes; PREPARATION cites raisable codes only |
| case_cba7978abf061174092d8709 | 1 (attempt_ph_a_20260801) | not_observed | verified | verified_resolved | zero snapshot-name hits; corrected sentence pinned at start-impl-finalization.md:267-269 |
| case_25298e9efb9c28e85a35eb16 | 1 (attempt_ph_d_20260801) | not_observed | verified | verified_resolved | doc states `contract: 2`; live payload passes the gate; anchored mutation-checked pin |
| case_caf0732b0bc13ac42e0e19bf | 1 (attempt_ph_d_20260801) | not_observed | verified | verified_resolved | `invocation.skill` accepts `latest-changes-review` live; 18 derived names pass; selector refusal intact |
| case_2e04973f42108dffdd4b860a | 1 (attempt_ph_c_20260801) | not_observed | verified | verified_resolved | timeout/env/encoding/stderr all closed; live foreign-GIT_DIR and dirty-path repros this session |
| case_bb986c5d619d3928de5ea443 | 1 (attempt_ph_c_20260801) | not_observed | verified | verified_resolved | live closed-pipe exit 0 and FileNotFoundError→`HOST_IO_UNAVAILABLE:…:req.json` exit 12 |
| case_c5b98abe72e3b93b7d39c7fc | 1 (attempt_ph_c_20260801) | not_observed | verified | verified_resolved | `repo_id` compared with named refusal; foreign-identity test with positive control |
| case_0663704944d883cbec846b11 | 1 (attempt_ph_c_20260801) | not_observed | verified | verified_resolved | three-part AST bypass guard, anti-vacuity anchored, mutation-checked |
| case_7ef59704fb1b79563d3b53c3 | 1 (attempt_ph_c_20260801) | not_observed | verified | verified_resolved | the enumerated silent-default sites refuse `MISSING_REF:<key>`; explicit empties preserved (sibling route survivor is new finding 5, a different location) |
| case_137b9eddc46d4ba43fcddf4a | 1 (attempt_ph_a_20260801) | not_observed | verified | verified_resolved | all three citations resolve to live headings at the right level |
| case_9d9fc78ade8e1e2db908bde2 | 1 (attempt_ph_f_20260801) | not_observed | verified | verified_resolved | 37,893 B, 2,107 B headroom, anchors into pipeline-notes verified |
| case_3341278b3799dc1663e891a7 | 1 (attempt_ph_c_20260801) | not_observed | verified | verified_resolved | check-ignore staging test, root-skip + unlink-patch pair, handler-iterating exit-code test |
| case_e12dcc08fe16ebc975933f78 | 1 (attempt_ph_g_20260801) | not_observed | verified | verified_resolved | all eleven enumerated sites clean; byte-budget derivation re-derived exactly (survivors outside the enumeration are new findings 1 and 13) |

Aggregate outcome: **passed** — every covered case resolved. No case stands at ≥3 attempts.

## Suggested CLAUDE.md Updates

### Known Issues Updates
- RESOLVED: all 15 pointer-hygiene cases (`verified_resolved` by this report's batch event) — re-derive the census line.
- Open cases after this round: the 9 pre-round cases, `case_10f717e7ecc66cab263a44fe` (impl round's process finding), plus the new cases this report's findings admission opens.

### Pattern Clarifications
- Key Conventions > record-required marker: state that the record must land as a fenced block in the registered report — a checked box with a true-but-unpasted conclusion failed the marker's purpose twice in one round (finding 7).

### New Patterns to Document
- Residue guard surface: an absence guard's scan list is part of the contract — name it explicitly, and treat `*/SKILL.md` + `CLAUDE.md` as live prose surfaces (findings 1, 13).

## Suggested Memory Updates
None — no new personal/feedback observations beyond what project memory already holds.

## Continuation facts

- **Exact verification receipt:** `run_pointer_hygiene_verify_20260801` / `art_pointer_hygiene_verify_20260801` covering all 15 guide cases at `git:f18a518362c033784c27f9b64274773225ea0734`; batch event and closing frontier in the CLI receipt.
- **Finding state:** fixes required — 14 findings (5 ⚠️, 9 💡), zero critical; all guide cases closed.
- **Boundary:** work verified at the named ref; locally integrated on `main`; not pushed, released, or deployed; no live claim.
