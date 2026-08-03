# Operator findings — runtime tier resolution, four corrections from the 2009 round

## Review moment
- **Date:** 2026-08-03 21:25:09
- **Branch:** `main`
- **Commit:** `cbe1808` — docs: independent verification of the 1441, 1449 and 1455 rounds
- **Source:** operator conversation, 2026-08-03, following the 2009 implementation round and the
  three verifications committed at `cbe1808`
- **Reviewer:** operator (Mateusz), recorded by Claude
- **Toolkit version:** 5.8.0

## Context

The `operator-findings-20260803-1724` round's implementation report recorded its own tier resolution
honestly and the record itself exposed four defects in the adapter it was following. Three of the
four are measurable right now; the fourth is an absence.

The trigger was a concrete mis-resolution. The orchestrating session read `"effortLevel": "high"`
from `~/.claude/settings.json`, reported every agent as running at effort `high`, and reasoned from
there that Opus 5 would be "off-table" for the `high` tier while Fable 5 at `high` is on-table — so
it selected Fable 5. The operator corrected the model choice mid-round. Two facts came out of that
correction, and each is its own finding: the session was **not** running at `high` (the operator
always runs `/start-impl` at Opus 5 / `max`, so the file was a stale proxy for a live value), and the
on-table/off-table framing had licensed a model substitution the collapse rule forbids.

## Findings

| ID | Type | Severity | Location | Problem | Recommendation |
|----|------|----------|----------|---------|----------------|
| OP-01 | Wrong source of truth | ⚠️ med. | `references/runtime-execution.md:62-68` | The inherited-effort rule says "the orchestrator picks that session's effort" and never says where the live value comes from. The one recorded resolution read it from `~/.claude/settings.json`, which said `high` while the session was running at `max` — a config file is a stale proxy for a runtime value, and nothing in the adapter forbids using one. Every downstream tier claim in that report is therefore wrong by one notch in the operator's favour, and the error is invisible because the report looks internally consistent. | State that the session's effort is a **live** value: the orchestrator reports the effort it is actually running at, and where it cannot observe that value directly it asks the operator rather than inferring it. Name `~/.claude/settings.json` as an explicitly inadmissible source — it is the measured wrong answer, not a hypothetical one. |
| OP-02 | Unreachable capability | ⚠️ med. | `references/runtime-execution.md` Step 1 (`:13-20`), `start-impl/SKILL.md:64-72` | The `Workflow` launch call carries a **per-agent `effort`** alongside per-agent `model` — the one call that can express a multi-tier round without collapsing a coordinate. `grep -c Workflow` returns **0** in both `references/runtime-execution.md` and `start-impl/SKILL.md`: the adapter has never named it, so no orchestrator has ever considered it. It is gated behind an explicit per-turn user opt-in to multi-agent orchestration, which the skill cannot grant itself — and that gate, not the call's cost, is why every round so far collapsed to `Agent`. The operator has now granted the opt-in in principle. | Name `Workflow` in Step 1's enumeration with its parameter set. Add the rule the operator chose: use it when the turn already carries the opt-in; **stop and ask for the opt-in** when the plan spans more than one tier, stating exactly which cards resolve off-table without it; a single-tier round asks for nothing because it loses nothing. |
| OP-03 | Misreadable rule | ⚠️ med. | `references/runtime-execution.md:62-68` against `:102-114` | The within-row default (`:102-111`) and the collapse rule (`:112-114`) are correct and say the cheaper first-listed model wins absent a named escalation reason. The inherited-effort bullet contradicts them in effect: by framing an inherited effort as leaving a card "one coordinate below its calibrated combination", it invites the reader to restore the combination by swapping the *model* — which is how `Fable 5 at high` beat `Opus 5` on four cards. The two passages are 45 lines apart and the reader met the wrong one first. | State at the point of the on-table framing that an off-table effort **never** licenses a model substitution: the coordinate that is missing stays missing and is recorded, and Step 2's within-row default still governs the model half. One sentence where the misreading happens, not a third home for the rule. |
| OP-04 | Missing rule | ⚠️ med. | `references/runtime-execution.md:102-111`, `start-impl/SKILL.md` | Nothing in the repository says what to do when a card **fails** at its tier. `grep -rniE 'fail(ed\|s)? .*(retry\|re-?attempt\|escalat)\|next attempt'` over `references/` and every `SKILL.md` returns no rule — the only hits are a memory-schema example and a conversion-review payment-retry checklist item. The escalation machinery already exists and is unused for this: `:102-111` permits `Fable 5 xhigh/high` over `Opus 5 xhigh` for four enumerated named reasons, and "a prior attempt at this tier failed" is not among them, even though it is the strongest evidence a card is harder than its tier assumed. | Add the failed attempt as a named escalation reason, and the obligation it carries: a card that fails is re-attempted one step up the calibration ladder — the next tier while one exists, and at `high` the within-row alternative, `Opus 5` → `Fable 5`. No new tier: the card vocabulary stays `high \| standard \| economy`. The implementation report records the failed attempt, the step taken, and the reason, exactly as it records any other escalation. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260803-2125.md#OP-01` | whether `references/runtime-execution.md` names a live source for the orchestrator's own effort and rules a config file out | `grep -nE 'settings\.json\|live value\|running at' references/runtime-execution.md` | no match — the file names no source at all, and the one recorded resolution used `~/.claude/settings.json` and was wrong by one notch |
| `docs/audits/operator-findings-20260803-2125.md#OP-02` | the number of times `Workflow` is named in the runtime adapter and in `start-impl` | `grep -c Workflow references/runtime-execution.md start-impl/SKILL.md` | `0` and `0` |
| `docs/audits/operator-findings-20260803-2125.md#OP-03` | whether the inherited-effort bullet states that an off-table effort licenses no model substitution | read `references/runtime-execution.md:62-68` and look for the prohibition | absent; the passage's only guidance is that the card "resolves one coordinate below its calibrated combination", which the 2009 round read as licence to substitute |
| `docs/audits/operator-findings-20260803-2125.md#OP-04` | whether a prior failed attempt appears among the named escalation reasons at `references/runtime-execution.md:102-111`, and whether any re-attempt rule exists anywhere | read that list, then `grep -rniE 'fail(ed\|s)? .*(retry\|re-?attempt\|escalat)\|next attempt' references/ ./*/SKILL.md` | not in the list; the grep returns no rule (two unrelated hits: `references/memory-schema.md:32`, `references/conversion-review-areas-17-23.md:79`) |

## Boundary

Binding on any guide built from this report:

- **No new reasoning tier.** The card vocabulary stays `high | standard | economy`
  (`references/runtime-execution.md:32`, pinned by `tests/test_lightweight_contract.py:785`). OP-04's
  ladder runs along the existing calibration table, not past it.
- **No third home for the model-selection rule.** `:102-111` owns it and `IMPL-30` already closed the
  `max()` rule's third home; OP-03 adds a prohibition where the misreading occurs and cites, it does
  not restate.
- **No change to the calibration table's combinations or prices.** OP-04 adds a reason to an existing
  list; it does not re-rank the options.
- **`Workflow` is not made mandatory.** OP-02 makes it *reachable* and makes its absence a stated
  cost. A single-tier round loses nothing by using `Agent` and must not be made to ask.

## Handoff
- Source: `docs/audits/operator-findings-20260803-2125.md`
- Scope: `OP-01, OP-02, OP-03, OP-04`
- State: `open`
- Evidence: `cbe1808; grep -c Workflow references/runtime-execution.md start-impl/SKILL.md -> 0, 0; no re-attempt rule found by grep over references/ and every SKILL.md; calibration high row reads "Opus 5 at xhigh or Fable 5 at xhigh/high"`
- Next: `/impl-guide docs/audits/operator-findings-20260803-2125.md`
