# Implementation Verification Report

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide / attempts / cases:** `artifact_pc_verify_plan_20260728` at `sha256:4c63e3777d9ea9be12cfc0341eb32bc88a5cdbaa584d63ec76ddf1c5c43ea360`, producing run `run_pc_verify_plan_20260728` / `attempt_pcv_a_request_defaults` / `case_afa70a753ea3422cdc8a4763`; guide scope 1; outstanding before this run 1, after it 0
- **Verification run / artifact:** `run_pd_pcv_verify_20260728` / `art_pd_pcv_verify_20260728`
- **Verified ref set:** `repo_claude_skills` / `toolkit` → head, tree and content digest all `sha256:b68e01fb82d5d5c0424551bda5ad9a3d9b06e99d6e90a9b3d7faa917884a954e`
- **Graph frontier:** `evt_pd_v5v_verification_recorded` before this report's verify events
- **Authority:** only this report's passed `verification_recorded` event may set
  the listed case to `verified_resolved`; it is not merge, deploy, or live proof.

## Semantic retrieval
- **Semantic summary:** Verifies the single pipeline-contract verification-finding card at `sha256:b68e01fb…` — the silent-default inventory the earlier DoD skipped is complete and, re-derived independently here, returns 9 sites (8 silent, 1 alias) with 0 unguarded and 0 exemptions; both previously unexamined handlers were reproduced through the real CLI and now refuse an unknown key; the guard is a containment-based absence test over the whole file, mutation-probed both by the implementer and again here.
- **Delivery state:** verified. `verified` means this report's checks passed; it does not mean merged, pushed, or deployed.
- **Provenance:** guide `docs/impl-guides/pc-verify-findings-artifact_pc_verify_plan_20260728.md`@`sha256:b68e01fb…`; implementation report `docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md`@`sha256:22226b72e5ac1c28640a9491746445f0d906de160e884ff7e496db402a459c2b`; verification — 590 tests OK (10 of them `SilentRequestDefaultInventoryTests`), `ruff` clean, `mypy` clean over 13 files, coverage 77.5% with `lineage/cli.py` at 92.0%, `lint --root .` complete with `document_integrity` 69/69 verified, plus the reproductions and probe recorded below.
- **Live/deployment boundary:** not checked for deployment; nothing was pushed, merged upstream or deployed by this run. No live URL exists.
- **Retrieval terms:** silent request default inventory complete; absence test by containment; unknown key refused at ingest-findings; unknown key refused at ingest-merged-review; alias distinguished from silent default

## Verification moment
- **Date:** 2026-07-28 22:40:48
- **Branch:** main
- **Commit:** 6cc72e836d6b554c0c03ac1f395955f074d7ce39 — docs: record the process-debt round's implementation report and round-3 receipt
- **Impl guide:** docs/impl-guides/pc-verify-findings-artifact_pc_verify_plan_20260728.md
- **Source reports:** docs/impl-guides/pipeline-contract-verify-artifact_pc_verify_report_20260728.md (the guide's source); docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md (the attempt's implementation report)
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 1.24.0

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 1 |
| ✅ Implemented | 1 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 6 |
| DoD points met | 6 (100%) |
| Tests required | 3 scenarios (per-site behaviour, absence test, mutation) |
| Tests existing | 10 in `SilentRequestDefaultInventoryTests`, plus 14 others in the same commit |
| Tests passing | 590 / 590 |
| Branch coverage (changed files) | `lineage/cli.py` 92.0%; 77.5% total |
| Mutation score (changed files) | N/A — quality tier 2. 5 probes by the implementer, 1 re-run here |
| New findings (holistic audit) | 0 |

## Completion score: 100%

(1 implemented + 0 partial) / (1 − 0) × 100.

---

## Per-card verification

### IMPL-1: Finish the silent-default inventory and guard it — ✅

**Status:** The inventory is complete and mechanised; the guard is an absence test over the whole file rather than a fix in the touched function; the scope was widened past the card's own wording where the card's wording would have missed a live class of site.

**DoD checklist:**
- [x] All three unlisted sites examined and the finding for each recorded, including "this one is safe, because…" — the commit body of `1daa546` records each with its actual outcome: `ingest-findings` with the table under `Findings` returned `status: complete`, exit 0, zero cases and the warning `FINDINGS_ALREADY_ADMITTED` — it did not lose the list quietly; `ingest-merged-review` with rows under `presentation_row` over two sources that found nothing returned `complete`, `appended: true` and a merge receipt with an empty presentation projection; `ingest-merged-review` with the sources misnamed was already refused at `MISSING_REF:source_artifacts`, because a merge of fewer than two sources is not a merge — never exploitable, so a finding rather than a fix. Two of the three were **re-reproduced during this verification** through the real CLI on a scratch root: `UNKNOWN_FINDINGS_REQUEST_KEY:Findings` and `UNKNOWN_MERGED_REVIEW_REQUEST_KEY:presentation_row`, both `status: invalid`
- [x] Each fixed or exempted with a stated reason; no site left undecided — **re-derived independently at the verified ref** by running the test module's own classifier over `lineage/cli.py`: 9 sites, of which 8 are silent defaults (all whitelist-protected) and 1 is the frontier alias; `SILENT_REQUEST_DEFAULT_EXEMPTIONS` is `{}` and `unguarded_request_defaults(...)` returns `[]`. Every `[]` default stays, decided per site: an empty retained findings set is truthful on re-admission, and an empty row list over sources that found nothing is legal by the coverage rule. The guard is about the unknown key, never about emptiness — which is exactly the card's second edge case
- [x] An absence test asserts the property across every silent default in `lineage/cli.py`, by containment rather than a hard-coded count — `test_no_silent_request_default_is_left_unguarded` ("The absence assertion: no offender anywhere in the file"), and `test_the_three_sites_this_card_was_opened_for_are_classified_and_protected` ("Containment, by symbol and key — never by line number or by count"). The card said the count would change and it already has: the card named five sites, the classifier finds nine
- [x] The absence test is mutation-checked, and the failure names the site — **re-probed here**: inserting a scratch `def _probe_scratch(request): request.get("scratch_unguarded_key", [])` into `lineage/cli.py` turns `test_an_unguarded_default_in_a_new_handler_is_named` and `test_no_silent_request_default_is_left_unguarded` red, and the failure message names `('_probe_scratch', 'scratch_unguarded_key')` — the site, not just a count. Restored byte-for-byte; the tree digest re-verified at `sha256:b68e01fb…` afterwards
- [x] Reproductions recorded with actual command output, not described — yes, in the commit body, and re-run here
- [x] Suite passes; `ruff` and `mypy` clean — 590 OK, both clean; `SilentRequestDefaultInventoryTests` 10/10

**Tests:** Unit ✅ 10 in the guard class alone. Three of them are guards on the guard and are the reason this card's evidence holds up: `test_the_scan_is_not_vacuously_empty` ("A broken matcher would make every assertion above pass"), `test_no_exemption_survives_the_site_it_names_disappearing` ("A stale exemption is how the list drifts back into a hand-kept copy"), and `test_every_exemption_carries_a_reason`. `test_the_frontier_alias_is_not_a_silent_default` closes the card's first edge case by classifying `request.get("expected_graph_heads", request.get("expect"))` as an alias and asserting it is **not** flagged.

**Architecture:** ✅ `lineage/cli.py` and `tests/test_lineage_v4_validation.py`, exactly the workstream's ownership. Step 4 of the card — coordinate with `case_81ea1b57ec63ff54ac0b1381`, reuse its mechanism, build no second one — was followed: the same `unread_request_key_reasons` / `emit_unread_request_key_refusal` pair serves all four handlers, three constants and one call each, and no new function was introduced.

**Notes — the scope was widened past the card, correctly.** The card bound the guard to `request.get(<key>, [])` and `request.get(<key>, {})`. The implementation widened it to the three `source_available` scalar defaults, which fail *open* rather than empty and would have sat outside a literal reading of the card. That is the card's own lesson — "a fix that names its sites will be incomplete" — applied to the card itself, and it is why the re-derived inventory returns nine sites rather than five.

---

## Holistic audit

### Consistency across cards — ✅

This guide has one card, so cross-card consistency is entirely cross-*guide*: `lineage/cli.py` is touched by this card, by pc-process IMPL-1 and by v5-verify IMPL-1. All three landed in different regions of the file, the sequential-round ordering the guides prescribed was honoured, and the result is one shared whitelist mechanism rather than three — confirmed by re-deriving the classification above, which finds every handler protected by the same pair of helpers.

### Regressions — ✅

590 tests pass; `ruff` and `mypy` clean; `lint --root .` complete. The change makes the CLI strictly more refusing, and the legal paths it must not break — an empty `findings` list for a review, an empty presentation row set over sources that found nothing — are each pinned by their own test.

### Missed aspects — ✅

The guide's source report carried one finding and it became this card. The residual the implementation measured — the legacy-bootstrap family forwarding the whole request dict downward without a whitelist, which is genuinely outside `lineage/cli.py`'s ingest handlers — is row 5 of `art_pd_impl_report_20260728`'s findings table and is deliberately not restated here.

### Implementation cleanliness — ✅ (with the round-wide clock defect noted in `art_pd_v5p_verify_20260728`)

No debug code, no TODOs, no commented-out blocks. `SILENT_REQUEST_DEFAULT_EXEMPTIONS` is empty and carries a comment explaining why it exists anyway — the exemption route is exercised by a test even though no live site needs it, so the route is proved rather than merely declared.

### Quality metrics — ✅

`lineage/cli.py` at 92.0% branch coverage, the highest of the modules this round touched, and the file this card owns. Total 77.5% against `fail_under=73`. The commit added 720 lines of test against 151 lines of source.

### Security & performance of new code — ✅

The change refuses input that was previously read past — a reduction in silent-failure surface with no new attack surface. The key check is a set membership test per request, run once at the CLI boundary. No new inputs, endpoints, authorization surfaces, queries or retries.

---

## Findings (sorted by severity)

None. The round-wide findings of this verification round are recorded once, in
`art_pd_v5p_verify_20260728`
(`docs/impl-guides/v5-process-verify-art_pd_v5p_verify_20260728.md`); restating
one here would open a second case beside it.

## Recommendation

✅ **Implementation complete** — the card is implemented, 6 of 6 DoD points met,
no findings. This card is the one whose whole subject was a DoD bullet skipped by
an earlier round, and it is the most thoroughly evidenced card of the twenty:
the inventory is mechanised rather than written down, the guard is an absence
test rather than a fix, and both survive re-derivation from source. This guide's
iteration can be closed.

## Case outcomes

| Case | Attempts | Observation | Evidence state | Case outcome | Reason / exact proof |
|------|----------|-------------|----------------|--------------|----------------------|
| `case_afa70a753ea3422cdc8a4763` | 1 (`attempt_pcv_a_request_defaults`, `hyp_1d1c4892ce48568b`) | not_observed | verified | verified_resolved | IMPL-1; inventory re-derived at the verified ref → 9 sites, 8 silent all whitelist-protected, 1 alias, exemptions `{}`, unguarded `[]`; live CLI reproductions `UNKNOWN_FINDINGS_REQUEST_KEY:Findings` and `UNKNOWN_MERGED_REVIEW_REQUEST_KEY:presentation_row`; absence test mutation-probed here — a scratch unguarded default is named by symbol and key; `SilentRequestDefaultInventoryTests` 10/10 |

The single covered case resolves, so the aggregate `verification_recorded`
outcome is `passed`. `outstanding_case_ids` before this run was that one case;
after it, none. The case carries no `history_incomplete` and stands at its first
attempt.

## Suggested CLAUDE.md Updates

### Known Issues Updates
- **RESOLVED — remove:** `case_afa70a753ea3422cdc8a4763`. With this report, all 20 attempted process cases of the 2026-07-28 round are `verified_resolved` and the only cases left open on the graph are the four prototype-loop capability cases, which belong to a different guide. Re-derive both Known Issues sections from the graph rather than editing them.

### PI Additions
- **Gotchas — the fourth instance closes with a mechanism, not a list.** The recorded pattern "a fix that names its sites will be incomplete, and the guard is an absence test" now has its strongest worked example: the card named five sites, the implementation's classifier finds nine, and the extra four are a *different shape* of default (fail-open scalars) that a literal reading of the card would have missed. The durable form is a classifier over the source plus an absence assertion plus a non-vacuity test on the classifier itself — all three, because the first two both pass when the matcher is broken.

### Pattern Clarifications
- **Writing Skills:** when a card's DoD asks for an inventory, the inventory belongs in code as a derivation, not in the report as a list. A list in a report is what got skipped and produced this case in the first place.

## Suggested Memory Updates

**feedback — an exemption route with no live exemptions is still worth building,
if a test exercises it.** This card's `SILENT_REQUEST_DEFAULT_EXEMPTIONS` is
empty, and three tests exist for it anyway: one accepts an exemption with a
reason, one refuses an exemption without one, and one fails when an exemption
names a site that no longer exists.

**Why:** the first real exemption will be added under time pressure by someone
who did not write this. The route being proved in advance is what stops it being
worked around with a comment.

**How to apply:** when a guard needs an escape hatch that nothing currently uses,
build and test the hatch anyway — but assert it stays honest (a reason is
mandatory, a stale entry fails) so the empty case does not decay into a
hand-kept list.

## Next step

No findings to plan from this report. The round's four round-wide findings are in
`art_pd_v5p_verify_20260728`; run
`/impl-guide docs/impl-guides/v5-process-verify-art_pd_v5p_verify_20260728.md`
in a new session with that exact artifact and the graph frontier this run leaves.
