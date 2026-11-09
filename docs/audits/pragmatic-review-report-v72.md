# Pragmatic Review — v72

## Review moment
- **Date:** 2026-11-09 10:19:13
- **Branch:** claude/delivery-overhead-cuts-20261013
- **Commit:** 8fa4f8ad2000a8bedbbf16da48426e90c0beb662 — docs: pragmatic review v71 — a directory in a card Scope makes its agent a file owner, so a measure-only final wave blocks
- **Scope:** one subject: which cards a verifier measures outside the attempted set, as a consumer met it. Consumer `NOP mobile-web parity review cycle` reported it on 2026-11-09 for repository `/Users/botmateusz/workspaces/szallas-apps-master/worktrees/nop-figma-parity-20261102`, cycle `docs/impl-guides/review-cycle-delivery-20261109-0005.md`. Read: `impl-verify/SKILL.md` (the re-measure paragraphs), `review-cycle/SKILL.md` (the delivery pipeline's copy), `references/review-cycle-phase-contract.py` `accept_verification` (`invalid_remeasured`, `measured_outside_selection`) and `required_implementation_cards` (`parked_cards`), `tools/round_close.py` `_remeasured_cards` and its resume caller, and `references/continuous-mode.md` `### R6`. Evidence read as data: the consumer's committed verification report `…-impl-guide-20261109-0005-verify-report-20261109-0620.md` (commit `08c53fac`) and its register commit `da52212e`
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.7

## Summary

Two written rules decide which cards a verification measures, and they disagree on exactly one class: a dirty card left out of the repair selection. `impl-verify/SKILL.md` (and its copy in `review-cycle/SKILL.md`) says "Re-measure a card when it is not `verified` in the most recently committed verification report, or when any file in its declared scope changed". The next paragraph, the gated two-argument contract, says the walk is the attempted set plus previously `verified` cards whose scope changed. `accept_verification` enforces the second: a re-measured card must be cumulatively verified, and any other measured card outside the selection refuses. The first clause dates from 2026-08-30 (`05e6d92b`), when every dirty card was in the repair selection, so the two rules coincided. Continuous-mode `R6` later let `repair-preflight --parked` leave a dirty card out of the selection. The consumer's protected verifier followed the first rule word for word on the parked `IMPL-03`, and `observe` refused O(2). The verification is immutable, so the cycle could not continue. CR-01 deletes the divergent clause from both skill copies, so the verifier's rule is the contract's rule and a parked or decision-closed dirty card gets `not checked`.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | `impl-verify/SKILL.md` paragraph opening "Re-measure a card when it is not `verified` in the most recently committed verification report, or when any file in its declared scope changed since the commit that report names"; the same sentence in `review-cycle/SKILL.md` `### `delivery` — the loop alone`. The rule it contradicts: the next `impl-verify` paragraph ("the selective per-card walk is the union of the newer implementation report's attempted-card set and a previously `verified` card only when at least one file in its declared scope actually changed") and `references/review-cycle-phase-contract.py` `accept_verification` (`invalid_remeasured`: `self.cumulative_outcomes.get(card) is not CardOutcome.VERIFIED`) | **A consumer cycle with no legal next observation.** The consumer parked `IMPL-03` under R6 (register row D-10, `da52212e`; `repair-preflight --cards IMPL-05 --parked …#D-10` exit 0), and round 2 attempted `IMPL-05` only (R1). The protected round-2 verifier wrote `IMPL-03` as `partial`: "not attempted (parked under register D-10), re-measured because it is not verified at the previous head and `app/lib/screens/hotel/` and `app/test/` changed". It listed the card under `Re-measured set` "(not verified at the previous head, and its Scope directories changed)", which quotes the first rule (R2). `round_close.py observe --iter 2 …` then exits 1 with `round close blocked: re-measured cards must be cumulatively verified target cards outside the attempted selection; got […#IMPL-03]` (consumer report). `_remeasured_cards` counts every row that is not `not checked` and lies outside the attempted set (R3). The contract admits only cumulatively verified cards there, and its comment says why: "dirty cards reach measurement only through the repair selection" (R4). The consumer stopped cycle 0005 by register entry D-12 (`0e42944f`) and carried its refs to a successor cycle | **Nothing the selection does not already cover.** Every dirty card that should be measured is in the repair selection: `required_implementation_cards` returns `select_repair_cards(...) - parked - card_closures` (R4). Outside the selection, a not-verified card is either parked under R6 or closed by a committed decision. Both must abstain: a parked card "stays a target and dirty, so it still blocks SUCCESS" (R4), and a closed card is closed. The re-measurement pass on the original guide still measures a `partial` card, because that card is in the reused report's attempted set. The `verified`-and-scope-changed half of the sentence is the second paragraph's rule and stays | `git log -S` on the sentence in both skills returns only `05e6d92b 2026-08-30 fix: reopen learning ingest delivery gates` (R5). That is before R6 parking (`references/continuous-mode.md` `### R6`, `repair-preflight --parked`) and before `a72fa4a1 2026-09-24 … keep re-measured outcomes`, which introduced the contract's verified-only re-measured set. No record names a dirty card measured outside the selection as intended | In `impl-verify/SKILL.md`, delete "when it is not `verified` in the most recently committed verification report, or" so the sentence keeps only the scope-change half, which is the walk the next paragraph and the contract define. Every other card still abstains with `not checked`. Make the same deletion in `review-cycle/SKILL.md`. No code change |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v72.md#CR-01` | Lines carrying the divergent clause in the two skills | From the repository root: `grep -c "in the most recently committed verification report" impl-verify/SKILL.md review-cycle/SKILL.md`, proxy: lines containing the clause's closing phrase, which both copies keep on one physical line; negative control: `impl-guide/SKILL.md` -> `0` (exit 1) | `impl-verify/SKILL.md:1` and `review-cycle/SKILL.md:1` at `8fa4f8ad` |

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `accept_verification`'s verified-only re-measured set | One condition | Its recorded reason ("dirty cards reach measurement only through the repair selection") is correct once the skill rule matches it. Admitting a dirty out-of-selection measurement, the consumer's option (b), would let a verifier close a parked card that the operator has not yet answered | R4, `a72fa4a1` |
| Passing the parked set to the verifier dispatch (the consumer's option (a)) | A new envelope field and its reader | Not proposed. With CR-01 the verifier's rule already yields `not checked` for any not-verified card outside the attempted set, so no new input is needed | — |

## Additive recommendations found and dropped

- A draft-preflight check that every `Re-measured set` entry is a previously verified card. Draft preflight would then refuse what `observe` refuses, earlier. It is an added reader, and with CR-01 the instruction itself no longer produces the entry.
- A recovery route for the consumer's stopped cycle 0005. The consumer already carried its open refs to a successor cycle by register entry D-12.

## Readings

- **R1** — the consumer's `da52212e` adds `docs/cycle-state/review-cycle-delivery-20261109-0005-decisions-20261109-0005.md`. Its implementation report reads `- **Attempted cards:** …#IMPL-05` and `- Attempted set: …#IMPL-05`.
- **R2** — `…-verify-report-20261109-0620.md` at `08c53fac`, line 78: `| …#IMPL-03 | partial | not attempted (parked under register D-10), re-measured because it is not verified at the previous head and \`app/lib/screens/hotel/\` and \`app/test/\` changed; …`. Line 90: `- Re-measured set: …#IMPL-05 (attempted); …#IMPL-03 (not verified at the previous head, and its Scope directories changed); …`. Line 52: `⚠️ Partial | 1 (14.3%): IMPL-03, re-measured here and still partial (parked on register D-10)`.
- **R3** — `tools/round_close.py` `_remeasured_cards(check, attempted)` returns `frozenset(card for card, outcome in check.verifications.items() if outcome != "not checked") - attempted`. Its resume caller passes it as `VerificationEvidence.remeasured_cards`.
- **R4** — `references/review-cycle-phase-contract.py` `accept_verification`: "A previously verified card whose declared scope this attempt changed is re-measured beside the attempted set and keeps its real outcome; dirty cards reach measurement only through the repair selection." `invalid_remeasured` refuses a card that is in the selection, not a target, or not cumulatively `VERIFIED`. `required_implementation_cards`' docstring: "A card ``parked_cards`` binds to its decision entry leaves the repair selection only; it stays a target and dirty, so it still blocks SUCCESS". It returns `select_repair_cards(...) - parked - frozenset(self._card_closures)`.
- **R5** — `git log --format='%h %ad %s' --date=short -S"is not \`verified\` in the most recently committed verification report" -- impl-verify/SKILL.md review-cycle/SKILL.md` prints one line, `05e6d92b 2026-08-30 fix: reopen learning ingest delivery gates`. `grep -rn "in the most recently committed verification report" -- */SKILL.md references tests tools` finds only the two skill lines, so no test pins the sentence.

## Open operator questions

- **Q1 (admission and route).** CR-01 changes two mandatory-path skill files, which is outside the inline-repair bound (one changed file). The proposal is to admit it into the next release with v71 CR-01 as one guide card. Both files' recorded context figures then move, and the re-record follows CLAUDE.md's two-pass rule for mandatory-path files.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `8fa4f8ad2000a8bedbbf16da48426e90c0beb662`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v72.md low`
