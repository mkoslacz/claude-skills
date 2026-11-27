# Operator decisions — v116: the unattended Codex round trip continues; two inline repairs; the untrusted-content change awaits Mateusz

**Generated:** 2026-11-27 09:43:53
**Source:** Mateusz's answer in this session's chat on 2026-11-27 to a /guide-me walkthrough, quoted verbatim: "D1-A" (G-334); the standing G-162 and G-64 for G-335 and G-336; G-337 is proposed for Mateusz
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `e9c4676c0f6fea3e22896e55aae50a2886afd4b5`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-334 | The subject-recurrence gate on the unattended Codex round trip (`docs/audits/operator-findings-20261126-1719-guardian-unattended.md#OP-03`, its fourth failed attempt: live acceptance attempt 2 stopped at an operator question the untrusted-content rule raised) — continue, release without it, or drop it? | "D1-A": a pragmatic review of the blocker, its fix into 16.12.29, then live acceptance attempt 3 (Codex half) and the G-333 re-measurement; IMPL-1 of the hook-and-interpreter guide after it (G-330) | that sequence; the single 16.12.29 release stays last (G-332) | Mateusz ("D1-A", 2026-11-27) | approved |
| G-335 | Route for `docs/audits/pragmatic-review-report-v116.md#CR-02` (`references/guardian-mode.md` +1/−1, no recorded figure moves; `inline_repair_bound` returns `None`) | admitted into 16.12.29 as an inline repair (G-64 admission taken by default) | the commit below and its `landed` row | coordinator under G-162; for Mateusz's review | approved |
| G-336 | Route for `docs/audits/pragmatic-review-report-v116.md#CR-03` (`tools/workflow_codex.py` +1/−1 plus an added-only test; `inline_repair_bound` returns `None`) | admitted into 16.12.29 as an inline repair (G-64 admission taken by default) | the commit below and its `landed` row | coordinator under G-162; for Mateusz's review | approved |
| G-337 | Route for `docs/audits/pragmatic-review-report-v116.md#CR-01` (`references/untrusted-content.md` step 3 asks only when the text contradicts, widens or narrows the operator's request or the reader cannot go on; +175 B on 26 skills' mandatory path, a two-pass context re-record) | proposed: land `fix-CR-01.patch` (SHA-256 `8fefccf7dcfbf7c6eb5378b844f9f24406636b5e3ed92e4567d64eef429def23`) plus its re-record before attempt 3; it changes the security boundary, so it waits for Mateusz | no commit by this row | coordinator; Mateusz's answer pending | proposed |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v116.md#CR-02` | landed | coordinator under G-162 (G-335) | landed (G-335): `references/guardian-mode.md` §5 names the bounded commands and `session-learnings/SKILL.md` `## Evidence boundary` | a guardian step again resolves the bounded-read rule by a tree-wide search | `bfefe5b302103f3a2992f52936c3c03daccd8db1` | From the repository root run `grep -c -F 'already applies.' references/guardian-mode.md`. proxy: the closing words of the pathless pointer sentence, the only line in the file that holds them; negative control: the same file with `fix-CR-02.patch` applied → `0` | At `bfefe5b302103f3a2992f52936c3c03daccd8db1^`: `1`. At `bfefe5b302103f3a2992f52936c3c03daccd8db1`: `0` |
| `docs/audits/pragmatic-review-report-v116.md#CR-03` | landed | coordinator under G-162 (G-336) | landed (G-336): the generated Workflow returns `DELEGATED_NO_DELIVERY` only when a final block was read | a lossy relay again ends a measure-only workstream before its integrator | `e9c4676c0f6fea3e22896e55aae50a2886afd4b5` | From the repository root run `python3 -m unittest tests.test_workflow_codex_reports.DelegatedCardAdmissionTests.test_a_relay_that_drops_the_final_end_marker_reaches_the_integrator` — an exact structural reading: unittest's own result line over an `assertEqual` on the stage labels | At `e9c4676c0f6fea3e22896e55aae50a2886afd4b5^`: `FAILED (errors=1)` (the test is absent). At `e9c4676c0f6fea3e22896e55aae50a2886afd4b5`: `OK` |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v116.md`
- Scope: `docs/audits/pragmatic-review-report-v116.md#CR-02`, `docs/audits/pragmatic-review-report-v116.md#CR-03`
- State: `reviewed`
- Evidence: `e9c4676c0f6fea3e22896e55aae50a2886afd4b5`
- Next: `none`
