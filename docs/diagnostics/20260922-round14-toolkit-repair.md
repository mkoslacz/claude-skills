# Round-14 toolkit contract repair — evidence and continuation

This is delivery evidence for toolkit changes, not a lifecycle source, Asystent implementation
report, product verification or round-budget decision.

## Scope and reproduction

Toolkit started at `162814fc830211326b90c68a8b1a1296834100c0`; implementation is committed in
`8750997c5a7f687856efe1c542750e79f336cd39` and `0783656330a878a23a81387ca5693590aa6144ee`.
Context-only follow-ups retain the existing ceilings. Asystent remained at
`94f2f57c4672c1bac116b455716d5395ccd449af`. Both matched the requested reproduction state.
The two untracked toolkit session-learnings files and Asystent's untracked diagnosis are unrelated
operator files and were preserved. No Asystent product code, probe, fixture, document, budget or
history was edited. No product suite, sweep, round 15 or live deployment ran.

Inputs were the requested diagnosis, recovery guide, independent reports 0506/1759/2258,
supplement 1814 and terminal ledger 2307. The exact full report bytes, guide, source,
supplements and ledger are retained in `tests/fixtures/asystent-round14/` with SHA-256 provenance.
The previous round-12 delivery and post-round-14 diagnosis memory receipts were read to retain
working resume, round accounting and complete receipt checks.

Baseline reproductions:

- Global-check reader returned `True/True/True` for 0506 and 1759 but
  `False/False/True` for 2258. Public resume stopped at `GLOBAL_GATE` despite the recorded passing
  suite/gate. The root cause was descriptive annotations in the header.
- Six 1759 Probe defect rows IV-07…IV-12 could not authorize their source because the first
  identifier in Problem was absent or different. Their exact Expected effects supplied consistent
  source observables and command selectors independently of that wording.
- Reports emitted 4, 13 and 17 rows. Explicit `Carried from` declarations establish that 17 of
  those 34 occurrences are historical copies. No text-similarity inference was necessary.
- The old phase selection required the reader owner to be selected and dirty, excluding verified
  IMPL-109 although 2258 independently binds its IV-15/OP-05 reader to dirty IMPL-108/OP-17.

## Changes and regression evidence

1. `Reader adjudications` is an explicit, prospective report contract binding source, card,
   independent IV and exact reader scope. Full Recommendations and all remaining acceptance
   conditions are retained. Immutable legacy readers use their own Expected effects Observable
   and command selector plus uniquely resolved declared sources/card; Problem order has no role.
   `tests.test_reader_adjudications` and `tests.test_measurement_corrections` cover actual report
   bytes, reordered/foreign IDs, ambiguous sources, lost selectors, weakened scope and full caveats.
   A carried original resolves to the newest explicit adjudication on the committed chain; output
   distinguishes stable finding identity, actual adjudication and current independent head so later
   recommendations cannot be silently replaced by an older, less complete instruction.
2. New `Global checks` rows carry Check/Outcome/Evidence. Draft validation and resume share the
   reader. Legacy annotations are tolerated with corroborating recorded evidence; missing,
   malformed, duplicate and contradictory evidence is a format/evidence refusal. A measured
   negative is never promoted to PASS. `tests.test_verification_checks` exercises all three actual
   reports and genuine failing controls. Product acceptance 71/78 remains distinct from a green
   regression execution.
3. The guard derives canonical IV identities from explicit, corroborated historical copies while
   keeping every occurrence addressable. New reports use `Carried target IVs`, exact original refs
   and Handoff scope; re-emission is refused before publication. Planning, closure, phase transitions,
   progress and resume use those same identities. Old raw ledger hashes are verified before
   canonical projection, including a later canonical row after historical raw rows.
   `tests.test_iv_identity` covers repeated carry, unrelated equal numbers, invalid copy provenance,
   exact card identity, planned aliases and the independent verification required for closure.
4. A supplement may bind an independently measured reader dependency owned by a verified card.
   Only that reader file moves into the dependent dirty-card writer's allowed scope; the verified
   card retains its sources and cumulative status. Fresh protected verification must check both the
   correction and affected behavior in exact supplementary tables. `repair-preflight`, declaration
   and the Codex launch/close paths retain the feedback and reader scope; known missing readers
   refuse dispatch before expensive workers. Their latest explicit prerequisite readings survive
   later carry-only heads, so changing report representation cannot erase a known refusal. `tests.test_reader_dependencies` and launcher tests
   cover valid and invented dependencies, missing readers/checks and unchanged owner scope/status.

`tests.test_asystent_round14_flow` reads the real Git history into a disposable shared-object clone.
It calls public resume on 12→13→14, refuses a next attempt at the actual bound, changes only the
fixture's test budget, commits a new eight-reader supplement, validates scope and attempt admission,
produces explicitly synthetic independent evidence, requires the dependency checks, appends a new
fixture ledger, and calls public resume again. It preserves all historical report hashes, verified
and dirty sets and the canonical IV set. The future verification is protocol test data, not evidence
that any Asystent behavior was repaired or that the operator authorized more work.

## Public state of the real Asystent

The real public `round_close.py resume` succeeds without rewriting or normalizing reports:

- historical attempts: 11; current-guide completed attempts: 3 (12, 13, 14);
- spent/bound: **14/14**, budget exhausted; `next_attempt: null`, `launch_admitted: false`;
- cumulative verified: **IMPL-109, IMPL-113**;
- dirty: **IMPL-108, IMPL-110, IMPL-111, IMPL-112**;
- canonical open set: **47 = 30 OP + 17 IV**; no EFF;
- original IV identities: 0506 IV-01…IV-04; 1759 IV-05…IV-13; 2258 IV-14…IV-17;
- historical copies: 1759 IV-01…IV-04 and 2258 IV-01…IV-13, **17 extra occurrences**;
- open-set digest: `25002c524aed2665652de043cb45d5ad86f19102cb4b8d5562442f1523b40a76`.

The public progress reader independently reports the same 14/14, 2/6 verified and 47 open
identities (30 OP, 17 IV).

No IV was closed merely by reconciliation, carrying, permission or a corrected reading. The
product remains incomplete. Publication loss/failure propagation, restart reconciliation, read-only
behavior, reserved-question provenance, inherited queue/storage gaps and OP-67 remain Asystent work.
The two publication failures in the diagnosis are evidence, not newly invented IV identities.

## Local validation

All published local gates passed on the final implementation tree:

- `python3 tools/concurrent_test_run.py`: **3,744 tests, 65 modules, 0 failed**, 281.0 seconds;
  all coverage shards were combined. The real-history flow test ran, rather than being skipped.
- Branch coverage: finding guard **93%** (floor 91), tools **86%** (83), scratch workspace
  **88%** (83), phase contract **87%** (85), learning report guard **98%** (95).
- `finding_guard.py check --root . --base HEAD`: 1,221 findings, 1,281 cards, 45 open in the
  toolkit's separate corpus; 1,047 artifacts, all Git-visible, no loss.
- `ruff format --check`, `ruff check`, mypy (29 source files), shellcheck and `git diff --check`
  passed. `skill_payload_budget.py` passed: largest skill 47,500 B; target 48,000 B and hard cap
  50,000 B unchanged.
- Context measurements were refreshed through `context_budget_rerecord.py apply --advance-provenance`
  and its required intermediate commit. Final provenance points at
  `caac817d76aed08592cff503d7d1b50e0a123be8`; `check --json` returns no defects. Every family ceiling,
  headroom rule and coverage floor is unchanged. Final delivery maximum is 231,690 B, below the
  original 231,754 B.
- `./install.sh` completed: 60 local links across Codex and Claude, 30 skills each.
- The focused final replay ran **35 tests**, including the real-history clone, in 113.579 seconds.
  Additional contract checks passed (44 tests). Earlier full passes exposed instruction-address,
  pinned-wording and stale-measurement defects; those were corrected before the green full run.
- Final read-only SHA-256 comparison matched all eight preserved source files. Asystent HEAD and
  status are unchanged, including its pre-existing untracked diagnosis.

The whole-gate log is local at `/tmp/plumbrule-round14-complete-gate.log`; public read-only outputs
are `/tmp/asystent-real-resume-round14-final.json` and `/tmp/asystent-round14-progress-final.json`.
The reproducible tests and this committed report are the durable evidence; those temporary logs
are convenience copies. No hosted CI, product test suite or deployment is claimed.

## Preparing further Asystent work after a separate budget decision

Nothing below is authorization to execute. The current bound remains 14.

1. Record the operator's exact new bound and decision in Asystent. Update the approved bound in
   `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-goal.md` and
   `docs/plumbrule/impl-guides/review-cycle-delivery-20260920-1531.md` consistently through the existing
   budget-amendment procedure. Keep Goal doc, First guide, Parent cycle, original requirements,
   all historical reports and spent count 14. Historical reports retain their original `N of 14`;
   resume accepts a historical bound only when `N <= recorded bound <= approved current bound`.
2. Re-read independent head 2258 and the diagnostic product failures. Use the four dirty cards on
   the same guide. The old terminal ledger's proposed repair scope omits IV-17 and the IV-15 reader
   dependency; do not execute that prose unchanged. Resolve OP-67's frozen-design/precondition
   conflict separately. Carry every original IV identity, including observations whose implementation
   appears fixed but lacks formal independent lifecycle closure.
3. Copy the toolkit-local `20260922-asystent-reader-repairs-draft.md` to a new minute-stamped
   supplement beside the Asystent guide, revalidate its exact head and commit that new supplement.
   It binds IV-07…IV-12 plus IV-15/IV-16, preserving full independent recommendations. IV-15 belongs
   to verified IMPL-109 but its reader is owned by the dirty IMPL-108 writer for this repair;
   IV-16 remains IMPL-110's ordinary reader correction. Schedule both reader changes before the
   OP-17 read-only product change, serializing shared paths. Do not repeat all of IMPL-109.
4. Run the commands below before workers. The supplement path must be replaced with the exact
   newly committed Asystent path. `repair-preflight` must report admission, then plan the known
   product repairs against existing declared scopes. Reader permission grants no additional product
   files: e.g. an unowned product path requires the existing explicit scope route before dispatch.

```sh
toolkit_root=/Users/botmateusz/workspaces/claude/claude-skills
asystent_root=/Users/botmateusz/workspaces/asystent-2
guide=docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md
verification=docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-2258.md
ledger="$asystent_root/docs/plumbrule/impl-guides/review-cycle-delivery-20260920-1531-ledger-20260921-2307.md"
supplement=docs/plumbrule/impl-guides/REPLACE-WITH-EXACT-NEW-SUPPLEMENT.md
python3 "$toolkit_root/tools/round_close.py" resume --root "$asystent_root" --guide "$guide" --verification "$verification" --ledger "$ledger"
python3 "$toolkit_root/tools/round_evidence.py" measurement-repair --root "$asystent_root" --guide "$guide" --verification "$verification" --supplement "$supplement"
python3 "$toolkit_root/tools/round_evidence.py" repair-preflight --root "$asystent_root" --guide "$guide" --verification "$verification" --ledger "$ledger" --supplement "$supplement" --cards IMPL-108,IMPL-110,IMPL-111,IMPL-112
```

5. Invoke `/start-impl` with the exact guide, `IMPL-108,IMPL-110,IMPL-111,IMPL-112` and exact 2258
   feedback. Forward that head and supplement as `--verification`/`--measurement-repairs` to
   plan/launch/declaration/collection/close commands. Complete receipts must cover every attempted
   dirty card; preflight refusal is blocked work, not a successful no-op. The normal attempt spends
   exactly one additional round.
6. Fresh independent `/impl-verify` must read original requirements, the supplement and full IV
   recommendations, check reader diffs and unchanged acceptance, measure positive/negative cases
   and affected OP-17 behavior, and emit both measurement-verification tables. IMPL-109's full-card
   row abstains (`not checked`) while its narrow reader dependency is freshly measured. Carry
   original IV refs rather than emitting copies. Validate the new report before committing, retain
   a new ledger observation and run public resume again. Only genuinely independent closure may
   remove work; cumulative-clean is still required before the separate IV-guide route.

Installed skills remain local; no remote publish, tag or Asystent deployment is implied.
