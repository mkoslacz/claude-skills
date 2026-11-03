# Pragmatic Review — v45

## Review moment
- **Date:** 2026-11-03 11:06:03
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** eef6cb190df097589992f2f1d99759eb29971b16 — docs: pragmatic review v44 — the sweep reads its roots from --repo and names --upstream
- **Scope:** `tools/wave_driver.py` (the `close-round` capture step's `WAVE_DRIVER_COMMIT` refusal), `tools/round_evidence.py` `capture` as that step reads it, and `tools/claude_models.py` `refresh`. Limited to two defects the session "NOP Figma parity 1:1" reported on 16.11.1 from its `szallasappsource` cycle (wave 9, run `r1-w9`)
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.11.1

## Summary

Both checks decided correctly, and both refusal texts sent the operator after the wrong remedy. Capture already leaves out every path the target repository ignores: it reads `git status --porcelain=v1 -z --untracked-files=all` without `--ignored`. The Flutter golden-diff directory was refused only because the consumer's `.gitignore` does not cover it, but the message names neither the workspace nor that route, so the operator moved the files out by hand. The model refresh did not time out. A timeout raises `CLAUDE_MODEL_REFRESH_TIMEOUT`, while the reported `CLAUDE_MODEL_REFRESH_CAPTURE_FAILED` is raised only after `claude` exited 0 and left no fresh catalogue. The text wrapped inside it asks the operator to run `refresh` again, so raising `--timeout` looked like the fix. The honest change is two message rewrites; no check, default or brief changes.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 5 | 💡 low | `tools/wave_driver.py` close-round capture step, the refusal `WAVE_DRIVER_COMMIT: {agent} produced uncommitted paths; close-round never commits delegated bytes` | One refused `close-round 9 r1-w9` at `capture-agent-15` in the consumer cycle on 2026-11-03, then a hand move of the fix stage's untracked `app/test/failures/*.png` out of the writer worktree. The message names no workspace and no remedy, though the capture payload it reads already carries `workspace`. `round_evidence.py` `capture` computes `dirty` from `git status --porcelain=v1 -z --untracked-files=all`, so a path the target ignores (`.gitignore` or the worktree's `info/exclude`) is already non-delivery | Nothing. The refusal is correct: close-round must not commit a delegated runtime's bytes (`references/runtime-execution.md` `## Delegated execution`). Only its text gains the workspace and the two routes | `92b1e57b` ("wave close integrates admitted delegated commits and captures their worktrees") wrote the message with no remedy; searched `git log -S'close-round never commits delegated bytes'` | End the message `…; close-round never commits delegated bytes: in <workspace>, commit them through the writer, remove them, or ignore them in the target repository (capture never counts an ignored path)`, reading `<workspace>` from the capture payload it already has. Update the pinned string in `tests/test_wave_driver.py`. No new check |
| CR-02 | 5 | 💡 low | `tools/claude_models.py` `refresh`, the refusal `CLAUDE_MODEL_REFRESH_CAPTURE_FAILED: {error}` | One misdiagnosis in the consumer cycle: the operator read the refusal as a timeout and reran with `--timeout 180`, which then passed. The code says otherwise: `subprocess.TimeoutExpired` raises `CLAUDE_MODEL_REFRESH_TIMEOUT`, and `CAPTURE_FAILED` is reached only after `claude` exited 0. Its wrapped text is `capture()`'s `CLAUDE_MODEL_EVIDENCE_REQUIRED: no fresh cache; run python3 tools/claude_models.py refresh …`, so `refresh` tells its own caller to run `refresh`. On this host `~/.claude/cache/model-catalog/` holds a `*-ccd.headless-failed.json` marker (`{"failedAt":…,"failures":1}`, written 2026-10-30), which shows the CLI's headless catalogue fetch can fail on its own | Nothing. The capture after the call stays. Only the message stops forwarding the self-referring hint | `60353364` ("…fresh model evidence…", 2026-10-09) added `refresh` with the pass-through. No record chooses the nested text; searched `git log -S'CLAUDE_MODEL_REFRESH_CAPTURE_FAILED'` | Replace the pass-through with one fixed message: `CLAUDE_MODEL_REFRESH_CAPTURE_FAILED: claude exited 0 but no fresh catalogue appeared under ~/.claude/cache/model-catalog; this is not a timeout, retry later`, chaining the original error as the cause. The 45 s default stays |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v45.md#CR-01` | A delegated writer workspace left with an untracked path is refused with a message naming that workspace and the ignore route | From the repository root: `python3 -m unittest tests.test_wave_driver.DelegatedAndSiblingCloseTests.test_an_uncommitted_delegated_path_names_its_workspace_and_the_ignore_route`. The observable is the exit status of a test the card writes over `close-round` on the existing delegated fixture | `FAILED (errors=1)` at `eef6cb190df097589992f2f1d99759eb29971b16`; the test is absent |
| `docs/audits/pragmatic-review-report-v45.md#CR-02` | `refresh` after a `claude` call that exits 0 and writes no fresh catalogue refuses without telling the operator to run `refresh` | From the repository root: `python3 -m unittest tests.test_claude_models.ClaudeModelEvidenceRefreshTests.test_a_refresh_without_a_fresh_catalogue_does_not_ask_for_another_refresh`. The observable is the exit status of a test the card writes over `refresh` with a stubbed `claude` | `FAILED (errors=1)` at `eef6cb190df097589992f2f1d99759eb29971b16`; the test is absent |

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The `WAVE_DRIVER_COMMIT` refusal itself (D1) | One stop per wave whose writer leaves untracked bytes the target does not ignore | A delegated runtime never commits and close-round never commits for it; treating unignored untracked output as non-delivery would let a writer's real new file drop silently. The target's own ignore rules already decide what is disposable | `references/runtime-execution.md` `## Delegated execution`; `tools/round_evidence.py` `capture` |
| `refresh`'s 45 s default (D2) | One headless call bound | The reported failure was not a timeout, so raising the default would not have changed it. No `CLAUDE_MODEL_REFRESH_TIMEOUT` is recorded | `tools/claude_models.py` `refresh` |

## Additive recommendations found and dropped

- Telling the fix or integrator brief to clean tool-generated test output (D1): an addition to a generated brief. The brief cannot know which outputs a target treats as disposable, and the target's `.gitignore` already owns that. For the reporting repository, `**/test/failures/` in its `.gitignore` is consumer work.
- A toolkit-owned list of test-output conventions that capture would skip (D1): new state that duplicates the target's ignore rules.
- Listing every dirty path in the refusal (D1): one more Git read; the workspace path is enough to run `git status` there.
- Raising `--timeout` or reading the CLI's `headless-failed` marker (D2): a changed default with no recorded timeout, and a dependency on an undocumented harness file.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`
- State: `reviewed`
- Evidence: `eef6cb190df097589992f2f1d99759eb29971b16`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v45.md low`
