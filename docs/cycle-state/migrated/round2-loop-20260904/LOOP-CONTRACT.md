# Autonomous loop — merged-review-v6, round 2

Operator authorised an unattended run on 2026-09-03 ~22:40 CEST: "rób aż do pełnej implementacji,
weryfikacji, fixów, outcome review i dalszych fixów zgodnie z /review-cycle, daje Ci nieskończoną
ilość rund i nie zatrzymuj się i decyzje deferuj na później, bo ja idę spać".

## Terminators — kept, because "until zero" is unreachable by construction

`review-cycle/SKILL.md` §6 and CLAUDE.md both state that zero is not a legal terminator: the 2140
round closed 13 cards and emitted 7 new findings. The operator's "infinite rounds" is honoured by
raising the BOUND, not by deleting the stall condition — without a stall the loop cannot end at all
and would burn the night on a set that will not move.

| Element | Value | Why |
|---|---|---|
| progress measure | the open **set** from `python3 references/finding_guard.py open --root .`, plus the parked-delivery read `git branch --no-merged HEAD` and `git rev-list --count HEAD..<branch>` | a round can close as much as it opens; a count alone hides that, and parked delivery is invisible to the working-tree guard |
| stall window K | 2 consecutive observations with `left(n)` empty | ends the loop rather than iterating a stalled set |
| round bound | **12** | the Goal package's own frozen bound (`delivery_round 1 of 12`), not invented here |
| severity floor | `medium` | the v6 guide's filter |

## Standing decisions for the unattended run

- **Defer every operator decision.** Record it, name it, keep going. Never decide an operator gate.
- **Never touch the operator's machine outside the repository.** `~/.codex/config.toml`,
  `~/.claude/settings.json` global scope, and installed tooling stay untouched; `IV-07`'s card
  changes repository files only.
- **Never push.** No remote operation was authorised.
- **Never delete or rewrite a committed lifecycle artifact.** A changed decision is a new artifact.
- Preserve the operator's own background processes. The one kill tonight (a 22 h stale Android
  emulator, PID 48448) was explicitly authorised by "Ubij".
- No commit may land between an implementation report's terminal event and its verification's
  admission. Finish a delivery through its verification commit before starting the next.

## Sequencing

Two lifecycles are open and must not interleave in one checkout:

- **A — merged-review-v6** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md`, 32 cards,
  6 waves, 12 agents. Carries both regressions that hold the published gate red (`IV-03`, `IV-04`).
  Runs first for that reason.
- **B — the -1818 dirty-card repair** `/start-impl docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`
  with IMPL-9, IMPL-12, IMPL-19, IMPL-22, IMPL-23, IMPL-26, IMPL-29, IMPL-30, IMPL-41, IMPL-42,
  IMPL-45, IMPL-50, IMPL-61, IMPL-72, IMPL-74, IMPL-75, IMPL-81 and the 2044 verification report.

Then `/outcome-review` on the closed findings, then further fixes, under the same terminators.

## Known trap for this guide specifically

Wave 1 agent 2 (`IMPL-4`, `IMPL-5`, `IMPL-6`) edits `references/worker-execution-protocol.md`. The
worker launch prefix carries a SHA256 of that file which workers are told to block on, so the prefix
MUST be regenerated after every wave, never cached across one.
