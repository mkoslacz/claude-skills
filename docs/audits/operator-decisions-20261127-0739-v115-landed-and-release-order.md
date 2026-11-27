# Operator decisions — v115 CR-01 landed, IMPL-1 after BC-2, one 16.12.29 release

**Generated:** 2026-11-27 07:39:14
**Source:** Mateusz's answers in this session's chat on 2026-11-27 to a /guide-me walkthrough, quoted verbatim: "D1-A", "D2-A", "D3-A"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `7a35294350c4315b12fd305cef45dcd458bbb0d3`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-330 | When does IMPL-1 of `docs/impl-guides/pragmatic-review-report-v112-impl-guide-20261127-0340.md` (`--disable hooks` at the Codex guardian start, v112 CR-02) land? It confirms option (A) of the proposed G-327 in `docs/audits/operator-decisions-20261127-0436-hookint-package.md` | "D1-A": only after the unattended-start package's repair round 2 has read its BC-2; IMPL-1 then gets one repair round of the hook-and-interpreter cycle | that ordering; IMPL-1 stays parked until BC-2 is read | Mateusz ("D1-A", 2026-11-27) | approved |
| G-331 | Route for `docs/audits/pragmatic-review-report-v115.md#CR-01`? It confirms the proposed G-329 in `docs/audits/operator-decisions-20261127-0631-v115-corpus-row-interpreter.md` | "D2-A": land `fix.patch` (SHA-256 `0d39b33dcdba6c1a1b8f76a8df549f73560631b73ec00c0d6cf7d7ae44489c84`) as an operator-confirmed `landed` fix through `--commit-index --targeted-gate` (the P1 clause of `references/inline-repair.md`) | the commit below and its `landed` row | Mateusz ("D2-A", 2026-11-27) | approved |
| G-332 | When is 16.12.29 released? | "D3-A": one 16.12.29 release after the G-330 and G-331 work, not before | the release timing only; the release itself stays the release script's act | Mateusz ("D3-A", 2026-11-27) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v115.md#CR-01` | landed | Mateusz (G-331, "D2-A") | landed (G-331): `_corpus_sweep_run` admits a corpus row started on the run's recorded interpreter beside the bare `python3` form, and `_close_agent` passes `spec["interpreter"]` | a delegated close again refuses a corpus row its integrator ran on the recorded interpreter | `7a35294350c4315b12fd305cef45dcd458bbb0d3` | From the repository root run `python3 -m unittest tests.test_workflow_codex_reports.DelegatedCardAdmissionTests.test_a_corpus_row_started_on_the_recorded_interpreter_is_admitted` — an exact structural reading: unittest's own result line over an `assertEqual` on the (admitted, refused) counts | At `7c4796e49065d2fe97f75cb6a5bd8b43d584c16d`: `FAILED (errors=1)` (the test is absent). At `7a35294350c4315b12fd305cef45dcd458bbb0d3`: `OK` (the commit's targeted gate, `Ran 689 tests in 93.0s across 11 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v115.md`
- Scope: `docs/audits/pragmatic-review-report-v115.md#CR-01`
- State: `reviewed`
- Evidence: `7a35294350c4315b12fd305cef45dcd458bbb0d3`
- Next: `none`
