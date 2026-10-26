# Operator decisions — 16.8.1: pragmatic review v19 delivered without a card

**Generated:** 2026-10-26 08:20:00
**Source:** `docs/audits/pragmatic-review-report-v19.md` (commit `e66f43a84918639d4dcdc28aa343dd37c245cfee`). Mateusz's standing rules for this toolkit, carried verbatim in this session's launch prompt (SHA-256 `26bfb80669c3acf75627b045f7147c01f57791f3e7269cb90a0d86703affe933`): "nie pytaj tylko działaj" and "Bez efektu produkcyjnego nie ma zmiany". His rule of 2026-10-22: a toolkit defect found during delivery is judged by `pragmatic-review` and admitted into the version being built.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `1d4f2c59c7301987675bc2593aa5581ee086be21`

## Context

16.8.0 was released at `6ae8c3f8` with its cycle complete, so there is no running cycle to admit v19 into. The defect blocks both of the asystent-2 consumer's held protected verifications and has no workaround. The cut-off that queues a defect for the next minor version applies only to one that has a workaround (G-105, G-106). The recommended option is a patch release, as 16.1.1, 16.1.2, 16.3.1 and 16.3.2 were.

v19's patch landed as a direct commit at `1d4f2c59c7301987675bc2593aa5581ee086be21` (`tools/context_packet.py`, `tools/launch_preconditions.py` and their two test modules). On the patched tree, `tests.test_context_packet`, `tests.test_launch_preconditions`, `tests.test_report_preflight` and `tests.test_protected_runtime_record` passed (313 tests), and ruff and mypy were clean. The production effect was measured on the consumer's own inputs: asystent-2's I0b-1 `launch-verify`, with the same argv and the toolkit from this worktree (`--out` in a scratch directory, no dispatch), ended `ok` with all 11 steps `ok`. The repository stayed at `490c199e` with an empty status. Evidence: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/v19/out/launch-verify-fixed/launch-verify.json`. The row below was read with v19's own `Read how` at `1d4f2c59c7301987675bc2593aa5581ee086be21` on 2026-10-26, in a disposable `git clone --shared` whose status was empty afterwards. Evidence: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/landed-out/v19-cr01.txt`.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-107 | Where does v19 go, now that 16.8.0 is released? | patch release 16.8.1 | v19 `CR-01` only. It is a direct commit closed `landed` by the row below and released as 16.8.1 behind the full published gate. G-105 and G-106 stay queued for 16.9.0. | Mateusz (standing instruction; recommended option taken by the coordinator) | approved |
| G-108 | Close pragmatic review v19's finding, delivered without a card? | yes, `landed` | The row below. | Mateusz (G-107) | approved |

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v19.md#CR-01` | landed | Mateusz (G-107) | landed (G-107): the protected readers read a canonical source tuple through a `docs/plumbrule/` artifact root, so readiness and the payload no longer refuse a committed artifact | the reading exits 1, or a `docs/plumbrule/` consumer's `launch-verify` refuses a canonical tuple path again | `1d4f2c59c7301987675bc2593aa5581ee086be21` | `python3 -m unittest tests.test_launch_preconditions.ManagedCodexLauncherTests.test_report_readiness_reads_a_canonical_tuple_under_docs_plumbrule tests.test_context_packet.LosslessContextPacketTests.test_protected_payload_reads_a_canonical_tuple_under_docs_plumbrule` | exit 0, `Ran 2 tests`, `OK` at `1d4f2c59c7301987675bc2593aa5581ee086be21` on 2026-10-26 |

## Handoff
- Source: `operator instruction in session, 2026-10-25`
- Scope: `docs/audits/pragmatic-review-report-v19.md#CR-01`
- State: `reviewed`
- Evidence: `1d4f2c59c7301987675bc2593aa5581ee086be21`
- Next: release 16.8.1 behind the full published gate, then notify asystent-2 to rerun I0b-1 and I0a `launch-verify`
