# Toolkit repair after Asystent rounds 17–18

2026-09-24. Toolkit baseline: `520d1030c4209bdfcbf3a4e93fbf65e9fe0389cc` (the commit the
diagnosis checked), branch base `6ba0105` (two parked learnings committed on request). Input
diagnosis: Asystent's read-only `docs/diagnostics/2026-09-24-post-round18-cycle-diagnosis.md`
(committed there as `98b72cc`, evidence only). Asystent code, reports, decisions, ledgers and Goal
were not changed; its budget stays 18/18 and nothing here authorizes attempt 19.

This is acceptance of toolkit behaviour, not of Asystent. Mock and fixture evidence are listed
separately from real execution below.

## What changed

| Gap | Repair | Commits |
|---|---|---|
| T1 public resume/terminal after a guide change | `round_close.resume_machine` follows a guide whose Source is exactly one verification report of an earlier guide in the same Goal package back to its chain root, bootstraps cost once, replays each segment's attempts and ledger observations, and re-admits each direct-only target-IV replan through `accept_target_iv_guide` from the committed guide and its source head. Cost continues; nothing restarts. Refused: a head with a later attempt, verification or second guide; a head that already starts a committed replan guide; ledger guide runs contradicting the chain; package mismatch; round gaps; evidence the contract rejects. Replan guide + its source head before the first attempt reconstructs the admission, so `round_evidence.py repair-preflight` admits that attempt publicly (the direct driver is no longer needed). The terminal owner binds every guide of the chain. Typed direct-origin/carried/re-carried, EFF and full-audit replans are not reconstructed and refuse. | `0f42a4f`, `98bad7e`, `0e7bde1` |
| T2 historical reader adjudication closure | An observed historical adjudication IV keeps the chain dirty; the next direct-only replan must card exactly the open historical IVs through typed `HistoricalTargetIVProvenance` (Goal source outside current cards/sources, one card sourcing only it); that card's own verification closes it, with no operator row. Typed replans carry it forward uncarded; a BOUND/STALL stop hands it over (it is cycle lineage from observation); a real `landed`/`rejected` decision still works. | `a72fa4a`, `32179ff` |
| T3A re-measurement scope | `VerificationEvidence.remeasured_cards`: only cumulatively verified target cards outside the attempted set, each with a measured outcome; a downgrade keeps the cumulative union and needs its IV. Resume reads them from the report's measured rows; draft preflight requires each by exact ref in `Re-measured set`. Legacy abstained rows replay unchanged. | `a72fa4a`, `98bad7e` |
| T3B full suite vs verifier | One owner: `references/protected-delivery-evidence.md` `## Full-gate evidence`. Producer = orchestrator's integrated `Final tests:` run at the result commit; input = committed tree minus lifecycle artifacts (no exemption in the toolkit's own repository, whose gate reads that corpus); reuse only when `round_evidence.py gate-reuse --root <repo> --measured <R>` exits 0; otherwise the verifier runs both gates. Draft preflight (with a root) refuses a full-gate PASS that names anything but the verified commit or a strict ``reused from `<R>` `` checked by gate-reuse. Targeted tests, behaviour checks and negative controls always run. | `da851bd`, `3acf22f` |
| T4 requirement meaning in planning/review | impl-guide: a card inherits meaning and cardinality; a Recommendation is a mechanism, never a narrower target; counting DoD covers two distinct items in the smallest unit the key reads (one sentence, one paragraph), across units, a repeat and an excluded input; a green suite never replaces the expected-effect bullet; narrowing needs an answered `**Decision needed:**` or open findings. impl-verify: smallest container, counterexample or admitted limitation prevents `verified` unless an operator decision narrowed it, only a Probe-defect adjudication adopts a reading, fewer inherited cases is ⚠️, limitation is never a note. Regression examples: `tests/fixtures/skill-behaviour/requirement-meaning-cases.json` read by `RequirementMeaningCasesTests`. | `9253f60`, `9a9868c` |
| Budget bookkeeping | impl-verify trimmed so start-impl keeps the delivery maximum; tool-owned context re-records at unchanged ceilings. | `f42de92`, `8e3426e`, `fd9a020`, `1047104` |

## Acceptance evidence

**Fixture and mock evidence (tests; fake owner transports).**

- T1: `RoundCloseReplanResumeTests` builds the real 17→18 shape (round 4 on the first guide, an
  adjudication IV observed in the same round, a same-guide repair that carries one IV and emits
  another, an operator `landed` decision, a target-IV replan, round 6 BOUND at 6/6) and drives the
  public CLI: 6/6, `next_attempt=null`, dirty `IMPL-4`, digest of the one open IV, identical output
  on repeat. Refusals: dropped carried IV, contradictory ledger guide, second guide from one head,
  later attempt on the replaced guide, other-cycle package, round gap, replaced head. Admission-only
  resume admits exactly the replan's full card set. `TerminalOwnerReplanTests` drives the public
  terminal over it with the fake Codex transport, the fake Claude CLI protocol and the real staged
  gate: BOUND 6/6, marker and handoff, idempotent `--collect`, one owner call, both guides in the
  source inventory. The same-guide `RoundCloseResumeTests`/`TerminalOwnerTests` are unchanged.
- T1 on the exact Asystent bytes (read-only clones): public resume at `ebc7e4e` → 18/18,
  `next_attempt=null`, dirty `…-1144.md#IMPL-116`, `{OP:0, IV:1}`, digest
  `de932a2f…d78db159c` = ledger O(9); public `repair-preflight` at `f44e100` admits the eight
  round-18 cards and refuses a partial set; public terminal with a fake owner transport → BOUND
  18/18 and handoff. The live Asystent checkout stayed clean at `98b72cc`.
- T2: contract tests for the mixed set (historical IV + carried + current IV), the clean chain,
  every negative, typed routes, BOUND stop; `finding_guard` closes the IV through its replan card's
  verification with no decision row while OP-03 keeps its original closure; the public-resume
  variant `historical_card=True` shows the same with no `operator-decisions` file.
- T3A: resume of a same-guide repair that re-measures a verified card as `partial` keeps cumulative
  `verified`, latest `partial`, its IV open; undeclared re-measurement is refused before
  publication; a legacy declared-but-abstained row still resumes.
- T3B: `FullGateReuseTests` (unchanged inputs reusable; lifecycle-only publication reusable;
  `src/`, `tests/`, `check.sh`, lockfile, `acceptance/`, `docs/reference/`, README, `docs/diagnostics/`
  each invalidate; non-ancestor and unknown commits refused; the toolkit's own repository gets no
  exemption) and `FullGateCurrencyTests` (fresh run accepted; old run needs the strict claim; stale
  run beside the verified commit, `reusing`, unresolvable reused commit refused; `gate-reuse exit 0`
  is not a gate exit; no-root legacy parsing unchanged).
- T4: the fixture's round-18 observations read `partial` against the recorded `verified`; only an
  operator decision naming every covered case narrows; controls cannot be dropped; both skills name
  every fixture unit, control and rule.

**Real execution.**

- Real protected owner smoke on a fictional repository with the replan history above plus the T2
  route (adjudication IV carded by replan card IMPL-5, no decision file). Controller: this Claude
  Code session running the public `round_close.py terminal --context … --timeout 900` at toolkit
  `0e7bde1` (tested bytes: `terminal_owner.py` `c2aaeb2e…`, `round_close.py` `de6e71aa…`, phase
  contract `153bb002…`). Owner: Claude Code 2.1.281, native session
  `3276033d-321c-4176-bc13-a88a7c25aec6`, `claude-opus-5-5`, effort `max`, exactly one launch
  (`calls.json`), three bound bootstrap hash/HEAD commands, 21 original reads. Result: `blocked`,
  6/6, `product_success=false`, `launch_admitted=false`, ledger commit `3faf9e1`, marker and
  handoff digest `5b58e7bd…ecac9781`. Two later `--collect` runs with the final code returned
  byte-identical results, no new commit, no second launch. Evidence (hashes in
  `evidence-sha256.txt`): `~/.local/state/plumbrule/evidence/20260924-r18-replan-terminal-smoke/`.
- Real-model behaviour check of the T4 instructions (planner and verifier, old `6ba0105` vs new
  instructions, two runs each, same IV-22/IMPL-42 materials): both planners on the old instructions
  kept a part-text key and no one-paragraph/one-sentence DoD case; both on the new instructions keyed
  per request and put both cases, the repeat control and the own-intention control in the DoD.
  Verifiers given the explicit round-18 observation table returned `partial` under both versions,
  so that half shows no difference in this controlled setup.
- Adversarial review (five dimensions, one skeptic per finding): 20 findings, 13 confirmed; the
  four majors (replaced head accepted, legacy re-measure refusal, stop with an uncarded historical
  IV, stale PASS beside the verified commit) and the confirmed minors were fixed in `32179ff`,
  `98bad7e`, `3acf22f`, `9a9868c`; seven were refuted.

**Gate.** The published local block at `1da1d6f` (with `ASYSTENT_REPRO_ROOT` set, so the four
real-history modules ran): `concurrent_test_run.py` **3853 tests across 72 modules, 0 failed,
652.3 s**; coverage finding guard 93% (91), tools 86% (83), scratch workspace 88% (83), phase
contract 88% (85), learning guard 98% (95); finding guard check, skill payload budget, ruff format
and check, mypy and shellcheck all exit 0. `context_budget_rerecord.py check` is OK at unchanged
ceilings.

## Limits

- Public reconstruction covers same-guide chains and direct-only target-IV replans. Typed
  direct-origin, carried and re-carried replans, EFF and full-audit replans refuse.
- A regression of an earlier guide's card found during a replan's verification cannot yet be
  recorded (an IV may name only current target cards).
- Full-gate reuse is a tree comparison: environment and command identity stay the verifier's
  responsibility; the lifecycle exemption assumes the target's full gate does not read lifecycle
  artifacts (only this toolkit's repository is detected). The Asystent acceptance sweep is governed
  by its own runner, which still refuses reuse by default.
- A limitation written as free prose in a real report is not machine-detectable; the rule is
  instruction plus review.
- Budgets: impl-guide has 285 B under its 48,000 B target (the D-42 500 B floor was already
  breached before this work at 298 B); the delivery family sits 53 B under its 1.10 ceiling rule.
  `context_budget_rerecord.py` cannot record a maximum returning to an earlier holder.
- The real smoke is macOS, Claude Code 2.1.281, fictional repository, BLOCKED path. A real owner
  on the exact Asystent history (≈1.9 MB of originals) was not run, and would write a terminal
  ledger into Asystent.
