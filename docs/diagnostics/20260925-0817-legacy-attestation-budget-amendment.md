# Toolkit repair: a budget amendment no longer voids a legacy historical attestation

2026-09-25. Toolkit baseline `45c8a5e21939c3b1a73f5a55540cc49e14bd3f55` (15.2.0) on
`codex/round12-toolkit-repairs`; repaired on branch `asystent-budget-attestation` in an isolated
worktree. The operator lifted the "no toolkit repair" instruction of the Asystent continuation
session for this one defect only (Asystent decision register
`docs/cycle-state/review-cycle-delivery-20260920-1531-decisions-20260922-1724.md`, amendment
2026-09-25, decision 6). This is an ordinary repair record, not a lifecycle closure. No version
bump, tag or push: those remain operator acts.

## Defect

Asystent's operator approved two further attempts (bound 18 → 20). The only budget route the
toolkit has, used for 14 → 16 and 16 → 18, is the Goal's and parent plan's `**Round bound:**`
line. At `45c8a5e` any committed Goal byte change made public `round_close.py resume`,
`round_evidence.py repair-preflight`, `declare`/`collect --attempt-context` and
`terminal_owner` refuse the whole history:

```text
round close blocked: fresh historical attestation source or Goal changed
```

Resume replays round 17, whose implementation report names a measurement-repair supplement; its
OP-16 historical reader correction goes through the legacy-closure route, and
`validate_historical_attestation` required every bound source path, the Goal included, to be
byte-identical at HEAD and at the attestation's measured commit (`6d921fb`). The non-legacy route
already re-pins the Goal to its current committed bytes
(`test_legitimate_goal_history_is_pinned_to_current_committed_bytes`), so the two routes disagreed.
No test covered the refusal.

## Repair

`tools/reader_adjudications.py`: for the Goal path only, the measured and committed bytes may differ
when they are equal after blanking the integer of a whole line
`**Round bound:** N` (`N` a positive integer, the line ending at LF). Every other bound path, every
other Goal byte, and the HEAD-versus-working-tree equality stay strict.
`references/historical-reader-adjudication.md` step 4 states the same boundary and routes the
amendment's provenance to the parent plan's `**Budget decision:**` and the decision register,
never to a Goal prose note.

## Independent review and what it changed

Two independent reviewers (correctness/safety; contract/tests), ordinary review, not a lifecycle
skill. Both returned changes-required on the first version, which blanked
`**Round bound:**`/`**Budget state:**` field values up to the next LF:

- P1: a bare CR is a line end for the Markdown reader but not for `.*`, so
  `**Round bound:** 20\r\r- BC-8 …` smuggled a visible bullet past the check and public resume
  and repair-preflight both admitted it. Fixed by the whole-line positive-integer pattern; the
  `**Budget state:**` relaxation was dropped because `approved` is its only admissible value.
- The precedent route also appended a Goal prose bullet; that stays refused by design and the
  reference now says where the provenance goes instead.
- Test gaps: three of six mutants survived. The test now commits five non-budget Goal changes (CR
  tail, `unlimited`, Budget state `pending`, prose quoting the field, the precedent bullet) and
  asserts each refuses, and asserts the uncommitted-byte refusal inside the validator itself.

Mutants re-run on the final code (`tests.test_asystent_historical_op16`, real Asystent history,
`ASYSTENT_REPRO_ROOT=/Users/botmateusz/workspaces/asystent-2`): the first-version pattern fails 3
subtests (CR tail, `unlimited`, Budget state); removing the working-tree comparison fails the
direct validator assertion; the `45c8a5e` code fails the budget amendment. The final code passes
(2 tests, about 108 s).

## Real-history reading

Disposable clone of Asystent `deffd1f` with only `**Round bound:** 18` → `20` committed in the Goal
and the parent plan:

| Command | `45c8a5e` | repaired |
|---|---|---|
| `round_close.py resume --guide …iv-impl-guide-20260924-1144.md --verification …iv-verify-report-20260924-1543.md --ledger …ledger-20260924-0829.md` | exit 1, attestation refusal | exit 0: `verify dirty`, spent 18, bound 20, `available`, next attempt 19, digest `de932a2f…d159c` unchanged |
| `round_evidence.py repair-preflight … --cards IMPL-116` | exit 1, attestation refusal | exit 0, `launch_admitted: true` |
| same clone plus the precedent Goal bullet | exit 1 | exit 1 (by design) |

## Gate harness timing

The first gated run (3895 tests, 807 s) failed one test,
`test_asystent_round18_flow.AsystentRound18TerminalTests.test_public_terminal_attests_bound_eighteen_over_the_real_replan`:
`terminal/launch: … CODEX_DAEMON_UNAVAILABLE … Connection refused`. It fails identically alone, in
141 s, on the unchanged `45c8a5e` code with `ASYSTENT_REPRO_ROOT` set, so it is not this repair: the
launch step replays the exact 18-round history before it connects, and on this host that replay
alone outlasts the fake daemon's fixed 30 s accept bound. `FakeServer` (`tests/test_codex_thread.py`)
now takes `accept_timeout` (default 30, unchanged for every other caller) and only that terminal test
passes 600. No assertion changed. `tests.test_asystent_round18_flow`, `tests.test_codex_thread` and
`tests.test_terminal_owner` then ran 64 tests OK in 640.6 s.

## Limits

- A Goal written with CRLF line ends, or with `- **Round bound:** N`, cannot take a budget
  amendment under a legacy attestation; it fails closed.
- `review-cycle/SKILL.md` still calls the bound "immutable for that run"; resume has always read the
  current Goal bound, and this repair does not change that mandatory-path text.
- Toolkit verification is not product readiness for Asystent.
