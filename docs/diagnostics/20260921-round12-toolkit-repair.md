# Round 12 toolkit repair and Asystent continuation

This is bounded delivery evidence, not a lifecycle report. It emits no finding and closes no
Asystent requirement. Baselines: toolkit `935b988` (15.1.0), Asystent
`cb1323550716cba573fb4378d4649e4c8cdec057`. Both were still HEAD at investigation start.
Asystent was read-only throughout: no implementation, acceptance sweep, document edit or cycle run.

## Causes and repairs

- A reader correction required an already independently verified correction card, while dirty
  current cards prevented an IV replan from creating one. A fresh committed same-guide supplement
  now authorizes only the exact independently adjudicated reader change during dirty repair.
  The phase machine retains the IV and requires the later verifier to check the correction.
  Original requirements, other acceptance conjuncts, closed cards and spent rounds survive.
- The lifecycle parser canonicalized `docs/plumbrule/{audits,impl-guides}` references, while progress
  and preflight compared physical paths. Identity comparisons and open-set digests now share the
  canonical identity; physical paths still serve filesystem and Git reads. Implementation report
  replacements retain one delivery-round identity instead of consuming another attempt.
- Cost-only bootstrap discarded the completed current round's verification state. `resume` reads
  committed package/report/ledger evidence and replays ordinary executable transitions. `replay`
  is for bootstrap; it is not an active-cycle resume command.
- Writer-union freshness proved only the interval beginning at the last collected wave. Card
  coverage is now checked against the attempted report/guide scope, with manifest attribution.
  Integration receipts cannot substitute for absent card receipts. No-op and reusable receipts
  retain their provenance and remain subject to the existing Git checks.
- Planning compared Scope with Agents without establishing the full behavior path. The existing
  planning step now traces input, mechanism, production call and observable result, with explicit
  dependency and integration owners. The worker protocol requires a precise scope blocker and
  correction; wiring an existing module alone is neither an architecture change nor completion.

## Read-only reproduction after repair

`round_close.py resume` reads the actual retained reports, not expected constants:

| State | Derived value |
|---|---|
| Verification head | `i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-0506.md` |
| Attempted / outcomes | 6 / 1 verified, 4 partial, 1 failed |
| Verified | IMPL-113 |
| Dirty | IMPL-108, IMPL-109, IMPL-110, IMPL-111, IMPL-112 |
| Open findings | 43 OP, 4 IV |
| Cost | 11 historical + 1 completed current = 12 of 14 |
| Next attempt | 13 |
| Launch admitted by resume | false |

The restored machine also retains ledger observation 1 and its canonical 47-member open set;
the state is available to the next transition, not only printed as a status projection.

The retained `readiness3.json` still proves its narrower four-writer Git union at `f2fab63`.
Against the six attempted cards, the new check refuses with:
`missing card receipts: IMPL-108, IMPL-109, IMPL-110, IMPL-111, IMPL-112`.
The missing per-wave receipts must be recovered and merged, not invented from report prose.

## Continuation commands

From the toolkit checkout, reconstruct the state without executing product commands:

```sh
python3 tools/round_close.py resume \
  --root /Users/botmateusz/workspaces/asystent-2 \
  --guide docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md \
  --verification docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-0506.md \
  --ledger /Users/botmateusz/workspaces/asystent-2/docs/cycle-state/review-cycle-delivery-20260920-1531-ledger-20260920-1531.md
```

Before launching attempt 13, follow `references/measurement-corrections.md` to commit and validate
one new repair supplement linked to that exact guide and verification head. The ready-to-review
table is in `docs/diagnostics/20260921-asystent-round12-measurement-repairs-draft.md` in the toolkit;
it has not been installed in Asystent. It must carry:

| IV | Source / current card | Permitted reading correction |
|---|---|---|
| IV-01 | OP-50 / IMPL-112 | Count actual durable module work rows, not every table whose name resembles work/job/queue |
| IV-02 | OP-54 / IMPL-109 | Distinguish operations triggered by source instructions from ordinary capture/extraction rows |
| IV-03 | OP-10 / IMPL-108 | Read a D8.4 wrapped title's text when resolving the series title |

Use the IV's exact Location cell and full Recommendation through the validator, not this summary.
After committing the new supplement in Asystent, validate it from the toolkit checkout:

```sh
python3 tools/round_evidence.py measurement-repair \
  --root /Users/botmateusz/workspaces/asystent-2 \
  --guide docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md \
  --verification docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-0506.md \
  --supplement <exact-new-committed-supplement-path>
```

For OP-54, `recalc=exit4` remains a product failure against `recalc=same_source_id`; correcting
`work` cannot satisfy the card. `at_target` and all other acceptance conjuncts remain unchanged.
IV-04 remains ordinary test-coverage repair inside IMPL-112's owned test file, without a required
product change. OP-56/65 were not independently adjudicated reader
defects and gain no permission from this supplement.

After document/ownership blockers below are resolved, the exact skill invocation is:

```text
/start-impl docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md IMPL-108,IMPL-109,IMPL-110,IMPL-111,IMPL-112 docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-0506.md
```

The orchestrator must restore the machine, validate the supplement, and pass its typed corrections
to `begin_implementation_attempt` before launching. Supply the same supplement and verification
to declaration/collection so the adjudicated reader paths have explicit owners. Preserve IMPL-113.
Publish a new implementation report, collect all selected card writers and integration/report
writers, and pass scope-aware preflight before launching the fresh independent verifier. That
verifier checks the original requirements plus every admitted correction; only its ordinary
verdict may close cards. No tool admission by itself means the product is unblocked or correct.

## Asystent documentation still required before round 13

1. Commit the fresh correction supplement. Do not edit the immutable recovery guide or 0506 report
   to insert correction rows retroactively. Update mutable executor instructions to point to this
   route and the unchanged requirement boundary.
2. Resolve the concrete scope/dependency blockers in retained wave notes. For IMPL-108, explicitly
   assign work reaching `search/sources.py`, `views/render.py`, `views/questions.py`, `cli/read.py`,
   extraction and the bootstrap people fixture to their existing owners, and name who integrates
   and measures each source requirement. Where accepted scope does not cover the required edit,
   obtain a reviewable scope correction; do not silently broaden an immutable guide. For IMPL-110,
   distinguish publication wiring/last-candidate handling and refusal pending-item work from an
   actual architecture decision. A no-op receipt is not evidence these requirements are complete.
3. Append a corrected continuation/status projection: 12/14, next 13, one verified card, five dirty,
   43 OP and 4 IV. Explicitly supersede the ledger's stale zero-progress display and the 0506 prose
   claiming 41 OP/no OP closure; retain those historical bytes. OP-02, OP-03 and OP-07 closed through
   independently verified IMPL-113.
4. Retain the complete per-wave collection/attribution inputs for all selected writers, including
   legal no-op receipts, and regenerate readiness at the new admitted HEAD. Keep the original
   deficient collection as historical evidence. Record exact required readings under each card.
5. Keep the package Goal/First guide/Parent cycle, approved bound 14 and predecessor cost unchanged.
   Record the supplement reference and independent correction checks in the new reports so a later
   resume reconstructs this attempt. Do not restart bootstrap or repeat IMPL-113.

## Verification

Small fixture regressions were run before their fixes: physical-path required readings were
wrongly rejected, one-of-six receipt coverage was accepted by the old Git-only union, and the
same-attempt report replacement overcounted progress. Regression cases cover alias-only set changes
and digest stability, report/source mismatches, missing card receipts, integration impersonation,
legal no-op and unchanged retained evidence, committed evidence rewrites, missing independent IV,
foreign guide/card/source, and attempted acceptance weakening.

The three actual 0506 adjudications were also read successfully in a tiny temporary Git fixture
holding the exact source/guide/report and prospective supplement, with read-only object alternates
to prove the historical admission. It admitted only the three exact reader paths to their existing
owners. No Asystent file, Git administration or product command changed. The phase-machine test
demonstrates execution permission followed by mandatory independent checking; OP-54 remains partial
when its separate recalc requirement fails. This is permission and verification-path evidence,
not an assertion that any Asystent probe was repaired here.

The published local gate was exercised on this delivery:

- `python3 tools/concurrent_test_run.py`: 3,705 tests across 60 modules in 293.2 s. Three
  modules exposed stale prose-contract expectations after the command/example changes, plus two
  behavioural-output assertions misclassified as prose checks. The expected commands/fingerprint
  were updated to the new contract, and those two assertions now compare exact action results.
  No production code changed after this full run. The five edited test modules were rerun together:
  `python3 -m unittest tests.test_artifact_roots tests.test_lightweight_contract
  tests.test_runtime_execution_contract tests.test_codex_thread tests.test_round_close` — all
  573 tests passed in 122.266 s. Other modules passed in the full run; the costly full suite was
  not repeated without a production change.
- All unchanged coverage floors passed: finding guard 93% (floor 91), tools 86% (83), scratch
  workspace 88% (83), executable phase contract 87% (85), learning-report guard 98% (95).
- Ruff format/check, mypy (27 source files), shellcheck, skill payload budget and context-budget
  provenance check passed. Neither skill/context ceiling nor coverage floor was raised.
- `finding_guard.py check --root . --base HEAD` passed with the final staged delivery. No lifecycle
  artifact was rewritten. `./install.sh` installed the existing 30-skill package for Claude and
  Codex (60 managed links), without handwritten copies.

Implementation commits start at `288cd96ee537a8193b2c72d7b189a9c9b1305e57`; final production code
and context provenance are at `9664a25759edb4faa9b3c5bec508053a1104d93a`, followed only by this
diagnostic and test-contract alignment. Delivery is local on `codex/round12-toolkit-repairs`:
committed and installed, not pushed or merged. Asystent remains clean at
`cb1323550716cba573fb4378d4649e4c8cdec057`; no round-13 implementation or product acceptance run
was started.
