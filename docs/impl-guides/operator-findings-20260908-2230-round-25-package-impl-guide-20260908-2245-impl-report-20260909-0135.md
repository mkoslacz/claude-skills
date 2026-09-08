# Implementation Report — the `IMPL-11` and `IMPL-12` dirty repair

**Delivery round:** 26 of 50 (`D-12`)
**Source:** `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245-verify-report-20260909-0010.md`

## Summary
- **Source guide:** `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md`
- **Source report:** `docs/audits/operator-findings-20260908-2230-round-25-package.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** dirty exact repair of two cards
- **Verification feedback:** `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245-verify-report-20260909-0010.md`
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245-verify-report-20260909-0010.md`
- **Newest prior implementation evidence:** `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245-impl-report-20260908-2350.md`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-11`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-12`
- **Worker terminal receipts:** two captured Codex writers plus one integration capture; the wave gate refuses them for the ownership reason recorded below.
- **Ownership result:** clean for both writers — each changed only the two files its card's Scope names. The **integration** exceeded guide ownership, which is the refusal below and is the integrator's, not a writer's.
- **Installation:** `tracked 30; agent 30` — `./install.sh` exit 0
- **Result commit:** `802f536` — both writer commits cherry-picked, then the integration commit above them
- **Toolkit version:** 14.0.0
- **Runtime and workspace mode:** **Codex**, `--sandbox workspace-write`, one detached worktree per card, launched by `python3 tools/codex_wave.py --cards IMPL-11,IMPL-12`.
- **Reasoning tier applied:** both cards `high` → `gpt-5.6-sol` at `ultra`, resolved live from the Codex catalogue.
- **Agent bases:** both opened at the wave base `885012d`; no recovery was needed.
- **Routing receipt:** `codex-wave-v1` with its own `tier-resolution.json`, `calls.json` and `model-list.json`.
- **Cost vector:** two delegated Codex writers. Prompt/context bytes: **65,619 B** of worker briefs, passed by path. Token and wall-clock totals are `unavailable` from the wave record. Orchestrator-side: 1 launch, 0 re-runs, 0 handoffs, two whole-tree runs — the first red on three named tests, the second the verdict.
- **Wave gate exit status:** wave 1: blocked — `round_evidence.py collect` refuses the round with `round evidence blocked: writer 'orchestrator:integration-r26' changed outside guide ownership: ['tests/test_operator_intake_research_contract.py']`. Both writers stayed inside their scopes; the refusal is entirely about the integrator repair their correct work forced, and no card of the guide owns that module. Recorded as `F-122`. Both writer captures, the integration capture (base `6bf008f`) and both whole-tree logs are retained under the round's scratch directory.
- **Baseline tests:** `Ran 3424 tests in 262.4s across 57 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `1a177c6`
- **Final tests:** 3426 (+2 against the 3424 baseline), `Ran 3426 tests in 277.2s across 57 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `802f536`, exit 0
- **Branch coverage (changed files):** the five declared floors all exit 0 at the measurement commit
- **Mutation score (changed files):** `unavailable` — neither card declared a mutation probe
- **Managed-probe capacity evidence:** `unavailable`
- **Managed-probe owner closeout:** `unavailable`
- **Source-integrity evidence:** worktrees beyond the primary checkout **64** (`git worktree list | wc -l` minus one); `impl-save/*` tags **0** (`git tag -l 'impl-save/*' | wc -l`); `worktree-wf_*` branches **86** (`git branch --list 'worktree-wf_*' | wc -l`); uncommitted paths at the result commit **0** (`git status --porcelain | wc -l`).
- **Final post-join global audit:** eleven gates `exit0=11 exit1=0`
- **Total cards:** 2 | ✅ 2 | ❌ 0 | ⏸️ 0

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-11` | implemented | Codex, at the result commit `802f536`. `impl-guide/SKILL.md` Step 1 item 1 now resolves its destination as `{audit-directory}/operator-findings-YYYYMMDD-HHMM.md`, the same form item 2 already used, so the one save site the verification named no longer instructs the bare legacy root. The card's reading re-run by the orchestrator in the writer's worktree: ``{'artifact_roots_reference_exists': True, 'skills_resolving_through_it': 2}``. `tests.test_artifact_roots` passes at 3 tests. Automigration remains absent and the 28 unresolved skills remain out of this card's Scope; the writer says so rather than widening. |
| `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-12` | implemented | Codex, at the result commit `802f536`. Falsified by the orchestrator in the writer's worktree across all four directions the card distinguishes, on synthetic ledgers: a malformed newest row in a single table **refuses** (`read-progress: the last iteration-ledger row does not match its header`) — the edge case the verification found violated; a well-formed newest row in a single table returns; a well-formed newest row outside the first block returns, so the newest-row selection is kept; and a malformed newest row outside the first block also refuses. The stale read is closed in both layouts. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|----------------------------|----------------|
| 1 | IMPL-11 | `tests.test_artifact_roots` | Step 1 item 1 instructed the bare legacy root → it resolves through the declared root reference | the one save site the verification named now resolves |
| 2 | IMPL-12 | `tests.test_continuous_mode_contract` | selecting the newest row silently skipped a malformed one → a malformed newest row refuses again | all four synthetic directions behave |

## Probe results

Neither card declared a mutation probe and no Definition of Done names one, so none is owed.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Architectural changes

None. Both cards repair their own delivery inside their own scopes.

## Warnings

**The integration exceeded guide ownership and the wave gate refuses the round.** `IMPL-11`'s correct edit moved a literal that `tests/test_operator_intake_research_contract.py` pins to order the intake dispatch, and no card of the guide owns that module — so the repair had to be the integrator's, and `collect` refuses. Wave relation four with the pinning file outside the guide. Round 25 met the same class and was admitted only because its pinning module happened to be another card's file. Recorded as `F-122`; the repair itself is narrow — the ordering assertion now pins the resolved form, and the assertion forbidding the bare legacy literal before the intake clears is untouched.

**`impl-guide/SKILL.md` now leaves 284 B of headroom**, down from 290 B, against a target that cannot be raised. `F-121` stands and is round 27's.

## CLAUDE.md Changes Made

One, by hand and by measurement: `CLAUDE.md` said a guide execution wave is bounded by **four** wave relations where `impl-guide/SKILL.md` declares **five**, the fifth being *a card whose subject exists only after a sibling's removal*. That is the round-25 verification's `IV-02` and it is corrected to five.

## Deviations from plan

Both cards kept to their scopes. The only deviation is the integrator repair described under `## Warnings`, which the wave gate refuses and this report does not hide.

## Failed / skipped cards

None.

## Suggested Memory Updates

- A card's edit can move a literal pinned in a module no card owns; the repair is then the integrator's and the wave gate has no route for it. Check what pins a literal before planning the card that changes it.

## Follow-up

- `F-121`, `F-122`, the round-25 verification's `IV-01`..`IV-03`, `IMPL-9`'s replan and the 28 skills `IMPL-11` leaves out are round 27's.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md`
- Scope: `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-11`, `docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md#IMPL-12`
- State: `implemented`
- Evidence: result commit `802f536`; `Ran 3426 tests in 277.2s across 57 modules (0 failed)` exit 0; eleven gates `exit0=11 exit1=0`; the wave gate blocked for the ownership reason recorded above
- Next: `/impl-verify docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245.md docs/impl-guides/operator-findings-20260908-2230-round-25-package-impl-guide-20260908-2245-impl-report-20260909-0135.md`
