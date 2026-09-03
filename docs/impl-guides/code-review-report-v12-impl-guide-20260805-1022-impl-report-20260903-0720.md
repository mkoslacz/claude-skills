*plumbrule v12.0.1*

# Implementation Report — the three structural fixes, biased to fail loud

**Delivery round:** `none` outside a Review Cycle
**Source:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md`, `none`

## What this report is, and what it is not

**Written after the fact.** The 2026-08-05 round shipped its code as a single commit and wrote no
implementation report. This artifact was authored on 2026-09-03 from two sources a third party can
re-open — `git show f7fb3621857b19c62109a48e24f4c62ee3f37546` and the committed guide — plus the
committed verification report `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md`.
It is **not** a record of that round's own session, which no longer exists.

Every figure below carries one of three labels, and nothing carries none:

- **quoted** — taken verbatim from the commit message, the guide, or the committed verification
  report, with the source named in the same cell or sentence.
- **re-derived** — measured by this author against the current tree or against the commit object,
  with the exact command shown.
- **unrecoverable** — the round produced it, no artifact retained it, and it is named rather than
  reconstructed. A plausible number is worse here than a missing one.

**This report records results. It passes no verdict on itself and changes no card outcome.** The
committed verification of 2026-08-05 11:47 judged `IMPL-1` partial, `IMPL-2` partial and `IMPL-3`
verified, and those outcomes stand exactly as they are; closure belongs to the verification chain,
never to this artifact. Nothing here reopens, closes, or re-grades any finding.

## Summary
- **Source guide:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md`
- **Source report:** `docs/audits/code-review-report-v12.md`
- **Goal doc:** none — the round predates the Goal package contract
- **First guide:** none
- **Parent cycle:** none
- **Severity floor:** operator-selected — quoted from the guide header: "4 refs of 41, chosen for
  failure mode rather than severity"
- **Start profile:** unrecoverable — the round recorded no profile and none can be inferred
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md#IMPL-1`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md#IMPL-2`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md#IMPL-3`
- **Worker terminal receipts:** unrecoverable. The round predates
  `tools/worker_terminal_record.py` and the canonical `worker-terminal-receipt-v1` shape; no record
  of its two agents' terminal states exists. The guide planned two parallel agents (Workstream A —
  `IMPL-1`, `IMPL-2`; Workstream B — `IMPL-3`) plus a sequential integration round; whether that
  plan was followed is not recoverable from the commit.
- **Ownership result:** re-derived from the commit object rather than from a worker record.
  `git show --stat f7fb3621857b19c62109a48e24f4c62ee3f37546` reports 16 files changed, 1,037
  insertions, 74 deletions. The changed set is exactly the union of the three cards' declared
  scopes plus two integrator-owned files: `references/finding_guard.py` and
  `tests/test_finding_guard.py` (Workstream A); the eight emitting skills'
  `SKILL.md` — `conversion-review`, `extended-code-review`, `latest-changes-review`,
  `legal-review`, `product-review`, `redo-code-review`, `ux-review`, `vault-review` — plus
  `tests/test_lightweight_contract.py` and `tests/test_skill_behaviour.py` (Workstream B); and
  `tests/fixtures/skill-behaviour/context-budget.json`, `tools/skill_payload_budget.py`,
  `tests/test_skill_payload_budget.py` and `CLAUDE.md` (integrator). No path outside that union
  was touched. Per-agent attribution inside that set is **unrecoverable**.
- **Result commit:** `f7fb3621857b19c62109a48e24f4c62ee3f37546`, resolved from Git rather than
  typed: `git cat-file -e f7fb362^{commit}` exits 0 and
  `git rev-parse f7fb362^{commit}` returns that value. Its parent is `3fc9105`, the commit that
  added the guide, so the round is exactly one commit on top of its own plan.
- **Toolkit version:** 5.10.1 at the round (quoted from the guide header). This artifact is
  authored at 12.0.1, which is the version its own banner carries.
- **Runtime and workspace mode:** unrecoverable for the round itself — neither the runtime, the
  sub-agent launch call, nor the workspace mode was recorded anywhere, and the commit message names
  none of them. The guide's execution plan says only "resolved at execution time per
  `references/runtime-execution.md`". This report does not guess.
- **Reasoning tier applied:** two distinct things, kept apart on purpose. (a) The round's own
  applied tier is **unrecoverable**: the guide planned Workstream A and Workstream B both at the
  `high` tier, but no artifact records what that resolved to, and a plausible-looking coordinate
  would be exactly the defect this row exists to prevent. (b) The runtime that **authored this
  report**, resolved from this session's own harness record: Workstream F, card tier `standard`;
  model **Opus 5** (`claude-opus-5`), effort **`medium`**, set per-agent on the launch call rather
  than inherited from the orchestrating session.
- **Agent bases:** unrecoverable for the round. Re-derived instead from Git: the single delivery
  commit's parent is `3fc9105`, so whatever the agents' bases were, the merged result sits directly
  on the guide's own commit with no intervening work.
- **Routing receipt:** unrecoverable. The round recorded no route, authority, capability, rung,
  call, model or effort. What survives is the plan: two parallel agents in round 1 and one
  sequential integrator in round 2, quoted from the guide's `## Execution plan`.
- **Cost vector:** tokens, money and coordination counts (launches, retries, handoffs, waits) are
  **unrecoverable** — the round wrote none of them down and none can be derived from a commit. Wall
  clock survives only as an outer bound:
  `git show -s --format=%cI f7fb3621857b19c62109a48e24f4c62ee3f37546` → `2026-08-05T11:07:56+02:00`,
  45 minutes after the guide's own 10:22 stamp, which bounds the whole round including its
  integration. Prompt/context bytes: the launch-prompt size of the round's own two agents is
  **unrecoverable** for the same reason; what *is* recoverable, and is the mandatory-path context
  cost the round actually left behind, is the three family maxima it moved — 60,409 B (review),
  112,405 B (experience) and 59,601 B (memory), re-derived from the commit's diff of
  `tests/fixtures/skill-behaviour/context-budget.json` and tabulated in `## Deviations from plan`
  item 2.
- **Baseline tests:** unrecoverable. No pre-round count was recorded anywhere, and the guide's cards
  predate the whole-tree baseline row.
- **Final tests:** 442 (quoted — the commit message's closing line reads "442 tests", and the
  committed verification report's dashboard independently records "442 / 442 Python"). The `(+N new)`
  delta is **unrecoverable** for want of the baseline above.
- **Branch coverage (changed files):** unrecoverable — no coverage figure was recorded for the round.
- **Mutation score (changed files):** N/A as a tool score, and the round's own mutation evidence is
  unrecoverable in the per-mutation form the current contract requires. See `## Card walk` and
  `## Probe results` below, both of which state plainly that this report carries no such evidence of
  its own rather than presenting the commit message's totals as if they were one.
- **Managed-probe capacity evidence:** `not applicable` — the round predates
  `references/scratch_workspace.py`'s managed probe worktrees entirely.
- **Managed-probe owner closeout:** `not applicable`
- **Source-integrity evidence:** the round's own figures are **unrecoverable** — it allocated no
  managed child and recorded no residue counts. Re-derived instead at the tree that authored this
  report, with the commands, because a narrated cell measures nothing: worktree count beyond the
  primary checkout **5**, from `git worktree list --porcelain | grep -c '^worktree '` reporting 6
  and subtracting the primary; `impl-save/*` tag count **2**, from
  `git tag -l 'impl-save/*' | wc -l`; `worktree-wf_*` branch count **4**, from
  `git branch --list 'worktree-wf_*' | wc -l`. All three predate this artifact and belong to the
  wave that authored it, which allocated them; none was created or removed by writing this file.
  Tracked-file residue: `git status --porcelain` names exactly this one report and nothing else, so
  no untracked path, index entry, local or shared Git configuration, ref, or Git administration
  state was changed by it.
- **Final post-join global audit:** `not applicable` — no managed worktree was allocated by the
  round or by the authoring of this report.
- **Total cards:** 3 | ✅ 3 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none. `IMPL-1` and `IMPL-2` shared a workstream and two
  files but were implemented as separate concerns, and the commit message describes them separately.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md#IMPL-1` | implemented | The fence opener's token count was replaced by two discriminators prose actually violates — a backtick inside a backtick fence's info string, and delimitation (a multi-token candidate opens only when a matching closer exists later in the file). Quoted corpus sweep, from the commit message: over 442 tracked `.md` with every one-token opener widened to two, "the old rule moved 1,742 lines from quoted to LIVE across 73 files; the new rule moves none". Re-derived: `git ls-tree -r --name-only f7fb362 \| grep -c '\.md$'` returns 442, so that corpus figure is the tree the round actually swept. `references/finding_guard.py` and `tests/test_finding_guard.py` are in the commit's changed set. The committed verification judged this card `partial` on the residual undelimited-multi-token case, and that outcome stands. |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md#IMPL-2` | implemented | Both halves shipped. The namespace half normalises `git diff`/`git status`'s repository-root-relative paths into `--root`-relative form; normalising was chosen over refusing a non-root `--root` because refusing "would retire a shipped flow (open-threads runs check per operator-named root)" (quoted, commit message). The class half derives how many discovered artifacts the base comparison could reach and refuses a bare `ok` when that is zero while artifacts exist: quoted, the output is no longer bare but names "compared 356 of 356 artifacts against the base". The committed verification judged this card `partial` — a clean, fully-committed subdirectory root exits 1 on valid input because one normalisation is applied to two namespaces, one of which `git ls-files` had already normalised — and that outcome stands. |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md#IMPL-3` | implemented | Re-derived from the commit diff, not from the message: eight documented report templates gained the five-field `## Handoff`. Four gained the heading and the fields (`extended-code-review`, `product-review`, `redo-code-review`, `vault-review`); three already carried a bare heading and gained the five fields (`conversion-review`, `legal-review`, `ux-review`); `latest-changes-review` gained a full block inside its fenced template plus a rewritten Step 6.2. `SYNTHESIZED_HANDOFF` was dropped from `tests/test_lightweight_contract.py` so the templates are measured as written, and the `CR-15` assertion was made fence-stripped so a shared reference's quoted example can no longer satisfy it — quoted diagnosis from the commit message: "8 of 11 evidence skills passed on a shared reference rather than their own template". Two independent verifiers confirmed all six DoD items and the committed verification judged this card `verified`. |

Fix level: shared mechanism (3+ occ.) for `IMPL-3` — eight templates carried the same missing block
and the guard that should have caught it was fixed in the same round rather than the next one.
`IMPL-1` and `IMPL-2` are inline fixes in one shared file each.

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|

**Zero rows, and the reason is not that the round walked no bullets.** The three cards carry ten
edge-case and DoD bullets between them, and the commit message shows the round exercised several of
them. But a `## Card walk` row states what a named change did **when it ran**, and no artifact from
2026-08-05 retained a single per-bullet assertion, mutation, command or observed result. Every row
this table could carry today would be reconstructed from plausibility, which the guide's own
`IMPL-53` edge case forbids: "an after-the-fact report claiming a measurement it did not run is
worse than the missing report". The per-bullet walk is therefore **unrecoverable**, and it is
recorded as unrecoverable rather than manufactured. `## Deviations from plan` item 4 repeats this
where a reader of the deviations alone will find it.

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

**Zero rows: this report claims no mutation evidence of its own, and it is not entitled to any.**
Each row of this table is a byte-exact payload replayed against the result commit. The 2026-08-05
round specified five mutations across its three cards (`IMPL-1`: one; `IMPL-2`: two, one per half;
`IMPL-3`: two) and its commit message states that ten were executed with the outcome distribution
quoted in `## The round's mutation evidence, and what survives of it` below. Not one of those ten
retained its target, its payload, its command or the set of tests it turned red, so no row here
could be replayed by a third party, and a row that cannot be replayed is exactly the unfalsifiable
claim this table exists to prevent. What **is** recoverable — and it is a set difference, not a raw
total — is recorded in the next section, attributed to the artifact that recorded it and explicitly
not claimed as this round's own.

## The round's mutation evidence, and what survives of it

Three things survive, from two re-openable sources. Nothing else does.

1. **The outcome distribution, quoted from the commit message** (`git show
   f7fb3621857b19c62109a48e24f4c62ee3f37546`): ten mutations executed, "8 match, 1 green-control,
   1 under-prediction". A green control means a named mutation ran and turned no test red, which is
   a non-satisfied assertion gap rather than a pass. The one under-prediction is described in the
   same sentence as also turning the byte-exact budget test red — the commit calls this "the
   documented gotcha, third occurrence" — which is a genuine set difference, one test wide, against
   what that mutation predicted. The mutation's own label is in the commit message; its target,
   payload and full red set are **unrecoverable**.
2. **Three independent mirror mutations run by the 2026-08-05 verifier**, each with its exact
   observed difference, quoted from `…-verify-report-20260805-1147.md`'s `## Expected effects`
   table. These are the verifier's measurements, not the round's, and they are recorded here as
   such:
   - `#IV-09`: changing `impl-verify/SKILL.md`'s template heading `## Handoff` to `**Handoff**`,
     then `python3 -m unittest tests.test_skill_behaviour tests.test_lightweight_contract` → "OK, 0
     new failures", while materialising that same template gives `active=False handoff=[]`. The
     control is the difference that matters: the identical mutation on `ux-review/SKILL.md` turns
     `test_every_materialized_report_template_is_an_active_artifact` and
     `test_dropping_one_expected_effect_row_reddens_every_template` red — a two-test set difference
     against the empty one the subject produced.
   - `#IV-17`: moving `open-threads`' five-field `## Handoff` out of its fenced template into the
     prose after it → `Ran 121 tests`, difference `{}` beyond the pre-existing baseline failure.
     Value at emission there: "0 tests red for a template that would emit an inactive report".
   - `#IV-22`: two mutations of `tools/skill_payload_budget.py` — narrowing the exemption lookup to
     one literal skill name, and truncating the report loop to the first exemption — both giving
     `OK (skipped=3)` with no test red.
3. **The round's own confession, quoted from the commit message**: while extending
   `tests/test_skill_payload_budget.py` the integrator wrote an assertion gated on
   `hasattr(Measurement, "_replace")`, false for a frozen dataclass, so it "compared a literal to
   itself and could never fail" — "seventh instance of this class in this repository, caught two
   minutes later and replaced with three constructed states that discriminate in both directions".
   That is a defect the round found in its own work and fixed inside the same commit; it is recorded
   here because the commit message was the only place it had ever been written down.

## The two edge cases `IMPL-3` raised, stated in full

`IMPL-3`'s card asked two questions in prose and both were answered inside the commit rather than in
any artifact. A reader of this report should not have to open `git log` for either.

**Edge case one — `latest-changes-review` compensated in prose, so does its fenced template need the
block too?** Answer: yes, and the round implemented that answer. Re-derived from the commit diff of
`latest-changes-review/SKILL.md`: the fenced `RESPONSE FORMAT` template gained the complete
five-field `## Handoff`, and Step 6.2 was rewritten from "Append the five-field Handoff with every
`LCR-nn` in Scope" to "Keep the five-field `## Handoff` the RESPONSE FORMAT ends with, and put every
`LCR-nn` in Scope". The reasoning the guide gave for requiring this is its own: the lifecycle judges
the report, not the prose around the template, so a compensating instruction outside the fence does
not make a materialised report active.

**Edge case two — is there a template that legitimately owes no Handoff?** Answer: yes, exactly one,
and it is a **path** rather than a skill. Re-derived from the same diff, the round wrote the
exemption into the template itself as a bracketed note: the `## Handoff` block is "Present on the
saved-report path only (Step 6, actionable case), like `## Expected effects` above — a clean
chat-only result saves no artifact, so there is nothing to hand off." So `latest-changes-review`'s
clean, no-findings chat-only result owes no Handoff because it emits no artifact at all; every one
of the ten documented templates owes one on the path where it saves a report. No other skill was
exempted, and the round claimed no other exemption.

## Architectural changes

`IMPL-2`'s second half is the architectural one and the guide says so explicitly: it changes what
`ok` is allowed to mean. Before the round, a comparison that reached zero artifacts was
indistinguishable from a comparison that found nothing wrong. After it, `check` derives how many
discovered artifacts the base comparison could reach and refuses to print a bare `ok` when that
number is zero while active artifacts exist — the output names the count instead. This is the third
instance of the hollow-`ok` class (v10 `CR-20`, v11 `CR-07`), and the first fixed at the level of the
state rather than by refusing one more specific input; the guide's recurrence table is where that
argument is made.

`IMPL-1`'s replacement of a token count with delimitation is the second: a multi-token candidate
opens a fence only when a matching closer exists later in the file, on the reasoning quoted from the
commit that "a quotation is a region and has an end while a sentence beginning with backticks does
not".

## Warnings

The committed verification report found the residue of two of these three fixes unsound and recorded
28 findings, five of them critical, against a round that shipped green. Two are named here because
they bear directly on what this report records: `#IV-03` (the subdirectory-root regression behind
`IMPL-2`'s `partial`) and `#IV-09` (a guard narrower than the invariant `IMPL-3` was written for).
Both are that report's findings and travel in its chain; this report neither restates them as its
own nor changes their state.

## CLAUDE.md Changes Made

One, quoted from the commit message and confirmed in the commit's changed set (`CLAUDE.md`, 16 lines
changed): the fence gotcha was rewritten because "it still stated the retired rule" — the one-token
opener `IMPL-1` replaced. No other convention was added by the round.

## Deviations from plan

1. **The `TARGET_EXEMPTIONS` decision, which no card planned.** Growing `vault-review`'s documented
   template pushed `vault-review/SKILL.md` to 30,166 B against the 30,000 B target — a breach the
   previous round had predicted while the file had 53 B of headroom. Quoted from the commit message:
   "Nothing restatement-shaped was left to cut — the previous shrink already took TIPS FOR THE
   REVIEWER — so a second `TARGET_EXEMPTIONS` entry was recorded with its reason: a report template
   cannot move to an on-demand reference, because the skill emits the template it documents." The
   entry itself is in the commit's diff of `tools/skill_payload_budget.py` and records "166 B over;
   the hard cap is untouched and unwaivable". Two tests pinning that list to a single entry went red
   on the addition — "which is the pin working" — and both were updated and strengthened to
   discriminate per entry. This was an integrator decision taken mid-round, owned by no card, and it
   is recorded here because until now it existed only in a commit message.
2. **The three-family context-budget re-record, which no card planned either.** The guide explicitly
   left `tests/fixtures/skill-behaviour/context-budget.json` "owned by nobody in the round; the
   integrator re-measures", and `IMPL-3` step 5 told the card not to edit it. Re-derived from the
   commit's diff of that fixture, three of the five families moved and two did not:

   | Family | Before | After | Delta | Recorded reason (quoted from the fixture) |
   |---|---|---|---|---|
   | review | 60,200 B | 60,409 B | +209 B | "the `## Handoff` block added to this family's documented report templates … No breach." |
   | experience | 112,204 B | 112,405 B | +201 B | "the `## Handoff` block added to this family's documented report templates … No breach." |
   | memory | 59,382 B | 59,601 B | +219 B | "the `## Handoff` block added to this family's documented report templates … No breach." |

   The fixture's own `measured_at_commit` was rewritten to "3fc9105 + working tree (integration
   re-measure for the code-review-report-v12-impl-guide-20260805-1022 guide). Eight documented
   report templates gained the five-field `## Handoff` block CR-05 found missing; three of five
   families moved as a result." No family breached its ceiling. `IMPL-3`'s DoD item "no family
   breaches its ceiling; figures reported" is satisfied by those figures, which until now had no
   artifact to be reported in — which is precisely what `#IV-26` recorded.
3. **The round shipped without this report, which is the deviation the whole artifact exists for.**
   `references/review-lifecycle.md` step 3 and `start-impl`'s report step both owed an
   implementation report staged before the commit; the round wrote none, and the graph consequently
   read the three cards as never attempted while the code was merged. That is `#IV-26` and `#IV-27`
   of the committed verification, and this report is their late discharge — 29 days late, written by
   a different session, from evidence rather than memory.
4. **No per-bullet card walk and no mutation rows are recorded, deliberately.** Both tables above
   are empty because their content is unrecoverable, not because the round produced nothing. Naming
   it unrecoverable is the honest disposition; filling either table from the commit message's totals
   would put an unfalsifiable claim into the graph, and the totals are recorded as totals, in prose,
   attributed to the commit that carries them. The three concrete set differences that **do** survive
   are recorded separately in `## The round's mutation evidence, and what survives of it`, each
   attributed to the committed verification report that measured it and each explicitly labelled as
   that verifier's mirror rather than as this round's own.
5. **The round's applied runtime coordinate is unrecoverable and is not reconstructed.** The
   `Reasoning tier applied` row above resolves the model and effort of the session that authored
   *this* report and says explicitly that the 2026-08-05 round's own resolution was never recorded.
   A plausible-looking coordinate typed from the guide's planned `high` tier would be indistinguishable
   from a measured one, which is the exact defect that row is checked for.

## Failed / skipped cards

None. All three cards' code is present in `f7fb3621857b19c62109a48e24f4c62ee3f37546`. Two of them
were later judged `partial` by the committed verification on their residue; that is a verification
outcome, not an implementation failure, and this report does not restate it as one.

## Follow-up

- **No new verification is requested by this report.** The `…-1022` guide was verified on
  2026-08-05 at 11:47 and its chain has since run through three further guides — the `…-1152`,
  `…-1306` and `…-1545` stamps — ending at `…-verify-report-20260805-1800.md`. Running `/impl-verify` against this artifact would produce a
  second verification of a settled round, which the lifecycle does not ask for and which this report
  does not claim to need.
- The four planned source refs are no longer open work: `docs/audits/code-review-report-v12.md#CR-01`,
  `#CR-03`, `#CR-05` and `#CR-15` were re-planned in
  `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md`, which carries its own
  implementation and verification reports, and none of the four is open today. Re-derived at this
  tree: `python3 references/finding_guard.py open --root . | grep -c
  'code-review-report-v12.md#'` returns 0. This differs from the value `#IV-26`'s own reading
  recorded at `f7fb362`, where all four read `not attempted`; the reading is re-run and both values
  are stated rather than one being presented as the other.
- The companion reading moved the same way. `python3 references/finding_guard.py open --root . |
  grep '20260805-1022'` returns 20 rows at this tree, of which 0 read `not attempted`; `#IV-27`
  recorded 3 rows, all `not attempted`, at `f7fb362`. The rows that remain open under that guide's
  name today belong to later links of its chain, not to `IMPL-1`..`IMPL-3`.

## Handoff
- Source: `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md`
- Scope: `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md#IMPL-1`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md#IMPL-2`, `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022.md#IMPL-3`
- State: `implemented`
- Evidence: `f7fb3621857b19c62109a48e24f4c62ee3f37546`, resolved by `git cat-file -e f7fb362^{commit}` exiting 0; 442 Python tests at the round, quoted from the commit message and independently recorded in `…-verify-report-20260805-1147.md`'s dashboard as "442 / 442 Python"; the corpus sweep quoted at 1,742 lines across 73 files under the retired rule and none under the new one, over the 442 tracked `.md` files `git ls-tree -r --name-only f7fb362 | grep -c '\.md$'` re-derives
- Next: `none` — the round this report documents was verified on 2026-08-05 by `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md`, and this artifact records evidence for a settled round rather than requesting a new verification
