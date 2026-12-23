# Operator decisions — v185 CR-01 and v186 CR-01 repaired by one direct commit and closed landed

**Generated:** 2026-12-23 12:41:31
**Source:** three operator messages, each read by this session in the transcript or document named here, and a commission by the coordinating session (tmux `plumbrule-review`) of 2026-12-23. (1) 2026-12-22, tmux `plumbrule-review`, quoted in `docs/specs/source-repair-program-20261222-2140.md` on branch `claude/p1-unblock-and-repair-rules-20261222`: "akceptuje zakres i kolejnosc"; the accepted scope holds topic 16, a written severity scale. (2) 2026-12-23 09:36, tmux `sessions-review` (`37d4f7e0`): "skoordynuj to dzialanie tak, aby sesje plumbrule naprawily glowne problemy, zaczynajac od czekania, bo na tym najwiecej tracimy teraz w czasie". (3) 2026-12-23 11:42, same session (`61562357`): "obserwuj przy okazji jak idzie kolejkowanie plumbrule po poprawkach". What they cover: (1) orders the severity scale; (2) orders repairs of the waiting in general; (3) asks for observation. **None of them names the defect of v186 CR-01.** The coordinating session commissioned that repair and said it would tell the operator, who may object. The operator was not asked about the two rows below.
**Target:** branch `claude/severity-scale-20261223`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-475 | Route and closure for `docs/audits/pragmatic-review-report-v185.md#CR-01` and `docs/audits/pragmatic-review-report-v186.md#CR-01` | both repaired by the P1 route of `references/inline-repair.md` (`--commit-index --targeted-gate`) in one commit, because the checklist change alone already makes that gate run every test module, and closed `landed` | the commit below and its two `landed` rows; the observer session's release publishes it | this delivery session, on the coordinating session's commission and under the operator's orders above; not the operator's own answer | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v185.md#CR-01` | landed | the operator's acceptance of 2026-12-22 (1), whose topic 16 is this scale; the wording is this session's, accepted by the coordinating session (G-475) | landed (G-475): the checklist that all three code reviews read says what critical, medium and low mean, and the two versioning checks carry no grade of their own | two reviews grade the same evidence differently, or a latent case again becomes a medium card without the exception's reason | `78fe772c70b9af0e9709519851121a0d7cb87694` | `git grep -cF -e 'Severity of a finding' -e 'A latent case, or one of unknown frequency, is low' -- references/review-areas.md` from the toolkit root — proxy: a line holding one of the scale's two opening phrases; negative control: a planted line `- Sort findings by severity; latent cases come last.` in that file -> not printed | At `78fe772c70b9af0e9709519851121a0d7cb87694^`: nothing, exit 1. At `78fe772c70b9af0e9709519851121a0d7cb87694`: `references/review-areas.md:2`. The commit's targeted gate read `Ran 7649 tests in 818.8s across 197 modules (0 failed)` |
| `docs/audits/pragmatic-review-report-v186.md#CR-01` | landed | the coordinating session's commission of 2026-12-23, under the operator's general order (2) to repair the waiting; the operator's messages do not name this defect (G-475) | landed (G-475): a final close holds the host once for its suite and its quality gates, in the class of the heavier one; a failure or a stop ends the hold, and a stop ends the running gate first | a gate from another session starts between the two gates of one close, or the hold outlives them | `78fe772c70b9af0e9709519851121a0d7cb87694` | `python3 -m unittest tests.test_wave_driver_2.CloseRoundTests.test_one_close_keeps_the_host_from_its_full_gate_to_its_quality_gate` from the toolkit root; the observable is unittest's own result line, an exact structural reading | At `78fe772c70b9af0e9709519851121a0d7cb87694^`: `FAILED (errors=1)` (the test is absent). At `78fe772c70b9af0e9709519851121a0d7cb87694`: `OK`. The commit's targeted gate read `Ran 7649 tests in 818.8s across 197 modules (0 failed)` |

## Re-grading behind v185 CR-01

Two fresh readers saw only the scale and the evidence, not the old grades. Both agree on all fourteen items. The wording was tuned on this set, so it is a check of these cases and not proof for new ones. The items belong to reports in other repositories.

| Report item | Was | Now | Why |
|---|---|---|---|
| allegro_search v2 CR-01, wrong unit-price rank | critical | medium | live frequency not measured; money, false figure |
| allegro_search v2 CR-17, rejected pick can reach the user | medium | low | no such run recorded |
| book-library v5 CR-05, 4 MiB limit | medium | low | live file holds 517 bytes |
| book-library v5 CR-06, counter that stops sync | medium | low | no such record exists |
| book-library v5 CR-23, two books listed twice | medium | medium | visible today, small |
| agentic-book-parser v5 CR-01, unfinished book published | medium | critical | it happened |
| agentic-book-parser v5 CR-08, open memory service | medium | medium | latent, security exception |
| cpto_playbook v2 CR-01, budget counts a release twice | critical | critical | ordinary input reaches it |
| agentic-book-parser v5 CR-09, latent private-notes leak | medium | medium | latent, security exception |
| agentic-book-parser v5 CR-32, a crash can leave empty files | low | medium | latent, destroys stored data |
| agentic-book-parser v5 CR-03, documented command fails | medium | medium | visible today, easily undone |
| book-library v5 CR-01, build empties the live site | medium | medium | seconds on each publish |
| cpto_playbook v2 CR-08, checker passes when it checked nothing | medium | medium | frequency unknown, false pass |
| allegro_search v3 CR-41, wrong values stored with a success message | medium | medium | frequency unknown, false pass or figure |

Known limit: "ordinary use reaches it" does not say whether a recorded case is needed. Both readers note that allegro_search v2 CR-01 and cpto_playbook v2 CR-01 could each move one level on that.

## Handoff
- Source: `docs/audits/pragmatic-review-report-v185.md`, `docs/audits/pragmatic-review-report-v186.md`
- Scope: `docs/audits/pragmatic-review-report-v185.md#CR-01`, `docs/audits/pragmatic-review-report-v186.md#CR-01`
- State: `reviewed`
- Evidence: `78fe772c70b9af0e9709519851121a0d7cb87694`
- Next: `none`
