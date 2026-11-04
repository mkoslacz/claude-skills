# Operator decisions — the deferred 16.12.x questions, answered through /guide-me

**Generated:** 2026-11-04 10:15:00
**Source:** Mateusz's answers in this session's chat, 2026-11-04 ~10:10 CET, to a `/guide-me` walkthrough of the questions deferred under "decyzje odkladaj na pozniej": "D1-A", "D2-A", "D3-A", "D4-B", "D5-A"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `f4d06ceb47b303e877b1755a98e35a402c8a0611`

## Context

The questions come from `docs/audits/pragmatic-review-report-v52.md` (open questions 3 to 5), `docs/audits/pragmatic-review-report-v53.md` (open question 2) and the never-committed first v52 draft (open question 1). Before asking, the coordinator measured with `codex execpolicy check` that the installed `~/.codex/rules/plumbrule-toolchain.rules` allows `dart run …` and `flutter pub run …` as well as `flutter test`, and that a narrowed rule (`["flutter", ["test", "analyze", "--version"]]`) leaves `dart run` and `flutter pub run` unmatched.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-170 | D1: how wide is the Codex toolchain rule? | A — keep it whole-program | `flutter …` and `dart …` (and the listed absolute paths) run outside the seatbelt in full, `dart run`/`pub run` included; no subcommand list | Mateusz | approved |
| G-171 | D2: are inline-landed re-reads optional or required in a closing outcome (v53 CR-01)? | A — optional | `resume` admits a source's `Inline-repair:`-trailered refs as optional measured refs; historical closings without a re-read keep passing | Mateusz | approved |
| G-172 | D3: does `references/runtime-execution.md` name the per-command escalation? | A — no | The existing "a wider posture is an operator decision filed where the graph can see it" sentence plus G-166 cover it; no mandatory-path edit | Mateusz | approved |
| G-173 | D4: does the toolkit install the Codex rules file? | B — yes, a toolkit command | A toolkit command writes or refreshes `~/.codex/rules/plumbrule-toolchain.rules` from declared program paths, planned through `/pragmatic-review` and `/add-to-cycle` and released as a 16.12.x patch under G-162 | Mateusz | approved |
| G-174 | D5: may an in-scope card run as a native writer by omitting the executor flags under an `economy+standard` act? | A — yes; the code wins and the documentation says so | Omitting `--executor-choice`, `--cycle-invocation` and `--orchestrator-runtime` is a deliberate native writer, as `references/runtime-execution.md` already says the scope "never restricts native children of the current runtime"; the sentence that the act "binds every `/start-impl` dispatch inside that invocation" is reconciled in documentation only, through the same review as G-173 | Mateusz | approved |

## Handoff
- Source: `Mateusz's /guide-me answers, 2026-11-04 ~10:10 CET`
- Scope: none — this register decides no finding
- State: `reviewed`
- Evidence: `f4d06ceb47b303e877b1755a98e35a402c8a0611`
- Next: `/pragmatic-review` v54 for G-173 and G-174
