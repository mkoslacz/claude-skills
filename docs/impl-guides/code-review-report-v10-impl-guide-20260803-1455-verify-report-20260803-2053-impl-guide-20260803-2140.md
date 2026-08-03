# Implementation Guide B — the decision-row closure path, and two refs that outlived their work

**Source report:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053.md` (IV-01, IV-02)

**Also cited:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721.md` (IV-04), `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741-verify-report-20260803-2026.md` (IV-01)

**Generated:** 2026-08-03 21:40
**Severity filter:** `low` — every remaining open ref not owned by Guide A is triaged here.
**Toolkit version:** 5.8.0
**Base commit:** `cbe1808`

## What this guide delivers

`## Finding decisions` is the **only** closure in the toolkit that does not require an independent
`verified` outcome. Its own card, `IMPL-33`, was self-attested until `cbe1808`; the verification that
finally checked it found the mechanism sound and its contract over-claiming in two directions at once.

- The contract says decision rows live in a report under `docs/audits/`, and then claims blanket
  checker enforcement. Measured: an identical table under `docs/impl-guides/` closes the finding and
  `check` exits 0, byte-for-byte the same behaviour. The location reads as enforced and is not.
- The contract requires `Confirmed by` to name the operator **and the conversation**. The checker only
  requires the cell to be non-empty, and unlike the neighbouring `Revisit when` rule it carries no
  "that rule is yours" carve-out. No production row satisfies it: the contract's own example and all
  five shipped rows record a bare name and date that resolves to no conversation.

The two go opposite ways on purpose — one tightens the checker, the other softens the contract — and
the guide argues each rather than applying a house style.

The remaining two refs are bookkeeping the graph is right to keep asking about, and this guide says so
plainly instead of dressing either up as work.

## Scope

| Ref | Re-validated at `cbe1808` | This guide |
|---|---|---|
| `…-2053.md#IV-01` | still applies | **card** (IMPL-1) |
| `…-2053.md#IV-02` | still applies | **card** (IMPL-2) |
| `…-1721.md#IV-04` | substance discharged, binding missing | **closure card** (IMPL-3) |
| `…-2026.md#IV-01` | **no longer applies** — shipped at `CLAUDE.md:255-258` in `215988a` | **proposed rejection** — operator writes it, not this guide |

## Triage

| Finding | Verdict | Reasoning |
|---|---|---|
| `…-2053.md#IV-01` decision-row location (⚠️ med.) | **card** (IMPL-1) | The mechanism's only structural safeguard besides "a rejection closes only work no active guide plans" is that the decision lives in its own artifact. One author holding both halves satisfies the first rule by simply not writing the card; separation of artifacts is what is left. |
| `…-2053.md#IV-02` `Confirmed by` (⚠️ med.) | **card** (IMPL-2) | A rule that reads as enforced and is not is worse than no rule — it buys confidence it cannot pay for. Tightening the checker here is measurably a deadlock, so the contract moves instead. |
| `…-1721.md#IV-04` unverified scope (💡 low) | **closure card** (IMPL-3) | The work happened and is committed. Only the graph edge is missing, and a card's `**Source:**` line is the lifecycle's only vocabulary for "finding X was satisfied by report Y". |
| `…-2026.md#IV-01` evidence precision (💡 low) | **proposed rejection — no card** | Everything it asked for shipped in `215988a`, the same commit that emitted it, and the artifact it names is immutable, so its literal subject can never change. Reasoning below. |

### Why `…-2026.md#IV-01` gets no card

The finding asked that a probe result be recorded as a set difference rather than a raw total when the
tree carries known failures. That clause is at `CLAUDE.md:255-258` and has been since `215988a`. The
report it criticises — `…-impl-report-20260803-2009.md:80` — is a committed lifecycle artifact and is
immutable, so the recorded `37` can never become `33`.

A card written for this could only assert that the clause exists. That is exactly the class this
repository documents as a **defect of the finding**: `outcome-review/SKILL.md` class C, whose worked
example is `IMPL-14`, whose own guide admits "The card exists so the ref can be closed rather than
staying open forever". Writing that card would reproduce the defect one level down.

**The correct closure is an operator-confirmed `## Finding decisions` row, and this guide may only
propose it.** `references/review-lifecycle.md` and `CLAUDE.md` both say a skill proposes rejections
and never writes one itself. Proposed row, for the operator to confirm and place in a new
`docs/audits/operator-decisions-YYYYMMDD-HHMM.md`:

```markdown
| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741-verify-report-20260803-2026.md#IV-01` | rejected | {operator}, {this decision report's own path} | The recommendation shipped in `215988a` — the same commit that emitted the finding — as `CLAUDE.md:255-258`, which carries both the standing set-difference rule and the 37→33 reconciliation. The report it names is an immutable committed artifact, so no further change to its subject is possible. | a probe result is recorded again as a raw failure total against a tree with known reds |
```

**The caveat the operator must own before confirming:** `rejected` is the entire decision vocabulary.
This row therefore says *"decided against spending a round"*, not *"done"* — which is accurate here,
but is a meaning the single word does not carry on its face, so the `Reason` cell has to do that work.
If that reading is unacceptable, the alternative is IMPL-3's shape: a closure card with a
provenance-gated DoD. It is more machinery for a 💡 low finding, which is why it is not the default.

**Until the operator writes that row, `…-2026.md#IV-01` stays open and `finding_guard.py open` keeps
listing it.** That is the mechanism working, not an oversight.

## Boundary

- **No second closing word.** `verified` and an operator-confirmed `rejected` remain the only two.
- **No mutation of a prior outcome.** Nothing here edits a committed report.
- **`CHANGELOG.md` and `version.txt` are out of scope** — one `chore: bump [post-impl]` commit after
  both guides land.
- **`tests/fixtures/skill-behaviour/context-budget.json` is Guide A's.** This guide grows
  `references/review-lifecycle.md`, whose binding family is `review` at **2,801 B** of headroom (not
  `design`, and not `delivery`). If the addition would exceed it, **stop and report** — do not
  re-record the budget and do not raise a ceiling.
- **This guide owns `CLAUDE.md` during the rounds.** Guide A defers its writes to the shared post-impl
  commit.

### Self-reference, stated rather than left as a coincidence

This guide simultaneously changes *where* a `## Finding decisions` row may legally live (IMPL-1 adds a
`docs/audits/` refusal) and *proposes writing one* (for `…-2026.md#IV-01`). The proposed row goes
under `docs/audits/`, so it is legal both before and after IMPL-1 lands, in either order. The
executor should confirm that rather than assume it.

---

## Workstream A — The decision-row contract

### IMPL-1: Enforce the decision report's location instead of merely stating it

**Source:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053.md#IV-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — Decision-row contract
**Reasoning tier:** high

#### Context

`references/review-lifecycle.md:76-78` says rows "live under exactly this heading in a report under
`docs/audits/`". `_parse_decisions` runs on every scanned artifact and never looks at the path.
Measured on a scratch fixture: the identical table in `docs/impl-guides/decisions.md` closes `CR-02`,
`check` prints `ok (2 findings, 0 cards, 1 open)` and exits 0 — indistinguishable from the same file
under `docs/audits/`.

The direction is **(a) enforce in the checker**, and the argument is not stylistic:

1. **Blast radius on the committed corpus is zero, measured.** Exactly one artifact opens a
   `## Finding decisions` section — `docs/audits/operator-decisions-20260803-1512.md` — and it is
   already in the right place. Nothing under `docs/impl-guides/` would newly fail, so the immutability
   guard never has to be argued with. All 232 tests stay green; every decision fixture already writes
   under `docs/audits/`.
2. **The location is not decorative.** `impl-guide/SKILL.md:78` already *mandates* the separate
   `docs/audits/operator-decisions-*.md` report and requires the guide to cite its path. Demoting the
   contract to convention would contradict a live skill instruction.
3. **Softening blesses the hole.** The only other structural safeguard is "a rejection closes only
   work no active guide plans" — which one author holding both halves satisfies by simply not writing
   the card. Separation of artifacts is the only thing left that distinguishes "I plan this" from
   "I decided against this".
4. **The Scope-precedence interaction makes the in-guide case quieter than measured.** With cards
   present, `_validate_scope`'s role precedence never reaches `decisions`, so a decided ref need
   appear in no Handoff Scope at all. Sanctioning that as convention hides a closure completely.

#### What to do

1. In `_parse_decisions`, refuse a `## Finding decisions` section in an artifact whose path is not
   under `docs/audits/`. The message names the offending path and says where the section belongs.
2. Keep the refusal an **error on the artifact**, in the same channel every other lifecycle error
   uses. Do not invent a warning tier.
3. Confirm the fenced-block rule still holds: `references/review-lifecycle.md`'s own quoted example
   registers nothing, and the new refusal must not fire on it.
4. Update `references/review-lifecycle.md` so the enforcement claim is now true for this rule — the
   location moves from a stated convention to a checked one, and the text should say which.
5. Extend `tests/test_finding_guard.py`: a decision table under `docs/audits/` passes and closes its
   finding; the identical table under `docs/impl-guides/` is refused, by path, with the finding left
   **open** — the second half is what proves the refusal is not a silent no-op.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`, `references/review-lifecycle.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A `## Finding decisions` section outside `docs/audits/` produces an error naming the path
- [ ] The identical table under `docs/audits/` still passes and still closes its finding
- [ ] A refused table leaves its finding **open** — asserted, not assumed
- [ ] The contract text no longer claims enforcement it does not have for this rule
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` passes on the live tree, and
      the committed corpus is unaffected — state the measured count of artifacts carrying the section
- [ ] **Revert probe, executed by the integrator and recorded with its exact reddened set:** removing
      the path check reddens the new refusal test *and* leaves the open-count test green in a way that
      distinguishes the two halves. A one-test blast radius here means one half is untested
- [ ] Branch coverage of `references/finding_guard.py` stays at or above 82 (93 today)
- [ ] `mypy` strict green; ruff green; full suite green

#### Edge cases
- The section heading is matched by `_section` on an exact line equality, so a fenced example and a
  `### Finding decisions` sub-heading are both non-matches. Confirm rather than assume.
- A future decision report under a different but legitimate root (a vault, a sibling repo): the rule
  is about *this* repository's `docs/audits/`, and the `--root` argument already scopes it. Do not
  hardcode an absolute path.
- `references/review-lifecycle.md` is on the `review` family's mandatory path with 2,801 B of
  headroom. This card's text change should be net-neutral or negative; measure it.

#### Test scenarios
- **Unit:** the accepted shape, the refused shape, and the still-open assertion; the fenced example.
- **Integration:** `check --root . --base HEAD` on the live repository; the lifecycle-chain fixture
  derives the same open set.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-4

---

### IMPL-2: `Confirmed by` stops claiming an enforcement it never had

**Source:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053.md#IV-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — Decision-row contract
**Reasoning tier:** standard

#### Context

The contract requires `Confirmed by` to name the operator **and the conversation**; the checker only
enforces non-emptiness; and the rule carries no carve-out, unlike `Revisit when` immediately beside
it, which says outright that the rule is the author's. Every production row records a bare name and
date. The contract's own example does too.

Tightening the checker is measurably the wrong move: it would put five permanent errors on an
immutable committed artifact with no legal repair — a deadlock, and the same trap presence-gating was
invented to avoid for `## Expected effects`.

The route is to **relocate the conversation identity to where the repository already keeps it.**
`impl-guide/SKILL.md:78-79` mandates saving confirmed rows in a new
`docs/audits/operator-decisions-YYYYMMDD-HHMM.md` with a complete Handoff; the minute stamp makes that
path unique per round and the artifact is immutable. The shipped decision report already says it in
prose: `docs/audits/operator-decisions-20260803-1512.md:9-10` — the operator confirmed exactly these
five, in this conversation, and no others. The date inside the cell is redundant with the filename it
lives in. The conversation half was always satisfied one level up; the cell was the wrong place to ask.

#### What to do

1. Rewrite the `Confirmed by` rule: the cell names the operator; the **conversation is the containing
   minute-stamped decision report**, unique per round and immutable.
2. Append the same explicit carve-out `Revisit when` carries — no checker reads this cell's content;
   it only enforces that the cell is filled. That sentence is what stops the rule reading as enforced.
3. Replace the blanket "the checker enforces every rule above" claim with an accurate split: which
   rules the checker enforces, and which are the author's. IMPL-1 moves the location rule across that
   line in the same round, so write the split once, after both are settled.
4. Do **not** change `_parse_decisions`' field check. The non-emptiness rule is correct and stays.
5. Add one assertion that the carve-out exists — the rule this card is about is precisely that a
   stated-but-unenforced rule must say so, and an unguarded carve-out would repeat the defect.

#### Scope
- Files: `references/review-lifecycle.md`, `tests/test_finding_guard.py`
- New files: none
- Dependencies: shares `references/review-lifecycle.md` with IMPL-1 — land after it

#### Definition of Done
- [ ] `Confirmed by` names the operator and points at the containing report for the conversation
- [ ] The carve-out sentence is present, in the same register `Revisit when` uses
- [ ] The blanket enforcement claim is replaced by an accurate split naming both sides
- [ ] All five shipped decision rows satisfy the rewritten rule **without being edited** — verify by
      reading them; a rule that still fails its own corpus has not been fixed
- [ ] `_parse_decisions`' field check is unchanged
- [ ] **Revert probe, executed and recorded:** deleting the carve-out sentence reddens the new
      assertion by name
- [ ] `references/review-lifecycle.md`'s byte delta recorded and inside `review`'s 2,801 B headroom;
      if not, stop and report
- [ ] Full suite green; ruff and mypy green

#### Edge cases
- A decision confirmed outside a session that produced a report (a verbal decision, a ticket): the
  rule must say what is admissible — the containing report records where the confirmation happened,
  and "reproducibility, not automation" is the bar the expected-effects rubric already sets. Reuse
  that phrasing rather than inventing a second standard.
- Do not delete the requirement that the cell be filled. The finding is about over-claimed
  enforcement, not about dropping the field.

#### Test scenarios
- **Unit:** the carve-out assertion; the existing decision-row tests unchanged.
- **Integration:** full suite; `check --root . --base HEAD`; the five shipped rows re-read against the
  new text.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-4

---

## Workstream B — Binding a discharged finding

### IMPL-3: Bind IV-04 to the verification that discharged it

**Source:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721.md#IV-04`
**Severity/Priority:** 💡 low
**Workstream:** B — Closure
**Reasoning tier:** standard

#### Context

`IV-04` asked for three `/impl-verify` runs on the 1455, 1449 and 1441 guides. All three exist,
committed at `cbe1808`, with complete five-field Handoffs, one `verified` row per card across eight
cards, and a measured closure of exactly the six `OP` refs the 1740 guide listed. Nothing it asked for
is missing.

It is still `unplanned | no guide`, because no card cites it. The graph has no path from `IV-04` to
its own remediation; that path had to be reconstructed by hand.

**Why the 1740 guide's three objections no longer hold.** (1) "A card would make one skill invoke
another" — the runs already happened; this card asserts a state, it does not call `/impl-verify`.
(2) "A card destroys independence" — independence was banked at `cbe1808` by three role-separated
verifiers, before any closure card existed; a later card cannot retroact on it. (3) "The DoD would be
self-satisfying" — this was the decisive objection and it is **curable, not dissolved**.

#### What to do

The deliverable is the graph edge plus one re-runnable measurement, so a later verifier re-derives the
closure instead of trusting it. There is precedent for a record-only card: `IMPL-35`.

1. Write no source change. The card's `**Source:**` line is the lifecycle's only vocabulary for
   "finding X was satisfied by report Y".
2. Record the closure differential as a measurement anyone can re-run: derive the open set with the
   three verify reports present, and again with them excluded, and record the set difference.
3. Record the coverage fact: eight cards across three guides, one `verified` row each, no gaps and no
   strays.

#### Scope
- Files: none. This card writes only its own implementation-report entry.
- New files: none
- Dependencies: none

#### Definition of Done

**The provenance gate, and it is what makes this card legal.** Every DoD bullet below must read
artifacts the guide's base commit already contains — verify with
`git merge-base --is-ancestor cbe1808 {base}`. The executor must not be able to manufacture the
evidence. **A bullet reading "three verification reports exist" fails this gate and the card must be
refused if it is written that way.**

- [ ] `git merge-base --is-ancestor cbe1808 HEAD` succeeds — the three reports predate this round
- [ ] The closure differential is recorded and is **set-exact** — no more and no less: the open set
      derived with the three reports present versus excluded differs by exactly six refs, namely
      `OP-01` and `OP-02` of both `docs/audits/operator-findings-20260803-1435.md` and
      `docs/audits/operator-findings-20260803-1440.md`, plus `OP-01` of
      `docs/audits/operator-findings-20260803-1448.md` and of
      `docs/audits/operator-findings-20260803-1454.md`
- [ ] Card coverage recorded: the three guides' card sets `{IMPL-28..31}`, `{IMPL-32}`, `{IMPL-33..35}`
      equal the three reports' verification key sets, every value `verified`
- [ ] `python3 references/finding_guard.py open --root .` no longer lists `…-1721.md#IV-04`
- [ ] The implementation report states plainly that this card changed no source file and why that is
      the correct outcome rather than an omission
- [ ] Full suite green

#### Edge cases
- "One fresh session each" was met as three role-separated agents in one working directory. That is
  the repository's sanctioned variant and each report attests it, but **no artifact can observe
  session identity** — record it as attestation, not as measurement. Do not claim more than the
  evidence supports.
- The three verifiers specified probes and the integrator executed twelve serially, recorded under an
  ad-hoc `## Integrator probe execution` heading that appears in no skill template. Note it; do not
  fix it in this card.
- If the differential does not reproduce set-exactly, **do not adjust the expected set** — report the
  difference. A closure card whose measurement is tuned to pass is the defect this card exists to
  avoid.

#### Test scenarios
- **Unit:** none — this card adds no code.
- **Integration:** the open-set differential, re-derived; the full suite unchanged at its current count.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-4

---

## Workstream C — Integration

### IMPL-4: Round integration

**Source:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053.md#IV-01`
**Severity/Priority:** 💡 low
**Workstream:** C — Integration
**Reasoning tier:** standard

#### Context

This guide changes the lifecycle contract and the checker that reads it, so its integration gate is
the lossless check itself rather than a byte budget. `CLAUDE.md` is this guide's to write during the
rounds; Guide A defers into the shared post-impl commit.

#### What to do

1. Run the full gate block from `CLAUDE.md`, nothing skipped. State the Node block's status — nothing
   under `design-prototype/` changes here.
2. Execute every probe this guide's cards specified, serially, restoring between each, recording the
   exact reddened set for every one. **The probe belongs to the integrator.**
3. Write `CLAUDE.md`: the decision-row location is now checked (Gotchas); the `Confirmed by`
   conversation identity lives in the containing report (Lifecycle or Gotchas, whichever the existing
   text fits); and the enforcement split for `## Finding decisions`.
4. Confirm `references/review-lifecycle.md`'s net delta against `review`'s 2,801 B headroom, and state
   the measurement. Do **not** re-record `context-budget.json` — that is Guide A's file.
5. Confirm `CHANGELOG.md` and `version.txt` are untouched.

#### Scope
- Files: `CLAUDE.md`
- New files: possibly `docs/audits/operator-decisions-YYYYMMDD-HHMM.md` — **only if the operator has
  confirmed the proposed rejection.** The executor never writes one unprompted.
- Dependencies: every other card

#### Definition of Done
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` passes
- [ ] Every card's probes executed by the integrator with exact reddened sets recorded; any probe that
      failed to match its prediction reported rather than rounded
- [ ] `CLAUDE.md` records the three facts above
- [ ] `references/review-lifecycle.md`'s delta measured against `review`'s 2,801 B and stated; if it
      breached, the round stopped and reported instead of re-recording
- [ ] `CHANGELOG.md` and `version.txt` untouched
- [ ] Full gate block green; Node block status stated
- [ ] The implementation report states whether the operator confirmed the proposed rejection, and if
      not, that `…-2026.md#IV-01` remains open by design

#### Edge cases
- Guide A runs concurrently on a disjoint file set. If both land close together, re-measure the
  context budget on the combined tree and say which tree was measured — that is Guide A's IMPL-9, and
  this round must not duplicate it.
- If the operator confirms the rejection mid-round, the new decision report is subject to IMPL-1's
  location rule. It goes under `docs/audits/`, so it is legal either way — confirm it rather than
  assume it.

#### Test scenarios
- **Unit:** the full suite.
- **Integration:** the complete gate block, in order, from a clean tree.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-3
- Blocks: nothing

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
**Worktree isolation is not used** — `core.symlinks=false` materializes every `{skill}/references`
symlink as a 13-byte file.

IMPL-1 and IMPL-2 both write `references/review-lifecycle.md` and must be sequential; IMPL-3 touches
no source file and could run beside either, but it reads the same derivation IMPL-1 changes, so it
runs after to avoid a measurement taken mid-change.

### Round 1 — `high` (single agent)
- **Agent 1 — Workstream A: Decision-row contract** — IMPL-1 — files:
  `references/finding_guard.py`, `tests/test_finding_guard.py`, `references/review-lifecycle.md` —
  complexity: M — reasoning: high

### Round 2 — `standard` (single agent; after Round 1)
- **Agent 2 — Workstream A: Decision-row contract** — IMPL-2 — files:
  `references/review-lifecycle.md`, `tests/test_finding_guard.py` — complexity: M — reasoning: standard

### Round 3 — `standard` (single agent; after Round 2)
- **Agent 3 — Workstream B: Closure** — IMPL-3 — files: none — complexity: S — reasoning: standard

### Round 4 — `standard` (single agent; after Round 3)
- **Agent 4 — Workstream C: Integration** — IMPL-4 — files: `CLAUDE.md` — complexity: S —
  reasoning: standard

### Round 5 (sequential) — Verification handoff
- Full gate block, then `/impl-verify` on this guide in a fresh session.

Every round is single-tier; no round keeps a mixed bundle, so no uplift line is owed. IMPL-3 is
`standard` rather than `economy` on merit: `economy` is barred for planning and verification cards,
and a closure card whose whole substance is a provenance gate is judgement work, not mechanical work —
the gate is the thing that makes it legal and an executor that treats it as bookkeeping produces the
self-satisfying DoD the card exists to avoid.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1 | 1 | IMPL-1 | M | high | none |
| 2 | 1 | IMPL-2 | M | standard | Round 1 |
| 3 | 1 | IMPL-3 | S | standard | Round 2 |
| 4 | 1 | IMPL-4 | S | standard | Round 3 |
| 5 | 1 sequential | verification handoff | S | standard | Round 4 |

## Concurrent guides

`docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md` (Guide A) runs against
the same tree. **The file sets are disjoint and the two may run concurrently** — the proof, the
evidence that the disjointness is real, and the three binding conditions are in Guide A's
`## Concurrent guides` section. The condition this guide owns: it does **not** write
`tests/fixtures/skill-behaviour/context-budget.json`, and if its `references/review-lifecycle.md`
addition would exceed `review`'s 2,801 B headroom it stops and reports.

## Handoff
- Source: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053.md`
- Scope: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053.md#IV-01`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053.md#IV-02`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721.md#IV-04`
- State: `planned`
- Evidence: `uncommitted; base cbe1808; four refs re-validated against that tree — two still apply, IV-04 discharged but unbound, …-2026.md#IV-01 no longer applies and is proposed for operator rejection rather than carded; baseline Ran 232 tests ... OK`
- Next: `/start-impl docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140.md`
