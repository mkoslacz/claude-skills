# Specification — EFF decision closure, a wholly refused delegated workstream, and receiptless blocked cards

**Toolkit version:** 16.7.0
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `178550df006d30f69e07148f1f9ad5323e79840d`
**Input:** Mateusz, 2026-10-25, verbatim: "uruchom nową sesję claude code opus 5.5 high, bypass permissions i remote controllktóra zrobi 16.8.0 zgodnie z zakresem powyżej, za pomocą review cycle delegując standard i niżej do luny i będzie przyjmować nowe zgłoszenia tak jak ta (pragmatic review i add to cycle)". "Zakres powyżej" is `## The 16.8.0 scope` of `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/PROMPT.md` (SHA-256 `26bfb80669c3acf75627b045f7147c01f57791f3e7269cb90a0d86703affe933`). Standing instructions: "nie pytaj tylko działaj", "Bez efektu produkcyjnego nie ma zmiany", "czysto, szybko, oszczednie i jakosciowo". Every item is judged the way `/pragmatic-review` would. asystent-2's report (session `asystent-2-c8`) was relayed by the coordinator before planning.
**Status:** draft — not a lifecycle artifact; promotion writes the source report

Readings: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c18-20261025/readings/root1/`, pinned in its `SHA256SUMS`.

## Asked for

1. **EFF decision closure.** `round_close.py resume` drives the phase contract, and the contract
   lets an `EFF-nn` leave the effect queue only through an effect outcome, a not-read recovery or an
   effect replan. A committed decision row therefore never closes an effect finding, and
   `cycle_complete` stays false.
   - *Measured:* on the 16.7.0 chain, G-96 closed root 1's `EFF-01` `landed` and the closing O(3)
     omits it. `resume` still reads `effect plan` with `EFF-01` pending, so G-97 released 16.7.0 by
     decision.
   - *Mechanism:* reuse the decision-closure reader that already closes held target IVs and, since
     16.7.0 root 1 OP-02, discharged cards (`_decisions_by_identity`, `_decision_closures`). Add no
     second reader, registry or state.
   - *Accepted when:* `resume_eff_decision.py tools/round_close.py` prints
     `decided: complete=yes cycle_complete=true effect_pending=[]`. Its `no-decision` and
     `inadmissible` controls must still read exactly as at emission: not complete, and refused.
2. **A wholly refused delegated workstream leaves the collect union.** `close`/`close-round` run
   without `--cards` still hand collect the capture of a workstream whose every card was refused.
   Collect then refuses whenever that workstream committed bytes, and the handover repeats the same
   failing call.
   - *Measured:* on asystent-2 (run 4), the workaround was a hand-typed `--cards`.
   - *Accepted when:* without `--cards`, the close drops that capture, records its cards as not
     admitted, and either passes collect or prints a `next_command` that does.
   - *Test:* a new path `test_refused_workstream` in `tests/test_delivery_flow_e2e.py`, read by
     `refused_workstream_reading.py tests/test_delivery_flow_e2e.py` as
     `refused_workstream=pass target=met`.
3. **Consumer reports that arrive before the guide is planned** become further OPs. One arrived;
   it is item 4.
4. **Receiptless `blocked` cards reach verification.** This is asystent-2's report (session
   `asystent-2-c8`, on 16.7.0), relayed by the coordinator.
   - *Defect:* `wave_driver.py launch-verify` refuses an implementation report whose `blocked`
     cards have no writer.
   - *Measured:* the I0b-1 report at `57cdc68` passes capture, collect, merge and readiness, then
     fails `before-verifier` with "missing card receipts" for 11 `blocked` cards: IMPL-164, IMPL-167
     and IMPL-169..IMPL-177. Some were never launched; the others are decision-needed cards with no
     writer. The consumer's real-I0a report (`ce92ca0`, IMPL-162 `blocked`) has the same shape.
   - *Cause:* `report_preflight.receiptless_cards` exempts `skipped` cards, and `failed` cards that
     no collected writer names, but never `blocked` ones.
   - *Mechanism:* treat `blocked` like `failed` in that one predicate. The before-verifier's origin
     check still covers the exempt set. Relabelling the consumer's outcomes is not acceptable.
   - *Accepted when:* `blocked_receiptless.py tools/report_preflight.py` prints `i0b1: … missing=[]`.
     A `blocked` card that a collected writer names must keep its receipt requirement, and an
     `implemented` card with no receipt must still be missing. The one-line stand-in reads exactly
     that.

## Proposed (not asked for)

1. **P1 — the measure-only-admitted shape** · *recommended: defer*
   - *The gap:* a delegated workstream can be admitted for a measure-only card while another of its
     cards is refused after committing bytes. Its receipt has no commit, so neither the existing
     admitted-prefix narrowing nor item 2 touches its capture.
   - *Measured:* collect refuses this shape at the head and with item 2's stand-in
     (`out/op02-mechanism-at-178550df.txt`, `out/op02-mechanism-with-standin.txt`).
   - *Fix and cost:* collect such a workstream at its capture's base. That is about 5 lines in
     `collect_and_write`, plus one mechanism test.
   - *Why defer:* no consumer has met this shape, and "Bez efektu produkcyjnego nie ma zmiany". It
     enters through `/pragmatic-review` → `/add-to-cycle` the first time a consumer meets it.

## Open questions

The coordinator resolved each question by taking the recommended option under "nie pytaj tylko
działaj", and records each as a decision row.

- **Q1 — Is "this cycle must itself reach `cycle_complete: true`" OP-01's expected effect?**
  - *Taken:* no. It is this cycle's own acceptance, its `floor met` terminator.
  - *Why:* at emission there is no 16.8.0 closing outcome to read, so any value would be fabricated.
    As an observable, it would also move with every other root, like a whole-graph count.
  - OP-01's execution preview records it as a production observation instead.
- **Q2 — When does a decision close a queued EFF?**
  - *Taken:* under the held-IV rule unchanged. The closure happens at the first observation that
    omits the EFF, from a decision report already committed when that observation was first written.
    All three decision words count.
  - A decision committed after the last observation closes nothing until the next observation.
  - The 16.7.0 chain meets this rule: G-96 (`88a12f00`) precedes O(3) (`e7d04639`).
- **Q3 — Which of OP-02's two admitted routes?**
  - *Taken:* `close` derives the card selection itself when no `--cards` is given, exactly as the
    operator typed it.
  - *Why:* a `next_command`-only fix still fails every such close once.
  - *Measured:* dropping the capture alone is not enough. Collect then asks for `--cards`.
    Selecting the other workstreams' cards reads `status=partial collect=ok`, with 24 added and 1
    removed line in `close` (stand-in `controls/standin-select-admitted-cards.diff`). OP-02's reading
    accepts either route.
- **Q4 — Where does OP-01's `--outcome-accounting` input live?**
  - *Taken:* as a byte copy in this cycle's evidence root, `inputs/outcome-accounting-16.7.0.json`.
    Its SHA-256 equals the 16.7.0 original's, `3c2ee2da…`.
  - *Why:* once OP-01 lands, 16.7.0's root becomes closable, so its copy could be pruned. 16.7.0's
    EFF-01 lost its own reading exactly that way.

## Out of scope

- Changing the decision vocabulary, or what the canonical finding reader admits.
- Closing an EFF without a committed decision row.
- Editing any committed 16.7.0 artifact.
- Closing or pruning the 16.7.0 evidence root (`c17-e2e-20261023`). It also holds the frozen
  asystent-2 clone that `ASYSTENT_REPRO_ROOT` names for gate runs.
- Weakening collect's union equality.
- Exempting a `blocked` card that a collected writer names.
- Changing any `launch-verify` step after `before-verifier`. The consumer's rerun is the production
  observation for item 4.
- Changing the retry route for refused cards.
- An end-to-end path for item 1. OP-01's reading replays the real 16.7.0 chain, and the delivered
  unit tests guard the contract.
