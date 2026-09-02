*plumbrule v12.0.1*

# Implementation Report — the chain-head checker stops reading lineage out of a filename

**Delivery round:** 1 of 5
**Source:** `docs/impl-guides/operator-findings-20260902-1733-chain-head-filename-proxy-impl-guide-20260902-1734.md`, `none`

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260902-1733-chain-head-filename-proxy-impl-guide-20260902-1734.md`
- **Source report:** `docs/audits/operator-findings-20260902-1733-chain-head-filename-proxy.md`
- **Goal doc:** none — this is a single-card unblocking guide with no Goal package; the parent cycle it unblocks carries its own
- **First guide:** none
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260902-1157.md`
- **Severity floor:** low
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260902-1733-chain-head-filename-proxy-impl-guide-20260902-1734.md#IMPL-1`
- **Worker terminal receipts:** none — executed inline by the orchestrator with no launched worker; recorded as the single-agent sequential shape.
- **Ownership result:** two paths changed, both intended: `tests/test_report_content_contract.py` (the card's sole declared file) and one new source report under `docs/audits/` recording a defect the change surfaced. `git status --porcelain` names exactly those two and nothing else.
- **Result commit:** `322d5cd878955db424851965e78cc06fe906e2f5`
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** Claude Code, orchestrator inline; **single-agent sequential**, no sub-agent launched.
- **Reasoning tier applied:** `IMPL-1` is `high`/`default`, executed by the orchestrating session at its resolved model `claude-opus-5` and session effort. No degradation, no mixed-bundle uplift.
- **Agent bases:** not applicable — no agent launched. The orchestrator worked at `322d5cd878955db424851965e78cc06fe906e2f5`, confirmed by `git rev-parse HEAD` and `git cat-file -e 322d5cd…^{commit}` (exit 0).
- **Routing receipt:** task class `implementation`, route `card tier high`, authority `advisory`, capability `general implementation`, tier/profile/rung `high`/`default`/`high`. Actual call: none — inline execution. Expected base and started HEAD both `322d5cd878955db424851965e78cc06fe906e2f5`. Workspace: primary checkout, exclusive. Execution owner `integrator:chain-head-filename-proxy-r1`; verdict owner is the independent verification that follows. Fallback: none. Escalation: none. Admission: `begin_implementation_attempt(guide, {IMPL-1})` returned ACCEPTED at `delivery_round 1/5`, printed before any edit.
- **Cost vector:** tokens — `unavailable`; no sub-agent was launched and this runtime does not separately report the orchestrating session's usage. Money — `unavailable`. Prompt/context bytes: `0 bytes` of launch payload, because no agent was launched and no context packet was created. Wall clock — the module suite ran three times at 137.2 s, 125.2 s and 156.6 s while the change was iterated, plus one whole-tree run at 309.1 s. Coordination — 0 launches, 0 handoffs, 0 retries, 1 wait.
- **Baseline tests:** 1,961 (`python3 tools/concurrent_test_run.py` → `Ran 1961 tests in 228.9s across 47 modules (2 failed)`), measured at `50c1b1b5e8c3b6750bb73129df1a7e967b086e11`; admitted because the command equals the whole-tree command and that commit is reachable from this round's HEAD.
- **Final tests:** 1,964 (`Ran 1964 tests in 309.1s across 47 modules (2 failed)`) (+3 new). The two failing modules are unchanged in identity and count: `tests.test_skill_behaviour` (10) and `tests.test_dependency_contract` (1).
- **Branch coverage (changed files):** N/A — the changed file is a test module, which the four recorded coverage floors do not scope.
- **Mutation score (changed files):** N/A as a tool score. The card's falsification is in `## Card walk`, and it is unusually direct: a deliberately weaker first implementation was measured against the corpus and rejected by a shipped floor before the correct one was written.
- **Managed-probe capacity evidence:** `not applicable` — no managed worktree was allocated this round.
- **Managed-probe owner closeout:** `not applicable`
- **Source-integrity evidence:** measured with commands after the change. Worktree count beyond the primary checkout: 5, from `git worktree list --porcelain | grep -c '^worktree '` reporting 6 and subtracting the primary — unchanged from the preceding rounds, so this round left none behind. `impl-save/*` tag count: 0, from `git tag -l 'impl-save/*' | wc -l`. `worktree-wf_*` branch count: 0, from `git branch --list 'worktree-wf_*' | wc -l`. Tracked-file residue: `git status --porcelain` names only this round's two intended paths. No local or shared Git configuration, ref, or administration state was modified.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --json` → `managed_path_count: 0`, `violations: []`.
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260902-1733-chain-head-filename-proxy-impl-guide-20260902-1734.md#IMPL-1` | implemented | `chain_head_violates` now resolves the head report's own `**Source:**` row and requires it to name the guide, falling back to the former prefix comparison only when that report cannot be read. The source's `Read how`, re-run unchanged, returns `{'stem_minted_head_refused': False, 'chained_head_accepted': True}` against `{'stem_minted_head_refused': True, 'chained_head_accepted': True}` at emission. All four refusal arms still hold, and the shipped pre-rule floor of 5 violators is intact. `python3 -m unittest tests.test_report_content_contract` → `Ran 195 tests … OK (skipped=1)`. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `edge 1 — a stem-minted head for its own guide is admitted` | `docs/impl-guides/operator-findings-20260902-1733-chain-head-filename-proxy-impl-guide-20260902-1734.md#IMPL-1` | `test_both_naming_rules_reach_the_same_guide_and_a_foreign_one_does_not` | the source's own reader was run before and after the change | `match` — `stem_minted_head_refused` moved `True` → `False`, which is the whole finding |
| `edge 2 — a chained head for its own guide is still admitted` | `docs/impl-guides/operator-findings-20260902-1733-chain-head-filename-proxy-impl-guide-20260902-1734.md#IMPL-1` | `test_both_naming_rules_reach_the_same_guide_and_a_foreign_one_does_not` | same reader, second half | `match` — `chained_head_accepted` stayed `True` across the change |
| `edge 3 — a head belonging to a different guide is still refused` | `docs/impl-guides/operator-findings-20260902-1733-chain-head-filename-proxy-impl-guide-20260902-1734.md#IMPL-1` | `test_both_naming_rules_reach_the_same_guide_and_a_foreign_one_does_not` | a first implementation compared **scope stems** instead of reading `Source:`; it was written, measured against the corpus, and rejected | `match` — the weaker form dropped the shipped pre-rule floor from 5 violators to 1, failing `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing` with "only 1 pre-rule report(s) would fail … below the 5 measured". Four same-lineage stale heads had been silently admitted. Replaced, floor back to 5 |
| `edge 4 — a head without the role marker is refused` | `docs/impl-guides/operator-findings-20260902-1733-chain-head-filename-proxy-impl-guide-20260902-1734.md#IMPL-1` | `test_the_chain_head_refusal_arms_still_bite` | `chain_head_violates(guide, "…-impl-report-20260902-1500.md")` — right stem, wrong role | `match` — returns `True`; the marker half of the check is independent of the lineage half |
| `edge 5 — none is never a violation` | `docs/impl-guides/operator-findings-20260902-1733-chain-head-filename-proxy-impl-guide-20260902-1734.md#IMPL-1` | `test_the_chain_head_refusal_arms_still_bite` | both `none` and `none — initial/full attempt` | `match` — both return `False`, so a first-attempt report is unaffected |
| `edge 6 — an empty or non-.md guide still refuses a path-naming head` | `docs/impl-guides/operator-findings-20260902-1733-chain-head-filename-proxy-impl-guide-20260902-1734.md#IMPL-1` | `test_the_chain_head_refusal_arms_still_bite` | `chain_head_violates("", head)` and `chain_head_violates("notmarkdown", head)` | `match` — both return `True` rather than passing silently |
| `edge 7 — no census of other filename-derived lineage sites is claimed` | `docs/impl-guides/operator-findings-20260902-1733-chain-head-filename-proxy-impl-guide-20260902-1734.md#IMPL-1` | none — the card declares it not testable | `unnameable` | `unnameable` — the card states this explicitly, and the reason is measured: `IMPL-7`'s own reader reported `0` such sites while being blind to this one. Repeated in `## Deviations from plan`, item 3 |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

Zero rows: no managed mutation worktree was allocated this round, so this report claims no such
evidence. The falsification for this card is the `## Card walk` above, whose `edge 3` row is a real
rejected implementation rather than a described one.

## Architectural changes

`chain_head_violates` stops deriving a lineage relation from a filename and reads the head report's
own `**Source:**` instead, which is where `references/review-lifecycle.md` → `## Artifact names` says
lineage lives. The former prefix comparison survives as the fallback for a head naming no readable
tracked file, so a historical or prospective path is still checked rather than passing silently.

## Warnings

`references/review-lifecycle.md`'s `## Artifact names` says "Nothing reads ancestry out of a name".
That is now true of this predicate and was not true of it before, but no census backs the sentence
across the repository — `IMPL-7`'s reader matched only `split(`/`rsplit(` forms and missed this
`startswith` site entirely. Treat the sentence as an intent, not a measured invariant, until
something enumerates the class.

## CLAUDE.md Changes Made

None. The rule this card repairs is already stated in `references/review-lifecycle.md`; nothing here
adds a convention.

## Deviations from plan

1. **The card's step-1 approach was implemented, measured, and rejected before the delivered one.**
   Step 1 prescribed a scope-stem comparison. Written and run against the corpus it dropped the
   shipped pre-rule floor from 5 violators to 1, because a stem comparison cannot distinguish a
   verification of *this* guide from a verification of an **earlier guide in the same lineage** —
   four such stale heads were silently admitted. That is exactly the tautology the card's own edge
   case 3 warned against. The delivered implementation reads the head report's `**Source:**` row,
   which is what the source finding's Outcome actually specified and what
   `references/review-lifecycle.md` names as the carrier of lineage. Recorded rather than quietly
   replaced, because the rejected form passed every assertion the card itself listed.
2. **The card's scope said "Change no other predicate, no fixture"; this round added a discharge
   constant and its bijection test to the same file, and a second source report.** Editing the rule
   module sets `rule_module_boundary()` to `None` by design — "the gate re-reads the whole corpus in
   the round that changes it" — and that sweep surfaced a latent defect in a committed, immutable
   report: it claims probe evidence in prose over an empty `## Probe results` section. It is
   unrelated to this card, unfixable in place, and blocks every future change to the rule module, not
   only this one. The operator was asked and chose to record it and add a narrow discharge over
   leaving the cycle blocked or carrying a third permanently-red module. The defect is filed as
   `docs/audits/operator-findings-20260902-1740-empty-probe-table-prose-claim.md#OP-01` and the
   discharge is byte-bound to that report's current claim with a two-direction bijection test that
   refuses both a stale entry and an undischarged claimant. Its reader moves `undischarged` `1` → `0`
   with `stale_discharges` `0`.
3. **No claim is made that this was the only filename-derived lineage site.** The card declares that
   untestable and this report does not widen it. `IMPL-7`'s DoD reading returned `0` such sites while
   this one existed, so the class is known to be hard to enumerate; a census is separate work.

## Failed / skipped cards

None. The single attempted card was implemented.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/operator-findings-20260902-1733-chain-head-filename-proxy-impl-guide-20260902-1734.md docs/impl-guides/operator-findings-20260902-1733-chain-head-filename-proxy-impl-report-20260902-1814.md`
  using this exact implementation-report path; never discover or substitute it.
- The verifier should judge `## Deviations from plan` item 2 hardest: a discharge that admits a known
  defect is the shape most likely to be too wide, and the bijection test is what is supposed to bound
  it.
- With this landed, `docs/impl-guides/stranded-work-recovery-impl-report-20260902-1714.md` becomes
  writable and the stranded-work-recovery repair round can resume.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260902-1733-chain-head-filename-proxy-impl-guide-20260902-1734.md`
- Scope: `docs/impl-guides/operator-findings-20260902-1733-chain-head-filename-proxy-impl-guide-20260902-1734.md#IMPL-1`
- State: `implemented`
- Evidence: `322d5cd878955db424851965e78cc06fe906e2f5`; the source's `Read how` returning `{'stem_minted_head_refused': False, 'chained_head_accepted': True}`; `python3 -m unittest tests.test_report_content_contract` → `Ran 195 tests … OK (skipped=1)` with the pre-rule floor of 5 intact; `python3 tools/concurrent_test_run.py` → `Ran 1964 tests in 309.1s across 47 modules (2 failed)`, the same two pre-existing modules; `ruff format --check`, `ruff check` and `mypy` each rc 0
- Next: `/impl-verify docs/impl-guides/operator-findings-20260902-1733-chain-head-filename-proxy-impl-guide-20260902-1734.md docs/impl-guides/operator-findings-20260902-1733-chain-head-filename-proxy-impl-report-20260902-1814.md`
