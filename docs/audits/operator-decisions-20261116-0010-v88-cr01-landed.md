# Operator decisions — v88 CR-01 admitted into 16.12.14, repaired inline and closed landed

**Generated:** 2026-11-16 00:10:00
**Source:** the standing operator instructions G-162 ("rob co potrzebne dla tamtej sesji przez pragmatic review, decyzje odkladaj na pozniej, a teraz rob co trzeba i wydawaj kolejne wersje") and G-175 (no release multiplication), applied by the coordinator; for Mateusz's review
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `0e7f76ea32a7901390cfe96e954c3cc9d1278589`

## Context

The 16.12.14 release gate at `5b76a876` read `Ran 6021 tests in 3797.2s across 124 modules (1 failed)`: `tests.test_delivery_flow_e2e_2`'s teardown read a concurrent `tests.test_workflow_codex` fixture directory as a toolkit checkout change, the second such measurement. `docs/audits/pragmatic-review-report-v88.md` traced it (CR-01) and named 19 sibling sites without a recorded failure (CR-02).

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-252 | Route for `docs/audits/pragmatic-review-report-v88.md#CR-01` and `#CR-02` | CR-01 is admitted into 16.12.14 (add-to-cycle, standing G-162/G-64) and repaired inline; CR-02 is queued for the next version's pragmatic package | CR-01's inline commit and its `landed` row below; CR-02 stays open | coordinator under G-162 and G-175; for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v88.md#CR-01` | landed | coordinator under G-162 (G-252) | landed (G-252): `DelegatedRunFixture.setUp` takes its records root from `evidence_retention.provision_kind(fixtures.ROOT, "scratch")`, the excluded work root, instead of `tests/`, so it never appears in the checkout status the delivery-flow teardown compares | a whole-tree gate again fails a teardown on a `tests/.workflow-fixture-` status line | `0e7f76ea32a7901390cfe96e954c3cc9d1278589` | From the toolkit root, with nothing else running against the checkout: `python3 -c "from pathlib import Path; from tests import test_delivery_flow_e2e as e, test_workflow_codex as m; b=e.git(e.ROOT,'status','--porcelain'); t=m.DelegatedRunFixture(); t.setUp(); (Path(t.records_root)/'probe').write_text('x'); a=e.git(e.ROOT,'status','--porcelain'); t.doCleanups(); print(len(e._new_status_lines(b,a)))"` | At `0e7f76ea32a7901390cfe96e954c3cc9d1278589^`: `1`. At `0e7f76ea32a7901390cfe96e954c3cc9d1278589`: `0` |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v88.md`
- Scope: `docs/audits/pragmatic-review-report-v88.md#CR-01`
- State: `reviewed`
- Evidence: `0e7f76ea32a7901390cfe96e954c3cc9d1278589`
- Next: `none`
