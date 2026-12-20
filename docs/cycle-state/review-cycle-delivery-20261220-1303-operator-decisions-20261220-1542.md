# Operator acceptance correction — B-19 inline test slots

**Status:** approved
**Operator:** Mateusz Koślacz, current Codex conversation
**Guide:** `docs/impl-guides/b19-inline-repair-low-iv-planner-report-kit-headroom-impl-guide-20261220-1303.md`
**Card:** `docs/impl-guides/b19-inline-repair-low-iv-planner-report-kit-headroom-impl-guide-20261220-1303.md#IMPL-1`
**Source finding:** `docs/audits/operator-findings-20261220-1240-b19-inline-repair-low-iv-planner-report-kit-headroom.md#OP-01`
**Recorded feedback:** `docs/impl-guides/b19-inline-repair-low-iv-planner-report-kit-headroom-impl-guide-20261220-1303-verify-report-20261220-1529.md`
**Instruction evidence:** Codex thread `01a29353-f26e-7672-bf52-169d085f4cf0`, user message at `2026-12-20T13:24:37.094Z`, UTF-8 SHA-256 `f5f1d44a202acc8bf9cc0daf3ebddb5cb5572b42313fd766085fd2467494e3a2`

## Operator instruction

> Operator correction on references/finding_guard.py (IMPL-1): do NOT add a hardcoded SHA exception (_INLINE_TEST_EDIT_BOUNDARY), _legacy flag, or git merge-base check for the two historical 2-test-file inline-repair commits. Replace that special case with the clean general two-slot rule in inline_repair_bound: at most one named primary file (<= 3 added and <= 3 removed, named by the finding — even when that primary file itself matches _INLINE_TEST_PATH) plus at most one supplementary test file (_INLINE_TEST_PATH, <= 3 removed, unbounded additions). That handles both historical and future test-subject repairs uniformly with zero legacy flags, zero hardcoded SHAs, and zero extra git subprocess calls. Update tests/test_finding_guard_2.py accordingly and continue the cycle.

## Accepted edge

A finding can name a test as its primary file, including an addition-only test. Once that file meets both three-line limits, it can be paired with one supplementary test matching the test-path predicate and removing at most three lines. Apply the same two-slot check at staged admission and committed repair validation. The guide's blanket exclusion of two test paths yields to this operator correction for IMPL-1. All other acceptance criteria carry forward.
