# Operator findings — the goal-prompt length bound is stated once and guarded nowhere

**Toolkit version:** 6.0.1
**Generated:** 2026-08-06 15:40
**Source:** operator request (working session, 2026-08-06)
**Artifacts under review:** `review-cycle/SKILL.md`, `references/goal-loop.md`, `tests/` at `5b21317`

One finding. The operator's request was that a `review-cycle` run producing a `/goal` prompt must keep
that prompt under 4,000 characters. Measuring it against the tree changed its shape rather than
confirming it: **the bound already exists and is correctly inherited — what is missing is anything
that measures it.**

## Findings

| ID | Severity | Subject | Finding |
|----|----------|---------|---------|
| OP-01 | ⚠️ med. | `review-cycle/SKILL.md`, `references/goal-loop.md`, `tests/` | **The 4,000-character bound on an emitted `/goal` condition string is stated in exactly one file and asserted by nothing, and the skill most likely to breach it is the one that never restates it.** `references/goal-loop.md` carries it twice — "takes a natural-language condition (**≤ 4000 chars**)" and "keep it under 4000 chars" — and `review-cycle/SKILL.md` inherits it legitimately, citing that reference seven times including the instruction to read it "before emitting anything" because "it owns the handoff-package procedure, the condition-string template, and the guardrail rationale". So the inheritance is sound and this is **not** a request to duplicate the number. The defect is that **`grep -rn "4000" tests/` returns zero matches**: no test, in any suite, measures the length of anything this toolkit emits for `/goal`. A condition string that overruns is therefore discovered by the operator, at their terminal, when `/goal` refuses it — after the planning round that produced it has already finished. Two things make `review-cycle` the sharpest case rather than an equal one. Its condition string must encode a **whole multi-skill pipeline** — the step sequence, the severity floor, the stall window K, the round bound, the ledger contract and every stop branch — where `impl-guide --goal` encodes one guide's loop, so it carries strictly more content against the same ceiling. And its own `SKILL.md` names the bound nowhere, so an author working from that file alone meets the ceiling only if they follow the citation. The fix is a guard, not a sentence: the length of an emitted condition string is a property a test can measure directly, and the templates both skills publish are the natural subject. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260806-1540.md#OP-01` | whether any test measures the length of a `/goal` condition string this toolkit emits, and whether `review-cycle` states the bound it must respect | `grep -rn "4000" tests/` for a guard over the emitted string's length, and `grep -c "4000" review-cycle/SKILL.md` for the skill's own statement of it | **0** matches in `tests/` — the bound is asserted by nothing anywhere in the repository; **0** in `review-cycle/SKILL.md`, which inherits it correctly through seven citations of `references/goal-loop.md` (where it appears twice, at `:11` and `:88`) |

## Notes for whoever plans this

- **Do not "fix" this by copying the number into `review-cycle/SKILL.md`.** The citation-based
  inheritance is correct and a second literal is a second thing to drift; this repository already
  records that a stale duplicated figure silently downgrades work. If the skill should say anything in
  its own voice, it is that its condition string carries more content than `impl-guide`'s against the
  same ceiling — a reason, not a number.
- **The guard is the deliverable.** The subject a test can reach is the published template, not a
  future emission: measure the template's own length plus a realistic worst-case substitution, so a
  template that cannot fit the ceiling once filled fails at authoring time rather than at the
  operator's terminal.
- **Watch the counting rule.** "4,000 characters" is not "4,000 bytes"; a Polish operator-facing string
  is the recorded exception in `review-cycle/SKILL.md:367`, and its diacritics cost extra bytes while
  costing one character each. A guard that measures bytes will reject a legal string. State which unit
  is measured and why.
- This finding is **not** planned by
  `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md`, which was committed
  before it was raised. It needs a card in the next planning round.

## Handoff
- Source: `operator request`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `5b21317` — `grep -rn "4000" tests/` returns no matches; `references/goal-loop.md` states the bound at `:11` and `:88`; `review-cycle/SKILL.md` cites that reference 7 times and states the number 0 times
- Next: `/impl-guide docs/audits/operator-findings-20260806-1540.md`
