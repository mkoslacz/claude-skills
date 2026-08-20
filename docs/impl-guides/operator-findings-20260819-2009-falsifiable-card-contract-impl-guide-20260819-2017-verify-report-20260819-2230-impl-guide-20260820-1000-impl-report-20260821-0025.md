# Implementation Report — report-evidence metadata repair and re-attestation

**Delivery round:** 2 of 5

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md`
- **Source report:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230.md`
- **Goal doc:** none
- **First guide:** none
- **Parent cycle:** none
- **Severity floor:** low
- **Start profile:** default
- **Invocation mode:** repair
- **Verification feedback:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000-verify-report-20260820-2335.md`
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000-verify-report-20260820-2335.md`
- **Newest prior implementation evidence:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000-impl-report-20260820-2255.md`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01`, `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02`
- **Result commit:** `941e377b4b5216cf8adc2b6785affea98d15b47b`
- **Toolkit version:** 10.0.0
- **Runtime and workspace mode:** Codex collaboration API; shared working directory; one sequential, report-only repair workstream.
- **Reasoning tier applied:** Workstream A: `high`, `default` profile, resolved to `gpt-5.6-sol` at `ultra` effort supplied per agent.
- **Agent bases:** `78109e1dcc19521591b2e31c55ca17ad36b2518b`; exact expected clean base, so recovery was not needed.
- **Repair admission:** executable phase oracle admitted the exact two-card selection against the exact feedback head as delivery round 2/5; the pending attempt named no other card.
- **Baseline tests:** `tests.test_report_content_contract` 107/107 on the clean repair base.
- **Final tests:** `tests.test_report_content_contract` 107/107; complete Python 1257/1257; Node retry 357 total (353 pass / 4 skip / 0 fail) on Node 22.22.3.
- **Branch coverage (changed files):** N/A — no code changed; global documented floors passed at 94/90/84/85.
- **Mutation score (changed files):** N/A — no configured score for a report-only repair; the ten Card-walk changes below each made its named assertion fail and each restored to green.
- **Managed-probe capacity evidence:** not applicable — no managed workspace was allocated for this report-only repair.
- **Managed-probe owner closeout:** not applicable — no owner was opened.
- **Source-integrity evidence:** before the report write, `HEAD` was `78109e1dcc19521591b2e31c55ca17ad36b2518b`, status was empty (`sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`), and the index hash was `sha256:94ce555927412aeee788af9f56e7f5f35d9ac7c245741f35c30f2e30a8fe1f28`. Worktree count beyond the primary checkout: 0 (`git worktree list --porcelain | grep -c '^worktree ' | awk '{print $1 - 1}'`); `impl-save/*` tag count: 0 (`git tag -l 'impl-save/*' | wc -l`); `worktree-wf_*` branch count: 0 (`git branch --list 'worktree-wf_*' | wc -l`). Source hashes remained `211932ab18c2d2b6a77b2e24187135b2e0a68ea845c922359728893637f886f1` (`references/review-lifecycle.md`), `7faf0f0ac8134377f02ff0a8c497b05b9843cede1d43399f785bdf07bf6b4436` (`start-impl/SKILL.md`), `720c8095286894d2e9d34a9c228a4cba93e31ec69ba6104c5ce883d926b407ad` (`impl-verify/SKILL.md`), and `6e21e218e39b5824571c092d85f77cd38969a55ebe722da23d38168fedcc56db` (`tests/test_report_content_contract.py`). Read-only measurements also found refs hash `sha256:cb7cdfb389353cf0f3937f89207c569739fbcebc41589017a240a2d15cf57760`, local-config hash `sha256:27d3e06bc3a3e94fd0973382fc8ffc79474325c8d94206cf7b64fe54f23be4f0`, and global-config hash `sha256:61466bfb34c8cd8139aa4c73fe9742400c4cdd198bbd305499b1ecb161213b62a`. No Git state operation occurred.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` returned `managed_registered_count: 0`, `managed_path_count: 0`, `allocated_bytes: 0`, `logical_bytes: 0`, `private_object_stores: []`, `duplicate_owners: []`, and `violations: []`.
- **Total cards:** 2 | ✅ 2 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none — the repair re-attests both cards but changes only their report metadata.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01` | implemented | `941e377b4b5216cf8adc2b6785affea98d15b47b`; five fresh Card-walk changes each made the named canonical-payload assertion fail, restored green, and the 107-test contract module plus the complete gates passed. |
| `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02` | implemented | `941e377b4b5216cf8adc2b6785affea98d15b47b`; five fresh Card-walk changes each made the named produced-report assertion fail, restored green, and the 107-test contract module plus the complete gates passed. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `IMPL-01 edge 1` — newline and table delimiter round-trip exactly | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01` | `tests.test_report_content_contract.CanonicalProbePayloadEvidenceTests.test_multiline_and_literal_table_delimiter_round_trip_exactly` | table-safe unpadded base64url output → the same output with a literal delimiter appended | `match` — green baseline; one named failure after application; green after restoration. |
| `IMPL-01 edge 2` — duplicate old text needs unique context | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01` | `tests.test_report_content_contract.CanonicalProbePayloadEvidenceTests.test_duplicate_atomic_old_is_replayable_only_with_unique_context` | contextual before + old + after uniqueness → atomic old-only uniqueness | `match` — green baseline; one named failure after application; green after restoration. |
| `IMPL-01 edge 3` — omitted representation fails closed | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01` | `tests.test_report_content_contract.CanonicalProbePayloadEvidenceTests.test_omitted_or_ambiguous_representation_fails_a_probe_row` | ellipsis rejected → ellipsis synthesized into a payload object | `match` — green baseline; one named failure after application; green after restoration. |
| `IMPL-01 scenario Unit` — complex or repeated text is canonical-only | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01` | `tests.test_report_content_contract.CanonicalProbePayloadEvidenceTests.test_summaries_ellipsis_and_flattened_payloads_are_not_canonical` | flattened old-to-new summary rejected → flattened summary accepted | `match` — green baseline; one named failure after application; green after restoration. |
| `IMPL-01 scenario Integration` — staged malformed report is post-rule | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01` | `tests.test_report_content_contract.CanonicalProbePayloadEvidenceTests.test_index_visible_uncommitted_probe_report_is_post_rule_and_fails_closed` | HEAD/index subject union → empty staged corpus | `match` — green baseline; three named shape subtests failed after application; green after restoration. |
| `IMPL-02 edge 1` — prose mention is not a section | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02` | `tests.test_report_content_contract.ProducedReportSectionContractTests.test_parser_rejects_prose_and_incomplete_tables_but_accepts_the_mandated_form` | exact heading plus readable table → backticked prose mention accepted | `match` — green baseline; one named failure after application; green after restoration. |
| `IMPL-02 edge 2` — heading without table fails | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02` | `tests.test_report_content_contract.ProducedReportSectionContractTests.test_parser_rejects_prose_and_incomplete_tables_but_accepts_the_mandated_form` | heading requires mandated table → any leading exact heading accepted | `match` — green baseline; one named failure after application; green after restoration. |
| `IMPL-02 edge 3` — immutable pre-rule reports remain baseline | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02` | `tests.test_report_content_contract.ProducedReportSectionContractTests.test_pre_rule_reports_are_baseline_not_illegal_rewrite_targets` | Git-derived post/pre partition → partitions swapped | `match` — green baseline; both role subtests failed after application; green after restoration. |
| `IMPL-02 scenario Unit` — incomplete synthetic table is rejected | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02` | `tests.test_report_content_contract.ProducedReportSectionContractTests.test_parser_rejects_prose_and_incomplete_tables_but_accepts_the_mandated_form` | exact mandated columns → one-column table accepted | `match` — green baseline; one named failure after application; green after restoration. |
| `IMPL-02 scenario Integration` — staged missing section is inspected | `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02` | `tests.test_report_content_contract.ProducedReportSectionContractTests.test_index_visible_uncommitted_reports_are_subjects_before_their_commit` | staged subject partition → uncommitted subjects dropped | `match` — green baseline; both role subtests failed after application; green after restoration. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Architectural changes

None. The result commit remains the existing in-memory, Git-bound report contract; this repair adds
only a corrected immutable implementation report.

## Quality gates

- Targeted: `python3 -m unittest tests.test_report_content_contract` → 107/107 in 51.252 s.
- Python under Node 22.22.3 on `PATH`: 1257/1257 in 873.692 s; documented floors 94/90/84/85;
  finding guard 701 findings / 487 cards / 120 open; payload budget, Ruff, mypy, and shellcheck passed.
- Node 22.22.3 / npm 10.9.8: `npm ci` and normalized audit passed with zero vulnerabilities and
  zero advisory paths. The first `npm run test` ended 352 pass / 1 fail / 4 skip: only
  `the local coverage package command emits independently verifiable explicit and default receipts`
  failed when its nested child returned status 1 after 143.844 s (captured transcript digest
  `sha256:e2605dbf4fbc3d8bc3233bc2c858bfcce7c64cc68dc900b2c98457b66e691d55`). Direct
  `npm run test:coverage` then passed with a 357-test receipt and evidence digest
  `sha256:644d9991a64d5790d513f75247175082874320b8d2a04f27efb2ca0f94fffe79`; one isolated
  `timeout 900 npm run test` retry passed 357 total / 353 pass / 4 skip / 0 fail in 92.798 s.
  `npm run format:check` and `npm run lint` passed.

## Warnings

The initial Node package run failed only in its nested coverage-receipt subtest. Its failure is
retained above beside the direct coverage result and the one allowed isolated full retry; it was
not hidden by reporting only the later green run.

## CLAUDE.md Changes Made

None.

## Deviations from plan

The committed predecessor implementation report
`docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000-impl-report-20260820-2255.md`
is preserved as an immutable invalid predecessor. It added prose to two literal `none` tuple values
and named a `First guide` for a standalone package; it is not reused as evidence for this repair.
No code change was needed: the blocker concerned report identity, so the repair re-attested all ten
guide bullets against result commit `941e377b4b5216cf8adc2b6785affea98d15b47b` and records the exact
standalone tuple. Staged-only report-content checks and the staged lossless check remain with the
orchestrator that stages this frozen report, because this workstream was explicitly forbidden from
changing Git state.

## Failed / skipped cards

None.

## Follow-up

- **Verify next:** in a fresh session run `/impl-verify docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000-impl-report-20260821-0025.md`.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md`
- Scope: `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-01`, `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md#IMPL-02`
- State: implemented
- Evidence: `941e377b4b5216cf8adc2b6785affea98d15b47b`; ten fresh Card-walk changes each produced a named failing assertion and restored green; Python 1257/1257; Node retry 357 total / 353 pass / 4 skip / 0 fail on Node 22.22.3.
- Next: `/impl-verify docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000.md docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230-impl-guide-20260820-1000-impl-report-20260821-0025.md`
