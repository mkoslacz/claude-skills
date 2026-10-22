# Specification — consumer routes and pipeline cuts (16.6.0)

**Toolkit version:** 16.5.0
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, measured at `be960ff55e2d3c3da6eebda2479dc956b76e0ee6` (16.5.0 plus the committed pragmatic reviews v4 and v5); the docs-only register commit `3e311178` (X-04, G-33) that followed changes no tool
**Input:** Mateusz, 2026-10-22 08:0x (session `plumbrule 16.4.0 → repair round + next round`), verbatim: "zrob wszystko czego potrzebuje asystent, spa, litoralul, dix oraz * zakres z next-round-c/scope.md (punkty 1–21); * poprawka DIX z dix-resume/minimal-fix.md; * CR-y z pragmatic review v5; * reguła z punktu 20: problemy dotyczące tylko naszego pipeline'u idą do kolejnego wydania, a nie do nowej rundy naprawczej." Supplied references (data, read under `references/untrusted-content.md`): `E6/next-round-c/scope.md` items 1–21 and 17b; `E6/dix-resume/minimal-fix.md`; `docs/audits/pragmatic-review-report-v4.md` (`CR-01`..`CR-03`) and `docs/audits/pragmatic-review-report-v5.md` (`CR-01`..`CR-06`); consumer intake `E6/c16/intake/asystent-2-c8.md` and `E6/c16/intake/litoralul.md` (2026-10-22). SPA did not reply in the intake window (coordinator, 2026-10-22): its needs are scope items 9–14, from its `claude-toolkit-reply.md`, plus its own attempt-5 records. `E6` = `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015`.
**Status:** draft — not a lifecycle artifact; promotion writes the source report `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md`

Every reading below was executed by the drafter at `be960ff5` (a clean `git clone --shared` of the
worktree, Python 3.14, the skills-runtime `PYTHONPATH`, no `VIRTUAL_ENV`). The literal outputs are in
`E6/c16/draft/out/readings-at-be960ff5.txt`; the reading scripts are in `E6/c16/draft/readings/`.
Consumer repositories were read only through `git clone --shared` copies or `git show`.

## Asked for

The two pragmatic reports are their own guide roots: the guide cites their `CR` refs directly, and
the source report mints an `OP` only for what a `CR` does not carry (the mapping table below says
which).

1. **`launch-outcome` assembles a closing outcome for a wave whose ledger reservation was committed after the writer's base** (scope 21, P0). On cycle B's own history at `be960ff5`: without `--capture`, `collect` refuses `captures do not cover the card subset exactly once`; with b4-w1's writer capture, `WAVE_DRIVER_OUTCOME: wave 1 has no producing head matching its captures` (base..head changes = writer files plus the reservation `4f5e841f`). Acceptance: `launch-outcome` gets past `collect` in both shapes and reaches `status=ok` with a target clone present; the production effect is cycle B's real closing-outcome launch for both roots. → `OP-01`.
2. **`launch-outcome` admits a latest O(n) whose exact target subset holds only effect-pending EFF refs** (scope 9, SPA blocker). SPA sits at `verify clean`; `resume` says launch the closing outcome, `launch-outcome` refuses `latest O(4) has a non-empty exact target subset` (its subset is `outcome-review-code-review-report-v1-20261017-1931.md#EFF-01`, `#EFF-02`, exactly resume's `effect_pending`), and `observe` O(5) with an empty subset refuses `ledger target subset must retain every still-open target ref`. Reproduced on a SPA clone at `a1cc222e`. Acceptance: the same command passes the observation check and reaches `status=ok`; a subset holding any non-effect-pending ref still refuses. → `OP-02`.
3. **DIX can continue after its real `GLOBAL_GATE` stop** (scope 1 and `minimal-fix.md`). The general act replacing the two narrow kinds is `pragmatic-review-report-v4.md#CR-01`..`#CR-03`. On top of it:
   - `round_close.py observe` (and `round_evidence.py repair-preflight`) take `--global-gate-resumption <act>`; on a DIX clone at `120712f8` with a committed `global-gate-resumption-v1` act, `observe` writes O(1) at delivery round 1 and `repair-preflight` with all eight cards exits 0; with no act the `GLOBAL_GATE` handover is unchanged. Now: `act: exit=2 … unrecognized arguments: --global-gate-resumption`. → `OP-03`.
   - The `GLOBAL_GATE` handover's `next_action` names the act route. Now: `next_action: fix the failed global gates before a new verification run`. → `OP-04`.
   - (Optional in `minimal-fix.md`, kept because the brief names it.) A reader that runs before the next observation gets an honest refusal naming the cause and `round_close.py observe`. Now: `resume: O(0) cardinality/digest does not bind the reconstructed canonical set`. → `OP-05`.
4. **`retain` keeps a delegated pipeline resumed from its launcher in a second Workflow directory** (scope 3; `outcome-review-…-20261021-0338.md#EFF-01`, a regression of `fb9ceea0`). Now: `launcher-resume=WAVE_DRIVER_RETAIN (… Agent 1/integrator has a transcript afte)`. → `OP-06` (its card also cites `#EFF-01` as an additional Source ref).
5. **SPA's consumer close-round routes** (scope 10–14, plus SPA's attempt-5 records):
   - A non-final `close-round` in a repository that is not the toolkit runs no toolkit lane: the lane step runs the repository's declared gate or is skipped with a recorded reason. Now: `integration-lane=failed (can't open file '…/tools/concurrent_test_run.py')`, exit 1 (SPA `close-round-2`). → `OP-07`.
   - The final close's context step is off by default when the repository has no context-budget fixture; `--no-context-budget` stops being mandatory. Now: `close:context` fails `[Errno 2] … tests/fixtures/skill-behaviour/context-budget.json` (SPA `close-round-final-1`). → `OP-08`.
   - A measure-only card's delegated workstream whose executor delivered nothing is admitted (capture, no commit). Now: `DELEGATED_CLOSE_REFUSED … Agent 4 (IMPL-7): DELEGATED_NO_DELIVERY` (SPA `close-round-w2-1`, re-run on its own records). → `OP-09`.
   - The delegated integrator brief says disposable copies are `git clone --shared` without copying ignored dependency directories, and are removed before the stage returns. Now: none of the three instructions is in the brief. → `OP-10`.
   - Two reservation captures on one ledger (scope 12, SPA `close-round-final-3`): carried by `pragmatic-review-report-v5.md#CR-04`.
6. **`launch-verify` derives what it can and states its floor first** (scope 6, 17, 17b). On cycle B's attempt-4 and attempt-2 reports: `--integration-base` is required although it must equal the last collection's head; without `--cards`/`--verification` a same-guide repair refuses `missing card receipts: IMPL-1, IMPL-3` instead of reading the report's own attempted subset; the 16.5.0 release committed through `--commit-index` between waves refuses at `before-verifier` without a hand-made collection; the target clone must exist beforehand (`payload` refuses); an effort under the writers' floor is refused only at `preflight`, after 7 steps. Acceptance: the minimal invocation, the repair invocation and the between-waves invocation reach `status=ok` (→ `OP-11`), and a below-floor effort is refused before any step, naming the floor (→ `OP-12`).
7. **The Codex final close records a reading's exit status and an empty stdout like the Claude close** (scope 7). The mechanism is `pragmatic-review-report-v5.md#CR-05`; the acceptance is its own outcome. Now: `exit-arm: IMPL-1=seven …; all: refused … IMPL-2 printed nothing (exit 0)`. → `OP-13`.
8. **`prepare` admits a target-IV replan guide's first pass with the plain initial budget** (scope 8: "document or default it"). Now: `initial=exit 2: … another guide cannot restart this cycle`, while the hand recipe (`--cards`, `--verification`, `feedback=<1454>`) prepares. The default is the requested form, because the readable acceptance is `initial=prepared`. → `OP-14`.
9. **One wave closes in one `close-round` run with no `--skip` and no hand-made readings** (scope 15).
   - (a) the commit step reports `ok` on an empty index: `pragmatic-review-report-v5.md#CR-02`.
   - (b) one reading grammar: the readings step reads the guides consumers already committed — Litoralul's `` Read how: `<cmd>` `` lines and SPA's `- **Read how (verbatim):**` bullets (now 0 of 15 and 0 of 7 cards read; SPA's final close #4 refused `IMPL-1: selected card has no command or manual reading`) → `OP-15`; and the staged guide gate refuses a new card whose reading the readings step cannot read → `OP-16`. The `READING_LEAD` half ("From the toolkit repository root:") already landed in cycle B (`1924#IV-01`, landed `371f70f3`).
   - (c) prepare commits its ledger reservation: `pragmatic-review-report-v5.md#CR-04`.
   - Acceptance as the operator set it: this cycle's own delivery waves each close in exactly one `close-round` run with zero `--skip` flags, read from each wave's close-round record count and argv. → `OP-17` (close-round records its argv and run count; see P1).
10. **A `close-round` rerun on the same head does not re-pay or refuse the gate** (scope 18). Now the second identical run refuses `log …/target-gate.log already exists` (SPA `close-round-final-5`; cycle B b4-w1's `full-gate.log`). Acceptance: the rerun exits 0, reusing an exit-0 run record at the same head or moving the old log aside itself. → `OP-18`.
11. **`report-kit` derives each launch call from the resolved route** (scope 16 and 19, Litoralul item 4's kit half). Now: no `*-route.json` is written, the signer script pins `claude-opus-5-5 high` while `report-route --role signer --report <attempt-4 report>` resolves `claude-sonnet-5-5 high`, and no kit script refuses after the evidence expires. → `OP-19`.
12. **Pipeline-only IVs go to the next release, not to a repair round** (scope 20; the operator's rule; recorded for this cycle as G-33 in `docs/audits/operator-decisions-20261022-0817-cycle-delegation-and-pipeline-findings.md`, `3e311178`). Carried as an outcome so `impl-guide` triage and `review-cycle` propose it themselves: an `IV-nn` whose reach is only the toolkit's own delivery machinery is declarable in the checked IV grammar and is proposed a decision row routing it to the next release's source report, with no repair card. Now: `Reach: pipeline` is refused as an unknown class and impl-guide's triage does not name it. → `OP-20`. (This cycle's own decision row is G-33; OP-20 makes the toolkit propose the routing for later cycles.)
13. **asystent-2's needs.** Re-measured on `be960ff5`: every intake item is already met (see Out of scope). The not-read recovery item (scope 2) is now only `pragmatic-review-report-v5.md#CR-03`'s subtraction, whose card keeps asystent-2's `finding_guard.py check` at exit 0 as a regression pin.
14. **Litoralul's needs** (intake 2026-10-22):
   - item 1 (`guide_readings` reads 0 rows of its legacy guide) → `OP-15`;
   - item 2 (a gate-quoting measurement card stalled because the base differed from the gate record's commit by a lifecycle-only commit; `pragmatic-review-report-v5.md#CR-04` makes such a commit precede every wave base) → impl-guide tells a card that copies numbers from a gate-run record to admit its base with `round_evidence.py gate-reuse`, not `HEAD == measured` → `OP-23`;
   - item 3a (a documentation card owes no test, but the delegated integration table demands a `test` row) → `OP-21`;
   - item 4: `report-route` already prints `model_evidence_stale_at` and refuses under a 600 s margin; the kit's scripts are `OP-19`; `prepare` still prints no `staleAt` → `OP-22`;
   - item 5 ("gate first, then prepare" because prepare stages ledger rows) → `pragmatic-review-report-v5.md#CR-04` (prepare commits, the tree stays clean);
   - item 3b and item 6: open questions below.

## Ordering the guide must honour

- Wave 1 holds `OP-01` and `OP-02` (`launch-outcome`). Cycle B's closing outcome for both roots
  (`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md` and
  `docs/audits/pragmatic-review-report-v3.md`, against `…-1535-verify-report-20261021-2253.md`) runs
  after wave 1 closes and before any wave carrying `pragmatic-review-report-v4.md#CR-01`, because
  `operator-findings-20261020-1434-…#OP-12`'s `Read how` prints the two resumption transition and
  option names that card removes (G-32, `4684434a`). Those commits go between waves, never between a
  wave cut and its close.
- `OP-03`..`OP-05` build on `pragmatic-review-report-v4.md#CR-01`..`#CR-03` (the act kind they read),
  so they land in the same wave or after it, never before.
- `OP-17` is read on this cycle's own waves: its run ids are `c16-w<N>` under
  `E6/records.noindex/`, and waves whose `close-round` process starts on a tree without CR-02, CR-04,
  `OP-15`, `OP-18` and the argv/run record are exempt (a close-round run loads the code it starts
  with; cycle B's b4-w1 close #1 measured that).
- `pragmatic-review-report-v5.md#CR-05` and `OP-13` are one change seen twice (the Codex final close
  reuses the Claude readings step); `OP-15` changes that same step's parser.

## Mapping — scope and consumer items to findings

| Item | Delivered by | Note |
|---|---|---|
| scope 1 DIX | v4 `CR-01`, `CR-02`, `CR-03`; `OP-03`, `OP-04`, `OP-05` | CRs carry the one general act; OPs carry `observe`, the handover text, the optional refusal and DIX's live acceptance |
| scope 2 asystent recovery | v5 `CR-03` | consumer acceptance already met at `be960ff5`; CR-03's committed-only symbols already read `0` (its test module remains) |
| scope 3 retain resume | `OP-06` (+ `0338#EFF-01` as an additional Source ref) | |
| scope 4 lane vs full gate | v5 `CR-01` | the non-final lane is unchanged (v5 priced and kept it) |
| scope 5 pragmatic v5 | v5 `CR-01`..`CR-06` | |
| scope 6 launch-verify between waves | `OP-11` | |
| scope 7 Codex readings exit | v5 `CR-05`; `OP-13` | OP is the acceptance |
| scope 8 IV replan prepare | `OP-14` | |
| scope 9 SPA blocker | `OP-02` | wave 1 |
| scope 10 consumer non-final lane | `OP-07` | |
| scope 11 measure-only wave | `OP-09` | |
| scope 12 two reservation captures | v5 `CR-04` | |
| scope 13 context default | `OP-08` | |
| scope 14 integrator copies | `OP-10` | |
| scope 15 one-run close | (a) v5 `CR-02`; (b) `OP-15`, `OP-16`; (c) v5 `CR-04`; acceptance `OP-17` | `READING_LEAD` half landed in cycle B |
| scope 16 kit routes | `OP-19` | |
| scope 17 launch-verify friction | `OP-11` (base, report, target), `OP-12` (floor) | |
| scope 17b repair subset | `OP-11` | |
| scope 18 rerun gate | `OP-18` | |
| scope 19 kit signer model | `OP-19` | |
| scope 20 pipeline-only rule | `OP-20` | the cycle's own decision row is the orchestrator's |
| scope 21 producing head | `OP-01` | wave 1 |
| asystent 1 (acceptance precision) | already met | both ERROR lines gone, exit 0 at `be960ff5` |
| asystent 2 (EXECUTOR_SESSION_UNPROVEN) | already fixed in 16.5.0 | `c3ff0d1a` |
| asystent 3 (close skips the wave gate) | already fixed by `close-round` | |
| asystent 4 (16.3.2-era items) | already fixed in 16.5.0 | 1434 `OP-15`..`OP-18` |
| Litoralul 1 | `OP-15` | |
| Litoralul 2 | `OP-23` | |
| Litoralul 3a | `OP-21` | |
| Litoralul 3b | open question | |
| Litoralul 4 | `OP-19`, `OP-22` | `report-route` half already fixed |
| Litoralul 5 | v5 `CR-04` | |
| Litoralul 6 | open question | |
| SPA final close #2 (`--skip commit`) | v5 `CR-02` | |
| SPA final close #3 (ownership overlap) | v5 `CR-04` | |
| SPA final close #4 (readings) | `OP-15` | |
| SPA final close #5 (log exists) | `OP-18` | |

## Proposed (not asked for)

1. **P1 — close-round records its argv and a per-wave run count, and keeps an earlier run's record** · **accept (required for scope 15's own acceptance)** — today `close-round-<wave>.json` is overwritten on rerun and carries no argv, so "count and argv" (the operator's acceptance wording) is unreadable (`runs=unrecorded … argv=unrecorded` for all four cycle-B waves). Cost: two fields and a kept file per rerun in `tools/wave_driver.py`; no mandatory-path bytes. Folded into `OP-17`.
2. **P2 — the checked form of a pipeline-only IV is a fifth `Reach:` class, `pipeline`** · **accept (required for scope 20 to be checkable)** — the operator's rule names the routing, not a grammar. A class beside `production`/`reachable`/`synthetic`/`none` keeps one clause and one reader (`iv_reach_declaration_defect`). Cost: the impl-verify legend, one tuple member, impl-guide's triage sentence and a review-cycle sentence: about 400 B on the delivery mandatory path (headroom 25,223 B at 238,777 / 264,000). Alternative: a separate `subject:` clause (one more reader). Folded into `OP-20`.
3. **P3 — consumer instructions document `.plumbrule/full-gate-boundary.json`** · **defer** — Litoralul's base check would admit its lifecycle-only commits through `gate-reuse` once its own boundary declares `docs/plumbrule/` and `docs/cycle-state/` unread (at `be960ff5` the live `gate-reuse --measured 69a5342 --head a3f44aa` on its clone is `reusable: false`, "no committed boundary"). Cost: a paragraph in `next-round-c/consumer-instructions.md`, no toolkit change. Serves Litoralul only after `OP-23`.
4. **P4 — `close-round` reuses an exit-0 `full-gate-run-v1` record at the same head (gate-reuse v3 identity) instead of moving the old log aside** · **defer** — item 18 admits either; reuse saves the ~75 min re-run, moving the log aside does not. Cost: the v3 identity check inside close-round. `OP-18` accepts either.

## Open questions

- **Litoralul 3b — "no route to redo a completed integrator stage short of a successor run".** `workflow_codex.py resume --spec … --from-role integrator --through-role integrator` exists at `be960ff5`; it refuses `DELEGATED_RESUME_ROUTE` when the stage no longer renders its retained brief (any toolkit change between launch and redo), and retain then meets a second integrator transcript (the `OP-06` class). Which refusal did Litoralul hit? Without it nothing is carded; if it is the retain refusal, `OP-06` covers it.
- **Litoralul 6 — relayed operator decisions carry source and time.** Orchestrator practice (operator memory "Relay decisions with source and time") or a toolkit rule on `prepare --decisions` lines? A toolkit rule would change the decisions JSON format consumers already write. Recommended: practice, no card.
- **`OP-20`'s grammar** (P2): the `pipeline` class or a separate `subject:` clause. Recommended: the class.
- **Wave 1's composition.** Wave 1 must hold `OP-01` and `OP-02`; adding disjoint agents delays cycle B's closing outcome by the slowest of them. Recommended: wave 1 = the launch-outcome agent alone (`notes.md`).

## Out of scope

Already fixed — re-measured at `be960ff5`, nothing carded:
- **asystent-2 item 1 and scope 2's consumer acceptance.** `python3 references/finding_guard.py check --root <shared clone of asystent-2 at fb3d091> --base HEAD`: `be960ff5` → exit 0, `finding guard: ok (187 findings, 171 cards, 7 open)`, neither ERROR line; 16.5.0 (`9b5a5506`) → exit 1 with both (`Handoff Scope exact refs differ … #EFF-01` and `not-read recovery: [Errno 2] … protected-verifier-k3aeaxnw/catalogue.json`). The Handoff Scope error was derived from the recovery refusal and left with it. Fixed by cycle B attempt 3 `IMPL-1` (`8bcf1c68`, verified `e2568afb`). `pragmatic-review-report-v5.md#CR-03`'s reading now prints `0 True` (emission `17 True`).
- **asystent-2 item 2.** `tools/tier_honouring.py check` on asystent's `attempt1-wave2-codex` records: 16.4.0 (`dd3e1e72`) → exit 2 `EXECUTOR_SESSION_UNPROVEN: agent1-workstream-C.launcher.jsonl reattached to a wrapper it did not start`; 16.5.0 and `be960ff5` → exit 0. Fixed by `c3ff0d1a` (1434 `IMPL-19`: honouring reads the session from the retained launcher record, never the launcher's Bash text).
- **asystent-2 item 3.** asystent closed with 16.4.0's `close` and skipped `collect` and `gate` by hand; 16.5.0's `close-round` captures, collects and runs the wave gate itself (cycle B b4-w1: close sub-steps `collect` ok, `gate` ok).
- **asystent-2 item 4.** 1434 `OP-15`..`OP-18` are verified; their recorded readings re-run at `be960ff5` print their after-values (`canonical/physical/wrapper: WAVE_DRIVER_JUDGMENT …`; `failed_step=None steps_run=0`; `gates_executed_before_refusal=0 … e.g. 0123…4567`).
- **Litoralul item 4, `report-route` half.** `report-route` prints `model_evidence_stale_at` and `model_evidence_seconds_left` and refuses under the 600 s launch margin (`CLAUDE_CATALOGUE_EXPIRING`), measured at `be960ff5`.
- **Scope 15(b)'s `READING_LEAD` half** — landed in cycle B (`…-1535-verify-report-20261021-1924.md#IV-01`, `371f70f3`).

Named so silence is not read as an oversight:
- `outcome-review-…-20261021-0338.md#EFF-02`..`#EFF-05` (low; scope item 3 names only `EFF-01`).
- Any change to SPA's, asystent-2's, Litoralul's or DIX's repositories: all four are read-only acceptance subjects.
- `minimal-fix.md`'s alternative digest binding (`_historical_outcome_snapshots` for every row) and its "drop" list: G-22, `inner_redispatch` replacements, a third narrow resumption kind.
- The non-final integration lane in the toolkit's own repository (v5 priced and kept it).
- The other 52 open refs `finding_guard.py open` lists at `be960ff5` (66 open minus the nine pragmatic CR rows and the five `…-0338` EFF rows; historical, mostly low): not in the mandate.
