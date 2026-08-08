# Implementation Report — current immutable named-model carry-forward

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310.md`
- **Source report:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md`; `docs/audits/operator-findings-20260808-2310-current-immutable-named-model-carry-forward.md`
- **Invocation mode:** target-IV replan, initial/full attempt — delivery round 3/5
- **Verification feedback:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md`
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md`
- **Newest prior implementation evidence:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-impl-report-20260808-2233.md`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310.md#IMPL-01`
- **Result commit:** `2d5062da19a3cdcf8362ed586363d6cd5a24c7d4`
- **Toolkit version:** 7.2.0
- **Runtime and workspace mode:** Codex, shared working directory; one sequential workstream.
- **Reasoning tier applied:** Workstream A (`IMPL-01`) — tier `high` resolved to **gpt-5.6-sol** at effort **high**, per-agent; no mixed-tier uplift or degradation.
- **Agent bases:** `80671189f98349b06cdaf60ffdbe92fd48cf6ee8`, confirmed before edits; no mismatch.
- **Baseline tests:** `NamedModelInReportsTests` 8 tests with the two exact target-field failures recorded by the guide; no complete-suite baseline count was recorded before this attempt.
- **Final tests:** Python 719/719; Node 285 passed, 3 intentional skips, 0 failed.
- **Branch coverage (changed files):** repository floors green: `references/finding_guard.py` 93%, `tools/*` 89%.
- **Mutation score (changed files):** N/A — no score-producing runner is configured; all six targeted failure-oriented source mutations reddened their contract.
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310.md#IMPL-01` | implemented | `2d5062d`; `tests.test_review_cycle_phase_contract` 52/52; `NamedModelInReportsTests` 10/10 |

The implementation adds no second lifecycle store and does not alter either immutable historical
report. `TargetIVReplanEvidence` still has exactly one direct source report: the current dirty
verification head. The carried predecessor IV and canonical OP are accepted only through immutable
typed provenance proving the exact current-head parent set, the exact OP parent set, and complete
per-card source mapping. The direct-only route remains intact. The content guard accepts only the
one complete field in the immutable target report through its own exact `{field, reason, finding}`
entry; shortened, broadened, foreign, stale, unbacked, or future unnamed-model fields remain red.

## Architectural changes

- Added a narrow `CarriedTargetIVProvenance` value to the existing in-memory phase oracle. It carries
  no serializer, registry, discovery, or persistent state.
- Extended the report-content parser only for a structured `Workstream …: high|standard|economy`
  resolution form, leaving ordinary priority prose outside the named-model subject set.

The card specified no `probe_runner` probe. Its required failure-oriented mutations were run
directly against the phase-contract source and content contract: removal of direct-current-head,
parent-set, direct-source, card-provenance, and exact-field guards each reddened its corresponding
test.

## Quality gates

- `python3 -m coverage run --branch -m unittest discover -s tests -t .` → 719 tests, OK.
- `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` → 93%.
- `python3 -m coverage report --include='tools/*' --fail-under=83` → 89%.
- `python3 references/finding_guard.py check --root . --base HEAD` → 508 findings, 278 cards, 207 open; 473/473 artifacts compared.
- `python3 tools/skill_payload_budget.py`, Ruff format/check, configured mypy, ShellCheck, and `git diff --check` → green.
- Node 22: `npm audit` → 0 advisory paths; `npm run test` → 285 pass, 3 intentional skips; coverage, format, and lint → green.

## Delivery phase snapshot

- **Current guide:** `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310.md`
- **Direct verification-chain head:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md`
- **Carried target IV:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md#IV-01`
- **Current target IV:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md#IV-01`
- **Canonical transitive OP:** `docs/audits/operator-findings-20260808-2310-current-immutable-named-model-carry-forward.md#OP-01`
- **Pending implementation admission:** consumed by this report; awaiting fresh verification.
- **Outcome/effect queue:** none; outcome is illegal while either target IV remains open.
- **O(n):** 207 exact open refs; **left(n):** `[]`; **entered(n):** `[]` (comparison with the immutable guide-admission observation at `8067118`; this implementation emitted no lifecycle ref).
- **Target subset:** the two exact IV refs and the canonical OP above; no legacy ref entered the target subset.
- **Entering subject/cycle/cost:** `immutable post-rule report named-model carry-forward` — prior cycles 2, current attempt cost 3; delivery round 3/5.

## CLAUDE.md Changes Made

Reviewed `CLAUDE.md`; the change is a narrow in-memory lifecycle and corpus-contract repair, not a
new project-wide coding convention, so no durable CLAUDE.md edit was warranted.

## Deviations from plan

None.

## Failed / skipped cards

None.

## Follow-up

Start a fresh session and print/open:

```text
Implementation report under test: docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-impl-report-20260808-2342.md
```

Then run the active, interface-gated verification form:

```text
/impl-verify docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310.md docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-impl-report-20260808-2342.md
```

## Handoff

- Source: `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310.md`, `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md`
- Scope: `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310.md#IMPL-01`
- State: implemented
- Evidence: `2d5062d`; full Python and Node 22 gates listed above
- Next: `/impl-verify docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310.md docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-impl-report-20260808-2342.md`
