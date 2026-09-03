# Specification — the wave axis is file-disjointness AND logic

**Toolkit version:** 12.0.1
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Input:** operator, in conversation on 2026-09-03, correcting the assistant's plan for the next
chapter: *"Tam miało być po rozlacznosci plików i logice bo jakoś jedno drugie nadpisało chyba, też
mieliśmy to poprawić."* Supplied references: the assistant's own measurements from the
merged-review-v5 `-1818` round, recorded at
`~/claude-evidence/merged-review-v5-round2-cards/WAVE-AXIS-NOTE.md`; the complement finding
`docs/audits/operator-findings-20260901-1850-wave-axis-and-per-card-tier.md#OP-01`; the round's own
implementation report `docs/impl-guides/merged-review-v5-impl-report-20260903-1300.md` and
verification `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md`.
**Status:** draft — not a lifecycle artifact; promotion writes the source report

## Asked for

1. **The wave axis is file-disjointness AND logic, not disjointness alone.** The planner must
   compose waves on both, so that two cards whose owned paths are disjoint but whose *meaning*
   collides are not scheduled to run concurrently.
   *Acceptance condition:* a derived reading shows the planner and its reader admitting a
   logical-dependency relation that is not derivable from file ownership, and rejecting a plan that
   schedules such a pair concurrently.

2. **Fix it — this is work, not just planning discipline.** The operator's words are "też mieliśmy
   to poprawić": the correction belongs in the toolkit, not only in this session's packing.
   *Acceptance condition:* the rule is carried by a tracked file and a test, so a future planner
   that ignores it fails a gate rather than repeating the round.

### What was measured, in support of ask 1

The operator's recollection is that "one overwrote the other". Four distinct collisions from the
`-1818` round match that description; **none is derivable from file ownership**, which is what makes
disjointness-only insufficient rather than merely incomplete.

| # | Class | Measured case | Why ownership cannot see it |
|---|---|---|---|
| 1 | one card **extends an artifact another card creates** | `IMPL-53` creates the missing 20260805-1022 implementation report; `IMPL-54` puts that round's non-card evidence into it | the shared file does not exist when packing is computed; and a later wave is also wrong, because a later wave means committed and a committed lifecycle artifact is immutable — this is a **same-agent** constraint |
| 2 | one card **records a measurement over a sibling's bytes** | `IMPL-13`, `IMPL-52` and the flow-speed receipt; repaired by integrator commit `bd6263d`, subject *"correct the flow-speed receipt for its own sibling's bytes"* | files are disjoint, the measurement is not; such a card must run **after** every byte-changing sibling |
| 3 | one card **shortens prose another card's test asserts on** | `IMPL-57`, `IMPL-26`, `IMPL-39` (twice), `IMPL-58` — each compressed a sentence and reddened a test asserting the removed words | ownership disjoint, logic colliding: the test reads a file its own card does not own |
| 4 | a sibling **invalidates another finding's expected-effect observable** | `e8beaf8` moved the corpus derivation behind an `lru_cache`d wrapper; the staged-gate finding's own `Read how` went `{235, 73, 45, 151}` → `{240, 67, 34, 154}`, silently reclassifying 17 tests | the observable is a substring scan of a body the sibling refactored |

Class 4 is already recorded in `CLAUDE.md` as a known gotcha from an **earlier** round ("An
expected-effect observable can be invalidated by a sibling card in its own package"). That it
recurred in this round is itself the evidence that recording it as prose did not prevent it.

### Relationship to the existing tier finding

`docs/audits/operator-findings-20260901-1850-wave-axis-and-per-card-tier.md#OP-01` (critical, still
`not attempted`, planned as `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-86`)
covers a **different half**: that the emitted plan cannot express a mixed-tier wave, so *tier*
becomes the axis. Measured over that report: `disjoint` 4 hits, `depend` 2 hits, and `measurement`,
`sibling`, `reads`, `extends`, `same agent` **0 hits each**. The logical half asked for here is not
in it. The two are complements, and both edit `impl-guide/SKILL.md` Step 4.

Note also that `impl-guide/SKILL.md:239` already says "Group the cards by file ownership **and
dependencies**". So the requested rule is not absent from the prose — it is **unenforced**, and it
is lost the moment the axis is restated as "disjointness", which is how `IMPL-86` frames it.


3. **Derive the three relations from what a card already declares** (accepted 2026-09-03, was P1).
   No hand-maintained edge list: *reads-a-file-it-does-not-own* from a card's declared test targets
   against every other card's `- Files:`; *measures-a-sibling's-bytes* from a DoD or observable
   naming a size or count of a file another card owns; *extends-a-created-artifact* from a
   `blocked_by` whose target path does not yet exist.
   *Acceptance condition:* the derivation is exercised by a test, and a card with an under-declared
   `Files` list is handled by item 4 rather than silently ignored.

4. **Fail closed** (accepted 2026-09-03, was P2). A pair whose relation cannot be derived shares an
   agent or takes an ordered wave; it never runs concurrently on the assumption that disjoint paths
   are enough. *Acceptance condition:* a plan that schedules an underivable pair concurrently is a
   defect the reader names.

5. **Distinguish the two consequences explicitly** (accepted 2026-09-03, was P3). Relations
   *reads-not-owned* and *measures-a-sibling's-bytes* order **waves**; *extends-a-created-artifact*
   forbids a wave split and packs both cards into **one agent**.
   *Acceptance condition:* the two consequences are stated separately, and a plan satisfying the
   ordering but splitting an extends-pair across waves is still a defect.

6. **Emit the derived relation into the guide** (accepted 2026-09-03, was P4). The execution plan
   states, per ordered pair, which relation forced the ordering or the shared agent.
   *Acceptance condition:* the emitted plan carries the relation and a reader can check it.

7. **Give the round a post-hoc reading** (accepted 2026-09-03, was P5). A reading over a completed
   round reports pairs that were scheduled concurrently and later required a repair commit touching
   both. *Acceptance condition:* the reading exists and runs; if per-wave tags make it
   unmeasurable on past rounds, it reports that explicitly rather than returning a false zero.

8. **Location: `impl-guide/SKILL.md` Step 4** (decided by the operator 2026-09-03). The axis is
   already declared there (`:239`), and `IMPL-86` will edit the same section, so one agent makes
   both halves of the wave-axis repair in one file.

## Proposed (not asked for)

**All five proposals were accepted by the operator on 2026-09-03 and moved into `## Asked for`
above as items 3 to 7.** Nothing remains proposed. They are listed here with their original numbers
so the promoted report's provenance is readable.

- P1 → asked item 3 · P2 → item 4 · P3 → item 5 · P4 → item 6 · P5 → item 7.

### Costs the operator accepted with them
- item 4 costs some lost parallelism on pairs that were in fact independent.
- item 6 costs bytes in an already large artifact, on a budget this round already raised once.
- item 7 may be unmeasurable on past rounds because this round deleted its per-wave tags after
  cherry-picking; that is why its acceptance condition requires an explicit unmeasurable result
  rather than a zero.

### Superseded proposal text


1. **P1 — Make the three relations derivable from what a card already declares, rather than adding a
   new hand-maintained edge list.** Each card already carries `- Files:`, a DoD, and test scenarios.
   Derive: *reads-not-owned* from a card's declared test targets against every other card's `Files`;
   *measures-another's-bytes* from a DoD or observable naming a size/count of a file another card
   owns; *extends-a-created-artifact* from a `blocked_by` whose target path does not yet exist.
   **accept / drop / defer** — serves the planner and every future round; costs a derivation pass
   and the risk that a card with an under-declared `Files` list is invisible to it, which is why P2
   exists.

2. **P2 — Fail closed.** A pair whose relation cannot be derived shares an agent or takes an ordered
   wave; it never runs concurrently on the assumption that disjoint paths are enough.
   **accept / drop / defer** — costs some lost parallelism on pairs that were in fact independent.
   Without it the derivation silently degrades to today's behaviour, which is the failure being
   fixed.

3. **P3 — Distinguish the two consequences explicitly, because the round got exactly this wrong.**
   Relations 1 and 2 order *waves*; relation 3 (extends-a-created-artifact) forbids a wave split and
   must pack both cards into **one agent**. The `-1818` round put `IMPL-53` and `IMPL-54` in
   different waves and hit committed-artifact immutability; the implementation report calls it an
   orchestrator packing error rather than a guide defect.
   **accept / drop / defer** — costs one extra concept in the reader; without it the rule is
   satisfiable by an ordering that is still wrong.

4. **P4 — Emit the derived relation into the guide so a reader can check it.** The execution plan
   states, per ordered pair, which relation forced the ordering or the shared agent.
   **accept / drop / defer** — costs bytes in an already large artifact and pressure on the payload
   budget, which this round has already had to raise once. Drop this first if the budget binds.

5. **P5 — Give the verification a way to catch the failure after the fact**, since the round's own
   symptom was visible only in repair commits: a reading over a completed round that reports pairs
   scheduled concurrently which later required a repair commit touching both.
   **accept / drop / defer** — serves `outcome-review`; costs a new reading and may be
   unimplementable without per-wave tags, which this round deleted after cherry-picking.

## Open questions

- **Which collision does "jedno drugie nadpisało" actually refer to?** Four candidates are recorded
  above. If the operator means a specific one, the finding should name it as the measured case and
  the others become corroboration. If the recollection is general, all four stand as evidence.
  Nothing in the requested outcome changes either way — this affects only which case the
  `Read how` anchors on.
- ~~Where does this belong?~~ **Answered 2026-09-03: `impl-guide/SKILL.md` Step 4.**
- **Is item 7 reachable on past rounds**, given the per-wave tags were deleted after cherry-picking?
  Accepted with the condition that it reports unmeasurable rather than a false zero, so this is a
  question for the card, not a blocker on the finding.

## Out of scope

- The **tier half** of the wave axis. It is
  `docs/audits/operator-findings-20260901-1850-wave-axis-and-per-card-tier.md#OP-01`, already
  planned as `-1905#IMPL-86`, and the operator has decided to execute that card in the same chapter.
  This specification must not restate or re-plan it, and the promoted report must not mint a second
  identity for it.
- Any change to **how tier resolves to a model and an effort**. That is
  `references/runtime-execution.md`'s and is not in question here.
- The **17 partial cards** from the `-1818` verification. Those are dirty-card repairs on their own
  guide and reach `/start-impl` through the three-argument form, not through this report.
