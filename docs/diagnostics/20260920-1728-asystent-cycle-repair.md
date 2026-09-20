# Asystent-2 cycle repair — controlled evidence

This is a delivery evidence note, not a lifecycle report. It emits no finding, imports no verdict
and closes no asystent-2 requirement. Toolkit baseline: `9a508590e016a21f8badf4e50c47ae8cea445fc7`.
Read-only project evidence: `asystent-2@095765a1e34983dd47ee0d5e36b012c859860e4f`, plus its existing
uncommitted continuation draft. Product commands were not executed.

## Attribution and repair

| Observed cause | Attribution | Delivered change |
|---|---|---|
| Active IV-first prose contradicted dirty-first oracle | Confirmed toolkit defect | Align skills, phase reference, generated Goal prompt and verifier recommendation; oracle unchanged |
| Wrong Goal basename and accepted unlimited budget | Project package/executor errors; missing early toolkit enforcement | Compose existing phase/context/source/plan checks in identity-only intake, full editable-package preflight and replay |
| Missing runner.drain callsite; later cli/control.py outside agent ownership | Project planning/execution defects | Plan entry → callsite → write → read; recompose ownership after final card review; repeat existing plan_admission in declare |
| Original whole stdout/state readers survived independently verified corrections | Continuation inheritance risk | Exact unchanged source + original card + adjudicating IV + corrected card + independent verification + rejected/adopted excerpts |
| Missing recordings followed by missing writer receipt | Report author/executor errors; late detection | Existing report preflight checks readings and the committed report/writer union before semantic launch; evidence-only same-guide repair retains authorship |

No asystent-2 probe, test, product implementation, historical report or requirement was changed.
Its 46/78 probe reading, 59 partial/19 not checked original-card rows, 46 open OP, 14 open OP with
previously green probes, and unmeasured final outcome remain distinct historical facts.
This work provides no evidence of 50% weekly-usage consumption or of pilot/live readiness.

## Controlled reproduction

- `tests.test_review_cycle_phase_contract`: the existing sequential dirty-card + IV regression
  admits same-guide repair, preserves IV, rejects premature replan, then admits its IV guide after
  cumulative cards become clean. Active-instruction and Goal-prompt regressions cover the prose.
- `tests.test_round_close.RoundCloseReplayTests`: malformed historical Goal + exact predecessor
  cost 11 → draft preflight → committed replay admits attempt 12. After a committed successor
  observation at 12, replay admits 13. It inherits no verification head or verdict. Resetting the
  baseline to 0/10, changed source/BCs, missing predecessor proof, unsupported/noninteger budget,
  fenced approval and duplicate metadata refuse. Closed card source refs do not become repairs.
- `tests.test_round_evidence`: adding cli/control.py to final IMPL-89 Scope while retaining the
  old agent line refuses before launch resolution/output; recomposing the line passes.
- `tests.test_measurement_corrections`: both stdout→stable data and recursive state→record.state
  corrections survive with exact independent authority. Old-reader restoration, unrelated cards,
  partial/writer claims, uncommitted edits to historical evidence and
  receipt/measurement-commit mismatch refuse.
- `tests.test_report_preflight`: missing readings/receipts, stale or edited report bytes, a report
  without its writer, hidden text and unrelated-table substitutes refuse. An immutable same-guide
  product scope with a no-op measuring worker plus a new integration report writer passes without
  product edits, historical report changes or finding closure.

The read-only actual-project control also accepted the exact IMPL-78→105 and IMPL-11→102
adjudication chains, under asystent-2's `docs/plumbrule/impl-guides/`:

- Original: `operator-findings-20260916-2205-i1-alpha-impl-guide-20260916-2326.md#IMPL-78`
  and `#IMPL-11`.
- Adjudication: `operator-findings-20260916-2205-i1-alpha-verify-report-20260918-2035.md#IV-04`
  and `#IV-01`.
- Corrected cards: `operator-findings-20260916-2205-i1-alpha-impl-guide-20260919-0054.md#IMPL-105`
  and `#IMPL-102`.
- Independent verification: `operator-findings-20260916-2205-i1-alpha-verify-report-20260919-0341.md`.

The commands read Markdown and Git only, and carried no historical source closure.

## Existing continuation: actual replay is still not admitted

Read-only full package-preflight on the existing draft refuses its explicit `Budget state: pending`.
A test-only in-memory overlay with bound 14 accepted its 46 exact refs, six cards, eight unchanged
BCs and committed cost predecessor at `095765a...`, SHA-256
`8108dcb1db740399e4b305b263a052221fa758754b0c22720c68d884b356fcf8`, retaining 11 attempts.
That simulation is not operator approval or real replay admission.

The remaining package actions belong to asystent-2, which this task did not edit:

1. Obtain the finite additional-attempt budget. Unlimited remains unsupported; no substitute 5 or
   huge synthetic bound was introduced.
2. Record the selected total `Round bound` in both Goal and plan, replacing the proposed-bound
   label, and resolve the pending budget state consistently. Recompute the Goal digest in the
   ephemeral facts. Carry the exact measurement-correction rows when re-emitting the guide.
3. Freeze/commit the corrected package and ledger with their predecessor refs. The stock replay
   requires committed cost evidence and currently refuses the uncommitted successor ledger.
4. Run full package-preflight and stock replay; only actual admission permits implementation.

## Verification and delivery boundary

Implementation: `ceac0e43659b546d87d58de04a4319dab12cf12a`; final regression and context
provenance: `c5e7553831b6e0243e44b3ce194814f5e386eda5`, on `codex/asystent-cycle-repairs`.
The full published local release block passed on the latter commit:

- `python3 tools/concurrent_test_run.py`: 3,669 tests, 60 modules, 307.4 seconds, zero failed.
- Branch coverage: finding guard 93% (floor 91), tools 86% (83), scratch workspace 88% (83),
  phase contract 87% (85), learning report guard 98% (95).
- Finding guard: 1,221 findings, 1,281 cards, 45 open in **the toolkit**; no lossless violation.
- Skill payload budget, ruff formatting/lint, mypy (27 source files), and shellcheck all passed.
  Largest skill 47,465 bytes; target 48,000 and hard cap 50,000 remain unchanged.
- Context measurements were re-recorded using the existing tool, then its check passed;
  all context ceilings remain unchanged.
- `./install.sh` succeeded: 30 skills linked for Claude Code and 30 for Codex.

Reproduce the bounded cases from the toolkit checkout (temporary fixture repositories only):

```sh
python3 -m unittest \
  tests.test_review_cycle_phase_contract.EvidenceAndTransitionTests.test_open_target_iv_admits_the_repair_it_orders_before_the_replan \
  tests.test_round_close.RoundCloseReplayTests.test_eleven_attempt_metadata_correction_preflight_then_real_replay \
  tests.test_round_close.RoundCloseReplayTests.test_metadata_correction_cannot_reset_cost_or_rewrite_requirements \
  tests.test_round_evidence.RoundEvidenceTests.test_review_added_product_callsite_requires_recomposed_agent_ownership \
  tests.test_measurement_corrections \
  tests.test_report_preflight
```

The published gate uses Python 3.14.5 with the existing skill-runtime dependencies. Clearing the
inherited PYTHONPATH made markdown_it unavailable; it was restored before any gate result was
accepted. The first full run found stale prose-location/hash regressions; those were aligned with
the changed contract, independently reviewed for assertion weakening, and the complete run was
repeated successfully. No floor, oracle invariant or assertion-subject guard was relaxed.

Independent review found and corrected stale successor-count comparison, hidden/duplicate
metadata admission, and independent-receipt/measurement-commit binding. Earlier scoped review
also fixed report-byte/writer binding and hidden/unrelated reading substitutes. Re-review is clean.
No remote push, product deployment, version bump or asystent-2 implementation occurred. The two
pre-existing untracked docs/learnings files were excluded from every commit.
