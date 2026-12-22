# Operator decisions — v177 CR-01 and v178 CR-01 admitted into the 16.13.7 hotfix, repaired inline and closed landed

**Generated:** 2026-12-22 20:40:41
**Source:** standing authorizations only, no fresh operator answer: G-287 and G-288 (`docs/audits/operator-decisions-20261125-2326-guardian-mode.md`), G-162, G-175, and the inline-repair authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01`. Reported over the guardian bridge by the `agentic-book-parser` cycle (`a4568cdbbc55f7c1`, `fc03eb5daa3d0528`) and the `operating-system-brain` cycle (`fb5354bde91e1e1a`), both blocked at 16.13.6.
**Target:** branch `guardian/packet-comment-detection-20261222`, head `6d9430717b1522e72e9f5dd1eb6f0d1d0d7e51c2`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-462 | Route for `docs/audits/pragmatic-review-report-v177.md#CR-01` | admitted into the 16.13.7 hotfix, repaired inline (inside the bound: `tools/context_packet.py` +3/−2 plus an adds-only test) and closed `landed` | the commit below and its `landed` row | guardian under G-287, G-162 and the inline-repair standing authorization | approved |
| G-463 | Route for `docs/audits/pragmatic-review-report-v178.md#CR-01` | admitted into the same hotfix under G-175's one release per batch, repaired inline (inside the bound: `tools/round_close.py` +2/−0 plus an adds-only test) and closed `landed` | the commit below and its `landed` row | guardian under G-287, G-162 and the inline-repair standing authorization | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v177.md#CR-01` | landed | the inline-repair standing authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01` (G-462) | landed (G-462): the packet parser refuses only a comment its CommonMark parse finds, so an arrow or a comment opener quoted as code no longer refuses the document; block, inline, table-cell and list-item comments still refuse | a document without a real HTML comment is refused as one, or a real comment is accepted | `1dad4ce74a87870d7383bc7911d4411ec40c4bd8` | `git grep -lE '"-->"' -- 'references/*.py' 'tools/*.py'` from the toolkit root | At `1dad4ce74a87870d7383bc7911d4411ec40c4bd8^`: `tools/context_packet.py`, `tools/worker_terminal_record.py` (2 instances). At `1dad4ce74a87870d7383bc7911d4411ec40c4bd8`: `tools/worker_terminal_record.py` (the 1 recorded exception). The commit's targeted gate read `Ran 5462 tests in 949.3s across 126 modules (0 failed)` |
| `docs/audits/pragmatic-review-report-v178.md#CR-01` | landed | the inline-repair standing authorization `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01` (G-463) | landed (G-463): a closing outcome may re-read an inline-landed `IV-` or `EFF-` ref of its own cycle's reports; every lineage ref stays required, and another root's ref, a foreign IV and an untrailered ref still refuse | a closing outcome that re-reads an inline repair of its own cycle is refused again | `6d9430717b1522e72e9f5dd1eb6f0d1d0d7e51c2` | `python3 -m unittest tests.test_round_close_outcome_resume.InlineLandedReReadTests.test_a_roots_outcome_may_re_read_an_inline_landed_iv_of_its_own_cycle` from the toolkit root; the observable is unittest's own result line, an exact structural reading | At `6d9430717b1522e72e9f5dd1eb6f0d1d0d7e51c2^`: `FAILED (errors=1)` (the test is absent). At `6d9430717b1522e72e9f5dd1eb6f0d1d0d7e51c2`: `OK`. The commit's targeted gate read `Ran 4740 tests in 853.9s across 121 modules (0 failed)` |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v177.md`, `docs/audits/pragmatic-review-report-v178.md`
- Scope: `docs/audits/pragmatic-review-report-v177.md#CR-01`, `docs/audits/pragmatic-review-report-v178.md#CR-01`
- State: `reviewed`
- Evidence: `1dad4ce74a87870d7383bc7911d4411ec40c4bd8`, `6d9430717b1522e72e9f5dd1eb6f0d1d0d7e51c2`
- Next: `none`
