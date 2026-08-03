# Latest Changes Review — runtime fitness after the lightweight reset

*claude-skills v5.1.0*

**Scope:** current lightweight workflow at `861c98d`, with code changes from `f1f4cad` and
`37c5d90`; supplemental to `docs/audits/latest-changes-review-20260802-2214.md`. Focus: whether
the installed skills remain executable in both declared runtimes, whether repeated lifecycle
runs survive immutable artifacts, and what the current tests actually prove.
**Diff size:** net change since the first commit of 2026-08-02: 246 files, +4,191/−76,429 lines.
**Areas reviewed:** 1 (Quality), 2 (Architecture), 4 (Tests), 7 (Error Handling), 9
(Maintainability), 16 (Bloat), 17 (Quality Feedback Loop), 19 (Context Management), 20
(Routing and Orchestration), 23 (Evaluation).

## Findings

| ID | Severity | File:Line | Problem | Fix |
|---|---|---|---|---|
| LCR-01 | ❌ | `impl-guide/SKILL.md:123-225`; `start-impl/SKILL.md:51-144` | The repository declares support for Claude Code and Codex, but the planning/execution contract hard-codes Claude-only model names (`opus`/`sonnet`) and an `Agent` call with `isolation: "worktree"`. The Codex collaboration API exposed to this installed skill has neither that isolation parameter nor those models. A multi-workstream guide generated exactly as instructed therefore cannot be executed exactly as instructed in Codex; the only fallback is limited to a single workstream or an explicit user override. | Make the card express a runtime-neutral reasoning tier and capability requirements. In `start-impl`, detect the active runtime and map the tier to its available agent/model API. Define a safe Codex path for shared-workspace agents (file ownership + serialized integration) and keep the isolated-worktree path only where the runtime actually provides it. Add one contract fixture per runtime. |
| LCR-02 | ⚠️ | `impl-guide/SKILL.md:101-106`; `start-impl/SKILL.md:350-353`; `impl-verify/SKILL.md:137` | Three repeatable stages prescribe a single deterministic output path (`*-impl-guide.md`, `*-impl-report.md`, `*-verify-report.md`). After the first result is committed, a retry, partial reimplementation, or re-verification rewrites that path and is rejected by the new immutability guard. The same self-deadlock already found for `open-threads` is therefore a workflow-wide naming class, not one filename. | Give every new guide, implementation attempt, and verification round a minute timestamp or monotonic version suffix. Preserve exact predecessor paths in `Source`; never overwrite the previous artifact. Extend the existing filename-collision card to all four producers and test two consecutive runs for each role. |
| LCR-03 | ⚠️ | `tests/test_lightweight_contract.py:35-98`; `tests/test_finding_guard.py:93-215` | The 30 Python tests prove parser mechanics, symlinks, literal reference presence, and a few required strings; they do not show that the review, planning, implementation, verification, UX, conversion, legal, or vault skills produce complete and useful results on representative tasks. The current report can prove lifecycle wiring, but the broader claim that the skills “do what they should” remains unmeasured. This is the still-current substance of legacy `code-review-report-v9.md#CR-07`. | Add a small versioned golden set per skill family (review, design/research, delivery, memory) with objective assertions for omission, false-positive rate, routing, required evidence, and context cost. Keep it small and run it as a separate evaluation tier; do not rebuild the retired graph test matrix. |

## Confirmed strengths

- The architectural reset is correct: Markdown and Git are authoritative; the graph is derived in
  memory and creates no synchronization problem or second state store.
- The guard is cheap on the live repository: `check --base HEAD` completed in 0.12 s and `open` in
  0.06 s. The graph-specific instruction increase is about 3.2 KB across all 18 entry files.
- Current gates pass: 30 Python tests, finding guard, payload budget, Ruff format/lint, mypy, 69
  Node behavior tests, Node coverage ratchet, formatter, and linter.
- All 18 skills remain under the 50 KB hard cap. Seventeen are under the 30 KB target;
  `design-prototype` is 38,729 B and intentionally richer. `vault-review` is 29,933 B and has no
  practical growth headroom. `start-impl` is not over the byte target, but its 23,817 B include a
  long runtime-specific worktree recovery protocol that should become a runtime adapter, not more
  universal prompt text.

## Corrections to the prior review

- `docs/audits/latest-changes-review-20260802-2214.md#LCR-05` should be treated as medium, not low.
  An isolated reproduction committed an active report and ran `git mv`; the guard exited 0 and
  reported `ok`. The already-created implementation guide correctly broadens IMPL-5 to add both
  rename paths and a regression test, so no duplicate finding is created here.
- The prior review's “fitness” verdict is accurate for lifecycle vocabulary and structural wiring,
  but not for cross-runtime execution or behavioral output quality; LCR-01 and LCR-03 define those
  evidence boundaries.

## Summary

The derived graph itself has good ROI and should stay. Its marginal cost is tiny compared with the
failure class it prevents, and the old persisted graph should not return. The repository is not yet
fully sound as a cross-runtime skill toolkit: the execution pair is Claude-specific, retry artifact
names conflict with immutability, and real skill output quality lacks an evaluation layer. Fix these
as compact contract changes; do not expand the graph model.

❌ **Needs fixes** — one high and two medium issues before calling all 18 skills fully fit for their
declared purpose. The graph architecture remains approved.

## Handoff
- Source: `operator request`, `docs/audits/latest-changes-review-20260802-2214.md`, `docs/audits/code-review-report-v9.md`
- Scope: `LCR-01, LCR-02, LCR-03`
- State: `reviewed`
- Evidence: `reviewed f1f4cad and 37c5d90 at 861c98d; 30 Python and 69 Node tests pass; isolated git-mv reproduction bypassed immutability`
- Next: `/impl-guide docs/audits/latest-changes-review-20260802-2226.md`
