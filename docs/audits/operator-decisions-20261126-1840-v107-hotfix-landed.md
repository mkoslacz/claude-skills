# Operator decisions — v107 shipped first, as the 16.12.28 hotfix from main, and closed landed

**Generated:** 2026-11-26 18:40:20
**Source:** Mateusz's answer in this session's chat on 2026-11-26 to a /guide-me walkthrough, quoted verbatim: "D1-A" (a hotfix from main `98f0b744`: 16.12.28 carries v107 only, guardian mode moves to 16.12.29), after the consumer session cr-v4-cycle relayed his "F1-B - napisz im" (ship v107 before the guardian-mode steps); it supersedes the timing in G-298 (v107 after the guardian-mode closing outcome), recorded on the development branch `claude/delivery-overhead-cuts-20261013`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-hotfix-16128`, branch `claude/hotfix-16128-v107`, head `57a7bdb56d45332648a0c34595966bf9f54df92a`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-304 | When and from which base does the v107 fix ship? | now, as 16.12.28, a hotfix from main `98f0b744` carrying only `docs/audits/pragmatic-review-report-v107.md` and its fix through `--commit-index --targeted-gate` (the P1 clause of `references/inline-repair.md`); guardian mode follows as 16.12.29 (D1-A) | the commit below, its two `landed` rows and the 16.12.28 release | Mateusz ("D1-A", 2026-11-26) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v107.md#CR-01` | landed | Mateusz (G-304, "D1-A") | landed (G-304): `admit` no longer counts a same-delivery-round `implement` observation as a spent initial attempt | a consumer ledger with an in-round `implement` O(n) is again refused a feedback-initial repair or the next planned wave | `57a7bdb56d45332648a0c34595966bf9f54df92a` | From the repository root run `python3 -m unittest tests.test_inner_redispatch.InRoundImplementObservationTests.test_an_in_round_implement_observation_keeps_the_unspent_cap` — an exact structural reading: unittest's own result line | At `57a7bdb56d45332648a0c34595966bf9f54df92a^`: `FAILED (errors=1)`. At `57a7bdb56d45332648a0c34595966bf9f54df92a`: `OK` (the commit's targeted gate, `Ran 3594 tests in 365.9s across 63 modules (0 failed)`) |
| `docs/audits/pragmatic-review-report-v107.md#CR-02` | landed | Mateusz (G-304, "D1-A") | landed (G-304): at an unspent cap `amend` names the next repair cycle instead of the observe route | an `amend` refusal at an unspent cap again directs an observation | `57a7bdb56d45332648a0c34595966bf9f54df92a` | From the repository root run `python3 -m unittest tests.test_inner_redispatch.InRoundImplementObservationTests.test_an_unspent_cap_amendment_names_the_next_repair_cycle` — an exact structural reading: unittest's own result line | At `57a7bdb56d45332648a0c34595966bf9f54df92a^`: `FAILED (errors=1)`. At `57a7bdb56d45332648a0c34595966bf9f54df92a`: `OK` (the commit's targeted gate, `Ran 3594 tests in 365.9s across 63 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v107.md`
- Scope: `docs/audits/pragmatic-review-report-v107.md#CR-01`, `docs/audits/pragmatic-review-report-v107.md#CR-02`
- State: `reviewed`
- Evidence: `57a7bdb56d45332648a0c34595966bf9f54df92a`
- Next: `none`
