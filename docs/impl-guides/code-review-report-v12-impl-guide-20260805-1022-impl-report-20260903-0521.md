*plumbrule v12.0.1*

# Implementation Report — the three structural fixes, biased to fail loud

**Delivery round:** `none` outside a Review Cycle
**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md`, `none`

> **This report was written after the fact, on 2026-09-03, from the delivery commit and the
> guide — not from the round's own session.** The 2026-08-05 round shipped its code as a single
> commit and was judged directly by its verification report with no Step-3 artifact between them.
> Every figure below is either re-derived at the current tree and labelled as such, quoted from an
> artifact that already exists (the delivery commit's own message, or the committed verification),
> or named `unrecoverable`. Nothing here is reconstructed from plausibility. This report records
> results; it passes no verdict on itself and changes no card outcome the committed verification
> assigned.

## Summary
- **Source guide:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md`
- **Source report:** `docs/audits/code-review-report-v12.md`
- **Goal doc:** none — the round predates the Goal package contract
- **First guide:** none
- **Parent cycle:** none
- **Severity floor:** none as a floor — the guide's own header records `operator-selected — 4 refs of 41, chosen for failure mode rather than severity`
- **Start profile:** none — the round predates the start-profile contract
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md#IMPL-1`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md#IMPL-2`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md#IMPL-3`
- **Worker terminal receipts:** unrecoverable — the canonical `worker-terminal-receipt-v1` contract postdates this round, and no receipt was written at the time. What survives instead is the delivery commit itself, whose message names two per-workstream bodies of work plus an integrator body, matching the guide's two-agent execution plan.
- **Ownership result:** unrecoverable per worker. The global changed-path set is recoverable and exact: `git show --stat f7fb3621857b19c62109a48e24f4c62ee3f37546` names 16 files, `1037` insertions and `74` deletions — `CLAUDE.md`, six emitting skills' `SKILL.md` (`conversion-review`, `extended-code-review`, `latest-changes-review`, `legal-review`, `product-review`, `redo-code-review`), `ux-review/SKILL.md`, `vault-review/SKILL.md`, `references/finding_guard.py`, `tools/skill_payload_budget.py`, `tests/test_finding_guard.py`, `tests/test_lightweight_contract.py`, `tests/test_skill_behaviour.py`, `tests/test_skill_payload_budget.py`, and `tests/fixtures/skill-behaviour/context-budget.json`. Which agent touched which path is not derivable from a single commit.
- **Result commit:** `f7fb3621857b19c62109a48e24f4c62ee3f37546` — resolved from Git at authoring time, not typed: `git rev-parse f7fb362^{commit}` returned that value and `git cat-file -e f7fb362^{commit}` exited 0.
- **Toolkit version:** 5.10.1 at the round, as the guide's own header records; this report is authored under 12.0.1.
- **Runtime and workspace mode:** unrecoverable. No runtime record, launch record or workspace declaration exists for the 2026-08-05 session, and this report does not guess one.
- **Reasoning tier applied:** this after-the-fact report was authored by **claude-opus-5** at effort **`medium`**, set per-agent on the launch call rather than inherited from the orchestrating session, for a card the current guide declares `standard`. What the original round ran on is not recorded anywhere and is therefore stated as unrecoverable in prose rather than resolved to a coordinate here.
- **Agent bases:** unrecoverable — no per-agent base was recorded in 2026-08-05.
- **Routing receipt:** unrecoverable — the routing-receipt contract postdates this round.
- **Cost vector:** the 2026-08-05 round's own figures are unrecoverable — tokens, money, wall clock and coordination counts were never recorded and no runtime transcript for that session survives in this repository. The only cost this artifact can measure is its own authoring, and one dimension of it is stated rather than described: prompt/context bytes `0 B`, because this after-the-fact authoring built no sub-agent context packet at all. Tokens and money are `unavailable` from this runtime; coordination for the authoring is 1 launch, 0 retries, 0 handoffs.
- **Baseline tests:** not recorded. The guide carries no whole-tree baseline row; that requirement postdates it.
- **Final tests:** 442 Python tests, as both the delivery commit's own message (`442 tests.`) and the committed verification's dashboard (`Tests passing | 442 / 442 Python`) state. The delta against a baseline is not derivable, because no baseline was recorded.
- **Branch coverage (changed files):** unrecoverable — not recorded for that round.
- **Mutation score (changed files):** N/A as a tool score, and the round's own falsification evidence is unrecoverable in detail; see `## Card walk` and `## Probe results` below, both of which are empty on purpose.
- **Managed-probe capacity evidence:** `not applicable` — the managed mutation-worktree route postdates this round entirely.
- **Managed-probe owner closeout:** `not applicable`
- **Final post-join global audit:** `not applicable` — the audit command did not exist at the round.
- **Total cards:** 3 | ✅ 3 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md#IMPL-1` | implemented | Delivered at `f7fb3621857b19c62109a48e24f4c62ee3f37546` in `references/finding_guard.py` with its tests in `tests/test_finding_guard.py`. The fence opener's token count was replaced by two discriminators prose violates: a backtick inside a backtick fence's info string, and delimitation — a multi-token candidate opens only when a matching closer exists later in the file. The corpus sweep the card's DoD required is recorded in the commit message: over 442 tracked `.md`, widening every one-token opener to two moved 1,742 lines from quoted to live across 73 files, while the delivered rule moves none. The committed verification later judged this card `partial` for the undelivered case an **unclosed** multi-token fence still parses as live; that outcome stands and this report does not touch it. |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md#IMPL-2` | implemented | Delivered in the same commit and the same two files. Both halves the card asked for are present: the namespace normalisation (Git emits repository-root-relative paths while discovery emits `--root`-relative ones), and the class fix that was the card's point — `check` derives how many discovered artifacts the base comparison could reach and refuses when that number is zero while artifacts exist. `ok` is no longer bare; the commit records it naming `compared 356 of 356 artifacts against the base`. Normalising was chosen over refusing a non-root `--root`, with the reason recorded: refusing would retire a shipped flow. The committed verification later judged this card `partial` because a clean, fully-committed subdirectory root then exited 1 on valid input; that outcome stands and this report does not touch it. |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md#IMPL-3` | implemented | Delivered in the same commit across eight skills' `SKILL.md`, `tests/test_lightweight_contract.py` and `tests/test_skill_behaviour.py`, with `tools/skill_payload_budget.py`, `tests/test_skill_payload_budget.py` and `tests/fixtures/skill-behaviour/context-budget.json` carrying the integrator's byte re-measurement. Eight documented report templates gained the five-field `## Handoff`; `SYNTHESIZED_HANDOFF` was dropped so the templates are measured as written; and the guard that could not fail was fixed — its assertion had matched `references/review-lifecycle.md`'s quoted example, so 8 of 11 evidence skills passed on a shared reference rather than their own template. The integrator recorded `vault-review` reaching 30,166 B against the 30,000 B target and a second `TARGET_EXEMPTIONS` entry with its reason. The committed verification judged this card `verified`. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|

Empty on purpose, and this is a statement about the artifact rather than about the round. A card
walk records what each falsifying change **did when it ran**, one row per edge-case bullet. Those
runs happened in the 2026-08-05 session and their per-bullet results were never written down; the
delivery commit summarises them in one line and names no bullet, no assertion and no test. Writing
rows here would mean inventing the per-bullet results, which the card that commissioned this report
forbids and which would be worse than the missing report it repairs. The three cards' edge-case
bullets are therefore recorded as unmeasured in this artifact, and `## Deviations from plan` repeats
why.

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

Zero rows, and this report makes no claim over them. The round's falsification evidence exists only
as a one-line summary in the delivery commit's message, which carries no target, no byte-exact
payload, no command and no test-set difference — none of the five things a row has to supply for a
third party to replay it. An after-the-fact row reconstructed from that line would be unreplayable
by construction, so none is written.

## Architectural changes

Two shared mechanisms moved in `references/finding_guard.py`, both recorded here from the delivery
commit and the guide rather than re-derived. The fence reader stopped discriminating on token count
and started discriminating on two properties prose actually violates, which is what let the
one-token rule be retired instead of widened for a fourth cycle. And `check` gained a coverage
count it derives rather than assumes, so a comparison that reaches zero artifacts while artifacts
exist is refused instead of reported as success — the class fix behind a specific namespace bug.
On the skills side, the five-field `## Handoff` became a property of the documented templates
themselves rather than of a test fallback that repaired them before measuring.

## Warnings

None recorded for the round, and none is invented here. The two-occurrence patterns a Step-3 report
would normally carry were not written down in 2026-08-05 and cannot be recovered from a commit.

## CLAUDE.md Changes Made

The delivery commit rewrote `CLAUDE.md`'s fence gotcha, which still stated the rule the round
retired. That edit is visible in `git show f7fb3621857b19c62109a48e24f4c62ee3f37546 -- CLAUDE.md`.
This report itself changes no `CLAUDE.md` section.

## Deviations from plan

1. **The whole report is out of sequence.** Step 3 of `references/review-lifecycle.md` places an
   implementation report between the guide and its verification. This one is written four weeks
   after the verification that already judged the guide's three cards. It is written anyway because
   the alternative — leaving the round's only Step-3 evidence inside a commit message no lifecycle
   reader opens — is what the finding behind it named.
2. **`## Card walk` and `## Probe results` are both empty, and neither emptiness is a claim about
   the round's rigour.** The round did run falsifying changes; the delivery commit says so in one
   summary line. What is missing is the per-bullet and per-row detail those two sections exist to
   carry, and inventing it would defeat the purpose of writing the report at all.
3. **Card outcomes here are implementation results, not verdicts.** All three cards are recorded
   `implemented` because all three shipped in `f7fb3621857b19c62109a48e24f4c62ee3f37546`. The
   committed verification's `partial` for `IMPL-1` and `IMPL-2`, and `verified` for `IMPL-3`, are
   unchanged and remain the only closure authority for this round.
4. **Several mandated Summary cells resolve to `unrecoverable` rather than to a value.** Runtime and
   workspace mode, the routing receipt, per-agent bases, the cost vector, branch coverage, the
   baseline count and the worker receipts all belong to contracts that postdate 2026-08-05 or to a
   session record that does not exist. Each is named rather than filled.

## Failed / skipped cards

None. All three cards of the guide were implemented and shipped in the one delivery commit.

## Follow-up

- **No new verification is invited by this report.** The round's verification already exists at
  `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md`
  and it judged all three cards. Re-running verification against this artifact would re-open a
  settled round rather than close anything.
- The two `partial` outcomes were already carried forward as findings by that verification and by
  the guides built on it; that chain, not this report, is where they are tracked.

## Handoff
- Source: `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md`
- Scope: `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md#IMPL-1`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md#IMPL-2`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md#IMPL-3`
- State: `implemented`
- Evidence: `f7fb3621857b19c62109a48e24f4c62ee3f37546`, resolved with `git cat-file -e f7fb362^{commit}` (exit 0); `442 tests` recorded by that commit's own message and by the round's committed verification dashboard
- Next: the round's verification already exists at `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md`; this report opens no new delivery step
