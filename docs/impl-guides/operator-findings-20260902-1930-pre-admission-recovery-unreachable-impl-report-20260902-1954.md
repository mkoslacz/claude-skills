*plumbrule v12.0.1*

# Implementation Report — the pre-admission recovery route reaches a repair round

**Delivery round:** 1 of 5
**Source:** `docs/impl-guides/operator-findings-20260902-1930-pre-admission-recovery-unreachable-impl-guide-20260902-1932.md`, `none`

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260902-1930-pre-admission-recovery-unreachable-impl-guide-20260902-1932.md`
- **Source report:** `docs/audits/operator-findings-20260902-1930-pre-admission-recovery-unreachable.md`
- **Goal doc:** none — a single-card unblocking guide with no Goal package; the cycle it unblocks carries its own
- **First guide:** none
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260902-1157.md`
- **Severity floor:** low
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260902-1930-pre-admission-recovery-unreachable-impl-guide-20260902-1932.md#IMPL-1`
- **Worker terminal receipts:** one launched writer, `wf_580f7ad7-052`, terminal before this report was authored. This round was deliberately executed by a launched agent rather than inline: an orchestrator that is still running can never be a terminal writer, which is the exact defect that produced the blocked verification this card unblocks.
- **Ownership result:** the worker declared and changed exactly its three owned paths — `references/review-cycle-phase-contract.py`, `references/prototype-delivery-phase-machine.md`, `tests/test_review_cycle_phase_contract.py`. `git status --porcelain` after it returned equalled that union exactly, with zero untracked paths.
- **Result commit:** `52124bc7979c211082fe07aec20ded7dbfca9c1e`
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** Claude Code with the Workflow tool as the sub-agent launch call, chosen because it is the only call in this session that records a per-agent `effort` coordinate and mints a writer row. Workspace mode: **shared working directory** — one agent, no isolation claimed, orchestrator made the commit.
- **Reasoning tier applied:** Workstream A, card tier `high`, start profile `default`. Resolved model `claude-opus-5`; resolved effort `high`, set per-agent on the launch call rather than inherited from the orchestrating session.
- **Agent bases:** the single agent reported `52124bc7979c211082fe07aec20ded7dbfca9c1e`, equal to the expected base; no mismatch and no recovery.
- **Routing receipt:** task class `implementation`, route `card tier high`, authority `advisory`, capability `general implementation`, tier/profile/rung `high`/`default`/`high`. Actual call: Workflow `agent()`, model `claude-opus-5`, effort `high`. Expected base `52124bc7979c211082fe07aec20ded7dbfca9c1e`; started HEAD identical. Workspace: shared working directory. Execution owner `worker:pre-admission-recovery-reachability`; verdict owner the independent `/impl-verify` that follows. Fallback: none. Escalation: none. Admission: `begin_implementation_attempt(guide, {IMPL-1})` returned ACCEPTED at `delivery_round 1/5`, printed before the agent launched.
- **Cost vector:** tokens — 167,618 subagent tokens (runtime-reported); money — `unavailable` from this runtime; prompt/context bytes: `8369 bytes`, the rendered launch prompt measured from the agent's own transcript; no sub-agent context packet was created. Wall clock — worker 858,836 ms; orchestrator gate block afterwards 162.9 s whole-tree plus the floors and linters. Coordination — 1 launch, 0 retries, 0 handoffs, 1 wait; 74 worker tool uses.
- **Baseline tests:** 1,964 (`python3 tools/concurrent_test_run.py` → `Ran 1964 tests in 309.1s across 47 modules (2 failed)`), measured at `3de7beae8725be39fabb84df37678e3e29b8ac20`; admitted because the command equals the whole-tree command and that commit is reachable from this round's HEAD.
- **Final tests:** 1,971 (`Ran 1971 tests in 162.9s across 47 modules (2 failed)`) (+7 new). The two failing modules are unchanged in identity and count: `tests.test_skill_behaviour` (10) and `tests.test_dependency_contract` (1).
- **Branch coverage (changed files):** `references/review-cycle-phase-contract.py` 86% against its 85% floor, `python3 -m coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85` rc 0.
- **Mutation score (changed files):** N/A as a tool score. Falsifiability is carried by the `## Card walk` below, including a mutant-oracle test that replaces the repaired guard with `if False:` in an exec'd copy of the module and asserts the surviving refusal is a different one.
- **Managed-probe capacity evidence:** `not applicable` — no managed probe worktree was allocated this round.
- **Managed-probe owner closeout:** `not applicable`
- **Source-integrity evidence:** measured with commands after the worker returned. Worktree count beyond the primary checkout: 5, from `git worktree list --porcelain | grep -c '^worktree '` reporting 6 and subtracting the primary — unchanged from every preceding round, so this round left none behind. `impl-save/*` tag count: 0, from `git tag -l 'impl-save/*' | wc -l`. `worktree-wf_*` branch count: 0, from `git branch --list 'worktree-wf_*' | wc -l`. Tracked-file residue: `git status --porcelain` named exactly the three owned files. No local or shared Git configuration, ref, or administration state was modified.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --json` → `managed_path_count: 0`, `violations: []`.
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260902-1930-pre-admission-recovery-unreachable-impl-guide-20260902-1932.md#IMPL-1` | implemented | The guard now tests the report being routed rather than the head it would land on: `if evidence.report == chain_head and not head_routed_by_this_recovery`. The source's `Read how`, re-run unchanged, returns `{'guard_requires_blocked_head_membership': False, 'sites_that_can_add_membership': 1, 'such_sites_outside_the_recovery_itself': 0}` against `True, 1, 0` at emission. `tests.test_review_cycle_phase_contract` 158 → 179 tests, all green. Verified against the real blocked cycle, not only a synthetic one: replaying `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md`'s committed chain now yields `phase after recovery: verify dirty`, `repair selection: ['IMPL-1', 'IMPL-3']`, `ROUND 3 ADMISSION: ACCEPTED | round 3 / 5`. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `edge 1 — a repair round's blocked verification routes` | `docs/impl-guides/operator-findings-20260902-1930-pre-admission-recovery-unreachable-impl-guide-20260902-1932.md#IMPL-1` | `test_pre_admission_block_of_a_repair_round_routes_behind_an_accepted_head` | the source's own reader run before and after; and the real cycle-2 chain replayed | `match` — `guard_requires_blocked_head_membership` moved `True` → `False`, and the real chain moved from `pre-admission recovery cannot replace an accepted verification head` to `verify dirty` with round 3 admitted |
| `edge 2 — an accepted verification can never be re-classified` | `docs/impl-guides/operator-findings-20260902-1930-pre-admission-recovery-unreachable-impl-guide-20260902-1932.md#IMPL-1` | `test_pre_admission_recovery_refuses_the_accepted_verification_head` | a report equal to the accepted head is passed to the recovery | `match` — raises with `cannot re-classify the accepted verification head`, and phase, head and delivery round are all unmoved |
| `edge 2b — that refusal comes from the guard, not a later check` | `docs/impl-guides/operator-findings-20260902-1930-pre-admission-recovery-unreachable-impl-guide-20260902-1932.md#IMPL-1` | `test_the_accepted_head_refusal_is_the_guard_and_not_a_later_check` | the repaired guard replaced by `if False:` in an exec'd copy of the module | `match` — the surviving refusal is neither a `TransitionViolation` nor carries the substring; it is the freshness refusal instead, so the assertion is anchored to the guard |
| `edge 3 — a first verification's block still routes` | `docs/impl-guides/operator-findings-20260902-1930-pre-admission-recovery-unreachable-impl-guide-20260902-1932.md#IMPL-1` | the module's pre-existing first-block routing coverage | re-run after the change | `match` — unchanged; the widening traded no reachable case for another |
| `edge 4 — outcomes outside the repair selection survive` | `docs/impl-guides/operator-findings-20260902-1930-pre-admission-recovery-unreachable-impl-guide-20260902-1932.md#IMPL-1` | `test_pre_admission_recovery_keeps_outcomes_outside_the_repair_selection` | entry fold pinned `{CARD_A: verified, CARD_B: partial}`, then recovery | `match` — `CARD_A` stays `verified`, `latest_measured_outcomes` is exactly `{CARD_B: blocked}`, and `CARD_A` is not dragged into the repair selection |
| `edge 5 — a repeat recovery is idempotent and spends no round` | `docs/impl-guides/operator-findings-20260902-1930-pre-admission-recovery-unreachable-impl-guide-20260902-1932.md#IMPL-1` | `test_repeating_one_pre_admission_recovery_spends_no_second_round` | the same blocked report routed twice | `match` — the second raises `EvidenceViolation` containing `must be fresh` and NOT the accepted-head substring; `delivery_round` stays 2 and the blocked-head set stays a singleton |
| `edge 6 — a foreign guide, stale implementation or rescoped selection is still refused` | `docs/impl-guides/operator-findings-20260902-1930-pre-admission-recovery-unreachable-impl-guide-20260902-1932.md#IMPL-1` | the function's pre-existing precondition ladder, floored by an AST test | untouched by this card | `cited, not covered` — these checks were already present and this card changed none of them; the AST floor asserts the ladder still raises a distinct violation class per failure |
| `edge 7 — no census of other self-satisfying guards is claimed` | `docs/impl-guides/operator-findings-20260902-1930-pre-admission-recovery-unreachable-impl-guide-20260902-1932.md#IMPL-1` | none — the card declares it not testable | `unnameable` | `unnameable` — the card states this explicitly. Repeated in `## Deviations from plan`, item 2 |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

Zero rows: no managed mutation worktree was allocated this round, so this report claims no such
evidence. The falsification for this card is the `## Card walk` above, whose `edge 2b` row is an
executed mutant oracle rather than a described one.

## Architectural changes

`recover_pre_admission_block`'s head guard now tests the report being routed instead of the head it
would land on. `_pre_admission_blocked_heads` survives unchanged in how it is written and is now read
positively — as an excuse rather than a requirement — so a repeat of a report this route already
carried is refused by the freshness check as stale, rather than mislabelled as an accepted-head
refusal. `references/prototype-delivery-phase-machine.md` states the repair-round service and carries
an explicit "What it still refuses" list.

## Warnings

A third gate is red and it is **not** this round's: `node quality/check-npm-audit.js` exits non-zero
with `UNAPPROVED_ADVISORY: advisory 1158506 in package qs (severity: moderate)`. Measured:
`design-prototype/tools/package-lock.json` is unmodified and last committed at `1736ec0` on
2026-08-07, so the advisory database moved under a frozen lockfile. The rest of the Node block is
green. The handover convention that "anything red beyond those two modules is yours" now has a third
member that no future session will have caused either; `CLAUDE.md` records that audit-policy
exceptions stay reviewed and empty by default, so admitting it is an operator act and no card here
takes it.

## CLAUDE.md Changes Made

None. The rule this card repairs is stated in `references/prototype-delivery-phase-machine.md`, which
the card updated; nothing here adds a project-wide convention.

## Deviations from plan

1. **The membership set is consulted positively rather than dropped.** The card's step 1 says to
   replace the head-membership guard; a literal reading might have removed the set from the
   expression entirely. The worker kept it as a positive exemption, and its reason is measured rather
   than stylistic: the source's own `Read how` matches the regex `not in
   self\._pre_admission_blocked_heads` against **any** left operand, so a `head not in …` spelling
   would have left the observable's first cell `True` while changing the behaviour. Keeping the set
   read positively satisfies both the behaviour and the observable without tuning either to the
   other.
2. **No claim is made that this was the only self-satisfying guard in the module.** The card declares
   that untestable and this report does not widen it. The class is known to be hard to enumerate —
   an earlier card in this session reported zero filename-derived lineage sites while one existed —
   so a census is separate work.
3. **This round was executed by a launched agent on purpose, and the guide says so.** The card's
   execution plan carries the requirement and the measured reason. It is recorded here as a
   deviation from this session's earlier practice rather than from the plan, because the immediately
   preceding round in the other cycle was executed inline and that is precisely what produced the
   blocked verification this card unblocks.

## Failed / skipped cards

None. The single attempted card was implemented.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/operator-findings-20260902-1930-pre-admission-recovery-unreachable-impl-guide-20260902-1932.md docs/impl-guides/operator-findings-20260902-1930-pre-admission-recovery-unreachable-impl-report-20260902-1954.md`
  using this exact implementation-report path; never discover or substitute it.
- The verifier should judge the widening hardest: a guard that admits too much passes the routing
  half of every test and fails nothing. `edge 2b`'s mutant oracle is the intended anchor.
- With this landed, `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md`'s blocked
  repair verification is routable and that cycle can reach round 3.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260902-1930-pre-admission-recovery-unreachable-impl-guide-20260902-1932.md`
- Scope: `docs/impl-guides/operator-findings-20260902-1930-pre-admission-recovery-unreachable-impl-guide-20260902-1932.md#IMPL-1`
- State: `implemented`
- Evidence: `52124bc7979c211082fe07aec20ded7dbfca9c1e`; the source's `Read how` returning `{'guard_requires_blocked_head_membership': False, 'sites_that_can_add_membership': 1, 'such_sites_outside_the_recovery_itself': 0}`; `python3 -m unittest tests.test_review_cycle_phase_contract` → `Ran 179 tests … OK`; `python3 tools/concurrent_test_run.py` → `Ran 1971 tests in 162.9s across 47 modules (2 failed)`, the same two pre-existing modules; the phase-contract coverage floor at 86% against 85%, and `ruff format --check`, `ruff check`, `mypy` and `finding_guard check` each rc 0
- Next: `/impl-verify docs/impl-guides/operator-findings-20260902-1930-pre-admission-recovery-unreachable-impl-guide-20260902-1932.md docs/impl-guides/operator-findings-20260902-1930-pre-admission-recovery-unreachable-impl-report-20260902-1954.md`
