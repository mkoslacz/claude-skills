# Implementation Guide — addendum: the four tier-rule gaps found at launch

**Source reports:**
- `docs/audits/operator-findings-20260803-1440.md` (OP-01 effort as a lever, OP-02 per-call detection)
- `docs/audits/operator-findings-20260803-1435.md` (OP-01 start-impl's third `max()` home, OP-02 dangling verification-tier citation)

**Extends:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md`
**Generated:** 2026-08-03 14:41
**Severity filter:** `low` — all four findings become cards
**Toolkit version:** 5.6.0
**Base commit:** `1acf2c3`

## Why this is a separate file

All four findings surfaced while resolving the orchestrator's own tier for
`/start-impl docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md`, after that guide
was committed. A committed lifecycle artifact is immutable, so its `IMPL-25` Scope cannot be widened
in place and these cards cannot be appended to it. This addendum is the linked successor the
lifecycle prescribes, not a second attempt at the same scope: the 1430 guide's 27 cards stand
unchanged and every card here is new work.

**Execute both guides in one run.** Three of these four cards belong to the 1430 plan's existing
Workstream N (Round 3) and the fourth opens one new Round-2 workstream; the folded plan is at the
end of this file. Running the addendum separately afterwards would mean touching
`references/runtime-execution.md` in two rounds for no reason.

## What connects the four

`docs/audits/operator-findings-20260803-1413.md#OP-01` — already planned as `IMPL-25` in the 1430
guide — fixed the **model** half of tier resolution. Working out what to run the orchestrator at
exposed three more instances of the same shape, all of them silent:

| Gap | Half of the pick | Silent because |
|---|---|---|
| 1440#OP-01 | effort | the adapter calls a controllable lever a degradation, so nobody sets it |
| 1440#OP-02 | which call resolves the tier | the detection question is asked once per runtime, not per launch call |
| 1435#OP-01 | model | `start-impl` still instructs `max()` and records nothing |
| 1435#OP-02 | verification tier | the rule cites a file that does not contain it |

---

## Workstream N (extended) — Tier resolution across planner, adapter and executor

The 1430 guide's Workstream N already owns `impl-guide/SKILL.md`,
`references/runtime-execution.md` and `tests/test_lightweight_contract.py` for `IMPL-25`. These
three cards extend that ownership with `start-impl/SKILL.md`. Same agent, same round, same tier —
no bundle changes tier.

### IMPL-28: The orchestrating session's effort is a resolution decision

**Source:** `docs/audits/operator-findings-20260803-1440.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** N — Tier resolution
**Reasoning tier:** high

#### Context
`references/runtime-execution.md:84-88` says the effort half "degrades to the session's own setting
and is recorded as degradation". On the runtime this toolkit runs on, that session setting belongs
to the orchestrator, who picks it — so the adapter describes a lever as a loss, and consequently
nobody is told to pull it. The calibration table specifies **combinations**: `standard` is
"Sonnet 5 at `xhigh`", `high` is "Opus 5 at `xhigh`". An orchestrating session at a lower effort puts
every `standard` and `high` agent one coordinate below its calibrated pick while the implementation
report still lists compliant-looking models.

Measured: `…-impl-report-20260803-1330.md:14-16` records the degradation and never names the value
inherited — so the previous round has no record of the effort any agent ran at.

#### What to do
1. Reframe the inherited case in `references/runtime-execution.md` Step 2: when the launch call
   carries no effort parameter, the orchestrating session's own effort **becomes** the effort half
   for every agent it launches. State the consequence plainly — run the orchestrating session at the
   effort the strongest tier in the plan requires, or every agent at or above that tier resolves
   below its calibrated combination.
2. In `start-impl/SKILL.md`'s "Resolve the runtime first" block, require the orchestrator to state
   its own resolved model **and** effort before launching, beside the runtime and workspace mode.
3. Make the implementation report's `Reasoning tier applied` field record the effort each agent
   actually ran at, by name — never the word "inherited" on its own.

#### Scope
- Files: `references/runtime-execution.md`, `start-impl/SKILL.md`

#### Definition of Done
- [ ] The adapter no longer calls the inherited effort a degradation, and states the consequence of
      an under-set orchestrating session
- [ ] `start-impl` requires the orchestrating session's own model and effort to be stated pre-launch
- [ ] The impl-report template's tier field asks for a named effort value per agent
- [ ] The change survives the file's own constraint: no vendor tool or API name is introduced, and
      the "enumerate at run time" rule is not weakened into a carried list
- [ ] Payload budget green; the delivery family stays under its context ceiling

#### Edge cases
- A model that rejects `effort` (the table already names one) must not acquire an implied effort
  value from this rule — say that the inherited effort applies only where the model accepts one.
- A runtime whose launch call **does** take effort is unaffected; the reframing covers the inherited
  case only.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-29: Detect tier selectors per launch call, not per runtime

**Source:** `docs/audits/operator-findings-20260803-1440.md#OP-02`
**Severity/Priority:** 💡 low
**Workstream:** N — Tier resolution
**Reasoning tier:** high

#### Context
Step 1 (`references/runtime-execution.md:11-16`) asks whether "the agent API" accepts isolation and
a model-or-effort selector, and Step 2's table answers once per runtime. A session can expose more
than one sub-agent-launching call with different parameter sets — and this one does, the two calls
differing precisely in whether a per-agent effort parameter exists. The binary framing cannot say
that, so a round honestly records "no effort selector" while one exists on a call it did not use.
That is what the previous round recorded.

#### What to do
1. Change Step 1's granularity: enumerate **every call this session offers that launches a
   sub-agent**, and record which selectors each accepts, because the choice of call is itself a
   tier-resolution lever.
2. Where a second call would buy finer control at a cost — an explicit user opt-in, a different
   execution model, a different failure mode — that cost is the orchestrator's to state, not to
   avoid silently.
3. Keep the file free of tool and API names. The rule is "enumerate at run time"; this card extends
   that from values to calls.

#### Scope
- Files: `references/runtime-execution.md`

#### Definition of Done
- [ ] Step 1 asks the selector question per launch call and says why the choice of call matters
- [ ] Step 2's table still resolves a single tier unambiguously once a call is chosen
- [ ] No tool, API or vendor name appears anywhere in the file that did not before
- [ ] What the implementation report must record includes which call was used and why, when more
      than one was available
- [ ] Payload budget green

#### Edge cases
- A runtime with exactly one launch call must not be made to write a paragraph proving it — the
  rule needs a cheap answer for the common case.

#### Dependencies
- Blocked by: IMPL-28 (same file and section; land the reframing first)
- Blocks: nothing

---

### IMPL-30: Close the third home of the `max()` rule

**Source:** `docs/audits/operator-findings-20260803-1435.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** N — Tier resolution
**Reasoning tier:** high

#### Context
`start-impl/SKILL.md:71-72` instructs the orchestrator to launch each agent "at the resolved tier
(mixed cards take the highest; a card with no tier defaults to `high`)" — the silent uplift stated
as procedure, with nothing required in return. `IMPL-25` in the 1430 guide rewrites the rule in the
planner and the adapter but its Scope names only those two files, so without this card the
repository would end the round with a planner that forbids mixed bundles, an adapter that resolves
them, and an executor that still maxes them and records nothing.

#### What to do
1. Keep step 2 working for a mixed bundle a plan knowingly kept — that case is legitimate and
   `IMPL-25` defines it — but require the implementation report to name the uplifted cards and the
   round boundary the split would have cost, matching what `IMPL-25` puts in the adapter.
2. Point the step at the planner's rule rather than restating it, so a fourth home is not created.
   `start-impl/SKILL.md:295` already carries the `Reasoning tier applied` field for the record.

#### Scope
- Files: `start-impl/SKILL.md`

#### Definition of Done
- [ ] `start-impl` no longer presents `max()` as a free, unrecorded resolution
- [ ] The three homes agree: the planner forbids the bundle, the adapter resolves a kept one, the
      executor records it — with exactly one statement of the rule and two citations
- [ ] A grep for the `max()`/"take the highest" wording finds it in one place
- [ ] Payload budget green; the delivery family stays under its context ceiling

#### Edge cases
- A card with no tier still defaults to `high`; that half of the sentence is a different rule and
  stays.

#### Dependencies
- Blocked by: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-25` (same
  agent, same round — land the planner and adapter rule first, then cite it)
- Blocks: nothing

---

## Workstream Q — The adapter carries the rule it is cited for

### IMPL-31: Put the verification-tier rule where its citation points

**Source:** `docs/audits/operator-findings-20260803-1435.md#OP-02`
**Severity/Priority:** 💡 low
**Workstream:** Q — Citation authority
**Reasoning tier:** standard

#### Context
`impl-verify/SKILL.md:21-23` states "Verification runs at a reasoning tier at least as strong as the
tier the card was implemented at — never `economy`" and cites `references/runtime-execution.md` for
it. The adapter never states it: Step 2 maps the three tiers onto runtime options and says nothing
about verification. A repository-wide grep finds the rule only in `impl-verify/SKILL.md` and one
CHANGELOG line recording its arrival.

Measured consequence: `…-verify-report-20260803-1357.md:13-14` justifies its own tier by quoting
"the adapter's rule", paraphrased from a text the adapter does not contain. The reviewer trusted the
citation instead of the file, and the citation was hollow.

#### What to do
1. Add the rule to `references/runtime-execution.md` Step 2, beside the existing bullet that already
   says `economy` is never used for planning or verification cards — that is where it belongs.
2. Leave `impl-verify`'s sentence as the citing line. Do not duplicate the rule; the point of the
   card is one home with a citation that resolves.

#### Scope
- Files: `references/runtime-execution.md`

#### Definition of Done
- [ ] The adapter states the verification-tier rule once
- [ ] `impl-verify/SKILL.md` is unchanged and its citation now resolves to real text
- [ ] The rule appears in exactly one non-historical place — grep confirms
- [ ] Payload budget green

#### Edge cases
- Do not generalise this into a pointer-hygiene checker. One dangling attribution is an instance,
  not a class; the source finding says the same. A second measured instance is the trigger.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-28, IMPL-29, IMPL-30 (Round 3 edits the same file and must preserve this line)

---

## New Patterns This Guide Introduces

None. All four cards move or reframe rules inside files that already own them.

---

## Execution plan

This addendum does not stand up its own rounds. Its cards fold into the plan of
`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md`, which stays authoritative for
everything else — runtime detection, workspace mode, ownership discipline, and the tier-first
composition rule that plan already applies to itself.

### Folded into Round 2 (`standard`)

- **Agent 17 — Workstream Q: Citation authority** — IMPL-31 — files:
  `references/runtime-execution.md` — complexity: S — reasoning: standard

No other Round-2 agent owns `references/runtime-execution.md`, so ownership stays disjoint.

### Folded into Round 3 (`high`)

- **Agent 14 — Workstream N: Tier resolution** — grows from IMPL-25 alone to **IMPL-25, IMPL-28,
  IMPL-29, IMPL-30** (in that order) — files: the 1430 plan's
  `impl-guide/SKILL.md`, `references/runtime-execution.md`, `tests/test_lightweight_contract.py`,
  **plus `start-impl/SKILL.md`** — complexity: M — reasoning: high

Agent 14's file list gains exactly one path. No Round-3 agent owns `start-impl/SKILL.md`, so the
lists stay disjoint.

### Why IMPL-31 is not in Workstream N

It is the same subject and the same file, and the natural instinct is to hand it to Agent 14. That
would make Agent 14 a mixed bundle — one `standard` card among three `high` ones — and the resolved
tier would silently become `high`, which is the defect `IMPL-25` exists to remove. The card is
verification-related, and the tier rules put such cards at `standard` at the lowest, so it cannot
simply be promoted to match.

So it moves to the `standard` round instead, and the cost of that is stated rather than assumed:
**one file, `references/runtime-execution.md`, is now edited in two rounds**, and Agent 14 must
preserve Agent 17's line. That is one extra integration check, paid to keep one `standard` card off
a `high` model. No card pays an uplift.

### Round 5 — Integration (unchanged, plus one check)

- Confirm the three homes of the tier rule agree after IMPL-25, IMPL-28, IMPL-29 and IMPL-30: the
  planner forbids a mixed bundle, the adapter resolves a knowingly-kept one, the executor records
  it — one statement, two citations.
- Confirm IMPL-31's line survived Round 3's edits to the same file.

| Round | Agents | Cards from this addendum | Complexity | Reasoning | Dependencies |
|-------|--------|--------------------------|------------|-----------|--------------|
| 2 | +1 (Agent 17) | IMPL-31 | S | standard | none |
| 3 | Agent 14 extended | IMPL-28, IMPL-29, IMPL-30 | M | high | Round 2; IMPL-25 within the agent |

## Handoff
- Source: `docs/audits/operator-findings-20260803-1440.md`, `docs/audits/operator-findings-20260803-1435.md`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md`
- Scope: `docs/audits/operator-findings-20260803-1440.md#{OP-01,OP-02}`, `docs/audits/operator-findings-20260803-1435.md#{OP-01,OP-02}`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md` with this addendum folded in per its Execution plan
