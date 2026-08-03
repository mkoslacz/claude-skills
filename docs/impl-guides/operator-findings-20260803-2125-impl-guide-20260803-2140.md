# Implementation Guide A — runtime adapter: tier resolution made correct and falsifiable

**Source report:** `docs/audits/operator-findings-20260803-2125.md` (OP-01..OP-04)

**Also cited:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441-verify-report-20260803-2106.md` (IV-01, IV-02), `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449-verify-report-20260803-2104.md` (IV-01, IV-02, IV-03)

**Generated:** 2026-08-03 21:40
**Severity filter:** `low` — every open ref in scope becomes a card; none excluded by severity.
**Toolkit version:** 5.8.0
**Base commit:** `cbe1808` — plus `docs/audits/operator-findings-20260803-2125.md`, which **must be committed before this guide is executed** (see *Precondition*).

## What this guide delivers

The runtime adapter's tier resolution becomes correct *and* falsifiable. Nine refs, one theme: every
rule the adapter states about resolving a card's tier is either wrong about where its inputs come
from, unreachable, misreadable, absent, duplicated, or unguarded — and the integrator's twelve probes
measured each of those claims rather than asserting them.

The headline measurement, reproduced this session: deleting the inherited-effort bullet, the
`start-impl` restatement, Step 1's launch-call enumeration, both `IMPL-32` effort rules, the
two-coordinate Step 2 table, or the single-tier exemption clause leaves the suite at
`Ran 232 tests … OK`. Six deletions, zero red tests. `grep -ci tier references/finding_guard.py` is
`0`, so the lifecycle guard is blind to all of it; the entire tier system rests on
`tests/test_lightweight_contract.py`, which pins the vocabulary and almost nothing else.

## Scope

| Ref | State at `cbe1808` | Card |
|---|---|---|
| `docs/audits/operator-findings-20260803-2125.md#OP-01` | open | IMPL-1 |
| `docs/audits/operator-findings-20260803-2125.md#OP-02` | open | IMPL-2 |
| `docs/audits/operator-findings-20260803-2125.md#OP-03` | open | IMPL-3 |
| `docs/audits/operator-findings-20260803-2125.md#OP-04` | open | IMPL-4 |
| `…-1449-verify-report-20260803-2104.md#IV-01` | unplanned | IMPL-5 |
| `…-1441-verify-report-20260803-2106.md#IV-01` | unplanned | IMPL-6 |
| `…-1449-verify-report-20260803-2104.md#IV-02` | unplanned | IMPL-6 |
| `…-1441-verify-report-20260803-2106.md#IV-02` | unplanned | IMPL-7 |
| `…-1449-verify-report-20260803-2104.md#IV-03` | unplanned | IMPL-8 |

All nine were re-validated against `cbe1808` before this guide was written; eight measured
`still_applies: yes`, none obsolete. The ninth, `…-2026.md#IV-01`, measured `no` and belongs to
Guide B as a closure, not to this one.

**IMPL-6 cites two refs on purpose.** `…-2106.md#IV-01` and `…-2104.md#IV-02` share a *symptom* — a
rule nothing can fail on — and a symptom is not an invariant. Keying one guard on the symptom yields
a phrase checklist over whatever text happens to be there, which is the exact shape `CLAUDE.md`
forbids. Decomposed, the two findings carry three invariants and the boundary cuts through both, so
splitting them by report would make each round's probe matrix ambiguous about the other's coverage.

## Precondition

`docs/audits/operator-findings-20260803-2125.md` is untracked at `cbe1808`. Commit it before naming
this guide's base, or OP-01..OP-04's derivation rests on an uncommitted artifact and
`finding_guard.py check --base HEAD` cannot see the source rows.

## Boundary

Binding, from the source report's `## Boundary`:

- **No new reasoning tier.** The vocabulary stays `high | standard | economy`
  (`references/runtime-execution.md:32`, pinned at `tests/test_lightweight_contract.py:785`, `:800`,
  and by `TIER_WORDS` at `:265`). A fourth value reddens three assertions by design.
- **No third home for the model-selection rule.** `:102-111` owns it. Cards add a prohibition and a
  reason *to that list*; they do not restate it elsewhere.
- **No change to the calibration table's combinations or prices.**
- **`Workflow` is not made mandatory.** IMPL-2 makes it reachable and makes its absence a stated cost.
- **Neither this guide nor Guide B writes `CHANGELOG.md` or `version.txt`.** One
  `chore: bump [post-impl]` commit after both land.
- **`CLAUDE.md` belongs to Guide B during the rounds.** This guide's Gotchas/Conventions writes defer
  into the shared post-impl commit.

---

## Workstream A — The adapter's four operator corrections

### IMPL-1: The orchestrator's own effort is a live value, never a config read

**Source:** `docs/audits/operator-findings-20260803-2125.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — Adapter corrections
**Reasoning tier:** high

#### Context

`references/runtime-execution.md:62-68` says "the orchestrator picks that session's effort" and never
says where the live value comes from. Measured absence: `grep -nE 'settings\.json|live value|running
at' references/runtime-execution.md` returns nothing.

The 2009 round read `~/.claude/settings.json` → `"effortLevel": "high"` and reported every one of
nine agents at effort `high`. The operator always runs `/start-impl` at Opus 5 / `max`. The file was
a stale proxy: every tier claim in that report is wrong by at least one notch, and the error is
invisible because the report is internally consistent. This is the load-bearing correction — OP-03's
model substitution followed *from* the false effort reading.

#### What to do

1. In the inherited-effort bullet, state that the session's effort is a **live** value: the
   orchestrator reports the effort it is actually running at.
2. Name the inadmissible source explicitly: a configuration file — `~/.claude/settings.json` and its
   equivalents — records a default, not the value in force. It is the measured wrong answer, not a
   hypothetical one, so name it rather than gesturing at "stale sources".
3. State the fallback: where the orchestrator cannot observe its own effort directly, it **asks the
   operator** before launching. Do not invent a detection capability this repository cannot verify —
   `:75-76` already carries that rule and this is its case.
4. Keep the bullet's existing content intact; this is an addition of provenance, not a rewrite.

#### Scope
- Files: `references/runtime-execution.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The bullet states the effort is the value the session is running at, not a configured default
- [ ] `~/.claude/settings.json` is named as an inadmissible source, with one clause on why (measured:
      it read `high` while the session ran at `max`)
- [ ] The ask-the-operator fallback is stated and cites `:75-76` rather than restating it
- [ ] `grep -nE 'settings\.json' references/runtime-execution.md` returns a match — this is the
      finding's own expected effect and its value at emission was "no match"
- [ ] IMPL-6's invariant P covers this bullet; confirm the two land consistently
- [ ] Full Python suite green; `ruff format --check .` and `ruff check .` green

#### Edge cases
- A runtime whose session effort genuinely is a file setting: the rule is *observe the live value*,
  and where the live value provably equals the file the orchestrator may say so — what is forbidden
  is inferring the live value from the file without checking.
- Do not add a per-runtime table row for this; it is one rule for every runtime.

#### Test scenarios
- **Unit:** covered by IMPL-6's invariant P (`test_the_inherited_effort_is_a_resolution_the_orchestrator_owns`).
- **Integration:** full suite; no family exceeds its ceiling.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-6

---

### IMPL-2: Name the `Workflow` launch call and the opt-in it costs

**Source:** `docs/audits/operator-findings-20260803-2125.md#OP-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — Adapter corrections
**Reasoning tier:** high

#### Context

`grep -c Workflow references/runtime-execution.md start-impl/SKILL.md` → **`0` and `0`**. The one
launch call that carries a per-agent `effort` alongside per-agent `model` has never been named, so no
orchestrator has ever weighed it. Every round to date collapsed to `Agent` and lost the effort
coordinate — and the reports said so, honestly, and nothing changed, because the alternative was
invisible.

The gate is real and is not cost: `Workflow` requires an explicit per-turn user opt-in to multi-agent
orchestration, which a skill cannot grant itself. Step 1 already anticipates exactly this shape —
"a finer one may charge for the control it adds — an explicit user opt-in … a cost to state and
weigh, never to avoid silently" (`:17-19`) — it simply never named the call the sentence describes.

The operator has now settled the policy: **use it when the turn already carries the opt-in; ask for
the opt-in when the plan spans more than one tier; a single-tier round asks for nothing.**

#### What to do

1. In Step 1's enumeration, name `Workflow` alongside `Agent` with their actual parameter sets:
   `Agent` — per-agent `model`, workspace isolation, **no** `effort`; `Workflow` — per-agent `model`
   **and** `effort`, plus deterministic orchestration, gated on an explicit user opt-in.
2. Add the selection rule, in Step 2 where effort resolution lives, not in Step 1:
   - the turn carries the opt-in → use `Workflow` and resolve effort per card;
   - no opt-in and the plan spans **more than one tier** → **stop and ask**, naming exactly which
     cards resolve off-table without it;
   - no opt-in and the round is single-tier → proceed on `Agent`; nothing is lost, so nothing is
     asked. This clause is what stops the rule becoming a launch-time toll.
3. Mirror the operator's action in `start-impl/SKILL.md` as a **citation**, not a restatement —
   IMPL-5 is removing the last such restatement from that file and this card must not add one back.
4. State that the opt-in is per turn and cannot be carried over from a previous round.

#### Scope
- Files: `references/runtime-execution.md`, `start-impl/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `grep -c Workflow references/runtime-execution.md` ≥ 1 — value at emission was `0`
- [ ] Both calls are named with their real parameter sets, including that `Agent` has no `effort`
- [ ] The three-branch rule is stated once, in Step 2, and the single-tier branch explicitly asks for
      nothing
- [ ] `start-impl/SKILL.md` cites the rule and does not restate it — `grep -c "more than one tier"
      start-impl/SKILL.md` is `0` while the adapter's is ≥ 1
- [ ] IMPL-6's invariant C covers the enumeration; confirm the two land consistently
- [ ] Full suite green; ruff green

#### Edge cases
- A runtime exposing neither call, or only one: Step 1 already says one call "answers all of this in
  a line". Do not make the enumeration a required table.
- The opt-in wording is host-specific and will drift. Describe the *shape* ("an explicit user opt-in
  to multi-agent orchestration"), not the literal trigger word — a pinned trigger word is a guard
  that rots.

#### Test scenarios
- **Unit:** IMPL-6's invariant C (`test_step_one_detects_a_tier_lever_per_launch_call`).
- **Integration:** full suite; payload budget; delivery family under its 71,000 B ceiling.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-5 (shares `start-impl/SKILL.md`), IMPL-6

---

### IMPL-3: An off-table effort licenses no model substitution

**Source:** `docs/audits/operator-findings-20260803-2125.md#OP-03`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — Adapter corrections
**Reasoning tier:** high

#### Context

The within-row default (`:102-111`) and the collapse rule (`:112-114`) are both correct and both say
the first-listed model wins absent a named escalation reason. The inherited-effort bullet defeats
them in practice: by framing an inherited effort as leaving a card "one coordinate below its
calibrated combination", it invites the reader to restore the combination by swapping the **model**.

That is precisely what happened. The 2009 round reasoned that at effort `high`, `Opus 5 at xhigh` is
off-table while `Fable 5 at xhigh/high` is on-table, and chose Fable 5 for four `high` cards. The
operator corrected it mid-round. The two passages are 45 lines apart and the reader met the wrong one
first.

#### What to do

1. At the point of the on-table framing (`:62-68`), state the prohibition in one sentence: an effort
   the call cannot carry stays missing and is **recorded**; it never licenses substituting a
   different model to restore an on-table pair. Step 2's within-row default still governs the model
   half.
2. Cite `:102-114` rather than restating either rule. One sentence where the misreading occurs.
3. Do not weaken or re-rank the calibration table. `Fable 5` remains a legitimate escalation for the
   four named reasons already listed — and IMPL-4 adds a fifth. What is forbidden is reaching it
   *by arithmetic about effort* instead of by a named reason.

#### Scope
- Files: `references/runtime-execution.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The inherited-effort bullet carries the prohibition, in one sentence, citing `:102-114`
- [ ] The sentence names the failure it prevents concretely enough that a reader recognises it —
      restoring a calibrated pair by changing the model half
- [ ] No text is added to `:102-111`; the within-row rule keeps exactly one home
- [ ] IMPL-6's invariant P asserts the prohibition; confirm
- [ ] Full suite green; ruff green

#### Edge cases
- The `economy` row's Haiku 4.5 "no `effort` parameter; sending one errors" case is genuinely a model
  property, not a substitution — the existing carve-out at `:67-68` covers it and must survive.
- Do not phrase the prohibition as "never use Fable 5"; that contradicts the escalation clause IMPL-4
  is extending.

#### Test scenarios
- **Unit:** IMPL-6's invariant P.
- **Integration:** full suite.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-6

---

### IMPL-4: A card that fails is re-attempted one step up

**Source:** `docs/audits/operator-findings-20260803-2125.md#OP-04`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — Adapter corrections
**Reasoning tier:** high

#### Context

Nothing in the repository says what to do when a card **fails** at its tier. Measured:
`grep -rniE 'fail(ed|s)? .*(retry|re-?attempt|escalat)|next attempt'` over `references/` and every
`SKILL.md` returns no rule — the two hits are a memory-schema example and a conversion-review payment
checklist item. What the repository does say is terminal: `start-impl/SKILL.md:212` — "Card is
impossible … mark ❌, explain why, move on"; the outcome vocabulary at `:324` and
`references/review-lifecycle.md:49` carries `failed` with no second attempt behind it.

The machinery already exists and is unused for this. `:102-111` permits `Fable 5 xhigh/high` over
`Opus 5 xhigh` for four enumerated named reasons — a card that creates a depended-on pattern,
redesigns a guard or lifecycle contract, resolves design ambiguity, or adversarially verifies
`high`-tier work. **"A prior attempt at this tier failed" is not among them**, though it is the
strongest available evidence that a card is harder than its tier assumed.

The operator's instruction, stated precisely: no new tier — `high` escalates *within its row*, from
Opus 5 to Fable 5, on a named argument, and a failed attempt is exactly such an argument.

#### What to do

1. Add the fifth named reason to the list at `:105-107`: a prior attempt at this tier produced a
   `failed` outcome. Keep the list's existing register — each entry is a condition, not a
   justification essay.
2. State the ladder once, in Step 2: a card that fails is re-attempted **one step up** — the next
   tier while one exists (`economy` → `standard` → `high`), and at `high`, the within-row
   alternative (`Opus 5` → `Fable 5`). Say explicitly that the ladder does not run past the table:
   the card vocabulary is unchanged.
3. State what the implementation report records: the failed attempt, the step taken, and that the
   failure was the escalation reason — the report already has a "Reasoning tier applied" field and a
   "Failed / skipped cards" section; this is one sentence in the former, not a new field.
4. Bound it. The ladder is **one step per card per round**, not a retry loop: a card that fails at
   the top of its ladder is `failed` and is reported, exactly as today. Without this bound the rule
   is an unbounded retry, which is the class `CLAUDE.md` warns about for loops and retries.
5. In `start-impl/SKILL.md`, replace the terminal reading at `:212` with the escalation path plus a
   citation. Keep "card is impossible" terminal — an impossible card is not a hard card, and
   conflating them turns the ladder into busywork.

#### Scope
- Files: `references/runtime-execution.md`, `start-impl/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The failed attempt appears among the named escalation reasons at `:102-111`
- [ ] The ladder is stated once, names `economy → standard → high` and `Opus 5 → Fable 5` at the top,
      and says explicitly that no fourth tier exists
- [ ] The one-step-per-round bound is stated; a card that fails at the top of its ladder stays `failed`
- [ ] `start-impl/SKILL.md:212`'s terminal path distinguishes *impossible* from *failed*, and cites
      rather than restates
- [ ] `grep -rniE 'prior attempt .*failed|re-attempted one step' references/runtime-execution.md`
      matches — value at emission was no match anywhere in the repository
- [ ] `TIER_WORDS` in `tests/test_lightweight_contract.py:265` is unchanged and
      `tests/test_lightweight_contract.py:785` still passes — the vocabulary did not grow
- [ ] Full suite green; ruff green

#### Edge cases
- A card that fails at `economy`: the ladder's first step is `standard`, not straight to `high`.
- A verification card: `references/runtime-execution.md:53-54` already floors it above `economy`, so
  its ladder starts one rung up. Do not restate that rule here — cite it.
- A failure caused by a wrong plan rather than a hard card (missing dependency, wrong file path):
  escalating the model does not fix a plan defect. Say that the ladder addresses *difficulty*, and
  a plan defect goes back to the guide.

#### Test scenarios
- **Unit:** IMPL-6's invariant P covers the recording obligation; add one assertion that the
  escalation-reason list names a failed prior attempt.
- **Integration:** full suite; `tests/test_lightweight_contract.py` in full, including the
  vocabulary and template assertions the boundary protects.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-6

---

## Workstream B — One home per rule

### IMPL-5: `start-impl` cites the effort rule instead of restating it

**Source:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449-verify-report-20260803-2104.md#IV-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — One home per rule
**Reasoning tier:** high

#### Context

`start-impl/SKILL.md:66-72` (658 B) restates **three** adapter rules in full — per-agent effort,
inherited effort, and the session-wide check — with no citation between them. The copies have already
diverged: the adapter exempts a single-tier round ("a single-tier round needs no check", `:70`),
`start-impl`'s copy does not. `grep -ln "can express every tier in the round"` → 2 files;
`grep -ln "single-tier round needs no check"` → 1.

The same round handled the identical shape the opposite way: `IMPL-30` replaced the `max()`
restatement with a Step-2 citation and added `test_the_uplift_rule_has_exactly_one_home`, which the
integrator proved two-sided (a planted second home reddens it; rewording the only home reddens it).
That test is the pattern; this card copies it.

Owner is `references/runtime-execution.md` — it is the runtime adapter, it already declares "This is
the only home of that rule; planner and executor cite it" (`:57-58`), and `impl-verify` already cites
it. `impl-guide/SKILL.md` has zero `effort` mentions, so unlike `max()` this rule is one statement
plus **one** citation.

#### What to do

1. Replace `:66-72` with the orchestrator's *action* plus a scoped citation, mirroring `:82-83`. One
   contiguous sentence, e.g. "**State your own resolved model and effort before launching**, beside
   the runtime and the workspace mode, and run the pre-launch session-wide-effort check per
   `references/runtime-execution.md` Step 2."
2. Do not restate per-agent effort, inherited effort, the record-by-name clause, or the check's
   content. The adapter needs no edit for this card — it is already complete.
3. Add `test_the_effort_rule_has_exactly_one_home` to `tests/test_lightweight_contract.py`, copied
   from `test_the_uplift_rule_has_exactly_one_home`: derive the file set from
   `tracked_markdown_records()`, never a literal list, and use `assertEqual` so it is two-sided.
4. Normalize whitespace with `" ".join(text.split())` before matching. IMPL-7 exists because a
   sibling assertion did not; do not reproduce that defect prospectively.

#### Scope
- Files: `start-impl/SKILL.md`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: shares `start-impl/SKILL.md` with IMPL-2 and IMPL-4 — land after both

#### Definition of Done
- [ ] `start-impl/SKILL.md` states the action and cites; it restates none of the three rules
- [ ] `grep -c "single-tier round needs no check" start-impl/SKILL.md` is `0` and the adapter's is `1`
- [ ] `test_the_effort_rule_has_exactly_one_home` exists, derives its file set from disk, and uses
      `assertEqual`
- [ ] **Two-sided revert probe, executed by the integrator and recorded with its exact reddened set:**
      planting the rule's wording in a second tracked file reddens it, **and** rewording the only home
      reddens it. A guard red on one side only covers half the invariant
- [ ] Net byte delta on `start-impl/SKILL.md` recorded; the family gate is `assertLessEqual`
      (`tests/test_skill_behaviour.py:735`) so a decrease reddens nothing and needs no re-record
- [ ] Full suite green; ruff green

#### Edge cases
- The inherited-effort rule legitimately has two *touchpoints* — the adapter states it, `start-impl`
  acts on it. The invariant is one **statement** of the rule, not one mention of the topic; a guard
  keyed on the topic would assert something false.
- `references/runtime-execution.md` and `start-impl/SKILL.md` are both on the delivery family's
  mandatory path, so this card's deletion and IMPL-2's addition partly cancel. Measure, do not assume.

#### Test scenarios
- **Unit:** the new one-home test; the existing `test_the_uplift_rule_has_exactly_one_home` unchanged.
- **Integration:** the two-sided probe over the full suite, restored afterwards.

#### Dependencies
- Blocked by: IMPL-2, IMPL-4
- Blocks: IMPL-6

---

## Workstream C — Guards over the adapter's tier rules

### IMPL-6: Three invariants that make the adapter's tier rules falsifiable

**Source:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441-verify-report-20260803-2106.md#IV-01`
**Source:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449-verify-report-20260803-2104.md#IV-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — Guards
**Reasoning tier:** high

#### Context

This is the round's hardest card and the reason Workstream C exists. Nine deletions across the two
findings were measured at 0 of 232 reddened. The rules ship, and nothing holds them down.

The trap is right here. Both findings present as "a rule nothing can fail on", and a guard keyed on
that symptom is a phrase checklist over whatever text happens to be there — the shape `CLAUDE.md`
forbids and this repository has shipped four times. Decomposed, there are **three** invariants, and
the boundary cuts through both findings rather than between them:

- **S — symmetry.** A tier is two coordinates and both resolve at the same granularity, per card.
  Mechanically derivable: iterate the runtime labels, take each runtime's row in Step 2's table, and
  require it to name a model, an effort, and `per-agent`. Add a fourth runtime, or drop the effort
  half from one row, and it reddens with no test edit.
- **P — provenance.** The effort coordinate always ends with a named value and a named origin; where
  it cannot resolve per card that is a stated decision with a stated outcome; the report records both
  coordinates and which was inherited. Covers IMPL-1, IMPL-3, IMPL-4 and the `start-impl` record field.
- **C — call selection.** Every sub-agent launch call is enumerated and the choice of call is itself a
  tier lever. Covers IMPL-2.

#### What to do

1. Add the three invariants as assertions in `tests/test_lightweight_contract.py`, scoped with the
   helpers already in that file (`section_body`, `markdown_blocks`, `TEMPLATE_MARKERS`) so the anchor
   is the artifact's own structure, not a line number.
2. **Normalize every needle** with `" ".join(text.split())`. This is not style: IMPL-7 exists because
   one sibling assertion skipped it and ended up pinning a line break.
3. Make **S** structural rather than textual wherever possible — iterate the runtime rows and assert
   the three required elements. A structural assertion is the one that survives an editorial pass.
4. For **C**, include the two-sided half: assert the retired singular framing (`**The agent API.**`)
   is *absent*, not only that the new wording is present. A one-sided presence check passes on a file
   that carries both.
5. Do **not** apply the "exactly one home" shape to the inherited-effort rule. It legitimately has two
   touchpoints (the adapter states it, `start-impl` acts on it), so that invariant is false here —
   IMPL-5 owns the one-home guard for the rule that genuinely has one.
6. Update the module docstring's numbered property list in the register the existing entries use.

#### Scope
- Files: `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: asserts text that IMPL-1..IMPL-5 land — must run after all of them

#### Definition of Done
- [ ] Invariants S, P and C each have at least one assertion; S is structural (derived by iterating
      the runtime rows), not a fixed phrase list
- [ ] Every new needle is whitespace-normalized
- [ ] **Revert probes, executed by the integrator and each recorded with its exact reddened set.**
      Re-run the nine deletions the verifiers specified — the inherited-effort bullet, the
      `start-impl` paragraph, Step 1 item 1, the launch-call record line, both effort rules, the
      Step 2 table, the single-tier clause, and the new prohibition. **Each must now redden at least
      one named test.** Any deletion still measuring 0 of 232 is an uncovered rule and must be
      reported, not rounded away
- [ ] C's two-sidedness proven: a file carrying both the new and the retired framing reddens it
- [ ] The module docstring lists the new property
- [ ] Full suite green; ruff and mypy green

#### Edge cases
- The suite must stay green *after* IMPL-1..5 land and red *before* them. If a probe reddens for a
  reason unrelated to its rule, say so — a guard that fails for the wrong reason is not evidence.
- Do not pin prose verbatim beyond the minimum needed to identify the rule. Pinning sentences blocks
  legitimate editing and proves nothing about content.
- The `economy`-row carve-out for a model that rejects `effort` must not make invariant S red; S is
  about the table's runtime rows, not the calibration rows.

#### Test scenarios
- **Unit:** S, P and C against the shipped adapter; C's absence half against a probe document.
- **Integration:** the nine-deletion probe matrix over the full suite, restored between each.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5
- Blocks: IMPL-9

---

### IMPL-7: The verification-tier assertion must pin the rule, not its line break

**Source:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441-verify-report-20260803-2106.md#IV-02`
**Severity/Priority:** 💡 low
**Workstream:** C — Guards
**Reasoning tier:** standard

#### Context

`test_the_adapter_states_the_verification_tier_floor` (`tests/test_lightweight_contract.py:811-819`)
matches raw, unnormalized text, so it pins the sentence's physical line break. Integrator probes F
and G both reddened exactly that one test: F deleted the rule, G merely re-wrapped it with **every
word intact**. A guard that cannot tell those two apart is measuring layout.

The cost is visible in the artifact: `references/runtime-execution.md:53-54` carries an in-band
instruction — "(`impl-verify/SKILL.md` cites this line; keep the sentence unbroken.)" — on the
delivery family's mandatory path, purely to serve a test detail. A sibling assertion about 100 lines
later already normalizes whitespace, so the fix is to match the neighbour.

#### What to do

1. Normalize before matching, mirroring the sibling: `" ".join(reference.split())`. Keep the needle
   text byte-identical so the assertion's subject does not change.
2. Delete the in-band clause from `references/runtime-execution.md:53-54` and re-wrap the bullet to
   the file's prose margin.
3. Change nothing else about the test's identity — it remains the single guard for the rule.

#### Scope
- Files: `tests/test_lightweight_contract.py`, `references/runtime-execution.md`
- New files: none
- Dependencies: touches the same two files as IMPL-6 and IMPL-8 — one agent, in order

#### Definition of Done
- [ ] The assertion normalizes whitespace and its needle text is byte-identical to today's
- [ ] The in-band "keep the sentence unbroken" clause is gone from `references/runtime-execution.md`
- [ ] **Two-sided probe, executed by the integrator and recorded:** re-wrapping the bullet without
      changing a word must now leave the suite **green**, and deleting the bullet must still redden
      exactly `test_the_adapter_states_the_verification_tier_floor`. Both halves are required — the
      first alone proves nothing, the second alone is what already worked
- [ ] Suite stays at its post-IMPL-6 count; no new test added
- [ ] `impl-verify/SKILL.md`'s citing line still resolves
- [ ] Full suite green; ruff green

#### Edge cases
- Byte delta is negative on the delivery family's mandatory path; no re-record needed, but state it.
- Do not normalize the *whole* file into one string for other assertions in passing; change only this
  one, or the diff hides which assertion the probe is proving.

#### Test scenarios
- **Unit:** the normalized assertion against the re-wrapped bullet.
- **Integration:** the two-sided probe over the full suite.

#### Dependencies
- Blocked by: IMPL-6
- Blocks: IMPL-9

---

### IMPL-8: The verification tier becomes readable from the two artifacts

**Source:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449-verify-report-20260803-2104.md#IV-03`
**Severity/Priority:** 💡 low
**Workstream:** C — Guards
**Reasoning tier:** standard

#### Context

`IMPL-32` made a tier two coordinates, which turns the verification-tier floor into a two-coordinate
comparison. `impl-verify/SKILL.md`'s report template has no field for either — `grep -c "Reasoning
tier" impl-verify/SKILL.md` → **0** — so the floor survives only as prose self-assertion by whoever
wrote the verification. That is the exact failure the second row of
`docs/audits/operator-findings-20260803-1435.md` measured — a citation implying an authority the
cited text does not carry.

The finding's own recommendation is incomplete in one place, and the card must close the gap: the
adapter's list is headed `## What the implementation report must record` (`:200`) and says nothing
about a verification report. Citing it from `impl-verify` without widening it produces a dangling
attribution — a citation implying an authority the cited file does not carry.

#### What to do

1. Add one bullet to `impl-verify/SKILL.md`'s `## Verification moment` block, after
   `- **Toolkit version:**`, using the **exact label** `**Reasoning tier applied:**` that
   `start-impl`'s implementation-report template already uses. An identical label across the two
   templates makes the floor comparison a single cross-artifact grep.
2. The field records this verification's own tier, the model and effort it resolved to (both named,
   never "inherited" alone), whether that effort was per-agent or session-inherited, **and** the
   implementing tier read from the implementation report — so the floor is checkable from the two
   artifacts rather than asserted.
3. **Cite, do not restate.** The body of what to record stays in the adapter; the template names the
   field and cites. IMPL-5 penalizes a second full home of an adapter rule and this must not become one.
4. Widen the adapter's heading at `:200` to cover both report kinds, and add the verification-specific
   line to its list. This is what makes the citation resolve.

#### Scope
- Files: `impl-verify/SKILL.md`, `references/runtime-execution.md`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: shares two files with IMPL-6 and IMPL-7

#### Definition of Done
- [ ] `grep -c "Reasoning tier applied" impl-verify/SKILL.md` ≥ 1 — value at emission was `0`
- [ ] The label is byte-identical to `start-impl`'s, verified by grep across both files
- [ ] The adapter's record heading covers a verification report and its list names the verification
      line; the citation from `impl-verify` resolves to text that exists
- [ ] One assertion pins the cross-artifact label match, derived from both templates rather than from
      a literal string in the test
- [ ] **Revert probe, executed and recorded:** removing the field from `impl-verify/SKILL.md` reddens
      the new assertion by name
- [ ] `impl-verify/SKILL.md` byte delta recorded; delivery family still under 71,000 B
- [ ] Full suite green; ruff green

#### Edge cases
- `impl-verify` also carries the `## Expected effects` obligation added at 5.8.0; do not disturb the
  template's existing sections while inserting.
- A verification whose implementing tier cannot be read (no implementation report, or the report
  omits it): the field records `not stated`, which is an abstention. Do not make an unreadable tier
  a failure — the repository already distinguishes `not checked` from a contradiction.

#### Test scenarios
- **Unit:** the cross-artifact label assertion; the removal probe.
- **Integration:** full suite; payload budget; context-budget ceilings.

#### Dependencies
- Blocked by: IMPL-6, IMPL-7
- Blocks: IMPL-9

---

## Workstream D — Integration

### IMPL-9: Round integration

**Source:** `docs/audits/operator-findings-20260803-2125.md#OP-01`
**Severity/Priority:** 💡 low
**Workstream:** D — Integration
**Reasoning tier:** standard

#### Context

Three of this guide's files sit on the delivery family's mandatory path
(`references/runtime-execution.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`), and the round both
adds and removes bytes there. `CLAUDE.md` schedules a **single** re-record after every `SKILL.md`
edit has landed.

Measured headroom at `cbe1808`: delivery 65,983 B against 71,000 B — 5,017 B. This guide's net delta
is expected in the low hundreds of bytes and may well be negative (IMPL-5 removes ~450 B, IMPL-7
removes the in-band clause), but it must be measured, not assumed.

#### What to do

1. Re-measure every family's maximum with the suite's own `invocation_bytes()` classifier. Never a
   hand estimate.
2. Re-record `tests/fixtures/skill-behaviour/context-budget.json` **only if a figure moved**, and
   extend the moved family's rationale with what changed. Raise no ceiling without a measured breach
   and the recorded `headroom_rule`.
3. Run the full gate block from `CLAUDE.md`, nothing skipped. State the Node block's status either
   way — nothing under `design-prototype/` changes in this round.
4. Confirm the boundary held: `TARGET_EXEMPTIONS` unchanged, tier vocabulary still three values,
   `CHANGELOG.md` and `version.txt` untouched.
5. Execute every probe this guide's cards specified, serially, restoring between each, and record the
   exact reddened set for every one. **The probe belongs to the integrator**, not to the card's author.

#### Scope
- Files: `tests/fixtures/skill-behaviour/context-budget.json`
- New files: none
- Dependencies: every other card

#### Definition of Done
- [ ] All five family maxima re-measured live; `context-budget.json` re-recorded exactly once, or
      left untouched with the measurement recorded showing nothing moved
- [ ] No ceiling raised without a measured breach and a written reason
- [ ] `python3 tools/skill_payload_budget.py` exits 0, no `over-target`, no new exemption
- [ ] `python3 references/finding_guard.py check --root . --base HEAD` passes
- [ ] `CHANGELOG.md` and `version.txt` are untouched by this round
- [ ] Every card's probes executed by the integrator with their exact reddened sets recorded; any
      probe that failed to match its prediction reported rather than rounded
- [ ] Full gate block green; Node block status stated

#### Edge cases
- Guide B runs concurrently and also grows a mandatory path (~400 B on
  `references/review-lifecycle.md`). The binding family for *that* file is `review` at 2,801 B, not
  delivery. Re-measure after both land if they land close together, and say which tree was measured.
- A negative net delta still warrants the re-record if `measured_max_bytes` moved; a stale recorded
  maximum reddens nothing today, which is exactly why it drifts.

#### Test scenarios
- **Unit:** `ContextCostTests`, `tests/test_skill_payload_budget.py`, `tests/test_lightweight_contract.py`.
- **Integration:** the complete gate block, in order, from a clean tree.

#### Dependencies
- Blocked by: IMPL-1..IMPL-8
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Failure-escalation ladder — a `failed` outcome is a named escalation reason and buys one step up, once | IMPL-4 | `references/runtime-execution.md` | `start-impl` |
| Launch-call selection rule with a stop-and-ask branch bounded to multi-tier rounds | IMPL-2 | `references/runtime-execution.md` | `start-impl` |
| Structural invariant assertion — iterate the artifact's own rows rather than pin phrases | IMPL-6 | `tests/test_lightweight_contract.py` | future adapter guards |
| Cross-artifact label match — one identical field label in two templates makes a contract greppable | IMPL-8 | `impl-verify/SKILL.md`, `start-impl/SKILL.md` | the verification-tier floor |

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
**Worktree isolation is not used** — a `core.symlinks=false` checkout materializes every
`{skill}/references` symlink as a 13-byte file and reddens the symlink contract 19 times.

**This guide is inherently sequential, and that is a property of the work, not a planning failure.**
Five of nine cards write `references/runtime-execution.md` and three write `start-impl/SKILL.md`.
File ownership is the only conflict control available here, so no two cards in those sets can run
concurrently regardless of which launch call is used. Note the honest consequence for IMPL-2's own
subject: even with `Workflow` available and its opt-in granted, this round gains **effort precision**,
not parallelism.

### Round 1 — `high` (single agent)
- **Agent 1 — Workstream A: Adapter corrections** — IMPL-1, IMPL-2, IMPL-3, IMPL-4 (in that order) —
  files: `references/runtime-execution.md`, `start-impl/SKILL.md` — complexity: L — reasoning: high

### Round 2 — `high` (single agent; after Round 1)
- **Agent 2 — Workstream B: One home per rule** — IMPL-5 — files: `start-impl/SKILL.md`,
  `tests/test_lightweight_contract.py` — complexity: M — reasoning: high

### Round 3 — `high` (single agent; after Round 2)
- **Agent 3 — Workstream C: Guards** — IMPL-6 — files: `tests/test_lightweight_contract.py` —
  complexity: L — reasoning: high

### Round 4 — `standard` (single agent; after Round 3)
- **Agent 4 — Workstream C: Guards** — IMPL-7, IMPL-8 (in that order) — files:
  `tests/test_lightweight_contract.py`, `references/runtime-execution.md`, `impl-verify/SKILL.md` —
  complexity: M — reasoning: standard

### Round 5 — `standard` (single agent; after Round 4)
- **Agent 5 — Workstream D: Integration** — IMPL-9 — files:
  `tests/fixtures/skill-behaviour/context-budget.json` — complexity: M — reasoning: standard

### Round 6 (sequential) — Verification handoff
- Full gate block, then `/impl-verify` on this guide in a fresh session.

Every round is single-tier; no round keeps a mixed bundle, so no uplift line is owed.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1 | 1 | IMPL-1..4 | L | high | none |
| 2 | 1 | IMPL-5 | M | high | Round 1 |
| 3 | 1 | IMPL-6 | L | high | Round 2 |
| 4 | 1 | IMPL-7, IMPL-8 | M | standard | Round 3 |
| 5 | 1 | IMPL-9 | M | standard | Round 4 |
| 6 | 1 sequential | verification handoff | S | standard | Round 5 |

## Concurrent guides

`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140.md`
(Guide B) runs against the same tree. **The two file sets are disjoint and the guides may run
concurrently**, proven:

| Guide A owns | Guide B owns |
|---|---|
| `references/runtime-execution.md` | `references/review-lifecycle.md` |
| `start-impl/SKILL.md` | `references/finding_guard.py` |
| `impl-verify/SKILL.md` | `tests/test_finding_guard.py` |
| `tests/test_lightweight_contract.py` | `CLAUDE.md` |
| `tests/fixtures/skill-behaviour/context-budget.json` | |

Intersection: **empty**. Evidence that the disjointness is real and not merely nominal:
`grep -ci tier references/finding_guard.py` → `0`, so the lifecycle guard is blind to everything this
guide changes; and `tests/test_lightweight_contract.py` reads `references/review-lifecycle.md` at
exactly one place (`:444-445`, asserting `## Mandatory lossless check` and `stores no graph`) —
neither string is in Guide B's edit range.

Three conditions on concurrency, all binding:
1. Neither guide writes `CHANGELOG.md` or `version.txt`; one `chore: bump [post-impl]` commit after
   both land.
2. This guide's post-round `CLAUDE.md` writes defer into that same post-impl commit — Guide B owns
   `CLAUDE.md` during the rounds.
3. Guide B does not write `context-budget.json`; if its ~400 B addition would exceed `review`'s
   2,801 B headroom it stops and reports rather than re-recording.

## Handoff
- Source: `docs/audits/operator-findings-20260803-2125.md`
- Scope: `docs/audits/operator-findings-20260803-2125.md#OP-01`, `docs/audits/operator-findings-20260803-2125.md#OP-02`, `docs/audits/operator-findings-20260803-2125.md#OP-03`, `docs/audits/operator-findings-20260803-2125.md#OP-04`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449-verify-report-20260803-2104.md#IV-01`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441-verify-report-20260803-2106.md#IV-01`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449-verify-report-20260803-2104.md#IV-02`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441-verify-report-20260803-2106.md#IV-02`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449-verify-report-20260803-2104.md#IV-03`
- State: `planned`
- Evidence: `uncommitted; base cbe1808; nine refs re-validated against that tree, eight measured still_applies=yes; baseline Ran 232 tests ... OK; twelve integrator probes recorded in the three source verify reports`
- Next: `/start-impl docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md`
