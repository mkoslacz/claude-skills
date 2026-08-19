# Implementation Report — repair round: IMPL-19's fourth DoD point

## Summary
- **Source guide:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md`
- **Source report:** `docs/audits/operator-findings-20260819-1515-operator-experience.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md`
- **Parent cycle:** none — standalone goal
- **Severity floor:** low
- **Start profile:** default
- **Invocation mode:** repair
- **Verification feedback:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260819-2341.md`
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260819-2341.md`
- **Newest prior implementation evidence:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-impl-report-20260819-2213.md`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-19`
- **Result commit:** `uncommitted at the time this report was written; committed with it by explicit path`
- **Base:** `e21899f`
- **Toolkit version:** 9.0.0
- **Runtime and workspace mode:** Claude Code; **single-agent sequential**, no sub-agent launched. One card, one file, one sentence: the guide's own fallback applies, and it is recorded here as the skill requires rather than left to be inferred from the absence of agent rows.
- **Reasoning tier applied:** `standard` → Opus 5 at the orchestrating session's effort, applied by the orchestrator itself rather than a launched agent, so the effort is the session's and is named as such rather than as "inherited".
- **Agent bases:** none launched. The orchestrator worked in the primary checkout at `e21899f`, read with `git rev-parse HEAD` in the same turn.
- **Baseline tests:** Python 1203, Node 357 (353 pass / 0 fail / 4 skipped).
- **Final tests:** Python **1203** (+0 — the repair is one prose sentence in a file no test counts), Node **357** (+0).
- **Branch coverage (changed files):** N/A — no source module changed.
- **Mutation score (changed files):** N/A — see `## Card walk`, which is this round's equivalent evidence and is the first one written under the contract that mandates it.
- **Managed-probe capacity evidence:** `not applicable` — this card specifies no revert probe, and the card walk below was measured by hand with an explicit restore rather than through the managed route.
- **Managed-probe owner closeout:** `not applicable`.
- **Source-integrity evidence:** measured at report time, each count beside its command — `git worktree list | wc -l` minus the primary checkout → **27** worktrees; `git tag -l 'impl-save/*' | wc -l` → **27** tags; `git branch --list 'worktree-wf_*' | wc -l` → **27** branches. `git status --porcelain` carried only this repair's own staged file. Unchanged by this round, and still the subject of `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109-verify-report-20260819-1707.md#IV-02`.
- **Final post-join global audit:** `not applicable` — no managed workspace was allocated.
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-19` | implemented | `CLAUDE.md`'s "Skills normally hand off rather than invoke one another" bullet now names the second case: `session-wrap-up`'s Phase 3d calls `session-learnings` once, **terminally and unlooped**, when installed, and skips silently when not — stating why it needs no bound, since a skill that can invoke a second time is an orchestrator and owes one. `grep -n 'sole bounded orchestrator' CLAUDE.md` resolves, and the bullet's own text now reads "exactly two exceptions exist". `CLAUDE.md` 46,496 → 46,918 B (+422). The verification measured this bullet byte-identical at `9a7cef1`, at the card's own commit `8ea24e7` and at HEAD; it is no longer. |

## Card walk

Three points, walked by hand: mutate, run the module the point names, record what the runner said, restore, `cmp`. **Two of the three cannot produce a red test at all**, and that is the finding rather than a formality — this card was written before `IMPL-01` closed the set of legal point shapes, so its points state circumstances a test was never able to contradict.

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `edge 1` — skip silently when no destination is configured | `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-19` | `tests.test_lightweight_contract` | the `**Detection — skip this phase silently when it does not apply.**` line in Phase 3d → deleted | **no falsifying change nameable** — `exit=0`, nothing reddened; no guard reads this behaviour. Restore `cmp`-identical. Reported in `## Deviations from plan`, not counted as covered |
| `edge 2` — the learnings skill lands later, with no edit here | `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-19` | none nameable | not attempted: the point asserts a property of a **future** edit that has not happened, so no present mutation can contradict it | **no falsifying change nameable** — recorded rather than dressed as covered |
| `integration 1` — the literal-reference existence check must not fail on an absent skill | `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-19` | `tests.test_lightweight_contract.test_all_literal_markdown_references_exist` | Phase 3d gains ``Read `session-learnings/SKILL.md` before starting.`` — a literal path to a skill that does not exist | **no falsifying change nameable** — `exit=0`, nothing reddened. The check never looked: it does not sweep `*/SKILL.md` paths, so the point is trivially true of a guard that has no opinion about it. Restore `cmp`-identical |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

**Zero rows, present rather than omitted so the zero is readable.** `IMPL-19` specifies no revert
probe, so none ran. The equivalent evidence for this round is `## Card walk` above, which was
measured by hand with byte-identical restores; the walk is what a card with no probe spec owes under
the contract that landed hours ago.

Recorded because it has now happened three times in one session: the claim detector matches the
phrase wherever it appears, including a sentence measuring that none were specified and a quoted
`grep` for the heading. An empty table is the honest answer in every one of those cases, and it is
also the better one — an omitted section and a section nobody wrote read identically.

## Deviations from plan

1. **All three of this card's points went to deviations rather than into the walk as satisfied**, which is the disposal `IMPL-02` of the falsifiable card contract defines for a bullet whose falsifying change cannot be named. None is an implementation failure: the card's substance landed in round 1 and is `verified` for every other DoD point. They are defects of the **plan**, in the exact sense `IMPL-01` now names — the card was written before that rule existed, so its points describe circumstances rather than claims.
2. **`integration 1` is worse than unfalsifiable; it is a claim about a guard that does not apply.** The card asserts that the literal-reference existence check "must not fail on a skill that does not exist yet", and the measurement shows the check does not sweep `*/SKILL.md` paths at all. The graceful form the card prefers is still right for other reasons, but this scenario never tested it. Worth a finding; not repaired here, because this repair's admitted selection is one card and widening it is exactly what the scope rule forbids.
3. **This is the first implementation report carrying a `## Card walk` table.** `IV-02` of `…-verify-report-20260819-2230.md` measured `grep -l '^## Card walk' docs/impl-guides/*-impl-report-*.md` → `0` and named the report-content sweep it makes possible as owed. This report is that sweep's first subject.
4. **Single-agent sequential, no sub-agent.** One card, one file, one sentence; launching an isolated worktree would have cost more than the change.

## Failed / skipped cards

None. The one admitted card is implemented.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md`
- Scope: `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md#IMPL-19`
- State: `implemented`
- Evidence: base `e21899f`; `python3 references/finding_guard.py check --root . --base HEAD` → exit `0`; `python3 -m unittest tests.test_version_consistency tests.test_skill_behaviour tests.test_lightweight_contract tests.test_runtime_execution_contract tests.test_report_content_contract tests.test_falsifiable_card_contract` → `Ran 393 tests`, `OK`, with the repair staged, on Node 22 first on `PATH`; three card-walk points measured by hand with byte-identical restores, all three recording that no falsifying change could be named
- Next: `/impl-verify docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-impl-report-20260820-0005.md`

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-impl-report-20260820-0005.md`
  using this exact implementation-report path; never discover or substitute it.
- The measurement in deviation 2 — a card scenario asserting a property of a guard that never sweeps the path class in question — is owed a finding rather than a silent carry-forward.
