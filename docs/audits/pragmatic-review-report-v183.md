# Pragmatic Review — v183

## Review moment
- **Date:** 2026-12-23 09:34:00
- **Branch:** claude/observer-removal-20261223 (isolated worktree)
- **Commit:** a50d0c704a13a3b39f22c1ecf1dce4e42a0ac9aa — Release 16.13.9: a finished cycle records its closing outcome (v181 CR-01..CR-04)
- **Scope:** one mechanism: the `--observer-json` flags of `references/finding_guard.py` and `tools/lifecycle_gate_dispatch.py`, everything that exists only to serve them, their tests and their text
- **Number:** v182 is taken by the unmerged branch `guardian/rejected-in-lineage-20261223`
- **Reviewer:** Claude (pragmatic-review skill), the delivery session as judgment owner, `claude-opus-5-6`
- **Toolkit version:** 16.13.9

## Summary

Two commands can each append one tagged JSON line about their own run. The line was built in August 2026 to compare a cheaper candidate route with the current one. That comparison was never made, and its tools were deleted three days later. The flags, the two line writers, the parser, the two splitters and the counter behind them stayed. Nothing but their own tests uses them. Removing them takes 16,242 B and 190 statements out of the orchestration code, and changes no verdict, refusal, exit status or ordinary output.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 1 | ⚠️ med. | `references/finding_guard.py`, `tools/lifecycle_gate_dispatch.py`; text in `references/review-lifecycle.md` and `references/optimization-shadow-contract.md`; tests in `tests/test_finding_guard.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_foreign_repo_gate.py`, `tests/test_runtime_execution_contract.py` | 16,242 B and 190 statements of orchestration code, 16,544 B and 142 statements of tests, 1,370 B of text, 854 B of it on mandatory paths (R-3). The guard also counts every Markdown read on every run, with or without the flag | no caller, reader or gate (R-1). The two flags stop being accepted. The closed reading of `docs/audits/operator-findings-20261208-0317-gate-routing-wave-speedup.md#OP-01` can no longer be re-run on a new tree; its report and ref stay valid. First found by: review — measured by the source-repair P1 delivery, re-measured here. Class: singular — one opt-in output line with two emitters, and nothing else uses its schema | no measured failure. It was the evidence format of the V3 candidate comparison (`2dc34d80`, `5a23b43c`); `116e2c86` deleted the comparison and `0bb3174f` records that its measurements "never ran". Later cards only kept it unchanged (R-2) | delete the flags, the symbols listed in R-1, the tests that only test them, and the text that describes them; add nothing in their place |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v183.md#CR-01` | shipped files that still name the mechanism, with their line counts | `git grep -ciE -e 'optimization.observer' -e 'observer.json' -e 'read_?observer' -e '_observed_reader' -e 'gate_?transcript' -e 'gate_observer' -- tools references tests` from the toolkit root — proxy: a line holding one of the mechanism's names; negative control: a planted `tools/zz_probe.py` line `OBSERVERS = "process observer"` -> not printed | 7 files: `references/finding_guard.py:34`, `references/optimization-shadow-contract.md:4`, `references/review-lifecycle.md:4`, `tests/test_finding_guard.py:24`, `tests/test_lifecycle_gate_dispatch.py:27`, `tests/test_runtime_execution_contract.py:4`, `tools/lifecycle_gate_dispatch.py:40`; target: prints nothing, exit 1 |

## Readings

- **R-1 (callers).** `git grep -nw` for each symbol over the whole tree outside `docs/` and `CHANGELOG.md`.
  - `references/finding_guard.py`: `OPTIMIZATION_OBSERVER_SCHEMA`, `OPTIMIZATION_OBSERVER_PREFIX`, `_MarkdownReadObserver`, `_MARKDOWN_READ_OBSERVER`, `_CANONICAL_BLOCK_ONLY`, `_observed_reader`, `_optimization_observer_line`, `split_optimization_observer_output`, and the `canonical_parser_calls` field of `_ParsedArtifact`. Every use is in this file or in `tests/test_finding_guard.py`. The field is only summed into the counter.
  - `tools/lifecycle_gate_dispatch.py`: `OPTIMIZATION_OBSERVER_SCHEMA`, `OPTIMIZATION_OBSERVER_PREFIX`, `ExecutedGateTranscript`, `_argv_sha256`, `executed_gate_transcript`, `_executed_gate_observer_line`, `parse_executed_gate_observer_line`, `_physical_output_lines`, `split_executed_gate_observer_output`. Every use is in this file or in two test modules. `executed_gate_transcript` runs only under the flag, so its refusals are no protection of an ordinary run.
  - No hook, `SKILL.md`, `install.sh`, `README.md` or `CLAUDE.md` line names the flag. Neither do `~/.claude` settings, hooks, commands, agents and workflows, `~/.codex` configuration and hooks, `~/.local/bin` or `~/.config/plumbrule`. The coordinator found no tracked mention in ten consumer repositories; that count was not repeated here.
- **R-2 (history).** `git log -S'observer-json' -- tools references tests` lists six commits: two that built it, three that deleted the rest of the experiment, and `031b4464`, which used it in a commit test. The guides of 2026-12-08 and 2026-12-10 name it only as something to leave unchanged. No open finding's reading uses it.
- **R-3 (prototype).** The whole deletion was made in a scratch clone. `python3 tools/skill_payload_budget.py` reads 4,412,141 B of orchestration code before and 4,395,899 B after, against a cap of 4,420,000 B. Over the eight files the net is -34,156 B and -332 statements. `ruff check`, `ruff format` and `mypy` pass.
- **R-4 (behaviour, partial).** In the same prototype 114 targeted tests of the guard, the dispatcher and the foreign-repository gate pass. A side-by-side run on read-only copies of consumer histories compares exit status, stdout and stderr of `check`, `open`, `closed`, `cards`, `gate-plan` and the dispatcher; the first 24 cases, on `ab-test-diagnosis`, are equal. The full run over twelve repositories belongs to the delivery's acceptance.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `test_naming_mentions_matches_reader_visible_on_commonmark_edge_cells` | one test inside `OptimizationObserverTests` | it tests `_naming_mentions`, which is live; it moves to a class of its own | `references/finding_guard.py` `_naming_mentions` |
| The pool and serial parse comparison, the commit test and the reader-batch test | three tests that also read the observer line | each protects live behaviour; only the observer assertions leave | `CorpusParseFanOutTests`, `ReaderBatchTests` |
| `--reader-route` and `MarkdownReaderRoute` | one flag with one legal value, and a variable that is written and never read | another remainder of the same experiment, but outside this scope | `references/finding_guard.py` `_MARKDOWN_READER_ROUTE` |
| The rest of `references/optimization-shadow-contract.md` | 9,699 B, read by no ordinary run | it states a rule, not this mechanism; whether an unused rule should stay is a separate question | `0bb3174f` |

## Additive recommendations found and dropped

none

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `a50d0c704a13a3b39f22c1ecf1dce4e42a0ac9aa`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v183.md`
