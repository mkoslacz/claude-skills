# Implementation Report — exact re-carried IV ancestry and outcome boundary

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000-impl-guide-20260809-0010.md`
- **Verification feedback read:** `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000.md`
- **Invocation mode:** target-IV replan, initial/full attempt for this newly admitted guide — delivery round 4/5
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000.md`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000-impl-guide-20260809-0010.md#IMPL-01`
- **Result commit:** `ed8f140fa8115ccce86051d1cd34877902411dfd` — `fix: retain re-carried IV origin through outcome [IMPL-01]`
- **Toolkit version:** 7.2.0
- **Runtime and workspace mode:** Codex, shared working directory; one sequential workstream.
- **Reasoning tier applied:** Workstream A (`IMPL-01`) — tier `high` resolved to **gpt-5.6-sol** at effort **high**, per-agent; no mixed-tier uplift or degradation.
- **Agent base:** `a4d8518448d155b030dee8e25e18c9683c43ac57`, confirmed before edits; no mismatch.
- **Baseline tests:** phase-contract 52/52; no complete-suite baseline was used to mask a later result.
- **Final tests:** Python 722/722; Node 285 passed, 3 intentional skips, 0 failed.
- **Branch coverage (changed files):** repository floors green: `references/finding_guard.py` 93%, `tools/*` 89%.
- **Mutation score (changed files):** N/A — no score-producing runner is configured; 13 failure-oriented source mutations reddened their contract.
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000-impl-guide-20260809-0010.md#IMPL-01` | implemented | `ed8f140`; phase-contract 55/55; independent positive admission, nine refusals, and 13 source mutations |

The repair introduces a separate frozen `RecarriedTargetIVProvenance`, not a general ancestry list.
It requires exactly the current `0000` IV, immediate `2247` IV, ancestor `2200` IV, canonical
`OP-01`, and origin `OP-02`; the direct source remains the singleton current verification report.
The fixed proofs bind `0000 → 2247`, `2247 → 2200`, canonical `OP-01 → 2247#IV-01`, and original
`IMPL-02 → OP-02`, with the ancestor IV naming that original card. The origin is reclassified from
global `O(n)` only after those proofs pass. The next target-finding and target-open sets both retain
all five refs, so outcome refuses if either OP alone remains open.

## Architectural changes

- Added one finite, in-memory `RecarriedTargetIVProvenance` shape beside the existing direct and
  one-predecessor carried shapes.
- Bound every target card to the exact five-source set and retained both OPs in target state.
- Added positive, adversarial, compatibility, and source-mutation coverage without adding a
  serializer, registry, discovery mechanism, sidecar, or second lifecycle store.

## Quality gates

- `python3 -m coverage run --branch -m unittest discover -s tests -t .` → 722 tests, OK.
- `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` → 93%.
- `python3 -m coverage report --include='tools/*' --fail-under=83` → 89%.
- `python3 references/finding_guard.py check --root . --base HEAD` → 509 findings, 279 cards, 208 open; 475/475 artifacts compared before this report is staged.
- `python3 tools/skill_payload_budget.py`, Ruff format/check, configured MyPy, ShellCheck, and `git diff --check` → green.
- Node 22.23.2: `npm audit` → 0 advisory paths and 0 exceptions; `npm run test` → 285 passed, 3 intentional skips; coverage, format, and lint → green.

## Delivery phase snapshot

| Pointer / queue | Exact value at this implementation boundary |
|---|---|
| entry projection | `none` |
| ordered root sources | [`docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md`] |
| work source | `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000.md` |
| effect source / current effect source | `none` / `none` |
| closure guide | `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137.md` |
| current guide | `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000-impl-guide-20260809-0010.md` |
| pending implementation attempt | consumed by this report; awaiting fresh independent verification |
| latest implementation report | this report |
| previous verification-chain head | `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000.md` |
| outcome pending | [`docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md`] |
| effect queue | `[]` |
| repair cards / invocation-interface cards | `[]` / `[]` |
| target subset | [`docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000.md#IV-01`, `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md#IV-01`, `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200.md#IV-01`, `docs/audits/operator-findings-20260808-2310-current-immutable-named-model-carry-forward.md#OP-01`, `docs/audits/operator-findings-20260808-2137-delivery-round-attempt-semantics.md#OP-02`] |

`O(n)=208`, `left(n)` is the exact five-ref target subset above, and `entered(n)=[]`: this
implementation emits no new finding. The entering subject is `canonical OP target-state omission`;
the guide costs no round and this implementation → fresh verify attempt costs 4/5.

## CLAUDE.md changes made

Reviewed `CLAUDE.md`; this is a narrow in-memory lifecycle repair rather than a new project-wide
convention, so no durable CLAUDE.md edit is warranted.

## Deviations from plan

None.

## Failed / skipped cards

None.

## Follow-up

Start a fresh independent session and print/open:

```text
Implementation report under test: docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000-impl-guide-20260809-0010-impl-report-20260809-0042.md
```

Then use the active interface-bound verification form:

```text
/impl-verify docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000-impl-guide-20260809-0010.md docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000-impl-guide-20260809-0010-impl-report-20260809-0042.md
```

## Handoff

- Source: `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000-impl-guide-20260809-0010.md`, `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000.md`
- Scope: `docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000-impl-guide-20260809-0010.md#IMPL-01`
- State: implemented
- Evidence: `ed8f140`; full Python and Node 22 gates listed above
- Next: `/impl-verify docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000-impl-guide-20260809-0010.md docs/impl-guides/operator-findings-20260808-2310-current-immutable-named-model-carry-forward-impl-guide-20260808-2310-verify-report-20260809-0000-impl-guide-20260809-0010-impl-report-20260809-0042.md`
