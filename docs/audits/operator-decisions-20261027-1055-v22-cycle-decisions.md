# Operator decisions — 16.9.0: pragmatic review v22 entry decisions

**Generated:** 2026-10-27 10:55:00
**Source:** `docs/audits/pragmatic-review-report-v22.md` (commit `8ded774a`).
- Mateusz, in this session on 2026-10-27: "przepuść to wszystko co podsumowaliśmy że chcemy zrobic w 16.9.0 przez pragmatic review, a następnie uruchom review cycle z delegowaniem standard i niżej do luny". For the Discweave fixes he also said: "Pobierz origin/codex/wip-discweave-toolkit-fixes-20261027 … porównaj je z v16.8.3 i kontynuuj od nich".
- Standing rules, carried verbatim in this session's launch prompt (SHA-256 `26bfb80669c3acf75627b045f7147c01f57791f3e7269cb90a0d86703affe933`): "nie pytaj tylko działaj" and "Bez efektu produkcyjnego nie ma zmiany".

**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `2f132ea30956559898412ccb9f84a2c004f30083`

## Context

v22 prices 20 findings for the 16.9.0 Review Cycle. Two of them change a behaviour an earlier operator decision or a reference contract fixed, so v22 asks for an operator row before they are carded:
- `CR-01` removes `launch-outcome`'s derived capture route. That route answered OP-03 of the 16.7.0 end-to-end report.
- `CR-03` stops a scoped outcome's non-achieved EFF from opening its own effect branch.

The coordinator takes v22's recommended option for each, as for G-107, G-109 and G-111.

Two of the other host's commits landed as direct commits before the cycle starts:
- `CR-18`'s whole proposal landed as `2f132ea30956559898412ccb9f84a2c004f30083`, cherry-picked from `7e69b1ba` on `mkoslacz/claude-skills` `codex/wip-discweave-toolkit-fixes-20261027`. Its two regression tests passed at that commit, as did `tests.test_round_evidence.RoundEvidenceTests` (110 tests). Ruff was clean.
- `CR-17`'s phase-contract half landed as `0b2a44c018f8bf12f591312d39c013899ac59237`, cherry-picked from `b0cc8b40`. `RoundCloseReplayTests` and `tests.test_review_cycle_phase_contract` passed (277 tests). The rest of `CR-17` stays a card: `reader_adjudications.SOURCE_ID` and the prefix census.

Evidence: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/v22/discweave/` and `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/landed-out/v22-cr18.txt`.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-113 | v22 `CR-01`: remove `launch-outcome`'s derived capture route, which reverses the 16.7.0 OP-03 outcome? | yes — remove it | `CR-01` as proposed. With neither `--collection` nor `--capture`, `launch-outcome` refuses before any step and names `--collection`, and resume's `next_action` names it. `--collection` stays the multi-run route OP-03 asked for. | Mateusz (standing instruction; recommended option taken by the coordinator, as G-107) | approved |
| G-114 | v22 `CR-03`: stop a scoped outcome's non-achieved EFF from opening its own effect branch? | yes | `CR-03` as proposed. The closing outcome's fresh reading owns every non-achieved scoped finding. The scoped-outcome reference sentence and its pinning unit change with the card. Committed scoped reports keep their bytes and refs. | Mateusz (standing instruction; recommended option taken by the coordinator, as G-107) | approved |
| G-115 | Close v22 `CR-18`, delivered by a direct commit before the cycle? | yes, `landed` | The row below. `CR-17` is not closed: its remaining half is carded. | Mateusz (standing instruction; recommended option taken by the coordinator, as G-112) | approved |

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v22.md#CR-18` | landed | Mateusz (G-115) | landed (G-115): capture records a tracked path under a symlinked parent as a deletion and never reads through the link, so a directory replaced by a symlink captures exactly the Git commit | the reading exits 1, or a capture of a directory replaced by a symlink differs from its commit again | `2f132ea30956559898412ccb9f84a2c004f30083` | `python3 -m unittest tests.test_round_evidence.RoundEvidenceTests.test_capture_matches_git_diff_when_tracked_directory_becomes_alias tests.test_round_evidence.RoundEvidenceTests.test_capture_never_reads_files_through_external_symlink_ancestors` | exit 0, `Ran 2 tests`, `OK` at `2f132ea30956559898412ccb9f84a2c004f30083` on 2026-10-27 |

## Handoff
- Source: `operator instruction in session, 2026-10-27`
- Scope: `docs/audits/pragmatic-review-report-v22.md#CR-18`
- State: `reviewed`
- Evidence: `2f132ea30956559898412ccb9f84a2c004f30083`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v22.md low --goal` for the 16.9.0 Review Cycle, under G-113 and G-114, with standard and economy cards delegated under X-06
